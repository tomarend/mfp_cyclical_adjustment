# Phase 1: Reproducibility Spine + Data Provenance - Context

**Gathered:** 2026-07-03
**Status:** Ready for planning

<domain>
## Phase Boundary

Deliver a trustworthy, reproducible foundation and stage every real-data panel Deliverable 0 needs:

1. **Reproducibility spine** — one seeded entry point rooted in a single `numpy.random.SeedSequence(master_seed)`; a single config file holding all calibration parameters and seeds; a pinned environment (`pyproject.toml` + lockfile, `pandas<3.0`) with `pytest` wired as the harness vehicle; seeds and versions logged at every run.
2. **Data provenance** — EU KLEMS (capital cost shares, input growth), measured-MFP series (OECD MFP + CQST-adjusted from Zenodo 14011869), and margin-cyclicality inputs (sector profit share, optional DLEU 2020 markups) staged locally for the CQST five (DEU, ESP, FRA, ITA, GBR), each recorded in a provenance manifest.

**In scope:** environment/seed/config scaffolding + data staging + manifest.
**Out of scope (later phases):** the algebra note (Phase 2), the actual 0a/0b overlap & magnitude analysis (Phase 3), the DGP/estimators/harness (Phases 4–5). No estimation, no simulation, no figures beyond what a data-staging sanity check needs.

</domain>

<decisions>
## Implementation Decisions

### Data acquisition
- **D-01:** Build a **full `sdmx1` programmatic pipeline** for the cleanly-scriptable sources — OECD MFP (SDMX) and any Eurostat series, plus a scripted download of the CQST Zenodo bundle (record 14011869). EU KLEMS **input** panels (capital cost shares, input growth) come from the CQST-bundled Dec-2021 `.dta` files inside the Zenodo bundle, ingested via `pandas.read_stata` *(revised 2026-07-03: supersedes the original manual-Excel wording — the bundled `.dta` is the exact vintage behind CQST Table 2 elasticities, avoiding vintage drift; the EUKLEMS & INTANProd Release 2025 workbooks are still pinned as a manual `read_excel(engine="openpyxl")` reference entry in the manifest)*.
- **D-02:** The pipeline fetches into `data/raw/`; a separate prep/tidy step produces derived country-sector-year panels. Fetch code must be re-runnable to reconstitute `data/raw/` from scratch given the manifest.

### Country set & utilization-adjusted-TFP source *(revised 2026-07-03 during planning)*
- **D-11:** **Country set = DEU, ESP, FRA, ITA, NLD, GBR, USA (seven).** This supersedes the design-doc "CQST five (DEU, ESP, FRA, ITA, GBR)" — that came from the 2024 CQST working paper; the published successor covers NLD not GBR. `PROJECT.md`, `CLAUDE.md`, `ROADMAP.md` still say "five" and are now **stale** — flag for update. Downstream phases inherit this seven-country set.
- **D-12:** **Utilization-adjusted TFP (DATA-02) source = EUROPROD-UA v1.1** (Comin, Quintana, Schmitz & Trigari 2025, *JEEA*, DOI `10.1093/jeea/jvaf003`), single Excel `Europrod-UA_v1_1.xlsx` (v1.1, Oct 2025) hosted by Banco de España: `https://www.bde.es/f/webbe/SES/AnalisisEconomico/Datos_y_recursos/Europrod-UA_v1_1.xlsx` (page: `https://www.bde.es/wbe/en/areas-actuacion/analisis-e-investigacion/recursos/europrod-ua.html`). Covers **DEU/ESP/FRA/ITA/NLD**, annual 1995–2020 (industry + aggregate) and quarterly aggregate to 2025Q2. Ingested via `read_excel(engine="openpyxl")`. **This resolves the DATA-02 `AT_RISK` blocker** (the Zenodo bundle shipped no adjusted output series) for the five EUROPROD countries.
- **D-13:** **GBR + USA sourced separately** — no EUROPROD-UA coverage. Adjusted-TFP fallback = OECD MFP (Productivity DB, SDMX flow `OECD.SDD.TPS:DSD_PDB@DF_PDB_ISIC4_I4`) + a self-built KLEMS Solow residual. GBR **inputs** are available from the CQST Zenodo `.dta` (it includes UK). USA is outside EU KLEMS/EUROPROD entirely — its KLEMS-style inputs need a US source (BEA–BLS integrated industry-level production accounts / OECD); planner to confirm a scriptable source, else file per-series D-06 `AT_RISK` manifest entries. GBR/USA retain a residual `AT_RISK` note for the *adjusted* series (fallback-only, no published utilization adjustment).

### Git & storage policy
- **D-03:** `data/raw/` is **gitignored** (licensing — EU KLEMS/OECD redistribution terms are restrictive — and size). The **provenance manifest, fetch/prep scripts, and small derived/tidied panels** (parquet or csv) ARE committed. Reproducibility model = "manifest + scripts re-fetch raw; derived panels are the committed, versioned analysis inputs."

### Data vintage / DOI pinning
- **D-04:** Pin a **specific EU KLEMS release now** (target: the latest release covering the market economy / ~25-industry set matching CQST Table A.1). Record vintage + release name + DOI/URL + download-date in the manifest during this phase. This resolves the STATE.md EU KLEMS-vintage blocker before any series feeds a deliverable. *(Planner/researcher: confirm the exact current EU KLEMS release and that its industry set aligns with CQST Table A.1; note the OECD MFP 2025 GDP→GVA revamp when pinning the OECD vintage.)*
- **D-05:** The CQST **Zenodo record 14011869** bundle supplies the EU KLEMS **input** `.dta` panels (NOT the stale `tomgschmitz.wordpress.com` URL) — but it ships **no adjusted output series** (`Derived Data/` is empty). The utilization-**adjusted** series themselves now come from **EUROPROD-UA v1.1** — see D-12. *(revised 2026-07-03.)*

### Access-failure handling
- **D-06:** **Manifest-entry-as-gate.** Every required series gets a manifest entry from the outset. If a source is unreachable or its query structure is too awkward to script, record that entry with `status: BLOCKED`, the reason, and a manual-fallback note, and surface it. Phase 1 completes only when **zero required entries are unresolved** — downstream deliverables can never silently run on missing data. (Satisfies success criterion 4: zero manifest entries missing before any series feeds a deliverable.)

### Seed & RNG architecture
- **D-07:** **String-keyed streams.** All RNG streams derive from one master `SeedSequence(master_seed)` via `spawn_key` hashed from a **stable string name** (e.g. `dgp:cell:DEU-C`, `mc:tiny:case_i`). Adding/removing a stream never shifts any other stream's seed — reorder-safe, as REPRO-01 demands. No positional `.spawn(n)` indexing, no `np.random.seed`, no bare `default_rng`, no index-additive seeds.
- **D-08:** **Central RNG factory.** One `rng` module exposes `get_rng(name) -> numpy.random.Generator`, rooted at the config master seed, logging every `(name -> resolved seed)` pair. Modules never touch `SeedSequence` directly. This single choke point makes "no hidden state" auditable — a harness test can assert no other RNG entry point exists.

### Config format
- **D-09:** **`config.yaml` loaded into a frozen typed dataclass.** One human-diffable YAML file (PyYAML) holds all calibration parameters (the design doc's calibration table) + the master seed; loaded into a frozen dataclass with explicit fields/types. Frozen = no mutation = enforced "no hidden state." YAML chosen over JSON to preserve inline per-parameter provenance comments. (pydantic range-validation is a deferred nice-to-have, not v1-required.)

### Run provenance
- **D-10:** **Full per-run JSON sidecar.** Every run writes a provenance sidecar next to its output containing: the resolved master seed + all named sub-seeds, package versions, git hash + dirty/clean flag, and a hash of the resolved config content. Satisfies REPRO-02 ("seeds and versions logged at every run") and makes stale/config-drifted outputs detectable.

### Claude's Discretion
- Exact project package internals beyond the design doc's layout (`config/ theory/ dgp/ estimators/ experiments/ harness/ deliverable0/ figures/ notebooks/`) — plus a `data/` tree (`data/raw/` gitignored, `data/derived/` committed) and an `rng`/provenance utility location, which the layout omits.
- Manifest file format (YAML vs JSON) and exact field set beyond the mandated source/vintage/DOI/download-date — keep it consistent with the config-format choice (YAML) unless the planner finds a reason otherwise.
- Whether the seeded entry point is exposed as a `uv run` console script vs. a `python -m` module (either satisfies "one seeded entry point").
- Derived-panel on-disk format (parquet vs csv) — parquet preferred for typed round-trips unless a reason surfaces.

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Source specification
- `mfp_cyclicality_design_doc.md` — the source spec; coding agents implement its equations, not paraphrases.
  - §19 CONSTITUTION item 10 — "One seeded entry point; explicit logged seeds; no hidden state."
  - §252–332 DELIVERABLE 0 (0a/0b/0c) — defines which series each deliverable consumes (drives the staging list).
  - §454–468 Calibration table — the parameters config.yaml must hold, with per-parameter sources.
  - §471–494 Stack + Project layout — package skeleton to extend with `data/`.
  - §498–550 Notebook scaffold — §510 "Load config and seeds: print git hash, package versions, DGP grid" informs the run-provenance sidecar (D-10).

### Tech stack, version pins, reproducibility conventions
- `CLAUDE.md` — full recommended stack with exact version pins (NumPy 2.5, SciPy 1.18, pandas 2.3.x/`<3.0`, statsmodels 0.14.6, linearmodels 7.0, PyYAML 6.0.3, pytest 9.1.1, `sdmx1` 2.26.0, openpyxl 3.1.5, `uv`), the "What NOT to Use" list (legacy `np.random.seed`, Hydra, Conda, pandas 3.0.3), and the SeedSequence/`spawn` reproducibility guidance behind D-07/D-08.

### Phase requirements & success criteria
- `.planning/ROADMAP.md` §24–33 — Phase 1 goal + four success criteria (bit-identical seeds; single config + pinned env; five panels staged; complete provenance manifest).
- `.planning/REQUIREMENTS.md` — REPRO-01, REPRO-02, REPRO-03, DATA-01, DATA-02, DATA-03, DATA-04 (exact wording of each requirement).

### External data sources (record vintage/DOI/download-date in the manifest)
- CQST replication package — **Zenodo record 14011869** (adjusted MFP series). Authoritative source; supersedes `tomgschmitz.wordpress.com`.
- OECD MFP database — `doi.org/10.1787/data-00686-en` (note the 2025 GDP→GVA revamp when pinning vintage).
- EU KLEMS — latest release covering the market economy / ~25-industry set matching CQST Table A.1 (per-country Excel workbooks; exact release to be confirmed and pinned during execution).
- De Loecker–Eeckhout–Unger (2020) markups — optional secondary robustness input for margin cyclicality (DATA-03), with coverage caveats recorded.

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- None — greenfield. No source code exists yet (repo contains only `CLAUDE.md`, `mfp_cyclicality_design_doc.md`, `.planning/`, and the VS Code workspace file). This phase creates the scaffolding every later phase reuses.

### Established Patterns
- Project layout is prescribed by the design doc (§480) and must be honored: `config/ theory/ dgp/ estimators/ experiments/ harness/ deliverable0/ figures/ notebooks/`. Phase 1 adds `data/` (raw gitignored, derived committed) and the reproducibility utilities (`get_rng`, config loader, provenance sidecar writer).
- Tooling is locked by CLAUDE.md: `uv` + `pyproject.toml` + lockfile, `pandas<3.0`, `pytest` as the harness vehicle.

### Integration Points
- The seeded entry point + `get_rng(name)` factory + frozen-config loader are the contracts EVERY later module (Phase 4 DGP, Phase 5 estimators/harness, Phase 6 tiny MC) inherits — they must be stable and enforceable by a harness test.
- The committed derived panels + provenance manifest are the direct inputs to Phase 3 (Deliverable 0a/0b) and feed the calibration in Phase 6.

</code_context>

<specifics>
## Specific Ideas

- Reproducibility model phrased explicitly: "manifest + scripts re-fetch raw; derived panels are the committed, versioned analysis inputs" (D-03) — a fresh clone reconstitutes everything from committed manifest + scripts + derived panels without needing `data/raw/` in git.
- The single RNG choke point (`get_rng`) is intended to be **testable**: a harness/CI test should be able to assert no other RNG entry point (no `np.random.seed`, no bare `default_rng`) exists in the codebase — turning REPRO-01 from a convention into an enforced gate.

</specifics>

<deferred>
## Deferred Ideas

- pydantic range-validation of config parameters (e.g. `kappa ∈ [0,1]`, `gamma ≥ 0`) — nice guardrail, not v1-required; revisit if calibration bugs surface.
- Actual Deliverable 0a/0b analysis, algebra note, DGP, estimators, harness tests — Phases 2–6, not Phase 1.
- Full experiment grid, SSM correlated-UC, macro ranking — v2, gated by the Deliverable 0 STOP-and-report.

</deferred>

---

*Phase: 01-reproducibility-spine-data-provenance*
*Context gathered: 2026-07-03*
