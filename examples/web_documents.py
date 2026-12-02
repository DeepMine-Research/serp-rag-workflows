"""Normalize cited Markdown from either the crawler or the RAG Web Browser."""
from hashlib import sha256
from urllib.parse import urlsplit


def citation(value):
    if not isinstance(value, str):
        return None
    try:
        parts = urlsplit(value.strip())
        if parts.scheme in ("https", "http") and parts.hostname and not parts.username and not parts.password:
            return parts._replace(fragment="").geturl()
    except ValueError:
        pass
    return None


def cited_pages(rows):
    seen = set()
    for row in rows:
        if not isinstance(row, dict):
            continue
        status = row.get("httpStatusCode")
        if isinstance(status, int) and status >= 400:
            continue
        source = citation(row.get("canonicalUrl")) or citation(row.get("url"))
        markdown = row.get("markdown")
        if not source or source in seen or not isinstance(markdown, str) or not markdown.strip():
            continue
        seen.add(source)
        text = markdown.strip()
        metadata = row.get("metadata")
        title = row.get("title") or (metadata.get("title") if isinstance(metadata, dict) else None)
        content_hash = row.get("contentHash")
        yield {
            "id": sha256(source.encode("utf-8")).hexdigest(),
            "text": text,
            "metadata": {
                "source": source,
                "title": title if isinstance(title, str) else "",
                "content_hash": content_hash if isinstance(content_hash, str) and content_hash else (
                    sha256(text.encode("utf-8")).hexdigest()
                ),
            },
        }
