"""Shared configuration, seeding, and schema validation utilities."""

from __future__ import annotations

from pathlib import Path
import random
from typing import Any

import numpy as np
import pandas as pd
import yaml


REPO_ROOT = Path(__file__).resolve().parent.parent


def load_yaml(path: str | Path) -> dict[str, Any]:
    """Load a YAML configuration file and return a dictionary."""
    file_path = Path(path)
    if not file_path.is_absolute():
        file_path = REPO_ROOT / file_path
    with file_path.open("r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    return data if isinstance(data, dict) else {}


def set_global_seed(seed: int) -> None:
    """Fix Python and NumPy random seeds for reproducible execution."""
    random.seed(seed)
    np.random.seed(seed)


def validate_coding_dataframe(df: pd.DataFrame, schema: dict[str, Any]) -> list[str]:
    """Validate an extracted study coding table against config/coding_schema.yaml."""
    errors: list[str] = []
    required_cols = schema.get("required_columns", [])
    missing = [col for col in required_cols if col not in df.columns]
    if missing:
        errors.append(f"Missing required columns: {', '.join(missing)}")

    allowed_values = schema.get("allowed_values", {})
    for col, allowed in allowed_values.items():
        if col not in df.columns:
            continue
        non_null = df[col].dropna().astype(str).unique().tolist()
        invalid = [val for val in non_null if val not in allowed]
        if invalid:
            errors.append(f"Invalid values in '{col}': {', '.join(invalid)}")
    return errors
