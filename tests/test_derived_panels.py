"""Sanity checks for the committed derived panels (DATA-01, DATA-03).

Covers the EU KLEMS panel (Task 1) and the harmonised USA panel (Task 2). Both
assertions block the single most dangerous silent bug in this phase: computing
the capital cost share as a VALUE-ADDED share (which collapses to the profit
share, ~3x-overstating the weight) instead of the GROSS-OUTPUT share.

If a derived parquet is absent (raw data could not be staged in this
environment), the corresponding test `pytest.skip`s — the panels are regenerable
from manifest + scripts (D-03), and the fetch/prep code is still exercised for
importability + syntax elsewhere.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

KLEMS_PARQUET = Path("data/derived/klems_panel.parquet")
US_PARQUET = Path("data/derived/us_panel.parquet")

EU_ISO3 = {"DEU", "ESP", "FRA", "ITA", "NLD", "GBR"}
SEVEN_ISO3 = EU_ISO3 | {"USA"}
REQUIRED_COLS = {
    "country",
    "nace_r2_code",
    "year",
    "capital_cost_share",
    "profit_share",
    "dlog_cap",
    "dlog_lab",
}


def _load(path: Path):
    pd = pytest.importorskip("pandas")
    if not path.exists():
        pytest.skip(f"{path} absent (raw data not staged in-env; regenerable per D-03)")
    return pd.read_parquet(path)


def test_klems_panel_schema_and_countries():
    df = _load(KLEMS_PARQUET)
    assert REQUIRED_COLS.issubset(df.columns), f"missing cols: {REQUIRED_COLS - set(df.columns)}"
    countries = set(df["country"].dropna().unique())
    assert countries, "KLEMS panel has no country values"
    assert countries <= EU_ISO3, f"unexpected countries: {countries - EU_ISO3}"


def test_klems_capital_cost_share_is_gross_output_share():
    df = _load(KLEMS_PARQUET)
    ccs = df["capital_cost_share"].dropna()
    assert ((ccs > 0) & (ccs < 1)).mean() > 0.95, "capital_cost_share not in (0,1)"
    med = float(ccs.median())
    # Gross-output-plausible band: discriminates the correct (VA-LAB)/GO_CP formula
    # (~0.08-0.20) from the value-added formula (~0.35-0.40, == profit share).
    assert 0.08 <= med <= 0.20, f"median capital_cost_share {med:.3f} outside gross-output band"


def test_klems_capital_cost_share_distinct_from_profit_share():
    df = _load(KLEMS_PARQUET)
    both = df[["capital_cost_share", "profit_share"]].dropna()
    assert len(both) > 0
    # The collapsed-formula bug (dividing by VA_CP) would make these equal.
    assert not np.allclose(
        both["capital_cost_share"].to_numpy(), both["profit_share"].to_numpy()
    ), "capital_cost_share == profit_share: value-added-share bug"


def test_us_panel_schema_and_share():
    df = _load(US_PARQUET)
    assert set(df["country"].dropna().unique()) == {"USA"}, "US panel must be USA-only"
    assert REQUIRED_COLS.issubset(df.columns), f"missing cols: {REQUIRED_COLS - set(df.columns)}"
    ccs = df["capital_cost_share"].dropna()
    assert ((ccs > 0) & (ccs < 1)).mean() > 0.95, "US capital_cost_share not in (0,1)"
    med = float(ccs.median())
    # US capital shares run slightly higher; still a gross-output share band.
    assert 0.08 <= med <= 0.25, f"US median capital_cost_share {med:.3f} outside band"
    both = df[["capital_cost_share", "profit_share"]].dropna()
    assert not np.allclose(
        both["capital_cost_share"].to_numpy(), both["profit_share"].to_numpy()
    ), "US capital_cost_share == profit_share: value-added-share bug"


def test_seven_country_coverage_when_both_present():
    """When both parquets are staged, the union must span the seven ISO3 set."""
    pd = pytest.importorskip("pandas")
    if not (KLEMS_PARQUET.exists() and US_PARQUET.exists()):
        pytest.skip("both derived panels required for the seven-country coverage check")
    eu = set(pd.read_parquet(KLEMS_PARQUET)["country"].dropna().unique())
    us = set(pd.read_parquet(US_PARQUET)["country"].dropna().unique())
    assert (eu | us) >= SEVEN_ISO3, f"missing: {SEVEN_ISO3 - (eu | us)}"
