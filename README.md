# wfh-intensity-retention-meta

**Does Work-From-Home Intensity Drive Divergent Effects on Retention, Job Satisfaction, and Work-Family Conflict? A Multilevel Meta-Analysis Integrated with Cross-National Remote-Work Open Data**

ハイブリッド勤務とフルリモート勤務は離職意図・職務満足・ワークファミリー葛藤に異なる効果をもたらすか：在宅勤務強度を軸とした多層メタ分析と欧米公開パネルデータの統合検証

* **Origin Archive**: [`netch-git/paper-idea-archive`](https://github.com/netch-git/paper-idea-archive) (`004`)
* **Base Constitution**: [`netch-git/paper-template`](https://github.com/netch-git/paper-template)

---

## Overview

This repository houses a reproducible, zero-survey / zero-experiment research pipeline combining:
1. **PRISMA 2020 Three-Level Meta-Analysis & Meta-Regression** (`metafor` + `clubSandwich` CR2 RVE): Synthesizing empirical studies (2005–2026) comparing hybrid work (1–3 days/week) and fully remote work (4–5 days/week) on retention/turnover intention, job satisfaction, work-family conflict (WFC), and work stress across forced (2020–2021) vs. voluntary/RTO (2022–2026) eras and Western vs. East Asian contexts.
2. **Cross-Level Open Data Integration**: Merging primary study effect sizes (by country and data collection year) with **Eurostat `lfsa_ehomp`** (annual European remote-work prevalence) and **WFH Research SWAA** (monthly U.S. WFH rates, desired days, and employer plans) to test the remote-work normalization/dilution hypothesis.

## Target Journals (Subscription Hybrid / Zero-APC Track)

1. **Journal of Applied Psychology / Human Resource Management Review** (APA / Hybrid OA, $0 subscription track)
2. **Technological Forecasting and Social Change / Journal of Business Research** (Elsevier / Hybrid OA, $0 subscription track)
3. **Social Science Japan Journal** (Oxford Academic / Hybrid OA, $0 subscription track)

## Open Data Sources

* **Eurostat (`lfsa_ehomp`)**: [Eurostat Data Browser – lfsa_ehomp](https://ec.europa.eu/eurostat/databrowser/view/lfsa_ehomp/default/table)
* **U.S. Survey of Working Arrangements and Attitudes (SWAA / WFH Research)**: [WFH Research – Data Download](https://wfhresearch.com/data/)
* **OpenAlex API / Semantic Scholar / PubMed / Crossref / J-STAGE / PsyArXiv** (zero-cost bibliographic retrieval)

## Repository Layout

```text
wfh-intensity-retention-meta/
├── GEMINI.md                  # Research & reproducibility constitution
├── CITATION.cff               # Software & citation metadata
├── config/
│   └── search_config.yaml     # Externalized PRISMA query, PICOS & open-data config
├── protocol/
│   └── proposal.md            # Full research proposal & OSF pre-registration draft
├── src/                       # Numbered reproducible pipeline scripts (01_*, 02_*, ...)
├── scripts/                   # Helper & metadata scripts
├── audited_outputs/
│   ├── figures/               # Publication-ready 300 DPI figures
│   └── tables/                # Audited CSV summary tables
├── manuscript/
│   ├── _quarto.yml
│   └── manuscript.qmd         # Single-source manuscript (docx / pdf / tex)
└── tests/
    └── test_smoke.py          # Repository & compliance smoke tests
```

## Setup & Verification

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 -m unittest discover -s tests -v
```
