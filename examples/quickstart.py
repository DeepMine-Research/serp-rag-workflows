"""Print a Google Search or static Markdown dataset as a JSON array."""
import argparse
import json
from pathlib import Path

from apify_http import run_actor


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("example", choices=("search", "crawl"), nargs="?", default="search")
    args = parser.parse_args()
    actor, file = {
        "search": ("deepmine/google-search-scraper", "google-search-rank.json"),
        "crawl": ("deepmine/website-content-crawler", "crawl-markdown.json"),
    }[args.example]
    payload = json.loads(Path(__file__).with_name(file).read_text(encoding="utf-8"))
    print(json.dumps(run_actor(actor, payload), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
