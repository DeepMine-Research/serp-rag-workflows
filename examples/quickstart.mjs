import { readFile } from 'node:fs/promises';
import { setTimeout as delay } from 'node:timers/promises';

const examples = new Map([
  ['search', ['deepmine~google-search-scraper', 'google-search-rank.json']],
  ['crawl', ['deepmine~website-content-crawler', 'crawl-markdown.json']],
]);
const selection = examples.get(process.argv[2] ?? 'search');
if (!selection || process.argv.length > 3) throw new Error('Usage: node examples/quickstart.mjs [search|crawl]');
const credential = process.env.APIFY_TOKEN;
if (!credential) throw new Error('Set APIFY_TOKEN before running this example.');
const [actor, file] = selection;

async function request(path, payload) {
  const headers = { Authorization: `Bearer ${credential}` };
  const options = { headers, signal: AbortSignal.timeout(30000) };
  if (payload !== undefined) {
    headers['Content-Type'] = 'application/json';
    options.method = 'POST';
    options.body = JSON.stringify(payload);
  }
  const response = await fetch('https://api.apify.com/v2' + path, options);
  if (!response.ok) throw new Error(`Apify returned HTTP ${response.status}`);
  return response.json();
}

const input = JSON.parse(await readFile(new URL(file, import.meta.url), 'utf8'));
let { data: run } = await request(`/acts/${actor}/runs?timeout=300&maxTotalChargeUsd=0.10`, input);
const runId = encodeURIComponent(run.id);
const deadline = Date.now() + 360000;
while (['READY', 'RUNNING', 'TIMING-OUT', 'ABORTING'].includes(run.status)) {
  if (Date.now() >= deadline) throw new Error('Polling timed out; check the run in Apify Console.');
  await delay(3000);
  ({ data: run } = await request(`/actor-runs/${runId}`));
}
if (run.status !== 'SUCCEEDED' || !run.defaultDatasetId) throw new Error(`Actor run ended with ${run.status}`);
const rows = await request(`/datasets/${encodeURIComponent(run.defaultDatasetId)}/items?format=json&limit=100`);
if (!Array.isArray(rows)) throw new Error('Expected a dataset array.');
console.log(JSON.stringify(rows, null, 2));
