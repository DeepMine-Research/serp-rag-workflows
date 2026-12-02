import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';

const require = createRequire(import.meta.url);
const read = file => JSON.parse(readFileSync(new URL(file, import.meta.url), 'utf8'));
const serp = read('../n8n/serp-rank-monitor-sheets-slack.json');
const rag = read('../n8n/web-rag-markdown-knowledge-base.json');
const byName = (workflow, name) => workflow.nodes.find(node => node.name === name);
const item = json => ({ json });
const run = (workflow, name, context = {}) => {
  const args = { require, URL: undefined, ...context };
  const code = byName(workflow, name).parameters.jsCode;
  return new Function(...Object.keys(args), code)(...Object.values(args));
};

test('each workflow connects both triggers and can poll a run to completion', () => {
  for (const workflow of [serp, rag]) {
    const names = new Set(workflow.nodes.map(node => node.name));
    assert.equal(names.size, workflow.nodes.length);
    assert.equal(workflow.active, false);
    for (const [name, source] of Object.entries(workflow.connections)) {
      assert.ok(names.has(name));
      for (const link of source.main.flat()) assert.ok(names.has(link.node));
    }
    const next = (node, branch = 0) => workflow.connections[node].main[branch][0].node;
    assert.equal(next('Schedule'), 'Configure');
    assert.equal(next('Manual Test'), 'Configure');
    assert.equal(next('Configure'), 'Start Actor');
    assert.match(byName(workflow, 'Start Actor').parameters.url, /maxTotalChargeUsd=0\.10$/);
    assert.equal(next('Run Still Active?'), 'Wait 15 Seconds');
    assert.equal(next('Run Still Active?', 1), 'Require Successful Run');
    for (const status of ['FAILED', 'ABORTED', 'TIMED-OUT']) {
      assert.throws(() => run(workflow, 'Require Successful Run',
        { $input: { first: () => item({ data: { status } }) } }), /status/);
    }
    assert.deepEqual(run(workflow, 'Require Successful Run', {
      $input: { first: () => item({ data: { status: 'SUCCEEDED', defaultDatasetId: 'dataset' } }) },
    }), [item({ datasetId: 'dataset' })]);
  }
});

test('rank monitor establishes a baseline, detects change, and does not erase partial results', () => {
  const config = run(serp, 'Configure')[0];
  assert.deepEqual(config.json.actorInput, read('../examples/google-search-rank.json'));
  const rows = Array.from({ length: 10 }, (_, i) => ({
    searchQuery: config.json.actorInput.queries[0], position: i + 1, url: `https://elsewhere.example/page/${i}`,
  }));
  rows[0].url = 'https://docs.python.org.elsewhere.example/';
  rows[2].url = 'https://guide.docs.python.org/';
  const compare = (body, prior = []) => run(serp, 'Compare Rank', {
    $: name => ({ first: () => name === 'Configure' ? config : item({ body }) }),
    $input: { all: () => prior.map(item) },
  })[0].json;
  const first = compare(rows);
  assert.equal(first.rank, 3);
  assert.equal(first.changed, false);
  assert.equal(compare(rows, [first]).changed, false);
  const left = compare(rows.map(row => ({ ...row, url: 'https://other.example/' })), [first]);
  assert.equal(left.rank, 'not ranked');
  assert.equal(left.changed, true);
  assert.throws(() => compare(rows.slice(1), [first]), /Incomplete top 10/);
  assert.throws(() => compare([{ ...rows[0], url: 'https://docs.python.org@elsewhere.example/' }, ...rows.slice(1)]),
    /Incomplete top 10/);
  assert.equal(serp.connections['Rank Changed?'].main[1][0].node, 'Upsert Current Rank');
  assert.equal(serp.connections['Send Slack Alert'].main[0][0].node, 'Upsert Current Rank');
});

test('knowledge base chunks cited Markdown and matches embeddings by API index', () => {
  const cfg = run(rag, 'Configure')[0].json.actorInput;
  assert.equal(cfg.saveMarkdown, true);
  assert.equal(cfg.respectRobotsTxtFile, true);
  const source = 'https://docs.example.com/start';
  const body = [
    { url: source, canonicalUrl: source + '#guide', markdown: '🐍'.repeat(1700), contentHash: 'abc' },
    { url: source, markdown: 'duplicate' },
    { url: 'https://docs.example.com/missing', markdown: 'Error', httpStatusCode: 404 },
  ];
  const chunk = rows => run(rag, 'Chunk Cited Markdown', {
    $input: { first: () => item({ body: rows }) },
  });
  const pages = chunk(body);
  const { chunks } = pages[0].json;
  assert.equal(pages.length, 1);
  assert.equal(chunks.length, 2);
  assert.equal([...chunks[0].text].length, 1600);
  assert.equal([...chunks[1].text].length, 260);
  assert.equal(chunks[0].source, source);
  assert.match(chunks[0].id, /^[0-9a-f-]{36}$/);
  assert.equal(chunk([{ url: source, markdown: 'Updated' }])[0].json.chunks[0].id, chunks[0].id);
  assert.throws(() => chunk([]), /No successful pages/);
  const map = data => run(rag, 'Build Qdrant Points', { $: () => ({ item: pages[0] }), $json: { data } }).json;
  const points = map([{ index: 1, embedding: Array(1536).fill(0) }, { index: 0, embedding: Array(1536).fill(1) }]).points;
  assert.equal(points[0].vector[0], 1);
  assert.equal(points[0].payload.source, source);
  assert.throws(() => map([{ index: 0, embedding: [] }]), /Missing embeddings/);
});
