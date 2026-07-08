# Cyclical-Adjustment Decomposition + Audit

## What This Is

A design-audit of cyclical MFP-adjustment methods. In a calibrated country-sector data-generating process with *planted* technology, it classifies whether IV (CQST-style utilisation adjustment) and unobserved-components / state-space adjustments (a) bracket the truth, (b) collude with the same-signed bias, or (c) one dominates — as a function of observable panel moments. It then shows that part of the cross-country/sector productivity-slowdown ranking is a contamination artefact of the constant-cost-share convention when the price-cost margin varies over the cycle.

The output is a reproducible analysis package (structural DGP, estimators, experiments, figures, algebra note, results tables) **plus a paper draft** built on it. The benchmark is Comin, Quintana, Schmitz & Trigari (2024, JEEA) — CQST — the state of the art; this project identifies a residual contamination channel their constant-share convention leaves in place.

## Core Value

Establish — analytically first, quantitatively second — **when agreement between cyclical-adjustment methods corroborates the truth versus when the methods agree because they share a bias**, and whether that contamination is large enough on real data to reorder the cross-country productivity-slowdown ranking. Every result must be read off analytic regions, never off fragile per-cell estimates.

**v1 focus:** Prove the channel is real and material *before* building anything expensive. The first deliverable is not a simulation — it is an overlap check on real data, a back-of-envelope magnitude estimate, and a two-page algebra note with a tiny confirming Monte Carlo. These gate everything else.

## Requirements

### Validated

<!-- Shipped and confirmed valuable. -->

- **Reproducibility spine** *(Phase 1)* — one seeded entry point (`repro.entry`), single `get_rng(name)` choke point with an enforced no-rogue-RNG tree-scan gate, frozen YAML config, provenance sidecar, pinned `uv.lock` (pandas 2.3.3, <3.0). REPRO-01/02/03.
- **Real-data panels staged** *(Phase 1)* — EU KLEMS input panel, USA BEA-BLS ILPA panel, and combined measured/adjusted TFP for the seven-country set (DEU, ESP, FRA, ITA, NLD, GBR, USA) committed as derived parquets behind a 10-entry provenance manifest that clears the D-06 completeness gate. GBR/USA carry an honest `AT_RISK` note (no published utilization adjustment → OECD/Solow fallback). DATA-01/02/03/04.
- **Algebra note + executable equations** *(Phase 2)* — `theory/algebra_note.md` derives Lemma 0 (measurement convention), Lemma 1 (measured-MFP decomposition), Lemma 2 (IV plim/bias, three estimand cases), Lemma 3 (Tornqvist survival — the E_tornqvist scope gate did NOT trigger; contamination survives Tornqvist weighting), and Lemma 4 (SSM pseudo-true bias), synthesized into Proposition 1 (bias regions) + Corollary 1 (cumulation). Headline finding: the *mean* bias is provably identical between IV and SSM (unit-DC-gain filter identity) — `classify()`'s `sign_product` is structurally limited to {0, +1}, never −1; genuine bracketing only appears in cyclical-bias components conditioned on realized cycle phase. All closed forms sympy-verified and exported in `theory/equations.py`; an AST-based import-purity gate enforces algebra-before-simulation (no functional code in `dgp/`/`estimators/` predates the theory). THRY-01/02/03. Note: this validates the *algebra* portion of Deliverable 0c only — the tiny confirming Monte Carlo remains Phase 6 (Active, below).

### Active

<!-- v1 scope: Deliverable 0 + the harness rig. Everything is a hypothesis until the gate results are in. -->

- [ ] **Deliverable 0a — Overlap check:** compute per-cell `exposure = capital_intensity × |margin_cyclicality|` and post-2008 MFP `deceleration`, report Spearman rank correlation + labelled scatter (pass: ρ > 0.3, sig. at 5%)
- [ ] **Deliverable 0b — Magnitude estimate:** using CQST elasticities and real KLEMS input growth, compute the contamination term per cell, sweep γ ∈ {0, .05, .10, .15, .20}, cumulate over 2008–2012, test ranking-flip feasibility
- [ ] **Deliverable 0c — Algebra note + tiny Monte Carlo:** derive each estimator's bias relative to planted technology in the stripped-down two-factor model; state the region proposition (kappa, gamma, delta, rho, capital intensity); confirm in 2–3 seeded cells (one per case)
- [ ] Minimal structural DGP that generates observables (not an additive error term) sufficient for 0c's tiny MC
- [ ] Harness rig with the five automated tests (null, collinear-absorption, convention-bias, exclusion-failure, Tornqvist-reduction) that gate every experiment batch
- [ ] **STOP-and-report gate** after Deliverable 0 with a written finding before any full-grid work is scoped

### Out of Scope

<!-- Explicit boundaries with reasoning. Includes v2-deferred work. -->

- Full experiment grid — E_taxonomy, E_sign, E_map, E_macro, E_capital, E_bartik — **deferred to v2**, scoped only after Deliverable 0's gate results confirm the channel is material
- Full state-space estimator (Planas-Roeger-Rossi bivariate UC, correlated-UC robustness, hand-rolled Kalman if needed) — v2; only the minimum for 0c's tiny MC is in v1
- Corrected per-cell technology *levels* as a deliverable — per-cell state-space estimates are too fragile (~28 annual obs/cell) to carry a headline; macro results come from the proposition's sign/ranking/exposure regions
- Capital accumulation dynamics — only variable capital *utilisation* matters at cycle frequency
- Nominal rigidities, labour-leisure, multi-good GE — outside the diagnostic DGP
- Unit-root / fractional technology, SVAR / long-run restrictions — v2
- Compendium series-selection rule — separate institutional note
- Any validation checking smoothness or output-gap correlation — planted truth is the only ground truth

## Context

- **Benchmark:** CQST (2024, JEEA) adjust for profit levels (cost shares) and use CU surveys but do NOT adjust for cyclical markup variation. This project studies the cost of their constant-share convention when the margin varies over the cycle. Frame every result as a residual channel their method leaves in place, not as a refutation.
- **Design doc:** the full theory (production function, markup/cost-share equations, the contamination term, latent factors, instrument, CU survey, estimation pipeline, Tornqvist variant, SSM), calibration table, and experiment definitions live in `mfp_cyclicality_design_doc.md` at the repo root. That file is the source spec; the coding agents implement its equations, not verbal paraphrases.
- **Data reality:** the real-data panels are now staged locally (Phase 1) as committed derived parquets behind a provenance manifest — EU KLEMS input panel, USA BEA-BLS ILPA, EUROPROD-UA v1.1 adjusted TFP + OECD PDB + KLEMS Solow. The former access risk (CQST's utilization-adjusted series shipping empty on Zenodo) is resolved for DEU/ESP/FRA/ITA/NLD by EUROPROD-UA v1.1; GBR/USA retain an `AT_RISK` proxy (no published adjustment → OECD/Solow fallback).
- **Panel:** country-sector-year calibrated to the OECD panel (~20 countries, CQST sector set, 1995–2022, ~28 annual obs/cell). Deliverable 0 uses the seven-country set (DEU, ESP, FRA, ITA, NLD, GBR, USA), expanded from the original CQST five per the Phase 1 revision (D-11).

## Constraints

- **Method — algebra before simulation**: each estimator's bias must be derived analytically before any Monte Carlo. A simulation that finds bias without a prior analytic result is tuned code and is rejected. The simulation only quantifies regions the algebra defines.
- **Method — planted truth only**: estimator quality = recovery of planted technology. No validation against smoothness or output-gap correlation counts.
- **Method — two correlated cyclical factors (HARD)**: utilisation and the margin are driven by distinct-but-correlated factors (correlation kappa). A single common shock would let a free utilisation coefficient absorb the margin term and recover technology for the wrong reason.
- **Method — structural DGP, growth-accounting framing**: the DGP generates observables (output, inputs, factor prices, CU survey); the researcher constructs the residual with the BGP-share convention exactly as CQST (their eq. 21). Contamination emerges endogenously from the gap between true and BGP cost shares — it is multiplicative in input growth, NOT an additive shock.
- **Method — sensitivity ranges, not estimates**: rho (instrument-technology) and delta (instrument-margin exposure) cannot be estimated from the panel; both are swept. Never write "estimated rho/delta."
- **Method — name the estimand case**: margin results must state case (i) collinear/absorbed, (ii) convention bias, or (iii) exclusion failure — never "valid exclusion yet biased" without saying which.
- **Sequencing (HARD)**: Deliverable 0 (0a + 0b + 0c) is produced and reported first; STOP before the grid. The full grid is built only after all three are complete and the gate is cleared.
- **Scope gate — E_tornqvist**: the paper's quantitative bite depends on contamination surviving Tornqvist weights (CQST App. C.1). The Tornqvist-reduction harness test is the early signal; if Tornqvist removes >80% of contamination, narrow scope to the theoretical taxonomy.
- **Tech stack**: Python; NumPy for the DGP; `linearmodels` for IV/GMM; `statsmodels` for `UnobservedComponents`; `numpy.random.Generator` with explicit seeds and one config file (YAML/JSON). Correlated-innovation support in statsmodels is a plan-phase check — if absent, budget a hand-rolled Kalman filter (v2).

## Key Decisions

<!-- Decisions that constrain future work. -->

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| v1 = Deliverable 0 + harness rig only | Honours the doc's "gate before grid" discipline; avoids building an expensive grid before the channel is shown material on real data | — Pending |
| Data sourcing is Phase 0 work, not an assumption | Real panels are not local; access to EU KLEMS/OECD/CQST/DLEU is genuinely uncertain | — Pending |
| Deliverable = analysis package + paper draft | Package is the reproducible evidence; paper draft (methods/results) is the delivered artefact | — Pending |
| Full grid, SSM, macro deferred to v2 | Scoped only after Deliverable 0's STOP/report clears; prevents fragile per-cell work from carrying a headline prematurely | — Pending |

## Evolution

This document evolves at phase transitions and milestone boundaries.

**After each phase transition** (via `/gsd:transition`):
1. Requirements invalidated? → Move to Out of Scope with reason
2. Requirements validated? → Move to Validated with phase reference
3. New requirements emerged? → Add to Active
4. Decisions to log? → Add to Key Decisions
5. "What This Is" still accurate? → Update if drifted

**After each milestone** (via `/gsd:complete-milestone`):
1. Full review of all sections
2. Core Value check — still the right priority?
3. Audit Out of Scope — reasons still valid?
4. Update Context with current state

---
*Last updated: 2026-07-08 after Phase 2 (Theory — Algebra Note + Executable Equations) complete*
