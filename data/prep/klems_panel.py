"""EU KLEMS input panel: tidy country-sector-year analysis input (DATA-01, DATA-03).

Reads the three CQST-bundled Dec-2021 KLEMS `.dta` files (growth / national /
capital accounts) staged by data.fetch.cqst_zenodo and produces the committed
derived parquet `data/derived/klems_panel.parquet`.

Real bundle structure (verified at execution against Zenodo 14011869 — this
supersedes the plan-interface assumptions, documented as deviations):
  * The `.dta` files are Stata format v110 (Stata 7). `pandas.read_stata`
    supports 111/113/114/115/117/118/119 but NOT 110, so `_read_dta` tries
    `pandas.read_stata` first (forward-compatible for other vintages) and falls
    back to `pyreadstat.read_dta`, which reads old Stata formats.
  * "growth accounts.dta" is LONG (`nace_r2_code, geo_code, year, var, value`):
    labour compensation `LAB`, capital-services QI `CAP_QI`, labour QI `LAB_QI`
    are ROWS of `var`, pivoted to columns here.
  * "national accounts.dta" is WIDE and carries the current-price levels
    `VA_CP, GO_CP, II_CP, II_PI` (it has `COMP`, NOT `LAB` — labour compensation
    comes from the growth file).
  * The bundle CONTAINS the Netherlands (geo_code NL) — the Dec-2021 EU KLEMS
    release covers ~20 countries, not only the CQST five. NLD inputs are
    therefore sourced from this SAME bundle (same vintage, no drift), not from a
    separate Release 2025 workbook. Six EU KLEMS countries staged here:
    DE/ES/FR/IT/NL/UK -> DEU/ESP/FRA/ITA/NLD/GBR.

Constructed columns (interface, RESEARCH line ~178):
  total_cost         = GO_CP                    (gross output CP; == VA_CP + II_CP —
                                                 fallback if GO_CP missing)
  capital_cost_share = (VA_CP - LAB) / total_cost
        GROSS-OUTPUT capital cost share: capital compensation (= gross operating
        surplus = VA - labour compensation) over gross-output total cost.
        Consistent with config alpha_K_bar (~0.13). NOT divided by VA_CP — that
        collapses to the profit share (anti-bug guarded by the test).
  profit_share       = 1 - LAB / VA_CP          (DATA-03 margin-cyclicality input)
  dlog_cap           = Dlog(CAP_QI)   per (geo_code, nace_r2_code) series
  dlog_lab           = Dlog(LAB_QI)
  dlog_mat           = Dlog(II_CP / II_PI)      (real materials growth)

The panel is regenerable from manifest + scripts (D-03); if data/raw/ is empty
in-env this module logs a graceful skip and writes nothing rather than crashing.

Run: `uv run python -m data.prep.klems_panel`
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import yaml

RAW_EXTRACTED = Path("data/raw/cqst_zenodo/extracted")
OUT_PARQUET = Path("data/derived/klems_panel.parquet")
CODES_PATH = Path("config/codes.yaml")

# Six EU KLEMS geo_codes present in the bundled Dec-2021 release (incl. NL).
BUNDLED_GEO_CODES = ["DE", "ES", "FR", "IT", "NL", "UK"]
MERGE_KEYS = ["nace_r2_code", "geo_code", "year"]

OUT_COLUMNS = [
    "country",
    "geo_code",
    "nace_r2_code",
    "year",
    "capital_cost_share",
    "profit_share",
    "dlog_cap",
    "dlog_lab",
    "dlog_mat",
]


def _find_klems_dir() -> Path | None:
    """Locate the "KLEMS 2021" directory inside the extracted bundle.

    The ZIP extracts under a wrapper folder ("Replication Package ..."), so the
    directory is found by search rather than a hardcoded path.
    """
    if not RAW_EXTRACTED.exists():
        return None
    for cand in RAW_EXTRACTED.rglob("KLEMS 2021"):
        if cand.is_dir() and (cand / "growth accounts.dta").exists():
            return cand
    return None


def _load_codes() -> dict:
    with open(CODES_PATH) as fh:
        return yaml.safe_load(fh)


def _read_dta(path: Path) -> pd.DataFrame:
    """Read a Stata `.dta`, tolerant of the old v110 format the bundle ships.

    `pandas.read_stata` is tried first (covers other/newer vintages); on the
    "Version ... 110" ValueError it falls back to `pyreadstat.read_dta`.
    """
    try:
        return pd.read_stata(path)
    except ValueError:
        import pyreadstat

        df, _meta = pyreadstat.read_dta(str(path))
        return df


def _coerce_year(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["year"] = pd.to_numeric(df["year"], errors="coerce").astype("Int64")
    return df


def _dlog(series: pd.Series) -> pd.Series:
    """First difference of the natural log (growth rate); NaN for the first obs."""
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.log(series.astype(float)).diff()


def _construct_columns(panel: pd.DataFrame) -> pd.DataFrame:
    """Add the DATA-01/-03 analytic columns to a merged KLEMS frame."""
    panel = panel.sort_values(MERGE_KEYS).copy()

    if "GO_CP" in panel.columns:
        total_cost = panel["GO_CP"].astype(float)
        if {"VA_CP", "II_CP"}.issubset(panel.columns):
            fallback = panel["VA_CP"].astype(float) + panel["II_CP"].astype(float)
            total_cost = total_cost.where(total_cost.notna() & (total_cost != 0), fallback)
    else:
        total_cost = panel["VA_CP"].astype(float) + panel["II_CP"].astype(float)
    panel["total_cost"] = total_cost

    va = panel["VA_CP"].astype(float)
    lab = panel["LAB"].astype(float)

    # GROSS-OUTPUT capital cost share = (VA - labour) / total_cost. Do NOT divide
    # by VA (that collapses to the profit share). Guarded by test_derived_panels.
    panel["capital_cost_share"] = (va - lab) / total_cost
    # DATA-03 margin input: profit share = 1 - labour share of value added.
    panel["profit_share"] = 1.0 - lab / va

    grp = panel.groupby(["geo_code", "nace_r2_code"], sort=False)
    panel["dlog_cap"] = grp["CAP_QI"].transform(_dlog) if "CAP_QI" in panel.columns else np.nan
    panel["dlog_lab"] = grp["LAB_QI"].transform(_dlog) if "LAB_QI" in panel.columns else np.nan
    if {"II_CP", "II_PI"}.issubset(panel.columns):
        panel["_real_mat"] = panel["II_CP"].astype(float) / panel["II_PI"].astype(float)
        panel["dlog_mat"] = panel.groupby(
            ["geo_code", "nace_r2_code"], sort=False
        )["_real_mat"].transform(_dlog)
        panel = panel.drop(columns="_real_mat")
    else:
        panel["dlog_mat"] = np.nan

    return panel


def build_panel() -> pd.DataFrame | None:
    """Assemble the tidy EU KLEMS panel from the bundled `.dta`, or None if absent."""
    klems_dir = _find_klems_dir()
    if klems_dir is None:
        print(
            "[klems_panel] no bundled KLEMS .dta found under data/raw/ — nothing "
            "to build. Fetch first: `uv run python -m data.fetch.cqst_zenodo` "
            "(panel is regenerable from manifest + scripts, D-03)."
        )
        return None

    codes = _load_codes()
    nace_keep = set(codes["nace_industries"])
    geo_to_iso3 = {geo: iso3 for iso3, geo in codes["eu_klems"].items()}

    # growth accounts (LONG): pivot LAB / CAP_QI / LAB_QI to columns.
    growth = _coerce_year(_read_dta(klems_dir / "growth accounts.dta"))
    wanted_vars = ["LAB", "CAP_QI", "LAB_QI"]
    growth_wide = (
        growth[growth["var"].isin(wanted_vars)]
        .pivot_table(index=MERGE_KEYS, columns="var", values="value", aggfunc="first")
        .reset_index()
    )
    growth_wide.columns.name = None

    # national accounts (WIDE): current-price levels.
    national = _coerce_year(_read_dta(klems_dir / "national accounts.dta"))
    nat_cols = [c for c in ("VA_CP", "GO_CP", "II_CP", "II_PI") if c in national.columns]
    national = national[MERGE_KEYS + nat_cols]

    panel = national.merge(growth_wide, on=MERGE_KEYS, how="inner")
    panel = panel[
        panel["geo_code"].isin(BUNDLED_GEO_CODES) & panel["nace_r2_code"].isin(nace_keep)
    ].copy()

    if panel.empty:
        print("[klems_panel] merge produced no rows for the six EU geo_codes — check bundle")
        return None

    panel = _construct_columns(panel)
    panel["country"] = panel["geo_code"].map(geo_to_iso3)

    keep = [c for c in OUT_COLUMNS if c in panel.columns]
    return (
        panel[keep]
        .sort_values(["country", "nace_r2_code", "year"])
        .reset_index(drop=True)
    )


def main() -> int:
    panel = build_panel()
    if panel is None:
        return 0  # graceful: raw data absent in-env is an expected, non-fatal state
    OUT_PARQUET.parent.mkdir(parents=True, exist_ok=True)
    panel.to_parquet(OUT_PARQUET, engine="pyarrow", index=False)
    med = panel["capital_cost_share"].median()
    print(
        f"[klems_panel] wrote {OUT_PARQUET}: {len(panel)} rows, "
        f"countries={sorted(panel['country'].dropna().unique())}, "
        f"median capital_cost_share={med:.3f}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
