"""
Recoding and derived-variable construction for ATP Wave 126.

Design notes:
  - Pew encodes "Refused" as 99 (and "DK/Refused/No lean" as 9 for the party
    summary). These are mapped to NaN, never treated as real categories.
  - Every function tolerates NaN / missing input (Rule #7): we use vectorized
    pandas ops and `.map`, which propagate NaN rather than raising.
  - Recodes are driven by the .sav's embedded value labels, not hard-coded
    strings, wherever possible.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

# Universal "Refused" code in ATP; 9 = "DK/Refused/No lean" appears only in the
# party-summary variable and is handled explicitly in party_3way().
REFUSED_CODE = 99

# The six "treated less fairly" domains (RACESURV28 battery). Item 'e' is not
# in this wave; a/b/c/d/f/g are the six asked. Domain text from the W126
# questionnaire (RACESURV28).
TREATMENT_DOMAINS = [
    "RACESURV28_a_W126", "RACESURV28_b_W126", "RACESURV28_c_W126",
    "RACESURV28_d_W126", "RACESURV28_f_W126", "RACESURV28_g_W126",
]
DOMAIN_LABELS = {
    "RACESURV28_a": "Hiring, pay & promotions",
    "RACESURV28_b": "Stores or restaurants",
    "RACESURV28_c": "Loans or mortgages",
    "RACESURV28_d": "Dealing with the police",
    "RACESURV28_f": "Voting in elections",
    "RACESURV28_g": "Seeking medical treatment",
}

# BLM2 descriptor battery (a-d) and BLMEFFECT battery (a-d). Item text from the
# W126 questionnaire.
BLM_DESCRIPTORS = ["BLM2_a_W126", "BLM2_b_W126", "BLM2_c_W126", "BLM2_d_W126"]
DESCRIPTOR_LABELS = {
    "BLM2_a": "Empowering", "BLM2_b": "Inclusive",
    "BLM2_c": "Divisive",   "BLM2_d": "Dangerous",
}
BLM_EFFECT = ["BLMEFFECT_a_W126", "BLMEFFECT_b_W126", "BLMEFFECT_c_W126", "BLMEFFECT_d_W126"]
EFFECT_LABELS = {
    "BLMEFFECT_a": "Attention to racism",
    "BLMEFFECT_b": "Improving Black lives",
    "BLMEFFECT_c": "Police accountability",
    "BLMEFFECT_d": "Improving race relations",
}

WEIGHT_COL = "WEIGHT_W126"


# ---------------------------------------------------------------------------
# Generic recoding
# ---------------------------------------------------------------------------

def refused_to_nan(s: pd.Series, codes=(REFUSED_CODE,)) -> pd.Series:
    """Return a copy of `s` with the given refusal codes set to NaN."""
    return s.where(~s.isin(codes), np.nan)


def labelize(df: pd.DataFrame, meta, col: str, drop_refused=True) -> pd.Series:
    """
    Map a numeric coded column to its SPSS value labels (strings).

    NaN-safe: `.map` leaves NaN as NaN. If drop_refused, any label that is a
    refusal/DK ("Refused", "DK/Refused/No lean") is converted to NaN.
    """
    labels = meta.variable_value_labels.get(col, {})
    out = df[col].map(labels)
    if drop_refused:
        refusal_labels = {v for v in labels.values()
                          if "refus" in v.lower() or "no lean" in v.lower()}
        if refusal_labels:
            out = out.where(~out.isin(refusal_labels), np.nan)
    return out


# ---------------------------------------------------------------------------
# Derived variables
# ---------------------------------------------------------------------------

def blm_support_binary(df: pd.DataFrame) -> pd.Series:
    """BLM_W126: {1,2} -> 'Support', {3,4} -> 'Oppose', 99/NaN -> NaN."""
    s = df["BLM_W126"]
    out = pd.Series(np.nan, index=df.index, dtype="object")
    out = out.mask(s.isin([1, 2]), "Support")
    out = out.mask(s.isin([3, 4]), "Oppose")
    return out


def age_group(df: pd.DataFrame, meta) -> pd.Series:
    """F_AGECAT already buckets to 18-29/30-49/50-64/65+; just relabel."""
    return labelize(df, meta, "F_AGECAT")


def party_3way(df: pd.DataFrame) -> pd.Series:
    """
    Collapse party identification + leaners into three groups:
      'Dem/Lean Dem', 'Rep/Lean Rep', 'Independent' (true independents, no lean).
    'Something else' / refused -> NaN.

    Uses F_PARTY_FINAL (1=Rep,2=Dem,3=Ind,4=Something else,99=Ref) and
    F_PARTYLN_FINAL (1=lean Rep, 2=lean Dem, 99=Ref).
    """
    party = df["F_PARTY_FINAL"]
    lean = df["F_PARTYLN_FINAL"]
    out = pd.Series(np.nan, index=df.index, dtype="object")
    out = out.mask(party == 2, "Dem/Lean Dem")
    out = out.mask(party == 1, "Rep/Lean Rep")
    # Independents / "something else" who lean
    out = out.mask(out.isna() & (lean == 2), "Dem/Lean Dem")
    out = out.mask(out.isna() & (lean == 1), "Rep/Lean Rep")
    # True independents (Independent, did not lean either way)
    out = out.mask(out.isna() & (party == 3), "Independent")
    return out


def racial_fairness_index(df: pd.DataFrame, domains=TREATMENT_DOMAINS,
                          require_all=True) -> pd.Series:
    """
    Count of domains (0-6) in which the respondent says Black people are treated
    less fairly than White people (code 1) across the six RACESURV28 items.

    Refusals (99) are treated as missing per item. With require_all=True the
    index is only computed for respondents who answered all six items (so the
    0-6 scale is comparable across people); others get NaN.
    """
    present = [c for c in domains if c in df.columns]
    items = df[present].apply(lambda s: refused_to_nan(s))
    less_fair = (items == 1)
    answered = items.notna().sum(axis=1)
    index = less_fair.sum(axis=1).astype("float")
    if require_all:
        index = index.where(answered == len(present), np.nan)
    else:
        index = index.where(answered > 0, np.nan)
    return index


def build_analysis_frame(df: pd.DataFrame, meta) -> pd.DataFrame:
    """
    Produce the cleaned analysis DataFrame: survey weight + readable demographic
    labels + derived variables + the raw coded columns needed downstream.
    """
    out = pd.DataFrame(index=df.index)
    out["weight"] = df[WEIGHT_COL]

    # Readable demographic labels (refusals -> NaN)
    out["age_group"] = age_group(df, meta)
    out["gender"] = labelize(df, meta, "F_GENDER")
    out["education"] = labelize(df, meta, "F_EDUCCAT")
    out["race"] = labelize(df, meta, "F_RACETHNMOD")
    out["income"] = labelize(df, meta, "F_INC_SDT1")
    out["region"] = labelize(df, meta, "F_CREGION")
    out["community_type"] = labelize(df, meta, "F_USR_SELFID")

    # Derived
    out["party_3way"] = party_3way(df)
    out["blm_support"] = blm_support_binary(df)
    out["blm_raw"] = refused_to_nan(df["BLM_W126"])
    out["racial_fairness_index"] = racial_fairness_index(df)

    # Keep the battery items (refusals -> NaN) for per-item EDA, named without
    # the _W126 suffix to match the SQL schema and label dicts.
    for c in TREATMENT_DOMAINS + BLM_DESCRIPTORS + BLM_EFFECT:
        if c in df.columns:
            out[c.replace("_W126", "")] = refused_to_nan(df[c])

    return out
