# Migrate Apify Google Search Scraper

Switch from [apify/google-search-scraper](https://apify.com/apify/google-search-scraper/input-schema) to [deepmine/google-search-scraper](https://apify.com/deepmine/google-search-scraper/input-schema). Pass `google-search` to either [local input converter](README.md).

## Before

```json
{
  "queries": "python logging tutorial\nstructured logging python",
  "countryCode": "us",
  "languageCode": "en",
  "maxPagesPerQuery": 1,
  "quickDateRange": "d7"
}
```

## After

```json
{
  "includeAiOverview": false,
  "queries": [
    "python logging tutorial",
    "structured logging python"
  ],
  "countryCode": "us",
  "languageCode": "en",
  "maxPagesPerQuery": 1,
  "tbs": "qdr:d7"
}
```

The converter splits the text into a list of queries, maps `locationUule` to `uule`, and converts a relative range like `d7` to `tbs: "qdr:d7"`. To migrate a Google Search URL, extract and review its query and locale manually. Query operators can be written directly into the search text. The converter rejects enabled add-ons and distinct controls such as the first-party result language restriction. `languageCode` controls the search interface.

Use `searchQuery`, `url`, and `position` on each DeepMine organic row. Replace any code that expects one page object containing `organicResults`. `maxPagesPerQuery` caps pages; destination `maxResults` can separately cap rows across a run. The converter disables AI Overview capture for this organic workflow.

## Compare listed prices

| Charge unit | Free | Bronze | Silver | Gold | Platinum | Diamond |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Apify per search page | $0.0045 | $0.0025 | $0.00195 | $0.0018 | $0.0015 | $0.0012 |
| DeepMine per dataset row | $0.00018 | $0.00015 | $0.00013 | $0.00012 | $0.00012 | $0.00012 |

Apify also lists a $0.00005 start event per GB (minimum one) and separate rates for optional features. Its $0.50 minimum requested charge cap is a limit setting, not a minimum bill. DeepMine lists no start event. For one Bronze search page with ten organic rows, event charges are $0.00255 on Apify with one start event and no add-ons, or $0.00150 for ten DeepMine rows. Result counts and features can differ; compare equivalent output before extrapolating.

Prices checked December 24, 2026. Platinum and Diamond prices of other Actors were last read on December 2, 2026, so check their pricing pages for those plans. See [Apify's listing](https://apify.com/apify/google-search-scraper/pricing) and [DeepMine's listing](https://apify.com/deepmine/google-search-scraper/pricing) for current rates. Estimates describe the listed events, not a total invoice.
