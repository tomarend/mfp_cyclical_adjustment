"""Scripted download of the CQST replication bundle from Zenodo (D-01, D-05).

Comin, Quintana, Schmitz & Trigari — "Revisiting Productivity Dynamics in
Europe: A New Measure of Utilization-Adjusted TFP Growth" replication package.
Zenodo record 14011869, DOI 10.5281/zenodo.14011869 (published 2024-10-30).

The bundle delivers the EU KLEMS INPUT panels (Dec-2021 vintage `.dta`) for
DE/ES/FR/IT/UK — the exact vintage behind CQST's Table 2 elasticities (avoids
vintage drift, Pitfall 2). It ships NO adjusted output series (`Derived Data/`
is empty by design, Pitfall 1); the utilization-adjusted TFP comes from
EUROPROD-UA v1.1 (see data/fetch/europrod_ua.py).

Design contract:
  * URL is RESOLVED FROM THE ZENODO REST API, never hardcoded — the file link
    and its checksum come from `GET /api/records/14011869 -> files[0]`.
  * Downloads into data/raw/cqst_zenodo/ (gitignored — D-03).
  * Idempotent: skips re-download when the ZIP exists and its md5 matches.
  * Prints size + checksum so the manifest (Task 4) can record provenance.
  * On network failure: exits non-zero with the manual Zenodo URL, so the
    manifest can record status accordingly (D-06).

Run: `uv run python -m data.fetch.cqst_zenodo`
"""

from __future__ import annotations

import hashlib
import sys
import zipfile
from pathlib import Path

import requests

RECORD_ID = "14011869"
API_URL = f"https://zenodo.org/api/records/{RECORD_ID}"
MANUAL_URL = f"https://zenodo.org/records/{RECORD_ID}"
RAW_DIR = Path("data/raw/cqst_zenodo")

# Path to the KLEMS .dta files *inside* the extracted ZIP (D-01 interface).
KLEMS_SUBDIR = "Original Data/KLEMS 2021"
KLEMS_DTA_FILES = ("growth accounts.dta", "national accounts.dta", "capital accounts.dta")


def _resolve_file_entry() -> dict:
    """Query the Zenodo REST API and return the primary file entry (files[0]).

    Raises requests.RequestException on any network/HTTP failure — the caller
    turns that into a non-zero exit with the manual-download URL.
    """
    resp = requests.get(API_URL, timeout=60)
    resp.raise_for_status()
    record = resp.json()
    files = record.get("files", [])
    if not files:
        raise RuntimeError(f"Zenodo record {RECORD_ID} exposes no files[] entry.")
    return files[0]


def _md5(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _checksum_matches(path: Path, checksum: str | None) -> bool:
    """Zenodo checksums are formatted `md5:<hex>`. Compare against the file md5."""
    if not checksum or ":" not in checksum:
        return False
    algo, _, digest = checksum.partition(":")
    if algo != "md5":
        return False  # only md5 is verified here; treat others as "must re-check"
    return _md5(path) == digest


def fetch(force: bool = False) -> dict:
    """Download + verify + extract the bundle. Returns provenance dict for Task 4.

    Provenance dict keys: url, checksum, size, files (the KLEMS .dta paths),
    zip_path, extracted_dir.
    """
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    entry = _resolve_file_entry()
    filename = entry.get("key", f"cqst_{RECORD_ID}.zip")
    # `links.self` is the download link; fall back to `links.download` if present.
    links = entry.get("links", {})
    download_url = links.get("self") or links.get("download")
    checksum = entry.get("checksum")
    size = entry.get("size")
    if not download_url:
        raise RuntimeError("Zenodo file entry has no links.self download URL.")

    zip_path = RAW_DIR / filename

    if zip_path.exists() and not force and _checksum_matches(zip_path, checksum):
        print(f"[cqst_zenodo] cached ZIP verified: {zip_path} ({zip_path.stat().st_size} bytes)")
    else:
        print(f"[cqst_zenodo] downloading {download_url} -> {zip_path}")
        with requests.get(download_url, stream=True, timeout=600) as r:
            r.raise_for_status()
            with open(zip_path, "wb") as fh:
                for chunk in r.iter_content(chunk_size=1 << 20):
                    fh.write(chunk)
        if checksum and not _checksum_matches(zip_path, checksum):
            raise RuntimeError(
                f"Checksum mismatch for {zip_path}: expected {checksum}, "
                f"got md5:{_md5(zip_path)}"
            )
        print(f"[cqst_zenodo] verified checksum {checksum}")

    extracted_dir = RAW_DIR / "extracted"
    if not extracted_dir.exists() or force:
        print(f"[cqst_zenodo] extracting -> {extracted_dir}")
        with zipfile.ZipFile(zip_path) as zf:
            zf.extractall(extracted_dir)

    dta_paths = [f"{KLEMS_SUBDIR}/{name}" for name in KLEMS_DTA_FILES]
    prov = {
        "url": MANUAL_URL,
        "download_url": download_url,
        "checksum": checksum,
        "size": size or zip_path.stat().st_size,
        "files": dta_paths,
        "zip_path": str(zip_path),
        "extracted_dir": str(extracted_dir),
    }
    print(f"[cqst_zenodo] size={prov['size']} checksum={checksum}")
    print(f"[cqst_zenodo] KLEMS .dta: {dta_paths}")
    return prov


def main() -> int:
    try:
        fetch()
    except requests.RequestException as exc:
        print(
            f"[cqst_zenodo] NETWORK ERROR: {exc}\n"
            f"[cqst_zenodo] Manual download: {MANUAL_URL}\n"
            f"[cqst_zenodo] Save 'Replication Package (no confidential data).zip' "
            f"into {RAW_DIR}/ and re-run to extract.",
            file=sys.stderr,
        )
        return 1
    except Exception as exc:  # noqa: BLE001 — surface any staging failure for D-06
        print(f"[cqst_zenodo] ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
