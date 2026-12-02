import json
import os
from pathlib import Path
import re
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "migrations"), str(ROOT / "examples")]

from convert_input import CONTRACTS, PROFILES, check, convert_input
from web_documents import cited_pages

SCHEMA_VARS = {
    "google-search": "SERP_INPUT_SCHEMA",
    "rag-web-browser": "RAG_INPUT_SCHEMA",
    "website-content-crawler": "CRAWLER_INPUT_SCHEMA",
}
VALID_INPUTS = {
    "google-search": {
        "queries": "one\r\n two\n\nthree ", "countryCode": "us", "languageCode": "en",
        "maxPagesPerQuery": 2, "locationUule": "test-location", "includeUnfilteredResults": True,
        "quickDateRange": "d7", "mobileResults": False, "site": "example.com",
        "aiOverview": {"scrapeFullAiOverview": False}, "saveHtml": False,
    },
    "rag-web-browser": {
        "query": "https://example.com", "maxResults": 1, "outputFormats": ["html", "markdown"],
        "scrapingTool": "raw-http", "requestTimeoutSecs": 30, "htmlTransformer": "readableText",
        "removeElementsCssSelector": "nav", "maxRequestRetries": 2,
        "proxyConfiguration": {"useApifyProxy": True},
    },
    "website-content-crawler": {
        "startUrls": [{"url": "https://example.com/docs"}], "crawlerType": "cheerio",
        "maxResults": 20, "maxCrawlDepth": 0, "maxCrawlPages": 25, "useSitemaps": True,
        "useLlmsTxt": True, "onlyCrawlPagesModifiedSince": "2026-06-01",
        "includeUrlGlobs": [{"glob": "https://example.com/docs/**"}],
        "excludeUrlGlobs": [{"glob": "**/drafts/**"}], "respectRobotsTxtFile": True,
        "keepUrlFragments": False, "ignoreCanonicalUrl": False, "proxyConfiguration": {"useApifyProxy": True},
        "maxConcurrency": 10, "requestTimeoutSecs": 45, "maxRequestRetries": 2,
        "keepElementsCssSelector": "main", "removeElementsCssSelector": "nav",
        "htmlTransformer": "readableText", "saveHtml": False, "saveHtmlAsFile": False,
        "saveMarkdown": True, "saveContentTypes": "application/pdf", "saveFiles": True,
    },
}
BAD_INPUTS = {
    "google-search": [
        {"queries": " "}, {"queries": "https://www.google.com/search?q=python"},
        {"queries": "q", "aiModeSearch": {"enableAiMode": True}},
        {"queries": "q", "maxPagesPerQuery": True},
        {"queries": "q", "searchLanguage": "fr"}, {"queries": "q", "quickDateRange": "d7&x=y"},
    ],
    "rag-web-browser": [
        {"query": ""}, {"query": "q", "outputFormats": []}, {"query": "q", "outputFormats": ["pdf"]},
        {"query": "q", "maxResults": 101}, {"query": "q", "dynamicContentWaitSecs": 10},
    ],
    "website-content-crawler": [
        {"startUrls": [{"url": "https://example.com"}]},
        {"startUrls": [{"url": "https://example.com"}], "crawlerType": "playwright:firefox"},
        {"startUrls": [{"url": "https://example.com", "headers": {"X-Test": "1"}}], "crawlerType": "cheerio"},
        {"startUrls": [{"url": "file:///test"}], "crawlerType": "cheerio"},
    ],
}


def run_node(profile, data):
    return subprocess.run(
        ["node", str(ROOT / "migrations" / "convert_input.mjs"), profile],
        text=True, input=json.dumps(data), capture_output=True, check=False,
    )


def load_schema(profile):
    custom = os.environ.get(SCHEMA_VARS[profile])
    if custom:
        return json.loads(Path(custom).read_text(encoding="utf-8"))
    return CONTRACTS[PROFILES[profile]["actor"]]


def validate(data, schema):
    assert set(schema.get("required", [])) <= data.keys()
    for key, value in data.items():
        check(value, schema["properties"][key], key)


def constraints(rule):
    return {
        k: constraints(v) if k == "items" else v
        for k, v in rule.items()
        if k in {"type", "items", "enum", "minLength", "maxLength", "minimum", "maximum"}
    }


class MigrationTests(unittest.TestCase):
    def test_documented_inputs_and_expected_outputs_in_both_runtimes(self):
        for profile in PROFILES:
            with self.subTest(profile=profile):
                path = ROOT / "migrations" / f"from-apify-{profile}.md"
                before, after = [json.loads(block) for block in re.findall(
                    r"```json\n(.*?)\n```", path.read_text(encoding="utf-8"), re.S
                )]
                self.assertEqual(convert_input(profile, before), after)
                converted = run_node(profile, before)
                self.assertEqual(converted.returncode, 0, converted.stderr)
                self.assertEqual(json.loads(converted.stdout), after)
                validate(after, load_schema(profile))

    def test_exhaustive_output_keys_and_constraints(self):
        for profile, data in VALID_INPUTS.items():
            with self.subTest(profile=profile):
                actual = convert_input(profile, data)
                node = run_node(profile, data)
                self.assertEqual(node.returncode, 0, node.stderr)
                self.assertEqual(json.loads(node.stdout), actual)
                spec = CONTRACTS[PROFILES[profile]["actor"]]
                schema = load_schema(profile)
                self.assertEqual(actual.keys(), spec["properties"].keys())
                self.assertEqual(set(spec["required"]), set(schema["required"]))
                validate(actual, schema)
                for key, rule in spec["properties"].items():
                    self.assertEqual(rule, constraints(schema["properties"][key]), key)
        self.assertEqual(convert_input("google-search", VALID_INPUTS["google-search"])["queries"],
                         ["one", "two", "three"])
        self.assertEqual(convert_input("rag-web-browser", {"query": "example"})["maxResults"], 3)

    def test_reject_wrong_types_and_nonportable_controls(self):
        for profile, inputs in BAD_INPUTS.items():
            for data in inputs:
                with self.subTest(profile=profile, data=data):
                    with self.assertRaises(ValueError):
                        convert_input(profile, data)
                    node = run_node(profile, data)
                    self.assertEqual(node.returncode, 2)
                    self.assertFalse(node.stdout)
                    self.assertIn("Conversion failed", node.stderr)

    def test_example_payloads(self):
        for file, profile in {
            "google-search-rank.json": "google-search",
            "crawl-markdown.json": "website-content-crawler",
        }.items():
            path = ROOT / "examples" / file
            schema = load_schema(profile)
            if not os.environ.get(SCHEMA_VARS[profile]) and profile == "google-search":
                schema = {**schema, "properties": {
                    **schema["properties"],
                    "maxResults": {"type": "integer", "minimum": 1},
                    "resultsPerPage": {"type": "integer", "minimum": 1, "maximum": 100},
                }}
            validate(json.loads(path.read_text(encoding="utf-8")), schema)

    def test_all_json_files_parse(self):
        for path in ROOT.rglob("*.json"):
            if any(part in (".git", ".venv", "node_modules") for part in path.relative_to(ROOT).parts):
                continue
            with self.subTest(file=path.relative_to(ROOT)):
                json.loads(path.read_text(encoding="utf-8"))


class CitedPageTests(unittest.TestCase):
    def test_citations_have_stable_ids_and_skip_failed_or_duplicate_rows(self):
        rows = [
            {"url": "https://example.com/failed", "markdown": "Error", "httpStatusCode": 404},
            {"url": "https://example.com/a", "canonicalUrl": "https://example.com/docs#intro",
             "markdown": " # One ", "metadata": {"title": "One"}},
            {"url": "https://example.com/docs", "markdown": "duplicate"},
            {"url": "https://example.com/b", "markdown": None},
            {"url": "file:///tmp/b", "markdown": "invalid"},
            {"url": "https://example.com/c", "markdown": "Three", "contentHash": "reported"},
        ]
        pages = list(cited_pages(rows))
        self.assertEqual([p["metadata"]["source"] for p in pages],
                         ["https://example.com/docs", "https://example.com/c"])
        self.assertEqual(pages[0]["text"], "# One")
        self.assertEqual(pages[0]["metadata"]["title"], "One")
        self.assertEqual(pages[1]["metadata"]["content_hash"], "reported")
        updated = list(cited_pages([{"url": "https://example.com/docs", "markdown": "New"}]))[0]
        self.assertEqual(updated["id"], pages[0]["id"])
        self.assertNotEqual(updated["metadata"]["content_hash"], pages[0]["metadata"]["content_hash"])


if __name__ == "__main__":
    unittest.main()
