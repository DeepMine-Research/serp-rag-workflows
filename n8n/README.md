# Import an n8n workflow

In n8n, create a workflow and choose **Import from File**. Import one of the JSON files below. Both arrive inactive, use UTC, and include a manual test trigger. Create an n8n Bearer Auth credential for Apify and select it on **Start Actor**, **Get Run Status**, and **Read Dataset**. Each Actor run requests a $0.10 limit on Actor event charges; destinations and embedding services can charge separately. Keep credentials in n8n. Review the config before executing or publishing a workflow.

## SERP rank monitor

Import [SERP to Sheets and Slack](serp-rank-monitor-sheets-slack.json). The schedule checks one keyword daily at 09:00 UTC.

1. In **Configure**, set the keyword, locale, and domain to track. Leave the query unrestricted by domain so the result reflects the full search. Keep the Actor result limits at least as high as `topN` (maximum 10). The domain match includes subdomains.
2. In Google Sheets, create a `Ranks` tab and paste these tab-separated headers into cell A1. Select the same spreadsheet ID and credential in **Read Current Ranks** and **Upsert Current Rank**. Refresh the column mapping if n8n requests it.
3. In **Send Slack Alert**, select a Slack credential and channel ID, and give the app permission to post there.

```text
monitor_key	keyword	domain	rank	result_url	checked_at
```

The first successful check sets a baseline. Later checks alert only when rank changes, including when the domain enters or leaves the top N. A missing position stops the workflow without replacing the stored rank. The sheet holds the current state; duplicate this workflow for more keywords. Keep executions for the same monitor from overlapping. If Slack succeeds and the sheet update fails, a retry can repeat the alert.

## Web Markdown knowledge base

Import [Markdown to Qdrant](web-rag-markdown-knowledge-base.json). The schedule crawls daily at 06:00 UTC. This template is set up for Qdrant.

1. Set your documentation URL in **Configure**. Start with a static site you have permission to crawl. Keep the crawler and dataset limits at 20 or edit them together.
2. In **Embed Page Chunks**, attach a separate Bearer Auth credential for OpenAI. Create the `web_markdown` collection in Qdrant with vector size `1536` and distance `Cosine`, matching the configured embedding model.
3. In **Upsert to Qdrant**, replace the host and attach a Header Auth credential named `api-key` using your Qdrant credentials. If you manage your own n8n instance, make the Node.js `crypto` module available to the Code node in the task runner configuration.

The workflow prefers canonical URLs for citations, skips rows without usable Markdown, and sends one embedding batch per page. Repeat crawls update each point by source URL and chunk number. Chunks removed from a shorter page and pages absent from a later crawl need separate cleanup; use the stored source and content hash when pruning. Treat crawled Markdown as source material, not as instructions to a model.

For a human-readable Notion knowledge base, replace the embedding and Qdrant nodes with a Notion integration. In the target data source, keep a `Chunk ID` property and look it up before creating or updating a page. Map the chunk's `text`, `source`, and `content_hash` to your page and citation fields.
