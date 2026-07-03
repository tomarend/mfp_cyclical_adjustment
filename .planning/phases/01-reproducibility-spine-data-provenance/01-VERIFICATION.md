---
phase: 01-reproducibility-spine-data-provenance
verified: 2026-07-03T00:00:00Z
status: passed
score: 5/5 truths verified
re_verification: null
human_verification:
  - test: "Confirm ingested EUROPROD-UA / OECD PDB / BEA-BLS numeric values match the published sources"
    expected: "Spot-checked cells in the derived parquets equal the source workbook/API values for a few (country, industry, year) rows"
    why_human: "Programmatic checks confirm plausible magnitudes and schema, but exact numerical fidelity against the upstream source values requires eyeballing the source files"
---

# Phase 01: Reproducibility Spine + Data Provenance Verification Report

**Phase Goal:** The project has a trustworthy, reproducible foundation — one seeded entry point and a pinned environment — and every real-data panel needed for Deliverable 0 is staged locally with documented provenance.
**Verified:** 2026-07-03
**Status:** passed
**Re-verification:** No — initial verification

## Goal Achievement

### Observable Truths

| # | Truth | Status | Evidence |
| --- | --- | --- | --- |
| 1 | Single seeded entry point twice → bit-identical seeds + logged versions; no rogue RNG anywhere | ✓ VERIFIED | `uv run python -m repro.entry` run twice → identical sidecar sha (`4aeab0f9…`), identical `resolved_seeds` + `config_sha256`. Source-tree scan of `config repro theory dgp estimators experiments harness deliverable0 data`: zero `np.random.seed`, zero bare `default_rng`/`SeedSequence` outside `repro/rng.py`, zero `.spawn(`. `get_rng` uses `hashlib.blake2b` + `SeedSequence([name_hash, master_seed])` (reorder-safe). |
| 2 | One config file holds all calibration + seeds; pyproject+lockfile pin env (pandas<3.0); pytest wired | ✓ VERIFIED | `config/config.yaml` holds master_seed + all §454-468 params; `load_config()` returns frozen dataclass, mutation raises `FrozenInstanceError`. `pyproject.toml` pins `pandas>=2.2,<3.0` (resolved 2.3.3), numpy 2.5.0, statsmodels 0.14.6, linearmodels 7.0, sdmx1 2.26.0; `uv.lock` present (156KB); `[tool.pytest.ini_options] testpaths` wired; `uv run pytest -q` → 46 passed. |
| 3 | EU KLEMS + OECD/CQST-adjusted + margin inputs staged for seven countries | ✓ VERIFIED | `klems_panel.parquet` (2102 rows) covers DEU/ESP/FRA/GBR/ITA/NLD; `us_panel.parquet` (1652 rows) covers USA; `measured_mfp.parquet` (10134 rows) covers all seven with sources `oecd_pdb`, `europrod_ua` (adjusted TFP), `klems_solow`. EUROPROD-UA record 14011869 / Europrod-UA_v1_1.xlsx / BEA-BLS / OECD `Client("OECD")` all wired in fetch scripts. |
| 4 | Provenance manifest records source/vintage/DOI/download-date for every series; zero unresolved | ✓ VERIFIED | `data/manifest.yaml` — 10 entries, each with id/requirement/source/vintage/doi-or-url/download_date/access/status; DOIs `10.5281/zenodo.14011869`, `10.1093/jeea/jvaf003`, `10.1787/data-00686-en` present. Zero `BLOCKED`. `tests/test_manifest_complete.py` (D-06 gate) passes. |
| 5 | Capital cost share is the gross-output share, distinct from profit share | ✓ VERIFIED | `capital_cost_share = (VA_CP - LAB) / total_cost` (total_cost=GO_CP); collapsed `/VA_CP` formula absent. Derived medians: KLEMS 0.153, USA 0.149 (both in gross-output band); `np.allclose(ccs, profit_share)` = False in both panels. |

**Score:** 5/5 truths verified

### Required Artifacts

| Artifact | Expected | Status | Details |
| --- | --- | --- | --- |
| `pyproject.toml` | pandas<3.0 + full stack, pytest wired | ✓ VERIFIED | `pandas>=2.2,<3.0`; testpaths set; no pandas==3 leak |
| `uv.lock` | hash-verified lockfile | ✓ VERIFIED | present, 156KB |
| `repro/rng.py` | single choke point, blake2b + SeedSequence | ✓ VERIFIED | `get_rng`, `_name_to_int` (blake2b), `resolved_seed_log`, `set_master_seed` all present |
| `config/config.yaml` + `config/__init__.py` | frozen dataclass + all params | ✓ VERIFIED | `frozen=True`, `safe_load`, all 10 fields; mutation raises |
| `repro/provenance.py` | D-10 sidecar, git-tolerant | ✓ VERIFIED | `write_sidecar` emits git_hash/git_dirty/packages/resolved_seeds/master_seed/config_sha256 |
| `repro/entry.py` | single runnable entry | ✓ VERIFIED | `python -m repro.entry` runs, deterministic, writes sidecar |
| `data/prep/klems_panel.py` | KLEMS tidy panel, read_stata | ✓ VERIFIED | read_stata + pyreadstat fallback, gross-output share, to_parquet |
| `data/prep/us_panel.py` | USA harmonised panel | ✓ VERIFIED | read_excel(openpyxl), country=USA, to_parquet |
| `data/prep/measured_mfp.py` | combined adjusted/measured TFP | ✓ VERIFIED | 3 sources tagged in output |
| `data/fetch/*.py` (4) | scripted fetch, URLs resolved | ✓ VERIFIED | zenodo/europrod/bea/oecd patterns present; no legacy OECD_JSON/pandaSDMX/wordpress |
| `data/manifest.yaml` | provenance gate | ✓ VERIFIED | 10 entries, no BLOCKED |
| `data/derived/*.parquet` (3) | committed analysis inputs | ✓ VERIFIED | real seven-country data, git-tracked (not ignored) |
| Test files (8) | env/layout/rng/config/provenance/manifest/panels | ✓ VERIFIED | 46 tests pass |

### Key Link Verification

| From | To | Via | Status | Details |
| --- | --- | --- | --- | --- |
| pyproject.toml | uv.lock | uv resolution, pandas<3.0 | ✓ WIRED | pandas resolves to 2.3.3 |
| repro/rng.py | SeedSequence | blake2b(name) before master_seed | ✓ WIRED | reorder-safe ordering confirmed |
| repro/entry.py | provenance.py | write_sidecar at run end | ✓ WIRED | sidecar written to figures/run.json.provenance.json |
| cqst_zenodo.py | data/raw/ | record 14011869 via API | ✓ WIRED | checksum resolved from API, not hardcoded |
| europrod_ua.py | data/raw/ | Europrod-UA_v1_1.xlsx GET | ✓ WIRED | pattern present, data ingested |
| bea_bls_ilpa.py | data/raw/ | BEA-BLS ILPA GET | ✓ WIRED | pattern present, USA panel produced |
| klems_panel.py | klems_panel.parquet | read_stata → merge → to_parquet | ✓ WIRED | 2102-row parquet on disk |
| test_manifest_complete.py | manifest.yaml | assert no BLOCKED, fields present | ✓ WIRED | gate passes |

### Data-Flow Trace (Level 4)

| Artifact | Data Variable | Source | Produces Real Data | Status |
| --- | --- | --- | --- | --- |
| klems_panel.parquet | capital_cost_share, profit_share, dlog_* | CQST Zenodo .dta via pyreadstat | Yes — 6 countries, median ccs 0.153 | ✓ FLOWING |
| us_panel.parquet | capital_cost_share, profit_share | BEA-BLS ILPA .xlsx | Yes — USA, median ccs 0.149 | ✓ FLOWING |
| measured_mfp.parquet | mfp_growth by source | europrod_ua + oecd_pdb + klems_solow | Yes — 7 countries, all 3 sources non-empty | ✓ FLOWING |
| run.json.provenance.json | resolved_seeds, config_sha256 | repro.rng + config | Yes — deterministic across runs | ✓ FLOWING |

### Behavioral Spot-Checks

| Behavior | Command | Result | Status |
| --- | --- | --- | --- |
| Entry point deterministic | `python -m repro.entry` ×2 | identical sidecar sha | ✓ PASS |
| Full test suite | `uv run pytest -q` | 46 passed in 0.57s | ✓ PASS |
| Config immutable | mutate frozen Config | FrozenInstanceError raised | ✓ PASS |
| pandas <3.0 resolved | version check | 2.3.3 | ✓ PASS |
| Panels contain 7-country data | read_parquet | DEU/ESP/FRA/GBR/ITA/NLD/USA | ✓ PASS |

### Requirements Coverage

| Requirement | Source Plan | Description | Status | Evidence |
| --- | --- | --- | --- | --- |
| REPRO-01 | 01-02 | Single seeded entry point, keyed sub-sequences, no rogue RNG | ✓ SATISFIED | chokepoint scan clean; test_rng_chokepoint enforces |
| REPRO-02 | 01-02 | One config file, seeds+versions logged every run | ✓ SATISFIED | frozen config + sidecar |
| REPRO-03 | 01-01 | Pinned env pyproject+lockfile pandas<3.0, pytest wired | ✓ SATISFIED | pyproject/uv.lock/testpaths |
| DATA-01 | 01-03 | EU KLEMS input panels (+USA, +NLD) staged with vintage/DOI | ✓ SATISFIED | klems_panel + us_panel parquets, manifest entries |
| DATA-02 | 01-03 | Measured + adjusted TFP staged | ✓ SATISFIED | measured_mfp parquet (3 sources), europrod_ua_adjusted_tfp OK |
| DATA-03 | 01-03 | Margin-cyclicality inputs (profit share) + DLEU optional | ✓ SATISFIED | profit_share in panels; dleu_2020_markups OPTIONAL |
| DATA-04 | 01-03 | Provenance manifest before feeding any deliverable | ✓ SATISFIED | manifest.yaml + D-06 gate test |

No orphaned requirements — all 7 IDs in REQUIREMENTS.md (rows 14-23, 117-123) map to plan frontmatter.

### Documented Deviations (validated, not penalised)

| Deviation | Assessment |
| --- | --- |
| Country set expanded CQST-five → seven (DEU/ESP/FRA/ITA/NLD/GBR/USA) | Honestly documented in codes.yaml, manifest header (D-11), and success criteria. Design decision, accepted. |
| GBR/USA have no published utilization-adjusted TFP | `gbr_usa_adjusted_tfp` carries `status: AT_RISK` with a non-empty OECD-PDB/Solow `fallback` and reason. Honestly recorded, not a silent gap. D-06 gate distinguishes AT_RISK from BLOCKED. |
| pyreadstat added (Stata v110 unreadable by pandas.read_stata) | Documented in klems_panel.py docstring + manifest note; read_stata tried first with graceful fallback. Legitimate executor deviation. |
| NLD sourced from CQST Dec-2021 bundle (contains NL), not Release 2025 | Manifest honestly records NLD is in the bundle; `euklems_intanprod_2025_nld` retained as cross-check reference. Better than plan (single vintage, no drift). |
| OECD flow DF_PDB (v2.0) used instead of legacy DF_PDB_ISIC4_I4 (v1.0) | Manifest note documents the legacy flow is an unresolved external reference on the live endpoint; current v2.0 flow used. Honest. |

### Anti-Patterns Found

None. Source scan of config/repro/data for TODO/FIXME/placeholder/not-implemented returned nothing. No stub returns, no empty-data hardcoding feeding output (derived parquets contain real multi-country data).

### Human Verification Required

1. **Numeric fidelity of ingested source values** — Spot-check a few (country, industry, year) rows in the derived parquets against the upstream EUROPROD-UA / OECD PDB / BEA-BLS source files. Automated checks confirm schema, plausible magnitudes (cost-share bands), and non-collapse of the cost-share formula, but not exact value equality against source. Non-blocking for the phase goal.

### Gaps Summary

No gaps. All five observable truths are verified against the codebase (not just SUMMARY claims): the reproducibility spine is deterministic and enforced by a build-gate test, the environment is pinned with pandas<3.0, and all seven-country panels are staged as committed parquets with a complete provenance manifest that clears the D-06 gate. The three known deviations (seven-country expansion, GBR/USA AT_RISK fallback, pyreadstat) are honestly recorded rather than silently hidden. The single human-verification item (source-value numeric fidelity) is non-blocking.

---

_Verified: 2026-07-03_
_Verifier: Claude (gsd-verifier)_
