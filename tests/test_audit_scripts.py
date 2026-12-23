"""Unit tests for manuscript QA audit and metadata switching scripts."""

from __future__ import annotations

import unittest

from scripts.apply_metadata import apply_profile_to_text
from scripts.audit_manuscript import audit_text
from src.utils import REPO_ROOT, load_yaml


class TestAuditAndMetadataScripts(unittest.TestCase):
    def setUp(self) -> None:
        self.rules = load_yaml(REPO_ROOT / "config" / "audit_rules.yaml")
        self.profiles = load_yaml(REPO_ROOT / "config" / "manuscript_metadata.yaml")

    def test_audit_passes_clean_anonymous_text(self) -> None:
        doc = """---
title: "Sample Study"
abstract: |
  This study examines remote-work intensity across empirical studies published between 2005 and 2026.
---

# Introduction

Empirical estimates vary across voluntary hybrid and mandatory full-remote arrangements.
"""
        report = audit_text(doc, self.rules, check_anonymized=True)
        self.assertTrue(report["passed"])
        self.assertEqual(report["issue_count"], 0)

    def test_audit_detects_placeholder_cliche_and_leak(self) -> None:
        doc = """---
title: "Sample Study"
abstract: "Short abstract."
---

# Introduction

TODO: We delve into this groundbreaking topic by Koichi Yamane.
"""
        report = audit_text(doc, self.rules, check_anonymized=True)
        self.assertFalse(report["passed"])
        categories = {item["category"] for item in report["issues"]}
        self.assertIn("placeholder", categories)
        self.assertIn("ai_cliche", categories)
        self.assertIn("anonymization", categories)

    def test_apply_metadata_switches_profiles(self) -> None:
        doc = """---
title: "Sample Study"
subtitle: "Old"
author:
  - name: "Koichi Yamane"
---

# Introduction

Body text.
"""
        anon = apply_profile_to_text(doc, self.profiles["anonymous"])
        self.assertNotIn("Koichi Yamane", anon)
        self.assertIn("Anonymized for Peer Review", anon)

        cam = apply_profile_to_text(anon, self.profiles["camera_ready"])
        self.assertIn("Koichi Yamane", cam)
        self.assertIn("0009-0007-8227-5727", cam)


if __name__ == "__main__":
    unittest.main()
