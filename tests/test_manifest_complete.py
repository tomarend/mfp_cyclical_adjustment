"""D-06 completeness gate for the provenance manifest (DATA-02, DATA-04).

Asserts that data/manifest.yaml is a complete, resolved provenance record:
  (a) every entry carries all mandated fields;
  (b) every Phase-1 data requirement {DATA-01, DATA-02, DATA-03} is covered;
  (c) NO entry is BLOCKED or unresolved (empty/missing status);
  (d) every AT_RISK / OPTIONAL entry carries a non-empty fallback or reason;
  (e) the seven-country adjusted-TFP + input coverage is accounted for
      (EUROPROD-UA present + OK; GBR/USA adjusted AT_RISK with a fallback; the
      seven ISO3 countries named across the DATA-01 input entries).
"""

from __future__ import annotations

from pathlib import Path

import pytest

yaml = pytest.importorskip("yaml")

MANIFEST = Path("data/manifest.yaml")
MANDATED_FIELDS = {
    "id",
    "requirement",
    "source",
    "vintage",
    "download_date",
    "access",
    "status",
}
REQUIRED_REQUIREMENTS = {"DATA-01", "DATA-02", "DATA-03"}
ALLOWED_STATUS = {"OK", "AT_RISK", "OPTIONAL"}
SEVEN_ISO3 = {"DEU", "ESP", "FRA", "ITA", "NLD", "GBR", "USA"}


def _load() -> list[dict]:
    assert MANIFEST.exists(), f"{MANIFEST} missing"
    entries = yaml.safe_load(MANIFEST.read_text())
    assert isinstance(entries, list) and entries, "manifest must be a non-empty list"
    return entries


def test_every_entry_has_mandated_fields():
    for e in _load():
        missing = MANDATED_FIELDS - set(e)
        assert not missing, f"entry {e.get('id', '?')} missing fields: {missing}"
        # doi OR url must be present (either identifies the source).
        assert e.get("doi") or e.get("url"), f"entry {e['id']} has neither doi nor url"


def test_every_required_requirement_covered():
    covered = {e["requirement"] for e in _load()}
    missing = REQUIRED_REQUIREMENTS - covered
    assert not missing, f"uncovered Phase-1 requirements: {missing}"


def test_no_blocked_or_unresolved_entry():
    for e in _load():
        status = e.get("status")
        assert status, f"entry {e['id']} has empty/missing status (unresolved)"
        assert status != "BLOCKED", f"entry {e['id']} is BLOCKED — D-06 gate not cleared"
        assert status in ALLOWED_STATUS, f"entry {e['id']} has unknown status {status!r}"


def test_at_risk_and_optional_carry_fallback_or_reason():
    for e in _load():
        if e["status"] in {"AT_RISK", "OPTIONAL"}:
            has_note = bool(e.get("fallback")) or bool(e.get("reason"))
            assert has_note, f"entry {e['id']} ({e['status']}) needs a fallback/reason"


def test_europrod_adjusted_tfp_present_and_ok():
    entries = {e["id"]: e for e in _load()}
    assert "europrod_ua_adjusted_tfp" in entries, "EUROPROD-UA adjusted-TFP entry missing"
    e = entries["europrod_ua_adjusted_tfp"]
    assert e["status"] == "OK", "EUROPROD-UA adjusted TFP must be status OK"
    assert e["requirement"] == "DATA-02"
    assert e.get("doi") == "10.1093/jeea/jvaf003"


def test_gbr_usa_adjusted_is_at_risk_with_fallback():
    entries = {e["id"]: e for e in _load()}
    assert "gbr_usa_adjusted_tfp" in entries, "residual GBR/USA adjusted entry missing"
    e = entries["gbr_usa_adjusted_tfp"]
    assert e["status"] == "AT_RISK", "GBR/USA adjusted TFP must remain AT_RISK"
    assert e.get("fallback"), "GBR/USA adjusted entry needs a non-empty fallback"


def test_seven_country_data01_coverage():
    """The DATA-01 input entries' `covers` fields must name all seven ISO3 codes."""
    entries = {e["id"]: e for e in _load()}
    ids = ["eu_klems_dec2021_cqst", "euklems_intanprod_2025_nld", "bea_bls_ilpa_us"]
    covers_text = " ".join(entries[i].get("covers", "") for i in ids if i in entries)
    missing = {c for c in SEVEN_ISO3 if c not in covers_text}
    assert not missing, f"DATA-01 coverage does not name: {missing}"


def test_no_stale_wordpress_source():
    """D-05: the stale tomgschmitz.wordpress.com URL must not appear."""
    assert "wordpress" not in MANIFEST.read_text().lower()
