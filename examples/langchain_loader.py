"""Load cited web pages from a saved Apify dataset JSON array."""
import argparse
import json
from pathlib import Path

from web_documents import cited_pages


def load_documents(rows):
    from langchain_core.documents import Document

    return [
        Document(id=page["id"], page_content=page["text"], metadata=page["metadata"])
        for page in cited_pages(rows)
    ]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    rows = json.loads(parser.parse_args().dataset.read_text(encoding="utf-8"))
    if not isinstance(rows, list):
        parser.error("Dataset must be a JSON array.")
    for doc in load_documents(rows):
        print(json.dumps({"source": doc.metadata["source"], "id": doc.id}, ensure_ascii=False))
