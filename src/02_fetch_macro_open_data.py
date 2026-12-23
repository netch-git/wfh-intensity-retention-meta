"""02: Fetch macro remote-work open data (Eurostat lfsa_ehomp & WFH Research SWAA).

Reads source URLs and merge-key specifications from config/search_config.yaml.
Saves raw snapshots to data/raw/ and emits clean panel CSVs to data/processed/.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any

import pandas as pd
import requests

from src.utils import REPO_ROOT, load_yaml

EUROSTAT_API_URL = (
    "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/lfsa_ehomp"
)
EUROSTAT_DEFAULT_PARAMS = {
    "format": "JSON",
    "lang": "EN",
    "unit": "PC",
    "age": "Y15-64",
    "sex": "T",
    "wstatus": "EMP",
}


def parse_eurostat_jsonstat(payload: dict[str, Any]) -> pd.DataFrame:
    """Convert a Eurostat JSON-stat 2.0 payload into a tidy country-year DataFrame."""
    dims = payload.get("id", [])
    sizes = payload.get("size", [])
    dim_meta = payload.get("dimension", {})
    values = payload.get("value", {})

    if not dims or not sizes or not values:
        return pd.DataFrame(columns=["geo", "time", "frequenc", "value"])

    index_maps: dict[str, dict[int, str]] = {}
    for d in dims:
        cat = dim_meta.get(d, {}).get("category", {}).get("index", {})
        index_maps[d] = {int(pos): code for code, pos in cat.items()}

    strides: list[int] = [1] * len(sizes)
    for i in range(len(sizes) - 2, -1, -1):
        strides[i] = strides[i + 1] * sizes[i + 1]

    rows: list[dict[str, Any]] = []
    for flat_key, val in values.items():
        idx = int(flat_key)
        row: dict[str, Any] = {"value": val}
        rem = idx
        for dim_name, stride in zip(dims, strides):
            pos, rem = divmod(rem, stride)
            row[dim_name] = index_maps[dim_name].get(pos, str(pos))
        rows.append(row)

    df = pd.DataFrame(rows)
    if "time" in df.columns:
        df["data_collection_year"] = pd.to_numeric(df["time"], errors="coerce")
    return df


def fetch_eurostat_lfsa_ehomp(output_dir: Path, dry_run: bool = False) -> dict[str, Any]:
    """Download Eurostat lfsa_ehomp snapshot and parse to tidy CSV."""
    raw_path = output_dir / "raw" / "eurostat_lfsa_ehomp.json"
    processed_path = output_dir / "processed" / "eurostat_lfsa_ehomp.csv"
    meta_path = output_dir / "raw" / "eurostat_lfsa_ehomp_meta.json"

    if dry_run:
        return {
            "source": "eurostat_lfsa_ehomp",
            "api_url": EUROSTAT_API_URL,
            "params": EUROSTAT_DEFAULT_PARAMS,
            "raw_path": str(raw_path),
            "processed_path": str(processed_path),
        }

    raw_path.parent.mkdir(parents=True, exist_ok=True)
    processed_path.parent.mkdir(parents=True, exist_ok=True)

    resp = requests.get(EUROSTAT_API_URL, params=EUROSTAT_DEFAULT_PARAMS, timeout=60)
    resp.raise_for_status()
    payload = resp.json()

    raw_path.write_text(json.dumps(payload), encoding="utf-8")
    df = parse_eurostat_jsonstat(payload)
    df.to_csv(processed_path, index=False)

    meta = {
        "source": "Eurostat lfsa_ehomp",
        "url": EUROSTAT_API_URL,
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "rows": int(len(df)),
        "updated": payload.get("updated"),
    }
    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return meta


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch macro remote-work open data.")
    parser.add_argument("--config", type=Path, default=REPO_ROOT / "config" / "search_config.yaml")
    parser.add_argument("--source", choices=["eurostat", "all"], default="eurostat")
    parser.add_argument("--data-dir", type=Path, default=REPO_ROOT / "data")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    _ = load_yaml(args.config)
    summary: dict[str, Any] = {}
    if args.source in ("eurostat", "all"):
        summary["eurostat"] = fetch_eurostat_lfsa_ehomp(args.data_dir, dry_run=args.dry_run)
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
