"""Audit manuscript/manuscript.qmd for AI cliches, placeholders, abstract length, and anonymity.

Reads rules from config/audit_rules.yaml. Exits with code 0 when clean,
or code 1 when any rule violation is found (unless --warn-only is passed).
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent


def split_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    """Split a Quarto/Markdown file into YAML frontmatter dict and body text."""
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, flags=re.DOTALL)
    if not match:
        return {}, text
    meta = yaml.safe_load(match.group(1))
    return (meta if isinstance(meta, dict) else {}), match.group(2)


def count_words(text: str) -> int:
    """Count words in plain text/markdown string."""
    return len(re.findall(r"\b[\w'-]+\b", text))


def audit_text(
    text: str,
    rules: dict[str, Any],
    *,
    check_anonymized: bool = False,
) -> dict[str, Any]:
    """Run all configured manuscript checks and return a structured report."""
    meta, body = split_frontmatter(text)
    full_text = text
    lower_body = body.lower()
    issues: list[dict[str, str]] = []

    # 1. Abstract word count
    abstract_cfg = rules.get("abstract", {})
    abstract_text = str(meta.get("abstract", "")).strip()
    abstract_words = count_words(abstract_text) if abstract_text else 0
    max_words = int(abstract_cfg.get("max_words", 250))
    if abstract_words > max_words:
        issues.append(
            {
                "category": "abstract_length",
                "severity": "error",
                "message": f"Abstract has {abstract_words} words (limit: {max_words}).",
            }
        )

    # 2. Forbidden placeholders
    for token in rules.get("forbidden_placeholders", []):
        if re.search(re.escape(token), full_text, flags=re.IGNORECASE):
            issues.append(
                {
                    "category": "placeholder",
                    "severity": "error",
                    "message": f"Unresolved placeholder found: '{token}'.",
                }
            )

    # 3. AI cliche phrases
    for phrase in rules.get("ai_cliche_phrases", []):
        if re.search(r"\b" + re.escape(phrase.lower()) + r"\b", lower_body):
            issues.append(
                {
                    "category": "ai_cliche",
                    "severity": "error",
                    "message": f"AI-cliche phrase detected: '{phrase}'.",
                }
            )

    # 4. Overclaim patterns
    for phrase in rules.get("overclaim_patterns", []):
        if re.search(r"\b" + re.escape(phrase.lower()) + r"\b", lower_body):
            issues.append(
                {
                    "category": "overclaim",
                    "severity": "error",
                    "message": f"Overclaim expression detected: '{phrase}'.",
                }
            )

    # 5. Double-blind anonymization check
    if check_anonymized:
        for token in rules.get("anonymization_forbidden_tokens", []):
            if token.lower() in full_text.lower():
                issues.append(
                    {
                        "category": "anonymization",
                        "severity": "error",
                        "message": f"Identifying token leaked in anonymous mode: '{token}'.",
                    }
                )

    return {
        "passed": len(issues) == 0,
        "abstract_words": abstract_words,
        "abstract_max_words": max_words,
        "issue_count": len(issues),
        "issues": issues,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit manuscript QMD against style and submission rules.")
    parser.add_argument("--manuscript", type=Path, default=REPO_ROOT / "manuscript" / "manuscript.qmd")
    parser.add_argument("--rules", type=Path, default=REPO_ROOT / "config" / "audit_rules.yaml")
    parser.add_argument("--check-anonymized", action="store_true")
    parser.add_argument("--warn-only", action="store_true")
    args = parser.parse_args()

    text = args.manuscript.read_text(encoding="utf-8")
    rules = yaml.safe_load(args.rules.read_text(encoding="utf-8")) or {}
    report = audit_text(text, rules, check_anonymized=args.check_anonymized)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    if not report["passed"] and not args.warn_only:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
