# Requirements: Cyclical-Adjustment Decomposition + Audit

**Defined:** 2026-07-03
**Core Value:** Establish — analytically first, quantitatively second — when agreement between cyclical-adjustment methods corroborates the truth versus when they agree because they share a bias, and whether that contamination is large enough on real data to reorder the productivity-slowdown ranking.

**v1 scope:** Deliverable 0 (0a overlap check, 0b magnitude estimate, 0c algebra note + tiny Monte Carlo) + the harness rig + a reproducibility spine, ending in a STOP-and-report gate. The full experiment grid, full SSM, and macro re-interpretation are v2, scoped only after the gate clears.

## v1 Requirements

Requirements for the Deliverable-0 milestone. Each maps to a roadmap phase.

### Reproducibility & Environment

- [x] **REPRO-01**: One seeded entry point roots a single `numpy.random.SeedSequence(master_seed)`; all streams derive from keyed sub-sequences (no `np.random.seed`, no bare `default_rng`, no index-additive seeds)
- [x] **REPRO-02**: A single config file (YAML/JSON) holds all calibration parameters and seeds; no hidden state; seeds and versions are logged at every run
- [x] **REPRO-03**: Pinned environment via `pyproject.toml` + lockfile with `pandas<3.0`; `pytest` wired as the harness-test vehicle

### Data Provenance & Sourcing

- [x] **DATA-01**: Stage the EU KLEMS panel (capital cost shares, input growth rates) for the CQST five (DEU, ESP, FRA, ITA, GBR) across the KLEMS market economy, recording exact vintage/release/DOI/download-date
- [x] **DATA-02**: Stage measured-MFP series — OECD MFP database and/or EU KLEMS Solow residuals, plus CQST's published adjusted series (Zenodo record 14011869), each with recorded vintage
- [x] **DATA-03**: Stage margin-cyclicality inputs — sector profit share (1 − TC/PY) and, as a secondary robustness input, DLEU (2020) markups aggregated to KLEMS sectors, with coverage caveats recorded
- [x] **DATA-04**: A provenance manifest records source, vintage, DOI, and download-date for every series before it feeds any deliverable

### Theory (algebra before simulation)

- [x] **THRY-01**: A two-page algebra note derives each estimator's bias relative to planted technology in the stripped-down two-factor model (`theory/algebra_note.md`/`.tex`)
- [x] **THRY-02**: The note states the region proposition classifying (kappa, gamma, delta, rho, capital intensity) into same-signed-bias, opposite-signed-bias, and MSE-dominance regions, with the estimand cases (i/ii/iii) named
- [x] **THRY-03**: The closed-form cost-share, contamination, and bias-by-case expressions are extracted into an executable `theory/equations.py` imported by the DGP, estimators, and harness (structurally enforces algebra-before-simulation)

### Deliverable 0a — Overlap Check (real data)

- [ ] **OVLP-01**: Compute per-cell `exposure = capital_intensity × |margin_cyclicality|` from real data
- [ ] **OVLP-02**: Compute per-cell post-2008 `deceleration = mean(MFP growth, 2008–2018) − mean(MFP growth, 1995–2007)`
- [ ] **OVLP-03**: Report Spearman rank correlation between exposure and deceleration with a labelled scatter (`figures/overlap_scatter.pdf`); pass criterion ρ > 0.3, significant at 5%
- [ ] **OVLP-04**: Run an HP-filter lambda / sample-end sensitivity grid so the pass/fail gate is not an artefact of end-point bias on ~28 obs

### Deliverable 0b — Magnitude Estimate (real data)

- [ ] **MAGN-01**: Using CQST Table 2 elasticities as `alpha_j_bar` and real KLEMS input growth, compute per-cell `contamination_t = sum_j (alpha_j_bar − alpha_j_t(gamma)) · dX_j_t`, sweeping gamma ∈ {0, .05, .10, .15, .20}
- [ ] **MAGN-02**: Cumulate contamination over 2008–2012 per cell and test ranking-flip feasibility against the cross-country measured-deceleration gap; render `figures/contamination_by_gamma.pdf`

### Minimal Structural DGP

- [ ] **DGP-01**: A structural DGP generates observables (output, inputs, factor prices, CU survey, instrument) — the contamination emerges from the BGP-vs-true cost-share gap, never as an additive noise term
- [ ] **DGP-02**: Two distinct correlated AR(1) cyclical factors drive utilisation and the margin (correlation kappa a parameter) — the hard two-factor requirement
- [ ] **DGP-03**: `simulate_cell()` returns separated `Observables` (public) and `Truth` (planted, private) objects; the estimator layer never imports the `Truth` type

### Estimators (minimal, for the tiny MC + harness)

- [ ] **EST-01**: IV utilisation adjustment (CQST-style) — constructs `measured_MFP` from BGP cost shares, regresses on `dCU` instrumented with lagged `z`; free-coefficient and convention/fixed-share sub-variants
- [ ] **EST-02**: Tornqvist variant of the IV estimator (two-year moving-average realised cost shares) — required to run the Tornqvist-reduction gate
- [ ] **EST-03**: Minimal orthogonal-innovation state-space estimator sufficient for 0c's tiny MC (correlated-UC / hand-rolled Kalman explicitly deferred to v2)

### Harness Rig (gates every experiment)

- [ ] **HARN-01**: Null test — gamma=rho=delta=0, IV bias within tolerance of zero (|mean bias| < 0.5·se); failure means the rig is wrong → STOP
- [ ] **HARN-02**: Collinear-absorption test (Case i) — kappa=0.99, free-coefficient IV recovers technology, convention IV does not
- [ ] **HARN-03**: Convention-bias test (Case ii) — kappa=0, IV bias equals the contamination term
- [ ] **HARN-04**: Exclusion-failure test (Case iii) — delta=0.5, IV bias exceeds convention bias
- [ ] **HARN-05**: Tornqvist-reduction test — reports the fraction of contamination surviving Tornqvist weights (the E_tornqvist scope gate); harness tests assert against `theory/equations.py` closed forms, not the simulation's own output
- [ ] **HARN-06**: The harness runs before every experiment batch; any failure stops the run

### Deliverable 0c & Gate

- [ ] **ZC-01**: A minimal seeded Monte Carlo confirms the algebra's regions in 2–3 cells (one per case); render `figures/tiny_mc_confirmation.pdf`
- [ ] **ZC-02**: A written STOP-and-report finding summarises 0a/0b/0c results and the Tornqvist-survival signal, and decides v2 scope (full grid+macro vs. narrow to theoretical taxonomy) — no full-grid work is scoped before this clears

### Reporting

- [ ] **RPT-01**: A notebook (`notebooks/00_design_audit.ipynb`) with zero unique logic renders the Deliverable-0 story from the modules in scaffold order, ending in an explicit "STOP — grid not in v1" marker
- [ ] **RPT-02**: A paper-draft stub captures the methods/results framing for Deliverable 0 (the audit's contribution vs. CQST), ready to extend after the gate

## v2 Requirements

Deferred. Scoped only after the Deliverable-0 STOP/report gate clears.

### Full Experiment Grid

- **EXP-01**: E_taxonomy — Cases i/ii/iii across kappa, delta (lead experiment)
- **EXP-02**: E_sign — sweep rho, kappa, delta; bias size and direction for both estimators (the collusion/bracket map)
- **EXP-03**: E_map — observable diagnostics → expected error + warning (`region_map.py`, proposition-parameterised, not a black-box classifier)
- **EXP-04**: E_macro — ranking flips + exposure map from the proposition's regions and 0b calibration (NOT corrected per-cell levels); gated by the 0a overlap
- **EXP-05**: E_capital — bias vs. capital intensity, both-channels vs. labour-only
- **EXP-06**: E_bartik (appendix) — first-stage decomposition of instrument power (exposure weights vs. common shock)

### Full State-Space Estimator

- **SSM-01**: Bivariate UC benchmark (orthogonal) + correlated-UC robustness via a Cholesky-parameterised `MLEModel` subclass (hand-rolled Kalman machinery on statsmodels' filter)
- **SSM-02**: Labour-only IV deliberate-failure benchmark (E_capital support)

### Results & Tools

- **TOOL-01**: Results table — bias and RMSE per estimator per cell
- **TOOL-02**: `ranking_exposure.py` — maps proposition regions onto the panel for the resilience-ranking flips and exposure map

## Out of Scope

Explicitly excluded. Documented to prevent scope creep.

| Feature | Reason |
|---------|--------|
| Corrected per-cell technology *levels* as a deliverable | ~28 annual obs/cell is too fragile to carry a headline; macro comes from proposition regions |
| Capital accumulation dynamics | Only variable capital *utilisation* matters at cycle frequency |
| Nominal rigidities, labour-leisure, multi-good GE | Outside the diagnostic DGP; each must earn its place by changing which estimator fails |
| Unit-root / fractional technology; SVAR / long-run restrictions | v2+ theoretical extensions, not this contribution |
| Validation against smoothness or output-gap correlation | Contradicts planted-truth epistemics — the only ground truth is recovery of planted Z |
| Per-cell MLE of SSM hyperparameters | Overclaims precision; use pooled/calibrated hyperparameters |
| Compendium series-selection rule | Separate institutional note |

## Traceability

Which phases cover which requirements. Populated during roadmap creation.

| Requirement | Phase | Status |
|-------------|-------|--------|
| REPRO-01 | Phase 1 | Complete |
| REPRO-02 | Phase 1 | Complete |
| REPRO-03 | Phase 1 | Complete |
| DATA-01 | Phase 1 | Complete |
| DATA-02 | Phase 1 | Complete |
| DATA-03 | Phase 1 | Complete |
| DATA-04 | Phase 1 | Complete |
| THRY-01 | Phase 2 | Complete |
| THRY-02 | Phase 2 | Complete |
| THRY-03 | Phase 2 | Complete |
| OVLP-01 | Phase 3 | Pending |
| OVLP-02 | Phase 3 | Pending |
| OVLP-03 | Phase 3 | Pending |
| OVLP-04 | Phase 3 | Pending |
| MAGN-01 | Phase 3 | Pending |
| MAGN-02 | Phase 3 | Pending |
| DGP-01 | Phase 4 | Pending |
| DGP-02 | Phase 4 | Pending |
| DGP-03 | Phase 4 | Pending |
| EST-01 | Phase 5 | Pending |
| EST-02 | Phase 5 | Pending |
| EST-03 | Phase 5 | Pending |
| HARN-01 | Phase 5 | Pending |
| HARN-02 | Phase 5 | Pending |
| HARN-03 | Phase 5 | Pending |
| HARN-04 | Phase 5 | Pending |
| HARN-05 | Phase 5 | Pending |
| HARN-06 | Phase 5 | Pending |
| ZC-01 | Phase 6 | Pending |
| ZC-02 | Phase 6 | Pending |
| RPT-01 | Phase 6 | Pending |
| RPT-02 | Phase 6 | Pending |

**Coverage:**
- v1 requirements: 32 total
- Mapped to phases: 32
- Unmapped: 0

---
*Requirements defined: 2026-07-03*
*Last updated: 2026-07-03 after roadmap creation*
