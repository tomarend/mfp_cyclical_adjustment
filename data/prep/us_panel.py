"""USA KLEMS-style input panel from the BEA-BLS ILPA (DATA-01, DATA-03).

The USA is outside EU KLEMS/EUROPROD (D-13); its capital cost share, profit
share, and input growth come from the BEA-BLS Integrated Industry-Level
Production Account (ILPA/KLEMS) and are harmonised to the EU KLEMS schema so the
seven-country panel is uniform.

Workbook structure (verified at execution, production-account .xlsx):
  * Each data sheet is industries (rows) x years (cols); row 0 = title,
    row 1 = header ("Industry Description", 1997 .. 2024).
  * Capital compensation is split across FIVE asset sheets (Art, IT, Other, R&D,
    Software); total capital compensation = their sum.
  * Labour compensation = "Labor_Col Compensation" + "Labor_NoCol Compensation".
  * Nominal levels "Gross Output" and "Value Added"; quantity indices
    "Labor Input_Quantity", "Materials_Quantity", and five "Capital_*_Quantity".
  * "NAICS codes" sheet maps industry description -> BEA Production Account Code.

Harmonised columns (EU KLEMS schema):
  capital_cost_share = capital_compensation / gross_output   (GROSS-OUTPUT share,
        matching the EU (VA-LAB)/GO_CP convention; NOT capital/VA — that is the
        value-added share, ~2x larger. Guarded by test_derived_panels.)
  profit_share       = 1 - labour_compensation / value_added
  dlog_cap           = Tornqvist aggregate of the five capital-asset quantity
                       indices, weighted by adjacent-year compensation shares
  dlog_lab           = Dlog(Labor Input_Quantity)
  dlog_mat           = Dlog(Materials_Quantity)
  nace_r2_code       = BEA Production Account Code (USA industries are NAICS-based,
                       harmonised — see config/codes.yaml usa_industry_classification)

Regenerable from manifest + scripts (D-03); if the raw workbook is absent this
module logs a graceful skip and writes nothing rather than crashing.

Run: `uv run python -m data.prep.us_panel`
"""

from __future__ import annotations

from functools import reduce
from pathlib import Path

import numpy as np
import pandas as pd

RAW_DIR = Path("data/raw/bea_bls_ilpa")
PRODUCTION_WORKBOOK = "BEA-BLS-industry-level-production-account-1997-2024.xlsx"
OUT_PARQUET = Path("data/derived/us_panel.parquet")

# asset -> (quantity-index sheet, compensation sheet)
CAPITAL_ASSETS = {
    "art": ("Capital_Art_Quantity", "Capital_Art Compensation"),
    "it": ("Capital_IT_Quantity", "Capital_IT Compensation"),
    "other": ("Capital_Other_Quantity", "Capital_Other Compensation"),
    "rd": ("Capital_R&D_Quantity", "Capital_R&D Compensation"),
    "software": ("Capital_Software_Quantity", "Capital_Software Compensation"),
}
LABOR_COMP_SHEETS = ("Labor_Col Compensation", "Labor_NoCol Compensation")

# Government sectors are excluded (KLEMS market-economy scope).
EXCLUDE_CODES = {"GF", "GSL"}

OUT_COLUMNS = [
    "country",
    "nace_r2_code",
    "industry_description",
    "year",
    "capital_cost_share",
    "profit_share",
    "dlog_cap",
    "dlog_lab",
    "dlog_mat",
]


def _workbook_path() -> Path | None:
    path = RAW_DIR / PRODUCTION_WORKBOOK
    if path.exists():
        return path
    # Tolerate a re-dated BEA filename: any production-account workbook present.
    cands = sorted(RAW_DIR.glob("BEA-BLS-industry-level-production-account-*.xlsx"))
    cands = [c for c in cands if "CONTR" not in c.name]
    return cands[0] if cands else None


def _melt(path: Path, sheet: str, value: str) -> pd.DataFrame:
    """Read one industries-x-years sheet into long (industry, year, value)."""
    df = pd.read_excel(path, sheet_name=sheet, engine="openpyxl", header=1)
    df = df.rename(columns={df.columns[0]: "industry"}).dropna(subset=["industry"])
    long = df.melt(id_vars="industry", var_name="year", value_name=value)
    long["year"] = pd.to_numeric(long["year"], errors="coerce")
    long = long.dropna(subset=["year"])
    long["year"] = long["year"].astype(int)
    long["industry"] = long["industry"].astype(str).str.strip()
    long[value] = pd.to_numeric(long[value], errors="coerce")
    return long


def _industry_code_map(path: Path) -> pd.DataFrame:
    """Map industry description -> BEA Production Account Code (drops government)."""
    nc = pd.read_excel(path, sheet_name="NAICS codes", engine="openpyxl", header=2)
    nc = nc.rename(
        columns={
            nc.columns[0]: "industry",
            nc.columns[1]: "nace_r2_code",
        }
    )[["industry", "nace_r2_code"]].dropna()
    nc["industry"] = nc["industry"].astype(str).str.strip()
    nc["nace_r2_code"] = nc["nace_r2_code"].astype(str).str.strip()
    nc = nc[~nc["nace_r2_code"].isin(EXCLUDE_CODES)]
    return nc


def _dlog_grouped(df: pd.DataFrame, col: str) -> pd.Series:
    with np.errstate(divide="ignore", invalid="ignore"):
        return df.groupby("industry", sort=False)[col].transform(
            lambda s: np.log(s.astype(float)).diff()
        )


def _capital_tornqvist(path: Path) -> pd.DataFrame:
    """Compensation-weighted Tornqvist capital-quantity growth per (industry, year)."""
    q_frames, c_frames = [], []
    for asset, (q_sheet, c_sheet) in CAPITAL_ASSETS.items():
        q_frames.append(_melt(path, q_sheet, f"Q_{asset}"))
        c_frames.append(_melt(path, c_sheet, f"C_{asset}"))
    merged = reduce(
        lambda a, b: a.merge(b, on=["industry", "year"], how="outer"),
        q_frames + c_frames,
    ).sort_values(["industry", "year"])

    assets = list(CAPITAL_ASSETS)
    c_cols = [f"C_{a}" for a in assets]
    total_c = merged[c_cols].sum(axis=1, min_count=1)
    dlog_cap = pd.Series(0.0, index=merged.index)
    weight_sum = pd.Series(0.0, index=merged.index)
    for a in assets:
        share = merged[f"C_{a}"] / total_c
        # Tornqvist weight = average of adjacent-year compensation shares.
        share_lag = share.groupby(merged["industry"], sort=False).shift(1)
        share_bar = (share + share_lag) / 2.0
        dlogq = _dlog_grouped(merged, f"Q_{a}")
        contrib = (share_bar * dlogq).fillna(0.0)
        dlog_cap = dlog_cap + contrib
        weight_sum = weight_sum + share_bar.fillna(0.0)
    # First-year rows (no lag) have weight_sum 0 -> mark growth NaN, not 0.
    dlog_cap = dlog_cap.where(weight_sum > 0, np.nan)
    merged["dlog_cap"] = dlog_cap
    return merged[["industry", "year", "dlog_cap"]]


def build_panel() -> pd.DataFrame | None:
    path = _workbook_path()
    if path is None:
        print(
            "[us_panel] BEA-BLS ILPA workbook absent in data/raw/ — nothing to "
            "build. Fetch first: `uv run python -m data.fetch.bea_bls_ilpa` "
            "(panel is regenerable from manifest + scripts, D-03)."
        )
        return None

    codes = _industry_code_map(path)

    # Capital compensation = sum of five asset sheets.
    cap_frames = [
        _melt(path, c_sheet, f"cap_{a}")
        for a, (_q, c_sheet) in CAPITAL_ASSETS.items()
    ]
    cap = reduce(lambda a, b: a.merge(b, on=["industry", "year"], how="outer"), cap_frames)
    cap["cap_comp"] = cap[[f"cap_{a}" for a in CAPITAL_ASSETS]].sum(axis=1, min_count=1)
    cap = cap[["industry", "year", "cap_comp"]]

    # Labour compensation = college + non-college.
    lab = reduce(
        lambda a, b: a.merge(b, on=["industry", "year"], how="outer"),
        [_melt(path, s, f"lab_{i}") for i, s in enumerate(LABOR_COMP_SHEETS)],
    )
    lab["lab_comp"] = lab[[c for c in lab.columns if c.startswith("lab_")]].sum(
        axis=1, min_count=1
    )
    lab = lab[["industry", "year", "lab_comp"]]

    go = _melt(path, "Gross Output", "gross_output")
    va = _melt(path, "Value Added", "value_added")
    dlog_lab = _melt(path, "Labor Input_Quantity", "Q_lab")
    dlog_mat = _melt(path, "Materials_Quantity", "Q_mat")
    cap_growth = _capital_tornqvist(path)

    panel = (
        cap.merge(go, on=["industry", "year"])
        .merge(va, on=["industry", "year"])
        .merge(lab, on=["industry", "year"])
        .merge(dlog_lab, on=["industry", "year"], how="left")
        .merge(dlog_mat, on=["industry", "year"], how="left")
        .merge(cap_growth, on=["industry", "year"], how="left")
    )
    # Restrict to the canonical market-economy industry list (drops aggregates + govt).
    panel = panel.merge(codes, on="industry", how="inner").sort_values(
        ["industry", "year"]
    )

    panel["capital_cost_share"] = panel["cap_comp"] / panel["gross_output"]
    panel["profit_share"] = 1.0 - panel["lab_comp"] / panel["value_added"]
    panel["dlog_lab"] = _dlog_grouped(panel, "Q_lab")
    panel["dlog_mat"] = _dlog_grouped(panel, "Q_mat")
    panel["country"] = "USA"
    panel = panel.rename(columns={"industry": "industry_description"})

    keep = [c for c in OUT_COLUMNS if c in panel.columns]
    return panel[keep].sort_values(["nace_r2_code", "year"]).reset_index(drop=True)


def main() -> int:
    panel = build_panel()
    if panel is None:
        return 0
    OUT_PARQUET.parent.mkdir(parents=True, exist_ok=True)
    panel.to_parquet(OUT_PARQUET, engine="pyarrow", index=False)
    med = panel["capital_cost_share"].median()
    print(
        f"[us_panel] wrote {OUT_PARQUET}: {len(panel)} rows, "
        f"{panel['nace_r2_code'].nunique()} industries, "
        f"median capital_cost_share={med:.3f}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
