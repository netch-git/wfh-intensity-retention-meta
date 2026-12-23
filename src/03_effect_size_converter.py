"""03: Validate extracted study coding table and convert effect sizes to Fisher's z.

Supports input metrics: r, fisher_z, cohens_d, hedges_g, t_stat, f_stat.
Outputs standardized yi (Fisher's z) and vi (sampling variance) for meta-analysis.
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path

import numpy as np
import pandas as pd

from src.utils import REPO_ROOT, load_yaml, validate_coding_dataframe


def r_to_fisher_z(r: float, n: float) -> tuple[float, float]:
    """Convert Pearson's r and sample size n to Fisher's z and variance."""
    if n <= 3:
        raise ValueError(f"Sample size must be > 3 for Fisher's z variance, got {n}.")
    r_clipped = max(-0.999999, min(0.999999, float(r)))
    z = 0.5 * math.log((1.0 + r_clipped) / (1.0 - r_clipped))
    vi = 1.0 / (float(n) - 3.0)
    return z, vi


def d_to_r(d: float, n1: float | None = None, n2: float | None = None) -> float:
    """Convert Cohen's d / Hedges' g to correlation r (exact unequal-n factor if given)."""
    if n1 is not None and n2 is not None and n1 > 0 and n2 > 0:
        n = n1 + n2
        a = (n * n) / (n1 * n2)
    else:
        a = 4.0
    return float(d) / math.sqrt(float(d) ** 2 + a)


def hedges_j(df: float) -> float:
    """Exact/standard small-sample correction factor J(df) for Hedges' g."""
    if df <= 1:
        return 1.0
    return 1.0 - 3.0 / (4.0 * df - 1.0)


def convert_row_to_fisher_z(row: pd.Series) -> tuple[float, float, float]:
    """Convert a single coded effect size row to (r_equiv, fisher_z, vi)."""
    metric = str(row["effect_metric"]).strip()
    val = float(row["effect_value"])
    n = float(row["sample_size"])
    n1 = float(row["n_treatment"]) if pd.notna(row.get("n_treatment")) else None
    n2 = float(row["n_control"]) if pd.notna(row.get("n_control")) else None

    if metric == "r":
        r = val
    elif metric == "fisher_z":
        r = math.tanh(val)
        return r, val, 1.0 / (n - 3.0) if n > 3 else float("nan")
    elif metric == "cohens_d":
        g = val * hedges_j(n - 2.0)
        r = d_to_r(g, n1=n1, n2=n2)
    elif metric == "hedges_g":
        r = d_to_r(val, n1=n1, n2=n2)
    elif metric == "t_stat":
        df = n - 2.0
        if df <= 0:
            raise ValueError(f"Invalid df={df} for t_stat conversion.")
        sign = 1.0 if val >= 0 else -1.0
        r = sign * math.sqrt((val ** 2) / (val ** 2 + df))
    elif metric == "f_stat":
        if val < 0 or n <= 2:
            raise ValueError(f"Invalid F={val} or n={n} for f_stat conversion.")
        r = math.sqrt(val / (val + (n - 2.0)))
    else:
        raise ValueError(f"Unsupported effect_metric: {metric}")

    z, vi = r_to_fisher_z(r, n)
    return r, z, vi


def convert_dataframe(df: pd.DataFrame, schema_path: Path | None = None) -> pd.DataFrame:
    """Validate coding DataFrame and append r_equiv, yi (Fisher's z), vi, sei columns."""
    if schema_path is not None:
        schema = load_yaml(schema_path)
        errors = validate_coding_dataframe(df, schema)
        if errors:
            raise ValueError("Coding schema validation failed:\n- " + "\n- ".join(errors))

    out = df.copy()
    converted = out.apply(convert_row_to_fisher_z, axis=1)
    out["r_equiv"] = [c[0] for c in converted]
    out["yi"] = [c[1] for c in converted]
    out["vi"] = [c[2] for c in converted]
    out["sei"] = np.sqrt(out["vi"].astype(float))
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate coding CSV and compute Fisher's z effect sizes.")
    parser.add_argument("--input", type=Path, required=True, help="Input coding CSV path.")
    parser.add_argument(
        "--schema",
        type=Path,
        default=REPO_ROOT / "config" / "coding_schema.yaml",
        help="YAML coding schema path.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=REPO_ROOT / "data" / "processed" / "effect_sizes.csv",
    )
    args = parser.parse_args()

    df = pd.read_csv(args.input)
    converted = convert_dataframe(df, schema_path=args.schema)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    converted.to_csv(args.output, index=False)
    print(f"Converted {len(converted)} effect sizes -> {args.output}")


if __name__ == "__main__":
    main()
