"""Verify DOIs against the Crossref REST API before adding records to references.bib."""

from __future__ import annotations

import argparse
import json
import re
from typing import Any

import requests

CROSSREF_API = "https://api.crossref.org/works/"


def verify_doi(doi: str, timeout: int = 20) -> dict[str, Any]:
    """Query Crossref API for a single DOI and return normalized metadata."""
    clean_doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", doi.strip())
    resp = requests.get(f"{CROSSREF_API}{clean_doi}", timeout=timeout)
    if resp.status_code == 404:
        return {"doi": clean_doi, "exists": False}
    resp.raise_for_status()
    msg = resp.json().get("message", {})
    authors = [
        f"{a.get('family', '')}, {a.get('given', '')}".strip(", ")
        for a in msg.get("author", [])
    ]
    title_list = msg.get("title", [])
    year = None
    for date_key in ("published-print", "published-online", "issued"):
        parts = msg.get(date_key, {}).get("date-parts", [])
        if parts and parts[0]:
            year = parts[0][0]
            break
    container = msg.get("container-title", [])
    return {
        "doi": clean_doi,
        "exists": True,
        "title": title_list[0] if title_list else "",
        "authors": authors,
        "year": year,
        "journal": container[0] if container else "",
        "volume": msg.get("volume", ""),
        "issue": msg.get("issue", ""),
        "page": msg.get("page", ""),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify one or more DOIs via Crossref API.")
    parser.add_argument("dois", nargs="+", help="DOIs (bare or full doi.org URLs) to verify.")
    args = parser.parse_args()
    results = [verify_doi(d) for d in args.dois]
    print(json.dumps(results, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
