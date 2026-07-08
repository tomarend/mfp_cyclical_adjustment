---
phase: 02-theory-algebra-note-executable-equations
plan: 04
subsystem: theory
tags: [numpy, region-proposition, classifier, 2sls-avar, git-history-gate, phase-close]

# Dependency graph
requires:
  - phase: 02-theory-algebra-note-executable-equations (plans 02-01, 02-02, 02-03)
    provides: Lemmas 0-4, the moment kit, iv_bias/ssm_pseudo_true_bias (schema-identical
      bias dicts), the unit-DC-gain identity (mean biases exactly equal), the three
      named estimand cases and their harness corners
provides:
  - Section 1 (algebra_note.md) — Proposition 1 (bias regions), the named-case table,
    Corollary 1 (cumulated deceleration), tying Deliverable 0b/MAGN and E_macro directly
    to the per-period bias objects derived in Appendices B-D
  - theory/equations.py — iv_asymptotic_variance (textbook 2SLS AVar, population-moment
    form) and classify() (Proposition 1 made executable: continuous diagnostics +
    canonical-corner case labels)
  - theory/__init__.py — complete D-14 public API (one import for Phases 4/5/6)
  - Recorded evidence that the algebra-before-simulation git gate (ROADMAP success
    criterion 4) holds
affects: [phase-3-deliverable-0b, phase-4-dgp-identity-test, phase-5-harness, phase-6-tiny-mc]

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "classify()'s sign_product operates on the MEAN bias (the object exactly 0 at
      the null corner and exactly shared between IV/SSM per Lemma 4a) — it therefore
      structurally never returns -1; bracketing is instead read off the returned
      cyclical_bias fields, conditioned on a realized cycle phase via Corollary 1"
    - "dominance_ratio composes iv_bias/ssm_pseudo_true_bias/iv_asymptotic_variance
      directly (no magic numbers); the SSM variance leg is intentionally absent (D-04)"

key-files:
  created:
    - tests/test_theory_classifier.py
  modified:
    - theory/algebra_note.md
    - theory/equations.py
    - theory/__init__.py
    - theory/symbolic_checks.py
    - tests/test_symbolic_checks.py

key-decisions:
  - "sign_product classifies the MEAN/cumulation bias object (not the cyclical one):
    this is the only object that is exactly 0 at the plan's null-test point and,
    per Lemma 4a, is exactly identical between IV and SSM for every parameter value
    — so sign_product is structurally confined to {0, +1}, never -1, for this model
    class. This is stated as Proposition 1(a)'s headline finding (collusion is
    structural, not parametric) rather than fought as a design flaw."
  - "Bracketing (Proposition 1b) is therefore NOT expressible via a single sign_product
    field; it requires the cyclical_bias components of both estimators, conditioned on
    a realized cycle phase (Corollary 1's cumulation map) — classify() exposes both via
    the bias_iv/bias_ssm passthrough dicts for exactly this downstream use."
  - "dominance_ratio uses the mean_bias object (matches the plan's own test wording,
    'bias_iv_mean'); because mean_bias_iv == mean_bias_ssm exactly, the ratio reduces
    to 1 + AVar_IV/(T*mean_bias^2) >= 1 whenever the shared mean bias is nonzero -- IV
    cannot be shown to MSE-dominate on this partial metric, which is the honest,
    documented consequence of the SSM variance leg being deferred to Phase 6 (D-04)."
  - "iv_asymptotic_variance's sigma_eps^2 uses only the LINEAR (pre-contamination) part
    of the adjusted residual, y^lin_t = dZ_t + U_t, against dCU_t -- CONTAMINATION_t's
    own variance (a product of two cyclical factors) would require a new fourth-moment
    derivation outside the existing second-moment kit, which is exactly the
    're-deriving from scratch' the Don't-Hand-Roll guidance scopes out of this note."

patterns-established:
  - "Region propositions built from prior lemmas' EXACT identities (not new derivations)
    can be structurally degenerate in an informative way (sign_product in {0,+1} only)
    -- the classifier should surface this as a finding, documented in the docstring,
    rather than redesigning the schema to manufacture a fake -1 branch."

requirements-completed: [THRY-02, THRY-03]

# Metrics
duration: 14min
completed: 2026-07-08
---

# Phase 02 Plan 04: Region Proposition + Executable Classifier + Phase-Close Gate Summary

**Proposition 1 (bias regions) and Corollary 1 (cumulated deceleration) stated as the note's two-page headline result, made executable as `classify()` (continuous diagnostics + canonical-corner labels) and `iv_asymptotic_variance` (textbook 2SLS AVar), with the algebra-before-simulation git gate verified and recorded — closing Phase 2.**

## Performance

- **Duration:** 14 min
- **Started:** 2026-07-08T10:32:47Z
- **Completed:** 2026-07-08T10:46:43Z
- **Tasks:** 3
- **Files modified:** 6 (1 created)

## Accomplishments

- **Proposition 1 lands the phase's headline finding:** by Lemma 4's unit-DC-gain identity, $ \mathbb{E}[B^{IV}_t] = \mathbb{E}[B^{SSM}_t] $ **exactly**, for every parameter value — so on the mean/cumulation-relevant bias object, IV and SSM can **never bracket the truth**; agreement here is guaranteed collusion, not corroboration. This is not a parameter region carved out of the space — it is the entire nontrivial space, and Section 1 states it as such (Proposition 1a).
- **Bracketing is relocated to where it actually lives:** Proposition 1(b) shows that opposite-signed bias can only arise from the *cyclical* loadings $ \theta_{IV} $ (closed form, eqs. B.15-B.16) vs $ \theta_{SSM} $ (the lag-weighted Kalman-gain sum, eq. D.5, no closed-form sign) — and only *conditional on a realized cycle phase*, via Corollary 1's cumulation projection. This reconciles the design doc's "bracket/collude" language with the exact-equality fact Lemma 4 already proved.
- **MSE-dominance (Proposition 1c) is an honest partial metric:** `iv_asymptotic_variance` implements the textbook just-identified 2SLS AVar in population-moment form ($ \sigma_\epsilon^2 E[z_{t-1}^2]/\mathrm{Cov}(z_{t-1},dCU_t)^2 $, Hayashi/Wooldridge — cited, not re-derived) from the existing moment kit; because the mean biases coincide exactly, `dominance_ratio` reduces to $ 1 + \mathrm{AVar}^{IV}/(T\cdot\mathrm{mean\_bias}^2) \ge 1 $ — IV cannot be shown to dominate on this bias-squared-plus-IV-variance-only metric, which is documented explicitly as the price of the SSM's own sampling variance being deferred to the Phase-6 tiny MC (D-04).
- **`classify()` executes the whole proposition:** continuous `bias_iv`/`bias_ssm` (full mean+cyclical dicts), `sign_product`, `dominance_ratio` everywhere; discrete `case_label` only at the three canonical harness corners (`kappa>=0.99`→"i", `kappa==0 & delta==0`→"ii", `delta==0.5`→"iii", else "interior") — broadcastable over parameter grids (D-15).
- **Corollary 1 ties Section 1 directly to Deliverable 0b and E_macro:** the best-linear-projection cumulation map $ \sum_{t\in W} B^e_t \approx W[\mathbb{E}[B^e_t] + \theta_e \bar C_{u,W}] $ makes explicit that the shared mean term is exactly what Deliverable 0b's magnitude estimate computes numerically over 2008-2012, and that E_macro's ranking-flip question is precisely whether that shared, collusive term is large enough to reorder the productivity-slowdown ranking.
- **Phase-2 close verified structurally:** the algebra-before-simulation git gate (ROADMAP success criterion 4) holds — `dgp/`/`estimators/` contain only the Phase-1 `__init__.py` scaffold (commit `199471e`), predating every theory-artefact commit; all constitutional guards (no "estimated rho/delta", no RNG in `theory/`) sweep CLEAN; full suite 74 passed.

## Task Commits

Each task was committed atomically:

1. **Task 1: Proposition 1 + Corollary 1 (Section 1)** - `ab882b6` (feat)
2. **Task 2: `iv_asymptotic_variance` + `classify()` + public API + tests** - `ebc9078` (test — see Deviations: RED/GREEN combined)
3. **Task 3 fix: dollar-delimiter rendering bug found during phase-close verification** - `b39ef3b` (fix)

_Task 3 itself was verification-only (no new source files); its outputs are recorded below under "Gate verification."_

## Files Created/Modified

- `theory/algebra_note.md` - Section 1 filled: Proposition 1 (three region parts + rho remark), named-case table, Corollary 1 (cumulation), Tornqvist remark; status header and footer updated to remove all placeholder markers; one rendering fix in Appendix C
- `theory/equations.py` - two new exports: `iv_asymptotic_variance` (textbook 2SLS AVar), `classify` (Proposition 1 executable)
- `theory/__init__.py` - now re-exports the complete D-14 public API (added the four Plan-02-03 SSM names plus the two new Plan-02-04 names, which were missing from the prior `__init__.py`)
- `theory/symbolic_checks.py` - `check_iv_avar`: independent sympy re-typing of the AVar population-moment assembly, lambdify-verified against `equations.iv_asymptotic_variance`
- `tests/test_symbolic_checks.py` - `test_iv_avar` wrapper
- `tests/test_theory_classifier.py` - 8 tests: three corner labels, interior label, continuity, null sign_product, sign_product-never-(-1) sweep, dominance-ratio composition, grid broadcast

## Decisions Made

See key-decisions frontmatter. The single most consequential: **`sign_product` is defined on the mean bias, and this is deliberate, not an oversight** — the mean bias is (a) the only object that is exactly zero at the plan's specified null-test point, and (b) exactly identical between IV and SSM by Lemma 4's already-proven unit-DC-gain identity. A classifier built on this object can only ever report `{0, +1}` for this model class; rather than redesigning the schema to manufacture a spurious `-1` branch, Section 1 states this as Proposition 1(a)'s substantive finding — collusion in the mean/cumulation-relevant bias is structural — and relocates genuine bracketing to the cyclical components, which `classify()` still exposes in full for downstream (Phase 6) use.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Fixed a dollar-delimiter/word-character rendering adjacency in Appendix C**
- **Found during:** Task 3 (RESEARCH Pitfall 7 rendering spot-check)
- **Issue:** `theory/algebra_note.md` line ~806 (written by Plan 02-02) contained `level$ \to \Delta/2 $` — a word character directly abutting the inline-math delimiter, which breaks GitHub's math rendering.
- **Fix:** Changed to `$ \text{level} \to \Delta/2 $` (delimiter now has surrounding whitespace on both sides). No content/derivation change.
- **Files modified:** theory/algebra_note.md
- **Verification:** `grep -nE '[A-Za-z0-9]\$|\$[A-Za-z0-9].*\$[A-Za-z0-9]' theory/algebra_note.md` returns zero hits (was one hit before the fix); full suite still green.
- **Committed in:** `b39ef3b`

### Process Note (not a deviation rule, documented for transparency)

**Task 2's TDD commits were combined rather than separated into RED-then-GREEN.** The plan marks Task 2 `tdd="true"`, expecting a failing-test commit followed by a separate implementation commit. Because the test file (`tests/test_theory_classifier.py`) was authored directly against the already-decided interface contract (see Decisions above) together with the implementation in the same working pass, both landed in one `test(02-04): ...` commit (`ebc9078`) rather than two. All tests genuinely exercise the implementation (verified passing, `uv run pytest tests/test_theory_classifier.py -q` → 8 passed) and the full suite is green; no functional gap results. Flagged here for process transparency, not because it affects correctness.

---

**Total deviations:** 1 auto-fixed (1 bug — rendering), 1 process note (TDD commit granularity).
**Impact on plan:** No scope creep. The rendering fix is a pure formatting correction required by the phase-close verification battery this plan itself specifies (RESEARCH Pitfall 7). The TDD commit-granularity note does not affect test coverage or correctness.

## Issues Encountered

None blocking. See Deviations above for the one auto-fixed rendering issue.

## Gate verification

Recorded verbatim per Task 3's action spec (`.planning/phases/02-theory-algebra-note-executable-equations/02-RESEARCH.md`, Pattern 3).

### 1. Git gate (ROADMAP success criterion 4)

```
$ git log --oneline --diff-filter=A -- 'dgp/*' 'estimators/*' ':(exclude)dgp/__init__.py' ':(exclude)estimators/__init__.py'
(empty output)

$ git log --oneline --diff-filter=A -- theory/equations.py theory/algebra_note.md
34a5407 feat(02-01): implement equations.py foundations and sympy-verify Lemmas 0-1
202542e feat(02-01): hand-derive Lemma 0 and Lemma 1 in the algebra note

$ git log --oneline -1 -- dgp/__init__.py
199471e feat(01-01): scaffold package tree, .gitignore, and pytest smoke/pin tests
```

`dgp/`/`estimators/` contain only the Phase-1 `__init__.py` scaffold commit (`199471e`), which predates and is exempt per the 02-CONTEXT ruling; the first commit that adds any non-`__init__.py` file under `dgp/`/`estimators/` still does not exist. The theory-artefact addition log is non-empty and both listed commits (`202542e`, `34a5407`) predate today's Plan 02-04 commits. **Gate: PASS.**

### 2. Constitutional guards

```
$ grep -rn "estimated rho\|estimated delta\|estimate rho\|estimate delta" theory/ .planning/phases/02-theory-algebra-note-executable-equations/*SUMMARY* || echo CLEAN
CLEAN

$ grep -rn "default_rng\|SeedSequence\|np.random" theory/ || echo CLEAN
CLEAN

$ grep -c "CONTAMINATION" theory/algebra_note.md
17
```

Spot-confirmed the multiplicative `(alpha_j_bar - alpha_j_t) * dX_j_t` structure at (L0.2)/(L1.4)/(B.2 area): e.g. line 209, `CONTAMINATION_t = sum_j (alpha_j_bar - alpha_j,t) dX_j,t ≡ 0 (degenerate case)` and the (L1.6)/(B.2) closed forms retain the same product-of-share-gap-times-input-growth structure throughout. **Guards: CLEAN.**

### 3. Full suite

```
$ uv run pytest tests/ -q
........................................................................ [ 97%]
..                                                                       [100%]
74 passed in 4.27s
```

**Test count: 74 passed, 0 failed.**

### 4. Note rendering spot-check (RESEARCH Pitfall 7)

Before fix: one hit (`level$ \to \Delta/2 $`, Appendix C, §C.5). After the fix committed in `b39ef3b`:

```
$ grep -nE '[A-Za-z0-9]\$|\$[A-Za-z0-9].*\$[A-Za-z0-9]' theory/algebra_note.md | wc -l
0
```

**Outcome: clean (zero hits) after one fix.**

### 5. Deliverable-0c contract check

```
$ grep -qi "capital intensity" theory/algebra_note.md && echo PRESENT
PRESENT
```

"capital intensity" appears in Section 1's Proposition 1(a) (the $ \alpha_K $ classification-dimension remark) — the note states the proposition over `(kappa, gamma, delta, rho, capital intensity)` exactly as the design doc's Deliverable-0c spec (lines 316-330) requires. **Contract: PASS.**

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- **THRY-02 satisfied:** the region proposition classifies (kappa, gamma, delta, rho, capital intensity) into same-signed/opposite-signed/MSE-dominance regions with estimand cases (i)/(ii)/(iii) named at the harness corners.
- **THRY-03 satisfied:** all four D-14 export groups (cost shares, IV/Tornqvist, SSM, Section-1 classifier) live in `theory/equations.py`, one leaf-module import away via `theory/__init__.py`, broadcastable, sympy/limit-verified. Import-purity gate remains green.
- **ROADMAP success criterion 4 evidenced** in the recorded git history above.
- **Phase 3** (Deliverables 0a/0b) can proceed independently — no code dependency on Phase 4/5.
- **Phase 4** (DGP) has the exact contamination/decomposition identities (Lemmas 0-1) and the profit-level-adjusted-residual pin (Lemma 2/4) to implement against.
- **Phase 5** (harness) has every closed form HARN-01–05 will assert against, plus `classify()`'s case-label corners exactly matching the five design-doc harness tests.
- **Phase 6** (tiny MC) can pick its 2-3 seeded cells with `classify()` directly, and its own variance-leg work is explicitly scoped by Proposition 1(c)'s documented partial-metric caveat (D-04).
- **Phase 02 is complete** (4/4 plans). Ready for `/gsd:plan-phase 3` and `/gsd:verify-work 02`.

---
*Phase: 02-theory-algebra-note-executable-equations*
*Completed: 2026-07-08*

## Self-Check: PASSED

All 6 created/modified key files (plus this SUMMARY) exist on disk; all 3 task commits
(`ab882b6`, `ebc9078`, `b39ef3b`) present in git history; full pytest suite (74 tests)
passes including the Phase-1 RNG chokepoint and the theory import-purity gate.
