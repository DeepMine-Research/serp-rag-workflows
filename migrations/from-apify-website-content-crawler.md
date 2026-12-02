# Migrate Apify Website Content Crawler

Switch from [apify/website-content-crawler](https://apify.com/apify/website-content-crawler/input-schema) to [deepmine/website-content-crawler](https://apify.com/deepmine/website-content-crawler/input-schema). Pass `website-content-crawler` to either [local input converter](README.md).

## Before

```json
{
  "startUrls": [
    {
      "url": "https://docs.python.org/3/howto/logging.html"
    }
  ],
  "crawlerType": "cheerio",
  "proxyConfiguration": {
    "useApifyProxy": true
  },
  "maxCrawlDepth": 0,
  "maxCrawlPages": 1,
  "maxResults": 1,
  "respectRobotsTxtFile": true,
  "saveMarkdown": true
}
```

## After

```json
{
  "startUrls": [
    {
      "url": "https://docs.python.org/3/howto/logging.html"
    }
  ],
  "proxyConfiguration": {
    "useApifyProxy": true
  },
  "maxCrawlDepth": 0,
  "maxCrawlPages": 1,
  "maxResults": 1,
  "respectRobotsTxtFile": true,
  "saveMarkdown": true
}
```

This profile requires explicit `crawlerType: "cheerio"`. The destination reads over HTTP and does not run a browser. Confirm your pages have usable content in the initial HTML before switching. The converter preserves limits, globs, and common extraction options. It maps `saveFiles` to `includeFiles`; test linked-file output before switching. Browser settings, custom headers, page functions, and extra start-request fields are rejected.

Use top-level `markdown` for the page body and prefer `canonicalUrl` over `url` for the citation when available. Keep `contentHash` for change tracking. Missing Markdown or browser-only sites need separate handling.

## Compare listed prices

| Charge unit | Free | Bronze | Silver | Gold | Platinum | Diamond |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Apify Actor fee | None | None | None | None | None | None |
| DeepMine per dataset row | $0.00018 | $0.00015 | $0.00013 | $0.00012 | $0.00012 | $0.00012 |

Apify meters platform usage, so there is no flat price per page; check compute, proxy, storage, and transfer for the same URL set. DeepMine lists no start event and separately lists a $0.00309 rendered-page event at every tier. The static HTTP example does not request rendering. One hundred Bronze dataset rows would be $0.015 in base DeepMine event charges. Compare the total cost for the same successfully saved pages and extraction quality.

Prices checked December 2, 2026. See [Apify's listing](https://apify.com/apify/website-content-crawler/pricing) and [DeepMine's listing](https://apify.com/deepmine/website-content-crawler/pricing) for current rates. Estimates describe the listed events, not a total invoice.
