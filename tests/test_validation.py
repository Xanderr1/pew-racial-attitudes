"""
Verify weighted estimates reproduce Pew Research Center's published numbers
(within 1 percentage point). These are the project's integrity guardrails.

Published in "Support for the Black Lives Matter Movement Has Dropped
Considerably From Its Peak in 2020" (Pew Research Center, June 14, 2023).
"""

from conftest import requires_data
from src.analysis import weighted_pct

TOL = 1.0  # percentage points


@requires_data
def test_blm_support_overall(clean):
    sup = clean["blm_support"] == "Support"
    everyone = clean["weight"].notna()
    assert abs(weighted_pct(clean, sup, everyone) - 51) <= TOL


@requires_data
def test_blm_support_black_adults(clean):
    sup = clean["blm_support"] == "Support"
    black = clean["race"] == "Black non-Hispanic"
    assert abs(weighted_pct(clean, sup, black) - 81) <= TOL


@requires_data
def test_blm_support_democrats(clean):
    sup = clean["blm_support"] == "Support"
    dem = clean["party_3way"] == "Dem/Lean Dem"
    assert abs(weighted_pct(clean, sup, dem) - 84) <= TOL


@requires_data
def test_blm_oppose_republicans(clean):
    opp = clean["blm_support"] == "Oppose"
    rep = clean["party_3way"] == "Rep/Lean Rep"
    assert abs(weighted_pct(clean, opp, rep) - 82) <= TOL
