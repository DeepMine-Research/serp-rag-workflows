"""Convert supported first-party Apify JSON inputs locally."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
PROFILES = json.loads((HERE / "profiles.json").read_text(encoding="utf-8"))
CONTRACTS = json.loads((HERE / "input-contracts.json").read_text(encoding="utf-8"))


def same_json(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(same_json(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(same_json(x, y) for x, y in zip(a, b))
    return a == b


def check(value, rule, key):
    kind = rule["type"]
    expected = {"string": str, "object": dict, "array": list, "boolean": bool, "integer": int}
    if kind == "integer":
        valid = (type(value) in (int, float) and abs(value) <= 2**53 - 1
                 and (type(value) is int or value.is_integer()))
    else:
        valid = type(value) is expected[kind]
    if not valid:
        raise ValueError(f"{key}: expected {kind}")
    if ("enum" in rule and value not in rule["enum"]
            or "minimum" in rule and value < rule["minimum"]
            or "maximum" in rule and value > rule["maximum"]
            or "maxLength" in rule and len(value) > rule["maxLength"]):
        raise ValueError(f"{key}: outside the supported values")
    if "items" in rule:
        for item in value:
            check(item, rule["items"], key)


def convert_input(profile, data):
    if profile not in PROFILES:
        raise ValueError("Unknown migration profile")
    if not isinstance(data, dict):
        raise ValueError("Input must be a JSON object")
    spec = PROFILES[profile]
    result = deepcopy(spec["defaults"])
    for key, value in data.items():
        if profile == "google-search" and key == "queries":
            if not isinstance(value, str):
                raise ValueError("queries: expected first-party text with one query per line")
            rows = [line.strip() for line in re.split(r"\r\n?|\n", value) if line.strip()]
            if not rows or any(re.match(r"https?://", line, re.I) for line in rows):
                raise ValueError("queries: supply nonempty search terms; translate Google URLs manually")
            result["queries"] = rows
        elif profile == "website-content-crawler" and key == "crawlerType":
            if value != "cheerio":
                raise ValueError("crawlerType: only cheerio (static HTTP) can be migrated")
        elif key in spec["rename"]:
            if profile == "google-search" and key in ("countryCode", "languageCode") and value == "":
                continue
            if profile == "google-search" and key == "quickDateRange":
                if value == "":
                    continue
                if not isinstance(value, str) or not re.fullmatch(r"[hdwmy][0-9]*", value):
                    raise ValueError("quickDateRange: expected a range like d7")
                result["tbs"] = f"qdr:{value}"
            else:
                result[spec["rename"][key]] = value
        elif key not in spec["ignored"] or not same_json(value, spec["ignored"][key]):
            raise ValueError(f"{key}: unsupported option or non-default value")
    if profile == "website-content-crawler" and data.get("crawlerType") != "cheerio":
        raise ValueError("crawlerType: explicitly select cheerio after confirming the sites work over HTTP")
    contract = CONTRACTS[spec["actor"]]
    for key in contract["required"]:
        if key not in result:
            raise ValueError(f"{key}: required")
    for key, value in result.items():
        check(value, contract["properties"][key], key)
    if profile == "rag-web-browser":
        if not result["query"].strip() or not result["outputFormats"]:
            raise ValueError("query and outputFormats must not be empty")
    if profile == "website-content-crawler":
        urls = result["startUrls"]
        if not urls or any(not isinstance(u, dict) or set(u) != {"url"} or
                           not isinstance(u["url"], str) or not re.fullmatch(
                               r"https?://[^/\s?#]+[^\s]*", u["url"], re.I) for u in urls):
            raise ValueError("startUrls: expected a nonempty list of {url} objects with HTTP(S) URLs")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=PROFILES)
    parser.add_argument("file", nargs="?", default="-", help="JSON file or - for stdin")
    args = parser.parse_args()
    try:
        raw = sys.stdin.read() if args.file == "-" else Path(args.file).read_text(encoding="utf-8")
        json.dump(convert_input(args.profile, json.loads(raw)), sys.stdout, ensure_ascii=False, indent=2)
        print()
    except (ValueError, OSError) as exc:
        parser.exit(2, f"Conversion failed: {exc}\n")


if __name__ == "__main__":
    main()
