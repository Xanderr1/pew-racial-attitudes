"""Verify the .sav loads and exposes the expected structure."""

from conftest import requires_data
from src.data_loader import WEIGHT_COL


@requires_data
def test_shape_matches_published_sample(raw):
    df, _ = raw
    assert df.shape[0] == 5073, "Pew published n = 5,073 respondents"
    assert df.shape[1] == 134


@requires_data
def test_weight_column_present_and_complete(raw):
    df, _ = raw
    assert WEIGHT_COL in df.columns
    assert df[WEIGHT_COL].notna().all(), "every respondent should have a weight"
    assert (df[WEIGHT_COL] > 0).all()


@requires_data
def test_key_variables_exist(raw):
    df, meta = raw
    for col in ["BLM_W126", "F_RACETHNMOD", "F_PARTYSUM_FINAL", "F_AGECAT"]:
        assert col in df.columns
        assert col in meta.variable_value_labels, f"{col} should carry value labels"


@requires_data
def test_blm_value_labels(raw):
    _, meta = raw
    labels = meta.variable_value_labels["BLM_W126"]
    assert labels[1.0] == "Strongly support"
    assert labels[4.0] == "Strongly oppose"
    assert labels[99.0] == "Refused"
