---
phase: 02-theory-algebra-note-executable-equations
plan: 02
subsystem: theory
tags: [sympy, numpy, 2sls-plim, iv-bias, estimand-cases, tornqvist, scope-gate, moment-kit]

# Dependency graph
requires:
  - phase: 02-theory-algebra-note-executable-equations (plan 02-01)
    provides: Lemmas 0-1, Appendix-A moment kit (explicit lag argument), TheoryParams, contamination closed forms, the (L1.7) first-order-cancellation remark this plan resolves
provides:
  - Lemma 2 (Appendix B) — IV plim closed form with explicit z_{t-1} lag-1 moments, free vs convention sub-variants, additive rho decomposition, D-06 per-period bias (mean + cyclical), estimand cases (i)/(ii)/(iii) named at harness corners
  - Lemma 3 (Appendix C) — Tornqvist weight-gap derivation (sign settled by hand: +a_j*gamma*dC_mu/2), CONTAM_T closed form, survival fraction F over (phi_u, phi_mu, kappa), scope-gate reading with curve/tables
  - theory/equations.py — iv_plim, rho_perturbation_term, iv_bias, bias_by_case, tornqvist_contamination_expectation, tornqvist_survival_fraction (the HARN-01..05 assertion targets)
  - theory/symbolic_checks.py — covariance engine + check_iv_plim, check_rho_additivity, check_tornqvist_expectation, each with lambdify numeric cross-checks at the kappa=0 and delta=0.5 corners
  - Adjusted-residual pin — Lemma 2 analyses the profit-level-adjusted residual y = dZ + U - CONTAM; the Phase-4/5 pipeline MUST include the profit-level step or the null test breaks
affects: [02-03, 02-04, phase-3-deliverable-0b, phase-4-dgp, phase-5-harness, phase-6-tiny-mc, zc-02-scope-decision]

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "symbolic covariance engine: linear combinations over (process, time-index) elementary terms with Appendix-A moments as the kernel — expansion side of every plim/bias check built from definitions, never from the note"
    - "Assumption B (Gaussian third moments) as the licence for dropping quadratic-term covariances; retained means drive the bias structure"

key-files:
  created: []
  modified:
    - theory/algebra_note.md
    - theory/equations.py
    - theory/symbolic_checks.py
    - theory/__init__.py
    - tests/test_symbolic_checks.py

key-decisions:
  - "Lemma 2 analyses the profit-level-adjusted residual y = dZ + U - CONTAM (the audited CQST convention: levels adjusted per period, shares held at BGP); raw-residual variant derived in a remark — its margin channel is O(gamma^2) per (L1.7) and its gamma=0 bias is the Hall wedge, which would break harness test 1. Pins the Phase-4/5 pipeline to include the profit-level step"
  - "Bracket cyclical specification (B.3): B_t = B_bar + b_lev*C_u + b_dif*dC_u + eps_B; direct C_mu loading omitted because it is O(gamma) via the markup channel, hence O(gamma^2) in contamination"
  - "rho channel requires persistent technology growth: with the pinned i.i.d. dZ and lag-1 instrument the exclusion-violation term is identically zero; added phi_dz (default 0, nests the baseline) so the D-07 term is rho*phi_dz*sigma_dz^2/(1-phi_dz^2)/D — the neutralisation is itself a reportable finding"
  - "Tornqvist weight-gap sign settled: alpha_T - s_t = +a_j*gamma*dC_mu/2 (plan's action text guessed minus; plan delegated the sign to careful hand derivation)"
  - "Survival fraction: kappa cancels alongside gamma (both scale numerator and denominator through C_0); export accepts both per D-14 wording; cancellation sympy-verified"
  - "Scope gate (E_tornqvist) NOT triggered on the algebra: mean/cumulated contamination survives Tornqvist (F >= 0.6 pure-difference bracket, >= 0.24 mixed, over the calibrated phi range); per-period cyclical signature damped by (1-phi)/2; trigger requires near-pure level-loaded bracket — an observable panel moment (Phase-3 check)"
  - "HARN-05 contract pinned: measures the MEAN contamination ratio at interior kappa (0.5); at the kappa=0 test-3 corner both means vanish and the margin-projection ratio (1-phi_mu)/2 is the measurable object"

patterns-established:
  - "Duality of bias components: bracket cyclical loadings (b_lev, b_dif) drive the MEAN bias; the mean bracket B_bar drives the CYCLICAL bias — stated in (B.14)-(B.16) and encoded in iv_bias"
  - "Case statements always name the bias object they refer to (mean vs cyclical vs margin-projection); absorption in case (i) removes only the systematic linear component — the mean bias is shared by both variants (agreement = shared bias)"

requirements-completed: [THRY-01, THRY-02, THRY-03]

# Metrics
duration: 27min
completed: 2026-07-07
---

# Phase 02 Plan 02: IV-Bias Lemma + Tornqvist-Survival Lemma Summary

**Lemma 2 (2SLS plim with lag-1 instrument timing, free/convention variants, three named estimand cases, additive rho term) and Lemma 3 (Tornqvist survival fraction with the scope-gate answer: the cumulated contamination survives, F >= 0.6) hand-derived, implemented as six broadcastable exports in `theory/equations.py`, and sympy-verified against definition-level covariance expansions.**

## Performance

- **Duration:** 27 min
- **Started:** 2026-07-07T19:14:11Z
- **Completed:** 2026-07-07T19:40:55Z
- **Tasks:** 3 (Task 3 executed as TDD: RED → GREEN; no REFACTOR needed)
- **Files modified:** 5

## Accomplishments

- **Lemma 2 resolves the (L1.7) obligation head-on:** the plim lemma states explicitly that it analyses the profit-level-adjusted residual $y_t = dZ_t + U_t - \mathrm{CONTAM}_t$ (the audited CQST convention), with the raw-residual variant derived in a remark showing its margin channel is $O(\gamma^2)$ and its $\gamma=0$ bias is the Hall wedge — pinning the Phase-4/5 pipeline design.
- **Closed-form plim with honest timing:** every moment carries the explicit $z_{t-1}$ lag; a by-product finding is that lag-1 timing *mechanically neutralises* an i.i.d. exclusion violation — the $\rho$ term is $\rho\,\phi_{dz}\sigma_{dz}^2/(1-\phi_{dz}^2)/D$, live only through technology-growth persistence.
- **Three estimand cases named and sharpened (Constitution 5):** case (i) absorption removes only the *systematic* margin component (the mean bias $-c_\gamma C_0[b_{lev}+b_{dif}(1-\phi_\mu)]$ survives in both variants — the "agreement = shared bias" channel in closed form); case (ii) residual bias *is* the contamination term; case (iii) transmits the margin through $\delta V_\mu$, surviving even $\kappa=0$. Each cross-checked against harness tests 1–4 wording.
- **Lemma 3 delivers the phase's headline risk output early:** the E_tornqvist scope gate is NOT triggered — the mean (deceleration-relevant, cumulated) contamination survives Tornqvist weighting ($\mathcal{F} \ge 0.6$ under the structurally motivated difference-loaded bracket, $=1$ at $\phi_u=\phi_\mu$), while the per-period cyclical signature is damped by $(1-\phi)/2$ — reconciling CQST App. C.1's small changes with the channel's survival. The trigger condition (near-pure level-loaded bracket) is an observable panel moment, checkable in Phase 3.
- **Every HARN-01–05 assertion target now exists in code:** six broadcastable exports, docstrings citing (B.x)/(C.x) anchors, assembled from the 02-01 moment kit with explicit lag arguments; sympy verifies note-vs-definition equality symbolically plus 1e-12 numeric agreement at the $\kappa=0$ and $\delta=0.5$ corners.

## Task Commits

Each task was committed atomically:

1. **Task 1: Lemma 2 — IV plim, bias, cases, rho perturbation (Appendix B)** - `f5efa70` (feat)
2. **Task 2: Lemma 3 — Tornqvist survival (Appendix C)** - `c894791` (feat)
3. **Task 3 (TDD RED): failing tests for the three new checks + broadcast** - `19c8b41` (test)
4. **Task 3 (TDD GREEN): equations.py exports + sympy checks** - `db21e6b` (feat)

_No REFACTOR commit: implementation passed the full suite on first run._

## Files Created/Modified

- `theory/algebra_note.md` - Appendices B and C filled (Lemma 2: B.1–B.17 with named cases and harness cross-check; Lemma 3: C.1–C.8 with survival-fraction tables and scope-gate reading); notation table and Appendix E extended with `B_bar`, `b_lev`, `b_dif`, `phi_dz`
- `theory/equations.py` - six new exports (`iv_plim`, `rho_perturbation_term`, `iv_bias`, `bias_by_case`, `tornqvist_contamination_expectation`, `tornqvist_survival_fraction`); `TheoryParams` extended, never renamed
- `theory/symbolic_checks.py` - symbolic covariance engine + `check_iv_plim`, `check_rho_additivity`, `check_tornqvist_expectation`
- `tests/test_symbolic_checks.py` - four new tests (three check wrappers + D-15 broadcast shape test)
- `theory/__init__.py` - re-exports the six new names

## Decisions Made

See key-decisions frontmatter. The two most consequential downstream:

1. **Which residual the IV lemma analyses** — the profit-level-adjusted one. Phase 4's researcher-pipeline implementation and Phase 5's harness must include the profit-level (Hall-wedge) step; otherwise the harness null test fails by construction (the raw residual's $\gamma=0$ bias is the Hall wedge itself).
2. **HARN-05's measured object** — the mean-contamination ratio at interior $\kappa$, asserted against (C.7); at the $\kappa=0$ corner the informative object is the margin-projection ratio $(1-\phi_\mu)/2$ (C.8).

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 2 - Missing Critical] AR(1) technology growth (`phi_dz`) added so the D-07 rho term is non-vacuous**
- **Found during:** Task 1 (rho decomposition)
- **Issue:** Under the 02-01-pinned i.i.d. $dZ$ and the lag-1 instrument, $\mathrm{Cov}(dZ_{t-1}, y_t) = 0$ — the plan-mandated additive exclusion-violation term is identically zero, making D-07 (and rho sweeps) vacuous.
- **Fix:** Generalised to $dZ_t = \phi_{dz} dZ_{t-1} + e_{dz,t}$ with default $\phi_{dz}=0$ (exactly nests the pinned baseline); the term is $\rho\, C_{dz}(1)/D$. The i.i.d. neutralisation is documented as a finding (remark after B.10) — it is Pitfall 3's lag-timing warning materialised.
- **Files modified:** theory/algebra_note.md, theory/equations.py, theory/symbolic_checks.py
- **Verification:** `check_rho_additivity` asserts exact rho-linearity and that the term vanishes at `phi_dz=0`
- **Committed in:** `f5efa70`, `db21e6b`

**2. [Rule 1 - Bug] Tornqvist weight-gap sign corrected relative to the plan's action text**
- **Found during:** Task 2 (weight-gap derivation)
- **Issue:** The plan's action text wrote $\alpha^T_{j,t} - s_{j,t} = -a_j\gamma\Delta C_{\mu,t}/2$; the hand derivation from (L0.8) gives **plus**: when the margin rises, the time-$t$ flexible share sits below the two-year average, so the Tornqvist weight lies above it. The plan itself delegated the sign ("sign per the executor's careful hand derivation — this is exactly where sign errors live").
- **Fix:** (C.2) states the $+$ sign with an explicit sign-check sentence; the downstream closed form (C.5) matches the plan's display exactly (the sign flip is absorbed consistently through the capital-share gap).
- **Files modified:** theory/algebra_note.md, theory/symbolic_checks.py
- **Verification:** `check_tornqvist_expectation` verifies (C.6)/(C.7) against the definition-level expansion
- **Committed in:** `c894791`, `db21e6b`

---

**Total deviations:** 2 auto-fixed (1 missing critical, 1 bug)
**Impact on plan:** No scope creep. Both fixes were required for the plan's own must-haves to be satisfiable (a non-vacuous rho term; a sign-correct Tornqvist lemma). All plan-pinned interfaces implemented verbatim.

**Derivation findings that refine (not contradict) the plan's expectations:**
- The survival fraction is flat in $\kappa$ (cancels through $C_0$, like $\gamma$) — the export accepts $\kappa$ per D-14 and the cancellation is sympy-verified; the *expectation* export retains full $\kappa$ dependence.
- Case (i) "free-variant bias → 0" holds for the systematic (linear) margin component — exactly at $\phi_\mu = \phi_u$, asymptotically as $\kappa \to 1$ in the margin projection $\propto (1-\kappa^2)$ — while the mean bias survives in both variants. The note states each case claim with the bias object it refers to.

## Issues Encountered

None.

## Known Stubs

The algebra note retains two intentional *[placeholder]* anchors: §1 Main result / Proposition 1 / Corollary 1 (Plan 02-04) and Appendix D (SSM pseudo-true bias, Plan 02-03). No code stubs; all six exports are fully implemented and verified.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- Plan 02-03 (SSM pseudo-true bias, Appendix D) has its inputs: the moment kit, the adjusted-residual pin (the SSM observes the same $y_t$), and the bracket specification (B.3).
- Plan 02-04 (region proposition) can now be written directly on (B.14)–(B.16) sign products: mean bias $\propto -\mathrm{sign}(\gamma\kappa)$, convention cyclical bias $\propto -\mathrm{sign}(\gamma\kappa\bar{B})$, free-variant margin term $\propto \mathrm{sign}(\gamma\kappa(\phi_\mu-\phi_u))$, case-(iii) excess $\propto \mathrm{sign}(\gamma\delta\bar{B})$.
- Phase 5 harness: HARN-01–05 assertion targets all exported; HARN-05 contract explicitly pinned (mean ratio at interior kappa).
- Phase 3 gains a new empirical check: the bracket composition $b_{lev}/b_{dif}$ (level-vs-difference loading of input-growth differentials on CU) decides whether the Tornqvist gate could ever trigger on real data.

---
*Phase: 02-theory-algebra-note-executable-equations*
*Completed: 2026-07-07*

## Self-Check: PASSED

All 5 modified key files plus SUMMARY exist on disk; all 4 task commits (f5efa70, c894791, 19c8b41, db21e6b) present in git history; full pytest suite 58 passed.
