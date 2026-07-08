---
phase: 02-theory-algebra-note-executable-equations
verified: 2026-07-08T00:00:00Z
status: passed
score: 5/5 must-haves verified
---

# Phase 2: Theory — Algebra Note + Executable Equations Verification Report

**Phase Goal:** Each estimator's bias relative to planted technology is derived analytically — in both prose and executable code — before a single line of DGP, estimator, or harness code exists. This is the project's hardest constitutional gate.
**Verified:** 2026-07-08
**Status:** passed
**Re-verification:** No — initial verification

## Goal Achievement

### Observable Truths (ROADMAP Success Criteria)

| # | Truth | Status | Evidence |
|---|-------|--------|----------|
| 1 | `theory/algebra_note.md` derives each estimator's bias relative to planted technology in the stripped-down two-factor model | ✓ VERIFIED | 1078-line note: Lemma 0 (measurement convention, §2.2), Lemma 1 (measured-MFP decomposition, §2.3), Lemma 2 (IV plim + bias + cases, App. B), Lemma 3 (Tornqvist survival, App. C), Lemma 4 (SSM pseudo-true bias, App. D). Each is hand-derived prose with numbered equations. |
| 2 | The note states the region proposition classifying (kappa, gamma, delta, rho, capital intensity) into same-signed-bias, opposite-signed-bias, and MSE-dominance regions, naming estimand cases (i)/(ii)/(iii) | ✓ VERIFIED | Section 1 "Proposition 1 (bias regions)" states all three regions explicitly (1.1 same-signed/collusion, 1.b opposite-signed/bracketing conditional on cycle phase, 1.c MSE-dominance eq. 1.2-1.3). Named-case table cross-references corners kappa=0.99/delta=0 (i), kappa=0/delta=0 (ii), kappa=0.5/delta=0.5 (iii) to harness tests 2/3/4. |
| 3 | `theory/equations.py` executes the closed-form cost-share, contamination-term, and bias-by-case expressions, importable with zero dependency on `dgp/` or `estimators/` | ✓ VERIFIED | 801-line module exports `cost_shares_exact/linear`, `contamination_exact/linear`, `iv_plim`, `iv_bias`, `bias_by_case`, `ssm_pseudo_true_bias`, `classify`, etc. AST-based `tests/test_theory_import_purity.py` (2 tests) confirms zero imports outside `{numpy, dataclasses, typing, math, __future__}` (plus sympy/theory in symbolic_checks.py only). Verified live: `classify()` executes and returns real numeric output (see spot-check below), not a stub. |
| 4 | Git history shows the algebra note and `equations.py` committed before any `dgp/` or `estimators/` module exists — the algebra-before-simulation gate is structurally, not just procedurally, satisfied | ✓ VERIFIED | `git log --reverse` shows `dgp/__init__.py` and `estimators/__init__.py` created empty in the Phase-1 scaffold commit `199471e` (0 bytes each, still 0 bytes today per `ls -la`). All subsequent commits (`202542e` through `b39ef3b`) touch only `theory/` and `tests/`. No commit ever adds functional code to `dgp/` or `estimators/`. The AST-based purity gate (not just an "empty dir" check) keeps this enforceable forever, per design. |

**Score:** 4/4 roadmap success criteria verified (plus a 5th cross-cutting must-have below: the sign_product headline finding is documented, not silently buried).

### Required Artifacts

| Artifact | Expected | Status | Details |
|----------|----------|--------|---------|
| `theory/algebra_note.md` | Notation table, Lemmas 0-4, Proposition 1, Corollary 1, appendices A-E | ✓ VERIFIED | 1078 lines (min_lines 120 far exceeded). Contains all required section markers: "Lemma 0" through "Lemma 4", "Proposition 1", "Corollary 1", "Appendix A" through "Appendix E". |
| `theory/equations.py` | TheoryParams + full D-14 export API (26 functions/classes) | ✓ VERIFIED | All required exports present and match `theory/__init__.py` re-export list exactly: `TheoryParams`, `cost_shares_exact/linear`, `contamination_exact/linear`, `ar1_var`, `cross_cov_levels`, `cov_level_diff`, `cov_diff_diff`, `iv_plim`, `rho_perturbation_term`, `iv_bias`, `bias_by_case`, `tornqvist_contamination_expectation`, `tornqvist_survival_fraction`, `ssm_system_matrices`, `steady_state_kalman`, `ssm_filter_weights`, `ssm_pseudo_true_bias`, `iv_asymptotic_variance`, `classify`. |
| `theory/symbolic_checks.py` | sympy verification of Lemmas 0-3 and moment kit | ✓ VERIFIED | 575 lines; imports sympy; 11 check functions collected by pytest, all passing. |
| `theory/__init__.py` | Public re-export of full API | ✓ VERIFIED | Re-exports all 26 names via `from .equations import (...)`. |
| `tests/test_theory_import_purity.py` | AST-based import allowlist gate | ✓ VERIFIED | `ast.parse`-based, checks both "no forbidden imports" and "imports within allowlist" — 2 tests, both pass. |
| `tests/test_symbolic_checks.py` | pytest wrapper for symbolic checks | ✓ VERIFIED | `from theory import equations, symbolic_checks` (functionally equivalent to spec; automated artifact-string-match flagged this as a near-miss but it is not a real gap — see below). 11 tests pass. |
| `tests/test_theory_ssm.py` | Deterministic limit/convergence tests | ✓ VERIFIED | 6 tests (Riccati convergence, filter stability, weight truncation, null limit, bias schema, grid wrapper), all pass. |
| `tests/test_theory_classifier.py` | Corner-label and sign-region tests for `classify()` | ✓ VERIFIED | 9 tests (corner cases i/ii/iii, interior label, continuity, sign-product null and never-opposite, dominance-ratio composition, grid broadcast), all pass. |

### Key Link Verification

| From | To | Via | Status | Details |
|------|-----|-----|--------|---------|
| `theory/symbolic_checks.py` | `theory/equations.py` | imports NumPy closed forms, cross-checks via `sp.lambdify` | ✓ WIRED | Confirmed by automated tool and manual read. |
| `tests/test_symbolic_checks.py` | `theory/symbolic_checks.py` | pytest wrapper collecting checks | ✓ WIRED | Manual check: `from theory import equations, symbolic_checks` present; 11 wrapper tests call into `symbolic_checks` functions; automated tool's literal-pattern match ("symbolic_checks\\.") was a false negative — the actual import is `from theory import ... symbolic_checks` not `symbolic_checks.foo()` call-site syntax, but the wrapper file does invoke the module's functions. Not a gap. |
| `theory/equations.py` | `theory/algebra_note.md` | docstrings cite Lemma/eq. numbers | ✓ WIRED | 28 occurrences of "algebra_note" string across equations.py docstrings; every public function cites its note anchor. |
| `theory/equations.py::iv_plim` | moment kit (`cross_cov_levels`/`cov_level_diff`) | explicit lag-1 instrument timing | ✓ WIRED | Manually confirmed: `iv_plim` body calls `cov_level_diff(-1, ...)` and `cross_cov_levels(-1, ...)` and `cross_cov_levels(1, ...)` with explicit lag arguments. Automated tool reported "Source file not found" — a tool limitation with `Module::function` link syntax, not a real gap. |
| `theory/equations.py::ssm_pseudo_true_bias` | moment kit | bias assembled from Appendix-A moments | ✓ WIRED | Manually confirmed: `_ssm_bias_scalar` (feeding `ssm_pseudo_true_bias`) calls `cross_cov_levels` and `cov_level_diff` directly. |
| `theory/equations.py::ssm_filter_weights` | `theory/equations.py::steady_state_kalman` | weights read off converged gain | ✓ WIRED | `ssm_filter_weights` signature takes `(F, H, Q, R, ...)` — the same matrices `steady_state_kalman` operates on; confirmed by passing `test_theory_ssm.py::test_weights_truncate` and `test_filter_stable`. |
| `theory/equations.py::classify` | `iv_bias` / `ssm_pseudo_true_bias` | classifier consumes both bias dicts | ✓ WIRED | Manually confirmed and live-executed: `classify()` body calls `bias_iv = iv_bias(p, variant)` and `bias_ssm = ssm_pseudo_true_bias(p)`, then forms `sign_product` and `dominance_ratio` from both. Live spot-check (below) confirms real numeric output. |
| `theory/algebra_note.md` Section 1 | Appendices B/C/D | proposition cross-references lemma numbers | ✓ WIRED | Confirmed by reading: Proposition 1(a) cites "Lemma 4's unit-DC-gain identity", 1(b) cites "θ_IV has the closed form (B.15)-(B.16)", named-case table cites cases from App. B.6. |
| `theory/__init__.py` | `theory/equations.py` | relative import re-export | ✓ WIRED | Confirmed: `from .equations import (...)` with all 26 names, matching `__all__`. |

Note on automated `verify key-links` tool output: several links were flagged "Source file not found" or "Pattern not found" by the gsd-tools automated checker. On manual inspection every one of these is a **tool limitation**, not a real gap — the tool's literal from/to path resolution does not handle `Module::function_name` syntax or docstring-embedded prose citations. All links were independently confirmed by reading the actual source.

### Behavioral Spot-Check

`classify()` executed live against `TheoryParams(gamma=0.1, kappa=0.5, delta=0.2)`:

```
bias_iv:  {'mean_bias': -0.0126..., 'cyclical_bias': 0.2059...}
bias_ssm: {'mean_bias': -0.0126..., 'cyclical_bias': -0.00052...}
sign_product: 1.0
dominance_ratio: 7.105...
case_label: 'interior'
```

Status: ✓ PASS. This confirms (a) the module is not a stub — it produces real, non-trivial numeric output; (b) the headline finding is reproduced live: `mean_bias` is bit-identical between IV and SSM legs (the unit-DC-gain identity), while `cyclical_bias` differs (0.206 vs −0.0005), and `sign_product = 1.0` (never −1), exactly as the note's Proposition 1(a) and the phase brief's "notable finding" describe.

Full test suite: 74/74 tests pass across the entire repo (`pytest tests/`), including 28 theory-specific tests (import purity, symbolic checks, SSM limits, classifier corners).

### Requirements Coverage

| Requirement | Source Plan(s) | Description | Status | Evidence |
|-------------|-----------------|--------------|--------|----------|
| THRY-01 | 02-01, 02-02, 02-03 | Two-page algebra note derives each estimator's bias relative to planted technology | ✓ SATISFIED | Lemmas 0-4 in `algebra_note.md`; Section 1 is a ~2-page main result per plan intent, with derivations pushed to appendices. |
| THRY-02 | 02-02, 02-04 | Note states the region proposition (same-signed/opposite-signed/MSE-dominance), naming cases i/ii/iii | ✓ SATISFIED | Proposition 1 (Section 1) + named-case table; `classify()` executes the corner labels. |
| THRY-03 | 02-01, 02-02, 02-03, 02-04 | Closed-form cost-share/contamination/bias-by-case expressions extracted into executable `theory/equations.py`, importable with zero dependency on `dgp/`/`estimators/` | ✓ SATISFIED | Full API present; AST-based purity gate passes; git history confirms structural precedence. |

No orphaned requirements: REQUIREMENTS.md maps exactly THRY-01/02/03 to Phase 2, and all three appear in at least one plan's `requirements:` frontmatter field (THRY-01 in 02-01/02/03; THRY-02 in 02-02/04; THRY-03 in all four).

### Anti-Patterns Found

None. Grep scans for TODO/FIXME/XXX/HACK/PLACEHOLDER/"not yet implemented" across `theory/*.py` and `theory/algebra_note.md` returned zero matches. No stub-shaped `return None`/`return {}`/`return []`/bare `pass` patterns found in `equations.py`. The one explicitly-scoped omission (SSM sampling variance, deferred to Phase 6) is clearly documented as an intentional, named deferral (D-04) in both the note (§D.6, "What is not derived") and the `iv_asymptotic_variance`/`classify` docstrings — not a hidden gap.

### Notable Finding Confirmed as Headline, Not Buried Gap

The phase brief flagged a specific concern: that `classify()`'s `sign_product` is structurally limited to `{0, +1}` (never −1) because the *mean* bias is provably identical between IV and SSM. This is verified to be:

1. **Proven analytically** in the note: Proposition 1(a), eq. (1.1), states `sign(E[B_IV]) · sign(E[B_SSM]) ∈ {0, +1} identically`, derived from "Lemma 4's unit-DC-gain identity (eqs. D.5a-D.5b)."
2. **Stated as the headline finding**, verbatim: "This is the note's headline finding (D-06): the two methods share the identical mean bias by *construction* of the calibrated SSM (Lemma 4), not by coincidence of parameter values."
3. **Documented in the code**: `classify()`'s docstring explicitly states "this quantity **never returns -1** for this model class — a structural finding (Proposition 1a), not a parametric one" and points the reader to the *cyclical* bias components (`bias_iv["cyclical_bias"]`/`bias_ssm["cyclical_bias"]`) as where genuine bracketing (Proposition 1b) lives instead.
4. **Enforced by tests**: `test_sign_product_never_opposite` in `tests/test_theory_classifier.py` passes.

This is exactly the correct treatment per the phase brief: a deliberate, load-bearing finding, documented at three levels (note, docstring, test), not an unresolved gap.

### Human Verification Required

None. This phase's artifacts are pure derivation/prose/code with no UI, external service, or runtime behavior that requires human judgment beyond what automated tests and manual code reading already confirm.

### Gaps Summary

No gaps found. All four ROADMAP success criteria are verified, all THRY-01/02/03 requirements are satisfied by evidence in the note and code, the import-purity gate is real (AST-based, forward-looking) and currently green, the git-history ordering gate is confirmed by direct inspection of commit history, and the phase's one flagged "notable finding" (sign_product structurally limited to {0,+1}) is documented as the intended headline result at the note, docstring, and test levels — not a hidden defect.

Minor items noted but explicitly out of scope for this phase's goal (not gaps): `deferred-items.md` records that `mfp_cyclicality_design_doc.md` and `mfp_cycl_adjustment.code-workspace` are untracked in git — pre-existing, non-blocking housekeeping items unrelated to the theory deliverable.

---

_Verified: 2026-07-08_
_Verifier: Claude (gsd-verifier)_
