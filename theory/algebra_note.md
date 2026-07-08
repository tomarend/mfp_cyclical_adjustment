# Algebra Note — Bias of Cyclical MFP Adjustments Under a Cyclical Price-Cost Margin

**Status.** Source of truth for `theory/equations.py` (executable closed forms) and
`theory/symbolic_checks.py` (sympy verification). Derivations are done **by hand here**;
sympy verifies, never generates (decision D-11). Section 1 (main proposition) was filled
by Plan 02-04, synthesising Lemmas 0–4; Appendices B (IV plim + cases) and C (Tornqvist
survival) were filled by Plan 02-02; Appendix D (SSM pseudo-true bias) was filled by
Plan 02-03. Notation follows CQST — Comin, Quintana, Schmitz & Trigari (2024, JEEA) —
wherever the design doc does (D-12).

**Framing.** CQST adjust the growth-accounting residual for profit *levels* (cost
shares vs revenue shares) and for utilisation (CU-survey IV, their eq. 21), but hold
cost shares **constant at BGP values**. This note derives, in the exact three-input
model the Phase-4 DGP implements (D-02), the residual channel that convention leaves
in place when the price-cost margin varies over the cycle. Throughout, $ \rho $ and
$ \delta $ are sensitivity parameters swept over ranges — they are never inferred
from the panel (Constitution 6).

---

## 1. Main result

This note derives two estimators' bias against the planted technology $ dZ_t $ in the
exact model of §2: the CQST-style IV adjustment (Lemma 2, Appendix B) and the
orthogonal-innovation state-space adjustment (Lemma 4, Appendix D). Both analyse the
identical profit-level-adjusted residual $ y_t $ (eq. B.2), and both report a
per-period bias object with the **same schema** — a **mean (systematic) bias**
$ \mathbb{E}[B^e_t] $ and a **cyclical bias** $ \mathrm{Cov}(B^e_t, C_{u,t}) $,
$ e \in \{IV, SSM\} $ — over the classification vector
$ (\kappa, \gamma, \delta, \rho, \alpha_K) $. `theory.classify()` (Task 2) makes the
proposition below executable.

### Proposition 1 (bias regions)

Stated at the $ \rho = 0 $ baseline (D-07, shifted continuously in $ \rho $ below) and
sign-generally in $ \gamma $ (D-03).

**(a) Same-signed-bias region (collusion) — the mean/cumulation object.** By Lemma 4's
unit-DC-gain identity (eqs. D.5a–D.5b), $ \mathbb{E}[B^{SSM}_t] = \mathbb{E}[B^{IV}_t] $
**exactly**, for every parameter value and independent of the IV sub-variant (eq. B.14:
the mean bias is identical across the free and convention variants). This is not a
carved-out subset of parameter space — it is the entire nontrivial space:

$$ \mathrm{sign}\big(\mathbb{E}[B^{IV}_t]\big) \cdot \mathrm{sign}\big(\mathbb{E}[B^{SSM}_t]\big) \;\in\; \{0, +1\} \quad \text{identically}, \qquad \text{sign} = -\,\mathrm{sign}(\gamma\kappa) \text{ whenever nonzero (eq. B.14).} \tag{1.1} $$

**On the deceleration-relevant object, IV and SSM can never bracket the truth —
agreement here is guaranteed collusion, not corroboration.** This is the note's
headline finding (D-06): the two methods share the identical mean bias by
*construction* of the calibrated SSM (Lemma 4), not by coincidence of parameter values.
Capital intensity $ \alpha_K $ enters through the contamination bracket's weights
$ \alpha_L + \alpha_M = 1 - \alpha_K $ (Lemma 1, §2.3) and scales this shared bias
identically for both estimators, since both consume the same input-growth bracket
$ B_t $; it enters a second time through $ \lambda_U = \alpha_K b_K + \alpha_L b_E $
(Lemma 1), which drives the cyclical bias (below) and the SSM's observation matrix
(eq. D.2b) directly.

**(b) Opposite-signed-bias region (bracketing) — conditional on the realized cycle
phase.** Because (a) rules out bracketing in the unconditional mean, bracketing can
only arise from the **cyclical** loadings
$ \theta_e \equiv \mathrm{Cov}(B^e_t, C_{u,t}) / \mathrm{Var}(C_{u,t}) $, which are
*not* shared: $ \theta_{IV} $ has the closed form (B.15)–(B.16) — a $ \gamma $-independent
level-vs-difference utilisation-mismatch term plus a margin term signed
$ \mathrm{sign}(\gamma\kappa(\phi_\mu - \phi_u)) $ in the free variant, or
$ -\,\mathrm{sign}(\gamma\kappa\bar{B}) $ in the convention variant (§B.6) — while
$ \theta_{SSM} $ is the lag-weighted sum (D.5), with no closed-form sign, evaluated
numerically via the steady-state Kalman gain. Conditioning on a sustained downturn of
cycle-mean $ \bar{C}_{u,W} $ (Corollary 1 below), each estimator's cumulated realized
bias is $ W\big[\mathbb{E}[B^e_t] + \theta_e\, \bar{C}_{u,W}\big] $: whenever
$ \theta_{IV} $ and $ \theta_{SSM} $ differ enough in sign or magnitude relative to
$ |\bar{C}_{u,W}| $ that one crosses zero and the other does not, the two methods
**bracket the truth in that episode** even though their unconditional means never do.
This region carries no invented interior threshold (D-08): `classify()` exposes both
$ \theta $ objects directly (as `bias_iv["cyclical_bias"]`/`bias_ssm["cyclical_bias"]`)
for exactly this conditional check, continuous everywhere.

**(c) MSE-dominance region.** IV dominates on the mean/cumulation object where

$$ \big(\mathbb{E}[B^{IV}_t]\big)^2 \;+\; \frac{\mathrm{AVar}^{IV}}{T} \;<\; \big(\mathbb{E}[B^{SSM}_t]\big)^2, \tag{1.2} $$

with $ \mathrm{AVar}^{IV} = \sigma_\epsilon^2\, \mathbb{E}[z_{t-1}^2] / \mathrm{Cov}(z_{t-1}, dCU_t)^2 $
the textbook just-identified 2SLS asymptotic variance (Hayashi ch. 3 / Wooldridge
ch. 5), assembled from the moment kit and evaluated by `iv_asymptotic_variance`. The
**SSM's own sampling variance is intentionally absent** from (1.2) (D-04) — deferred to
the Phase-6 tiny Monte Carlo, which carries the full-MSE picture. Because (a) forces
$ \mathbb{E}[B^{IV}_t] = \mathbb{E}[B^{SSM}_t] $ exactly, the dominance ratio reduces to

$$ \text{dominance\_ratio} \;=\; 1 \;+\; \frac{\mathrm{AVar}^{IV}/T}{\big(\mathbb{E}[B_t]\big)^2} \;\ge\; 1 \quad \text{whenever the shared mean bias is nonzero:} \tag{1.3} $$

**on this partial (bias-squared-plus-IV-variance-only) metric, IV cannot be shown to
MSE-dominate on the mean object.** Any apparent IV disadvantage here is entirely the
price of its own sampling variance on a bias it shares with SSM — not evidence that the
SSM point estimate is more accurate once *its* variance is priced in.

**Rho perturbation remark.** $ \rho $ enters only $ \theta_{IV} $, additively, through
`iv_plim`'s `rho_perturbation_term` (eqs. B.9–B.10); the mean bias (eq. B.14) and every
SSM object (Appendix D) are $ \rho $-free, since the instrument $ z $ never appears in
the SSM model (eq. D.1). Regions (b)/(c) therefore shift continuously in $ \rho $
(D-07) through $ \theta_{IV} $ alone; region (a) is invariant to $ \rho $. As
throughout, $ \rho $ and $ \delta $ remain swept sensitivity ranges (Constitution 6) —
never estimated from the panel.

### Named estimand cases (Constitution 5)

| Case | Corner ($ \kappa, \delta $) | Name | Dominant mechanism | Harness test |
|---|---|---|---|---|
| (i) | $ \kappa = 0.99 $, $ \delta = 0 $ | collinear / absorbed | free-variant $ \theta_{IV} $'s margin term vanishes as $ \kappa \to 1 $; the mean bias of (a) survives in *both* variants | test 2 |
| (ii) | $ \kappa = 0 $, $ \delta = 0 $ | convention bias | instrument orthogonal to the margin-specific component; residual bias **is** the contamination term exactly (eq. B.12) | test 3 |
| (iii) | $ \kappa = 0.5 $, $ \delta = 0.5 $ | exclusion failure | $ \delta $-proportional excess over the convention bias, transmitted via $ V_\mu $ even at $ \kappa = 0 $ | test 4 |

Each row is a canonical corner of `classify()`'s discrete `case_label` (D-08);
everywhere else the label is `"interior"` and the diagnostics remain continuous — no
invented interior thresholds. Never report cases (ii) or (iii) as "valid exclusion yet
biased" without the case name (Constitution 5; §B.6).

### Corollary 1 (cumulated deceleration)

Under Assumption B (§B.1), the best linear projection of the per-period bias onto the
utilisation cycle is $ \widehat{B^e_t} = \mathbb{E}[B^e_t] + \theta_e\, C_{u,t} $ with
$ \theta_e \equiv \mathrm{Cov}(B^e_t, C_{u,t}) / \mathrm{Var}(C_{u,t}) $. Cumulating over
a downturn window $ W $ (a 2008–12-style episode) with realized cycle mean
$ \bar{C}_{u,W} \equiv W^{-1} \sum_{t \in W} C_{u,t} $ (sustained and negative):

$$ \sum_{t \in W} B^e_t \;\approx\; W \Big[\, \mathbb{E}[B^e_t] \;+\; \theta_e\, \bar{C}_{u,W} \,\Big], \qquad e \in \{IV, SSM\}. \tag{Cor.1.1} $$

By Proposition 1(a), the first term is **identical** across estimators — the shared,
collusive component of the cumulated deceleration bias; the second term is
estimator-specific and is exactly the object Proposition 1(b)'s conditional bracketing
check consumes. **This is the mapping Deliverable 0b (MAGN-01/02) and E_macro read off
directly:** Deliverable 0b's magnitude estimate sweeps $ \gamma $ and multiplies real
KLEMS input-growth differentials by the calibrated bracket to produce the
$ W\, \mathbb{E}[B_t] $ term of (Cor.1.1) numerically over 2008–2012; E_macro's
ranking-flip question is exactly whether this cumulated object, aggregated across a
country-sector panel, is large enough to reorder the cross-country productivity-
slowdown ranking.

**Tornqvist remark.** Lemma 3's survival fraction $ \mathcal{F} $ (eq. C.7) is the
$ E_{\text{tornqvist}} $ scope-gate's early signal: because $ \mathcal{F} \ge 0.6 $
under the structurally-motivated difference-loaded bracket (App. C.5), the mean term of
(Cor.1.1) — the one this corollary and Deliverable 0b depend on — survives Tornqvist
reweighting, so the gate is not tripped (App. C.5, Open Question 4).

---

## 2. Setup, notation, and measurement convention

### 2.1 Notation table

Every symbol used anywhere in this phase. $ d(\cdot) $ denotes the log-difference
$ d X_t \equiv \Delta \log X_t = \log X_t - \log X_{t-1} $; $ \Delta $ is the
first-difference operator.

| Symbol | Meaning | Source / convention |
|---|---|---|
| $ Y_t = Z_t (u_{K,t} K_t)^{\alpha_K} (E_t H_t N_t)^{\alpha_L} M_t^{\alpha_M} $ | production function; $ \alpha_K + \alpha_L + \alpha_M = 1 $ (CRS) | design doc THEORY; exact three-input model (D-02) |
| $ Z_t $ | planted technology (the recovery target); $ dZ_t = \phi_{dz}\, dZ_{t-1} + e_{dz,t} $, $ e_{dz,t} \sim (0, \sigma_{dz}^2) $, independent of the factors. Baseline $ \phi_{dz} = 0 $ (the i.i.d. case) — the AR(1) generalisation exists solely for the $ \rho $ channel (App. B.3) | design doc; App. B |
| $ K_t, H_t, N_t, M_t $ | capital stock, hours per worker, employment, materials — observed | design doc |
| $ u_{K,t} = \bar{u}_K e^{b_K C_{u,t}} $ | capital utilisation — unobserved | exponential loading on $ C_u $ |
| $ E_t = \bar{E} e^{b_E C_{u,t}} $ | worker effort — unobserved | exponential loading on $ C_u $ |
| $ C_{u,t} = \phi_u C_{u,t-1} + e_{u,t} $ | utilisation factor, AR(1), innovation s.d. $ \sigma_u $ | design doc latent factors |
| $ C_{\mu,t} = \phi_\mu C_{\mu,t-1} + e_{\mu,t} $ | margin factor, AR(1), innovation s.d. $ \sigma_\mu $ | design doc latent factors |
| $ \kappa = \mathrm{corr}(e_{u,t}, e_{\mu,t}) $ | factor-innovation correlation — swept, two distinct factors always (Constitution 4) | design doc |
| $ \mu_t = \bar{\mu} + \gamma C_{\mu,t} $ | price-cost margin, $ P_t = (1+\mu_t) MC_t $; $ \gamma $ sign-general (D-03) | design doc |
| $ z_t = \phi_z C_{u,t} + \delta C_{\mu,t} + \rho\, dZ_t + \eta_t $ | instrument; $ \eta_t \sim (0, \sigma_\eta^2) $ noise | design doc |
| $ \rho, \delta $ | instrument-technology and instrument-margin exposures — **sensitivity ranges, swept, never inferred from the panel** | Constitution 6 |
| $ dCU_t = \beta_{CU} C_{u,t} + \nu_t $, $ \nu_t \sim (0, \sigma_\nu^2) $ | CU-survey observable — **adopted convention, see below** | design doc simulation approximation |
| $ \alpha_j $ | true output elasticity of factor $ j \in \{K, L, M\} $ — constant (Cobb-Douglas). In code these are the fields `alpha_K_bar`, `alpha_L_bar`, `alpha_M_bar` (config.yaml naming) | design doc |
| $ \alpha_{j,t} $ | **measured** cost share of factor $ j $ at time $ t $ under the Lemma-0 convention — cyclical | Lemma 0(b) |
| $ \bar{\alpha}_j = \mathbb{E}[\alpha_{j,t}] $ | BGP (time-average) measured share — the researcher's constant weight | design doc; CQST eq. 21 convention |
| $ dX_{K,t} = dK_t $, $ dX_{L,t} = dH_t + dN_t $, $ dX_{M,t} = dM_t $ | observed input growth (utilisation and effort are not in the researcher's input set) | estimation pipeline step 4 |
| $ U_t = (\alpha_K b_K + \alpha_L b_E)\,\Delta C_{u,t} $ | utilisation + effort term in the residual | Lemma 1 |
| $ B_t = \alpha_L (dX_{L,t} - dX_{K,t}) + \alpha_M (dX_{M,t} - dX_{K,t}) $ | input-growth-differential bracket | Lemma 1 |
| $ B_t = \bar{B} + b_{\mathrm{lev}} C_{u,t} + b_{\mathrm{dif}}\, \Delta C_{u,t} + \varepsilon_{B,t} $ | cyclical specification of the bracket: flexible inputs respond to the utilisation cycle, capital is predetermined; $ \varepsilon_{B,t} $ orthogonal to factors and shocks | Appendix B (B.3) |
| $ \pi_t = 1 - TC_t / (P_t Y_t) = \mu_t/(1+\mu_t) $ | profit share (DATA-03 object) | Lemma 0(b), step 6 |

**Adopted $ dCU $ convention (resolves Open Question 1).** The design doc gives two
routes to the CU observable: the growth-rate construction motivated by CQST eq. 18
(CU as a summary statistic of variable-input growth relative to full capacity) and the
simulation approximation $ dCU_t = \beta_{CU} C_{u,t} + \nu_t $ — a noisy *level* of the
utilisation factor. **This note adopts the simulation approximation** because Phase 4
implements exactly that equation, which makes the Phase-4 identity test (DGP moments
$ \equiv $ theory closed forms) exact rather than approximate; CQST eq. 18 is the
economic motivation for treating the survey variable as utilisation information, cited
here at point of use (D-12). All lag-moment algebra in later lemmas therefore treats
$ dCU_t $ as loading on the **level** $ C_{u,t} $.

### 2.2 Lemma 0 (measurement convention)

> **Lemma 0.** Under Cobb-Douglas cost minimisation: (a) shares measured against
> true total cost are constant and $ \mathrm{CONTAMINATION}_t \equiv 0 $ — the
> degenerate case; (b) under the EU KLEMS / national-accounts convention in which
> capital compensation is measured residually as gross operating surplus and the
> denominator is revenue, the measured shares are
> $ \alpha_{L,t} = \alpha_L/(1+\mu_t) $, $ \alpha_{M,t} = \alpha_M/(1+\mu_t) $,
> $ \alpha_{K,t} = 1 - (\alpha_L + \alpha_M)/(1+\mu_t) $ — the capital share absorbs
> the cyclical margin; (c) to first order in $ \gamma $ the share deviations are
> proportional to $ \gamma C_{\mu,t} / (1+\bar{\mu})^2 $.

**Proof of (a) — the degenerate case.** Cost minimisation with the Cobb-Douglas
technology gives factor demands satisfying

$$ w_t L_t = \alpha_L\, TC_t, \qquad p_{M,t} M_t = \alpha_M\, TC_t, \qquad R_t \tilde{K}_t = \alpha_K\, TC_t, \tag{L0.1} $$

where $ \tilde{K}_t = u_{K,t} K_t $ is capital services and $ R_t $ its shadow rental
price. If the researcher could measure every factor payment in (L0.1) — including the
shadow rental — and divide by *true* total cost $ TC_t $, the measured share of every
factor would be $ \alpha_{j,t} = \alpha_j\, TC_t / TC_t = \alpha_j $: **constant**,
for any path of $ \mu_t $. Then $ \bar{\alpha}_j = \alpha_j $ and

$$ \mathrm{CONTAMINATION}_t \;=\; \sum_j (\bar{\alpha}_j - \alpha_{j,t})\, dX_{j,t} \;\equiv\; 0 \qquad \text{(degenerate case).} \tag{L0.2} $$

The contamination channel does not exist under textbook shares. Everything below
rests on the convention in (b), which is what the data actually deliver. $ \square $

**Proof of (b) — the KLEMS/national-accounts convention.** Three steps.

*Step 1 (pricing).* $ P_t = (1+\mu_t) MC_t $ and CRS implies $ MC_t = TC_t / Y_t $,
hence

$$ P_t Y_t = (1+\mu_t)\, TC_t \qquad \Longleftrightarrow \qquad TC_t = \frac{P_t Y_t}{1+\mu_t}. \tag{L0.3} $$

*Step 2 (measurement).* Labour compensation $ w_t L_t $ and materials outlays
$ p_{M,t} M_t $ are observed. Capital compensation is **not** observed as a factor
payment; national accounts and EU KLEMS measure it residually as **gross operating
surplus**,

$$ GOS_t \;=\; P_t Y_t - w_t L_t - p_{M,t} M_t, \tag{L0.4} $$

so measured "total cost" is $ w_t L_t + p_{M,t} M_t + GOS_t = P_t Y_t $ — revenue.
The measured shares are therefore **revenue shares with residually measured capital**.

*Step 3 (the shares).* Combining (L0.1) and (L0.3):

$$ \alpha_{L,t} \;=\; \frac{w_t L_t}{P_t Y_t} \;=\; \frac{\alpha_L\, TC_t}{(1+\mu_t)\, TC_t} \;=\; \frac{\alpha_L}{1+\mu_t}, \qquad \alpha_{M,t} \;=\; \frac{\alpha_M}{1+\mu_t}, \tag{L0.5} $$

$$ \alpha_{K,t} \;=\; \frac{GOS_t}{P_t Y_t} \;=\; 1 - \frac{\alpha_L + \alpha_M}{1+\mu_t} \;=\; \frac{\alpha_K + \mu_t}{1+\mu_t}, \tag{L0.6} $$

where the last equality uses $ \alpha_K = 1 - \alpha_L - \alpha_M $ (CRS). Equation
(L0.6) shows explicitly that gross operating surplus bundles the true capital cost
$ \alpha_K TC_t $ with the profit margin $ \mu_t TC_t $: **the measured capital share
absorbs the cyclical margin**. The three shares sum to one by construction. The
profit share is $ \pi_t = 1 - TC_t/(P_t Y_t) = \mu_t/(1+\mu_t) $ — the DATA-03 object
$ 1 - TC/PY $. CQST's profit-share adjustment (their eq. 21 pipeline; profit shares
from their Table A.13) corrects the *level* of the shares but holds them **constant
at BGP values** — precisely the convention audited here. $ \square $

**Proof of (c) — first order in $ \gamma $.** With $ \mu_t = \bar{\mu} + \gamma C_{\mu,t} $,
differentiate (L0.5) explicitly — this settles the deflation factor by hand:

$$ \frac{\partial \alpha_{L,t}}{\partial \mu_t} \;=\; \frac{\partial}{\partial \mu_t}\!\left[ \alpha_L (1+\mu_t)^{-1} \right] \;=\; -\,\frac{\alpha_L}{(1+\mu_t)^2}, \tag{L0.7} $$

so a first-order Taylor expansion of (L0.5) around $ \mu_t = \bar{\mu} $, with
$ \mu_t - \bar{\mu} = \gamma C_{\mu,t} $, gives

$$ \alpha_{L,t} \;\approx\; \frac{\alpha_L}{1+\bar{\mu}} \;-\; \frac{\alpha_L}{(1+\bar{\mu})^2}\, \gamma\, C_{\mu,t}, \qquad \alpha_{M,t} \;\approx\; \frac{\alpha_M}{1+\bar{\mu}} \;-\; \frac{\alpha_M}{(1+\bar{\mu})^2}\, \gamma\, C_{\mu,t}, \tag{L0.8} $$

and, from (L0.6), $ \partial \alpha_{K,t} / \partial \mu_t = +(\alpha_L+\alpha_M)/(1+\mu_t)^2 $, so

$$ \alpha_{K,t} \;\approx\; \left( 1 - \frac{\alpha_L + \alpha_M}{1+\bar{\mu}} \right) \;+\; \frac{\alpha_L + \alpha_M}{(1+\bar{\mu})^2}\, \gamma\, C_{\mu,t}. \tag{L0.9} $$

Since $ \mathbb{E}[C_{\mu,t}] = 0 $, the BGP shares are the $ \gamma = 0 $ values up to
$ O(\gamma^2) $: $ \bar{\alpha}_L = \alpha_L/(1+\bar{\mu}) $,
$ \bar{\alpha}_M = \alpha_M/(1+\bar{\mu}) $,
$ \bar{\alpha}_K = 1 - (\alpha_L+\alpha_M)/(1+\bar{\mu}) $. $ \square $

**Non-degeneracy.** From (L0.6), $ \partial \alpha_{K,t}/\partial \mu_t = (\alpha_L + \alpha_M)/(1+\mu_t)^2 > 0 $
whenever $ \alpha_K < 1 $ — which holds throughout the calibration range
($ \alpha_K \in [0.09, 0.17] $). The contamination channel exists under convention (b);
`symbolic_checks.check_share_nondegeneracy` asserts this symbolically (guards
against Pitfall 1: silently deriving in the degenerate world of (a)).

### 2.3 Lemma 1 (measured-MFP decomposition)

> **Lemma 1.** In the exact model of §2.1, the researcher's BGP-share residual
> decomposes *exactly* as
> $$ \text{measured\_MFP}_t \;=\; dZ_t \;+\; U_t \;+\; \mathrm{HALL}_t \;-\; \mathrm{CONTAMINATION}_t, \tag{L1.0} $$
> with $ U_t = (\alpha_K b_K + \alpha_L b_E)\,\Delta C_{u,t} $,
> $ \mathrm{HALL}_t = \sum_j (\alpha_j - \alpha_{j,t})\, dX_{j,t} = \frac{\mu_t}{1+\mu_t} B_t $ (exact), and
> $ \mathrm{CONTAMINATION}_t = \sum_j (\bar{\alpha}_j - \alpha_{j,t})\, dX_{j,t} \approx \frac{\gamma C_{\mu,t}}{(1+\bar{\mu})^2} B_t $,
> where $ B_t = \alpha_L (dX_{L,t} - dX_{K,t}) + \alpha_M (dX_{M,t} - dX_{K,t}) $.

**Derivation.** Log-differentiate the production function (exact, no approximation):

$$ dY_t \;=\; dZ_t + \alpha_K \left( d\log u_{K,t} + dK_t \right) + \alpha_L \left( d\log E_t + dH_t + dN_t \right) + \alpha_M\, dM_t. \tag{L1.1} $$

The exponential loadings give $ d\log u_{K,t} = b_K\, \Delta C_{u,t} $ and
$ d\log E_t = b_E\, \Delta C_{u,t} $ exactly. Collecting the unobserved terms into
$ U_t \equiv (\alpha_K b_K + \alpha_L b_E)\, \Delta C_{u,t} $ and writing observed input
growth as $ dX_{j,t} $ (notation table):

$$ dY_t \;=\; dZ_t + U_t + \sum_{j \in \{K,L,M\}} \alpha_j\, dX_{j,t}. \tag{L1.2} $$

The researcher constructs the residual with constant BGP shares over **observed**
inputs (estimation pipeline step 4; CQST eq. 21 convention):

$$ \text{measured\_MFP}_t \;\equiv\; dY_t - \sum_j \bar{\alpha}_j\, dX_{j,t} \;=\; dZ_t + U_t + \sum_j \left( \alpha_j - \bar{\alpha}_j \right) dX_{j,t}, \tag{L1.3} $$

by direct substitution of (L1.2). Split the constant-weight wedge by adding and
subtracting the time- $ t $ measured shares $ \alpha_{j,t} $ of Lemma 0(b):

$$ \sum_j (\alpha_j - \bar{\alpha}_j)\, dX_{j,t} \;=\; \underbrace{\sum_j (\alpha_j - \alpha_{j,t})\, dX_{j,t}}_{\displaystyle \mathrm{HALL}_t} \;-\; \underbrace{\sum_j (\bar{\alpha}_j - \alpha_{j,t})\, dX_{j,t}}_{\displaystyle \mathrm{CONTAMINATION}_t}, \tag{L1.4} $$

which is (L1.0). Both named terms have closed forms:

*The Hall (margin-level) wedge.* From (L0.5)–(L0.6),
$ \alpha_L - \alpha_{L,t} = \alpha_L \mu_t/(1+\mu_t) $,
$ \alpha_M - \alpha_{M,t} = \alpha_M \mu_t/(1+\mu_t) $, and
$ \alpha_K - \alpha_{K,t} = -(\alpha_L + \alpha_M)\, \mu_t/(1+\mu_t) $, hence **exactly**

$$ \mathrm{HALL}_t \;=\; \frac{\mu_t}{1+\mu_t} \left[ \alpha_L (dX_{L,t} - dX_{K,t}) + \alpha_M (dX_{M,t} - dX_{K,t}) \right] \;=\; \frac{\mu_t}{1+\mu_t}\, B_t. \tag{L1.5} $$

This is the classic Hall (1988) markup wedge — present even at $ \gamma = 0 $ — and is
the object CQST's profit-share (level) adjustment targets.

*The contamination term.* Substituting the Lemma 0(c) linearisations (L0.8)–(L0.9)
into the definition $ \mathrm{CONTAMINATION}_t = \sum_j (\bar{\alpha}_j - \alpha_{j,t}) dX_{j,t} $:
$ \bar{\alpha}_L - \alpha_{L,t} = +\alpha_L \gamma C_{\mu,t}/(1+\bar{\mu})^2 $,
$ \bar{\alpha}_M - \alpha_{M,t} = +\alpha_M \gamma C_{\mu,t}/(1+\bar{\mu})^2 $,
$ \bar{\alpha}_K - \alpha_{K,t} = -(\alpha_L+\alpha_M) \gamma C_{\mu,t}/(1+\bar{\mu})^2 $, so

$$ \mathrm{CONTAMINATION}_t \;\approx\; \frac{\gamma\, C_{\mu,t}}{(1+\bar{\mu})^2} \left[ \alpha_L (dX_{L,t} - dX_{K,t}) + \alpha_M (dX_{M,t} - dX_{K,t}) \right] \;=\; \frac{\gamma\, C_{\mu,t}}{(1+\bar{\mu})^2}\, B_t, \tag{L1.6} $$

with $ O(\gamma^2) $ remainder. It is **multiplicative in input-growth differentials**
relative to capital — never an additive shock (Constitution 7) — and capital intensity
enters through the weights $ \alpha_L + \alpha_M = 1 - \alpha_K $ and through the
cyclicality gap between flexible inputs and the predetermined capital stock. $ \square $

> **Box (timing — level vs difference).**
> $ U_t $ loads on the **first difference** $ \Delta C_{u,t} $ (exponential-in-level
> loadings enter growth rates as differences), while $ \mathrm{CONTAMINATION}_t $
> loads on the **level** $ C_{\mu,t} $ times input-growth differentials $ B_t $
> (themselves $ \Delta $-driven). Every moment computation in Appendices A–D must
> respect this asymmetry; mixing the two flips $ \phi $-dependences and can flip
> region signs (the note's most likely silent-error mode).

> **Box (sign bookkeeping — deviation from the design-doc summary line).**
> The design doc's THEORY section defines $ \mathrm{CONTAMINATION}_t = \sum_j (\bar{\alpha}_j - \alpha_{j,t}) dX_{j,t} $
> and writes "measured_MFP $ = dZ + $ utilisation $ + $ CONTAMINATION". Substituting
> the doc's own definitions yields the **minus** sign shown in (L1.0)/(L1.4):
> the BGP-share residual equals the time-varying-share residual *minus*
> $ \mathrm{CONTAMINATION}_t $. This note keeps the doc's *definition* (and hence the
> sign of the closed form (L1.6), which `theory/equations.py` implements verbatim)
> and corrects the sign of the decomposition; `symbolic_checks.check_measured_mfp_decomposition`
> verifies (L1.0) as an exact identity. Only *relative* signs matter for the region
> proposition; what is not optional is internal consistency.

> **Remark (first-order cancellation — flag for Plan 02-02).**
> Expanding (L1.5): $ \frac{\mu_t}{1+\mu_t} = \frac{\bar{\mu}}{1+\bar{\mu}} + \frac{\gamma C_{\mu,t}}{(1+\bar{\mu})^2} + O(\gamma^2) $,
> so $ \mathrm{HALL}_t = \frac{\bar{\mu}}{1+\bar{\mu}} B_t + \mathrm{CONTAMINATION}_t + O(\gamma^2) $ and
> $$ \mathrm{HALL}_t - \mathrm{CONTAMINATION}_t \;=\; \frac{\bar{\mu}}{1+\bar{\mu}}\, B_t \;+\; O(\gamma^2). \tag{L1.7} $$
> The *raw* BGP-share residual therefore carries only the constant-weight bracket at
> first order: the cyclical-margin term is exposed exactly when the researcher's
> pipeline removes the Hall wedge with a *time-varying* profit-share correction (or
> uses time- $ t $ shares, as Tornqvist weighting does, App. C) while holding the
> growth-accounting shares constant. The IV-plim lemma (App. B, Plan 02-02) must
> state explicitly **which adjusted residual** it analyses; the audited CQST pipeline
> adjusts profit levels per period but holds shares at BGP values, leaving
> $ -\mathrm{CONTAMINATION}_t $ in place.

---

## Appendix A. Bivariate AR(1) moment kit

Every later lemma (IV plim, Tornqvist expectation, SSM inputs) consumes the second
moments of the bivariate AR(1) pair. Derived once here, verified once in sympy,
reused everywhere. Setup: for factors $ A, B \in \{C_u, C_\mu\} $,

$$ A_t = \phi_a A_{t-1} + e_{a,t}, \qquad B_t = \phi_b B_{t-1} + e_{b,t}, \qquad \mathrm{corr}(e_{a,t}, e_{b,t}) = \kappa, \tag{A.0} $$

with innovation standard deviations $ \sigma_a, \sigma_b $, $ |\phi_a|, |\phi_b| < 1 $,
innovations serially independent, and the pair jointly covariance-stationary.
Own-factor moments are the special case $ \kappa = 1, \phi_a = \phi_b, \sigma_a = \sigma_b $.

**(A.1) Own variance.** Stationarity of $ A_t = \phi_a A_{t-1} + e_{a,t} $ gives
$ \mathrm{Var}(A) = \phi_a^2 \mathrm{Var}(A) + \sigma_a^2 $, hence

$$ \mathrm{Var}(A) \;=\; \frac{\sigma_a^2}{1 - \phi_a^2}. \tag{A.1} $$

**(A.2) Contemporaneous cross-covariance.** Let $ C_{AB}(0) = \mathrm{Cov}(A_t, B_t) $.
Substituting both transition equations and using stationarity plus serial independence
of innovations: $ C_{AB}(0) = \phi_a \phi_b\, C_{AB}(0) + \kappa \sigma_a \sigma_b $, hence

$$ C_{AB}(0) \;=\; \frac{\kappa\, \sigma_a \sigma_b}{1 - \phi_a \phi_b}. \tag{A.2} $$

**(A.3) Lag- $ h $ cross-covariance.** Define $ C_{AB}(h) \equiv \mathrm{Cov}(A_t, B_{t-h}) $.
For $ h \ge 0 $, iterate the $ A $ transition: $ A_t = \phi_a^h A_{t-h} + \sum_{i=0}^{h-1} \phi_a^i e_{a,t-i} $;
the innovations $ e_{a,t-i} $, $ i < h $, postdate $ B_{t-h} $ and are uncorrelated
with it, so $ C_{AB}(h) = \phi_a^h\, C_{AB}(0) $. Symmetrically, for $ h < 0 $,
$ C_{AB}(h) = \phi_b^{|h|}\, C_{AB}(0) $. Compactly,

$$ C_{AB}(h) \;=\; \phi_a^{\max(h,0)}\; \phi_b^{\max(-h,0)}\; \frac{\kappa\, \sigma_a \sigma_b}{1 - \phi_a \phi_b}, \qquad h \in \mathbb{Z}. \tag{A.3} $$

The recursion $ C_{AB}(h) = \phi_a\, C_{AB}(h-1) $ for $ h \ge 1 $ (and
$ C_{AB}(-h) = \phi_b\, C_{AB}(-(h-1)) $) is the sympy-verified characterisation.
Instrument timing (the pipeline instruments with $ z_{t-1} $) enters later lemmas
exclusively through the explicit lag argument $ h $ — never through implicit
contemporaneous moments (Pitfall 3).

**(A.4) Level–difference covariance.** With $ \Delta B_{t-h} = B_{t-h} - B_{t-h-1} $:

$$ \mathrm{Cov}(A_t, \Delta B_{t-h}) \;=\; C_{AB}(h) - C_{AB}(h+1). \tag{A.4} $$

**(A.5) Difference–difference covariance.** Expanding both differences and reading
each term off (A.3) — note $ \mathrm{Cov}(A_{t-1}, B_{t-h}) = C_{AB}(h-1) $ and
$ \mathrm{Cov}(A_{t-1}, B_{t-h-1}) = C_{AB}(h) $:

$$ \mathrm{Cov}(\Delta A_t, \Delta B_{t-h}) \;=\; 2\, C_{AB}(h) - C_{AB}(h+1) - C_{AB}(h-1). \tag{A.5} $$

*Consistency checks (sympy-verified).* At own-factor parameters, (A.5) with $ h = 0 $
gives $ \mathrm{Var}(\Delta A) = 2 \mathrm{Var}(A)(1 - \phi_a) $ — the textbook AR(1)
difference variance; (A.4) with $ h = 0 $ gives
$ \mathrm{Cov}(A_t, \Delta A_t) = \mathrm{Var}(A)(1 - \phi_a) $.

---

## Appendix B. Lemma 2 — IV plim and cases

### B.1 The audited pipeline, and which residual it adjusts

**Pipeline restated** (estimation-pipeline steps 4–6; CQST eq. 21). The researcher
regresses the growth-accounting residual on the CU-survey observable,

$$ y_t \;=\; a + \beta\, dCU_t + \epsilon_t, \tag{B.1} $$

estimated by 2SLS with $ z_{t-1} $ instrumenting $ dCU_t $ — **one lag**; every
covariance below carries this lag explicitly (Pitfall 3: a dropped lag changes every
$ \kappa $- and $ \rho $-term by a factor of $ \phi $) — and reads off adjusted TFP
growth as $ a + \hat{\epsilon}_t = y_t - \hat{\beta}\, dCU_t $. Here
$ dCU_t = \beta_{CU} C_{u,t} + \nu_t $ (adopted convention, §2.1) and
$ z_t = \phi_z C_{u,t} + \delta C_{\mu,t} + \rho\, dZ_t + \eta_t $. Throughout,
$ \rho $ and $ \delta $ are sensitivity parameters swept over ranges (Constitution 6).

**Which residual (the (L1.7) obligation).** Lemma 1 forces a choice the design doc's
summary line leaves implicit. Lemma 2 analyses the **profit-level-adjusted residual**

$$ y_t \;\equiv\; \text{measured\_MFP}_t - \mathrm{HALL}_t \;=\; dZ_t + U_t - \mathrm{CONTAMINATION}_t, \tag{B.2} $$

exact by (L1.0). This is the audited CQST convention: profit *levels* are adjusted
per period (the Hall wedge $ \mathrm{HALL}_t = \pi_t/(1-\pi_t)\cdot\ldots = \frac{\mu_t}{1+\mu_t} B_t $
is removable because the profit share $ \pi_t $ is measured, DATA-03), while the
growth-accounting shares are held **constant at BGP values** — leaving
$ -\mathrm{CONTAMINATION}_t $ in place. This is the object whose recovery of the
planted $ dZ_t $ the harness measures.

> **Remark (raw-residual variant).** If the pipeline instead regressed the *raw*
> BGP-share residual, (L1.7) gives
> $ \text{measured\_MFP}_t = dZ_t + U_t + \frac{\bar{\mu}}{1+\bar{\mu}} B_t + O(\gamma^2) $:
> the cyclical-margin channel cancels at first order, and the numerator term
> $ -c_\gamma \bar{B}\,\mathrm{Cov}(z_{t-1}, C_{\mu,t}) $ in (B.6) below is replaced
> by the $ \gamma $-independent term $ +\frac{\bar{\mu}}{1+\bar{\mu}}\mathrm{Cov}(z_{t-1}, B_t) $.
> That variant's bias at $ \gamma = 0 $ is the Hall wedge itself — with $ \bar{B} \ne 0 $
> it would fail the harness null test (test 1). The Phase-4/5 pipeline must therefore
> include the profit-level step; harness tests 1–5 all presuppose it.

**Cyclical specification of the bracket.** The input-growth-differential bracket
$ B_t $ is generated by flexible inputs responding to the utilisation cycle while
$ dX_{K,t} = dK_t $ is predetermined:

$$ B_t \;=\; \bar{B} \;+\; b_{\mathrm{lev}}\, C_{u,t} \;+\; b_{\mathrm{dif}}\, \Delta C_{u,t} \;+\; \varepsilon_{B,t}, \tag{B.3} $$

with $ \varepsilon_{B,t} $ orthogonal to the factors and shocks. The difference
loading $ b_{\mathrm{dif}} $ is the structural default (growth rates of level-loaded
inputs are $ \Delta $-objects, exactly as $ U_t $); the level loading
$ b_{\mathrm{lev}} $ captures gradual-adjustment input demand. A direct margin
loading on $ C_{\mu,t} $ is omitted: the margin moves flexible inputs only through
$ \mu_t $, so that loading is itself $ O(\gamma) $ and its contamination contribution
is $ O(\gamma^2) $. Write $ \tilde{B}_t \equiv B_t - \bar{B} $.

**Assumption B (third moments).** Factor innovations $ (e_{u,t}, e_{\mu,t}) $ are
jointly Gaussian (any symmetric distribution with zero third cross-moments suffices),
and $ dZ, \eta, \nu, \varepsilon_B $ are mutually independent and independent of the
factors. Consequently every covariance between a *linear* function of the factors
and the *quadratic* object $ C_{\mu,t} \tilde{B}_t $ is a third central moment and
vanishes. Products of two zero-mean terms retain nonzero *means* — this asymmetry
drives the entire bias structure below.

**Technology persistence (for the $ \rho $ channel only).**

$$ dZ_t \;=\; \phi_{dz}\, dZ_{t-1} + e_{dz,t}, \qquad e_{dz,t} \sim (0, \sigma_{dz}^2), \qquad C_{dz}(1) \equiv \mathrm{Cov}(dZ_t, dZ_{t-1}) = \frac{\phi_{dz}\, \sigma_{dz}^2}{1 - \phi_{dz}^2}. \tag{B.4} $$

The baseline is $ \phi_{dz} = 0 $ (i.i.d. $ dZ $, as in §2.1); the generalisation
exists because — as (B.10) shows — the lag-1 instrument timing makes an i.i.d.
exclusion violation *mechanically inert*.

### B.2 Lemma 2 — the plim

> **Lemma 2 (IV plim — intermediate lemma, D-06).** In the model of §2.1 with the
> adjusted residual (B.2), bracket (B.3), and Assumption B, the just-identified 2SLS
> estimand of (B.1) is
> $$ \mathrm{plim}\,\hat{\beta} \;=\; \frac{\mathrm{Cov}(z_{t-1}, y_t)}{\mathrm{Cov}(z_{t-1}, dCU_t)}, \tag{B.5} $$
> with the closed form (B.8) below, first order in $ \gamma $.

**Numerator, term by term.** Substitute (B.2) and the instrument definition; every
term is a named Appendix-A moment **with its lag subscript** ($ z_{t-1} $ throughout):

- $ \mathrm{Cov}(z_{t-1}, dZ_t) = \rho\, C_{dz}(1) $ — the only surviving technology
  term: $ C_{u,t-1}, C_{\mu,t-1}, \eta_{t-1} \perp dZ_t $, and $ dZ_{t-1} $ covaries
  with $ dZ_t $ through (B.4) alone.
- $ \mathrm{Cov}(z_{t-1}, U_t) = \lambda_U \left[ \phi_z \left( C_{uu}(1) - C_{uu}(0) \right) + \delta \left( C_{u\mu}(1) - C_{u\mu}(0) \right) \right] $
  with $ \lambda_U \equiv \alpha_K b_K + \alpha_L b_E $: the level–difference moments
  (A.4) evaluated at instrument lag, $ \mathrm{Cov}(\Delta C_{u,t}, C_{u,t-1}) = C_{uu}(1) - C_{uu}(0) = -(1-\phi_u) V_u $
  and $ \mathrm{Cov}(\Delta C_{u,t}, C_{\mu,t-1}) = C_{u\mu}(1) - C_{u\mu}(0) = -(1-\phi_u) C_0 $,
  where $ V_u = \sigma_u^2/(1-\phi_u^2) $ (A.1) and $ C_0 = \kappa \sigma_u \sigma_\mu / (1 - \phi_u \phi_\mu) $ (A.2).
- $ \mathrm{Cov}(z_{t-1}, \mathrm{CONTAM}_t) = c_\gamma \bar{B} \left[ \phi_z\, C_{\mu u}(1) + \delta\, C_{\mu\mu}(1) \right] = c_\gamma \bar{B}\, \phi_\mu \left( \phi_z C_0 + \delta V_\mu \right) $
  with $ c_\gamma \equiv \gamma/(1+\bar{\mu})^2 $: by Assumption B only the linear
  part $ c_\gamma \bar{B} C_{\mu,t} $ of $ \mathrm{CONTAM}_t = c_\gamma C_{\mu,t} B_t $
  covaries with the (linear) instrument; here $ C_{\mu u}(1) = \mathrm{Cov}(C_{\mu,t}, C_{u,t-1}) = \phi_\mu C_0 $
  and $ C_{\mu\mu}(1) = \phi_\mu V_\mu $, $ V_\mu = \sigma_\mu^2/(1-\phi_\mu^2) $.

Collecting:

$$ \mathrm{Cov}(z_{t-1}, y_t) \;=\; -\lambda_U (1-\phi_u) \left( \phi_z V_u + \delta C_0 \right) \;-\; c_\gamma \bar{B}\, \phi_\mu \left( \phi_z C_0 + \delta V_\mu \right) \;+\; \rho\, C_{dz}(1). \tag{B.6} $$

**Denominator.** $ dCU_t = \beta_{CU} C_{u,t} + \nu_t $ and $ \nu \perp z $:

$$ \mathrm{Cov}(z_{t-1}, dCU_t) \;=\; \beta_{CU} \left[ \phi_z\, C_{uu}(1) + \delta\, C_{u\mu}(1) \right] \;=\; \beta_{CU}\, \phi_u \left( \phi_z V_u + \delta C_0 \right) \;\equiv\; D. \tag{B.7} $$

Note $ D $ is free of $ \rho $ and $ \gamma $: the technology and margin terms of the
instrument are orthogonal to $ C_{u,t} $ conditional on the listed moments.

**Closed form.** Dividing (B.6) by (B.7), in
$ (\phi_u, \phi_\mu, \kappa, \gamma, \delta, \phi_z, \beta_{CU}, \sigma_u, \sigma_\mu, \sigma_{dz}) $:

$$ \mathrm{plim}\,\hat{\beta}_{\mathrm{free}} \;=\; \frac{ -\lambda_U (1-\phi_u) \left( \phi_z V_u + \delta C_0 \right) \;-\; c_\gamma \bar{B}\, \phi_\mu \left( \phi_z C_0 + \delta V_\mu \right) \;+\; \rho\, C_{dz}(1) }{ \beta_{CU}\, \phi_u \left( \phi_z V_u + \delta C_0 \right) }. \tag{B.8} $$

> **Remark (sign of the utilisation term).** The first numerator term is negative:
> under the adopted level convention for $ dCU $, the lag-1 instrument identifies
> $ \beta $ off the *predictable* part of the cycle, and a high $ C_{u,t-1} $ predicts
> a utilisation *decline* $ \mathbb{E}[\Delta C_{u,t} \mid C_{u,t-1}] = -(1-\phi_u) C_{u,t-1} $.
> The free coefficient is therefore not the utilisation loading itself — it is
> whatever slope best removes the instrument-predictable cyclical component. All
> case statements below are made on the *bias of adjusted TFP growth*, never on
> $ \hat{\beta} $ itself.

### B.3 The $ \rho $ decomposition (D-07)

Because $ z $ is linear in its components, the exclusion-violation contribution
isolates additively in the numerator: writing (B.6) as
$ \mathrm{Cov}(z_{t-1}, y_t) = \mathrm{Cov}(z_{t-1}, y_t)\big|_{\rho=0} + \rho\, \mathrm{Cov}(dZ_{t-1}, y_t) $
and using $ \mathrm{Cov}(dZ_{t-1}, y_t) = \mathrm{Cov}(dZ_{t-1}, dZ_t) = C_{dz}(1) $,

$$ \mathrm{plim}\,\hat{\beta}(\rho) \;=\; \mathrm{plim}\,\hat{\beta}(0) \;+\; \rho \cdot \frac{\mathrm{Cov}(dZ_{t-1},\, y_t)}{\mathrm{Cov}(z_{t-1},\, dCU_t)} \;=\; \mathrm{plim}\,\hat{\beta}(0) \;+\; \frac{\rho\, C_{dz}(1)}{D}. \tag{B.9} $$

$$ \text{Perturbation term:} \qquad \frac{\rho\, C_{dz}(1)}{D} \;=\; \frac{\rho\, \phi_{dz}\, \sigma_{dz}^2 / (1 - \phi_{dz}^2)}{\beta_{CU}\, \phi_u \left( \phi_z V_u + \delta C_0 \right)}. \tag{B.10} $$

All case statements and sign regions below are made at $ \rho = 0 $; (B.10) shifts
them continuously in $ \rho $ (D-07).

> **Remark (lag-1 timing neutralises an i.i.d. exclusion violation).** At the
> baseline $ \phi_{dz} = 0 $, $ C_{dz}(1) = 0 $ and the perturbation term vanishes
> *identically*: $ z_{t-1} $ contains $ dZ_{t-1} $, the regressand contains $ dZ_t $,
> and i.i.d. technology growth makes them orthogonal. The $ \rho $ channel is live
> only through persistent technology growth, entering in the product
> $ \rho\, \phi_{dz} $ — an instance of Pitfall 3's warning that instrument timing
> multiplies every $ \rho $-term by a persistence factor. Contemporaneous
> instrumentation ($ z_t $) would instead contribute $ \rho\, \sigma_{dz}^2 / (1-\phi_{dz}^2) $.

### B.4 Sub-variants: free-coefficient and convention (EST-01)

**Free-coefficient variant.** $ \hat{\beta} $ estimated by 2SLS; plim (B.8).

**Convention variant.** The researcher fixes the coefficient at the true utilisation
loading implied by the survey convention,

$$ \beta_{\mathrm{conv}} \;=\; \frac{\alpha_K b_K + \alpha_L b_E}{\beta_{CU}} \;=\; \frac{\lambda_U}{\beta_{CU}}, \tag{B.11} $$

and removes the utilisation *component* with the survey's first difference —
$ \beta_{\mathrm{conv}}\, \Delta dCU_t = \lambda_U\, \Delta C_{u,t} + \beta_{\mathrm{conv}}\, \Delta \nu_t = U_t + \beta_{\mathrm{conv}} \Delta\nu_t $
(under the level convention for $ dCU $, the utilisation component of TFP *growth*
is the $ \Delta $-object). The convention-adjusted residual is then exactly

$$ y_t - \beta_{\mathrm{conv}}\, \Delta dCU_t \;=\; dZ_t \;-\; \mathrm{CONTAMINATION}_t \;-\; \beta_{\mathrm{conv}}\, \Delta \nu_t : \tag{B.12} $$

**its residual bias is pure contamination** (plus mean-zero, acyclical survey noise).
The free variant, by contrast, removes whatever the instrument can predict — including
part of the margin term when the instrument sees it. HARN-02 asserts the *difference*
between the two variants.

### B.5 Headline object (D-06): per-period adjusted-TFP-growth bias

Define the per-period bias of adjusted TFP growth relative to the planted truth
(the D-06 headline object — the plan's $ B_t $, written $ B^{IV}_t $ here to avoid
collision with the bracket $ B_t $ of §2.1):

$$ B^{IV}_t \;\equiv\; y_t - \hat{\beta}\, dCU_t - dZ_t \;=\; U_t - \mathrm{CONTAM}_t - \hat{\beta} \left( \beta_{CU} C_{u,t} + \nu_t \right), \tag{B.13} $$

evaluated at $ \hat{\beta} = \mathrm{plim}\,\hat{\beta} $ (free variant), and
$ B^{\mathrm{conv}}_t = -\mathrm{CONTAM}_t - \beta_{\mathrm{conv}} \Delta\nu_t $
(convention variant, from (B.12)).

**(a) Mean bias.** $ \mathbb{E}[C_{u,t}] = \mathbb{E}[\Delta C_{u,t}] = \mathbb{E}[\nu_t] = 0 $,
so only the contamination term survives — and within it only the product of the two
zero-mean *cyclical* components (Assumption B):

$$ \mathbb{E}\left[ B^{IV}_t \right] \;=\; \mathbb{E}\left[ B^{\mathrm{conv}}_t \right] \;=\; -\, \mathbb{E}[\mathrm{CONTAM}_t] \;=\; -\, c_\gamma \left[ b_{\mathrm{lev}}\, C_{\mu u}(0) + b_{\mathrm{dif}} \left( C_{\mu u}(0) - C_{\mu u}(1) \right) \right] \;=\; -\, c_\gamma\, C_0 \left[ b_{\mathrm{lev}} + b_{\mathrm{dif}} (1 - \phi_\mu) \right]. \tag{B.14} $$

The moments that survive are the *level–level* and *level–difference* cross-moments
of the margin factor with the bracket's cyclical loadings; the mean-bracket term
$ \bar{B}\, \mathbb{E}[C_{\mu,t}] $ drops. The sign is
$ -\,\mathrm{sign}(\gamma\kappa) $ for positive bracket loadings — identical across
both sub-variants and, being a mean, invisible to any regression-based utilisation
adjustment. This is the object whose cumulation over a downturn window drives the
deceleration corollary (Plan 02-04).

**(b) Systematic cyclical bias.** The covariance with the utilisation cycle — the
component the cumulation corollary conditions on. By Assumption B the quadratic part
of $ \mathrm{CONTAM}_t $ drops from all covariances with linear objects, leaving the
$ c_\gamma \bar{B} C_{\mu,t} $ component:

$$ \mathrm{Cov}\left( B^{IV}_t, C_{u,t} \right) \;=\; \lambda_U (1 - \phi_u) V_u \;-\; c_\gamma \bar{B}\, C_0 \;-\; \mathrm{plim}\,\hat{\beta}_{\mathrm{free}} \cdot \beta_{CU} V_u \;=\; \frac{\lambda_U \sigma_u^2}{\phi_u} \;+\; c_\gamma \bar{B}\, C_0\, \frac{\phi_\mu - \phi_u}{\phi_u} \;-\; \frac{\rho\, C_{dz}(1)}{\phi_u \left( \phi_z V_u + \delta C_0 \right)} V_u \Bigg|_{\delta = 0}, \tag{B.15} $$

where the second equality substitutes (B.8) at $ \delta = 0 $ and uses
$ (1-\phi_u^2) V_u = \sigma_u^2 $. The first term is the $ \gamma $-independent
level-vs-difference utilisation mismatch (present at $ \gamma = 0 $; the harness null
test calibrates it away in the mean, not the covariance); the second is the margin
term — note it vanishes at $ \phi_\mu = \phi_u $ and flips sign with
$ \mathrm{sign}(\gamma \kappa (\phi_\mu - \phi_u)) $. For the convention variant,

$$ \mathrm{Cov}\left( B^{\mathrm{conv}}_t, C_{u,t} \right) \;=\; -\, c_\gamma \bar{B}\, C_0 \;=\; -\, \frac{\gamma \bar{B}}{(1+\bar{\mu})^2} \cdot \frac{\kappa\, \sigma_u \sigma_\mu}{1 - \phi_u \phi_\mu}, \tag{B.16} $$

with sign $ -\,\mathrm{sign}(\gamma\kappa\bar{B}) $ — the full margin loading is
retained. **Duality of the two bias components:** the *mean* bias (B.14) is driven by
the bracket's cyclical loadings ($ b_{\mathrm{lev}}, b_{\mathrm{dif}} $) and not by
$ \bar{B} $; the *cyclical* bias (B.15)–(B.16) is driven by $ \bar{B} $ and not by
the cyclical loadings.

### B.6 The three estimand cases (Constitution 5)

Each case is stated at $ \rho = 0 $ (the (B.10) term shifts it continuously), is
sign-general in $ \gamma $ (D-03), and is traceable to a harness corner. The
case-discriminating projection is the margin-factor covariance of the free-variant
bias at $ \delta = 0 $:

$$ \mathrm{Cov}\left( B^{IV}_t, C_{\mu,t} \right)\Big|_{\text{margin part}, \delta=0} \;=\; -\, c_\gamma \bar{B} \left( V_\mu - \frac{\phi_\mu\, C_0^2}{\phi_u\, V_u} \right), \qquad \text{which at } \phi_\mu = \phi_u \text{ equals } -\, c_\gamma \bar{B}\, V_\mu (1 - \kappa^2). \tag{B.17} $$

**Case (i) — collinear / absorbed ($ \kappa \to 1 $; harness corner $ \kappa = 0.99 $).**
This is estimand case (i). At $ \kappa \to 1 $ with $ \phi_\mu = \phi_u $ the margin
factor is collinear with the utilisation factor ($ C_{\mu,t} = (\sigma_\mu/\sigma_u) C_{u,t} $
path by path), and the free coefficient absorbs the margin loading: the margin part
of (B.15) vanishes ($ \phi_\mu = \phi_u $), and the residual margin projection (B.17)
vanishes as $ 1 - \kappa^2 \to 0 $ — technology's *systematic* component is recovered,
but for the wrong reason: the margin term has been relabelled as utilisation. The
convention variant retains the full $ \gamma $-proportional loading (B.16). The mean
bias (B.14) — here $ -c_\gamma (\sigma_\mu/\sigma_u) V_u [b_{\mathrm{lev}} + b_{\mathrm{dif}}(1-\phi_\mu)] $ —
survives in **both** variants: absorption removes the systematic cyclical component
only. HARN-02 asserts the free-vs-convention difference
$ c_\gamma \bar{B} C_0\, \phi_\mu / \phi_u $ in the cyclical bias.

**Case (ii) — convention bias ($ \kappa < 1 $, $ \delta = 0 $; harness corner $ \kappa = 0 $).**
This is estimand case (ii). At $ \kappa = 0 $ the instrument is orthogonal to the
margin-specific component ($ C_0 = 0 $): $ \hat{\beta} $ cleans only utilisation —
the margin terms of (B.8) vanish — and the per-period residual bias **is** the
contamination term, $ B^{\mathrm{conv}}_t = -\mathrm{CONTAM}_t - \beta_{\mathrm{conv}}\Delta\nu_t $
exactly, matching harness test 3's assertion ("IV bias equals the contamination
term: margin loading times input growth differential"). The margin stays in the
residual: (B.17) equals $ -c_\gamma \bar{B} V_\mu \ne 0 $ while the mean and
$ C_u $-cyclical biases vanish with $ C_0 $ — margin-driven episodes are
misread as technology episodes even though the unconditional mean bias is zero.

**Case (iii) — exclusion failure ($ \delta \ne 0 $; harness corner $ \delta = 0.5 $, $ \kappa = 0.5 $).**
This is estimand case (iii). A direct instrument–margin exposure adds
$ -c_\gamma \bar{B}\, \phi_\mu\, \delta V_\mu $ to the numerator (B.6) and
$ \beta_{CU} \phi_u \delta C_0 $ to the denominator (B.7): the instrument now
transmits the margin *directly* — through $ V_\mu $, surviving even $ \kappa = 0 $ —
rather than through factor correlation. The free-variant bias acquires a
$ \delta $-proportional term beyond the case-(ii) convention bias (harness test 4:
"IV bias exceeds convention bias"), with the excess signed by
$ \mathrm{sign}(\gamma \delta \bar{B}) $. The convention variant is unaffected by
$ \delta $ (fixed coefficient) — the gap between variants is itself a
$ \delta $-diagnostic.

> **Harness cross-check (design-doc tests 1–4).** Test 1 (null: $ \gamma=0, \rho=0, \delta=0 $):
> every bias term above is proportional to $ \gamma $ or $ \rho $ — mean bias zero ✓.
> Test 2 ($ \kappa=0.99 $): free absorbs, convention retains — Case (i) ✓. Test 3
> ($ \kappa=0 $): residual bias $ = $ contamination term — Case (ii) ✓. Test 4
> ($ \kappa=0.5, \delta=0.5 $): free bias exceeds convention bias by the
> $ \delta $-term — Case (iii) ✓. Never report (ii) or (iii) as "valid exclusion yet
> biased" without the case name (Constitution 5).

---

## Appendix C. Lemma 3 — Tornqvist survival

### C.1 Setup: the Tornqvist convention

In the Tornqvist variant (design-doc Step 3′; CQST App. C.1 is the empirical
benchmark, D-12), the researcher replaces the constant BGP shares with two-year
moving averages of the **measured** (Lemma-0) shares. Writing
$ s_{j,t} \equiv \alpha_{j,t} $ for the measured shares,

$$ \alpha^T_{j,t} \;=\; (s_{j,t} + s_{j,t-1})/2, \qquad \text{measured\_MFP}^T_t \;=\; dY_t - \sum_j \alpha^T_{j,t}\, dX_{j,t}. \tag{C.1} $$

The timing is the exact Tornqvist convention: the weight averages the shares at
$ t $ and $ t-1 $, applied to the growth $ dX_{j,t} $ from $ t-1 $ to $ t $.

### C.2 The weight gaps

From Lemma 0(c), the measured flexible-input shares are linear in the margin factor,
$ s_{j,t} = \bar{\alpha}_j - a_j \gamma\, C_{\mu,t} + O(\gamma^2) $ with
$ a_j \equiv \alpha_j/(1+\bar{\mu})^2 $ for $ j \in \{L, M\} $ (eq. (L0.8)), and
$ s_{K,t} = \bar{\alpha}_K + (a_L + a_M) \gamma\, C_{\mu,t} + O(\gamma^2) $ (eq. (L0.9)).
Averaging (C.1) and subtracting, for flexible $ j $:

$$ \alpha^T_{j,t} - s_{j,t} \;=\; \frac{s_{j,t-1} - s_{j,t}}{2} \;=\; +\, a_j\, \gamma\, \frac{C_{\mu,t} - C_{\mu,t-1}}{2} \;=\; +\, a_j\, \gamma\, \Delta C_{\mu,t}/2, \tag{C.2} $$

and $ \alpha^T_{K,t} - s_{K,t} = -\,(a_L + a_M)\, \gamma\, \Delta C_{\mu,t}/2 $.
**Sign check (this is where sign errors live):** when the margin is rising
($ \Delta C_{\mu,t} > 0 $), the time-$ t $ flexible share sits *below* the two-year
average ($ s_{j,t} < s_{j,t-1} $), so the Tornqvist weight lies *above* $ s_{j,t} $ —
the gap is positive, as (C.2) states. The contamination-relevant gap against the BGP
convention is likewise explicit:

$$ \bar{\alpha}_j - \alpha^T_{j,t} \;=\; +\, a_j\, \gamma\, \frac{C_{\mu,t} + C_{\mu,t-1}}{2} \qquad (j \in \{L, M\}), \tag{C.3} $$

i.e. the Tornqvist convention replaces the BGP gap's margin *level* $ C_{\mu,t} $
(Lemma 1) by the two-period *average* — while the gap against the true time-$ t $
share (C.2) carries the half-*difference*.

### C.3 Tornqvist contamination

Exactly as in (L1.3)–(L1.4) with $ \bar{\alpha}_j $ replaced by $ \alpha^T_{j,t} $:

$$ \text{measured\_MFP}^T_t \;=\; dZ_t + U_t + \mathrm{HALL}_t - \mathrm{CONTAM}^T_t, \qquad \mathrm{CONTAM}^T_t \;\equiv\; \sum_j \left( \alpha^T_{j,t} - \alpha_{j,t} \right) dX_{j,t}. \tag{C.4} $$

Substituting (C.2):

$$ \mathrm{CONTAM}^T_t \;=\; \frac{\gamma\, \Delta C_{\mu,t}/2}{(1+\bar{\mu})^2} \left[ \alpha_L (dX_{L,t} - dX_{K,t}) + \alpha_M (dX_{M,t} - dX_{K,t}) \right] + O(\gamma^2) \;=\; c_\gamma\, \frac{\Delta C_{\mu,t}}{2}\, B_t + O(\gamma^2) : \tag{C.5} $$

the **same input-growth bracket** as Lemma 1's (L1.6), with the margin *level*
$ C_{\mu,t} $ replaced by the half-difference $ \Delta C_{\mu,t}/2 $. The
profit-level-adjusted Tornqvist residual is $ y^T_t = dZ_t + U_t - \mathrm{CONTAM}^T_t $,
so every Appendix-B bias formula applies with this one replacement.

### C.4 Lemma 3 — the survival fraction

> **Lemma 3 (Tornqvist survival).** Under the bracket specification (B.3) and
> Assumption B, the expected Tornqvist contamination is
> $$ \mathbb{E}\left[ \mathrm{CONTAM}^T_t \right] \;=\; \frac{c_\gamma}{2} \left[ b_{\mathrm{lev}} \left( C_{u\mu}(0) - C_{u\mu}(1) \right) + b_{\mathrm{dif}} \left( 2 C_{u\mu}(0) - C_{u\mu}(1) - C_{u\mu}(-1) \right) \right] \;=\; \frac{c_\gamma C_0}{2} \left[ b_{\mathrm{lev}} (1 - \phi_u) + b_{\mathrm{dif}} (2 - \phi_u - \phi_\mu) \right], \tag{C.6} $$
> and the survival fraction relative to the BGP-share contamination (B.14) is
> $$ \mathcal{F} \;\equiv\; \frac{\mathbb{E}\left[ \mathrm{CONTAM}^T_t \right]}{\mathbb{E}\left[ \mathrm{CONTAM}_t \right]} \;=\; \frac{b_{\mathrm{lev}} (1 - \phi_u) + b_{\mathrm{dif}} (2 - \phi_u - \phi_\mu)}{2 \left[ b_{\mathrm{lev}} + b_{\mathrm{dif}} (1 - \phi_\mu) \right]}. \tag{C.7} $$

*Derivation of (C.6).* $ \mathbb{E}[\mathrm{CONTAM}^T_t] = (c_\gamma/2)\, \mathbb{E}[\Delta C_{\mu,t} B_t] $;
the $ \bar{B} $ term drops ($ \mathbb{E}[\Delta C_{\mu,t}] = 0 $) and
$ \varepsilon_B \perp C_\mu $, leaving the level–difference moment (A.4) at $ h = 0 $,
$ \mathrm{Cov}(C_{u,t}, \Delta C_{\mu,t}) = C_{u\mu}(0) - C_{u\mu}(1) = C_0 (1 - \phi_u) $,
and the difference–difference moment (A.5) at $ h = 0 $,
$ \mathrm{Cov}(\Delta C_{u,t}, \Delta C_{\mu,t}) = 2 C_{u\mu}(0) - C_{u\mu}(1) - C_{u\mu}(-1) = C_0 (2 - \phi_u - \phi_\mu) $. $ \square $

**Projection weight — stated choice.** (C.7) is the ratio at projection weight
$ w_t = 1 $: the ratio of *mean* (hence, cumulated) contamination — the
deceleration-relevant object, and **the ratio HARN-05 measures** (as the ratio of
time-averaged contamination in the simulated panel at the calibrated interior point
$ \kappa = 0.5 $, defaults of Appendix E). The alternative cycle-projection ratios
are derived in (C.8) below; at the $ \kappa = 0 $ corner of harness test 3 both means
in (C.7) vanish and the margin-projection ratio in (C.8) is the measurable object —
HARN-05 must therefore run at interior $ \kappa $, or assert (C.8) instead.

**$ \gamma $ and $ \kappa $ cancellation.** Both expectations are first-order
proportional to $ c_\gamma \propto \gamma $ and to $ C_0 \propto \kappa $, so
**$ \gamma $ cancels** to first order and so does $ \kappa $: as a function of
$ (\phi_u, \phi_\mu, \kappa) $, the fraction $ \mathcal{F} $ is flat in $ \kappa $
under the maintained bracket specification (B.3) — $ \kappa $ scales how much
contamination there is, not how much of it Tornqvist weighting removes. (A direct
margin loading in the bracket would re-introduce $ \kappa $; it is $ O(\gamma) $,
§B.1.) The `equations.py` export accepts $ \gamma $ and $ \kappa $ per the D-14
wording even though both cancel; the cancellation is itself sympy-verified.

**Cycle-projection ratios.** For $ w_t \in \{ C_{u,t}, C_{\mu,t} \} $, only the
$ \bar{B} $ component survives (Assumption B), and the kit gives

$$ \frac{\mathrm{Cov}(\mathrm{CONTAM}^T_t, C_{u,t})}{\mathrm{Cov}(\mathrm{CONTAM}_t, C_{u,t})} = \frac{1 - \phi_u}{2}, \qquad \frac{\mathrm{Cov}(\mathrm{CONTAM}^T_t, C_{\mu,t})}{\mathrm{Cov}(\mathrm{CONTAM}_t, C_{\mu,t})} = \frac{1 - \phi_\mu}{2}. \tag{C.8} $$

### C.5 The curve over the calibrated persistence range, and the scope-gate reading

(C.7) as a curve over $ \phi \in [0.5, 0.9] $ (calibration table range), not a scalar.
Pure difference loading ($ b_{\mathrm{lev}} = 0 $, the structural default):
$ \mathcal{F} = (2 - \phi_u - \phi_\mu) / (2 (1 - \phi_\mu)) $:

| $ \mathcal{F} $, $ b_{\mathrm{lev}} = 0 $ | $ \phi_\mu = 0.5 $ | $ \phi_\mu = 0.7 $ | $ \phi_\mu = 0.9 $ |
|---|---|---|---|
| $ \phi_u = 0.5 $ | 1.00 | 1.33 | 3.00 |
| $ \phi_u = 0.7 $ | 0.80 | 1.00 | 2.00 |
| $ \phi_u = 0.9 $ | 0.60 | 0.67 | 1.00 |

| $ \mathcal{F} $, mixed $ b_{\mathrm{lev}} = 0.2, b_{\mathrm{dif}} = 0.5 $ | $ \phi_\mu = 0.5 $ | $ \phi_\mu = 0.7 $ | $ \phi_\mu = 0.9 $ |
|---|---|---|---|
| $ \phi_u = 0.5 $ | 0.67 | 0.71 | 0.80 |
| $ \phi_u = 0.7 $ | 0.51 | 0.51 | 0.52 |
| $ \phi_u = 0.9 $ | 0.36 | 0.31 | 0.24 |

**Scope-gate reading (Open Question 4 — the phase's headline risk output).** The
E_tornqvist gate asks whether Tornqvist weighting removes more than 80% of the
contamination ($ \mathcal{F} < 0.2 $), in which case v1 narrows to the theoretical
taxonomy. The answer is **object- and composition-dependent, and the algebra says
exactly how**:

1. *The deceleration-relevant (mean/cumulated) object survives.* Under the
   structurally motivated difference-dominant bracket, $ \mathcal{F} \ge 0.6 $
   everywhere on the calibrated range, $ = 1 $ at $ \phi_u = \phi_\mu $, and $ > 1 $
   when $ \phi_\mu > \phi_u $: the BGP-share expectation is *itself* a
   level-times-difference moment, already small in the same way the Tornqvist one is —
   replacing the level by the half-difference does not shrink again what was
   difference-loaded to begin with. The $ > $ 80%-reduction trigger is **not** hit
   anywhere on the grid, including the mixed-loading case (minimum 0.24).
2. *The per-period cyclical signature is heavily damped.* The cycle-projection ratios
   (C.8) are $ (1-\phi)/2 \in [0.05, 0.25] $ over the calibrated range — a 75–95%
   reduction. This reconciles the naive $ \text{level} \to \Delta/2 $ intuition with finding 1.
3. *The trigger condition is observable.* $ \mathcal{F} < 0.2 $ for the mean object
   requires a near-pure level-loaded bracket ($ b_{\mathrm{dif}} \to 0 $, where
   $ \mathcal{F} \to (1-\phi_u)/2 $). The composition $ b_{\mathrm{lev}}/b_{\mathrm{dif}} $
   is an observable panel moment (project input-growth differentials on the level and
   the change of CU), so the gate becomes an empirical check in Phase 3 data rather
   than a free parameter.

**Reconciliation with CQST App. C.1.** CQST report that Tornqvist weights barely
change their adjusted series — consistent with finding 1 ($ \mathcal{F} \approx 1 $
for the mean object under difference-dominant loading), while finding 2 explains why
the change they do see is concentrated in cyclical wiggles rather than trend levels.
Their result is therefore **not** evidence against the contamination channel: the
component that survives Tornqvist weighting is precisely the cumulated component that
drives slowdown rankings. This lemma is the early signal the Constitution asks for;
the number is confirmed by HARN-05 in Phase 5 and consumed by the ZC-02 scope
decision in Phase 6.

---

## Appendix D. Lemma 4 — SSM pseudo-true bias

### D.1 The misspecified model, and which residual it observes

The SSM observes the **same** profit-level-adjusted residual Lemma 2 analyses (App. B,
(L1.7) obligation) — $ y_t = [\, y^{(1)}_t,\; y^{(2)}_t \,]' $ with
$ y^{(1)}_t = \text{measured\_MFP}_t - \mathrm{HALL}_t = dZ_t + U_t - \mathrm{CONTAM}_t $
(eq. B.2) and $ y^{(2)}_t = dCU_t = \beta_{CU} C_{u,t} + \nu_t $ (adopted convention,
§2.1) — so the two estimators' bias objects are computed on one common observable and
are comparable term for term (D-06 comparability).

The misspecified bivariate UC model (design doc §215–246; **no margin state**,
$ \mathrm{cov}(\zeta_t,\xi_t) = 0 $, the benchmark restriction the DGP violates) has
state $ x_t = [\tau_t,\, c_t,\, c_{t-1}]' $, observation and transition equations

$$ y_t \;=\; H x_t \;+\; \begin{pmatrix} \epsilon_t \\ \nu_t \end{pmatrix}, \qquad x_t \;=\; F x_{t-1} \;+\; \begin{pmatrix} \zeta_t \\ \xi_t \\ 0 \end{pmatrix}, \tag{D.1} $$

$$ F \;=\; \begin{pmatrix} 1 & 0 & 0 \\ 0 & \phi_1 & \phi_2 \\ 0 & 1 & 0 \end{pmatrix}, \qquad H \;=\; \begin{pmatrix} 1 & h_c & h_{c^-} \\ 0 & \lambda & 0 \end{pmatrix}, \qquad Q \;=\; \begin{pmatrix} \sigma_\zeta^2 & 0 & 0 \\ 0 & \sigma_\xi^2 & 0 \\ 0 & 0 & 0 \end{pmatrix}, \qquad R \;=\; \begin{pmatrix} \sigma_\epsilon^2 & 0 \\ 0 & \sigma_\nu^2 \end{pmatrix}. \tag{D.1'} $$

$ \tau_t $ is a random-walk **trend-growth** state (not a trend *level*): because
$ y^{(1)}_t $ is already the growth-accounting residual (a growth rate), the design
doc's observation equation $ \text{measured\_MFP}_t = \tau_t + c_t + \epsilon_t $ fixes
$ \tau_t $'s units to match $ dZ_t $'s directly — the level/difference bookkeeping this
appendix must resolve (Open Question 3; boxed in D.4). $ c_t $ follows a companion-form
AR(2), $ (\phi_1,\phi_2, h_c, h_{c^-}) $ fixed by the calibration mapping (D.2).

> **Box (generalising the design doc's schematic $ H $).** The design doc writes the
> observation loading on $ c_t $ generically as "$ \tau_t + c_t $" ($ h_c=1 $,
> $ h_{c^-}=0 $). This appendix instead sets $ h_c = \lambda_U $,
> $ h_{c^-} = -\lambda_U $ (D.2) so that the *observation* row exactly reproduces
> $ U_t $'s **difference** loading on $ C_{u,t} $ (Lemma 1's timing box, §2.3) using the
> companion-form lag $ c_{t-1} $ the model already carries — rather than forcing $ c_t $
> to enter as a *level* where the truth is a *difference* (Pitfall 2). This is a
> calibration refinement of the design doc's schematic $ H $, not a change to the
> model class (still a plain bivariate UC model with a 3-state companion-form cycle,
> no margin state); it is the choice that makes the calibration mapping (D.2) below
> exact rather than an ARMA-to-AR(2) approximation.

### D.2 Pseudo-true definition and the calibration mapping

> **Definition (pseudo-true, D-01 / Pitfall 4 scope guard).** "Pseudo-true" means
> **trend extraction at the steady-state Kalman gain of the misspecified model (D.1)
> at hyperparameters calibrated to the $ \gamma=0, \kappa=0 $ version of the DGP** —
> **not** KL/Whittle-minimising hyperparameters. No hyperparameter in this appendix is
> chosen by maximum-likelihood or by minimising a distributional distance; every value
> below is read off the $ \gamma=0,\kappa=0 $ population moments of the *true* process
> in closed form. This is the only sense in which the SSM's bias is analysed (D-04: its
> sampling variance under misspecification is separately out of scope, D.6).

**Calibration mapping.** At $ \gamma = 0 $ the adjusted residual (D.1's $ y^{(1)}_t $)
is exactly $ dZ_t + U_t $ with $ U_t = \lambda_U \Delta C_{u,t} $,
$ \lambda_U \equiv \alpha_K b_K + \alpha_L b_E $ (Lemma 1, §2.3), and
$ y^{(2)}_t = \beta_{CU} C_{u,t} + \nu_t $ exactly (adopted convention). Set the cycle
state to track $ C_{u,t} $ **itself** — exact, since $ C_{u,t} $ is already AR(1)
(no ARMA-to-AR(2) reduction needed, by the D.1 box):

$$ \phi_1 = \phi_u, \qquad \phi_2 = 0, \qquad \sigma_\xi = \sigma_u, \tag{D.2a} $$

$$ h_c = \lambda_U, \qquad h_{c^-} = -\lambda_U \qquad \Longrightarrow \qquad h_c c_t + h_{c^-} c_{t-1} = \lambda_U (C_{u,t} - C_{u,t-1}) = \lambda_U \Delta C_{u,t} = U_t \ \text{exactly}, \tag{D.2b} $$

$$ \lambda \;=\; \beta_{CU} \qquad \Longrightarrow \qquad \lambda c_t = \beta_{CU} C_{u,t} = dCU_t - \nu_t \ \text{exactly}. \tag{D.2c} $$

Trend innovation: $ \boxed{\sigma_\zeta = \sigma_{dz}} $ — the trend-growth state's own
innovation is calibrated to the technology-growth innovation s.d. (App. E). Measurement
noise: because (D.2b)–(D.2c) reproduce $ U_t $ and $ dCU_t $'s margin-free part
*exactly*, no separate idiosyncratic noise is calibrated onto the TFP-growth row,

$$ \sigma_\epsilon \;=\; 0, \qquad \sigma_\nu \;=\; \sigma_\nu \ \text{(App. E value, unchanged).} \tag{D.2d} $$

**What remains misspecified.** Equations (D.2a)–(D.2d) make the *cycle* block of (D.1)
an **exact** (not approximate) representation of the $ \gamma=0 $ reduced-form process.
The one calibration this cannot fix is structural to the model class itself (design doc
§215–246, not introduced by this appendix): $ \tau_t $ is assumed to follow a **random
walk** (permanent, unit-root trend growth), while the true $ dZ_t $ is stationary
(AR(1), baseline i.i.d. at $ \phi_{dz}=0 $). A linear filter cannot perfectly separate
a unit-root trend hypothesis from a stationary-cycle-plus-stationary-noise reality with
zero leakage; this is the *only* source of the residual bias identified in D.5 at
$ \gamma = 0 $ — it is not an approximation error introduced by the calibration, it is
the trend/cycle misspecification the whole lemma exists to quantify.

### D.3 Steady-state gain — the Riccati fixed point and the gain convention

Iterate the discrete Riccati recursion to its fixed point $ \bar{P} $:

$$ S_k = H P_k H' + R, \qquad K_k = P_k H' S_k^{-1}, \qquad P_{k+1} = F(P_k - K_k S_k K_k')F' + Q, \tag{D.3} $$

started at $ P_0 = I $, iterated until $ \max_{i,j} |P_{k+1} - P_k|_{ij} < \mathrm{tol} $
($ \mathrm{tol} = 10^{-12} $ default). Convergence holds for this system: $ (F,H) $ is
detectable ($ \tau $'s unit root is directly observed via $ H $'s first column) and
$ (F, Q) $ is stabilizable (the cycle sub-block is stationary under (D.2a));
$ R $ may be singular ($ \sigma_\epsilon = 0 $) without breaking convergence because
$ S = HPH' + R $ stays positive definite through $ HPH' $ once $ P $ is (standard for
detectable systems with $ Q \succ 0 $ on the observed subspace).

> **Box (gain convention).** The code returns the **filtered (a posteriori)** gain
> $ \boxed{K^f = \bar{P} H' \bar{S}^{-1}} $, $ \bar{S} = H\bar{P}H' + R $, used in the
> filtered update $ \hat{x}_{t|t} = \hat{x}_{t|t-1} + K^f (y_t - H\hat{x}_{t|t-1}) $. The
> weight recursion of D.4 is built from the **closed-loop transition**
> $ \boxed{M \equiv (I - K^f H) F} $ — never the predicted-form gain $ FK^f $, which
> would displace every lag by one period relative to (D.4)'s unrolling.

### D.4 Trend-extraction weights — the output object

Unrolling the filtered recursion using the one-step predictor
$ \hat{x}_{t|t-1} = F\hat{x}_{t-1|t-1} $:

$$ \hat{x}_{t|t} \;=\; (I - K^f H) F\, \hat{x}_{t-1|t-1} \;+\; K^f y_t \;=\; M \hat{x}_{t-1|t-1} + K^f y_t, \tag{D.4a} $$

and iterating backward, the steady-state filter is the fixed linear filter
$ \hat{x}_{t|t} = \sum_{h \ge 0} M^h K^f\, y_{t-h} $. Reading off the trend row
($ e_1' = (1,0,0) $):

$$ \hat{\tau}_{t|t} \;=\; \sum_{h \ge 0} w_h'\, y_{t-h}, \qquad w_h' \;\equiv\; e_1' M^h K^f \;\in\; \mathbb{R}^{1\times 2}. \tag{D.4b} $$

Because the spectral radius of $ M $ is $ < 1 $ (stability of the closed-loop filter —
`test_filter_stable`), $ \|w_h\| $ decays geometrically; weights are truncated at the
first $ h $ with $ \max_i |w_{h,i}| < 10^{-10} $ (`weight_tol` default), a **population**
computation, not a simulation (Pitfall 5).

> **Box (output object — D-06 comparability, Open Question 3).** Because $ \tau_t $ is
> already the trend-growth state (D.1), no differencing is needed: define
> $$ \boxed{B^{SSM}_t \;\equiv\; \hat{\tau}_{t|t} - dZ_t}, \tag{D.4c} $$
> **dimensionally identical** to the IV per-period bias $ B^{IV}_t $ of Lemma 2
> (eq. B.13) — both are population objects measuring adjusted-TFP-growth bias against
> the planted $ dZ_t $, so Plan 02-04's region proposition and the Phase-6 tiny MC can
> compare (or assert) them directly, term for term.

### D.5 Lemma 4 — the bias

> **Lemma 4 (SSM pseudo-true bias).** At the steady-state gain $ K^f $ of the model
> (D.1) calibrated per (D.2), the population bias of $ B^{SSM}_t $ (D.4c) against the
> planted $ dZ_t $ satisfies (a) $ \mathbb{E}[B^{SSM}_t] = \mathbb{E}[B^{IV}_t] $ —
> the **same** mean-bias object as Lemma 2 (eq. B.14), by a filter identity independent
> of calibration details — and (b) $ \mathrm{Cov}(B^{SSM}_t, C_{u,t}) $ is the
> lag-weighted sum (D.5c) below, explicit in $ (\kappa, \gamma, b_K, b_E, \beta_{CU},
> \phi_u, \phi_\mu) $ through the moment kit and the (numerically converged, population)
> weights $ \{w_h\} $.

**Proof of (a) — the unit-DC-gain identity.** If $ y_t = Hx^\ast $ for all $ t $ at a
fixed point $ x^\ast $ of $ F $ ($ Fx^\ast = x^\ast $), the filter reproduces $ x^\ast $
exactly forever (zero prediction error at every step), and by (D.4b) this must equal
$ \sum_h M^h K^f H x^\ast $. For (D.1)'s $ F $, the only fixed-point direction is the
trend ($ x^\ast = (\tau^\ast, 0, 0)' $ for any $ \tau^\ast $, since the cycle block is
stationary, not unit-root); substituting and reading the trend row gives

$$ e_1' \Big(\sum_{h\ge0} M^h K^f\Big) \begin{pmatrix}1\\0\end{pmatrix} \;=\; 1 \qquad \Longleftrightarrow \qquad \sum_{h\ge0} w_{h,1} \;=\; 1 \tag{D.5a} $$

**exactly**, for any calibration satisfying (D.1)'s structure (no dependence on
$ \gamma,\kappa,\phi_u,\phi_\mu $, etc.). Since $ \mathbb{E}[y^{(2)}_{t-h}] = 0 $ for
every $ h $ (both $ C_{u,t} $ and $ \nu_t $ are zero-mean), the second-observation
weights $ \{w_{h,2}\} $ never contribute to the mean regardless of their values, so

$$ \mathbb{E}[\hat{\tau}_{t|t}] \;=\; \Big(\sum_h w_{h,1}\Big) \mathbb{E}[y^{(1)}_t] \;=\; \mathbb{E}[y^{(1)}_t] \;=\; \mathbb{E}[dZ_t] + \mathbb{E}[U_t] - \mathbb{E}[\mathrm{CONTAM}_t] \;=\; -\mathbb{E}[\mathrm{CONTAM}_t], \tag{D.5b} $$

using (D.5a) and $ \mathbb{E}[dZ_t] = \mathbb{E}[U_t] = 0 $. This is exactly (B.14)'s
$ \mathbb{E}[B^{IV}_t] $, so $ \mathbb{E}[B^{SSM}_t] = \mathbb{E}[\hat\tau_{t|t}] -
\mathbb{E}[dZ_t] = \mathbb{E}[B^{IV}_t] $. $ \square $ **Both estimators share the
identical mean-bias term** — a mechanical consequence of the unit-DC-gain identity
(D.5a), not a coincidence: agreement in mean bias between IV and SSM is exactly the
"agree-because-they-share-a-bias" case the region proposition (Plan 02-04) must name.

**Term for (b) — the cyclical covariance.** $ dZ_t \perp C_{u,t} $, so
$ \mathrm{Cov}(B^{SSM}_t, C_{u,t}) = \mathrm{Cov}(\hat\tau_{t|t}, C_{u,t}) $. Substituting
$ y^{(1)}_{t-h} = dZ_{t-h} + \lambda_U \Delta C_{u,t-h} - \mathrm{CONTAM}_{t-h} $ and
$ y^{(2)}_{t-h} = \beta_{CU} C_{u,t-h} + \nu_{t-h} $, with $ \mathrm{CONTAM}_{t-h}
\approx c_\gamma C_{\mu,t-h} B_{t-h} $ (L1.6) and Assumption B (only the mean-bracket
term $ c_\gamma \bar{B}\, C_{\mu,t-h} $ covaries with the linear factors), the general
lag-$ h $ term is

$$ \mathrm{Cov}(y_{t-h}, C_{u,t}) \;=\; \begin{pmatrix} \lambda_U \big[C_{uu}(h) - C_{uu}(h+1)\big] \;-\; c_\gamma \bar{B}\, C_{u\mu}(h) \\[2pt] \beta_{CU}\, C_{uu}(h) \end{pmatrix}, \tag{D.5c} $$

using Appendix-A notation ($ C_{uu}(h) = \mathrm{Cov}(C_{u,t}, C_{u,t-h}) $,
$ C_{u\mu}(h) = \mathrm{Cov}(C_{u,t}, C_{\mu,t-h}) $ — `cross_cov_levels`/
`cov_level_diff` calls with lag $ h $, exactly the App.-A kit), and

$$ \mathrm{Cov}(B^{SSM}_t, C_{u,t}) \;=\; \sum_{h \ge 0} \Big[ w_{h,1}\, \big( \lambda_U\, [C_{uu}(h)-C_{uu}(h+1)] - c_\gamma \bar{B}\, C_{u\mu}(h) \big) \;+\; w_{h,2}\, \beta_{CU}\, C_{uu}(h) \Big], \tag{D.5} $$

a **convergent** sum (geometric weight decay, D.4) — explicit in every parameter listed
in the Lemma statement through the named moments and the (population, numerically
solved) weights $ \{w_h\} $.

> **Remark (residual leakage at $ \gamma = 0 $ — parallel to Appendix B).** Unlike the
> mean bias (D.5b), $ \mathrm{Cov}(B^{SSM}_t, C_{u,t}) $ does **not** vanish at
> $ \gamma = 0 $: the $ c_\gamma\bar{B}\,C_{u\mu}(h) $ term drops, but the
> $ \lambda_U,\beta_{CU} $-only terms survive — a small, $ \kappa $-*independent*,
> $ \gamma $-*independent* residual driven purely by the trend-vs-stationary-cycle
> leakage named in D.2's closing paragraph (verified numerically: e.g. $ \approx 2\times
> 10^{-4} $ at Appendix-E defaults, several orders below the $ \gamma $-proportional
> margin terms at calibrated $ \gamma $). This is the SSM analogue of Appendix B's
> "$ \gamma $-independent level-vs-difference utilisation mismatch" (remark after
> B.16): **the harness/tiny-MC null check nulls the mean, not the cyclical covariance**
> — exactly the same qualification Lemma 2 already states. It cannot be removed by any
> non-degenerate calibration of $ \sigma_\zeta $ (verified: it only $ \to 0 $ in the
> degenerate limit $ \sigma_\zeta \to 0 $, which collapses $ \tau_t $ to a constant and
> defeats the trend state's purpose).

**Misattribution mechanism.** $ \mathrm{CONTAM}_t $ has no dedicated state in (D.1) — no
margin factor loads on any of $ \tau, c, c_{-1} $. Whatever correlation the margin
factor induces in $ y^{(1)}_t $ (through $ \kappa $, via $ C_{u,t} $) is therefore passed
through the **same** column of $ K^f $ that processes every other innovation to
$ y^{(1)}_t $: $ K^f_{1,1} $ (first row, first column) updates $ \hat\tau $ and
$ K^f_{2,1} $ updates $ \hat c $ in the *fixed proportions* set by the steady-state
gain — margin-driven surprises are split between "more technology" and "more
utilisation cycle" in whatever ratio $ K^f $'s first column happens to have, with no
mechanism to route them to a separate margin state. This is the SSM's structural
analogue of the IV's case-(ii)/(iii) margin transmission (App. B.6), expressed through
the gain instead of through instrument exposure.

### D.6 What is not derived

The SSM's **sampling variance** under misspecification is **not derived** here — the
Phase-6 tiny Monte Carlo carries the variance leg of the MSE-dominance comparison
(D-04; Deferred Ideas). The correlated-UC (Morley–Nelson–Zivot-style) estimator, with
$ \mathrm{cov}(\zeta,\xi) \ne 0 $, is out of scope for v1 (Deferred Ideas) — Lemma 4
analyses only the orthogonal-innovation benchmark model the design doc specifies.

---

## Appendix E. Calibration defaults (theory-only parameters)

`theory/equations.py` bundles parameters in the frozen dataclass `TheoryParams`.
Fields `mu_bar`, `gamma`, `alpha_K_bar`, `kappa`, `rho`, `delta`, `phi_u`, `phi_mu`
mirror `config/config.yaml` names and defaults (parity by eyeball — `theory/` never
imports `config/`, D-13). The parameters below are **theory-only**: they do not yet
exist in `config.yaml`, which is extended only in Phase 4 when the DGP consumes them
(Open Question 2). Defaults here are the single source for those future config values.

| Parameter | Default | Justification (one line) |
|---|---|---|
| `alpha_L_bar` | 0.35 | Labour elasticity; with `alpha_K_bar` = 0.13 splits the non-capital block of CRS in the KLEMS labour-vs-intermediates compensation proportion |
| `alpha_M_bar` | 0.52 | Materials elasticity; CRS residual $ 1 - 0.13 - 0.35 $ (so `alpha_K_bar + alpha_L_bar + alpha_M_bar` $ = 1 $) |
| `b_K` | 0.3 | Capital-utilisation loading $ u_{K,t} = \bar{u}_K e^{b_K C_{u,t}} $; moderate procyclical utilisation |
| `b_E` | 0.3 | Effort loading $ E_t = \bar{E} e^{b_E C_{u,t}} $; set symmetric to `b_K` absent direct evidence |
| `beta_CU` | 1.0 | CU-survey loading $ dCU_t = \beta_{CU} C_{u,t} + \nu_t $; unit normalisation — scale is absorbed by $ \sigma_u $ |
| `phi_z` | 1.0 | Instrument relevance $ z_t = \phi_z C_{u,t} + \ldots $; unit normalisation — first-stage strength governed by $ \sigma_\eta $ |
| `sigma_u` | 1.0 | Utilisation-factor innovation s.d.; unit normalisation — loadings ($ b_K, b_E, \beta_{CU} $) carry scale |
| `sigma_mu` | 1.0 | Margin-factor innovation s.d.; unit normalisation — $ \gamma $ carries the margin's economic scale |
| `sigma_dz` | 0.01 | Technology-growth innovation s.d.; $ \approx 1\% $ annual TFP-growth volatility, the order of the KLEMS residual |
| `sigma_eta` | 0.1 | Instrument noise s.d.; strong-but-noisy first stage relative to $ \phi_z \sigma_{C_u} $ |
| `sigma_nu` | 0.05 | CU measurement noise s.d.; survey noise small relative to the utilisation signal |
| `B_bar` | 0.01 | Mean input-growth-differential bracket $ \bar{B} = \mathbb{E}[B_t] $; $ \approx 1\% $/yr flexible-vs-capital growth gap, the order of KLEMS input-growth differentials |
| `b_lev` | 0.0 | Level loading of the bracket on $ C_u $ (gradual-adjustment channel); zero by default — pure growth-rate response — swept in the region analysis and pivotal for the Lemma-3 survival fraction |
| `b_dif` | 0.5 | Difference loading of the bracket on $ \Delta C_u $: flexible input growth responds to the change in utilisation while $ dK_t $ is predetermined; moderate cyclical elasticity |
| `phi_dz` | 0.0 | Technology-growth persistence $ dZ_t = \phi_{dz} dZ_{t-1} + e_{dz,t} $; zero preserves the baseline i.i.d. $ dZ $ — nonzero exists solely to make the $ \rho $ exclusion channel operative at lag-1 instrument timing (B.10) |

Sweep parameters $ \kappa, \rho, \delta $ remain sensitivity ranges over the design-doc
calibration table (e.g. $ \rho, \delta \in [-0.3, 0.3] $, $ \kappa \in [0, 1] $); they
are swept, never inferred from the panel (Constitution 6).

---

*Phase 02, Plans 01–04. Equation labels (L0.x), (L1.x), (A.x), (B.x), (C.x), (D.x),
(1.x), (Cor.1.x) are stable and cited by `theory/equations.py` docstrings.*
