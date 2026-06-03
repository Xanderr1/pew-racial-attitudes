"""
Reusable, consistently-styled plot helpers for the ATP Wave 126 analysis.

Every chart carries a Pew source attribution. All inputs are the weighted clean
DataFrame (weight column 'weight'); helpers are NaN-safe (NaN rows drop out of
the relevant base).
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import seaborn as sns

SOURCE = ("Source: Pew Research Center, American Trends Panel Wave 126, "
          "April 10–16, 2023. Estimates are survey-weighted.")

# Accessible, consistent palette
COLORS = {
    "support": "#2166AC", "oppose": "#B2182B",
    "black_unfair": "#B2182B", "equal": "#BDBDBD", "white_unfair": "#2166AC",
    "primary": "#2166AC", "accent": "#67A9CF",
}
GROUP_PALETTE = "Blues_d"


def set_style():
    """Apply the project-wide chart style. Call once at the top of a notebook."""
    sns.set_theme(style="whitegrid", context="talk", font="DejaVu Sans")
    plt.rcParams.update({
        "figure.dpi": 110,
        "axes.titleweight": "bold",
        "axes.titlesize": 14,
        "axes.labelsize": 11,
        "figure.autolayout": False,
    })


def _attribute(fig):
    """Add the Pew source line at the bottom of a figure."""
    fig.text(0.01, -0.02, SOURCE, fontsize=8, color="#555555", ha="left", va="top")


def _wpct_by_group(df, group, condition, weight="weight"):
    """Weighted % of rows meeting `condition` (boolean Series) within each `group` level."""
    sub = df.loc[df[group].notna(), [group, weight]].copy()
    sub["_c"] = condition.loc[sub.index].fillna(False).astype(float)
    num = sub.assign(wc=sub["_c"] * sub[weight]).groupby(group, observed=True)["wc"].sum()
    den = sub.groupby(group, observed=True)[weight].sum()
    return (num / den * 100)


# ---------------------------------------------------------------------------

def plot_weighted_distribution(df, col, order=None, title=None, weight="weight"):
    """Horizontal bar of the weighted distribution (%) of a categorical column."""
    from .analysis import weighted_value_counts
    dist = weighted_value_counts(df, col, weight=weight, normalize=True)
    if order:
        dist = dist.reindex([o for o in order if o in dist.index])
    fig, ax = plt.subplots(figsize=(9, max(2.5, 0.6 * len(dist) + 1.5)))
    ax.barh(dist.index[::-1], dist.values[::-1], color=COLORS["primary"])
    ax.xaxis.set_major_formatter(mticker.PercentFormatter())
    for i, v in enumerate(dist.values[::-1]):
        ax.text(v + 1, i, f"{v:.0f}%", va="center", fontsize=10)
    ax.set_title(title or col)
    ax.set_xlabel("Weighted % of U.S. adults")
    _attribute(fig)
    fig.tight_layout()
    return fig


def plot_support_by_group(df, group, condition, group_order=None,
                          title=None, xlabel="Weighted % who support BLM", weight="weight"):
    """Bar chart of a weighted % (e.g. BLM support) across levels of `group`."""
    pct = _wpct_by_group(df, group, condition, weight=weight)
    if group_order:
        pct = pct.reindex([g for g in group_order if g in pct.index])
    else:
        pct = pct.sort_values(ascending=True)
    fig, ax = plt.subplots(figsize=(9, max(2.5, 0.6 * len(pct) + 1.5)))
    ax.barh(pct.index, pct.values, color=COLORS["primary"])
    ax.xaxis.set_major_formatter(mticker.PercentFormatter())
    ax.set_xlim(0, 100)
    for i, v in enumerate(pct.values):
        ax.text(v + 1, i, f"{v:.0f}%", va="center", fontsize=10)
    ax.set_title(title or f"by {group}")
    ax.set_xlabel(xlabel)
    _attribute(fig)
    fig.tight_layout()
    return fig


def plot_stacked_domains(df, domain_cols, labels, weight="weight", title=None):
    """
    Horizontal 100% stacked bar: for each treatment domain, the weighted share
    saying Black treated less fairly (1) / equally (3) / White less fairly (2).
    """
    rows = []
    for c in domain_cols:
        sub = df.loc[df[c].notna(), [c, weight]]
        tot = sub[weight].sum()
        rows.append({
            "domain": labels.get(c, c),
            "Black treated less fairly": sub.loc[sub[c] == 1, weight].sum() / tot * 100,
            "Both treated equally":      sub.loc[sub[c] == 3, weight].sum() / tot * 100,
            "White treated less fairly": sub.loc[sub[c] == 2, weight].sum() / tot * 100,
        })
    m = pd.DataFrame(rows).set_index("domain")
    m = m.sort_values("Black treated less fairly")
    fig, ax = plt.subplots(figsize=(11, 0.7 * len(m) + 2))
    left = np.zeros(len(m))
    colmap = {"Black treated less fairly": COLORS["black_unfair"],
              "Both treated equally": COLORS["equal"],
              "White treated less fairly": COLORS["white_unfair"]}
    for cat in ["Black treated less fairly", "Both treated equally", "White treated less fairly"]:
        ax.barh(m.index, m[cat], left=left, label=cat, color=colmap[cat])
        for i, (v, l) in enumerate(zip(m[cat], left)):
            if v >= 7:
                ax.text(l + v / 2, i, f"{v:.0f}", va="center", ha="center",
                        color="white", fontsize=9, fontweight="bold")
        left += m[cat].values
    ax.set_xlim(0, 100)
    ax.xaxis.set_major_formatter(mticker.PercentFormatter())
    ax.set_title(title or "Views on treatment of Black vs. White people, by domain")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.25), ncol=3, fontsize=9, frameon=False)
    _attribute(fig)
    fig.tight_layout()
    return fig


def plot_heatmap(matrix: pd.DataFrame, title=None, fmt=".0f", cbar_label="Weighted %"):
    """Annotated heatmap (rows x cols of weighted %), e.g. descriptors by group."""
    fig, ax = plt.subplots(figsize=(1.4 * matrix.shape[1] + 3, 0.7 * matrix.shape[0] + 2))
    sns.heatmap(matrix, annot=True, fmt=fmt, cmap="Blues", ax=ax,
                cbar_kws={"label": cbar_label}, linewidths=0.5, linecolor="white")
    ax.set_title(title or "")
    ax.set_xlabel(""); ax.set_ylabel("")
    _attribute(fig)
    fig.tight_layout()
    return fig


def descriptor_heatmap_matrix(df, item_cols, item_labels, group, well_codes=(1, 2),
                              group_order=None, weight="weight"):
    """
    Build a (item x group) matrix of weighted % saying the item describes BLM
    'well' (codes 1-2 = extremely/very well), for the descriptor heatmap.
    """
    data = {}
    for c in item_cols:
        cond = df[c].isin(well_codes)
        data[item_labels.get(c, c)] = _wpct_by_group(df, group, cond, weight=weight)
    m = pd.DataFrame(data).T  # rows = items, cols = groups
    if group_order:
        m = m[[g for g in group_order if g in m.columns]]
    return m
