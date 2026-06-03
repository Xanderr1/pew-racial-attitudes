"""Verify recoding and derived variables behave as intended (incl. NaN handling)."""

import numpy as np
import pandas as pd

from conftest import requires_data
from src.cleaning import blm_support_binary, party_3way, racial_fairness_index


@requires_data
def test_analysis_frame_columns(clean):
    expected = {"weight", "age_group", "gender", "education", "race", "income",
                "region", "community_type", "party_3way", "blm_support",
                "blm_raw", "racial_fairness_index"}
    assert expected.issubset(set(clean.columns))


@requires_data
def test_blm_support_mapping(clean):
    # Support corresponds only to raw codes 1/2; Oppose to 3/4; refused -> NaN
    sub = clean.dropna(subset=["blm_support", "blm_raw"])
    sup = sub.loc[sub["blm_support"] == "Support", "blm_raw"]
    opp = sub.loc[sub["blm_support"] == "Oppose", "blm_raw"]
    assert set(sup.unique()).issubset({1, 2})
    assert set(opp.unique()).issubset({3, 4})


@requires_data
def test_refusals_are_nan_not_category(clean):
    # 'Refused' / 'DK' strings must never survive as labels
    for col in ["race", "party_3way", "education", "blm_support"]:
        vals = set(clean[col].dropna().unique())
        assert not any("refus" in str(v).lower() for v in vals)
        assert not any("no lean" in str(v).lower() for v in vals)


@requires_data
def test_fairness_index_range(clean):
    idx = clean["racial_fairness_index"].dropna()
    assert idx.min() >= 0 and idx.max() <= 6
    assert (idx == idx.round()).all(), "index should be whole counts 0-6"


def test_blm_support_handles_nan_input():
    # Unit test with synthetic data incl. NaN/refused (Rule #7)
    df = pd.DataFrame({"BLM_W126": [1, 2, 3, 4, 99, np.nan]})
    out = blm_support_binary(df)
    assert list(out) == ["Support", "Support", "Oppose", "Oppose", None, None] \
        or (out.iloc[:4].tolist() == ["Support", "Support", "Oppose", "Oppose"]
            and out.iloc[4:].isna().all())


def test_party_3way_handles_nan_input():
    df = pd.DataFrame({
        "F_PARTY_FINAL": [2, 1, 3, 4, 99, np.nan],
        "F_PARTYLN_FINAL": [99, 99, 99, 2, 99, np.nan],
    })
    out = party_3way(df)
    assert out.iloc[0] == "Dem/Lean Dem"
    assert out.iloc[1] == "Rep/Lean Rep"
    assert out.iloc[2] == "Independent"
    assert out.iloc[3] == "Dem/Lean Dem"   # 'something else' that leans Dem
    assert pd.isna(out.iloc[5])             # NaN input -> NaN


def test_fairness_index_handles_missing():
    cols = ["RACESURV28_a_W126", "RACESURV28_b_W126", "RACESURV28_c_W126",
            "RACESURV28_d_W126", "RACESURV28_f_W126", "RACESURV28_g_W126"]
    # one respondent all "Black less fairly" (=6), one with a refusal (-> NaN)
    df = pd.DataFrame([[1, 1, 1, 1, 1, 1], [1, 1, 1, 1, 1, 99]], columns=cols)
    out = racial_fairness_index(df, require_all=True)
    assert out.iloc[0] == 6
    assert pd.isna(out.iloc[1])
