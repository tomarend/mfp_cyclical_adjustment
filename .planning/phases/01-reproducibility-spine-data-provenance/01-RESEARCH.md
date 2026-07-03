# Phase 1: Reproducibility Spine + Data Provenance - Research

**Researched:** 2026-07-03
**Domain:** Reproducible Python research scaffolding (seeded RNG / frozen config / provenance) + productivity-panel data provenance (EU KLEMS, OECD PDB, CQST Zenodo)
**Confidence:** HIGH on stack + reproducibility mechanics + CQST/EU-KLEMS/OECD provenance (verified live); MEDIUM on exact OECD SDMX measure codes and the DLEU markup coverage

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
- **D-01:** Build a **full `sdmx1` programmatic pipeline** for the cleanly-scriptable sources — OECD MFP (SDMX) and any Eurostat series, plus a scripted download of the CQST Zenodo bundle (record 14011869). EU KLEMS stays a **manual Excel download** (per-country/per-release workbooks; no API) ingested via `pandas.read_excel(engine="openpyxl")`.
- **D-02:** The pipeline fetches into `data/raw/`; a separate prep/tidy step produces derived country-sector-year panels. Fetch code must be re-runnable to reconstitute `data/raw/` from scratch given the manifest.
- **D-03:** `data/raw/` is **gitignored** (licensing — EU KLEMS/OECD redistribution terms are restrictive — and size). The **provenance manifest, fetch/prep scripts, and small derived/tidied panels** (parquet or csv) ARE committed. Reproducibility model = "manifest + scripts re-fetch raw; derived panels are the committed, versioned analysis inputs."
- **D-04:** Pin a **specific EU KLEMS release now** (target: latest covering the market economy / ~25-industry set matching CQST Table A.1). Record vintage + release name + DOI/URL + download-date in the manifest during this phase. Resolves the STATE.md EU KLEMS-vintage blocker. *(Confirm exact release + industry alignment; note the OECD MFP 2025 GDP→GVA revamp when pinning the OECD vintage.)*
- **D-05:** CQST adjusted series are sourced from **Zenodo record 14011869** — NOT the stale `tomgschmitz.wordpress.com` URL in the design doc.
- **D-06:** **Manifest-entry-as-gate.** Every required series gets a manifest entry from the outset. If a source is unreachable or too awkward to script, record `status: BLOCKED`, the reason, and a manual-fallback note, and surface it. Phase 1 completes only when **zero required entries are unresolved**.
- **D-07:** **String-keyed streams.** All RNG streams derive from one master `SeedSequence(master_seed)` via `spawn_key` hashed from a **stable string name** (e.g. `dgp:cell:DEU-C`, `mc:tiny:case_i`). Adding/removing a stream never shifts any other stream's seed. No positional `.spawn(n)` indexing, no `np.random.seed`, no bare `default_rng`, no index-additive seeds.
- **D-08:** **Central RNG factory.** One `rng` module exposes `get_rng(name) -> numpy.random.Generator`, rooted at the config master seed, logging every `(name -> resolved seed)` pair. Modules never touch `SeedSequence` directly. Single choke point — a harness test can assert no other RNG entry point exists.
- **D-09:** **`config.yaml` loaded into a frozen typed dataclass.** One human-diffable YAML file (PyYAML) holds all calibration parameters + the master seed; loaded into a frozen dataclass with explicit fields/types. YAML over JSON to preserve inline per-parameter provenance comments. (pydantic range-validation deferred.)
- **D-10:** **Full per-run JSON sidecar.** Every run writes a provenance sidecar next to its output containing: resolved master seed + all named sub-seeds, package versions, git hash + dirty/clean flag, and a hash of the resolved config content.

### Claude's Discretion
- Exact package internals beyond the design-doc layout (`config/ theory/ dgp/ estimators/ experiments/ harness/ deliverable0/ figures/ notebooks/`) — plus a `data/` tree (`data/raw/` gitignored, `data/derived/` committed) and an `rng`/provenance utility location.
- Manifest file format (YAML vs JSON) and exact field set beyond mandated source/vintage/DOI/download-date — keep consistent with config-format choice (YAML) unless a reason surfaces.
- Whether the seeded entry point is a `uv run` console script vs. `python -m` module.
- Derived-panel on-disk format (parquet vs csv) — parquet preferred unless a reason surfaces.

### Deferred Ideas (OUT OF SCOPE)
- pydantic range-validation of config parameters — nice guardrail, not v1-required.
- Actual Deliverable 0a/0b analysis, algebra note, DGP, estimators, harness tests — Phases 2–6.
- Full experiment grid, SSM correlated-UC, macro ranking — v2, gated by the Deliverable 0 STOP-and-report.
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| REPRO-01 | One seeded entry point roots a single `SeedSequence(master_seed)`; all streams derive from keyed sub-sequences (no `np.random.seed`, no bare `default_rng`, no index-additive seeds) | numpy official parallel-RNG docs confirm the exact D-07 pattern: hash the string name → put the varying id **before** the root seed in a list → `default_rng([name_hash, master_seed])`. Reorder-safe by construction. See Code Examples §1. |
| REPRO-02 | Single config file (YAML/JSON) holds all calibration params and seeds; no hidden state; seeds and versions logged every run | `@dataclass(frozen=True)` + `yaml.safe_load`; sidecar via `importlib.metadata`, `git rev-parse`, `hashlib`. Calibration table to encode = design doc §454–468. See Code Examples §2–3. |
| REPRO-03 | Pinned env via `pyproject.toml` + lockfile with `pandas<3.0`; `pytest` wired | Versions verified live on PyPI (table below). `uv` + `uv.lock`. pandas latest is 3.0.3 — MUST pin `>=2.2,<3.0`. |
| DATA-01 | Stage EU KLEMS panel (capital cost shares, input growth) for DEU/ESP/FRA/ITA/GBR across the market economy, recording vintage/release/DOI/download-date | Current release = **EUKLEMS & INTANProd Release 2025** (data→2021, LLEE). CQST used the **Dec 2021 EU KLEMS release** — already bundled in the Zenodo package as 3 `.dta` files (exact CQST-Table-A.1 vintage). See Data Source Directory. |
| DATA-02 | Stage measured-MFP series — OECD MFP and/or KLEMS Solow residuals + CQST adjusted series (Zenodo 14011869), each with recorded vintage | OECD PDB = `OECD.SDD.TPS:DSD_PDB@DF_PDB_ISIC4_I4` via `sdmx1` source `OECD`. **CRITICAL:** CQST adjusted series are NOT a shipped file — `Derived Data/` is empty; they regenerate via Stata + 2 proprietary Datastream series. Access risk → D-06 BLOCKED entry + fallback. |
| DATA-03 | Stage margin-cyclicality inputs — sector profit share (1−TC/PY) + optional DLEU (2020) markups, with coverage caveats | Profit share derivable from the SAME KLEMS panel (1 − LAB/VA). DLEU markups = optional, US-centric coverage caveat. |
| DATA-04 | Provenance manifest records source, vintage, DOI, download-date for every series before it feeds any deliverable | Manifest schema proposed below; D-06 gate = zero unresolved entries. Live-verified DOIs/URLs supplied for every series. |
</phase_requirements>

## Summary

This is a greenfield scaffolding phase with two independent tracks. **Track A (reproducibility spine)** is low-risk: the stack is fully pinned in CLAUDE.md, all versions verified current on PyPI today, and the one non-trivial mechanic — string-keyed reproducible RNG streams (D-07) — is a **documented numpy pattern**, not an invention. **Track B (data provenance)** carries all the real uncertainty, and live investigation resolved most of it and surfaced one material risk.

Resolved live: The CQST replication package (Zenodo **10.5281/zenodo.14011869**, published 2024-10-30, a single 93 MB ZIP, 76 files) was downloaded and its README + code inspected. It **already bundles the exact EU KLEMS panel CQST used** — the **December 2021 EU KLEMS release** (LLEE), restricted to DE/ES/FR/IT/UK, as three Stata `.dta` files (national/capital/growth accounts). The current public release is **EUKLEMS & INTANProd Release 2025** (data through 2021). The OECD MFP database (DOI `10.1787/data-00686-en`) is the **Productivity Database** — SDMX flow `OECD.SDD.TPS:DSD_PDB@DF_PDB_ISIC4_I4`, queryable through `sdmx1`'s built-in `OECD` source (points at the current `sdmx.oecd.org` endpoint; the old `stats.oecd.org` is the legacy `OECD_JSON` source — avoid it).

**The one material risk (must be a D-06 gated manifest entry):** CQST's utilization-**adjusted** TFP series are **not shipped as a data file**. The package's `Derived Data/` folder is empty by design; the adjusted series are produced by running `TFP_Master_Code.do` (Stata, ~12 min), which requires two proprietary Refinitiv Datastream series (`Confidential_equity_risk_premia.csv`, `Confidential_s&p.csv`) that are deliberately excluded. Extracting CQST-adjusted MFP therefore needs either a Stata license + the two confidential series, or the published series from the JEEA article / authors. Deliverable 0a/0b do **not** strictly depend on the CQST-adjusted series (they can run on OECD MFP and/or a self-constructed KLEMS Solow residual, with CQST-adjusted as a *comparison*), so this should be a `status: AT_RISK` manifest entry with an explicit fallback — exactly the case D-06 was written for.

**Primary recommendation:** Stage the KLEMS panel from the CQST-bundled `.dta` files (guaranteed Table-A.1 alignment and the exact vintage behind CQST's elasticities) as the *analysis input*, and additionally pin **EUKLEMS & INTANProd Release 2025** as the current fresh-download reference; drive OECD PDB through `sdmx1` source `OECD`; script the Zenodo download via the Zenodo REST API; and implement the RNG factory with the documented `default_rng([blake2b(name), master_seed])` pattern.

## Standard Stack

The stack is locked by CLAUDE.md. Versions below were **verified live on PyPI 2026-07-03** (not training data).

### Core
| Library | Pin | Latest on PyPI (2026-07-03) | Purpose | Notes |
|---------|-----|------------------------------|---------|-------|
| Python | 3.12 or 3.13 | — | Runtime | Per CLAUDE.md |
| numpy | 2.5.0 | 2.5.0 (2026-06-21) | RNG (`SeedSequence`/`Generator`), DGP later | Current |
| scipy | 1.18.0 | 1.18.0 (2026-06-19) | transitive + later MLE | Current |
| pandas | **>=2.2,<3.0** (e.g. 2.3.x) | **3.0.3 (2026-05-11)** | panel container, Stata/Excel/CSV IO | **DO NOT take latest.** 3.0 postdates statsmodels 0.14.6 / linearmodels 7.0 — unvalidated. Hard pin `<3.0`. |
| PyYAML | 6.0.3 | 6.0.3 (2025-09-25) | `config.yaml` load | `yaml.safe_load` only |
| pytest | 9.1.1 | 9.1.1 (2026-06-19) | harness vehicle (REPRO-03) | Current |
| sdmx1 | 2.26.0 | 2.26.0 (2026-04-04) | OECD PDB + Eurostat SDMX (D-01) | Imports as `import sdmx`. Not yet installed in this env — plan-phase `uv add`. |
| openpyxl | 3.1.5 | 3.1.5 (2024-06-28) | EU KLEMS `.xlsx` (D-01) | `read_excel(engine="openpyxl")` |
| pyarrow | (transitive) | 24.0.0 (2026-04-21) | parquet derived panels | Needed for `to_parquet` (D-03 discretion) |
| requests | latest | — | Zenodo REST download (D-01/D-05) | — |

**Also present later, not Phase-1-critical:** statsmodels 0.14.6, linearmodels 7.0, matplotlib 3.11.0, sympy 1.14.0, joblib 1.5.3.

### Development / Reproducibility Tools
| Tool | Latest | Purpose |
|------|--------|---------|
| uv | 0.11.26 (2026-06-30) | env + `uv.lock` (REPRO-03); provides the single `uv run` entry point |
| ruff | 0.15.20 (2026-06-25) | optional lint/format |
| git | — | provenance (`git rev-parse HEAD` + dirty flag → sidecar, D-10) |

### Alternatives Considered (rejected by CLAUDE.md "What NOT to Use")
| Instead of | Rejected alternative | Reason |
|------------|----------------------|--------|
| `SeedSequence` string-key | `np.random.seed()` / index-additive seeds | global mutable state; reorder-fragile (REPRO-01 forbids) |
| PyYAML + frozen dataclass | Hydra / OmegaConf | multi-source runtime merge = hidden state |
| uv + pyproject | Conda | no compiled non-Python deps; adds a second ecosystem |
| `sdmx1` source `OECD` (sdmx.oecd.org) | `pandaSDMX`; `sdmx1` source `OECD_JSON` (stats.oecd.org) | pandaSDMX is the superseded fork; `OECD_JSON` is the legacy endpoint with known SSL issues |

**Installation (plan-phase):**
```bash
uv init && uv add "numpy==2.5.0" "scipy==1.18.0" "pandas>=2.2,<3.0" "pyyaml==6.0.3" \
  "pytest==9.1.1" "sdmx1==2.26.0" "openpyxl==3.1.5" "pyarrow" "requests" \
  "statsmodels==0.14.6" "linearmodels==7.0" "matplotlib==3.11.0"
uv add --dev "ruff"
```

## Architecture Patterns

### Recommended Project Structure
Design-doc §480 layout, extended per CONTEXT discretion with `data/` + reproducibility utilities:
```
project/
├── config/
│   ├── config.yaml            # D-09: calibration table (design doc §454-468) + master_seed
│   └── __init__.py            # frozen-dataclass loader (load_config -> Config)
├── repro/                     # (name at planner discretion) the spine
│   ├── rng.py                 # D-07/D-08: get_rng(name) -> Generator; single choke point
│   └── provenance.py          # D-10: write_sidecar(output_path, config, seeds)
├── data/
│   ├── raw/                   # D-03: GITIGNORED (licensing + size)
│   ├── derived/               # D-03: COMMITTED tidy panels (parquet)
│   ├── fetch/                 # D-01/D-02: sdmx1 + Zenodo fetch scripts (re-runnable)
│   ├── prep/                  # D-02: raw -> tidy country-sector-year panel
│   └── manifest.yaml          # DATA-04: provenance manifest (D-06 gate)
├── theory/  dgp/  estimators/  experiments/  harness/  deliverable0/  figures/
├── notebooks/                 # 00_design_audit.ipynb (Phase 6)
├── pyproject.toml  uv.lock
└── tests/                     # pytest: RNG-choke-point test, config-freeze test, manifest-complete test
```

### Pattern 1: Single RNG choke point (D-07/D-08)
**What:** One `get_rng(name)` rooted at the config master seed; string name hashed deterministically and placed **before** the root seed. **When:** every module needing randomness imports `get_rng`, never `SeedSequence`/`default_rng` directly. See Code Examples §1. A pytest can grep the tree to assert no other RNG entry point exists (turns REPRO-01 into an enforced gate — CONTEXT `<specifics>`).

### Pattern 2: Frozen config from YAML (D-09)
**What:** `@dataclass(frozen=True)` with explicit typed fields; `yaml.safe_load` → dataclass. Frozen = no mutation = "no hidden state." **When:** loaded once at the entry point, passed by value. See Code Examples §2.

### Pattern 3: Per-run provenance sidecar (D-10)
**What:** JSON next to each output: git hash + dirty flag, package versions (`importlib.metadata`), resolved seed map from the RNG factory's log, config-content hash. See Code Examples §3.

### Pattern 4: Fetch → raw → prep → derived (D-02/D-03)
**What:** `data/fetch/*` writes only into `data/raw/` (gitignored); `data/prep/*` reads raw, emits tidy `data/derived/*.parquet` (committed). Every fetch is idempotent and manifest-driven so a clone reconstitutes raw from manifest + scripts. **Anti-pattern:** analysis code reading `data/raw/` directly — it must read only committed derived panels.

### Anti-Patterns to Avoid
- **Any RNG entry point other than `get_rng`** — defeats REPRO-01; the choke-point test must fail the build.
- **Reading `data/raw/` from analysis/deliverable code** — breaks the "derived panels are the committed inputs" contract (D-03).
- **Taking pandas 3.0.x** — unvalidated against the pinned statsmodels/linearmodels.
- **Positional `.spawn(n)` or `seed + i`** — reorder-fragile; explicitly forbidden (D-07).
- **Python builtin `hash(name)` for seeds** — salted per-process (`PYTHONHASHSEED`), non-reproducible. Use `hashlib`.

## Don't Hand-Roll

| Problem | Don't build | Use instead | Why |
|---------|-------------|-------------|-----|
| Reproducible per-stream seeds | custom seed arithmetic | `SeedSequence` + `hashlib` name hash (documented pattern) | numpy already guarantees 128-bit-pool independence & collision bounds |
| OECD SDMX query/parse | raw `requests` + XML parsing | `sdmx1` source `OECD` | handles SDMX-ML 2.1, agency routing, pandas conversion |
| Reading CQST KLEMS data | re-download + re-clean EU KLEMS | `pandas.read_stata` on the bundled `.dta` | the exact Dec-2021 vintage, already restricted to the 5 countries + 25 industries |
| Zenodo download | hardcoded file URL | Zenodo REST API `GET /api/records/14011869` → `files[].links.self` | version-stable, gives checksums/sizes for the manifest |
| Env pinning | pip freeze by hand | `uv.lock` | hash-verified, reproducible |

**Key insight:** Almost nothing in this phase is a genuine build. The value is *provenance discipline* — recording exact vintages/DOIs and wiring the reproducibility contracts — not novel code.

## Data Source Directory

The concrete deliverable of Track B. Every entry below has a live-verified DOI/URL and a recommended access route. These populate `data/manifest.yaml` (DATA-04).

### DATA-01 — EU KLEMS (capital cost shares, input growth)
| Field | Value |
|-------|-------|
| **Headline pinned release (D-04)** | **EUKLEMS & INTANProd — Release 2025**, data through 2021 |
| Provider / URL | Luiss Lab of European Economics (LLEE), https://euklems-intanprod-llee.luiss.it/ |
| Methodology ref | Bontadini, Corrado, Haskel, Iommi, Jona-Lasinio (2023) |
| Formats | `.xlsx`, `.csv`, `.rds`, `.dta` (per module) |
| Modules | national accounts, capital accounts, labour accounts, growth accounting |
| Industry set | 25 NACE Rev.2 market-economy industries (matches CQST Table A.1) |
| **Exact vintage CQST used** | **December 2021 EU KLEMS release** (LLEE) — bundled in the Zenodo package as `Original Data/KLEMS 2021/{national accounts,capital accounts,growth accounts}.dta`, already restricted to DE/ES/FR/IT/UK |
| Supplementary CQST files | `UK_Growth-Accounts_SDB_2019.xlsx` (2019 wiiw release — corrects a CAP_QI error in UK sector H); `DE_Capital_SDB_2019.xlsx` (2019 release — asset depreciation rates absent from the Dec-2021 release) |

**Recommendation:** For DATA-01, stage the **CQST-bundled `.dta`** as the analysis input (guarantees the same vintage as CQST's Table 2 elasticities that Phase 3/0b consumes — avoids vintage drift), read with `pandas.read_stata`. *Additionally* record the current **Release 2025** as the fresh-download reference in the manifest. Vintage pin for both is unambiguous.

**Exact variable names** (from CQST `D1 - KLEMS data.do`, keys `nace_r2_code`, `geo_code`, `year`):
- growth accounts: `CAP_QI` (capital-services quantity index), `LAB_QI` (labour QI), `LAB` (labour compensation)
- national accounts: `EMP`, `H_EMP` (hours), `GO_CP`/`GO_PI` (gross output, current price / price index), `II_CP`/`II_PI` (intermediate inputs), `VA_CP`/`VA_PI` (value added)
- capital accounts: `K_GFCF`, `Ip_GFCF`, `Kq_GFCF` + per-asset stocks
- **Capital cost share** = capital compensation / total cost, with capital compensation = gross operating surplus = `VA − LAB` (or asset rental-rate weighted). **Input growth** = Δlog of `CAP_QI`, `LAB_QI`, and real materials (`II_CP`/`II_PI`).

### DATA-02 — Measured MFP
| Series | Source | DOI / access | Vintage pin | Status |
|--------|--------|--------------|-------------|--------|
| OECD MFP (industry) | OECD Productivity Database (PDB) | DOI **10.1787/data-00686-en**; SDMX `OECD.SDD.TPS:DSD_PDB@DF_PDB_ISIC4_I4` (DSD v2.0), endpoint `sdmx.oecd.org`, via `sdmx1` source `OECD` | pin by **extraction date + DSD version** (SDMX has no discrete vintage labels); note OECD industry MFP decomposes **GVA** (the 2025 GVA framing) | OK — scriptable |
| KLEMS Solow residual | self-constructed from DATA-01 panel | derived; provenance = KLEMS vintage | derived-panel commit hash | OK |
| **CQST adjusted MFP** | CQST replication pkg | Zenodo **10.5281/zenodo.14011869** | pkg publication 2024-10-30 | **AT_RISK — see below** |

**CQST-adjusted access risk (make this a D-06 gated entry):** The Zenodo package's `Derived Data/` is **empty by design**; the adjusted TFP series are produced by running `Codes/TFP_Master_Code.do` (Stata, ~12 min) which needs two proprietary Refinitiv Datastream series (`Confidential_equity_risk_premia.csv`, `Confidential_s&p.csv`) that are **not provided**. So the adjusted series cannot be lifted as a CSV.
- **Fallback 1:** obtain the published adjusted series from the JEEA article's supplementary materials, or from the authors (Tom Schmitz, t.schmitz@qmul.ac.uk).
- **Fallback 2:** proceed with OECD MFP and/or the self-constructed KLEMS Solow residual as the "measured" series; treat CQST-adjusted as a *comparison* that Deliverable 0a/0b do not strictly require. Record the limitation.

### DATA-03 — Margin-cyclicality inputs
| Series | Source | Access | Note |
|--------|--------|--------|------|
| Sector profit share `1 − TC/PY` | **derivable from the same KLEMS panel** = 1 − labour share = 1 − `LAB`/`VA` (gross operating surplus share) | no separate download | primary input; same vintage as DATA-01 |
| (alt) Eurostat `nama_10_a64` (VA, compensation of employees) | Eurostat SDMX | via `sdmx1` (Eurostat source) | cross-check only |
| DLEU (2020) markups | De Loecker, Eeckhout, Unger (2020, QJE) replication data | QJE Dataverse / author site | **optional secondary**; firm-level, **US/Compustat-centric — European KLEMS-sector coverage is limited**; record caveat |

### DATA-02 anchor — CQST Zenodo bundle (also delivers DATA-01 `.dta` + elasticities)
| Field | Value |
|-------|-------|
| Record | **14011869**; DOI **10.5281/zenodo.14011869**; published 2024-10-30; resource type Dataset |
| Title | "Replication package for *Revisiting Productivity Dynamics in Europe: A New Measure of Utilization-Adjusted TFP Growth*" (Comin, Quintana, Schmitz, Trigari) |
| File | single `Replication Package (no confidential data).zip`, **93,273,305 bytes**, 76 files |
| Scripted download | `GET https://zenodo.org/api/records/14011869` → `files[0].links.self` (gives size + checksum for the manifest) |
| Contents | `Codes/` (Stata `.do`, entry = `TFP_Master_Code.do`), `Original Data/KLEMS 2021/` (3 `.dta` + 2 legacy `.xlsx`), Capacity Utilization Survey, Instruments, Interest rates, IO tables, BLS US data, `README/README.pdf` |
| CQST Table 2 elasticities (needed by Phase 3 / 0b) | computed by `Codes/E1 - Compute factor elasticities.do`; **simplest route is to transcribe them from the published paper Table 2** rather than re-run Stata |

**Country / industry code mapping (record once, reuse everywhere):**
- Project uses ISO3: `DEU, ESP, FRA, ITA, GBR`. CQST/KLEMS `geo_code` uses `DE, ES, FR, IT, UK`. OECD SDMX `REF_AREA` uses ISO3 (`DEU`…). A single mapping table belongs in `config/`.
- 25 industries for DE/FR/IT/UK; **ES has 23** (no `C20`/`C21` split, no `C26`/`C27` split). Exact NACE Rev.2 codes: `C10_C12 C13_C15 C16_C18 C20 C21 C22_C23 C24_C25 C26 C27 C28 C29_C30 C31_C33 D E F G H I J58_J60 J61 J62_J63 K M_N R S`.
- CQST European sample: ~1996–2018 (IT ends 2017), with 1995 retained for first growth rate → ~22–23 annual obs/cell (design-doc `T` = 23–28).

### Proposed manifest schema (DATA-04, D-06)
```yaml
# data/manifest.yaml
- id: eu_klems_dec2021_cqst        # slug
  requirement: DATA-01
  source: "EU KLEMS Dec 2021 release (LLEE), via CQST Zenodo bundle"
  vintage: "December 2021 release; data through 2021"
  doi: "10.5281/zenodo.14011869"          # bundle DOI
  url: "https://zenodo.org/records/14011869"
  files: ["Original Data/KLEMS 2021/growth accounts.dta", ...]
  download_date: "2026-07-03"
  sha256: "<from zenodo files[].checksum>"
  access: scripted                         # scripted | manual
  status: OK                               # OK | AT_RISK | BLOCKED
  fallback: null
- id: cqst_adjusted_mfp
  requirement: DATA-02
  status: AT_RISK
  reason: "Derived Data/ empty; needs Stata + 2 confidential Datastream series"
  fallback: "OECD PDB + KLEMS Solow residual as measured series; request series from authors"
```
The D-06 gate = a pytest asserting `status` is not `BLOCKED`/unresolved for any entry whose `requirement` feeds a deliverable.

## Common Pitfalls

### Pitfall 1: Assuming the CQST-adjusted series is a downloadable file
**What goes wrong:** Planner budgets "download CQST adjusted MFP CSV"; it doesn't exist in the package. **Why:** `Derived Data/` ships empty; regeneration needs Stata + excluded proprietary series. **Avoid:** treat as `AT_RISK` with fallback (above); don't let it block Phase 1 completion (D-06). **Warning sign:** any task that reads an "adjusted" CSV path from the ZIP.

### Pitfall 2: Vintage drift between KLEMS panel and CQST elasticities
**What goes wrong:** Staging a fresh Release-2025 KLEMS while using CQST's Table 2 elasticities → input growth and elasticities come from different vintages. **Avoid:** for reproducing CQST numbers (0b), use the **CQST-bundled Dec-2021 `.dta`** as the panel; keep Release 2025 as a separate documented reference. **Warning sign:** Phase 3 contamination numbers not matching CQST orders of magnitude.

### Pitfall 3: `sdmx1` OECD source confusion
**What goes wrong:** Using source `OECD_JSON` (legacy `stats.oecd.org`, SSL issues) or `pandaSDMX`. **Avoid:** use `sdmx1` source **`OECD`** (current `sdmx.oecd.org`, SDMX-ML 2.1), pass `agency_id="OECD.SDD.TPS"` explicitly on structure queries (the default `ALL` provider may miss the unit). `OECD3` (SDMX 3.0) is an alternative but `OECD` is the safe default.

### Pitfall 4: Non-deterministic string→seed hashing
**What goes wrong:** `hash(name)` for the spawn key → different seeds each process (`PYTHONHASHSEED` salt) → REPRO-01 fails silently. **Avoid:** `hashlib` (e.g. `blake2b(name.encode(), digest_size=8)`), and place the name-hash **before** the master seed in the list (documented reorder-safe ordering). **Warning sign:** two runs, same config, different logged sub-seeds.

### Pitfall 5: pandas 3.0 slipping in
**What goes wrong:** `uv add pandas` grabs 3.0.3 (current latest) → untested against statsmodels 0.14.6 / linearmodels 7.0. **Avoid:** hard constraint `pandas>=2.2,<3.0` and assert it in a test. **Warning sign:** copy-on-write / PyArrow-string dtype surprises later.

### Pitfall 6: OECD PDB has no discrete "vintage"
**What goes wrong:** Trying to record an OECD release label like a DOI vintage. **Avoid:** pin by **extraction timestamp + DSD version (v2.0) + dataflow id**; snapshot the raw SDMX response into `data/raw/`. Note the GVA-based framing (OECD industry MFP decomposes gross value added).

## Environment Availability

| Dependency | Required by | Available (this env) | Notes / fallback |
|------------|-------------|----------------------|------------------|
| Network → `zenodo.org` | CQST download (DATA-02) | ✓ (downloaded 93 MB live) | — |
| Network → `sdmx.oecd.org` | OECD PDB (DATA-02) | ✓ (dataflow registry queried live) | — |
| Network → `euklems-intanprod-llee.luiss.it` | EU KLEMS Release 2025 (DATA-01) | ✓ | CQST-bundled `.dta` avoids needing a fresh pull |
| `sdmx1` | D-01 pipeline | ✗ (not installed) | plan-phase `uv add sdmx1==2.26.0` |
| `uv` | REPRO-03 | verify at plan time | de-facto standard; install if absent |
| git | provenance sidecar (D-10) | **✗ — repo is not a git repo yet** | `git init` is an implicit Phase-1 task; sidecar must degrade gracefully if no git |
| **Stata** | regenerate CQST-adjusted series (DATA-02 fallback path) | almost certainly **✗** | **blocking for that one path** → use DATA-02 Fallback 2 (OECD + KLEMS Solow residual) |

**Missing with no fallback:** none blocks Phase 1 completion under D-06 (the only hard-blocked item, Stata-regenerated CQST-adjusted series, has a documented fallback and is not required by 0a/0b).
**Note:** the working directory is **not yet a git repo** — `git init` + `.gitignore` (with `data/raw/`) is part of this phase, and `provenance.py` must handle the "no git / dirty" cases.

## State of the Art

| Old approach | Current approach | When changed | Impact |
|--------------|------------------|--------------|--------|
| CQST at `tomgschmitz.wordpress.com` | Zenodo 14011869 | 2024-10-30 | D-05: use Zenodo; the design-doc URL is stale |
| EU KLEMS Dec-2021 release (CQST) | EUKLEMS & INTANProd Release 2025 (data→2021) | 2025 | pin Release 2025 as current; keep Dec-2021 for CQST reproduction |
| OECD `stats.oecd.org` SDMX-JSON | `sdmx.oecd.org` SDMX-ML 2.1 (`sdmx1` source `OECD`) | ~2024 | use `OECD`, not legacy `OECD_JSON` |
| `pandaSDMX` | `sdmx1` (import `sdmx`) | — | CLAUDE.md pick confirmed |
| `np.random.seed` global state | `SeedSequence([hash(name), master_seed])` | numpy ≥1.17, current guidance | the documented reorder-safe pattern (D-07) |

**Deprecated/avoid:** pandas 3.0.x (unvalidated here), `OECD_JSON`/`pandaSDMX`, Hydra, Conda, builtin `hash()` for seeds.

## Open Questions

1. **Exact OECD PDB MEASURE + industry codes for MFP growth.**
   - Known: flow `OECD.SDD.TPS:DSD_PDB@DF_PDB_ISIC4_I4`, DSD `DSD_PDB` v2.0, endpoint `sdmx.oecd.org`, `sdmx1` source `OECD`.
   - Unclear: the precise `MEASURE` code for MFP growth and the ISIC4 industry code list (the structure JSON endpoint returned only the dataflow list on `references=all`; the DSD needs a direct `/datastructure/OECD.SDD.TPS/DSD_PDB/latest` fetch to enumerate).
   - Recommendation: resolve at execution via `sdmx.Client("OECD").datastructure("DSD_PDB")` (or the raw URL above); a MEDIUM-confidence 30-minute task, not a blocker.
2. **Is the CQST-adjusted series recoverable without Stata?**
   - Known: not shipped; regeneration needs Stata + 2 confidential series.
   - Recommendation: file the D-06 `AT_RISK` entry; email authors; otherwise Fallback 2. Decide before Phase 3.
3. **DLEU (2020) European coverage at KLEMS-sector level.**
   - Known: firm-level, US/Compustat-heavy. Optional secondary (DATA-03).
   - Recommendation: manifest it as `optional` with a coverage caveat; do not gate Phase 1 on it.

## Sources

### Primary (HIGH — live-verified 2026-07-03)
- Zenodo REST API, record 14011869 — DOI `10.5281/zenodo.14011869`, published 2024-10-30, single 93 MB ZIP (76 files); downloaded and inspected. https://zenodo.org/api/records/14011869
- CQST `README.pdf` (in the package) — confirms Dec-2021 EU KLEMS vintage, empty `Derived Data/`, the 2 confidential Datastream series, per-source provenance tables.
- CQST `Codes/0 - Globals.do`, `D1 - KLEMS data.do` — exact country/industry sets, sample years, KLEMS variable names.
- OECD SDMX registry, `sdmx.oecd.org/public/rest/dataflow/all` — confirms `OECD.SDD.TPS:DSD_PDB@DF_PDB_ISIC4_I4` (+ `DSD_PDB` v2.0 "Productivity Database"). https://sdmx.oecd.org/public/rest/dataflow
- PyPI JSON API — live versions for all pinned packages (table above).
- numpy official parallel-RNG docs — confirms the `SeedSequence` string-key / `[name_hash, root_seed]` reorder-safe pattern and collision bounds. https://numpy.org/doc/stable/reference/random/parallel.html

### Secondary (MEDIUM — official docs, one source)
- EUKLEMS & INTANProd LLEE portal — Release 2025 (data→2021), formats, modules, Bontadini et al. (2023). https://euklems-intanprod-llee.luiss.it/
- `sdmx1` sources doc — OECD source IDs (`OECD` = sdmx.oecd.org current; `OECD_JSON` = legacy). https://sdmx1.readthedocs.io/en/latest/sources.html
- OECD Compendium of Productivity Indicators 2025 — industry MFP as GVA decomposition (GVA framing). https://www.oecd.org/en/publications/oecd-compendium-of-productivity-indicators-2025_b024d9e1-en/full-report/industry-level-multifactor-productivity-growth_4ff3d5c3.html

### Tertiary (LOW — flagged for validation)
- Exact OECD PDB `MEASURE`/industry codes (Open Question 1) — resolve at execution.
- DLEU (2020) European KLEMS-sector coverage (Open Question 3) — optional input.

## Code Examples

### §1 — RNG factory (D-07/D-08, REPRO-01)
```python
# repro/rng.py  — Source pattern: numpy.org/doc/stable/reference/random/parallel.html
from __future__ import annotations
import hashlib
import numpy as np

_LOG: dict[str, int] = {}   # name -> resolved first entropy word (for the D-10 sidecar)

def _name_to_int(name: str) -> int:
    # hashlib (NOT builtin hash(): that is PYTHONHASHSEED-salted, non-reproducible)
    return int.from_bytes(hashlib.blake2b(name.encode(), digest_size=8).digest(), "big")

def get_rng(name: str, master_seed: int) -> np.random.Generator:
    # varying id BEFORE the root seed -> adding/removing streams never shifts others
    ss = np.random.SeedSequence([_name_to_int(name), master_seed])
    _LOG[name] = int(ss.entropy[0]) if isinstance(ss.entropy, (list, tuple)) else int(ss.entropy)
    return np.random.default_rng(ss)

def resolved_seed_log() -> dict[str, int]:
    return dict(_LOG)
```

### §2 — Frozen config from YAML (D-09, REPRO-02)
```python
# config/__init__.py
from dataclasses import dataclass
from pathlib import Path
import yaml

@dataclass(frozen=True)
class Config:
    master_seed: int
    mu_bar: float; gamma: float; alpha_K_bar: float
    kappa: float; rho: float; delta: float
    phi_u: float; phi_mu: float; T: int
    # extend to the full design-doc §454-468 calibration table

def load_config(path: str | Path = "config/config.yaml") -> Config:
    with open(path) as f:
        return Config(**yaml.safe_load(f))
```

### §3 — Per-run provenance sidecar (D-10, REPRO-02)
```python
# repro/provenance.py
import json, hashlib, subprocess
from importlib.metadata import version, PackageNotFoundError
from pathlib import Path

def _git(*args) -> str | None:
    try:
        return subprocess.check_output(["git", *args], text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        return None  # degrade gracefully: repo may not be initialised yet

def write_sidecar(output_path: str | Path, config_text: str, seeds: dict[str, int]) -> Path:
    pkgs = {}
    for p in ("numpy","scipy","pandas","statsmodels","linearmodels","sdmx1","matplotlib"):
        try: pkgs[p] = version(p)
        except PackageNotFoundError: pkgs[p] = None
    sidecar = {
        "git_hash": _git("rev-parse", "HEAD"),
        "git_dirty": bool(_git("status", "--porcelain")),  # None-safe -> False
        "packages": pkgs,
        "resolved_seeds": seeds,
        "config_sha256": hashlib.sha256(config_text.encode()).hexdigest(),
    }
    out = Path(output_path).with_suffix(Path(output_path).suffix + ".provenance.json")
    out.write_text(json.dumps(sidecar, indent=2, sort_keys=True))
    return out
```

### §4 — Scripted OECD PDB fetch (D-01, DATA-02)
```python
# data/fetch/oecd_pdb.py
import sdmx  # package is sdmx1, imported as sdmx
oecd = sdmx.Client("OECD")                       # -> sdmx.oecd.org (current), NOT OECD_JSON
# resolve exact MEASURE/industry codes first (Open Question 1):
dsd = oecd.datastructure("DSD_PDB", agency_id="OECD.SDD.TPS")
msg = oecd.data(
    "DSD_PDB@DF_PDB_ISIC4_I4",
    key={"REF_AREA": ["DEU","ESP","FRA","ITA","GBR"]},  # confirm dim id from dsd
    params={"startPeriod": "1995"},
)
df = sdmx.to_pandas(msg)   # snapshot raw response into data/raw/ for vintage pinning
```

### §5 — Scripted Zenodo download (D-01, D-05, DATA-02)
```python
# data/fetch/cqst_zenodo.py
import requests, hashlib
r = requests.get("https://zenodo.org/api/records/14011869", timeout=60).json()
f = r["files"][0]                                  # single ZIP
url, checksum = f["links"]["self"], f["checksum"]  # record checksum in manifest
blob = requests.get(url, timeout=600).content
# -> write to data/raw/, verify md5, then read the .dta via pandas.read_stata
```

### §6 — Reading the CQST-bundled KLEMS panel (DATA-01)
```python
import pandas as pd
base = "data/raw/Replication Package (no confidential data)/Original Data/KLEMS 2021"
ga = pd.read_stata(f"{base}/growth accounts.dta")    # CAP_QI, LAB_QI, LAB
na = pd.read_stata(f"{base}/national accounts.dta")  # VA_CP, GO_CP, II_CP, EMP, H_EMP, ...
ca = pd.read_stata(f"{base}/capital accounts.dta")   # K_GFCF, Kq_GFCF, per-asset stocks
# merge on ["nace_r2_code","geo_code","year"]; capital cost share = (VA_CP - LAB)/total_cost
```

## Metadata

**Confidence breakdown:**
- Standard stack / versions: **HIGH** — every version live-queried on PyPI today.
- Reproducibility mechanics (RNG/config/sidecar): **HIGH** — RNG pattern confirmed by official numpy docs; config/sidecar are standard-library idioms.
- CQST provenance (Zenodo, KLEMS vintage, adjusted-series risk): **HIGH** — package downloaded and README/code read directly.
- EU KLEMS current release: **HIGH** (Release 2025, data→2021, LLEE) — one official source.
- OECD PDB routing: **HIGH** on flow id / source; **MEDIUM** on exact MEASURE/industry codes (Open Question 1).
- DLEU markups: **LOW/MEDIUM** — optional, coverage caveat unverified in detail.

**Nyquist validation:** DISABLED in `.planning/config.json` → Validation Architecture section intentionally omitted.

**Research date:** 2026-07-03
**Valid until:** ~2026-08-03 for versions/DOIs (stable); re-check EU KLEMS release + OECD DSD version if planning slips a quarter.
