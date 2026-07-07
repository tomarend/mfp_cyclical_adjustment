---
phase: 02-theory-algebra-note-executable-equations
plan: 01
subsystem: theory
tags: [sympy, numpy, growth-accounting, cost-shares, contamination, ar1-moments, import-purity]

# Dependency graph
requires:
  - phase: 01-reproducibility-spine-data-provenance
    provides: pytest structural-gate idiom (test_rng_chokepoint.py), frozen-dataclass convention, config.yaml parameter naming, theory/ package slot
provides:
  - Lemma 0 (measurement convention) — exact cyclical measured shares under the KLEMS/GOS revenue-denominator convention; degenerate true-TC case stated
  - Lemma 1 (measured-MFP decomposition) — exact identity measured_MFP = dZ + U_t + HALL_t - CONTAMINATION_t with level-vs-difference timing boxed
  - theory/equations.py — TheoryParams, cost_shares_exact/_linear, contamination_exact/_linear, bivariate-AR(1) moment kit (explicit lag argument)
  - theory/symbolic_checks.py — 6 sympy checks wired into pytest, each numerically cross-checked against equations.py at 3 fixed points
  - tests/test_theory_import_purity.py — AST-based allowlist gate keeping theory/ a leaf module forever
  - algebra_note.md section skeleton with stable anchors (Appendices B/C/D placeholders) for Plans 02-02/03/04
affects: [02-02, 02-03, 02-04, phase-3-deliverable-0b, phase-4-dgp-identity-test, phase-5-harness]

# Tech tracking
tech-stack:
  added: [sympy==1.14.0 (dev group, test-time only)]
  patterns:
    - "AST-based import-purity pytest gate (allowlist + forbidden set) for leaf modules"
    - "note anchor citations in every public docstring (Lemma/eq. number)"
    - "sympy verifies, never generates: both sides re-encoded independently, plus lambdify numeric cross-check at fixed points"

key-files:
  created:
    - tests/test_theory_import_purity.py
    - theory/algebra_note.md
    - theory/equations.py
    - theory/symbolic_checks.py
    - tests/test_symbolic_checks.py
  modified:
    - pyproject.toml
    - uv.lock
    - theory/__init__.py

key-decisions:
  - "dCU convention resolved (Open Question 1): dCU_t = beta_CU*C_u,t + nu_t (design doc's simulation approximation) so the Phase-4 identity test is exact; CQST eq. 18 cited as motivation"
  - "Design-doc sign slip corrected in Lemma 1: substituting the doc's own definitions yields measured_MFP = dZ + U + HALL - CONTAMINATION (minus, not plus); CONTAMINATION definition and (L1.6) closed form kept verbatim; boxed remark documents the correction"
  - "First-order cancellation remark flagged for Plan 02-02: HALL_t - CONTAM_t = [mu_bar/(1+mu_bar)]*B_t + O(gamma^2), so the IV-plim lemma must state which adjusted residual it analyses"
  - "cost_shares_exact computes s_K as 1-(alpha_L+alpha_M)/(1+mu) so shares sum to one identically; GOS form (alpha_K+mu)/(1+mu) verified equivalent under CRS in sympy"

patterns-established:
  - "Import purity: theory/*.py restricted to {numpy, dataclasses, typing, math, __future__}; symbolic_checks.py additionally {sympy, theory}"
  - "Moment kit with explicit integer lag argument h (negative lags via phi_b branch) — instrument timing never implicit"

requirements-completed: [THRY-01, THRY-03]

# Metrics
duration: 285min (wall clock incl. session-limit interruption; ~35min active)
completed: 2026-07-07
---

# Phase 02 Plan 01: Algebra-Note Foundations (Lemmas 0-1 + Executable Equations) Summary

**Lemma 0 (KLEMS/GOS measurement convention making contamination non-degenerate) and Lemma 1 (exact measured-MFP decomposition) hand-derived, implemented in pure-NumPy `theory/equations.py`, and sympy-verified — with an AST import-purity gate making `theory/` structurally a leaf module.**

## Performance

- **Duration:** 285 min wall clock (includes a session-limit interruption after Task 1; active execution ≈ 35 min)
- **Started:** 2026-07-07T14:25:02Z
- **Completed:** 2026-07-07T19:10:24Z
- **Tasks:** 3 (Task 3 executed as TDD: RED → GREEN)
- **Files modified:** 8

## Accomplishments

- **Lemma 0 settles Pitfall 1 by hand:** under textbook true-TC shares, CONTAMINATION ≡ 0 (degenerate case stated explicitly); under the EU KLEMS / national-accounts convention (capital compensation = gross operating surplus, revenue denominator), the exact shares are $ \alpha_{L,t} = \alpha_L/(1+\mu_t) $ etc., the capital share absorbs the cyclical margin, and the $(1+\bar\mu)^2$ linearisation deflation factor is confirmed by explicit differentiation.
- **Lemma 1 lands the decomposition exactly:** measured_MFP = dZ + U_t + HALL_t − CONTAMINATION_t, with U_t loading on ΔC_u (difference) and contamination loading on the level C_μ times input-growth differentials — the timing box RESEARCH flagged as the top silent-error mode.
- **Moment kit derived once, verified once (Appendix A):** bivariate-AR(1) level/level-diff/diff-diff cross-covariances with explicit lag argument, consumed by every later lemma (IV plim, Tornqvist, SSM).
- **Structural gates green forever:** AST-based import-purity test (theory/ imports nothing from config/dgp/estimators/...), sympy confined to the dev group, full suite 54 passed including the Phase-1 RNG chokepoint.
- **Git-history gate verified:** `git log --diff-filter=A` on dgp/ and estimators/ (excluding `__init__.py`) returns empty; theory artefacts committed first.

## Task Commits

Each task was committed atomically:

1. **Task 1: sympy dev dependency + import-purity gate** - `2e81690` (chore)
2. **Task 2: Lemma 0 + Lemma 1 in the algebra note** - `202542e` (feat)
3. **Task 3 (TDD RED): failing symbolic-check tests** - `5f91418` (test)
4. **Task 3 (TDD GREEN): equations.py + symbolic_checks.py** - `34a5407` (feat)

_No REFACTOR commit: implementation was minimal on first pass._

## Files Created/Modified

- `theory/algebra_note.md` - Source of truth: notation table (incl. adopted dCU convention), Lemma 0, Lemma 1, Appendix A moment kit, Appendix E calibration defaults, placeholder anchors for Plans 02-02/03/04 (360 lines)
- `theory/equations.py` - TheoryParams frozen dataclass; cost_shares_exact/_linear; contamination_exact/_linear; ar1_var, cross_cov_levels, cov_level_diff, cov_diff_diff — all broadcastable, docstrings cite note anchors (13 references)
- `theory/symbolic_checks.py` - 6 `check_*` functions: share linearisation, non-degeneracy (Pitfall-1 guard), sum-to-one + GOS-form equivalence, contamination identity, exact (L1.0) decomposition, moment-kit recursions; each with lambdify numeric cross-check < 1e-12
- `tests/test_theory_import_purity.py` - AST allowlist gate (two named test functions so failures name the violated rule)
- `tests/test_symbolic_checks.py` - thin pytest wrappers (6 tests)
- `theory/__init__.py` - public API re-export (relative import only)
- `pyproject.toml` / `uv.lock` - sympy==1.14.0 in `[dependency-groups] dev`

## Decisions Made

- **dCU convention (Open Question 1):** adopted $ dCU_t = \beta_{CU} C_{u,t} + \nu_t $ — the design doc's simulation approximation, implemented exactly by Phase 4; recorded in the notation table with CQST eq. 18 cited as motivation.
- **Theory-only parameters (Open Question 2):** defined in TheoryParams with Appendix-E documented defaults; `config.yaml` untouched (extended only in Phase 4).
- **s_K primary form:** `1 - (alpha_L+alpha_M)/(1+mu)` so shares sum to one identically; equivalence with the GOS form `(alpha_K+mu)/(1+mu)` under CRS is itself a sympy check.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Corrected the sign of the Lemma-1 decomposition identity**
- **Found during:** Task 2 (hand derivation of Lemma 1)
- **Issue:** The design doc (and the plan's must-have phrasing inherited from it) writes `measured_MFP = dZ + utilisation + CONTAMINATION`, but substituting the doc's own definitions (`dZ = dY − Σ α_{j,t} dX − util`; `CONTAM = Σ(ᾱ_j − α_{j,t}) dX`) yields the **minus** sign. An internally inconsistent identity is fatal in a paper whose results are sign regions.
- **Fix:** Lemma 1 states the exact identity `measured_MFP = dZ + U_t + HALL_t − CONTAMINATION_t`, keeping the doc's CONTAMINATION *definition* and the (L1.6) closed form verbatim (so all pinned code contracts — `contamination_exact`, `contamination_linear` — match the plan interface exactly). A boxed sign-bookkeeping remark documents the correction; the Hall wedge is derived exactly (`HALL_t = μ_t/(1+μ_t)·B_t`) so the decomposition is complete rather than truncated.
- **Files modified:** theory/algebra_note.md, theory/symbolic_checks.py (check_measured_mfp_decomposition verifies the corrected identity exactly)
- **Verification:** sympy asserts (L1.0) symbolically; full suite green
- **Committed in:** `202542e` (Task 2), `34a5407` (Task 3)

---

**Total deviations:** 1 auto-fixed (1 bug)
**Impact on plan:** No scope creep; all plan-pinned code contracts implemented verbatim. The correction adds one exact term (HALL_t) and one boxed remark to the note. **Material finding for Plan 02-02:** at first order the cyclical parts cancel — `HALL_t − CONTAM_t = [μ̄/(1+μ̄)]·B_t + O(γ²)` — so the raw BGP-share residual carries no first-order C_μ loading; the contamination term is exposed by time-varying profit-level adjustment or time-t-share (Tornqvist) conventions. The IV-plim lemma must state explicitly which adjusted residual it analyses (flagged in the note as a Remark).

## Issues Encountered

- Session-limit interruption after Task 1; resumed cleanly from commit `2e81690` with no rework.

## Known Stubs

The algebra note contains four *[placeholder]* sections (Main result / Proposition 1 / Corollary 1; Appendices B, C, D). These are intentional skeleton anchors mandated by this plan's Task 2 spec; each names the plan that fills it (02-02, 02-03, 02-04). No code stubs exist.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- Plan 02-02 (IV plim + Tornqvist lemma) has everything it consumes: the moment kit (A.1)-(A.5), the linearised contamination closed form (L1.6), stable note anchors (Appendices B/C), and the flagged cancellation remark (L1.7) it must address when stating which adjusted residual the IV lemma analyses.
- TheoryParams contract and export list are fixed; later plans extend, never rename.

---
*Phase: 02-theory-algebra-note-executable-equations*
*Completed: 2026-07-07*

## Self-Check: PASSED

All 7 created/modified key files exist on disk; all 4 task commits (2e81690, 202542e, 5f91418, 34a5407) present in git history; full pytest suite 54 passed.
