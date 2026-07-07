# Roadmap: Cyclical-Adjustment Decomposition + Audit

## Overview

v1 delivers Deliverable 0 (an overlap check, a magnitude estimate, and an algebra note with a tiny confirming Monte Carlo) plus the harness rig that gates it — nothing more. The roadmap is built around two hard sequencing gates from the Constitution: **algebra before simulation** (the theory phase must precede all DGP/estimator/harness code) and **Deliverable 0 before the grid** (the roadmap terminates in a STOP-and-report gate; the full experiment grid is v2 and does not appear here). Reproducibility scaffolding and real-data sourcing come first because they are cheap to get right early and expensive to fix after numbers are already computed. Theory follows, unlocking two independent tracks — real-data gates (0a/0b, no simulation dependency) and the simulation engine (DGP → estimators → harness) — which converge in the final phase's tiny Monte Carlo and written STOP-and-report finding.

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

Decimal phases appear between their surrounding integers in numeric order.

- [ ] **Phase 1: Reproducibility Spine + Data Provenance** - Seeded entry point, pinned environment, and staged real-data panels with recorded vintage/DOI
- [ ] **Phase 2: Theory — Algebra Note + Executable Equations** - Closed-form bias derivations exist in prose and code before any simulation is written (HARD GATE)
- [ ] **Phase 3: Real-Data Gates — Deliverable 0a + 0b** - Overlap check and magnitude estimate on real KLEMS/OECD/CQST data, with filter-sensitivity robustness
- [ ] **Phase 4: Minimal Structural DGP** - Two-correlated-factor structural simulator with Observables/Truth split
- [ ] **Phase 5: Estimators + Harness Rig** - IV/BGP, IV/Tornqvist, minimal SSM estimators, gated by five theory-asserted harness tests
- [ ] **Phase 6: Deliverable 0c + STOP-and-Report Gate** - Tiny confirming Monte Carlo, written finding, notebook and paper-draft stub — v1's terminal boundary

## Phase Details

### Phase 1: Reproducibility Spine + Data Provenance
**Goal**: The project has a trustworthy, reproducible foundation — one seeded entry point and a pinned environment — and every real-data panel needed for Deliverable 0 is staged locally with documented provenance.
**Depends on**: Nothing (first phase)
**Requirements**: REPRO-01, REPRO-02, REPRO-03, DATA-01, DATA-02, DATA-03, DATA-04
**Success Criteria** (what must be TRUE):
  1. Running the single seeded entry point twice with the same config produces bit-identical seeds and logged versions — no `np.random.seed`, no bare `default_rng`, no index-additive seeds anywhere in the codebase
  2. A single config file holds all calibration parameters and seeds, and `pyproject.toml` + lockfile (pandas<3.0) pin the environment with `pytest` wired as the test vehicle
  3. EU KLEMS (capital shares, input growth), OECD MFP / CQST-adjusted series (Zenodo record 14011869), and margin-cyclicality inputs (profit share, optional DLEU) are staged locally for the CQST five (DEU, ESP, FRA, ITA, GBR)
  4. A provenance manifest records source, vintage, DOI, and download-date for every staged series, with zero entries missing before any series feeds a deliverable
**Plans**: TBD

### Phase 2: Theory — Algebra Note + Executable Equations
**Goal**: Each estimator's bias relative to planted technology is derived analytically — in both prose and executable code — before a single line of DGP, estimator, or harness code exists. This is the project's hardest constitutional gate.
**Depends on**: Phase 1
**Requirements**: THRY-01, THRY-02, THRY-03
**Success Criteria** (what must be TRUE):
  1. `theory/algebra_note.md` derives each estimator's bias relative to planted technology in the stripped-down two-factor model
  2. The note states the region proposition classifying (kappa, gamma, delta, rho, capital intensity) into same-signed-bias, opposite-signed-bias, and MSE-dominance regions, naming estimand cases (i)/(ii)/(iii)
  3. `theory/equations.py` executes the closed-form cost-share, contamination-term, and bias-by-case expressions, importable with zero dependency on `dgp/` or `estimators/`
  4. Git history shows the algebra note and `equations.py` committed before any `dgp/` or `estimators/` module exists — the algebra-before-simulation gate is structurally, not just procedurally, satisfied
**Plans**: 4 plans

Plans:
- [ ] 02-01-PLAN.md — Foundations: sympy + import-purity gate, Lemma 0 (measurement convention), Lemma 1 (decomposition), moment kit
- [ ] 02-02-PLAN.md — Lemma 2 (IV plim, cases i/ii/iii, rho term) + Lemma 3 (Tornqvist survival) in note and equations.py
- [ ] 02-03-PLAN.md — Lemma 4 (SSM steady-state pseudo-true bias): Riccati gain, filter weights, bias, limit tests
- [ ] 02-04-PLAN.md — Proposition 1 (regions) + Corollary 1, classify() + public API, git-gate verification

### Phase 3: Real-Data Gates — Deliverable 0a + 0b
**Goal**: Real KLEMS/OECD/CQST data shows whether the contamination channel is empirically material — before any simulation is built. This track has no DGP/estimator dependency and can proceed as soon as data (Phase 1) and the contamination formula (Phase 2) exist.
**Depends on**: Phase 1, Phase 2
**Requirements**: OVLP-01, OVLP-02, OVLP-03, OVLP-04, MAGN-01, MAGN-02
**Success Criteria** (what must be TRUE):
  1. Per-cell `exposure` (capital intensity × |margin cyclicality|) and post-2008 `deceleration` are computed, and the Spearman rank correlation is reported with a labelled scatter (`figures/overlap_scatter.pdf`), against the pass bar rho > 0.3 at 5%
  2. That pass/fail conclusion is shown stable — or explicitly flagged unstable — across an HP-filter lambda / sample-end sensitivity grid, so the gate is not an artefact of endpoint bias on ~28 observations
  3. Per-cell contamination is computed from CQST Table 2 elasticities and real KLEMS input growth, swept over gamma ∈ {0, .05, .10, .15, .20}
  4. Contamination cumulated over 2008–2012 is tested for ranking-flip feasibility against the cross-country deceleration gap, rendering `figures/contamination_by_gamma.pdf`
**Plans**: TBD

### Phase 4: Minimal Structural DGP
**Goal**: A structural simulator exists that generates observables from planted technology via a genuine two-correlated-factor mechanism, with truth structurally hidden from the estimator layer.
**Depends on**: Phase 2 (HARD GATE — no DGP code may precede the theory phase)
**Requirements**: DGP-01, DGP-02, DGP-03
**Success Criteria** (what must be TRUE):
  1. `simulate_cell()` returns separated `Observables` (public) and `Truth` (planted, private) objects, and no other module imports the `Truth` type
  2. Two distinct AR(1) factors drive utilisation and the margin with `corr(e_u, e_mu) = kappa` as a swept config parameter — never fixed at 1 or collapsed to a single common shock
  3. Contamination emerges from the constructed BGP-vs-true cost-share gap (verified by an identity test against `theory.equations`), never from an injected additive shock
**Plans**: TBD

### Phase 5: Estimators + Harness Rig
**Goal**: The researcher's estimation pipeline exists, and every experiment batch is automatically gated by five tests that assert simulated bias against the theory's closed forms — never against the simulation's own output.
**Depends on**: Phase 2 (HARD GATE), Phase 4
**Requirements**: EST-01, EST-02, EST-03, HARN-01, HARN-02, HARN-03, HARN-04, HARN-05, HARN-06
**Success Criteria** (what must be TRUE):
  1. The IV/BGP estimator (free-coefficient and convention/fixed-share sub-variants) and the IV/Tornqvist variant both run against simulated Observables and produce estimates
  2. A minimal orthogonal-innovation state-space estimator produces an estimate sufficient to feed the 0c tiny Monte Carlo
  3. The null test passes (gamma=rho=delta=0, |mean IV bias| < 0.5·se); the harness stops the run on any test failure
  4. The collinear-absorption test (kappa=0.99) and convention-bias test (kappa=0) show materially different bias patterns, and the exclusion-failure test (delta=0.5) shows IV bias exceeding convention bias
  5. The Tornqvist-reduction test reports the fraction of contamination surviving Tornqvist weights, asserted against a closed-form expectation imported from `theory/equations.py`
**Plans**: TBD

### Phase 6: Deliverable 0c + STOP-and-Report Gate
**Goal**: The algebra's regions are numerically confirmed in a tiny seeded Monte Carlo, and a written finding synthesizes 0a + 0b + 0c into an explicit v2 scope decision — the terminal boundary of v1. No full-grid work may be scoped before this phase clears.
**Depends on**: Phase 3, Phase 5
**Requirements**: ZC-01, ZC-02, RPT-01, RPT-02
**Success Criteria** (what must be TRUE):
  1. A minimal seeded Monte Carlo confirms the algebra's regions in 2–3 cells (one per estimand case), rendering `figures/tiny_mc_confirmation.pdf`
  2. A written STOP-and-report finding summarises the 0a/0b/0c results and the Tornqvist-survival signal, and explicitly decides v2 scope (full grid + macro vs. narrow to theoretical taxonomy) — no `experiments/` code exists before this clears
  3. `notebooks/00_design_audit.ipynb` renders the Deliverable-0 story from the modules above in scaffold order, with zero unique logic, ending in an explicit "STOP — grid not in v1" marker
  4. A paper-draft stub captures the methods/results framing for Deliverable 0 (the audit's contribution vs. CQST), ready to extend once the gate clears
**Plans**: TBD

## Progress

**Execution Order:**
Phases execute in numeric order: 1 → 2 → 3 → 4 → 5 → 6

Note: Phase 3 (real-data gates) has no code dependency on Phase 4/5 (the simulation engine) and may be executed/planned in parallel with them once Phase 2 clears, per the Constitution's own sequencing note. Phase 6 is the hard convergence point and cannot start until both Phase 3 and Phase 5 are complete.

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Reproducibility Spine + Data Provenance | 0/TBD | Not started | - |
| 2. Theory — Algebra Note + Executable Equations | 0/4 | Not started | - |
| 3. Real-Data Gates — Deliverable 0a + 0b | 0/TBD | Not started | - |
| 4. Minimal Structural DGP | 0/TBD | Not started | - |
| 5. Estimators + Harness Rig | 0/TBD | Not started | - |
| 6. Deliverable 0c + STOP-and-Report Gate | 0/TBD | Not started | - |
