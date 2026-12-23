"""05: Merge study effect sizes with macro WFH prevalence and run meta-regression.

Implements the country-year merge (with configurable fallback year lag from
config/search_config.yaml) to test the remote-work normalization/dilution
hypothesis (RQ3).
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats

from src.utils import REPO_ROOT, load_yaml


def merge_with_macro(
    effects_df: pd.DataFrame,
    macro_df: pd.DataFrame,
    *,
    macro_value_col: str = "wfh_share_total",
    fallback_year_lag: int = 2,
) -> pd.DataFrame:
    """Merge primary study effects with macro WFH data on ISO3 + collection year.

    Falls back up to `fallback_year_lag` prior years when exact year is absent.
    """
    eff = effects_df.copy()
    mac = macro_df[["iso3_country_code", "data_collection_year", macro_value_col]].dropna(
        subset=["iso3_country_code", "data_collection_year"]
    )
    mac["data_collection_year"] = mac["data_collection_year"].astype(int)
    lookup = mac.set_index(["iso3_country_code", "data_collection_year"])[macro_value_col].to_dict()

    matched_vals: list[float] = []
    matched_lags: list[int | None] = []
    for _, row in eff.iterrows():
        iso3 = row.get("iso3_country_code")
        yr = row.get("data_collection_year")
        if pd.isna(iso3) or pd.isna(yr):
            matched_vals.append(float("nan"))
            matched_lags.append(None)
            continue
        yr_int = int(yr)
        found_val = float("nan")
        found_lag: int | None = None
        for lag in range(0, fallback_year_lag + 1):
            key = (str(iso3), yr_int - lag)
            if key in lookup:
                found_val = float(lookup[key])
                found_lag = lag
                break
        matched_vals.append(found_val)
        matched_lags.append(found_lag)

    eff[macro_value_col] = matched_vals
    eff["macro_year_lag"] = matched_lags
    return eff


def weighted_metareg_cr(
    df: pd.DataFrame,
    moderator_col: str,
    *,
    y_col: str = "yi",
    v_col: str = "vi",
    cluster_col: str = "study_id",
) -> dict[str, Any]:
    """Run inverse-variance weighted meta-regression with cluster-robust SEs."""
    sub = df.dropna(subset=[y_col, v_col, moderator_col, cluster_col]).copy()
    n = len(sub)
    if n < 3:
        raise ValueError("Need at least 3 complete observations for meta-regression.")

    y = sub[y_col].to_numpy(dtype=float)
    w = 1.0 / sub[v_col].to_numpy(dtype=float)
    x_mod = sub[moderator_col].to_numpy(dtype=float)
    X = np.column_stack([np.ones(n), x_mod])

    WX = X * w[:, None]
    bread = np.linalg.inv(X.T @ WX)
    beta = bread @ (WX.T @ y)
    resid = y - X @ beta

    clusters = sub[cluster_col].to_numpy()
    unique_clusters = np.unique(clusters)
    g = len(unique_clusters)
    meat = np.zeros((2, 2), dtype=float)
    for c in unique_clusters:
        mask = clusters == c
        score = WX[mask].T @ resid[mask]
        meat += np.outer(score, score)

    dof_scale = (g / (g - 1)) if g > 1 else 1.0
    vcov = dof_scale * bread @ meat @ bread
    se = np.sqrt(np.maximum(np.diag(vcov), 0.0))
    t_vals = beta / se
    df_t = max(g - 2, 1)
    p_vals = 2.0 * stats.t.sf(np.abs(t_vals), df=df_t)

    return {
        "moderator": moderator_col,
        "k_effects": int(n),
        "n_studies": int(g),
        "intercept": float(beta[0]),
        "intercept_se_cr": float(se[0]),
        "intercept_p": float(p_vals[0]),
        "slope": float(beta[1]),
        "slope_se_cr": float(se[1]),
        "slope_t": float(t_vals[1]),
        "slope_p": float(p_vals[1]),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Merge effect sizes with macro WFH data and run meta-regression.")
    parser.add_argument("--effects", type=Path, default=REPO_ROOT / "data" / "processed" / "effect_sizes.csv")
    parser.add_argument("--macro", type=Path, required=True)
    parser.add_argument("--macro-col", default="wfh_share_total")
    parser.add_argument("--config", type=Path, default=REPO_ROOT / "config" / "search_config.yaml")
    parser.add_argument("--output", type=Path, default=REPO_ROOT / "audited_outputs" / "tables" / "macro_metareg.csv")
    args = parser.parse_args()

    cfg = load_yaml(args.config)
    lag = int(cfg.get("macro_open_data", {}).get("fallback_year_lag", 2))
    eff = pd.read_csv(args.effects)
    mac = pd.read_csv(args.macro)
    merged = merge_with_macro(eff, mac, macro_value_col=args.macro_col, fallback_year_lag=lag)
    res = weighted_metareg_cr(merged, args.macro_col)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([res]).to_csv(args.output, index=False)
    print(res)


if __name__ == "__main__":
    main()
