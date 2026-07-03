"""Scripted download of EUROPROD-UA v1.1 utilization-adjusted TFP (DATA-02, D-12).

EUROPROD-UA v1.1 (Comin, Quintana, Schmitz & Trigari 2025, JEEA, DOI
10.1093/jeea/jvaf003) is the published utilization-ADJUSTED TFP release — the CQST
2024 working-paper successor. A single Excel `Europrod-UA_v1_1.xlsx` (Banco de
España, Oct 2025) covers DEU/ESP/FRA/ITA/NLD, annual 1995-2020 (industry +
aggregate) and quarterly aggregate to 2025Q2. It RESOLVES the former
`cqst_adjusted_mfp` AT_RISK blocker (the Zenodo bundle shipped no adjusted output
series) for these five countries.

Downloads into data/raw/europrod_ua/ (gitignored, D-03). Idempotent; prints
size/sha256 for the manifest. On network failure exits non-zero and prints the
Banco de España landing page for manual download — Task 4 records status.

Run: `uv run python -m data.fetch.europrod_ua`
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import requests

RAW_DIR = Path("data/raw/europrod_ua")
FILE_URL = (
    "https://www.bde.es/f/webbe/SES/AnalisisEconomico/"
    "Datos_y_recursos/Europrod-UA_v1_1.xlsx"
)
LANDING = (
    "https://www.bde.es/wbe/en/areas-actuacion/analisis-e-investigacion/"
    "recursos/europrod-ua.html"
)
FILENAME = "Europrod-UA_v1_1.xlsx"


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(force: bool = False) -> dict:
    """Download Europrod-UA_v1_1.xlsx. Returns {path, url, size, sha256}."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    dest = RAW_DIR / FILENAME
    if dest.exists() and not force:
        print(f"[europrod_ua] cached: {dest} ({dest.stat().st_size} bytes)")
    else:
        print(f"[europrod_ua] downloading {FILE_URL} -> {dest}")
        with requests.get(FILE_URL, stream=True, timeout=300) as r:
            r.raise_for_status()
            with open(dest, "wb") as fh:
                for chunk in r.iter_content(chunk_size=1 << 20):
                    fh.write(chunk)
    sha = _sha256(dest)
    prov = {"path": str(dest), "url": FILE_URL, "size": dest.stat().st_size, "sha256": sha}
    print(f"[europrod_ua] size={prov['size']} sha256={sha[:16]}...")
    return prov


def main() -> int:
    try:
        fetch()
    except requests.RequestException as exc:
        print(
            f"[europrod_ua] NETWORK ERROR: {exc}\n"
            f"[europrod_ua] Manual download from the landing page: {LANDING}\n"
            f"[europrod_ua] Save {FILENAME} into {RAW_DIR}/ and re-run.",
            file=sys.stderr,
        )
        return 1
    except Exception as exc:  # noqa: BLE001 — surface staging failure for D-06
        print(f"[europrod_ua] ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
