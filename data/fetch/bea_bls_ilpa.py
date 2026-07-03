"""Scripted download of the BEA-BLS ILPA (KLEMS) workbooks (DATA-01, D-13).

The BEA-BLS Integrated Industry-Level Production Account (ILPA / KLEMS) is the
US KLEMS-style input source — the USA sits outside EU KLEMS/EUROPROD entirely,
so its capital cost share + input growth come from here and are harmonised to the
EU KLEMS schema in data/prep/us_panel.py.

Downloads into data/raw/bea_bls_ilpa/ (gitignored, D-03). Idempotent; prints
size/sha256 for the manifest. If the dated file path 404s (BEA reshuffles the
`/sites/default/files/<yyyy-mm>/` path periodically) or the network is down, exits
non-zero and prints the landing page for a manual download — Task 4 then records
`access: manual` / `status: AT_RISK` per D-06.

Run: `uv run python -m data.fetch.bea_bls_ilpa`
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import requests

RAW_DIR = Path("data/raw/bea_bls_ilpa")
LANDING = (
    "https://www.bea.gov/data/special-topics/"
    "integrated-industry-level-production-account-klems"
)

# Production account + contributions companion (interface, live-verified).
FILES = {
    "production_account": (
        "https://www.bea.gov/sites/default/files/2026-04/"
        "BEA-BLS-industry-level-production-account-1997-2024.xlsx"
    ),
    "contributions": (
        "https://www.bea.gov/sites/default/files/2026-04/"
        "BEA-BLS-industry-level-production-account-1998-2024-CONTR.xlsx"
    ),
}


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(force: bool = False) -> dict:
    """Download both BEA-BLS workbooks. Returns {name: {path, url, size, sha256}}."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    out: dict[str, dict] = {}
    for name, url in FILES.items():
        dest = RAW_DIR / Path(url).name
        if dest.exists() and not force:
            print(f"[bea_bls_ilpa] cached: {dest} ({dest.stat().st_size} bytes)")
        else:
            print(f"[bea_bls_ilpa] downloading {url} -> {dest}")
            with requests.get(url, stream=True, timeout=300) as r:
                r.raise_for_status()
                with open(dest, "wb") as fh:
                    for chunk in r.iter_content(chunk_size=1 << 20):
                        fh.write(chunk)
        sha = _sha256(dest)
        out[name] = {
            "path": str(dest),
            "url": url,
            "size": dest.stat().st_size,
            "sha256": sha,
        }
        print(f"[bea_bls_ilpa] {name}: size={out[name]['size']} sha256={sha[:16]}...")
    return out


def main() -> int:
    try:
        fetch()
    except requests.RequestException as exc:
        print(
            f"[bea_bls_ilpa] NETWORK/HTTP ERROR: {exc}\n"
            f"[bea_bls_ilpa] BEA rotates the dated /sites/default/files/<yyyy-mm>/ path.\n"
            f"[bea_bls_ilpa] Manual download from the landing page: {LANDING}\n"
            f"[bea_bls_ilpa] Save the .xlsx workbook(s) into {RAW_DIR}/ and re-run.",
            file=sys.stderr,
        )
        return 1
    except Exception as exc:  # noqa: BLE001 — surface staging failure for D-06
        print(f"[bea_bls_ilpa] ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
