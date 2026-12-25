# Migrate from first-party Apify Actors

| Existing Actor | Profile | Guide |
| --- | --- | --- |
| `apify/google-search-scraper` | `google-search` | [Google Search to Google Search](from-apify-google-search.md) |
| `apify/rag-web-browser` | `rag-web-browser` | [RAG Web Browser to RAG Web Browser](from-apify-rag-web-browser.md) |
| `apify/website-content-crawler` | `website-content-crawler` | [Static Website Content Crawler](from-apify-website-content-crawler.md) |

Export your existing Actor input as JSON. Run either converter from the repository root and use its stdout as the destination Actor's input:

```sh
python3 migrations/convert_input.py google-search existing.json
node migrations/convert_input.mjs google-search existing.json
```

Omit the file or use `-` to read JSON from standard input. Both converters run locally and need no credentials or packages. They exit with a nonzero code for fields they cannot translate safely. If the source export contains unused controls, compare them with [the supported mappings](profiles.json) before removing them. A source option recorded as ignored is accepted only at the exact listed value.

Update the Actor slug separately. Then compare a small dataset before moving downstream automations: the converters transform input only, and output fields, defaults, and billing units can differ. The included [input contracts](input-contracts.json) are restricted to fields the converters can emit; consult the destination Actor's full Store schema for other options.

Prices in these guides are USD as listed on December 24, 2026. Tiers are Free, Bronze (Starter), Silver (Scale), Gold (Business), Platinum, and Diamond. Compare charges for the same workload and check the current Store and [platform prices](https://apify.com/pricing) before switching.
