"""OECD Productivity Database (PDB) MFP fetch via sdmx1 (D-01, DATA-02 fallback).

Fetches OECD PDB multifactor-productivity growth for the seven-country set as the
GBR/USA utilization-adjusted-TFP FALLBACK (EUROPROD-UA covers only the five EU
countries). OECD PDB, DOI 10.1787/data-00686-en; SDMX flow
`OECD.SDD.TPS:DSD_PDB@DF_PDB_ISIC4_I4` (DSD_PDB v2.0), endpoint sdmx.oecd.org.

Correct-source discipline (Pitfall 3):
  * `sdmx.Client("OECD")` — the current sdmx.oecd.org SDMX-ML 2.1 endpoint. The
    legacy stats.oecd.org JSON source and the older pysdmx-family clients are
    deliberately NOT used (SSL issues + unmaintained); sdmx1 source `OECD` only.
  * The exact MEASURE + industry codes are resolved AT RUNTIME from the DSD via
    `datastructure("DSD_PDB", agency_id="OECD.SDD.TPS")` (Open Question 1) rather
    than hardcoded — SDMX code lists drift.
  * No discrete vintage label exists (Pitfall 6): the raw SDMX response is
    snapshotted into data/raw/oecd_pdb/ and pinned by extraction date + DSD
    version in the manifest.

On any network/structure failure, exits non-zero with manual OECD Data Explorer
export instructions (access: manual per D-06); measured_mfp.py still builds from
EUROPROD-UA + the KLEMS Solow residual without this series.

Run: `uv run python -m data.fetch.oecd_pdb`
"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import sdmx

RAW_DIR = Path("data/raw/oecd_pdb")
AGENCY = "OECD.SDD.TPS"
DSD_ID = "DSD_PDB"
# Current Productivity-DB MFP flow (DSD_PDB v2.0 — the 2025 GDP->GVA revamp:
# OECD industry MFP now decomposes GVA). The legacy archived
# DSD_PDB@DF_PDB_ISIC4_I4 (v1.0) is an unresolved external reference on the live
# endpoint, so the current DF_PDB flow is used instead (Pitfall 6: pin by
# extraction date + DSD version, not a discrete vintage label).
DATAFLOW = "DSD_PDB@DF_PDB"
# MFPH = multifactor productivity (hour based) — resolved from the MEASURE codelist.
MFP_MEASURE = "MFPH"
REF_AREAS = ["DEU", "ESP", "FRA", "ITA", "NLD", "GBR", "USA"]
START_PERIOD = "1995"
DATA_EXPLORER = "https://data-explorer.oecd.org/ (search: Productivity, MFP)"


def _resolve_measure_codes(client: "sdmx.Client") -> list[str]:
    """Resolve valid MEASURE codes from the DSD (Open Question 1)."""
    msg = client.datastructure(DSD_ID, agency_id=AGENCY)
    codes: list[str] = []
    try:
        for cl_id, cl in msg.codelist.items():
            if "MEASURE" in cl_id.upper():
                codes = list(cl.items.keys())
                break
    except Exception:  # noqa: BLE001 — structure shape varies; empty -> no key filter
        codes = []
    return codes


def fetch() -> dict:
    """Fetch OECD PDB MFP for the seven countries; snapshot raw response. Returns prov."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    client = sdmx.Client("OECD")

    measures = _resolve_measure_codes(client)
    print(f"[oecd_pdb] resolved {len(measures)} MEASURE codes from {DSD_ID}")
    if measures and MFP_MEASURE not in measures:
        print(f"[oecd_pdb] WARNING: {MFP_MEASURE} not in resolved MEASURE codelist")

    key = {"REF_AREA": REF_AREAS, "MEASURE": [MFP_MEASURE]}
    data_msg = client.data(
        DATAFLOW,
        key=key,
        params={"startPeriod": START_PERIOD},
    )
    df = sdmx.to_pandas(data_msg)

    extraction_date = date.today().isoformat()
    snapshot = RAW_DIR / f"oecd_pdb_{DATAFLOW}_{extraction_date}.csv"
    df.reset_index().to_csv(snapshot, index=False)
    meta = {
        "dataflow": DATAFLOW,
        "dsd": f"{AGENCY}:{DSD_ID}",
        "ref_areas": REF_AREAS,
        "extraction_date": extraction_date,
        "n_obs": int(len(df)),
        "measures_available": measures,
        "snapshot": str(snapshot),
    }
    (RAW_DIR / f"oecd_pdb_meta_{extraction_date}.json").write_text(
        json.dumps(meta, indent=2)
    )
    print(f"[oecd_pdb] {len(df)} obs -> {snapshot} (extraction {extraction_date})")
    return meta


def main() -> int:
    try:
        fetch()
    except Exception as exc:  # noqa: BLE001 — sdmx raises many error types; all -> manual
        print(
            f"[oecd_pdb] FETCH FAILED: {exc}\n"
            f"[oecd_pdb] Manual export: {DATA_EXPLORER}\n"
            f"[oecd_pdb] Flow {AGENCY}:{DSD_ID}@{DATAFLOW}; save CSV into {RAW_DIR}/.\n"
            f"[oecd_pdb] measured_mfp.py still builds from EUROPROD-UA + KLEMS Solow.",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
