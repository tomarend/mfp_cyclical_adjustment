# Algebra Note — Bias of Cyclical MFP Adjustments Under a Cyclical Price-Cost Margin

**Status.** Source of truth for `theory/equations.py` (executable closed forms) and
`theory/symbolic_checks.py` (sympy verification). Derivations are done **by hand here**;
sympy verifies, never generates (decision D-11). Sections marked *[placeholder]* are
filled by later plans (02-02: IV plim + Tornqvist; 02-03: SSM pseudo-true bias;
02-04: main proposition). Notation follows CQST — Comin, Quintana, Schmitz & Trigari
(2024, JEEA) — wherever the design doc does (D-12).

**Framing.** CQST adjust the growth-accounting residual for profit *levels* (cost
shares vs revenue shares) and for utilisation (CU-survey IV, their eq. 21), but hold
cost shares **constant at BGP values**. This note derives, in the exact three-input
model the Phase-4 DGP implements (D-02), the residual channel that convention leaves
in place when the price-cost margin varies over the cycle. Throughout, $ \rho $ and
$ \delta $ are sensitivity parameters swept over ranges — they are never inferred
from the panel (Constitution 6).

---

## 1. Main result

*[placeholder: stated in Plan 02-04 — the region proposition over
$ (\kappa, \gamma, \delta, \rho, \alpha_K) $ with estimand cases (i)/(ii)/(iii) named.]*

### Proposition 1 (bias regions)

*[placeholder — Plan 02-04]*

### Corollary 1 (cumulated deceleration)

*[placeholder — Plan 02-04]*

---

## 2. Setup, notation, and measurement convention

### 2.1 Notation table

Every symbol used anywhere in this phase. $ d(\cdot) $ denotes the log-difference
$ d X_t \equiv \Delta \log X_t = \log X_t - \log X_{t-1} $; $ \Delta $ is the
first-difference operator.

| Symbol | Meaning | Source / convention |
|---|---|---|
| $ Y_t = Z_t (u_{K,t} K_t)^{\alpha_K} (E_t H_t N_t)^{\alpha_L} M_t^{\alpha_M} $ | production function; $ \alpha_K + \alpha_L + \alpha_M = 1 $ (CRS) | design doc THEORY; exact three-input model (D-02) |
| $ Z_t $ | planted technology (the recovery target); $ dZ_t \sim (0, \sigma_{dz}^2) $ i.i.d. growth | design doc |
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

*[placeholder — Plan 02-02: 2SLS plim of the CQST eq. 21 regression with $ z_{t-1} $
instrumenting $ dCU_t $; $ \rho = 0 $ baseline plus additive $ \rho $ perturbation
(D-07); case dispatcher (i) collinear/absorbed, (ii) convention bias,
(iii) exclusion failure.]*

---

## Appendix C. Lemma 3 — Tornqvist survival

*[placeholder — Plan 02-02: contamination under two-year moving-average realised
shares $ \alpha^T_{j,t} = (\alpha_{j,t} + \alpha_{j,t-1})/2 $; survival fraction as a
function of $ (\phi_u, \phi_\mu, \kappa) $; CQST App. C.1 is the empirical benchmark.]*

---

## Appendix D. Lemma 4 — SSM pseudo-true bias

*[placeholder — Plan 02-03: steady-state Kalman-gain trend extraction under the
misspecified (no-margin-state) bivariate UC model; pseudo-true means trend extraction
at calibrated hyperparameters, not KL-minimising hyperparameters (D-01).]*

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

Sweep parameters $ \kappa, \rho, \delta $ remain sensitivity ranges over the design-doc
calibration table (e.g. $ \rho, \delta \in [-0.3, 0.3] $, $ \kappa \in [0, 1] $); they
are swept, never inferred from the panel (Constitution 6).

---

*Phase 02, Plan 01. Later plans append into the placeholder anchors above; equation
labels (L0.x), (L1.x), (A.x) are stable and cited by `theory/equations.py` docstrings.*
