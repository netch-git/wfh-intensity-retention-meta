"""Apply anonymous or camera-ready author metadata to manuscript/manuscript.qmd."""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent


def apply_profile_to_text(text: str, profile: dict[str, Any]) -> str:
    """Update author and subtitle fields in the YAML frontmatter."""
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, flags=re.DOTALL)
    if not match:
        raise ValueError("Manuscript does not contain valid YAML frontmatter.")

    meta = yaml.safe_load(match.group(1)) or {}
    body = match.group(2)

    if "subtitle" in profile:
        meta["subtitle"] = profile["subtitle"]
    if "authors" in profile:
        meta["author"] = profile["authors"]

    new_frontmatter = yaml.safe_dump(meta, sort_keys=False, allow_unicode=True).strip()
    return f"---\n{new_frontmatter}\n---\n{body}"


def main() -> None:
    parser = argparse.ArgumentParser(description="Switch manuscript metadata between anonymous and camera_ready.")
    parser.add_argument("--mode", choices=["anonymous", "camera_ready"], required=True)
    parser.add_argument("--manuscript", type=Path, default=REPO_ROOT / "manuscript" / "manuscript.qmd")
    parser.add_argument("--metadata", type=Path, default=REPO_ROOT / "config" / "manuscript_metadata.yaml")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    profiles = yaml.safe_load(args.metadata.read_text(encoding="utf-8")) or {}
    if args.mode not in profiles:
        raise ValueError(f"Profile '{args.mode}' not found in {args.metadata}")

    text = args.manuscript.read_text(encoding="utf-8")
    updated = apply_profile_to_text(text, profiles[args.mode])
    if args.dry_run:
        print(updated[:600])
        return

    args.manuscript.write_text(updated, encoding="utf-8")
    print(f"Applied '{args.mode}' metadata to {args.manuscript}")


if __name__ == "__main__":
    main()
