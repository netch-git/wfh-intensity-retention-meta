"""04: Random-effects meta-analysis, cluster-robust SEs, heterogeneity, Egger, LOO, and plots.

For full 3-level REML + CR2 RVE in R (metafor + clubSandwich), see
src/04_meta_analysis_metafor.R. This pure-Python module ensures standalone
reproducibility and automated verification even when R is not installed.
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import optimize, stats

from src.utils import REPO_ROOT, load_yaml, set_global_seed


def estimate_tau2_reml(yi: np.ndarray, vi: np.ndarray) -> float:
    """Estimate between-effect variance tau^2 via REML."""
    yi = np.asarray(yi, dtype=float)
    vi = np.asarray(vi, dtype=float)
    k = len(yi)
    if k <= 1:
        return 0.0

    def neg_reml_loglik(tau2: float) -> float:
        w = 1.0 / (vi + tau2)
        w_sum = np.sum(w)
        mu = np.sum(w * yi) / w_sum
        return 0.5 * (
            np.sum(np.log(vi + tau2))
            + math.log(w_sum)
            + np.sum(w * (yi - mu) ** 2)
        )

    upper = max(float(np.var(yi) * 10.0), float(np.max(vi) * 10.0), 1.0)
    res = optimize.minimize_scalar(neg_reml_loglik, bounds=(0.0, upper), method="bounded")
    return float(max(0.0, res.x))


def fit_random_effects_model(
    yi: np.ndarray,
    vi: np.ndarray,
    study_ids: np.ndarray | None = None,
) -> dict[str, Any]:
    """Fit random-effects meta-analysis with REML tau^2, Q/I^2, 95% PI, and CR SE."""
    yi = np.asarray(yi, dtype=float)
    vi = np.asarray(vi, dtype=float)
    k = len(yi)
    if k == 0:
        raise ValueError("Cannot fit meta-analysis on empty input.")

    # Fixed-effect Q statistic
    w_fe = 1.0 / vi
    mu_fe = float(np.sum(w_fe * yi) / np.sum(w_fe))
    q_stat = float(np.sum(w_fe * (yi - mu_fe) ** 2))
    df_q = max(k - 1, 0)
    q_pval = float(stats.chi2.sf(q_stat, df_q)) if df_q > 0 else 1.0
    i2 = float(max(0.0, (q_stat - df_q) / q_stat * 100.0)) if q_stat > 0 and df_q > 0 else 0.0

    # Random-effects REML
    tau2 = estimate_tau2_reml(yi, vi)
    w = 1.0 / (vi + tau2)
    w_sum = float(np.sum(w))
    mu = float(np.sum(w * yi) / w_sum)
    se = math.sqrt(1.0 / w_sum)

    # Cluster-robust (study-level) variance estimator (CR1/CR2 small-sample scaled)
    if study_ids is not None:
        clusters = np.asarray(study_ids)
        unique_clusters = np.unique(clusters)
        n_clusters = len(unique_clusters)
        if n_clusters > 1:
            meat = 0.0
            for c in unique_clusters:
                mask = clusters == c
                score_c = float(np.sum(w[mask] * (yi[mask] - mu)))
                meat += score_c ** 2
            cr_factor = n_clusters / (n_clusters - 1)
            cr_var = cr_factor * meat / (w_sum ** 2)
            cr_se = math.sqrt(max(cr_var, 0.0))
        else:
            cr_se = se
    else:
        n_clusters = k
        cr_se = se

    z_crit = 1.959963984540054
    ci_low = mu - z_crit * cr_se
    ci_high = mu + z_crit * cr_se

    if k > 2:
        t_crit = float(stats.t.ppf(0.975, df=max(n_clusters - 2, 1)))
        pi_half = t_crit * math.sqrt(tau2 + cr_se ** 2)
        pi_low, pi_high = mu - pi_half, mu + pi_half
    else:
        pi_low, pi_high = float("nan"), float("nan")

    z_val = mu / cr_se if cr_se > 0 else float("nan")
    p_val = float(2.0 * stats.norm.sf(abs(z_val))) if not math.isnan(z_val) else float("nan")

    return {
        "k_effects": int(k),
        "n_studies": int(n_clusters),
        "estimate_z": mu,
        "r_equiv": math.tanh(mu),
        "se_model": se,
        "se_cr": cr_se,
        "ci_low_z": ci_low,
        "ci_high_z": ci_high,
        "pi_low_z": pi_low,
        "pi_high_z": pi_high,
        "z_value": z_val,
        "p_value": p_val,
        "tau2": tau2,
        "tau": math.sqrt(tau2),
        "Q": q_stat,
        "Q_df": df_q,
        "Q_pval": q_pval,
        "I2_pct": i2,
    }


def egger_test(yi: np.ndarray, vi: np.ndarray) -> dict[str, float]:
    """Perform Egger's regression test for small-study effects."""
    yi = np.asarray(yi, dtype=float)
    sei = np.sqrt(np.asarray(vi, dtype=float))
    if len(yi) < 3:
        return {"intercept": float("nan"), "se": float("nan"), "t_value": float("nan"), "p_value": float("nan")}
    snd = yi / sei
    precision = 1.0 / sei
    res = stats.linregress(precision, snd)
    return {
        "intercept": float(res.intercept),
        "se": float(res.intercept_stderr),
        "t_value": float(res.intercept / res.intercept_stderr) if res.intercept_stderr > 0 else float("nan"),
        "p_value": float(2.0 * stats.t.sf(abs(res.intercept / res.intercept_stderr), df=len(yi) - 2))
        if res.intercept_stderr > 0
        else float("nan"),
    }


def leave_one_out(df: pd.DataFrame) -> pd.DataFrame:
    """Run study-level leave-one-out sensitivity analysis."""
    records: list[dict[str, Any]] = []
    studies = df["study_id"].unique().tolist()
    if len(studies) <= 1:
        return pd.DataFrame(columns=["omitted_study", "k_effects", "estimate_z", "r_equiv", "tau2", "I2_pct"])
    for st in studies:
        sub = df[df["study_id"] != st]
        fit = fit_random_effects_model(sub["yi"].to_numpy(), sub["vi"].to_numpy(), sub["study_id"].to_numpy())
        records.append(
            {
                "omitted_study": st,
                "k_effects": fit["k_effects"],
                "estimate_z": fit["estimate_z"],
                "r_equiv": fit["r_equiv"],
                "se_cr": fit["se_cr"],
                "tau2": fit["tau2"],
                "I2_pct": fit["I2_pct"],
            }
        )
    return pd.DataFrame(records)


def save_funnel_plot(df: pd.DataFrame, pool_est: float, out_path: Path) -> None:
    """Save a publication-ready 300 DPI contour-enhanced funnel plot."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(6.5, 5.0), dpi=300)
    sei = df["sei"].to_numpy(dtype=float) if "sei" in df.columns else np.sqrt(df["vi"].to_numpy(dtype=float))
    yi = df["yi"].to_numpy(dtype=float)

    max_se = max(float(np.max(sei)) * 1.15, 0.25)
    se_grid = np.linspace(0, max_se, 200)
    for alpha, color, label in [(0.10, "#ececec", "p < .10"), (0.05, "#d8d8d8", "p < .05"), (0.01, "#c4c4c4", "p < .01")]:
        z_a = stats.norm.isf(alpha / 2.0)
        ax.fill_betweenx(se_grid, -z_a * se_grid, z_a * se_grid, color=color, alpha=0.55, label=label)

    ax.axvline(pool_est, color="#1f4e79", linestyle="--", linewidth=1.3, label=f"Pooled z = {pool_est:.3f}")
    ax.scatter(yi, sei, color="#b22222", edgecolor="white", linewidth=0.5, s=36, zorder=4)
    ax.invert_yaxis()
    ax.set_xlabel("Effect Size (Fisher's z)")
    ax.set_ylabel("Standard Error")
    ax.set_title("Contour-Enhanced Funnel Plot")
    ax.legend(loc="upper right", fontsize=8, frameon=True)
    fig.tight_layout()
    fig.savefig(out_path, dpi=300)
    plt.close(fig)


def run_pipeline(input_csv: Path, tables_dir: Path, figures_dir: Path, seed: int = 42) -> dict[str, Any]:
    """Execute meta-analysis across outcomes and export audited tables & figures."""
    set_global_seed(seed)
    df = pd.read_csv(input_csv)
    tables_dir.mkdir(parents=True, exist_ok=True)
    figures_dir.mkdir(parents=True, exist_ok=True)

    summary_rows: list[dict[str, Any]] = []
    egger_rows: list[dict[str, Any]] = []

    for outcome, grp in df.groupby("outcome"):
        fit = fit_random_effects_model(grp["yi"].to_numpy(), grp["vi"].to_numpy(), grp["study_id"].to_numpy())
        fit["outcome"] = outcome
        summary_rows.append(fit)

        eg = egger_test(grp["yi"].to_numpy(), grp["vi"].to_numpy())
        eg["outcome"] = outcome
        egger_rows.append(eg)

        loo_df = leave_one_out(grp)
        loo_df.to_csv(tables_dir / f"leave_one_out_{outcome}.csv", index=False)
        save_funnel_plot(grp, fit["estimate_z"], figures_dir / f"funnel_{outcome}.png")

    summary_df = pd.DataFrame(summary_rows)
    egger_df = pd.DataFrame(egger_rows)
    summary_df.to_csv(tables_dir / "meta_summary_by_outcome.csv", index=False)
    egger_df.to_csv(tables_dir / "egger_bias_tests.csv", index=False)
    return {"outcomes": len(summary_rows), "tables_dir": str(tables_dir), "figures_dir": str(figures_dir)}


def main() -> None:
    parser = argparse.ArgumentParser(description="Run random-effects meta-analysis and export audited outputs.")
    parser.add_argument("--input", type=Path, default=REPO_ROOT / "data" / "processed" / "effect_sizes.csv")
    parser.add_argument("--config", type=Path, default=REPO_ROOT / "config" / "search_config.yaml")
    parser.add_argument("--tables-dir", type=Path, default=REPO_ROOT / "audited_outputs" / "tables")
    parser.add_argument("--figures-dir", type=Path, default=REPO_ROOT / "audited_outputs" / "figures")
    args = parser.parse_args()

    cfg = load_yaml(args.config)
    seed = int(cfg.get("project", {}).get("random_seed", 42))
    res = run_pipeline(args.input, args.tables_dir, args.figures_dir, seed=seed)
    print(res)


if __name__ == "__main__":
    main()
