# Project Research Summary

**Project:** Cyclical-Adjustment Decomposition + Audit
**Domain:** Structural Monte Carlo design-audit / econometric estimator comparison (Python), replication-grade economics paper artefact
**Researched:** 2026-07-03
**Confidence:** HIGH (methodology, stack versions, statsmodels capability verdict, architecture pattern, and Constitution-derived feature/pitfall claims are all source-verified or directly traced to the project's own design doc); MEDIUM (real-data sourcing/vintage specifics — verified against current official pages but subject to change); LOW (EU KLEMS-specific ingestion tooling — no dedicated Python client exists)

## Executive Summary

This is not a software product in the conventional sense — it is a referee-facing analytical artefact (a reproducible Python package plus a paper draft) that structurally audits two families of cyclical-MFP-adjustment estimators (IV/utilisation-adjustment à la CQST 2024 JEEA, and unobserved-components/state-space) against a *planted*, known technology process. Experts build this kind of artefact by deriving the bias analytically first (algebra before simulation — the project's own hardest constitutional gate), then confirming it in a minimal simulation, and only then scaling to a full grid — never the reverse. The recommended stack is a standard, current (2026) Python numerical/econometrics stack — NumPy 2.5, SciPy 1.18, pandas 2.3.x (pinned below 3.0), `statsmodels` 0.14.6, `linearmodels` 7.0, managed with `uv` — with `numpy.random.Generator`/`SeedSequence`-based seeding as the reproducibility backbone.

The single most consequential technical finding across all four research files is that **`statsmodels`' `UnobservedComponents` convenience class cannot express correlated trend-cycle innovations** — this was verified directly against the library's source code (diagonal-only writes to the state covariance matrix), not just documentation. The fix is well-scoped (a ~100–200 line `MLEModel` subclass with a Cholesky-parameterised innovation covariance) but is real engineering effort, and the design doc's own v1/v2 boundary already correctly defers it: v1 needs only the orthogonal-innovation benchmark model for the 0c tiny Monte Carlo; the correlated-UC robustness variant is v2 work. A second load-bearing finding is architectural: the project's central intellectual claim (estimators never see planted truth; contamination emerges structurally, not additively) can and should be enforced as a *type-level* property — a DGP that returns a `(Observables, Truth)` tuple where `estimators/` never imports the `Truth` type at all — rather than as a code-review discipline that erodes under deadline pressure.

The primary risks are not modeling risk but discipline and data-provenance risk. The Constitution's hard sequencing gate (algebra before simulation; Deliverable 0 before any grid work) is the main safeguard against a "tuned simulation" that reverse-engineers a story to fit code output — this must be enforced structurally (e.g., harness refuses to run without a referenced closed-form expression) not just by intent. Real-data risk is concrete and immediate: EU KLEMS is several non-interchangeable, conflated products across NACE vintages (Groningen/GGDC legacy, LUISS-hosted 2023 release, wiiw's distinct `euklems.eu` product); the OECD Productivity Database underwent a 2025 revamp that changed its output concept from GDP to GVA; and CQST's actual published replication package lives on Zenodo (record 14011869), not the stale `tomgschmitz.wordpress.com` URL the design doc cites. None of these are blocking, but each must be resolved with a documented vintage/DOI/download-date *before* it feeds Deliverable 0a/0b, and the HP-filter's well-known endpoint bias on a ~28-observation annual panel means the 0a Spearman-correlation pass/fail gate (ρ>0.3) should not be trusted without a lambda/sample-end sensitivity grid — this single check could otherwise flip the entire project's go/no-go decision on what looks like a robust empirical result.

## Key Findings

### Recommended Stack

Full detail: `.planning/research/STACK.md`. The stack is standard and low-risk except for one specific, source-verified capability gap. Python 3.12/3.13 with NumPy 2.5, SciPy 1.18, and pandas 2.3.x (explicitly pinned `<3.0` — pandas 3.0 shipped Jan 2026, *after* both `statsmodels` 0.14.6 and `linearmodels` 7.0 were released and validated, so pandas 3.0.3 is a real, avoidable compatibility risk for a replication artefact). `linearmodels` 7.0 is the correct, purpose-built choice for the IV/GMM estimator (statsmodels' own IV/GMM support is minimal by design; `linearmodels` exists to fill that gap, maintained by an overlapping author). `sdmx1` for OECD/Eurostat programmatic pulls, with manual CSV/Excel fallback given genuine Phase-0 access uncertainty; `openpyxl` for EU KLEMS's Excel-only distribution (no dedicated KLEMS client exists). `uv` + `pyproject.toml` for fully pinned, reproducible environments.

**Core technologies:**
- NumPy 2.5 + `numpy.random.Generator`/`SeedSequence` — structural DGP and all randomness; never legacy global `np.random.seed()`
- `statsmodels` 0.14.6 — benchmark orthogonal-innovation UC/Kalman model (`UnobservedComponents`) for v1; base class for a custom correlated-UC `MLEModel` in v2
- `linearmodels` 7.0 — IV/GMM estimator (`IV2SLS`, `IVGMM`) for the CQST-style utilisation-adjustment estimator
- pandas 2.3.x (pinned `<3.0`) — panel data container; explicit incompatibility risk with pandas 3.0.3 flagged and avoided
- `sdmx1` / `openpyxl` — OECD MFP and EU KLEMS ingestion respectively, with manual-download fallback paths budgeted for both

**Critical verdict (source-verified against `statsmodels` `structural.py`):** `UnobservedComponents` writes every component's variance only to the diagonal of the state covariance matrix (`np.diag_indices`) — there is no code path for off-diagonal (correlated) trend-cycle innovations. This is a hard structural restriction, not a missing keyword argument. The fix — a custom `MLEModel` subclass with a Cholesky-parameterised 2x2 innovation covariance — reuses statsmodels' compiled Kalman filter/smoother/optimizer and is a well-scoped ~100–200 line build, not a from-scratch Kalman filter. Recommendation: build **one** custom `MLEModel` (companion-form AR(2) cycle) used for both the orthogonal benchmark (Q off-diagonal forced to zero) and the correlated-UC robustness variant (Q off-diagonal free), rather than reconciling two different cycle parameterisations (the built-in class uses a damped-trigonometric form, not literal AR(2) coefficients). This full build is correctly deferred to v2; v1 uses only the built-in orthogonal `UnobservedComponents` for the 0c tiny Monte Carlo.

### Expected Features

Full detail: `.planning/research/FEATURES.md`. "Features" here means deliverables and validation components for a referee-facing artefact, not user-facing product features. The feature landscape is unusually well-specified because it is traced directly to the project's own Constitution (10 numbered principles) rather than inferred from a market.

**Must have (table stakes — v1, gates the paper):**
- Analytic bias result derived *before* any simulation (Deliverable 0c algebra note) — the single hardest gate; a simulation without a prior analytic result is "tuned code" and referee-rejected
- Planted-truth recovery as the *sole* quality criterion — never smoothness or output-gap correlation
- Full harness rig (5 tests: null, collinear-absorption, convention-bias, exclusion-failure, Tornqvist-reduction), with the null test gating the other four
- Real-data overlap check (0a) and magnitude estimate (0b) preceding any simulation spend
- Structural DGP generating observables via a two-correlated-factor mechanism, never an additive residual
- Named estimand-case labelling (i/ii/iii) on every margin-bias result; sensitivity ranges (never point estimates) for rho/delta
- STOP-and-report gate after Deliverable 0, before any grid work is scoped
- Seeded reproducibility spine (one entry point, logged seeds, one config)

**Should have (differentiators — what makes this a contribution, not a collinearity artefact):**
- Two distinct-but-correlated cyclical factors (kappa) as a first-class, swept DGP parameter — this is the load-bearing design choice the whole contamination-channel claim depends on
- Estimand-case taxonomy as an operational, falsifiable classifier tied to observable panel moments
- Tornqvist-survival gate run early (harness test 5) as a decisive scope-determining test (>80% reduction ⇒ narrow to theory-only)
- Real-data grounding (0a/0b) using CQST's *own* published elasticities, preceding any simulation build

**Defer (v2+, explicitly gated on the STOP-and-report gate clearing):**
- Full experiment grid (E_taxonomy, E_sign, E_map, E_macro, E_capital, E_bartik)
- Full state-space estimator with correlated-UC robustness (the custom `MLEModel` described above)
- Corrected per-cell technology levels as any kind of headline result — this is an anti-feature at every milestone, not just deferred (per-cell MLE on ~28 obs is fragile; Constitution explicitly forbids it as a headline)

### Architecture Approach

Full detail: `.planning/research/ARCHITECTURE.md`. The recommended structure is a small, dependency-ordered package (`config/`, `theory/`, `dgp/`, `estimators/`, `harness/`, `deliverable0/`, `figures/`, `notebooks/`) with two structural invariants enforced at the type level rather than by convention: (1) `dgp.simulate_cell()` returns a `(Observables, Truth)` tuple of frozen dataclasses, and `estimators/` never imports the `Truth` type — this makes "the estimator never cheats" a property the code cannot violate, not a review checklist item; (2) `theory/equations.py` is the single executable source of the algebra note's formulas, imported by `dgp/`, `estimators/`, `deliverable0/`, and `harness/` — so the DGP and the theory can never silently drift apart. Randomness uses keyed `SeedSequence` derivation (stable hash of a cell/test name), not sequential `.spawn(N)` list-order, so reproducibility never depends on iteration order — important now because v2's full grid will reorder/extend the cell list.

**Major components:**
1. `theory/` — algebra note (prose) + `equations.py` (executable form); imported by every other component; has no dependencies itself
2. `dgp/` — structural simulator; returns `Observables` (public) and `Truth` (private) from `Config` + a seeded `Generator`; two correlated AR(1) factors are built in from the first commit, never bolted on
3. `estimators/` — researcher's pipeline (IV/BGP, IV/Tornqvist, labour-only for v1; SSM deferred to v2); consumes `Observables` only, structurally cannot see `Truth`
4. `harness/` — the *only* component that sees both `Truth` and `Estimate`; five automated tests, each asserting simulated bias against a closed-form expectation imported from `theory/equations.py`, never against the simulation's own output
5. `deliverable0/` — real-data-only gates (0a, 0b, no DGP/estimator dependency) plus the 0c tiny-MC glue script reusing `harness.runner.run_cell`
6. `figures/`, `notebooks/` — pure consumers, no logic; the notebook is never a second source of truth

### Critical Pitfalls

Full detail: `.planning/research/PITFALLS.md` (13 pitfalls total). Top ones, in priority order for v1:

1. **Tuned simulation with no prior analytic result** — freeze the stripped-down two-factor model and commit the algebra note (with closed-form bias expressions) to version control *before* the first `dgp/`/`estimators/` commit exists in git history; the harness rig should refuse to run if `theory/algebra_note.md` doesn't exist or isn't referenced.
2. **Single common cyclical factor absorbed by a free coefficient (collinearity artefact)** — build the two-factor `(C_u, C_mu, kappa)` structure in from day one, never as a bolt-on; verify via the collinear-absorption (kappa=0.99) and convention-bias (kappa=0) harness tests showing *materially different* bias patterns, not both passing trivially.
3. **Additive noise standing in for structurally-derived contamination** — contamination must be computed as `sum_j (alpha_bar_j - alpha_j_t) * dX_j_t` from structurally generated cost shares, verified by a dedicated identity unit test; an injected `np.random.normal()` shock is a different (and wrong) object entirely.
4. **HP-filter endpoint bias on ~28 annual observations** — the 2008-2012 window (and especially 2020-2022) sits close enough to the sample endpoint that the HP filter's known endpoint bias can materially move the cyclical estimate; the 0a Spearman-correlation gate (ρ>0.3) could plausibly flip sign or significance depending on lambda choice or sample-end truncation. Budget an explicit filter-sensitivity grid (lambda in {6.25, 100}, sample truncated at 2019 vs. extended to 2022) before treating the gate as decisive — this is a new, source-grounded addition beyond what the design doc itself flags, and it directly threatens the credibility of the single most important go/no-go number in the project.
5. **Data-provenance/vintage discipline (EU KLEMS, OECD MFP, CQST series)** — EU KLEMS is several conflated, non-interchangeable products across institutions and NACE vintages (Groningen/GGDC legacy, LUISS 2023 "EUKLEMS & INTANProd," and the distinct wiiw `euklems.eu` product); the OECD Productivity Database's 2025 revamp changed the output concept from GDP to GVA; and CQST's actual replication package is on Zenodo (record 14011869), not the stale `tomgschmitz.wordpress.com` URL in the design doc. Every real-data series must carry a recorded release/vintage/DOI/download-date before it feeds Deliverable 0.

## Implications for Roadmap

Based on combined research, the roadmap should mirror the design doc's own hard sequencing gates almost exactly — this project's phase structure is unusually pre-determined by its Constitution, and the research confirms (rather than revises) that structure, while adding two concrete risk-mitigation insertions (a data-provenance pinning step, and an HP-filter sensitivity check) that the design doc gestures at but does not fully operationalize.

### Phase 1: Reproducibility Spine + Data Provenance
**Rationale:** Everything downstream depends on `Config`/seeding existing, and real-data sourcing has genuine access uncertainty (per PROJECT.md) plus concrete vintage-pinning risk (EU KLEMS multi-product confusion, OECD 2025 GDP->GVA revamp, stale CQST URL) that must be resolved before any number is trusted. Doing this first and in isolation means later phases never have to backtrack on "which vintage did we use."
**Delivers:** `config/` schema + loader with named presets; `run.py` single seeded entry point using keyed `SeedSequence` derivation; a data-provenance log recording exact release/vintage/DOI/download-date for EU KLEMS (pin to whichever release CQST used), OECD MFP (record GDP-vs-GVA concept explicitly), the CQST Zenodo record 14011869 (not the wordpress URL), and DLEU markups (flagged as secondary/optional).
**Addresses:** the "Source and stage the real-data panels" Active requirement in PROJECT.md
**Avoids:** Pitfall 8 (EU KLEMS vintage mismatch), Pitfall 9 (OECD vintage mismatch), Pitfall 10 (stale CQST URL), Pitfall 5's implicit and Anti-Pattern 5's explicit "no hidden state" requirement

### Phase 2: Theory (Algebra Note + Executable Equations)
**Rationale:** This is the project's single hardest constitutional gate (Constitution #1: algebra before simulation) — nothing in `dgp/`, `estimators/`, or `harness/` is credible or even interpretable until closed-form bias expressions exist. Writing `theory/equations.py` alongside the algebra note (not after) forces the derivation to be precise enough to be executable.
**Delivers:** `theory/algebra_note.md` (region proposition over kappa, gamma, delta, rho, capital intensity) + `theory/equations.py` (cost-share formula, contamination term, closed-form bias-by-case functions); optional `symbolic_checks.py` on the stripped-down two-factor model only (not the full DGP — SymPy will hang/produce unreadable output on the full multi-parameter model per PITFALLS.md's performance-traps note).
**Uses:** `sympy` (optional), no other stack dependency yet
**Implements:** `theory/` component from ARCHITECTURE.md — the load-bearing, zero-dependency module every other package imports from
**Avoids:** Pitfall 1 (tuned simulation) — this phase's entire purpose is to prevent it; git history should show this phase's commits predating any `dgp/`/`estimators/` code

### Phase 3: Real-Data Gates (Deliverable 0a + 0b)
**Rationale:** Independent of DGP/estimator code (uses only staged real panels + `theory.equations` + CQST's own published elasticities), so it can run in parallel with the back half of Phase 2 and gives an early, cheap go/no-go signal before any structural simulation is built. Per FEATURES.md this sequencing choice is itself a differentiator relative to typical practice in this literature.
**Delivers:** `deliverable0/overlap_check.py` (0a: exposure vs. deceleration, Spearman rho, pass bar rho>0.3 at 5%) and `deliverable0/magnitude_estimate.py` (0b: contamination term swept over gamma, cumulated 2008-2012, ranking-flip feasibility) — **both run across an HP-filter sensitivity grid (lambda choice, sample-end truncation), not a single filter setting**, before either pass/fail conclusion is reported.
**Addresses:** Deliverable 0a and 0b Active requirements
**Avoids:** Pitfall 12 (HP-filter endpoint bias flipping the gate — this is the research-derived addition most worth flagging explicitly to the roadmapper); Pitfall 6 (smoothness/output-gap validation creeping into these real-data write-ups — scope strictly to overlap/magnitude claims, never accuracy claims); Pitfall 11 (DLEU aggregation bias — use KLEMS profit-share as primary, DLEU as secondary/robustness only); Pitfall 13 (capital cost-share construction errors — cross-check against CQST Table 2 directly, don't re-derive from GOS/VA)

### Phase 4: Minimal Structural DGP
**Rationale:** Only after Phase 2's algebra is reviewed. Build only what Deliverable 0c's tiny MC needs (one representative cell, not the full panel) — the two-correlated-factor structure must be architected in from the first DGP commit, not retrofitted, since it is a HARD constitutional requirement and the entire differentiator layer depends on it being real.
**Delivers:** `dgp/factors.py` (two AR(1) factors with `corr(e_u, e_mu) = kappa`), `dgp/production.py`, `dgp/instrument.py`, `dgp/simulate.py` returning the `(Observables, Truth)` split
**Implements:** the Observables/Truth split pattern (ARCHITECTURE.md Pattern 1) and the keyed-seed pattern (Pattern 3) from `run.py`
**Avoids:** Pitfall 2 (single common factor / collinearity artefact) and Pitfall 4 (additive contamination instead of structural derivation) — both must be prevented at this phase, not caught later, since retrofitting Pitfall 4 specifically is rated HIGH recovery cost in PITFALLS.md

### Phase 5: Estimators + Harness Rig
**Rationale:** Estimators consume `Observables` only (never `Truth`) and the harness is the sole module allowed to compare `Estimate` against `Truth`. The null test must pass before the other four tests are interpretable — a harness failure here means the DGP/estimator has a bug, not that the theory is wrong.
**Delivers:** `estimators/iv_bgp.py`, `estimators/iv_tornqvist.py` (Tornqvist estimator is in v1 scope since the Tornqvist-reduction test is one of the five); `harness/runner.py` (`run_cell`) + `harness/test_rig.py` (5 tests: null, collinear-absorption, convention-bias, exclusion-failure, Tornqvist-reduction), each asserting against a closed-form expectation from `theory/equations.py`, never against the simulation's own output
**Uses:** `linearmodels` (`IV2SLS`/`IVGMM`), `statsmodels.tsa.statespace.structural.UnobservedComponents` (orthogonal benchmark only — no correlated-UC model in v1)
**Avoids:** Pitfall 3 (rho/delta treated as estimable — enforce via config-only sweep arrays, grep-checked); Pitfall 7 (mis-stated estimand case — bake the case column into every results-table generator, not just prose); Anti-Pattern 3 (harness asserting against its own output)

### Phase 6: Deliverable 0c (Tiny Monte Carlo) + STOP-and-Report Gate
**Rationale:** The last content-producing phase of v1. Glues theory + dgp + estimators + harness.runner for 2-3 seeded cells (one per case i/ii/iii). Its output, together with Phase 3's 0a/0b results, feeds the hard AND gate — all three must clear before any v2/grid work is scoped.
**Delivers:** `deliverable0/tiny_mc.py`; a written STOP-and-report finding synthesizing 0a + 0b + 0c results; `figures/` + `notebooks/00_design_audit.ipynb` as thin, logic-free consumers built last
**Addresses:** Deliverable 0c Active requirement, the STOP-and-report gate Active requirement
**Avoids:** Pitfall 5 (per-cell MLE fragility) — any per-cell numbers here must be explicitly labelled illustrative/diagnostic, never headline results

### Phase Ordering Rationale

- Data-provenance and reproducibility infrastructure must come first because three separate pitfalls (8, 9, 10) are cheap to prevent up front and expensive to discover after numbers are already computed and reported.
- Theory must precede any DGP/estimator code — this is not a preference but a hard Constitution gate (#1), and the research (PITFALLS.md Pitfall 1) explicitly recommends verifying this ordering via git commit history.
- The two real-data deliverables (0a/0b) have no DGP/estimator dependency and should run in parallel with/immediately after the theory phase, both because they're independent and because they give the cheapest possible early go/no-go signal.
- The DGP must be built with the two-correlated-factor structure from its first commit — retrofitting this (Pitfall 2) is rated only MEDIUM recovery cost, but retrofitting additive-contamination-as-structural (Pitfall 4) is rated HIGH cost, so this phase should not be rushed or partially stubbed.
- Estimators and harness are grouped together because the harness's core value (asserting against theory, not against the simulation's own output) only exists once both are present, and the null test must gate interpretation of the other four.
- The full v2 grid (experiments/, correlated-UC MLEModel, E_macro, etc.) is explicitly out of scope for the roadmap's v1 phases — do not create a v1 phase for it; `experiments/` should remain an empty package with a README until the STOP-and-report gate clears.

### Research Flags

Phases likely needing deeper research during planning:
- **Phase 1 (Data Provenance):** EU KLEMS/OECD/CQST/DLEU access mechanics are genuinely uncertain (flagged as real Phase-0 risk in PROJECT.md itself); `/gsd:research-phase` should confirm the exact CQST-used KLEMS vintage and NACE version before committing to a sourcing plan.
- **Phase 3 (Real-Data Gates):** HP-filter sensitivity grid design (lambda choices, sample-end truncation strategy) and DLEU-to-KLEMS sector concordance are non-trivial methodological choices worth a focused look before implementation.
- **Phase 5 (Estimators + Harness):** if the plan-phase statsmodels capability check (already flagged in PROJECT.md) surfaces any additional gaps beyond the correlated-innovation issue already resolved here, that would need fast-turnaround research.

Phases with standard, well-documented patterns (skip research-phase):
- **Phase 2 (Theory):** algebra/derivation work is domain expertise, not a research-pattern question; `theory/equations.py`'s structure (pure functions, no side effects) is a standard, low-risk pattern.
- **Phase 4 (Minimal Structural DGP):** the Observables/Truth split and keyed-seed derivation patterns are already fully specified in ARCHITECTURE.md with working code examples.
- **Phase 6 (Tiny MC + Gate):** this phase reuses Phase 5's harness runner directly; no new architectural or library research needed.

## Confidence Assessment

| Area | Confidence | Notes |
|------|------------|-------|
| Stack | HIGH | Core versions and the statsmodels correlated-innovation verdict verified against live PyPI metadata and statsmodels source code directly, not just docs. Packaging/reproducibility conventions are MEDIUM (community consensus). EU KLEMS-specific tooling is LOW (no dedicated client exists, generic pandas/openpyxl approach). |
| Features | HIGH | Grounded directly in the project's own Constitution and the CQST 2024/2025 JEEA benchmark paper; general Monte Carlo methodology claims cross-checked against applied-econometrics literature. |
| Architecture | MEDIUM-HIGH | numpy seeding API verified against official docs; DGP/estimator/harness separation verified against a 2025 methodological paper on reproducible Monte Carlo software design; domain-specific component boundaries traced directly to the project's own design doc (authoritative for this codebase). |
| Pitfalls | MEDIUM-HIGH | Methodological cluster (1-7) verified against the project's own Constitution, which already encodes these as hard constraints. Data-sourcing cluster (8-13) verified against current official sources (EU KLEMS release pages, OECD technical report, CQST Zenodo record, DLEU replication data) as of July 2026. |

**Overall confidence:** HIGH

### Gaps to Address

- **EU KLEMS ingestion tooling:** no dedicated Python client exists; treat as bespoke `pandas.read_excel`/`read_csv` parsing code, not a solved library problem. Budget engineering time accordingly in Phase 1.
- **Which specific EU KLEMS vintage CQST used:** must be confirmed from CQST's own replication package/paper appendix before Phase 1 completes — this is a concrete, resolvable action item, not an open research question, but it isn't yet resolved as of this summary.
- **HP-filter sensitivity grid design specifics** (exact lambda values and truncation windows to test) are recommended but not fully specified — decide during Phase 3 planning, informed by Baxter-King's trimming convention and the annual-data lambda conventions (6.25 vs. 100) noted in PITFALLS.md.
- **`linearmodels` 7.0's forward-compatibility with pandas 3.x** is unverified (changelog claims forward-looking work, no confirmed validated release) — irrelevant as long as the pandas `<3.0` pin holds, but worth re-checking if that pin is ever relaxed.
- **Full state-space estimator effort (v2):** the ~100-200 line `MLEModel` subclass estimate is well-scoped but unbuilt; treat as a v2 planning-phase task, not a v1 concern, per the design doc's own explicit deferral.

## Sources

### Primary (HIGH confidence)
- statsmodels source, `structural.py`, `main` branch (matches released 0.14.6) — https://github.com/statsmodels/statsmodels/blob/main/statsmodels/tsa/statespace/structural.py — confirms diagonal-only `state_cov` writes
- NumPy: Parallel Random Number Generation (official docs) — https://numpy.org/doc/stable/reference/random/parallel.html — confirms `SeedSequence`/`.spawn()`/`default_rng()` as documented pattern
- PyPI JSON API, live-queried package versions (numpy 2.5.0, scipy 1.18.0, pandas 3.0.3, statsmodels 0.14.6, linearmodels 7.0, etc.)
- pandas 3.0.0 release notes — https://pandas.pydata.org/docs/whatsnew/v3.0.0.html
- Replication package for "Revisiting Productivity Dynamics in Europe" — Zenodo record 14011869 — https://zenodo.org/records/14011869 (corrects design doc's stale wordpress URL)
- Revisiting Productivity Dynamics in Europe — JEEA (Oxford Academic) — https://academic.oup.com/jeea/article-abstract/23/4/1598/7958961
- The Revamp of the OECD Productivity Database, Technical Report, June 2025 — confirms GDP-to-GVA output-concept change
- `mfp_cyclicality_design_doc.md` (repo root) and `.planning/PROJECT.md` — authoritative project specs for domain-specific component boundaries, Constitution, scope

### Secondary (MEDIUM confidence)
- statsmodels "Custom statespace models" and "Local Linear Trend" example notebooks — template for the custom MLEModel build
- Tidy simulation: Designing robust, reproducible, and scalable Monte Carlo simulations (arXiv 2509.11741, 2025) — DGP/estimator/harness separation conventions
- EUKLEMS & INTANProd Release 2023 (LUISS) and wiiw Growth and Productivity Database (euklems.eu) — confirms these are distinct, commonly conflated products
- De Loecker, Eeckhout & Unger (2020, QJE) and Harvard Dataverse replication data — confirms firm-level/listed-firm coverage bias concern
- Mostly Harmless Simulations? (J. Applied Econometrics 2019) — corroborates planted-truth-recovery as standard Monte Carlo estimator-selection criterion

### Tertiary (LOW confidence)
- "No ready-made Python package implements correlated-UC decomposition" — an absence-of-evidence claim from search results, not independently falsifiable
- EU KLEMS ingestion tooling recommendation — generic (openpyxl/pandas), no domain-specific library found or expected to exist

---
*Research completed: 2026-07-03*
*Ready for roadmap: yes*
