# GSD / Claude Code Prompt: Cyclical-Adjustment Decomposition + Audit (Revised)

Paste CONSTITUTION and SPECIFY into the GSD phases (`/gsd:discuss-phase`), or hand the whole file to Claude Code. Maps to constitution -> specify -> plan -> tasks -> implement.

ONE IDEA: when does agreement between cyclical-adjustment methods corroborate the truth, and when do the methods agree because they share a bias? In a calibrated country-sector DGP with planted technology, IV and unobserved-components adjustments are classified by whether they (a) bracket truth, (b) collude (same-signed bias), or (c) one dominates, as a function of observable panel moments, AND the cross-country/sector productivity-slowdown ranking is shown to be partly a contamination artefact. The result is stated ANALYTICALLY first, QUANTIFIED by simulation second, and the macro consequence is read off the analytic regions, NOT off fragile per-cell estimates.

CRITICAL SEQUENCING: the first deliverable is NOT a simulation. It is:

- (0a) an OVERLAP CHECK on real data,
- (0b) a BACK-OF-ENVELOPE MAGNITUDE ESTIMATE,
- (0c) a two-page algebra note deriving the estimands + a tiny Monte Carlo confirming the regions.

The full grid is built only after all three are complete and reported.

BENCHMARK PAPER: Comin, Quintana, Schmitz, Trigari (2024, JEEA), hereafter CQST. They adjust for profit levels (cost shares) and use CU surveys. They do NOT adjust for cyclical markup variation. This paper studies the cost of CQST's constant-share convention when the margin varies over the cycle. Frame accordingly: CQST is the state of the art, this paper identifies a residual contamination channel their method leaves in place.

---

## CONSTITUTION (non-negotiable)

1. **Algebra before simulation.** Derive each estimator's bias relative to planted technology analytically in a stripped-down model BEFORE building the Monte Carlo grid. A simulation that finds bias without a prior analytic result is tuned code and is rejected by referees. The simulation quantifies regions the algebra defines.

2. **Diagnostic, not realistic.** The DGP is the smallest world in which the two estimators can give different wrong answers. Each feature must introduce a distinct nameable failure mode. Features that do not change which estimator fails are removed.

3. **Ground truth planted, never inferred.** Estimator quality is recovery of planted technology. No validation against smoothness or output-gap correlation counts.

4. **Two cyclical factors, not one.** Utilisation and the margin are driven by DISTINCT but correlated cyclical factors (correlation kappa a parameter). A single common shock lets a freely estimated utilisation coefficient absorb the margin term and recover technology for the wrong reason. The two-factor structure is what makes the margin result real rather than a collinearity artefact. THIS IS A HARD REQUIREMENT.

5. **Name the estimand case.** The margin result is precise only when the case is stated:
   - (i) margin collinear with utilisation (`kappa -> 1`) => absorbed, recovered-but-mislabelled;
   - (ii) margin partly independent (`kappa < 1`, `delta = 0`) => convention bias, margin stays in the residual;
   - (iii) instrument shifts margin directly (`delta != 0`) => genuine exclusion failure.

   Never report (ii) or (iii) as "valid exclusion yet biased" without saying which.

6. **rho AND delta are sensitivity ranges, not estimates.** The trend-cycle correlation `rho` (instrument-technology) CANNOT be estimated from the panel. The instrument-margin exposure `delta` (`corr(z, C_mu | C_u)`) CANNOT be estimated either. Sweep both over ranges; never write "estimated rho" or "estimated delta."

7. **Growth-accounting framing, structural DGP.** The DGP generates OBSERVABLES (output, inputs, factor prices, CU survey responses), not a reduced-form residual. The researcher CONSTRUCTS the residual from observables using the BGP-share convention, exactly as CQST do (their eq. 21). The contamination emerges endogenously from the gap between true and BGP cost shares applied to input growth rates. THIS IS NOT AN ADDITIVE ERROR TERM. Official MFP is an analytical residual under maintained assumptions; the estimator faithfully follows the constant-margin convention; the simulation quantifies the cost of that convention.

8. **Macro result from the proposition, not the filter.** The macro re-interpretation is in v1 (the method must be shown changing a substantive conclusion). But it is built as a SIGN / RANKING / EXPOSURE result inherited from the proposition, NOT as corrected per-cell technology levels. Per-cell state-space estimates are too fragile (~28 annual obs/cell) to carry a headline.

9. **The E_tornqvist experiment is required.** CQST Appendix C.1 shows Tornqvist weights barely change their results. The simulation MUST show the contamination persists after the researcher uses Tornqvist weights (two-year moving averages of realised cost shares) instead of BGP shares. If it does not persist, the paper's quantitative bite is limited and the scope must narrow to the theoretical taxonomy.

10. **Reproducibility.** One seeded entry point; explicit logged seeds; no hidden state.

---

## THEORY (the equations the DGP implements)

This section contains the structural equations. The coding agent implements THESE, not verbal descriptions. All notation follows CQST where possible.

### Production function

Per industry `i` in period `t` (industry subscripts dropped):

```text
Y_t = Z_t * (u_K,t * K_t)^alpha_K * (E_t * H_t * N_t)^alpha_L * M_t^alpha_M
```

where `alpha_K + alpha_L + alpha_M = 1` (constant returns).

- `Z_t`: planted TFP (the target).
- `K_t`: capital stock (predetermined, slow-moving).
- `u_K,t`: capital utilisation rate, driven by `C_u`.
- `E_t`: worker effort (unobserved), driven by `C_u`.
- `H_t`: hours per worker (observed).
- `N_t`: employment (observed).
- `M_t`: materials (observed).

### Markup and cost shares

The firm charges a price:

```text
P_t = (1 + mu_t) * MC_t
```

where `mu_t` is the price-cost margin. Under cost minimisation, the cost share of factor `j` is:

```text
alpha_j_t = (cost of j) / TC_t
```

where:

```text
TC_t = P_t * Y_t / (1 + mu_t)
```

The BGP cost share is:

```text
alpha_j_bar = E[alpha_j_t]  (time average)
```

The planted markup is:

```text
mu_t = mu_bar + gamma * C_mu,t
```

where `gamma` controls the cyclicality of the margin and `C_mu` is the margin factor.

### The contamination term (the key equation)

The researcher constructs the Solow/CQST residual using BGP shares:

```text
measured_MFP_t = dY_t - sum_j alpha_j_bar * dX_j_t
```

True TFP growth is:

```text
dZ_t = dY_t - sum_j alpha_j_t * dX_j_t - utilisation_terms
```

Therefore:

```text
measured_MFP_t = dZ_t + utilisation_terms + CONTAMINATION_t
```

where:

```text
CONTAMINATION_t = sum_j (alpha_j_bar - alpha_j_t) * dX_j_t
```

This is the structural object. It is MULTIPLICATIVE in input growth rates. It is NOT an additive shock. The coding agent computes it from the generated observables, not by adding a noise term.

### The latent factors

Two correlated AR(1) factors:

```text
C_u,t   = phi_u * C_u,t-1   + e_u,t
C_mu,t  = phi_mu * C_mu,t-1 + e_mu,t

corr(e_u, e_mu) = kappa
```

Utilisation loadings:

```text
u_K,t = u_K_bar * exp(b_K * C_u,t)      (capital utilisation)
E_t   = E_bar * exp(b_E * C_u,t)        (worker effort)
```

Markup:

```text
mu_t = mu_bar + gamma * C_mu,t
```

### Instrument

```text
z_t = phi_z * C_u,t + delta * C_mu,t + rho * dZ_t + eta_t
```

where `eta_t` is noise. Parameters:

- `phi_z`: instrument relevance for utilisation (first-stage strength)
- `delta`: direct instrument-margin exposure (separates Cases ii and iii)
- `rho`: instrument-technology correlation (exclusion violation; sensitivity parameter)

### Capacity utilisation survey (observed)

Following CQST eq. (18), CU is a summary statistic for variable inputs:

```text
CU_t = (E_t * H_t * N_t / E_FC * H_FC * N_FC)^alpha_L * (M_t / M_FC)^alpha_M
```

In growth rates (the researcher observes `dCU_t`):

```text
dCU_t = alpha_L * (dE_t + dH_t + dN_t - dE_FC - dH_FC - dN_FC)
        + alpha_M * (dM_t - dM_FC)
```

For the simulation, approximate:

```text
dCU_t = beta_CU * C_u,t + measurement_noise
```

### What the researcher does (the estimation pipeline)

1. Observe `Y_t`, `K_t`, `H_t`, `N_t`, `M_t`, factor prices, `CU_t`.
2. Compute cost shares from factor prices and quantities.
3. Take BGP averages of cost shares: `alpha_j_bar`.
4. Construct `measured_MFP_t = dY_t - sum_j alpha_j_bar * dX_j_t`.
5. Estimate: `measured_MFP_t = kappa_i + beta * dCU_t + epsilon_t`, with `z_t-1` as instrument for `dCU_t` following CQST eq. 21.
6. Adjusted TFP = `kappa_i + epsilon_t`.

This pipeline is what the code implements as "the IV estimator." The SSM estimator uses the same observables but a different identification strategy.

### Tornqvist variant (required experiment)

In the Tornqvist variant, Step 3 is replaced:

```text
Step 3': Compute alpha_j_t as Tornqvist weights:
         alpha_j_t = (cs_j,t + cs_j,t-1) / 2,
         where cs_j,t is the cost share in year t.

Step 4': Construct measured_MFP_t = dY_t - sum_j alpha_j_t * dX_j_t.
```

Everything else is the same. The question is whether `CONTAMINATION_t` survives this change. If it does, the CQST Appendix C.1 result is not evidence against the paper.

### State-space estimator (Planas-Roeger-Rossi 2013 style)

Bivariate unobserved-components model:

Observation equations:

```text
dY_t - sum_j alpha_j_bar * dX_j_t = tau_t + c_t + epsilon_t   (measured MFP)
dCU_t = lambda * c_t + nu_t                                   (CU survey)
```

Transition equations:

```text
tau_t = tau_t-1 + zeta_t                     (random walk trend = TFP)
c_t   = phi_1 * c_t-1 + phi_2 * c_t-2 + xi_t (AR(2) cycle)
```

Benchmark restriction:

```text
cov(zeta_t, xi_t) = 0
```

Correlated-UC robustness:

```text
cov(zeta_t, xi_t) != 0
```

The DGP VIOLATES the benchmark restriction because the margin factor `C_mu` is correlated with both technology (through the contamination term in measured MFP) and the cycle (through `kappa`). The SSM has no separate margin state, so it misattributes the margin component.

NOTE: `statsmodels.tsa.UnobservedComponents` may not support correlated innovations. If so, hand-roll the Kalman filter. Decide this during the plan phase by checking statsmodels capabilities; do not discover it during implementation.

---

## SPECIFY

### DELIVERABLE 0 (build first, gates everything)

#### 0a: OVERLAP CHECK (real data, no simulation needed)

Task: check whether high-capital-intensity, countercyclical-margin sectors coincide with the cells showing the sharpest measured post-2008 MFP deceleration.

Data sources:

- MFP data: OECD MFP database (`doi.org/10.1787/data-00686-en`) or EU KLEMS Solow residuals. CQST publish their adjusted series at `tomgschmitz.wordpress.com`. Use both raw Solow and CQST-adjusted as comparisons.
- Capital intensity: capital cost share from EU KLEMS. Asset-level rental-rate-weighted stocks / total cost. Cross-check with CQST Table 2.
- Margin cyclicality:
  - correlation of sector-level profit share (`1 - TC/PY`) with the output gap (HP-filtered real VA), by KLEMS sector;
  - if available: De Loecker-Eeckhout-Unger (2020) firm-level markups aggregated to KLEMS sectors.
- Post-2008 deceleration: average annual MFP growth 2008-2018 minus 1995-2007, by country-sector cell.

Operationalisation:

- Compute `exposure_i = capital_intensity_i * |margin_cyclicality_i|` for each cell.
- Compute `deceleration_i = mean(MFP_growth, 2008-2018) - mean(MFP_growth, 1995-2007)`.
- Report Spearman rank correlation between exposure and deceleration.
- Report scatter plot with cells labelled by country-sector.
- Pass criterion: Spearman rho > 0.3 and significant at 5%. If not met, report and flag that the macro section should be narrow or omitted.

Countries: `DEU`, `ESP`, `FRA`, `ITA`, `GBR` (the CQST five). Sectors: KLEMS market economy (25 industries, as in CQST Table A.1).

Output:

- `overlap_check.py`
- `figures/overlap_scatter.pdf`
- short text summary

#### 0b: BACK-OF-ENVELOPE MAGNITUDE ESTIMATE (real data, no simulation needed)

Task: using CQST's published elasticities and EU KLEMS input growth rates, compute the contamination term for each country-sector cell under a range of `gamma` values.

Method:

- For each cell, use CQST Table 2 elasticities as `alpha_j_bar`.
- Compute `alpha_j_t(gamma)` by perturbing the markup:

```text
mu_t = mu_bar + gamma * cycle_t
```

where `cycle_t` is the HP-filtered cyclical component of the cell's profit share.

- Compute:

```text
contamination_t = sum_j (alpha_j_bar - alpha_j_t(gamma)) * dX_j_t
```

where `dX_j_t` are the actual EU KLEMS input growth rates.

- Cumulate contamination over 2008-2012 for each cell.
- Sweep `gamma` over `[0, 0.05, 0.10, 0.15, 0.20]`.

Pass criterion: for at least one plausible `gamma`, the cumulated contamination in at least two country-sector cells exceeds the cross-country gap in measured post-2008 MFP deceleration. If so, ranking flips are feasible.

Output:

- `magnitude_estimate.py`
- `figures/contamination_by_gamma.pdf`

#### 0c: ALGEBRA NOTE + TINY MONTE CARLO

A short derivation: under the decomposition in the THEORY section, the bias of each estimator relative to planted technology, in the stripped-down two-factor model.

State the proposition: classify `(kappa, gamma, delta, rho, capital intensity)` into regions of same-signed bias, opposite-signed bias, and MSE dominance.

Then a minimal seeded Monte Carlo confirming the algebra in 2-3 cells (one per case).

STOP and report before building anything else.

Output:

- `theory/algebra_note.md` or `.tex`
- `theory/symbolic_checks.py` optional SymPy
- `figures/tiny_mc_confirmation.pdf`

---

## The DGP (structural, generates observables)

Panel: country-sector-year, calibrated to the OECD panel (20 countries, CQST sector set, 1995-2022; ~28 annual obs per cell).

Per country-sector cell, the DGP generates:

1. Planted technology `Z_t` (AR(1) around trend).
2. Two latent factors `C_u,t`, `C_mu,t` (bivariate AR(1), `corr = kappa`).
3. Capital stock `K_t` (slow-moving, exogenous accumulation path).
4. Capital utilisation `u_K,t = f(C_u,t)`.
5. Labour: employment `N_t`, hours `H_t` (observed); effort `E_t` (unobserved, driven by `C_u`).
6. Materials `M_t` (observed, driven by demand + `C_u`).
7. Output `Y_t` from the production function.
8. Markup `mu_t = mu_bar + gamma * C_mu,t`.
9. Factor prices consistent with cost minimisation at `mu_t`.
10. Cost shares `alpha_j_t = (cost of j) / TC_t`.
11. CU survey response `CU_t` (driven by `C_u` + noise).
12. Instrument `z_t = phi_z * C_u,t + delta * C_mu,t + rho * dZ_t + noise`.

The researcher observes: `Y_t`, `K_t`, `H_t`, `N_t`, `M_t`, factor prices, `CU_t`, `z_t`.

The researcher does NOT observe: `Z_t`, `C_u,t`, `C_mu,t`, `E_t`, `u_K,t`, `mu_t`.

---

## Estimators

### 1. IV utilisation adjustment (CQST-style)

- Constructs `measured_MFP` using BGP cost shares.
- Regresses on `dCU_t` instrumented with `z_t-1`.
- Sub-variant (a): free coefficient.
- Sub-variant (b): convention/fixed-share.
- Tornqvist variant: uses `Step 3'` instead of `Step 3`. REQUIRED.

### 2. Unobserved-components / state-space

- Bivariate UC model (`measured MFP + CU`).
- Benchmark: orthogonal trend-cycle innovations.
- Robustness: correlated-UC (MNZ style).
- Pooled or calibrated hyperparameters (NOT per-cell MLE).
- If `statsmodels.tsa.UnobservedComponents` cannot do correlated innovations, implement a hand-rolled Kalman filter with the state-space from the THEORY section. Check during plan phase.

### 3. Labour-only IV

Deliberate failure benchmark for `E_capital` only.

---

## Experiments (paper order)

### E_tornqvist (required, run early)

Same DGP, same IV estimator, but researcher uses Tornqvist weights. Does `CONTAMINATION_t` survive? Report bias with BGP shares vs. bias with Tornqvist shares, by cell. If Tornqvist removes >80% of the contamination, flag and reassess paper scope.

### E_taxonomy (lead)

Cases i, ii, iii from Constitution 5. Vary `kappa` and `delta`. Show the three regimes empirically.

### E_sign

Sweep `rho`, `kappa`, `delta`; report bias size AND direction for both estimators.

- Same-sign = collusion.
- Opposite-sign = bracket.
- The map.

### E_map

Observable diagnostics -> expected error + warning. The operational tool.

### E_macro (gated by overlap check)

Ranking flips and exposure map using the proposition's regions + calibration from Deliverable 0b. NOT corrected per-cell levels.

### E_capital

Bias vs. capital intensity, both-channels vs. labour-only.

### Appendix: E_bartik

First-stage decomposition: how much of the instrument's explanatory power comes from sector-exposure weights vs. common shock variation? If >50% from exposure weights, the Bartik concern is quantitatively relevant and must be discussed.

---

## Harness tests (automated, run before every experiment)

All tests use the planted-truth DGP with known parameters.

1. **Null test (validates the rig).** `gamma = 0`, `rho = 0`, `delta = 0`. IV bias within tolerance of zero (`|mean bias| < 0.5 * se`). If this fails, the DGP or estimator implementation is wrong. STOP.

2. **Collinear absorption test.** `kappa = 0.99`, `rho = 0`, `delta = 0`, `gamma > 0`. Free-coefficient IV recovers technology (bias near zero). Convention IV does not (`bias = gamma * loading`). Tests Case i.

3. **Convention bias test.** `kappa = 0.0`, `rho = 0`, `delta = 0`, `gamma > 0`. IV bias equals the contamination term (margin loading times input growth differential). Tests Case ii.

4. **Exclusion failure test.** `kappa = 0.5`, `rho = 0`, `delta = 0.5`, `gamma > 0`. IV bias exceeds convention bias (additional bias from `delta`). Tests Case iii.

5. **Tornqvist reduction test.** Same as test 3, but researcher uses Tornqvist weights. Report fraction of bias remaining. This is the `E_tornqvist` gate.

---

## Outputs

- DELIVERABLE 0 FIRST:
  - `overlap_check.py`
  - `magnitude_estimate.py`
  - algebra note
  - REPORT AND PAUSE. Do not proceed to the grid without explicit go-ahead.
- Seeded figures for:
  - `E_tornqvist`
  - `E_taxonomy`
  - `E_sign`
  - `E_map`
  - `E_capital`
- Results table: bias and RMSE per estimator per cell.
- `region_map.py`: diagnostics -> `{least-biased method, expected residual bias, same/opposite-sign warning}`. Lookup table parameterised by the analytic proposition. NOT a black-box classifier.
- `ranking_exposure.py`: maps the proposition's regions onto the panel to produce the resilience-ranking flips and exposure map for `E_macro`. Sourced from regions + calibration, NOT from per-cell corrected levels.

---

## Calibration (external, not tuned)

Key parameters and their sources:

| Parameter | Meaning | Source | Range |
|---|---|---|---|
| `mu_bar` | BGP markup | CQST profit shares (Table A.13) | 0.03-0.15 |
| `gamma` | Margin cyclicality | profit share cyclical component | 0.0-0.20 |
| `alpha_K_bar` | Capital elasticity | CQST Table 2 | 0.09-0.17 |
| `kappa` | Factor correlation | not directly observable; swept | 0.0-1.0 |
| `rho` | Instrument-technology corr | sensitivity parameter; swept | -0.3 to 0.3 |
| `delta` | Instrument-margin exposure | sensitivity parameter; swept | -0.3 to 0.3 |
| `phi_u`, `phi_mu` | Factor persistence | AR(1) on CU and profit share | 0.5-0.9 |
| `T` | Sample length | CQST sample | 23-28 |

---

## Stack

- Python.
- NumPy for DGP.
- `linearmodels` for IV/GMM.
- `statsmodels` for `UnobservedComponents`.
- Check correlated-innovation support during plan phase; if absent, hand-roll Kalman.
- `numpy.random.Generator`, explicit seeds, one config file (YAML or JSON).

### Project layout

```text
project/
  config/         # calibration parameters, seeds
  theory/         # algebra note, symbolic checks
  dgp/            # data-generating process (structural, generates observables)
  estimators/     # IV (CQST-style), SSM (Planas-Roeger-Rossi), Tornqvist variant
  experiments/    # E_tornqvist, E_taxonomy, E_sign, E_map, E_macro, E_capital
  harness/        # automated tests (null, collinear, convention, exclusion, tornqvist)
  deliverable0/   # overlap check, magnitude estimate (real data)
  figures/
```

Test: harness runs before every experiment batch. Any failure = STOP.

---

## Notebook scaffold

Use a notebook only as a readable execution/reporting layer, not as the source of truth. The source of truth should be the package modules above.

Suggested notebook:

```text
notebooks/00_design_audit.ipynb
```

Sections:

1. **Load config and seeds**
   - print git hash if available
   - print package versions
   - print DGP parameter grid

2. **Deliverable 0a: overlap check**
   - load real-data panel
   - compute exposure and deceleration
   - report Spearman rho
   - display `figures/overlap_scatter.pdf`

3. **Deliverable 0b: magnitude estimate**
   - sweep `gamma`
   - compute contamination
   - show ranking-flip feasibility
   - display `figures/contamination_by_gamma.pdf`

4. **Deliverable 0c: algebra + tiny Monte Carlo**
   - render proposition summary
   - run 2-3 seeded cells
   - show `figures/tiny_mc_confirmation.pdf`

5. **Harness results**
   - null test
   - collinear absorption test
   - convention bias test
   - exclusion failure test
   - Tornqvist reduction test

6. **E_tornqvist gate**
   - compare BGP-share vs. Tornqvist-share residuals
   - report fraction of contamination remaining
   - if Tornqvist removes >80%, stop and re-scope paper

7. **Full grid only after gates pass**
   - E_taxonomy
   - E_sign
   - E_map
   - E_macro
   - E_capital

---

## Out of scope (do not build)

- Capital accumulation dynamics (only variable capital UTILISATION matters at cycle frequency).
- Nominal rigidities, labour-leisure, multi-good GE.
- Unit-root / fractional technology (v2).
- SVAR / long-run restrictions (v2).
- Corrected per-cell technology LEVELS as a deliverable.
- Compendium series-selection rule (separate institutional note).
- Any validation checking smoothness or output-gap correlation.

---

## Open decisions for discuss phase

1. Confirm DELIVERABLE 0 (overlap + magnitude + algebra) is produced first. The macro section is designed only if the overlap holds and magnitude is sufficient.
2. `E_tornqvist` result determines paper scope. If contamination vanishes under Tornqvist, narrow to theoretical taxonomy.
3. SSM implementation: check statsmodels during plan phase. If correlated-UC is not supported, budget time for hand-rolled Kalman filter.
4. Proposition scope: full sign-region proposition vs. stripped-down sketch. Depends on tractability of SSM bias expressions.
5. Margin sign: run both countercyclical and procyclical; defend by external calibration.
6. Bartik: run the first-stage decomposition in the appendix; do not defer to v2.
