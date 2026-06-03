"""
Load and inspect the Pew ATP Wave 126 SPSS (.sav) file.

The .sav embeds two kinds of metadata we rely on throughout the project:
  - variable labels  : variable name -> survey question text
  - value labels      : variable name -> {numeric code -> response option text}

Nothing here hard-codes a filename; `find_sav` auto-detects the .sav in data/raw/
so the code works regardless of the exact name Pew ships.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import pandas as pd
import pyreadstat

# Project root = two levels up from this file (src/ -> project root)
PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"

# The single survey weight for ATP Wave 126 (confirmed from the .sav metadata).
WEIGHT_COL = "WEIGHT_W126"


def find_sav(raw_dir: Path = RAW_DIR) -> Path:
    """
    Locate the ATP .sav file anywhere under data/raw/ (Pew ships it inside a
    subfolder). Raises a clear error if it's missing.
    """
    matches = sorted(Path(raw_dir).rglob("*.sav"))
    if not matches:
        raise FileNotFoundError(
            f"No .sav file found under {raw_dir}. Download the ATP Wave 126 ZIP "
            "from https://www.pewresearch.org/dataset/american-trends-panel-wave-126/ "
            "and extract it into data/raw/ (see data/README.md)."
        )
    return matches[0]


def load_sav(path: Optional[Path] = None):
    """
    Load the .sav into a DataFrame plus its pyreadstat metadata object.

    Returns:
        (df, meta) where df is the raw response DataFrame (numeric codes) and
        meta exposes .column_names_to_labels and .variable_value_labels.
    """
    sav_path = Path(path) if path is not None else find_sav()
    df, meta = pyreadstat.read_sav(str(sav_path))
    return df, meta


def variable_labels(meta) -> dict[str, str]:
    """Return {variable_name: question_text}. Missing labels come back as ''."""
    return {col: (meta.column_names_to_labels.get(col) or "") for col in meta.column_names}


def value_labels(meta) -> dict[str, dict]:
    """Return {variable_name: {code: response_label}} for variables that have them."""
    return dict(meta.variable_value_labels)


def variable_dictionary(df: pd.DataFrame, meta) -> pd.DataFrame:
    """
    Build a tidy variable dictionary: one row per variable with its question
    text, dtype, number of non-null responses, and a compact preview of its
    value labels. Useful for `data/processed/variable_dictionary.csv`.
    """
    labels = variable_labels(meta)
    vlabels = value_labels(meta)
    rows = []
    for col in df.columns:
        codes = vlabels.get(col)
        # Compact "1=Strongly support; 2=Somewhat support; ..." preview
        if codes:
            preview = "; ".join(f"{int(k) if float(k).is_integer() else k}={v}"
                                for k, v in codes.items())
        else:
            preview = ""
        rows.append({
            "variable": col,
            "question_text": labels.get(col, ""),
            "dtype": str(df[col].dtype),
            "n_nonnull": int(df[col].notna().sum()),
            "n_unique": int(df[col].nunique(dropna=True)),
            "value_labels": preview,
        })
    return pd.DataFrame(rows)
