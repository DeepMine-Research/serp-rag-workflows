# SERP and Web RAG Workflows

Track Google rankings, crawl documentation into Markdown, and build a cited knowledge base with [DeepMine Actors on Apify](https://apify.com/deepmine). This kit includes input converters, n8n workflow imports, a remote MCP configuration, and Python and Node.js examples.

- [Run a search or crawl](#run-a-search-or-crawl)
- [Migrate an existing Apify input](migrations/)
- [Import an n8n workflow](n8n/)
- [Connect an MCP client](#connect-an-mcp-client)
- [Load cited Markdown](#load-cited-markdown)

## Copy-paste quickstart

<!-- price-sync: actor=deepmine/google-search-scraper -->
**Price, checked December 21, 2026:** [Google Search Scraper](https://apify.com/deepmine/google-search-scraper) costs $0.18 on Free and $0.12 on Business per 1,000 search results, with no start fee.

Each snippet runs it by its permanent Actor ID, `uc5ZtP1Rj3ehlCb5K`, which stays the same even if the Actor is renamed. `maxTotalChargeUsd` stops the run at $0.05, well above what this small test costs.

Copy your `APIFY_TOKEN` from the [Apify integrations settings](https://console.apify.com/settings/integrations) first.

**Python** (`pip install "apify-client>=2.5"`)

```python
import os
from decimal import Decimal

from apify_client import ApifyClient

client = ApifyClient(os.environ["APIFY_TOKEN"])
run = client.actor("uc5ZtP1Rj3ehlCb5K").call(  # Google Search Scraper
    run_input={
        "queries": ["project management software"],
        "maxPagesPerQuery": 1,
        "maxResults": 10,
    },
    max_total_charge_usd=Decimal("0.05"),
)
if not isinstance(run, dict):  # apify-client 3 returns an object
    run = {"defaultDatasetId": run.default_dataset_id}
for item in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(item)
```

**Node.js or TypeScript** (`npm install apify-client`, save as `quickstart.mjs` or `quickstart.ts`)

```typescript
import { ApifyClient } from 'apify-client';

const client = new ApifyClient({ token: process.env.APIFY_TOKEN });
const run = await client.actor('uc5ZtP1Rj3ehlCb5K').call( // Google Search Scraper
  {
    queries: ['project management software'],
    maxPagesPerQuery: 1,
    maxResults: 10,
  },
  { maxTotalChargeUsd: 0.05 },
);
const { items } = await client.dataset(run.defaultDatasetId).listItems();
console.log(items);
```

**cURL** (waits for the run, then prints the dataset as JSON)

```bash
curl -sS -X POST "https://api.apify.com/v2/acts/uc5ZtP1Rj3ehlCb5K/run-sync-get-dataset-items?maxTotalChargeUsd=0.05" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"queries":["project management software"],"maxPagesPerQuery":1,"maxResults":10}'
```

Ready inputs in [examples/presets](examples/presets), each checked against the Actor's input schema on December 15, 2026:

- [`quickstart.json`](examples/presets/quickstart.json): the input above, the first 10 results for one query.
- [`uk-rank-tracking.json`](examples/presets/uk-rank-tracking.json): 2 pages of UK results for two queries.
- [`one-site-search.json`](examples/presets/one-site-search.json): results from a single domain.

The same ID is on the Actor's **API** tab in Apify Console. The name `deepmine/google-search-scraper` works too (`deepmine~google-search-scraper` in REST URLs).

## Choose an Actor

| Actor | Use it for | Start with |
| --- | --- | --- |
| [Google Search Scraper](https://apify.com/deepmine/google-search-scraper) | Organic positions, URLs, titles, and snippets | `queries`, `maxPagesPerQuery`, `countryCode` |
| [Google News Scraper](https://apify.com/deepmine/google-news-scraper-rust) | Articles by search term, topic, or Google News URL | `queries`, `maxItems`, `language` |
| [Google Trends API](https://apify.com/deepmine/google-trends-api) | Interest over time and related searches | `searchTerms`, `geo`, `timeframe` |
| [RAG Web Browser](https://apify.com/deepmine/rag-web-browser) | Search Google and fetch result pages, or fetch one URL | `query`, `maxResults`, `outputFormats` |
| [Website Content Crawler](https://apify.com/deepmine/website-content-crawler) | Follow links across static sites and extract page Markdown | `startUrls`, `maxCrawlDepth`, `saveMarkdown` |
| [Website Contact Scraper](https://apify.com/deepmine/website-contact-scraper) | Contact details and social links published on a site | `startUrls`, `maxPagesPerSite`, `includeSocials` |
| [B2B Leads Finder](https://apify.com/deepmine/b2b-leads-finder) | Find business contacts by keywords or company domains | `keywords`, `companyDomains`, `maxItems` |
| [Website Tech Stack Detector](https://apify.com/deepmine/website-tech-stack-detector) | Identify site technology and optionally DNS signals | `domains`, `includeDns` |
| [Shopify Store Leads](https://apify.com/deepmine/shopify-store-leads) | Discover or enrich Shopify stores | `mode`, `keywords`, `storeDomains` |
| [Email Verifier](https://apify.com/deepmine/email-verifier) | Check addresses you already have permission to process | `emails`, `checkSmtp` |

Google Images is not available as a public DeepMine Actor and is not included in the workflows. For Google's trending searches by country or state, see [Google Trending Now API](https://apify.com/deepmine/google-trending-now-api).

## Run a search or crawl

Set `APIFY_TOKEN` using your shell or secret manager. Create a token in [Apify Console](https://console.apify.com/settings/integrations). Choose Python 3.10+ or Node.js 22+; the quickstarts have no dependencies.

```sh
python3 examples/quickstart.py search
node examples/quickstart.mjs search
```

Replace `search` with `crawl` for the [static Markdown example](examples/crawl-markdown.json). Both quickstarts print one dataset JSON array, wait for a successful run, and request a $0.10 cap on Actor event charges. Check the [Store pricing](migrations/) and any applicable usage or service costs before running. Edit the [sample search input](examples/google-search-rank.json) to change the keyword or locale.

## Connect an MCP client

Merge the server entry from [mcp/server.json](mcp/server.json) into a client that supports remote HTTP MCP and Apify OAuth. For example, Claude Code accepts the entry in a project `.mcp.json`; authorize the server through the client's MCP settings. Other clients may take only the server URL. See [Apify MCP setup](https://docs.apify.com/platform/integrations/mcp) for client instructions.

Ask your agent to fetch the Website Content Crawler input schema, propose a one-page Markdown crawl, and show the requested cost cap before it starts the run. Once approved, ask it to return the dataset URL and cite the page URL alongside each excerpt. The [Claude skill](.claude/skills/preternix-serp-rag/SKILL.md) includes templates for crawl, search, and direct fetch.

## Load cited Markdown

Save a Website Content Crawler or RAG Web Browser dataset as a JSON array. Use either example to turn it into document objects:

```sh
python3 -m pip install 'langchain-core>=1,<2'
python3 examples/langchain_loader.py dataset.json
```

```sh
python3 -m pip install 'llama-index-core>=0.14,<0.15'
python3 examples/llamaindex_loader.py dataset.json
```

The command prints document IDs and sources. Import `load_documents(rows)` in your application to use the actual LangChain or LlamaIndex objects. Both examples use the row's Markdown, prefer the canonical URL for citations when provided, and keep a content hash to help identify changed pages. Keep `metadata["source"]` with indexed chunks and retrieved excerpts.

This kit is [MIT licensed](LICENSE). Only crawl and process content you have permission to use.
