# SERP and Web RAG Workflows

Track Google rankings, crawl documentation into Markdown, and build a cited knowledge base with [DeepMine Actors on Apify](https://apify.com/deepmine). This kit includes input converters, n8n workflow imports, a remote MCP configuration, and Python and Node.js examples.

- [Run a search or crawl](#run-a-search-or-crawl)
- [Migrate an existing Apify input](migrations/)
- [Import an n8n workflow](n8n/)
- [Connect an MCP client](#connect-an-mcp-client)
- [Load cited Markdown](#load-cited-markdown)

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

Google Images is not available as a public DeepMine Actor and is not included in the workflows. For more News or Trends inputs, see [Stock Ticker News](https://apify.com/deepmine/google-news-stock-ticker-news), [Trending Now](https://apify.com/deepmine/google-trending-now-api), [Trends Daily](https://apify.com/deepmine/google-trends-daily), and [Trends Keyword Research](https://apify.com/deepmine/google-trends-keyword-research).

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
