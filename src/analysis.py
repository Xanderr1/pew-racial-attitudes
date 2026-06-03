"""
Weighted survey-statistics helpers for ATP Wave 126.

All descriptive statistics in this project MUST use the survey weight, so these
helpers take a weighted DataFrame (default weight column 'weight'). Everything
is NaN-safe: rows with NaN in the variable of interest are excluded from the
relevant base, matching how survey estimates are normally reported.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def weighted_pct(df: pd.DataFrame, num_mask: pd.Series, den_mask: pd.Series,
                 weight: str = "weight") -> float:
    """Weighted percentage = sum(weight | numerator) / sum(weight | denominator) * 100."""
    den = df.loc[den_mask, weight].sum()
    if den == 0:
        return np.nan
    return df.loc[num_mask & den_mask, weight].sum() / den * 100


def weighted_value_counts(df: pd.DataFrame, col: str, weight: str = "weight",
                          normalize: bool = True) -> pd.Series:
    """
    Weighted distribution of a categorical column (NaN excluded from the base).
    Returns weighted counts, or weighted proportions (%) if normalize=True.
    """
    sub = df[[col, weight]].dropna(subset=[col])
    counts = sub.groupby(col, observed=True)[weight].sum()
    if normalize:
        counts = counts / counts.sum() * 100
    return counts.sort_values(ascending=False)


def weighted_crosstab(df: pd.DataFrame, row: str, col: str, weight: str = "weight",
                      normalize: str | None = "index") -> pd.DataFrame:
    """
    Weighted cross-tabulation of `row` x `col`.

    normalize: 'index' -> row %, 'columns' -> column %, None -> weighted counts.
    Rows with NaN in either variable are dropped.
    """
    sub = df[[row, col, weight]].dropna(subset=[row, col])
    ct = sub.pivot_table(index=row, columns=col, values=weight,
                         aggfunc="sum", fill_value=0.0, observed=True)
    if normalize == "index":
        ct = ct.div(ct.sum(axis=1), axis=0) * 100
    elif normalize == "columns":
        ct = ct.div(ct.sum(axis=0), axis=1) * 100
    return ct


def weighted_chi2(df: pd.DataFrame, row: str, col: str, weight: str = "weight"):
    """
    Chi-square test of independence on the weighted contingency table, plus
    Cramér's V effect size.

    Note: weights are scaled so the weighted N equals the unweighted N, which
    keeps the chi-square statistic on a defensible scale for a design-based
    approximation (a full design-based test would need the replicate weights,
    which ATP public files do not include).

    Returns dict with chi2, p, dof, cramers_v, n.
    """
    from scipy.stats import chi2_contingency

    sub = df[[row, col, weight]].dropna(subset=[row, col])
    table = sub.pivot_table(index=row, columns=col, values=weight,
                            aggfunc="sum", fill_value=0.0, observed=True)
    # Rescale weighted table so its total equals the unweighted respondent count
    n_unweighted = len(sub)
    table_scaled = table * (n_unweighted / table.values.sum())

    chi2, p, dof, _ = chi2_contingency(table_scaled)
    r, c = table_scaled.shape
    cramers_v = np.sqrt(chi2 / (n_unweighted * (min(r, c) - 1))) if min(r, c) > 1 else np.nan
    return {"chi2": chi2, "p": p, "dof": dof, "cramers_v": cramers_v, "n": n_unweighted}
