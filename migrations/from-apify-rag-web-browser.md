# Migrate Apify RAG Web Browser

Switch from [apify/rag-web-browser](https://apify.com/apify/rag-web-browser/input-schema) to [deepmine/rag-web-browser](https://apify.com/deepmine/rag-web-browser/input-schema). Pass `rag-web-browser` to either [local input converter](README.md).

## Before

```json
{
  "query": "python documentation logging tutorial",
  "maxResults": 5,
  "outputFormats": [
    "markdown"
  ],
  "scrapingTool": "raw-http",
  "requestTimeoutSecs": 40,
  "htmlTransformer": "none"
}
```

## After

```json
{
  "maxResults": 5,
  "outputFormats": [
    "markdown"
  ],
  "scrapingTool": "raw-http",
  "requestTimeoutSecs": 40,
  "htmlTransformer": "none",
  "query": "python documentation logging tutorial"
}
```

Keep `query` as one search string or one HTTP(S) URL. A URL skips search. The converter carries over the first-party defaults for page count, format, HTTP mode, timeout value, and HTML transformer when omitted. The actors can apply timeouts at different stages; compare behavior on your sites. First-party search proxy controls, browser waiting, and cookie handling have no direct equivalent in this converter.

Use each DeepMine row's top-level `markdown` and `url` for citations. Search mode also carries `position`; do not require it for a direct URL. Skip empty Markdown and failed page rows before indexing. Use browser mode only when your pages need JavaScript.

## Compare listed prices

| Charge unit | Free | Bronze | Silver | Gold | Platinum | Diamond |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Apify per fetch | $0.00228 | $0.00190 | $0.00162 | $0.00133 | $0.00105 | $0.00076 |
| Apify per search | $0.00348 | $0.00290 | $0.00247 | $0.00203 | $0.00160 | $0.00116 |
| DeepMine per dataset row | $0.00049 | $0.00049 | $0.00039 | $0.00029 | $0.00029 | $0.00029 |

Both list a per GB start event with a minimum of one: $0.000225 for Apify and $0.006 for DeepMine across all tiers. At Bronze, one direct fetch with one start event is $0.002125 on Apify and $0.00649 for one DeepMine row. Five fetches in one run, with one start event and before any search event, total $0.009725 versus $0.00845 for five rows. The five-page calculation compares billed units; a direct-URL query still fetches just one URL. Count Apify's search event separately if emitted.

Prices checked December 24, 2026. Platinum and Diamond prices of other Actors were last read on December 2, 2026, so check their pricing pages for those plans. See [Apify's listing](https://apify.com/apify/rag-web-browser/pricing) and [DeepMine's listing](https://apify.com/deepmine/rag-web-browser/pricing) for current rates. Estimates describe the listed events, not a total invoice.
