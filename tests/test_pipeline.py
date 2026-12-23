"""Unit tests for the reproducible meta-analysis pipeline in src/."""

from __future__ import annotations

import importlib
from pathlib import Path
import tempfile
import unittest

import numpy as np
import pandas as pd

from src.utils import REPO_ROOT, load_yaml

mod_01 = importlib.import_module("src.01_fetch_openalex")
mod_02 = importlib.import_module("src.02_fetch_macro_open_data")
mod_03 = importlib.import_module("src.03_effect_size_converter")
mod_04 = importlib.import_module("src.04_meta_analysis")
mod_05 = importlib.import_module("src.05_merge_macro_metareg")


class TestOpenAlexBuilder(unittest.TestCase):
    def test_dry_run_uses_structured_filter_and_select(self) -> None:
        cfg_path = REPO_ROOT / "config" / "search_config.yaml"
        res = mod_01.fetch_openalex(cfg_path, mode="pilot", dry_run=True)
        self.assertEqual(res["endpoint"], "https://api.openalex.org/works")
        self.assertEqual(res["mode"], "pilot")
        self.assertEqual(res["target_limit"], 20)
        preview = res["params_preview"]
        self.assertIn("filter", preview)
        self.assertIn("select", preview)
        self.assertNotIn("api_key", preview)
        self.assertIn("publication_year:2005-2026", preview["filter"])


class TestEurostatParser(unittest.TestCase):
    def test_parse_jsonstat_minimal(self) -> None:
        payload = {
            "id": ["geo", "time", "frequenc"],
            "size": [2, 2, 1],
            "dimension": {
                "geo": {"category": {"index": {"DE": 0, "FR": 1}}},
                "time": {"category": {"index": {"2022": 0, "2023": 1}}},
                "frequenc": {"category": {"index": {"USU": 0}}},
            },
            "value": {"0": 15.1, "1": 14.8, "2": 18.2, "3": 19.0},
        }
        df = mod_02.parse_eurostat_jsonstat(payload)
        self.assertEqual(len(df), 4)
        self.assertIn("data_collection_year", df.columns)
        de_2022 = df[(df["geo"] == "DE") & (df["time"] == "2022")]["value"].iloc[0]
        self.assertAlmostEqual(de_2022, 15.1)


class TestEffectSizeConverter(unittest.TestCase):
    def test_r_to_fisher_z(self) -> None:
        z, vi = mod_03.r_to_fisher_z(0.5, 103)
        self.assertAlmostEqual(z, 0.549306144, places=6)
        self.assertAlmostEqual(vi, 0.01, places=6)

    def test_convert_dataframe_all_metrics(self) -> None:
        df = pd.DataFrame(
            [
                {
                    "study_id": "S1", "effect_id": "E1", "authors": "A", "year": 2024,
                    "doi": "10.1/a", "iso3_country_code": "USA", "data_collection_year": 2023,
                    "region": "Western", "era": "hybrid_rto", "mandate_type": "voluntary",
                    "study_design": "rct", "wfh_category": "hybrid_low", "wfh_days_per_week": 2.0,
                    "outcome": "job_satisfaction", "effect_metric": "r", "effect_value": 0.25, "sample_size": 200,
                },
                {
                    "study_id": "S2", "effect_id": "E2", "authors": "B", "year": 2022,
                    "doi": "10.1/b", "iso3_country_code": "DEU", "data_collection_year": 2021,
                    "region": "Western", "era": "forced_covid", "mandate_type": "forced",
                    "study_design": "longitudinal", "wfh_category": "full_remote", "wfh_days_per_week": 5.0,
                    "outcome": "job_satisfaction", "effect_metric": "cohens_d", "effect_value": 0.40, "sample_size": 150,
                },
                {
                    "study_id": "S3", "effect_id": "E3", "authors": "C", "year": 2025,
                    "doi": "10.1/c", "iso3_country_code": "JPN", "data_collection_year": 2023,
                    "region": "East_Asia", "era": "hybrid_rto", "mandate_type": "voluntary",
                    "study_design": "cross_sectional", "wfh_category": "hybrid_mid", "wfh_days_per_week": 3.0,
                    "outcome": "job_satisfaction", "effect_metric": "t_stat", "effect_value": 2.5, "sample_size": 120,
                },
            ]
        )
        out = mod_03.convert_dataframe(df, schema_path=REPO_ROOT / "config" / "coding_schema.yaml")
        self.assertEqual(len(out), 3)
        self.assertTrue((out["yi"] > 0).all())
        self.assertTrue((out["vi"] > 0).all())

    def test_invalid_schema_raises(self) -> None:
        df = pd.DataFrame([{"study_id": "S1", "region": "InvalidRegion"}])
        with self.assertRaises(ValueError):
            mod_03.convert_dataframe(df, schema_path=REPO_ROOT / "config" / "coding_schema.yaml")


class TestMetaAnalysisAndMacroMerge(unittest.TestCase):
    def setUp(self) -> None:
        self.effects_df = pd.DataFrame(
            {
                "study_id": ["S1", "S1", "S2", "S3", "S4"],
                "effect_id": ["E1", "E2", "E3", "E4", "E5"],
                "outcome": ["job_satisfaction"] * 5,
                "iso3_country_code": ["DEU", "DEU", "USA", "FRA", "JPN"],
                "data_collection_year": [2022, 2022, 2023, 2024, 2023],
                "yi": [0.22, 0.18, 0.30, 0.12, 0.10],
                "vi": [0.005, 0.006, 0.004, 0.008, 0.010],
                "sei": np.sqrt([0.005, 0.006, 0.004, 0.008, 0.010]),
            }
        )

    def test_fit_random_effects_and_egger_and_loo(self) -> None:
        fit = mod_04.fit_random_effects_model(
            self.effects_df["yi"].to_numpy(),
            self.effects_df["vi"].to_numpy(),
            self.effects_df["study_id"].to_numpy(),
        )
        self.assertEqual(fit["k_effects"], 5)
        self.assertEqual(fit["n_studies"], 4)
        self.assertTrue(0.10 < fit["estimate_z"] < 0.30)
        self.assertGreaterEqual(fit["tau2"], 0.0)
        self.assertGreaterEqual(fit["I2_pct"], 0.0)

        eg = mod_04.egger_test(self.effects_df["yi"].to_numpy(), self.effects_df["vi"].to_numpy())
        self.assertIn("p_value", eg)

        loo = mod_04.leave_one_out(self.effects_df)
        self.assertEqual(len(loo), 4)

    def test_run_pipeline_writes_outputs_to_tempdir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            in_csv = tmp_path / "effects.csv"
            self.effects_df.to_csv(in_csv, index=False)
            res = mod_04.run_pipeline(in_csv, tmp_path / "tables", tmp_path / "figures", seed=42)
            self.assertEqual(res["outcomes"], 1)
            self.assertTrue((tmp_path / "tables" / "meta_summary_by_outcome.csv").is_file())
            self.assertTrue((tmp_path / "tables" / "egger_bias_tests.csv").is_file())
            self.assertTrue((tmp_path / "tables" / "leave_one_out_job_satisfaction.csv").is_file())
            self.assertTrue((tmp_path / "figures" / "funnel_job_satisfaction.png").is_file())

    def test_macro_merge_fallback_and_metareg(self) -> None:
        macro = pd.DataFrame(
            {
                "iso3_country_code": ["DEU", "USA", "FRA", "JPN"],
                "data_collection_year": [2022, 2023, 2022, 2023],
                "wfh_share_total": [24.0, 28.0, 21.0, 15.0],
            }
        )
        merged = mod_05.merge_with_macro(self.effects_df, macro, fallback_year_lag=2)
        fra_lag = merged.loc[merged["iso3_country_code"] == "FRA", "macro_year_lag"].iloc[0]
        self.assertEqual(fra_lag, 2)
        reg = mod_05.weighted_metareg_cr(merged, "wfh_share_total")
        self.assertEqual(reg["k_effects"], 5)
        self.assertEqual(reg["n_studies"], 4)
        self.assertIn("slope", reg)


if __name__ == "__main__":
    unittest.main()
