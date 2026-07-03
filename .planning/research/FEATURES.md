# Feature Research

**Domain:** Structural Monte Carlo design-audit of cyclical MFP-adjustment estimators (growth-accounting / applied macro-labor econometrics)
**Researched:** 2026-07-03
**Confidence:** HIGH (grounded directly in the project Constitution and CQST 2024/2025 JEEA benchmark paper; general Monte Carlo methodology claims cross-checked against applied-econometrics literature)

## Feature Landscape

This is not a software product — it is a referee-facing analytical artefact (paper + reproducible package). "Features" = the deliverables and validation components. "Users" = referees and readers of an applied-econometrics/macro journal. "Table stakes" = what a referee would reject the paper for lacking. "Differentiators" = what makes the contamination-channel claim a real contribution rather than a tuned collinearity artefact. "Anti-features" = things the Constitution explicitly forbids building, because they would either be non-credible (validation against non-ground-truth) or overclaim on fragile inputs.

### Table Stakes (Referees Expect These — Missing One Sinks the Paper)

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| Analytic bias result derived before any simulation (algebra note, Deliverable 0c) | Constitution #1: "a simulation that finds bias without a prior analytic result is tuned code and is rejected by referees." This is the single hardest gate in the design doc. | HIGH | Requires deriving each estimator's bias relative to planted `Z_t` in the stripped-down two-factor model and stating a region proposition over `(kappa, gamma, delta, rho, capital intensity)`. Gates the tiny MC, the harness rig, and (transitively) the entire v2 grid. |
| Planted-truth recovery as the sole quality criterion | Constitution #3: "no validation against smoothness or output-gap correlation counts." Growth-accounting audits that validate against smoothed series or output-gap correlation are circular (smoothness is what the constant-share convention artificially produces). | LOW (once DGP exists) | Every harness test and every experiment must report bias/RMSE against known `Z_t`, never against a derived/filtered comparator. |
| Null test (harness test 1) | Standard practice in simulation-based econometric methodology: before trusting bias findings under stress parameters, prove the estimator recovers truth in the degenerate case (`gamma=rho=delta=0`). If this fails, DGP or estimator code is wrong, not the theory. | LOW-MEDIUM | Must run and pass before any other harness test is meaningful — it validates the rig itself, not the phenomenon. |
| Seeded reproducibility spine (one entry point, logged seeds, one config, no hidden state) | Constitution #10 and standard expectation for any Monte Carlo study submitted to an econometrics venue; referees and replicators must reproduce exact figures. | LOW-MEDIUM | `numpy.random.Generator` with explicit seeds; one YAML/JSON config; this is infrastructure that every other deliverable depends on. |
| Overlap check on real data (Deliverable 0a) | Establishes the channel is empirically plausible *before* any structural simulation is built — protects against building an expensive DGP/grid for a channel that doesn't show up in real cross-sectional variation. Pass criterion (Spearman rho > 0.3, p<.05) is a pre-registered, falsifiable bar. | MEDIUM | Depends on sourcing EU KLEMS, OECD MFP, CQST-published series, and DLEU markups — genuine data-access risk flagged in PROJECT.md. This is real-data work, not simulation; no DGP dependency. |
| Back-of-envelope magnitude estimate (Deliverable 0b) | Establishes economic materiality (can plausible gamma flip cross-country rankings?) using CQST's own published elasticities — i.e., using the benchmark's own numbers against itself, which referees find hard to dismiss as an artefact of the author's calibration choices. | MEDIUM | Depends on the same real-data panel as 0a; reuses CQST Table 2 elasticities and EU KLEMS input growth. Independent of the DGP/simulation code. |
| Full harness rig: null, collinear-absorption, convention-bias, exclusion-failure, Tornqvist-reduction | These are the automated proof that the DGP and estimators behave exactly as the algebra predicts, in each of the three named estimand cases plus the required robustness check. Without all five, the paper cannot claim the simulation confirms (rather than merely illustrates) the algebra. | MEDIUM-HIGH | Each test is a specific parameter configuration + estimator run + tolerance check against a known analytic bias formula. Depends on: (1) the minimal structural DGP, (2) the two correlated-factor structure, (3) the algebra note's closed-form bias expressions to check against. |
| Named estimand case for every margin result (i: collinear/absorbed, ii: convention bias, iii: exclusion failure) | Constitution #5, HARD: "never report (ii) or (iii) as 'valid exclusion yet biased' without saying which." A margin-bias finding without a stated case is analytically incomplete and referees in this literature (IV/exclusion-restriction papers) will ask which case obtains. | LOW (once algebra note exists) | Pure labelling/reporting discipline layered on top of the algebra note's proposition; no separate implementation, but every harness test and (later) experiment output must carry this label. |
| Sensitivity ranges (not point estimates) for `rho` and `delta` | Constitution #6, HARD: both parameters are structurally unidentified from the panel (trend-cycle correlation and instrument-margin exposure). Reporting a point "estimated rho" would be a false identification claim a referee would flag immediately. | LOW | Affects reporting conventions and the harness/experiment parameter grids — sweep, never estimate. |
| STOP-and-report gate after Deliverable 0, before any grid work | Constitution's "CRITICAL SEQUENCING" — the full grid is scoped only after 0a+0b+0c are complete and reported. This is a process/governance deliverable (a written finding), not code, but it is table stakes for the *project's* credibility as disciplined research (avoids the classic "simulate first, discover nothing, retrofit a story" failure mode). | LOW | Written artefact; gated by 0a, 0b, 0c all being complete. Gates all v2 (full grid) work. |
| Structural DGP that generates observables, not an additive residual | Constitution #7, HARD: contamination must emerge endogenously from the gap between true and BGP cost shares applied to input growth — multiplicative, not an injected noise term. A DGP that adds bias as a shock would be circular (assumes the conclusion). | HIGH | This is the core structural-engineering artefact: production function, markup/cost-share equations, two correlated latent factors, CU survey, instrument — all generating `Y_t, K_t, H_t, N_t, M_t`, factor prices, `CU_t`, `z_t`. Everything else (harness, tiny MC, v2 grid) is built on top of it. |

### Differentiators (What Makes This a Real Contribution, Not a Collinearity Artefact)

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| Two distinct-but-correlated cyclical factors (`C_u`, `C_mu`, correlation `kappa`), Constitution #4 HARD requirement | This is the load-bearing design choice of the whole project. With a single common shock, a freely estimated utilisation coefficient could absorb the margin term and "recover" technology for the wrong reason — indistinguishable from a genuine fix. Two factors let the audit show *when* apparent agreement between IV and UC methods is collusion-on-shared-bias versus genuine convergence. Without this, the margin-bias claim reduces to "utilisation coefficient is misspecified," a much weaker and non-novel claim. | HIGH | Must be built into the DGP itself (bivariate AR(1) with `corr(e_u, e_mu) = kappa`), not bolted on later. The collinear-absorption harness test (kappa=0.99) and the convention-bias test (kappa=0) exist specifically to demonstrate this factor structure is doing real work, not window dressing. |
| Estimand-case taxonomy (i: collinear/absorbed, ii: convention bias, iii: exclusion failure) as an operational classifier, not just a labelling convention | Turns "IV and UC sometimes disagree" into a diagnosable, falsifiable typology tied to observable panel moments (`kappa`, `delta`) — this is what elevates the paper from "here is a robustness concern" to "here is when to trust which method, as a function of what you can/can't observe about your instrument and factor structure." This is the intended `region_map.py` deliverable (v2), but the taxonomy itself is defined in the v1 algebra note. | MEDIUM (taxonomy definition in v1) / HIGH (operational lookup tool is v2) | Depends entirely on the algebra note (0c) stating the proposition first; the three harness tests (collinear-absorption, convention-bias, exclusion-failure) are the v1-scale empirical proof-of-concept for each case. |
| Tornqvist-survival gate as an early, decisive scope-determining test | CQST's own Appendix C.1 argues Tornqvist weights barely change their results — the standard defense against "just use better index weights." Showing the contamination channel *survives* Tornqvist (or honestly reporting that it doesn't, and narrowing scope) is what stops this paper from being dismissed with "CQST already checked that." Running it *early* (harness test 5, not buried in an appendix) signals methodological seriousness and pre-commits to a falsifiable go/no-go threshold (>80% removed = re-scope). | MEDIUM | Depends on the DGP and the base convention-bias configuration; reuses the same estimator with `Step 3'` (two-year moving-average realised shares) substituted for BGP shares. This one harness test result substantively determines whether v2 keeps the macro/E_macro ambitions or narrows to a pure theory paper — arguably the single highest-leverage v1 test. |
| Real-data grounding (0a, 0b) preceding any simulation, using the benchmark paper's own published numbers | Most design-audit / Monte Carlo critique papers in this literature go straight to a calibrated simulation and only gesture at real-world relevance in the discussion. Front-loading a real-data overlap check and a magnitude estimate built from CQST's *own* elasticities (not the author's preferred calibration) pre-empts the "this is just a simulation artefact, show me it matters on the actual data CQST used" referee objection — and does so before spending effort on the expensive structural machinery. | MEDIUM (mostly data engineering) | Independent of DGP/estimator code; depends only on data sourcing. This sequencing choice is itself a differentiator relative to typical practice, not just the individual checks. |
| Growth-accounting-faithful residual construction (researcher applies BGP-share convention to DGP-generated observables, exactly as CQST eq. 21) | Because contamination is derived from the *same construction procedure* the benchmark paper uses, the audit cannot be dismissed as attacking a strawman convention — it reproduces CQST's own estimator on a world where the true technology is known. This procedural fidelity is what makes the contamination term a critique of the convention itself rather than of a caricature of it. | HIGH (shared with the structural DGP table-stakes item) | Same underlying artefact as the structural-DGP table-stakes row; called out separately here because the *fidelity to CQST's actual equations* (not just "a" structural DGP) is the differentiator, not the DGP's mere existence. |

### Anti-Features (Explicitly Excluded, With Constitution's Reasoning)

| Feature | Why It Seems Appealing | Why the Constitution Forbids It | Alternative (What the Doc Prescribes Instead) |
|---------|------------------------|----------------------------------|------------------------------------------------|
| Validating estimator quality against smoothness or output-gap correlation | Intuitive face-validity check — "the adjusted series should be smoother / track the output gap better," which is literally CQST's own headline framing (their adjusted TFP is "less volatile and less cyclical"). | Constitution #3: this is not ground truth. Smoothness is exactly the artefact the constant-share convention can produce independent of whether it recovers true technology — using it as a validation criterion would be circular, potentially rewarding the very bias under investigation. Also explicit in PROJECT.md's Out of Scope. | Planted-truth recovery only: bias and RMSE measured against the DGP's known `Z_t`. |
| Corrected per-cell technology *levels* as a headline result | Would be the most legible, publication-friendly output — "here is our better TFP series for Germany manufacturing 2008-2012" — mirrors what CQST themselves publish. | Constitution #8: per-cell state-space estimates are too fragile with ~28 annual observations per cell to carry a headline claim; correcting levels cell-by-cell overclaims precision the data cannot support. Explicit in PROJECT.md's Out of Scope. | Macro results expressed as sign/ranking/exposure claims read off the analytic proposition's regions (`ranking_exposure.py`, v2), calibrated from Deliverable 0b — never as corrected per-cell series. |
| Per-cell MLE for the state-space (UC) estimator's hyperparameters | Would let each cell "speak for itself" and seems more rigorous than imposing external hyperparameters. | With ~28 annual obs/cell, per-cell MLE of a bivariate UC model (trend + AR(2) cycle + correlated innovations) is exactly the kind of fragile, tunable estimation the Constitution's "algebra before simulation" and "no fragile per-cell estimates" principles are designed to prevent — small-sample MLE in state-space models is notoriously unstable and would invite the "you tuned it" objection. | Pooled or externally calibrated hyperparameters (per Estimators section), applied uniformly; and even the UC estimator itself is minimum-scope in v1 (only enough for 0c's tiny MC — full SSM robustness is v2). |
| Building the full experiment grid (E_taxonomy, E_sign, E_map, E_macro, E_capital, E_bartik) in v1 | Tempting to build the "whole paper" at once since the DGP and estimators will be needed eventually anyway; feels more complete/impressive as a first milestone. | Constitution's "CRITICAL SEQUENCING": the full grid is expensive (SSM robustness variants, macro exposure mapping, Bartik decomposition) and is explicitly gated on Deliverable 0's real-data results showing the channel is material. Building it first risks the classic failure mode the doc is designed to prevent: expensive simulation work discovering nothing, or worse, a paper built before checking if the phenomenon exists on real data. | v1 = Deliverable 0 (0a/0b/0c) + harness rig only; STOP-and-report gate; full grid explicitly deferred to v2, scoped only after the gate clears. |
| Full state-space estimator with correlated-UC robustness variant, hand-rolled Kalman filter if needed | The "complete" version of the SSM estimator described in the theory section (Planas-Roeger-Rossi style, with a correlated-innovation robustness check) is the more publication-ready comparator to IV. | v1 only needs the minimum SSM sufficient for the 0c tiny Monte Carlo (2-3 seeded cells, one per case) to confirm the algebra note's proposition — not a fully general, robustness-tested estimator. Building the complete version (and potentially a hand-rolled Kalman filter if `statsmodels` lacks correlated-innovation support) is real, nontrivial engineering effort that the sequencing constraint says to defer. | Minimal SSM sufficient for 0c only; full SSM + correlated-UC robustness + possible hand-rolled Kalman deferred to v2. |
| Capital accumulation dynamics in the DGP | Feels more "complete" as a structural macro model — capital stocks are usually endogenous in growth theory. | Explicitly out of scope: only variable capital *utilisation* matters at business-cycle frequency for this contamination channel; modelling accumulation dynamics adds complexity with no diagnostic payoff (violates Constitution #2's "diagnostic not realistic" principle — every DGP feature must change which estimator fails, and accumulation dynamics don't). | Capital stock `K_t` is exogenous/slow-moving/predetermined; only `u_K,t` (utilisation) is stochastic at cycle frequency. |
| Nominal rigidities, labour-leisure choice, multi-good general equilibrium | Would make the DGP look more like a "real" DSGE model, which some referees in macro might expect. | Explicitly out of scope — these features would not change which estimator fails (again, Constitution #2's diagnostic-not-realistic principle) and would balloon DGP complexity without adding a nameable failure mode relevant to the utilisation/margin contamination question. | Keep the DGP the "smallest world in which the two estimators can give different wrong answers." |
| Unit-root/fractional technology processes, SVAR / long-run restrictions | These are standard tools in the TFP/growth-accounting literature and might seem necessary for "completeness" relative to that literature. | Explicitly deferred to v2 — orthogonal to the v1 question (bias from the margin/utilisation contamination channel), and would require additional identification machinery not needed to prove the core channel exists and is material. | Deferred to v2; v1's `Z_t` is a simple planted AR(1) around trend. |
| Estimating `rho` (instrument-technology correlation) or `delta` (instrument-margin exposure) from the panel | Both look like they "should" be estimable — they're just correlations, and the panel has real data on utilisation, margins, and instruments. | Constitution #6, HARD: both are structurally unidentified given the DGP (the instrument-technology correlation is an exclusion-restriction violation parameter; the instrument-margin exposure is directly unobservable without the latent factors). Reporting a point estimate would be a false identification claim. | Sweep both over calibration-informed ranges (rho in [-0.3, 0.3], delta in [-0.3, 0.3]) and report sensitivity, never a point estimate. |
| Compendium/series-selection rule for choosing which real-data series to use across countries/sources | Seems necessary groundwork for the real-data deliverables (0a/0b) since multiple candidate sources exist (OECD MFP, EU KLEMS, CQST-published, DLEU). | Explicitly separated out as its own institutional note, not part of this audit's deliverables — conflating data-source governance with the econometric audit would blur scope and slow the v1 gate. | Handled as a separate institutional note; v1 uses the CQST-five/KLEMS-market-economy scope directly per the calibration table. |

## Feature Dependencies

```
Minimal structural DGP (observables, two correlated factors, BGP-share residual construction)
    └──requires──> Algebra note (0c) states proposition FIRST (Constitution #1: algebra before simulation)
                       └──gates──> Tiny Monte Carlo (0c, 2-3 seeded cells)
                       └──gates──> Harness rig (all 5 tests check against the algebra's closed-form bias)

Harness: Null test
    └──gates──> Collinear-absorption test, Convention-bias test, Exclusion-failure test, Tornqvist-reduction test
                (if null fails: DGP/estimator implementation is wrong — STOP, do not interpret other tests)

Two correlated cyclical factors (kappa) [DGP-level, HARD requirement]
    └──enables──> Collinear-absorption test (kappa=0.99) proving Case i is real, not assumed
    └──enables──> Convention-bias test (kappa=0.0) proving Case ii is distinguishable from Case i
    └──enables──> Estimand-case taxonomy (differentiator) being an operational, falsifiable classification

Convention-bias harness test (BGP shares)
    └──requires-same-setup-as──> Tornqvist-reduction test (Step 3' substituted for Step 3)
                                     └──gates──> E_tornqvist scope decision (>80% reduction ⇒ narrow to theory-only in v2)

Deliverable 0a (overlap check, real data) ─┐
Deliverable 0b (magnitude estimate, real data) ─┤──all three required──> STOP-and-report gate ──gates──> v2 full grid
Deliverable 0c (algebra + tiny MC) ─────────────┘                                                (E_taxonomy, E_sign, E_map,
                                                                                                   E_macro, E_capital, E_bartik)

Reproducibility spine (seeds, config, single entry point)
    └──enhances──> every other deliverable (referee-credibility multiplier, not a standalone artefact)

Named estimand case (i/ii/iii)
    └──requires──> Algebra note's proposition (region definitions over kappa, gamma, delta, rho, capital intensity)

Corrected per-cell levels [ANTI-FEATURE] ──conflicts-with──> Macro sign/ranking/exposure result (Constitution #8)
Validation-against-smoothness [ANTI-FEATURE] ──conflicts-with──> Planted-truth-only validation (Constitution #3)
Full SSM + correlated-UC robustness [v2] ──conflicts-with──> v1 sequencing constraint (minimum SSM only, gated by 0c)
```

### Dependency Notes

- **Algebra note (0c) gates the DGP's harness rig and the tiny Monte Carlo:** this is the project's central sequencing rule (Constitution #1). No harness test or simulation result is credible or even interpretable until the analytic bias formula and region proposition exist to check the simulation against. Any implementation branch that starts coding the DGP without a completed proposition inverts the gate.
- **The null test gates the other four harness tests, not just precedes them:** if the null test fails, the other four tests are diagnosing a bug, not a phenomenon. This should be a hard stop in the harness runner, not just an ordering convention.
- **The two-correlated-factor structure is a DGP-level dependency for the entire differentiator layer:** the collinear-absorption and convention-bias tests, and by extension the estimand-case taxonomy, only demonstrate anything if `kappa` is a genuine free parameter in the DGP's factor structure — not a single shock relabelled. This must be architected into the DGP from the start, not retrofitted.
- **The Tornqvist-reduction test shares its DGP configuration with the convention-bias test** (same `kappa=0, delta=0, gamma>0` setup) but swaps the researcher's share-construction step — this is cheap to add once the convention-bias test exists, and its result is the single highest-leverage go/no-go signal for v2 scope (E_macro's ambitions specifically).
- **Deliverable 0a and 0b are independent of the DGP/estimator code** — both operate entirely on real data (EU KLEMS, OECD MFP, CQST-published series, DLEU markups) and CQST's own published elasticities. They can and should proceed in parallel with 0c's algebra work, and their only shared dependency is real-data sourcing (flagged as genuine access-uncertainty Phase 0 work in PROJECT.md).
- **All three of 0a, 0b, 0c must complete before the STOP-and-report gate, which gates all v2 work:** this is a hard AND, not any-of — a strong overlap check with weak magnitude estimate (or vice versa) is not sufficient to greenlight the full grid.
- **Anti-features conflict with, rather than merely omit, table-stakes/differentiator items:** corrected per-cell levels are not just "extra" — building them and presenting them as a headline would actively undermine the Constitution's fragility argument (Constitution #8) and would need to be walked back. Same for validation-against-smoothness: it doesn't coexist peacefully with planted-truth validation, it contradicts its epistemic basis.

## MVP Definition

### Launch With (v1 = Deliverable 0 + Harness Rig)

- [ ] Real-data panel sourced and staged (EU KLEMS, OECD MFP, CQST-published series, DLEU markups; CQST five countries, KLEMS market economy) — foundation for 0a and 0b; genuine access risk, do first
- [ ] Deliverable 0a — overlap check (exposure vs. deceleration, Spearman rho, pass bar rho>0.3 at 5%) — establishes empirical plausibility before any simulation spend
- [ ] Deliverable 0b — magnitude estimate (contamination term swept over gamma, cumulated 2008-2012, ranking-flip feasibility) — establishes economic materiality using CQST's own elasticities
- [ ] Deliverable 0c — algebra note (region proposition over kappa/gamma/delta/rho/capital intensity) + tiny Monte Carlo (2-3 seeded cells, one per case) — the analytic backbone everything else checks against
- [ ] Minimal structural DGP (two correlated factors, structural residual construction per CQST eq. 21) — sufficient only for 0c's tiny MC, not the full grid
- [ ] Harness rig: null, collinear-absorption, convention-bias, exclusion-failure, Tornqvist-reduction — automated proof the DGP/estimators behave as the algebra predicts
- [ ] Reproducibility spine: seeded entry point, logged seeds, one config file
- [ ] STOP-and-report gate: written finding on 0a/0b/0c results before any grid work is scoped

### Add After Validation (v2, Triggered by Gate Clearing)

- [ ] Full experiment grid: E_taxonomy, E_sign, E_map, E_capital — triggered by STOP-and-report gate clearing (0a overlap confirmed, 0b magnitude sufficient, 0c proposition holds in the tiny MC)
- [ ] E_macro (ranking-flip / exposure map, sourced from proposition regions + 0b calibration, never per-cell levels) — triggered by the same gate, additionally conditioned on 0a's overlap holding
- [ ] E_bartik (first-stage decomposition, appendix) — triggered by the gate; not deferred further once v2 starts, per the design doc's open decisions
- [ ] Full state-space estimator with correlated-UC robustness (possible hand-rolled Kalman filter if `statsmodels` lacks correlated-innovation support) — triggered by gate clearing AND by the plan-phase statsmodels capability check

### Future Consideration (Explicitly Deferred, No Near-Term Trigger)

- [ ] Unit-root / fractional technology processes, SVAR / long-run restrictions — orthogonal to the core contamination-channel question; defer indefinitely unless a specific reviewer or extension demands it
- [ ] Capital accumulation dynamics, nominal rigidities, labour-leisure choice, multi-good GE — never planned; would violate the "diagnostic not realistic" principle regardless of milestone
- [ ] Compendium series-selection rule — belongs in a separate institutional note, not this audit, at any milestone

## Feature Prioritization Matrix

| Feature | Referee-Credibility Value | Implementation Cost | Priority |
|---------|---------------------------|----------------------|----------|
| Algebra note + region proposition (0c) | HIGH | HIGH | P1 |
| Minimal structural DGP (two-factor, structural residual) | HIGH | HIGH | P1 |
| Harness rig (5 tests) | HIGH | MEDIUM-HIGH | P1 |
| Overlap check (0a) | HIGH | MEDIUM | P1 |
| Magnitude estimate (0b) | HIGH | MEDIUM | P1 |
| Reproducibility spine | HIGH (multiplier) | LOW-MEDIUM | P1 |
| STOP-and-report gate | HIGH (governance) | LOW | P1 |
| Named estimand case labelling | MEDIUM-HIGH | LOW | P1 |
| Tiny Monte Carlo (0c) | HIGH | MEDIUM (once DGP + algebra exist) | P1 |
| Full experiment grid (E_taxonomy/E_sign/E_map/E_capital) | HIGH | HIGH | P2 (v2, gated) |
| E_macro ranking/exposure map | HIGH | MEDIUM-HIGH | P2 (v2, gated) |
| Full SSM + correlated-UC robustness | MEDIUM-HIGH | HIGH | P2 (v2, gated) |
| E_bartik decomposition | MEDIUM | MEDIUM | P2 (v2) |
| Corrected per-cell levels | NEGATIVE (undermines credibility) | — | Do not build |
| Validation against smoothness/output-gap | NEGATIVE (circular) | — | Do not build |
| Capital accumulation dynamics / nominal rigidities / multi-good GE | NEGATIVE (adds noise, no diagnostic payoff) | — | Do not build |

**Priority key:**
- P1: Must have for v1 (Deliverable 0 + harness rig) gate
- P2: Gated — built only after the STOP-and-report gate clears; scoped in v2
- Do not build: Anti-features per Constitution's explicit reasoning

## Reference-Point Feature Analysis

Rather than commercial "competitors," the relevant comparison is against the benchmark paper and against generic Monte Carlo robustness-check practice in applied econometrics.

| Aspect | CQST (2024/2025 JEEA) benchmark | Generic robustness-check MC study | This Audit's Approach |
|--------|----------------------------------|-------------------------------------|------------------------|
| Cost-share convention | Constant BGP share (their eq. 21); checks Tornqvist as a robustness appendix (C.1), finds little change | Usually not examined as a source of bias at all | Treats the BGP-vs-Tornqvist choice as the central object; derives its bias analytically, then tests whether it survives Tornqvist as an early gating test, not an afterthought |
| Cyclical markup/margin | Not modelled as cyclical; margin/profit-level adjustment only, no markup-cyclicality adjustment | N/A | Explicitly plants a second correlated cyclical factor (`C_mu`) so the margin's cyclical contamination can be separated from utilisation |
| Ground truth for validation | Real-world plausibility (less volatile, less cyclical TFP) — a smoothness-style argument | Often none, or in-sample fit | Planted synthetic technology only (Constitution #3); explicitly rejects smoothness/output-gap validation |
| Sequencing (theory vs. simulation) | Standard applied paper: model, estimate, robustness-check | Often simulation-first, narrative-fit second | Algebra-before-simulation is a hard gate (Constitution #1); real-data plausibility/magnitude checks (0a/0b) precede any DGP build |
| Headline unit of result | Corrected TFP levels/series per country-sector | Varies | Deliberately avoids corrected per-cell levels; headline is sign/ranking/exposure regions from the proposition (v2 E_macro), reasoning it is more robust to the ~28-obs/cell fragility that levels-based claims ignore |

## Sources

- `mfp_cyclicality_design_doc.md` (repo root) — primary source; Constitution (10 numbered principles), Theory, Deliverable 0 spec (0a/0b/0c), Harness tests, Experiments, Out-of-scope, Open decisions. All table-stakes/differentiator/anti-feature classifications above are traced directly to this document's explicit language, not inferred.
- `.planning/PROJECT.md` — v1/v2 scope boundary, Out of Scope list with reasoning, Key Decisions table, data-sourcing risk framing.
- [Revisiting Productivity Dynamics in Europe: A New Measure of Utilization-Adjusted TFP Growth, JEEA 23(4), 2025](https://academic.oup.com/jeea/article-abstract/23/4/1598/7958961) — benchmark paper (CQST), confirms published form and "less volatile, less cyclical" framing this audit explicitly declines to use as a validation criterion.
- [CQST replication package, Zenodo](https://zenodo.org/records/14011869) — confirms CQST publish data/programs/series, relevant to Deliverable 0a/0b real-data sourcing.
- [Mostly Harmless Simulations? Using Monte Carlo Studies for Estimator Selection, J. Applied Econometrics 2019](https://onlinelibrary.wiley.com/doi/full/10.1002/jae.2724) — corroborates (MEDIUM confidence, general literature not project-specific) that planted-truth recovery is the standard/expected criterion for Monte Carlo estimator-selection studies in applied econometrics, and that atheoretical/non-analytically-grounded Monte Carlo comparisons are considered weak evidence by the field — consistent with this project's Constitution #1 (algebra before simulation).

---
*Feature research for: structural Monte Carlo design-audit, cyclical MFP adjustment / growth accounting*
*Researched: 2026-07-03*
