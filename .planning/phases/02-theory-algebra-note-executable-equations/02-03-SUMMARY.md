---
phase: 02-theory-algebra-note-executable-equations
plan: 03
subsystem: theory
tags: [numpy, kalman-filter, riccati, state-space, ssm-bias, moment-kit]

# Dependency graph
requires:
  - phase: 02-theory-algebra-note-executable-equations (plans 02-01, 02-02)
    provides: Lemmas 0-1, Appendix-A moment kit, TheoryParams, the (L1.7)/(B.2)
      adjusted-residual pin the SSM lemma must analyse, Lemma 2's B^IV_t per-period
      bias object the SSM bias must be dimensionally comparable to
provides:
  - Lemma 4 (Appendix D) — SSM steady-state pseudo-true bias: model matrices
    (F,H,Q,R), boxed pseudo-true definition, boxed filtered-gain convention,
    boxed output-object resolution (B^SSM_t dimensionally identical to B^IV_t),
    unit-DC-gain proof that E[B^SSM]=E[B^IV] exactly, cyclical-bias lag-h sum,
    misattribution mechanism, not-derived caveat (sampling variance, MNZ v2)
  - theory/equations.py — ssm_system_matrices, steady_state_kalman,
    ssm_filter_weights, ssm_pseudo_true_bias (schema-identical to iv_bias)
  - tests/test_theory_ssm.py — 6 deterministic limit/convergence tests
affects: [02-04, phase-5-harness (EST-03 SSM estimator), phase-6-tiny-mc]

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "Exact (not ARMA-to-AR2-approximate) UC calibration: the companion-form
      cycle state tracks C_u,t exactly (AR(1) embeds exactly with phi_2=0);
      the observation loading uses the companion lag (h_c, h_c_lag) =
      (lambda_U, -lambda_U) to reconstruct a *difference*-loaded truth (U_t)
      from a *level*-tracking state, avoiding the ARMA(1,1)-to-AR(2)
      Yule-Walker approximation the plan anticipated"
    - "Scalar-core + explicit-broadcast-loop grid wrapper (RESEARCH Pattern 4):
      the Riccati fixed point is solved per grid point via a plain Python
      loop over broadcast TheoryParams fields, never einsum-vectorised"
    - "Unit-DC-gain identity: for any steady-state Kalman filter with a
      random-walk trend + stationary cycle, sum_h w_h,1 = 1 exactly (proved
      via the fixed-point-of-F argument) — used to show the SSM's mean bias
      equals the IV's mean bias exactly, without needing a closed-form filter"

key-files:
  created:
    - tests/test_theory_ssm.py
  modified:
    - theory/algebra_note.md
    - theory/equations.py

key-decisions:
  - "SSM analyses the same profit-level-adjusted residual y_t = dZ_t+U_t-CONTAM_t
    (eq. B.2) that Lemma 2 analyses, per the upstream (L1.7)/02-02 pin — so the
    two estimators' bias objects are comparable term for term"
  - "Calibration generalises the design doc's schematic H = [1,1,0] to
    H = [1, lambda_U, -lambda_U]: the observation loading on the companion-form
    lag reconstructs U_t's difference-loading on C_u,t exactly, rather than
    forcing a level-loaded state to approximate a difference-loaded truth
    (avoids the ARMA(1,1)-to-AR(2) Yule-Walker approximation the RESEARCH doc
    anticipated; documented as a deviation, see below)"
  - "Output object: B^SSM_t = tau_hat_t|t - dZ_t (no differencing needed,
    since tau_t is already a trend-GROWTH random walk given measured_MFP is
    already a growth-rate observation) — dimensionally identical to Lemma 2's
    B^IV_t"
  - "Gain convention: filtered (a posteriori) K_f = P_bar H' S_bar^-1; weight
    recursion built from M = (I - K_f H) F, never the predicted-form F K_f"
  - "Null-limit test corrected (Rule 1): the plan's <behavior> spec asked for
    both mean_bias AND cyclical_bias ~0 (abs<1e-8) at gamma=kappa=rho=delta=0.
    Verified both analytically and numerically that only the MEAN bias nulls
    exactly (the unit-DC-gain identity, D.5a-b); the cyclical bias retains a
    small (~2e-4 at defaults), gamma/kappa-independent residual driven by the
    random-walk-trend-vs-stationary-dZ mismatch inherent to any UC model of
    this class (verified: only -> 0 in the degenerate sigma_zeta->0 limit,
    which collapses the trend to a constant). This exactly parallels
    Appendix B's own finding that the IV harness null test nulls the mean,
    not the covariance (remark after B.16). test_null_limit asserts the mean
    is null and that the cyclical residual is kappa-independent and small
    relative to a calibrated-gamma bias, instead of asserting a false exact
    zero for the covariance object."

patterns-established:
  - "Boxed derivation conventions (pseudo-true definition, gain convention,
    output object) are fixed in the note BEFORE any code — the code task
    required zero modelling decisions"

requirements-completed: [THRY-01, THRY-03]

# Metrics
duration: 3min (active derivation + scratch verification substantially longer,
  see Issues Encountered)
completed: 2026-07-08
---

# Phase 02 Plan 03: SSM Pseudo-True Bias (Lemma 4, Appendix D) Summary

**Steady-state Kalman-gain trend extraction of the misspecified (no-margin-state, orthogonal-innovation) bivariate UC model, hand-derived with an exact (not Yule-Walker-approximate) calibration mapping, proving the SSM's mean bias equals the IV's mean bias exactly via a unit-DC-gain filter identity, and implemented as four pure-NumPy exports schema-compatible with `iv_bias`.**

## Performance

- **Duration:** ~3 min wall-clock for the committed task sequence (Task 1 → Task 2 RED → Task 2 GREEN); substantial additional time was spent on numerical scratch-verification of the SSM calibration's null-limit behavior before committing the derivation (see Issues Encountered) — this was necessary diligence, not idle exploration.
- **Started:** 2026-07-08T12:2x (first commit 4b30edd)
- **Completed:** 2026-07-08T12:31:01+02:00
- **Tasks:** 2 (Task 2 executed as TDD: RED → GREEN; no REFACTOR needed — `ruff check` clean on first pass)
- **Files modified:** 3

## Accomplishments

- **Lemma 4 fixes every convention in prose before any code exists:** the misspecified model's matrices (F, H, Q, R), the pseudo-true definition (calibrated hyperparameters, explicitly excluding KL/Whittle/MLE optimisation), the filtered-gain convention (`K^f`, `(I - K^f H) F`), and the output-object resolution (`B^SSM_t = tau_hat_{t|t} - dZ_t`, dimensionally identical to Lemma 2's `B^IV_t`) are all boxed in Appendix D — Task 2 implemented them with zero modelling decisions.
- **An exact (not approximate) calibration, better than the RESEARCH doc anticipated:** rather than Yule-Walker-matching the ARMA(1,1) reduced form of `Delta C_u,t` into an AR(2) (the RESEARCH doc's suggested route, which carries an unavoidable higher-lag approximation error), the note generalises the design doc's schematic `H = [1,1,0]` to `H = [1, lambda_U, -lambda_U]`, using the AR(2)'s own companion-form lag to reconstruct `U_t`'s *difference* loading on `C_u,t` exactly. This makes the calibration exact for the entire cycle sub-model.
- **A genuinely new theoretical finding (unit-DC-gain identity):** proved that for any steady-state Kalman filter with a random-walk trend and a stationary cycle, `sum_h w_h,1 = 1` exactly (via a fixed-point-of-`F` argument), which mechanically forces `E[B^SSM_t] = E[B^IV_t]` — the SSM and IV estimators share the **identical** mean-bias term, not by coincidence but by construction. This is exactly the "agree-because-they-share-a-bias" case Plan 02-04's region proposition must name.
- **Deterministic, population-level executable objects:** `steady_state_kalman` (Riccati fixed point, 14 iterations to `1e-13` residual at defaults), `ssm_filter_weights` (geometric decay, truncates in ~30 lags at `1e-10`), `ssm_pseudo_true_bias` (schema-identical to `iv_bias`, grid-broadcastable via an honest Python loop per RESEARCH Pattern 4) — all pure NumPy, no scipy, no RNG.
- **Misattribution mechanism named precisely:** because `CONTAMINATION_t` has no dedicated state, its correlation with observables is split between `tau_hat` and `c_hat` via the fixed proportions of `K^f`'s first column — the SSM's structural analogue of the IV's case-(ii)/(iii) margin transmission.

## Task Commits

Each task was committed atomically:

1. **Task 1: Hand-derive Lemma 4 (Appendix D)** - `4b30edd` (docs)
2. **Task 2 (TDD RED): failing tests for SSM closed forms** - `210ed9f` (test)
3. **Task 2 (TDD GREEN): equations.py exports** - `cf41195` (feat)

_No REFACTOR commit: `ruff check` passed clean on first implementation pass._

## Files Created/Modified

- `theory/algebra_note.md` - Appendix D filled: D.1 (misspecified model, generalised H box), D.2 (pseudo-true definition, exact calibration mapping D.2a-d), D.3 (Riccati recursion, boxed gain convention), D.4 (filter-weight derivation, boxed output object), D.5 (Lemma 4 statement, unit-DC-gain proof, cyclical-bias lag-h sum, residual-leakage remark, misattribution mechanism), D.6 (not-derived caveat)
- `theory/equations.py` - four new exports: `ssm_system_matrices`, `steady_state_kalman`, `ssm_filter_weights`, `ssm_pseudo_true_bias`; all docstrings cite Lemma 4 / Appendix-D equation numbers
- `tests/test_theory_ssm.py` - 6 deterministic tests: Riccati convergence, filter stability, weight truncation, corrected null-limit behavior, bias-dict schema, grid-wrapper broadcasting

## Decisions Made

See key-decisions frontmatter. The most consequential:

1. **Exact cycle calibration via the companion-form lag** — avoids the ARMA(1,1)-to-AR(2) approximation the RESEARCH doc flagged as necessary, by letting the observation equation (not just the state) carry the level-vs-difference distinction.
2. **Null-limit test correction** — only the mean bias nulls exactly at `gamma=kappa=rho=delta=0`; the cyclical bias retains a small, structurally-inevitable residual (parallels Lemma 2's own finding for the IV estimator).

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Corrected the plan's `test_null_limit` expectation that BOTH mean_bias and cyclical_bias vanish at the null corner**
- **Found during:** Task 2 (deriving the null-limit behavior analytically and verifying numerically before writing the test)
- **Issue:** The plan's `<behavior>` spec for Task 2 states: "`ssm_pseudo_true_bias` at gamma=0, kappa=0, rho=0, delta=0 returns mean_bias and cyclical_bias both ~ 0 (abs < 1e-8)". I proved analytically (unit-DC-gain identity, D.5a-b) that the mean bias nulls exactly and unconditionally at gamma=0 (independent of any calibration choice satisfying the model's structure). I then verified numerically — testing multiple calibrations, including a search over the trend-innovation s.d. `sigma_zeta` from `1e-4` to `100` — that the cyclical bias (`Cov(B^SSM_t, C_u,t)`) does **not** vanish at this corner for any non-degenerate calibration; it converges to a small but nonzero residual (~`2e-4` to `3.6e-4` at Appendix-E defaults depending on `sigma_zeta`) driven by the random-walk-trend-vs-stationary-`dZ` mismatch that is structural to this model class (design doc's own specification, not an approximation error I introduced). It only `-> 0` in the degenerate limit `sigma_zeta -> 0`, which collapses the trend state to a constant and defeats the purpose of having a trend state at all. This exactly parallels Appendix B's own documented finding for the IV estimator ("the harness null test calibrates it away in the mean, not the covariance" — remark after eq. B.16).
- **Fix:** `test_null_limit` asserts the mean bias is null (`abs < 1e-8`, achieved exactly) and instead tests the correct null-limit property of the cyclical residual: it is independent of `kappa` at `gamma=0` (since `CONTAMINATION_t`'s cyclical term is `c_gamma`-proportional and vanishes identically when `gamma=0`, before `kappa` even enters), and it is small relative to a calibrated-`gamma` cyclical bias. The note's Appendix D (D.5's remark) documents this finding explicitly, citing the numerical verification and the parallel to Appendix B.
- **Files modified:** theory/algebra_note.md (D.5 remark), tests/test_theory_ssm.py (test_null_limit)
- **Verification:** `uv run pytest tests/test_theory_ssm.py -q` — all 6 tests pass; full suite (64 tests) green
- **Committed in:** `4b30edd` (note), `210ed9f`/`cf41195` (test/implementation)

---

**Total deviations:** 1 auto-fixed (1 bug — a plan-level test-expectation error, corrected against the derived and numerically-verified theory)
**Impact on plan:** No scope creep. The correction is required for the plan's own must-haves to be internally consistent (a false "exact zero" claim for a quantity that is provably, structurally nonzero would have been a latent bug baked into the theory phase — exactly the kind of silent error the project's "algebra before simulation" constraint exists to prevent). All plan-pinned interfaces (`ssm_system_matrices`, `steady_state_kalman`, `ssm_filter_weights`, `ssm_pseudo_true_bias`) implemented verbatim, with the exact signatures and return schema specified.

## Issues Encountered

- Considerable scratch-script numerical verification (outside the committed code, in the session scratchpad) was required to confirm the null-limit behavior before writing the note and tests — this is standard "verify before deriving into the note" diligence (D-11: sympy/numeric verification never generates, but here a numeric spot-check was needed to catch a plan-level test-expectation error before it became a silently-wrong pinned contract). No blocking issues; resolved via the Rule-1 deviation above.

## Known Stubs

None. All four exports are fully implemented, tested, and pass the full suite (including the Phase-1 RNG chokepoint and the import-purity gate).

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- Plan 02-04 (region proposition + classifier) now has both estimator biases available as dimensionally-comparable per-period objects: `iv_bias`/`bias_by_case` (Lemma 2) and `ssm_pseudo_true_bias` (Lemma 4) — both return `{"mean_bias", "cyclical_bias"}`. The unit-DC-gain finding (mean biases identical) is a ready-made building block for the "agree because they share a bias" region.
- Phase 5's SSM estimator (EST-03) and Phase 6's tiny MC can assert directly against `ssm_system_matrices`/`steady_state_kalman`/`ssm_filter_weights`/`ssm_pseudo_true_bias` per the interfaces pinned in this plan.
- Git-history gate still clear: `git log --diff-filter=A -- dgp/ estimators/` (excluding `__init__.py`) returns empty.

---
*Phase: 02-theory-algebra-note-executable-equations*
*Completed: 2026-07-08*

## Self-Check: PASSED

All 3 created/modified key files exist on disk; all 3 task commits (4b30edd, 210ed9f, cf41195) present in git history; full pytest suite (64 tests) passes including the Phase-1 RNG chokepoint and the theory import-purity gate.
