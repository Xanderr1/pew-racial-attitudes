"""Shared pytest fixtures. Tests that need the .sav skip gracefully if it's absent."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.data_loader import find_sav, load_sav  # noqa: E402
from src.cleaning import build_analysis_frame    # noqa: E402


def _sav_available() -> bool:
    try:
        find_sav()
        return True
    except FileNotFoundError:
        return False


requires_data = pytest.mark.skipif(
    not _sav_available(),
    reason="ATP W126 .sav not present in data/raw/ (see data/README.md)",
)


@pytest.fixture(scope="session")
def raw():
    df, meta = load_sav()
    return df, meta


@pytest.fixture(scope="session")
def clean(raw):
    df, meta = raw
    return build_analysis_frame(df, meta)
