"""Combined adjusted/measured-TFP panel (DATA-02).

Produces one tidy country-sector-year panel with a `source` column, combining up
to three sources of TFP growth so downstream deliverables can compare the
utilization-adjusted series against the unadjusted (measured) ones:

  (a) `europrod_ua`  — utilization-AND-profit-adjusted industry TFP growth
                       (`dZ_ind`) for DEU/ESP/FRA/ITA/NLD, read from the
                       EUROPROD-UA v1.1 `.xlsx` (the PRIMARY adjusted series; it
                       resolves the former AT_RISK blocker).
  (b) `oecd_pdb`     — OECD PDB measured MFP growth (the GBR/USA adjusted-TFP
                       fallback), if the sdmx1 snapshot was staged.
  (c) `klems_solow`  — self-built KLEMS Solow-residual measured MFP growth from
                       data/derived/klems_panel.parquet (always available once
                       Task 1 ran): measured MFP growth = Dlog(VA) minus
                       cost-share-weighted input growth, using capital_cost_share
                       and its labour complement (RESEARCH DATA-02 Fallback 2).

Writes data/derived/measured_mfp.parquet. Robust: builds from whichever sources
are present — the KLEMS Solow residual alone suffices if the fetches could not
run in-env (no crash).

Run: `uv run python -m data.prep.measured_mfp`
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import yaml

EUROPROD_XLSX = Path("data/raw/europrod_ua/Europrod-UA_v1_1.xlsx")
OECD_RAW_DIR = Path("data/raw/oecd_pdb")
KLEMS_PARQUET = Path("data/derived/klems_panel.parquet")
OUT_PARQUET = Path("data/derived/measured_mfp.parquet")
CODES_PATH = Path("config/codes.yaml")

# Tidy output schema: country (ISO3), nace_r2_code, year, mfp_growth, source, series.
OUT_COLUMNS = ["country", "nace_r2_code", "year", "mfp_growth", "source", "series"]


def _geo_to_iso3() -> dict[str, str]:
    with open(CODES_PATH) as fh:
        codes = yaml.safe_load(fh)
    return {geo: iso3 for iso3, geo in codes["eu_klems"].items()}


def _europrod() -> pd.DataFrame | None:
    """EUROPROD-UA v1.1 utilization-adjusted TFP growth (dZ_ind), 5 EU countries."""
    if not EUROPROD_XLSX.exists():
        print("[measured_mfp] EUROPROD-UA xlsx absent — skipping adjusted series")
        return None
    df = pd.read_excel(EUROPROD_XLSX, sheet_name="Annual_data", engine="openpyxl")
    geo_to_iso3 = _geo_to_iso3()
    out = pd.DataFrame(
        {
            "country": df["country"].map(geo_to_iso3),
            "nace_r2_code": df["code"].astype(str),
            "year": pd.to_numeric(df["year"], errors="coerce").astype("Int64"),
            "mfp_growth": pd.to_numeric(df["dZ_ind"], errors="coerce"),
            "source": "europrod_ua",
            "series": "utilization_adjusted_tfp",
        }
    )
    return out.dropna(subset=["country", "mfp_growth"])


def _oecd_pdb() -> pd.DataFrame | None:
    """OECD PDB measured MFP growth from the staged sdmx1 snapshot, if present."""
    if not OECD_RAW_DIR.exists():
        return None
    snapshots = sorted(OECD_RAW_DIR.glob("oecd_pdb_*.csv"))
    if not snapshots:
        return None
    try:
        raw = pd.read_csv(snapshots[-1])
    except Exception as exc:  # noqa: BLE001 — snapshot is a fallback; never block
        print(f"[measured_mfp] OECD snapshot unreadable ({exc}); skipping")
        return None
    # SDMX->pandas column names vary; map defensively.
    cols = {c.upper(): c for c in raw.columns}
    ref = cols.get("REF_AREA")
    time = cols.get("TIME_PERIOD") or cols.get("TIME")
    val = cols.get("VALUE") or ("value" if "value" in raw.columns else None)
    ind = cols.get("ACTIVITY") or cols.get("INDUSTRY")
    if not (ref and time and val):
        print("[measured_mfp] OECD snapshot lacks REF_AREA/TIME/VALUE; skipping")
        return None
    out = pd.DataFrame(
        {
            "country": raw[ref].astype(str),
            "nace_r2_code": raw[ind].astype(str) if ind else "TOTAL",
            "year": pd.to_numeric(raw[time], errors="coerce").astype("Int64"),
            "mfp_growth": pd.to_numeric(raw[val], errors="coerce"),
            "source": "oecd_pdb",
            "series": "measured_mfp",
        }
    )
    return out.dropna(subset=["mfp_growth"])


def _klems_va_growth() -> pd.DataFrame | None:
    """Real value-added growth Dlog(VA_Q) per (country, nace_r2_code, year).

    Read from the raw bundled growth accounts (VA_Q = real value-added quantity
    index), which the committed KLEMS panel does not store. Returns None if the
    raw bundle is absent in-env.
    """
    from data.prep.klems_panel import (  # local import: fetch is optional in-env
        BUNDLED_GEO_CODES,
        MERGE_KEYS,
        _coerce_year,
        _find_klems_dir,
        _read_dta,
    )

    klems_dir = _find_klems_dir()
    if klems_dir is None:
        return None
    growth = _coerce_year(_read_dta(klems_dir / "growth accounts.dta"))
    va = growth[growth["var"] == "VA_Q"][MERGE_KEYS + ["value"]].rename(
        columns={"value": "VA_Q"}
    )
    va = va[va["geo_code"].isin(BUNDLED_GEO_CODES)].sort_values(MERGE_KEYS)
    with np.errstate(divide="ignore", invalid="ignore"):
        va["dlog_va"] = va.groupby(["geo_code", "nace_r2_code"], sort=False)[
            "VA_Q"
        ].transform(lambda s: np.log(s.astype(float)).diff())
    geo_to_iso3 = _geo_to_iso3()
    va["country"] = va["geo_code"].map(geo_to_iso3)
    return va[["country", "nace_r2_code", "year", "dlog_va"]]


def _klems_solow() -> pd.DataFrame | None:
    """Self-built value-added KLEMS Solow residual (RESEARCH DATA-02 Fallback 2).

    mfp = Dlog(VA) - [s_K * Dlog(cap) + s_L * Dlog(lab)], where s_K = profit_share
    (gross operating surplus share of value added = value-added capital share) and
    s_L = 1 - s_K = labour share of value added. Real value-added growth is read
    from the raw bundle; the shares + input growth come from the committed panel.
    """
    if not KLEMS_PARQUET.exists():
        print("[measured_mfp] KLEMS parquet absent — cannot build Solow residual")
        return None
    df = pd.read_parquet(KLEMS_PARQUET)
    va = _klems_va_growth()
    if va is None:
        print("[measured_mfp] raw KLEMS bundle absent — skipping Solow residual")
        return None
    df["year"] = df["year"].astype("Int64")
    va["year"] = va["year"].astype("Int64")
    m = df.merge(va, on=["country", "nace_r2_code", "year"], how="inner")

    s_k = m["profit_share"].clip(lower=0, upper=1)  # value-added capital share
    s_l = 1.0 - s_k
    input_growth = s_k * m["dlog_cap"] + s_l * m["dlog_lab"]
    m["mfp_growth"] = m["dlog_va"] - input_growth

    out = m[["country", "nace_r2_code", "year", "mfp_growth"]].copy()
    out["source"] = "klems_solow"
    out["series"] = "measured_mfp_solow"
    return out.dropna(subset=["mfp_growth"])


def build_panel() -> pd.DataFrame:
    parts = []
    for builder in (_europrod, _oecd_pdb, _klems_solow):
        frame = builder()
        if frame is not None and not frame.empty:
            parts.append(frame[OUT_COLUMNS])
    if not parts:
        # Nothing staged at all — return an empty, correctly-typed frame.
        return pd.DataFrame(columns=OUT_COLUMNS)
    return pd.concat(parts, ignore_index=True).sort_values(
        ["source", "country", "nace_r2_code", "year"]
    ).reset_index(drop=True)


def main() -> int:
    panel = build_panel()
    OUT_PARQUET.parent.mkdir(parents=True, exist_ok=True)
    panel.to_parquet(OUT_PARQUET, engine="pyarrow", index=False)
    by_source = panel.groupby("source").size().to_dict() if len(panel) else {}
    print(f"[measured_mfp] wrote {OUT_PARQUET}: {len(panel)} rows; by source={by_source}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
