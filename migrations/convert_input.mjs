import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { isDeepStrictEqual } from 'node:util';

const read = name => JSON.parse(readFileSync(new URL(name, import.meta.url), 'utf8'));
const profiles = read('./profiles.json');
const contracts = read('./input-contracts.json');
const object = v => v !== null && typeof v === 'object' && !Array.isArray(v);

function check(value, rule, key) {
  const valid = {
    string: v => typeof v === 'string',
    boolean: v => typeof v === 'boolean',
    object,
    array: Array.isArray,
    integer: Number.isSafeInteger,
  };
  if (!valid[rule.type](value)) throw new Error(`${key}: expected ${rule.type}`);
  if ((rule.enum && !rule.enum.includes(value)) ||
      ('minimum' in rule && value < rule.minimum) || ('maximum' in rule && value > rule.maximum) ||
      ('maxLength' in rule && [...value].length > rule.maxLength)) {
    throw new Error(`${key}: outside the supported values`);
  }
  if (rule.items) value.forEach(item => check(item, rule.items, key));
}

export function convertInput(profile, data) {
  if (!Object.hasOwn(profiles, profile)) throw new Error('Unknown migration profile');
  if (!object(data)) throw new Error('Input must be a JSON object');
  const spec = profiles[profile];
  const result = structuredClone(spec.defaults);
  for (const [key, value] of Object.entries(data)) {
    if (profile === 'google-search' && key === 'queries') {
      if (typeof value !== 'string') throw new Error('queries: expected first-party text with one query per line');
      const rows = value.split(/\r\n?|\n/u).map(line => line.trim()).filter(Boolean);
      if (!rows.length || rows.some(line => /^https?:\/\//iu.test(line))) {
        throw new Error('queries: supply nonempty search terms; translate Google URLs manually');
      }
      result.queries = rows;
    } else if (profile === 'website-content-crawler' && key === 'crawlerType') {
      if (value !== 'cheerio') throw new Error('crawlerType: only cheerio (static HTTP) can be migrated');
    } else if (Object.hasOwn(spec.rename, key)) {
      if (profile === 'google-search' && ['countryCode', 'languageCode'].includes(key) && value === '') continue;
      if (profile === 'google-search' && key === 'quickDateRange') {
        if (value === '') continue;
        if (typeof value !== 'string' || !/^[hdwmy][0-9]*$/u.test(value)) {
          throw new Error('quickDateRange: expected a range like d7');
        }
        result.tbs = `qdr:${value}`;
      } else {
        result[spec.rename[key]] = value;
      }
    } else if (!Object.hasOwn(spec.ignored, key) || !isDeepStrictEqual(value, spec.ignored[key])) {
      throw new Error(`${key}: unsupported option or non-default value`);
    }
  }
  if (profile === 'website-content-crawler' && data.crawlerType !== 'cheerio') {
    throw new Error('crawlerType: explicitly select cheerio after confirming the sites work over HTTP');
  }
  const contract = contracts[spec.actor];
  for (const key of contract.required) {
    if (!Object.hasOwn(result, key)) throw new Error(`${key}: required`);
  }
  for (const [key, value] of Object.entries(result)) check(value, contract.properties[key], key);
  if (profile === 'rag-web-browser' && (!result.query.trim() || !result.outputFormats.length)) {
    throw new Error('query and outputFormats must not be empty');
  }
  if (profile === 'website-content-crawler' && (!result.startUrls.length || result.startUrls.some(
    u => !object(u) || Object.keys(u).length !== 1 || typeof u.url !== 'string' || !/^https?:\/\/[^/\s?#]+[^\s]*$/iu.test(u.url),
  ))) {
    throw new Error('startUrls: expected a nonempty list of {url} objects with HTTP(S) URLs');
  }
  return result;
}

if (process.argv[1] && import.meta.url === pathToFileURL(resolve(process.argv[1])).href) {
  const [profile, file = '-', ...extra] = process.argv.slice(2);
  try {
    if (extra.length || !Object.hasOwn(profiles, profile)) {
      throw new Error(`Usage: node migrations/convert_input.mjs <${Object.keys(profiles).join('|')}> [file|-]`);
    }
    const input = JSON.parse(readFileSync(file === '-' ? 0 : file, 'utf8'));
    process.stdout.write(JSON.stringify(convertInput(profile, input), null, 2) + '\n');
  } catch (error) {
    console.error(`Conversion failed: ${error.message}`);
    process.exitCode = 2;
  }
}
