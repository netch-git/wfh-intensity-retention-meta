"""01: Structured OpenAlex API retrieval (filter + select) for PRISMA screening.

Reads query parameters, publication year range, and pilot/full mode from
config/search_config.yaml. Uses OPENALEX_API_KEY and optional OPENALEX_MAILTO
from environment variables (never hardcoded).
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from typing import Any

import requests

from src.utils import REPO_ROOT, load_yaml

OPENALEX_WORKS_URL = "https://api.openalex.org/works"
DEFAULT_SELECT_FIELDS = [
    "id",
    "doi",
    "title",
    "publication_year",
    "type",
    "authorships",
    "primary_location",
    "cited_by_count",
    "open_access",
]


def build_openalex_filter(config: dict[str, Any]) -> str:
    """Build a structured OpenAlex filter string from search_config.yaml."""
    lit = config.get("literature_search", {})
    year_min = int(lit.get("publication_year_min", 2005))
    year_max = int(lit.get("publication_year_max", 2026))
    terms = lit.get("query_terms", {})

    intervention = terms.get("intervention", ["remote work", "work from home", "hybrid work"])
    outcome = terms.get("outcome", ["job satisfaction", "turnover", "retention"])

    def _clean_phrase(term: str) -> str:
        return term.replace("*", "").strip()

    intervention_expr = "|".join(f'"{_clean_phrase(t)}"' for t in intervention)
    outcome_expr = "|".join(f'"{_clean_phrase(t)}"' for t in outcome)
    return (
        f"publication_year:{year_min}-{year_max},"
        f"type:article,"
        f"title_and_abstract.search:({intervention_expr}),"
        f"title_and_abstract.search:({outcome_expr})"
    )


def build_request_params(
    config: dict[str, Any],
    *,
    per_page: int = 20,
    cursor: str = "*",
) -> dict[str, str | int]:
    """Construct OpenAlex API query parameters with filter and minimal select."""
    params: dict[str, str | int] = {
        "filter": build_openalex_filter(config),
        "select": ",".join(DEFAULT_SELECT_FIELDS),
        "per-page": per_page,
        "cursor": cursor,
    }
    api_key = os.getenv("OPENALEX_API_KEY", "").strip()
    if api_key:
        params["api_key"] = api_key
    mailto = os.getenv("OPENALEX_MAILTO", "").strip()
    if mailto:
        params["mailto"] = mailto
    return params


def fetch_openalex(
    config_path: Path,
    *,
    mode: str | None = None,
    max_records: int | None = None,
    output_path: Path | None = None,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Run pilot or full OpenAlex retrieval and save JSONL output to data/raw/."""
    config = load_yaml(config_path)
    effective_mode = mode or config.get("project", {}).get("mode", "pilot")
    target_limit = max_records if max_records is not None else (20 if effective_mode == "pilot" else 2000)

    out_file = output_path or (REPO_ROOT / "data" / "raw" / f"openalex_{effective_mode}.jsonl")
    params = build_request_params(config, per_page=min(200, target_limit))

    if dry_run:
        return {
            "endpoint": OPENALEX_WORKS_URL,
            "mode": effective_mode,
            "target_limit": target_limit,
            "output_path": str(out_file),
            "params_preview": {k: v for k, v in params.items() if k != "api_key"},
        }

    out_file.parent.mkdir(parents=True, exist_ok=True)
    collected = 0
    cursor = "*"

    with out_file.open("w", encoding="utf-8") as fh:
        while collected < target_limit and cursor:
            page_size = min(200, target_limit - collected)
            req_params = dict(params)
            req_params["per-page"] = page_size
            req_params["cursor"] = cursor
            resp = requests.get(OPENALEX_WORKS_URL, params=req_params, timeout=30)
            if not resp.ok:
                safe_msg = f"OpenAlex API request failed with HTTP {resp.status_code}"
                if resp.status_code == 401:
                    safe_msg += " (invalid or unauthorized OPENALEX_API_KEY)."
                elif resp.status_code == 429:
                    safe_msg += " (rate limited; set a valid OPENALEX_API_KEY)."
                raise RuntimeError(safe_msg)
            payload = resp.json()
            results = payload.get("results", [])
            if not results:
                break
            for item in results:
                fh.write(json.dumps(item, ensure_ascii=False) + "\n")
                collected += 1
                if collected >= target_limit:
                    break
            cursor = payload.get("meta", {}).get("next_cursor")

    return {
        "endpoint": OPENALEX_WORKS_URL,
        "mode": effective_mode,
        "collected": collected,
        "output_path": str(out_file),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch structured bibliographic records from OpenAlex API.")
    parser.add_argument("--config", type=Path, default=REPO_ROOT / "config" / "search_config.yaml")
    parser.add_argument("--mode", choices=["pilot", "full"], default=None)
    parser.add_argument("--max-records", type=int, default=None)
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--dry-run", action="store_true", help="Print structured query parameters without calling API.")
    args = parser.parse_args()

    result = fetch_openalex(
        args.config,
        mode=args.mode,
        max_records=args.max_records,
        output_path=args.output,
        dry_run=args.dry_run,
    )
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
