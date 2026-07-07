# Phase 2: Theory — Algebra Note + Executable Equations - Research

**Researched:** 2026-07-07
**Domain:** Econometric theory (growth-accounting residuals, 2SLS plim algebra, steady-state Kalman filtering, Tornqvist indices) + executable-equations tooling (NumPy, sympy, pytest structural gates)
**Confidence:** HIGH (tooling, IV algebra, Tornqvist algebra) / MEDIUM (SSM pseudo-true route, measurement-convention lemma — flagged for early derivation)

## Summary

Phase 2 is a derivation phase, not a library-integration phase. The stack question is nearly settled by Phase 1: `theory/equations.py` is a pure-NumPy leaf module (NumPy 2.5.0 already pinned and installed); the only missing dependency is **sympy 1.14.0** (verified current on PyPI, not yet in `pyproject.toml`), needed for `theory/symbolic_checks.py`. The real research payload is (a) the derivation map — the exact algebraic route to each of the five closed forms D-14 mandates, with the one genuinely load-bearing modelling decision surfaced early — and (b) the structural-gate patterns (import-purity pytest test, git-history verification command) that make THRY-03's "structurally enforced" claim true.

The single most important finding: **under textbook Cobb-Douglas cost minimisation with fully observed factor prices, cost shares are constant and CONTAMINATION_t ≡ 0.** The contamination channel only exists under the KLEMS/CQST measurement convention in which capital compensation is the ex-post residual (gross operating surplus over revenue), so the measured capital share absorbs the cyclical markup. The algebra note must open with a "measurement-convention lemma" (Lemma 0) pinning this down, because it determines every downstream closed form and the Phase-4 DGP's researcher-observables construction. The design doc implies this convention (profit share = 1 − TC/PY in DATA-03; α_j_t(γ) "perturbing the markup" in Deliverable 0b) but never states it — the note must.

Second finding: the SSM steady-state pseudo-true bias (D-01) is best implemented as a **pure-NumPy discrete Riccati fixed-point iteration** to the steady-state Kalman gain (state dim 3, deterministic, no RNG, no scipy) — this keeps D-13's NumPy-only rule intact while giving `equations.py` an exact population object the Phase-6 tiny MC can be asserted against. Everything else (IV plim, Tornqvist expectation, region classifier) is closed-form AR(1) second-moment algebra that sympy can verify symbol-for-symbol.

**Primary recommendation:** Plan the phase as (1) Lemma 0 + contamination closed form, (2) IV plim + case dispatcher, (3) SSM steady-state pseudo-true bias, (4) Tornqvist lemma, (5) region proposition + classifier, each landing simultaneously in `algebra_note.md`, `equations.py`, and `symbolic_checks.py`; add sympy to the dev group first; verify the git gate with an explicit `git log --diff-filter=A` command at phase close.

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

#### Model & derivation depth
- **D-01: SSM bias = steady-state pseudo-true bias.** Derive the SSM's bias at the steady-state Kalman gain under the misspecified (no-margin-state) model — the population pseudo-true trend extraction, standard in the MNZ correlated-UC literature. No finite-T smoother algebra. This gives an explicit expression in (κ, γ, loadings) the tiny MC can be asserted against.
- **D-02: Full three-input model (K, L, M) as in the design doc.** The algebra note works with the exact production function `Y = Z (u_K K)^α_K (E H N)^α_L M^α_M` that the Phase-4 DGP will implement — not a two-input reduction. This makes the Phase-4 identity test (DGP contamination ≡ `theory.equations` contamination) exact, not approximate. Log-linearised throughout.
- **D-03: Sign-general γ algebra.** All derivations hold for γ of either sign (countercyclical and procyclical margin); region statements written in terms of sign products (e.g. sign(γκ)). The countercyclical case is the empirically-motivated lead example in prose. Resolves design-doc open decision 5 at the theory level — no re-derivation when Phase 4+ runs both signs.
- **D-04: MSE-dominance = bias² analytic + variance where closed-form.** Same-sign/opposite-sign regions come from pure sign algebra. The dominance boundary is an explicit formula in the closed-form biases plus the IV asymptotic variance (standard); evaluated numerically by `equations.py` on parameter grids. The SSM variance under misspecification is NOT derived; the Phase-6 tiny MC confirms the full-MSE picture.

#### Tornqvist closed form (scope addition)
- **D-05: The Tornqvist-survival expectation is Phase 2 work.** The note gets a Tornqvist section/lemma: E[contamination] under two-year moving-average realised shares (α_j_t = (cs_t + cs_{t-1})/2) as a function of factor persistence (φ_μ) and γ, and the survival fraction relative to BGP-share contamination. Exported from `equations.py` so Phase 5's HARN-05 only imports — no theory work happens in the simulation phase. Rationale: the harness must assert against theory, so the theory phase must contain the expression; deriving it later would weaken the algebra-before-simulation gate.

#### Proposition structure
- **D-06: Primary bias object = per-period adjusted-TFP growth bias, with a cumulation corollary.** The proposition classifies the population bias of adjusted TFP growth vs planted dZ_t (what the harness measures). A short corollary maps per-period bias to the cumulated (2008–12-style) deceleration object so Deliverable 0b and E_macro read directly off the proposition. The IV coefficient plim appears as an intermediate lemma, not the headline.
- **D-07: ρ handled as ρ=0 baseline + additive perturbation term.** Cases (i)/(ii)/(iii) and the sign regions are stated at ρ=0 (matching the harness tests); the exclusion-violation contribution of ρ ≠ 0 is derived as a separate additive term in the IV plim, showing how regions shift continuously in ρ. ρ and δ remain sensitivity ranges — never "estimated" (Constitution 6).
- **D-08: Classifier = continuous diagnostics + canonical corners.** `classify()` returns continuous quantities everywhere (bias expressions, sign products, dominance ratio) plus discrete case labels defined at the harness's canonical corner values (κ=0.99 → case i, κ=0/δ=0 → case ii, δ=0.5 → case iii). No arbitrary interior thresholds are baked into theory. E_map (v2) builds its lookup on the continuous surface.

#### Note format & verification
- **D-09: Markdown with LaTeX math** (`theory/algebra_note.md`, `$…$` blocks). Renders on GitHub/VS Code, diffs cleanly. `.tex` enters only at the Phase-6 paper stub.
- **D-10: Two-page main result + derivation appendix in the same file.** The proposition, three cases, and key bias expressions fit ~2 pages; full derivation steps, the SSM pseudo-true algebra, and the Tornqvist lemma live in an appendix section. Honors the doc's brevity intent without hiding steps.
- **D-11: Sympy verifies, hand derivation drives.** Derivations are done by hand in the note (the note is the source of truth); `theory/symbolic_checks.py` sympy-verifies the contamination term, the IV plim, and the Tornqvist expectation, wired as pytest tests. Sympy never generates the expressions.
- **D-12: CQST notation + inline equation cross-refs.** Follow CQST notation wherever the design doc does; cite their eq. 18 (CU), eq. 21 (IV regression), Table 2 (elasticities), App. C.1 (Tornqvist) inline at point of use. Supports the "residual channel their convention leaves in place" framing and speeds the Phase-6 paper stub.

#### equations.py API
- **D-13: Pure stateless functions + local frozen `TheoryParams` dataclass.** Explicit named arguments; a small frozen dataclass defined inside `theory/` bundles (κ, γ, δ, ρ, α's, φ's) for convenience. **No import of `config/`, `dgp/`, or `estimators/`** — callers map config.yaml values in. `theory/` is a standalone, dependency-free leaf module (NumPy only).
- **D-14: Mandatory exports** (all four):
  1. Cost shares α_j_t(γ, C_μ) under cost minimisation and CONTAMINATION_t = Σ_j (α_j_bar − α_j_t)·dX_j_t — the identities the Phase-4 DGP identity-test asserts against.
  2. IV plim + SSM steady-state pseudo-true bias, with a case-(i)/(ii)/(iii) dispatcher — what HARN-01–04 assert against.
  3. Tornqvist survival fraction (function of φ_μ, γ) — what HARN-05 asserts against.
  4. Region classifier per D-08 — the proposition made executable; Phase 6's tiny MC uses it to pick its 2–3 cells.
- **D-15: NumPy-broadcastable functions.** Accept scalars or arrays, broadcast per NumPy rules, so harness tolerance checks and Phase-6 sweeps evaluate grids in one call. Sympy checks validate the scalar form.

### Claude's Discretion
- Internal organisation of the note (section order, lemma numbering) and of `equations.py` (single module vs small package under `theory/`), provided the D-14 exports and zero-dependency rule hold.
- Exact sympy test granularity beyond the three named expressions (contamination, IV plim, Tornqvist).
- Whether the cumulation corollary (D-06) is a formal corollary or a worked remark — planner/researcher judgement on rigor vs length.
- Naming conventions for parameters in code (ASCII: `kappa`, `gamma`, `delta`, `rho`, `alpha_K`, …) consistent with config.yaml keys.

### Deferred Ideas (OUT OF SCOPE)
- SSM variance under misspecification (full-MSE dominance boundary analytically) — v2 if E_map needs it; v1 relies on the tiny MC for the variance leg (D-04).
- `.tex` version of the algebra note — Phase 6 paper-draft stub.
- Interior case thresholds / full region lookup table (`region_map.py`) — v2 E_map, builds on the D-08 continuous surface.
- Correlated-UC (MNZ) estimator algebra — v2 alongside SSM-01; v1's SSM leg is the orthogonal-innovation benchmark only.
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| THRY-01 | A two-page algebra note derives each estimator's bias relative to planted technology in the stripped-down two-factor model (`theory/algebra_note.md`) | Derivation Map §1–§4 below gives the full algebraic route for both estimators (IV plim via AR(1) second-moment algebra; SSM via steady-state pseudo-true Kalman gain), plus the Lemma-0 measurement-convention finding that makes the contamination term non-degenerate. D-10 two-page-plus-appendix structure; D-09 Markdown+LaTeX (GitHub renders `$…$` natively). |
| THRY-02 | The note states the region proposition classifying (kappa, gamma, delta, rho, capital intensity) into same-signed-bias, opposite-signed-bias, and MSE-dominance regions, with estimand cases (i/ii/iii) named | Derivation Map §5: sign-product region algebra at ρ=0 baseline + additive ρ term (D-07); canonical-corner case labels (D-08); MSE boundary = analytic bias² + standard 2SLS asymptotic variance (D-04). Case definitions verified against design doc §29–36 and harness corners §419–431. |
| THRY-03 | Closed-form cost-share, contamination, and bias-by-case expressions extracted into an executable `theory/equations.py` importable with zero dependency on `dgp/`/`estimators/` | Architecture Patterns below: pure-NumPy leaf module with frozen `TheoryParams` mirroring `config.yaml` keys; AST-based import-purity pytest test (mirrors Phase-1 `test_rng_chokepoint.py` idiom); Riccati iteration in pure NumPy avoids a scipy dependency; git-history gate verification command documented. |
</phase_requirements>

## Project Constraints (from CLAUDE.md)

Actionable directives that bind this phase:

- **Algebra before simulation (HARD):** bias derived analytically before any Monte Carlo; the simulation only quantifies regions the algebra defines. This phase IS that gate — success criterion 4 (git history) makes it structural.
- **Name the estimand case:** margin results must state case (i) collinear/absorbed, (ii) convention bias, or (iii) exclusion failure — never "valid exclusion yet biased" without saying which. The D-14 dispatcher encodes this.
- **Sensitivity ranges, not estimates:** ρ and δ are swept, never "estimated" — no expression or docstring in `equations.py` may use the word "estimated" for ρ/δ.
- **Contamination is multiplicative in input growth, NOT an additive shock** — the closed form must have the Σ_j (ᾱ_j − α_j,t)·dX_j,t structure.
- **Two correlated cyclical factors (HARD):** all second-moment algebra runs on the bivariate AR(1) (C_u, C_μ) with corr(e_u, e_μ) = κ — never a single common shock.
- **Stack pins:** NumPy 2.5.0 (installed), sympy 1.14.0 (optional per CLAUDE.md, mandated by CONTEXT D-11 — must be added), pytest 9.1.1 (installed). No `np.random.seed`, no bare `default_rng` — irrelevant here (theory code is deterministic; the Phase-1 chokepoint test scans `theory/` and will fail the build if any RNG call appears).
- **GSD workflow enforcement:** file changes go through GSD commands.

## Standard Stack

### Core

| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| NumPy | 2.5.0 (pinned, installed) | All of `equations.py`: broadcastable closed forms, 3×3 Riccati iteration for the steady-state Kalman gain | Already the project pin; D-13 mandates NumPy-only for `theory/` |
| sympy | 1.14.0 (**NOT yet installed — must add**) | `theory/symbolic_checks.py`: verify contamination term, IV plim, Tornqvist expectation symbol-for-symbol | Verified current on PyPI (latest = 1.14.0, requires-python >=3.9, compatible with the project's Python 3.13.5). CLAUDE.md pre-approved this exact pin. |
| pytest | 9.1.1 (installed, dev group) | Wire symbolic checks + the import-purity structural gate as tests | Phase-1 test suite already established the idiom |

### Supporting

| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| `dataclasses` (stdlib) | — | Frozen `TheoryParams` | Mirrors Phase-1 `Config` frozen-dataclass convention |
| `ast` (stdlib) | — | Import-purity test parses `theory/*.py` import statements | In `tests/test_theory_import_purity.py` only |

### Explicitly NOT needed this phase

| Library | Why not |
|---------|---------|
| scipy (`solve_discrete_are`) | Would break D-13's NumPy-only rule for `theory/`; a ~15-line Riccati fixed-point iteration in NumPy converges to machine precision for this 3-state system (see Code Examples). scipy stays available elsewhere in the project. |
| statsmodels / linearmodels | Phase 5 estimator implementations — importing them here would violate the algebra-before-simulation spirit even though they're installed |
| matplotlib | No figures in this phase (tiny-MC figure is Phase 6) |

**Installation (one command, before any code lands):**

```bash
uv add --group dev sympy==1.14.0
```

Rationale for dev group: sympy is used only by `symbolic_checks.py` (test-time verification, D-11 "sympy verifies, hand derivation drives"); `equations.py` must import without it. Verified: sympy 1.14.0 is the current PyPI release (live query 2026-07-07), so the CLAUDE.md pin is not stale.

## Architecture Patterns

### Recommended `theory/` layout (single module, not a package)

```
theory/
├── __init__.py            # exists (empty, Phase 1); optionally re-export public API
├── algebra_note.md        # THRY-01/02 — source of truth, Markdown + $LaTeX$
├── equations.py           # THRY-03 — pure NumPy, the four D-14 export groups
└── symbolic_checks.py     # sympy verification functions (imported by tests/)
tests/
├── test_symbolic_checks.py       # thin pytest wrapper importing theory.symbolic_checks
└── test_theory_import_purity.py  # structural gate: theory/ imports nothing forbidden
```

**Why single-module `equations.py` (Claude's-discretion call, recommended):** the D-14 surface is ~10–15 functions plus one dataclass; a sub-package adds import indirection with no benefit, and a single file makes the import-purity test and the git-history gate trivially auditable. Split only if the SSM Riccati block makes the file exceed ~500 lines.

**Why the pytest wrapper in `tests/`:** `pyproject.toml` sets `testpaths = ["tests"]`. Keeping `symbolic_checks.py` as plain named functions in `theory/` (per CONTEXT deliverable list) and adding a thin `tests/test_symbolic_checks.py` that imports and asserts them keeps the pytest config untouched and matches the CONTEXT note that the checks "slot in alongside `test_rng_chokepoint.py`". Do NOT name it `theory/test_*.py` — pytest won't collect it under current config and it would blur the package/tests boundary.

### Pattern 1: Frozen `TheoryParams` mirroring `config.yaml` keys

**What:** A `@dataclass(frozen=True)` inside `theory/equations.py` with fields named exactly like `config/config.yaml` keys (`mu_bar`, `gamma`, `alpha_K_bar`, `kappa`, `rho`, `delta`, `phi_u`, `phi_mu`) plus theory-only parameters the config doesn't yet carry (`alpha_L_bar`, `alpha_M_bar` or equivalently just `alpha_K_bar` + a labour/materials split, utilisation loadings `b_K`, `b_E`, CU loading `beta_CU`, instrument relevance `phi_z`, innovation s.d.s `sigma_u`, `sigma_mu`, `sigma_z_noise`).
**When to use:** convenience bundling only — every public function ALSO accepts explicit named scalars/arrays (D-13/D-15), with `TheoryParams` as an optional container.
**Watch:** the DGP/harness phases will map `Config` → `TheoryParams` at the call site; `theory/` never imports `config/`. Field-name parity is the friction reducer, verified by eyeball, not by import.

### Pattern 2: Import-purity structural gate (enforces D-13 / THRY-03)

**What:** AST-parse every `theory/*.py`, collect top-level imported package names, assert they lie in an allowlist: `{numpy, dataclasses, typing, math, __future__}` for `equations.py`/`__init__.py`, plus `{sympy}` for `symbolic_checks.py`. Forbid `config`, `dgp`, `estimators`, `harness`, `experiments`, `repro`, `data`, `deliverable0` everywhere in `theory/`.
**Why AST, not regex:** the Phase-1 chokepoint test used regex because it hunts string patterns; imports are structured and AST is exact (catches `from dgp import x`, `import dgp.core as c`, ignores comments/docstrings mentioning "dgp").
**Persistence:** this test stays green forever — unlike a "dgp/ is empty" assertion, it never needs removal in Phase 4. See Code Examples.

### Pattern 3: Git-history gate — one-time verification, not a persistent test

**What:** Success criterion 4 is about commit ordering, which a persistent pytest test cannot assert without breaking in Phase 4 (when `dgp/` legitimately gains code). Verify at phase close with:

```bash
# First commit that ADDS any non-__init__ file under dgp/ or estimators/ — must be empty output today
git log --oneline --diff-filter=A -- 'dgp/*' 'estimators/*' ':(exclude)dgp/__init__.py' ':(exclude)estimators/__init__.py'

# First commit adding the theory artefacts — must exist and predate any output of the previous command
git log --oneline --diff-filter=A -- theory/equations.py theory/algebra_note.md
```

Current state verified (2026-07-07): `dgp/` and `estimators/` contain ONLY `__init__.py` (added in Phase-1 commit `199471e` scaffold — acceptable per CONTEXT). The gate is satisfiable; record both command outputs in the phase verification document.

### Pattern 4: Broadcastable closed forms + per-point matrix computations (D-15)

**What:** Pure-algebra functions (contamination, IV plim, Tornqvist fraction, sign products) are written as plain NumPy expressions — broadcasting is free. The SSM steady-state gain is a matrix fixed-point per parameter point; it cannot broadcast natively.
**Recommended split:** `steady_state_kalman_gain(...)` operates on scalars (one 3×3 Riccati solve); `ssm_pseudo_true_bias(...)` wraps it with `np.vectorize`-style iteration (or an explicit loop over `np.broadcast(...)`) so the public API still accepts grids. Grid sizes in v1 are tiny (harness corners + Phase-6's 2–3 cells); a Python loop is fine and honest.
**Anti-pattern:** trying to vectorise the Riccati recursion across a parameter grid via stacked 3×3 einsums — premature optimisation that obscures a correctness-critical component.

### Pattern 5: Every closed form carries its note cross-reference

**What:** each `equations.py` function docstring cites the algebra-note anchor it implements (e.g. `"Implements Lemma 2 (IV plim), algebra_note.md §A.2, eq. (L2.3)"`) and the CQST equation where relevant (D-12). The Phase-4 identity test and Phase-5 harness then trace assertion → code → note → CQST in one hop.

### Anti-Patterns to Avoid

- **Deriving in sympy and transcribing to the note** — violates D-11 (sympy verifies, never generates). The note is hand-derived; `symbolic_checks.py` re-encodes both sides independently and asserts `simplify(lhs - rhs) == 0`.
- **A persistent pytest test asserting `dgp/` is empty** — breaks in Phase 4; use the one-time git verification instead (Pattern 3).
- **Additive contamination anywhere** — the closed form must be the share-gap-times-input-growth product; if any intermediate step replaces it with an additive shock "for tractability", the Phase-4 identity test becomes unprovable (Constitution 7).
- **Writing "estimated rho/delta" in any docstring, comment, or note sentence** — Constitution 6; grep for the phrase before commit.
- **`theory/` importing `config.load_config` "just to get defaults"** — D-13 hard rule; defaults live in the note's calibration table and in callers.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Symbolic identity verification | A bespoke "compare expressions numerically at random points" checker as the ONLY verification | sympy `simplify()/expand()/together()` equality checks (plus a numeric spot-check as a secondary layer) | Numeric-only checks miss branch/sign errors on measure-zero sets (e.g. κ=0 exactly, the Case-ii corner); symbolic equality is exact. sympy 1.14 handles the rational-function algebra here trivially. |
| AR(1)/bivariate-AR(1) second moments | Ad-hoc moment formulas scattered per lemma | One `theory/equations.py` helper block computing the canonical cross-covariance kit: Var(C), Cov(C_u,t, C_μ,t) = κσ_uσ_μ/(1−φ_uφ_μ), lag-h cross-covariances, and difference-moments E[ΔC_t C_t′] | Every lemma (IV plim, Tornqvist, SSM inputs) consumes the same moment kit; deriving it once, verifying it once in sympy, and reusing it kills an entire class of sign/lag errors. |
| Steady-state Kalman gain | A full Kalman filter/smoother implementation | The DARE fixed-point iteration ONLY (predict-update covariance recursion iterated to convergence) — ~15 lines of NumPy | D-01 needs only the steady-state gain and the implied trend-extraction weights, not filtering of data. A full filter is Phase-5/v2 estimator territory and would blur the theory/estimator boundary this phase exists to enforce. |
| Import-purity checking | A runtime `sys.modules` inspection hack | `ast.parse` of source files in a pytest test | Static, exact, zero import side-effects; mirrors the Phase-1 source-scan idiom. |
| 2SLS asymptotic variance formula (D-04 dominance boundary) | Re-deriving IV standard errors from scratch | The textbook just-identified IV asymptotic variance σ²_ε·E[z²]/Cov(z, dCU)² in population-moment form | Standard result (Hayashi §3 / Wooldridge §5); the note cites it and `equations.py` evaluates it from the moment kit. |

**Key insight:** every reusable quantity in this phase is a *population moment*, not data. Nothing here should touch an RNG, a dataset, or an optimizer — if a draft task needs one, the task is mis-scoped into Phase 4/5/6.

## The Derivation Map (domain findings)

This section is the researcher's route map for the note. Confidence labels reflect how mechanical vs. judgement-laden each step is. **The note itself remains the source of truth (D-11)** — these are verified derivation skeletons, not substitutes for the hand derivation.

### §0 Lemma 0 — the measurement convention that makes contamination non-zero (MEDIUM-HIGH confidence; MUST be the first derivation task)

Under Cobb-Douglas cost minimisation, factor j's expenditure is α_j·TC_t, so shares measured against *true total cost* are constant: α_j,t = α_j ∀t → CONTAMINATION_t ≡ 0. The design doc's contamination (§104–130) therefore requires the researcher's shares to have a *revenue-based denominator with residually measured capital compensation* — the EU KLEMS / national-accounts convention (capital compensation = gross operating surplus = P·Y − wL − p_M·M), which is also what makes DATA-03's profit share (1 − TC/PY) measurable. Then:

- s_L,t = wL/(P·Y) = α_L/(1+μ_t), s_M,t = α_M/(1+μ_t) — flexible-input shares deflated by the markup;
- s_K,t = 1 − (α_L+α_M)/(1+μ_t) — the capital share absorbs the cyclical margin.

With μ_t = μ̄ + γC_μ,t, first-order in γ:

- s_L,t ≈ s̄_L − a_L·γ·C_μ,t with a_L = α_L/(1+μ̄)² (similarly a_M);
- s_K,t ≈ s̄_K + (a_L + a_M)·γ·C_μ,t.

**CONTAMINATION_t ≈ [γ·C_μ,t/(1+μ̄)²]·[α_L(dX_L,t − dX_K,t) + α_M(dX_M,t − dX_K,t)]** — multiplicative in input-growth *differentials* relative to capital (consistent with harness test 3's "margin loading times input growth differential"), with capital intensity entering through the weights (1−α_K) and through the cyclicality gap between flexible inputs and the predetermined capital stock. This is the D-14 export-1 identity the Phase-4 DGP must reproduce exactly.

**Why this is the critical planning item:** if the note instead adopts "fully observed rental rate" measurement, the whole channel collapses to zero and Phases 3–6 have nothing to compute. The note must state the convention as a lemma with the CQST/KLEMS citation (their profit-share adjustment holds shares *constant at BGP values* — the convention under audit), and `equations.py`'s `cost_shares()` must implement the exact (not linearised) share formulas so the Phase-4 identity test is exact per D-02, with the linearised forms as separate clearly-named approximations used by the closed-form bias lemmas.

### §1 Measured-MFP decomposition (HIGH confidence — mechanical)

Log-differentiate the production function (D-02, exact model): dY_t = dZ_t + α_K(du_K,t + dK_t) + α_L(dE_t + dH_t + dN_t) + α_M dM_t. Researcher's residual with shares ᾱ_j over observed inputs (dK_t, dH_t+dN_t, dM_t — utilisation and effort unobserved):

measured_MFP_t = dZ_t + **U_t** + **CONTAMINATION_t**, where U_t = α_K·b_K·ΔC_u,t + α_L·b_E·ΔC_u,t (utilisation + effort terms, both loading on the *first difference* of C_u given the exponential loadings u_K = ū·exp(b_K C_u), E = Ē·exp(b_E C_u)).

Note the timing structure: U_t loads on ΔC_u,t while CONTAMINATION_t loads on the *level* C_μ,t times input-growth differentials (themselves Δ-driven). Getting level-vs-difference loadings right is where sign errors happen; the sympy check should verify this decomposition as an identity.

### §2 IV plim and the case dispatcher (HIGH confidence — standard 2SLS algebra)

Pipeline (design doc §189–198): regress measured_MFP_t on dCU_t (= β_CU·C_u,t + noise per the doc's simulation approximation — the note should flag the level-vs-difference convention of dCU and pick one consistently) instrumented by z_{t−1}, z_t = φ_z·C_u,t + δ·C_μ,t + ρ·dZ_t + η_t.

- **Lemma (plim):** plim β̂ = Cov(z_{t−1}, measured_MFP_t)/Cov(z_{t−1}, dCU_t) — expand with the moment kit; every term is an AR(1) lag-1 cross-covariance, so φ_u, φ_μ, κ enter explicitly.
- **Headline object (D-06):** per-period adjusted-TFP-growth bias B_IV,t = measured_MFP_t − β̂·dCU_t − dZ_t; population bias E[B_IV] = E[U_t] + E[CONTAM_t] − plim β̂·E[dCU_t] evaluated with the same kit — plus, more informatively, the *systematic cyclical* bias (covariance with the cycle) that drives the cumulated 2008–12 corollary.
- **ρ=0 baseline + additive ρ term (D-07):** write plim β̂(ρ) = plim β̂(0) + ρ·[Cov(dZ_{t−1}, measured_MFP_t)-type term]/Cov(z_{t−1}, dCU_t) — the exclusion-violation contribution isolates additively in the numerator because z is linear in its components.
- **Case dispatcher:** (i) κ→1: C_μ → collinear with C_u; free-coefficient β̂ absorbs the margin loading → bias→0; convention/fixed-β variant retains γ·loading bias. (ii) κ<1, δ=0: z_{t−1} orthogonal to the margin-specific component → β̂ cleans only utilisation → residual bias = contamination term. (iii) δ≠0: extra δ-proportional term in both numerator moments → bias exceeds convention bias. These match design-doc §29–36 and harness corners exactly (κ=0.99 / κ=0 / δ=0.5).
- **Free-coefficient vs convention sub-variants (EST-01):** derive both plims — the free coefficient is the plim above; the convention variant fixes β at the "true" utilisation loading, so its bias is pure contamination. HARN-02 asserts the *difference* between them.

### §3 SSM steady-state pseudo-true bias (MEDIUM confidence — the judgement-laden derivation; schedule the most time)

D-01 route, made concrete:

1. **Model (misspecified):** bivariate observation [measured_MFP_t, dCU_t]′ on state [τ_t, c_t, c_{t−1}]′; τ random walk, c AR(2), cov(ζ,ξ)=0 (design doc §215–246). Hyperparameters **calibrated/pooled, not per-cell MLE** (design doc out-of-scope list) — recommend fixing them at the values implied by the γ=0, κ=0 version of the DGP, and stating in the note that "pseudo-true" here means *pseudo-true trend extraction at calibrated hyperparameters*, not KL-minimising pseudo-true hyperparameters (the latter is a Whittle-distance optimisation with no closed form — explicitly not needed, and attempting it would blow the phase budget).
2. **Steady-state gain:** solve the discrete algebraic Riccati equation for the 3×3 predicted-state covariance P̄ by fixed-point iteration → steady-state Kalman gain K̄ (3×2). Pure NumPy, deterministic (Code Example below). Convergence is guaranteed for this detectable/stabilizable system; iterate to ‖P_{k+1}−P_k‖ < 1e−12.
3. **Trend-extraction weights:** at the steady state, the filtered trend is a fixed linear filter of the observation vector: τ̂_t = Σ_{h≥0} w_h′ y_{t−h}, with weights w_h read off (I − K̄H)F-powers (H = design, F = transition). The per-period trend-growth estimate Δτ̂_t is then a known linear filter of [measured_MFP, dCU].
4. **Bias:** substitute the *true* laws of motion (measured_MFP_t = dZ_t + U_t + CONTAM_t; dCU_t = β_CU C_u,t + ν_t) into the filter; E[Δτ̂_t − dZ_t] and its cyclical covariance follow from the moment kit — explicit in (κ, γ, loadings) as D-01 requires. The margin component has no state to live in, so the gain splits it between τ̂ and ĉ in fixed proportions — the note's "misattribution" statement.
5. **What is NOT derived:** the SSM's sampling variance under misspecification (deferred, D-04/Deferred Ideas); the note says so explicitly and the Phase-6 tiny MC carries the variance leg.

**Planning note:** step 3's infinite-sum filter weights truncate geometrically (spectral radius of (I−K̄H)F < 1); `equations.py` should compute weights to a tolerance and document the truncation — this is a population computation, not a simulation, so it stays inside the theory phase legitimately.

### §4 Tornqvist-survival lemma (HIGH confidence — clean algebra, and the scope-gate early signal)

With Tornqvist weights α^T_{j,t} = (s_{j,t} + s_{j,t−1})/2 and s_{j,t} linear in C_μ,t (Lemma 0 linearisation):

α^T_{j,t} − s_{j,t} = a_j·γ·(C_μ,t − C_μ,t−1)/2 → **CONTAM^T_t = [γ·ΔC_μ,t / 2(1+μ̄)²]·[α_L(dX_L−dX_K) + α_M(dX_M−dX_K)]** — the same input-growth bracket, with the margin-factor *level* C_μ,t replaced by ΔC_μ,t/2.

The survival fraction is a ratio of cross-moments of the bracket with C_μ,t vs ΔC_μ,t/2. With input-growth differentials loading on C_u (and ΔC_u), the AR(1) kit gives a closed form in (φ_μ, φ_u, κ); γ cancels to first order — the export should still accept γ per D-14 wording and return both the absolute expectation and the fraction. **Honest early signal:** for persistent factors (φ ≈ 0.7–0.9 per the calibration table) the level→half-difference replacement can shrink the expectation substantially; if the closed form predicts >80% reduction, that is the E_tornqvist scope-gate answer arriving in Phase 2 rather than Phase 5 — a feature of D-05, and the note should present the fraction as a function of φ over the calibrated range rather than a single number.

### §5 Region proposition + classifier (HIGH confidence given §2–§3)

- **Same-sign vs opposite-sign:** sign(E[B_IV]·E[B_SSM]) as sign products of (γ, κ, δ, ρ-perturbation, input-growth-differential sign) — pure algebra on the §2/§3 expressions, stated sign-generally per D-03.
- **MSE dominance boundary:** |B_IV|² + AVar(IV contribution) vs |B_SSM|² (variance leg deferred) — an explicit formula evaluated on grids by `classify()` (D-04, D-08).
- **`classify()` contract:** returns dict/arrays of {bias_iv, bias_ssm, sign_product, dominance_ratio, case_label}; case_label computed only at/near the canonical corners (κ≥0.99 → "i"; κ=0 ∧ δ=0 → "ii"; δ=0.5 → "iii"), everything else labelled "interior" — no invented thresholds (D-08).
- **Cumulation corollary (D-06):** per-period systematic bias × window length, conditioned on the cycle phase (a 2008–12-style downturn = sustained negative C realisations). A worked remark suffices (Claude's discretion) — a formal corollary adds notation for no additional content.

## Common Pitfalls

### Pitfall 1: Deriving contamination in a world where it is identically zero
**What goes wrong:** the note adopts textbook cost shares (true-TC denominator) and every subsequent lemma silently carries a 0.
**Why it happens:** the design doc states α_j_t = cost_j/TC_t without spelling out the residual-capital measurement that makes it time-varying.
**How to avoid:** make Lemma 0 (measurement convention, §0 above) the first task; assert non-degeneracy (∂s_K/∂μ ≠ 0) in `symbolic_checks.py`.
**Warning signs:** any derivation step where the shares drop out of the contamination expression; a sympy check that passes with γ arbitrary because both sides are 0.

### Pitfall 2: Level-vs-difference loading confusion (C vs ΔC)
**What goes wrong:** utilisation terms load on ΔC_u (growth of exp-loaded levels) while contamination loads on the level C_μ times growth differentials; mixing these flips φ-dependences and can flip region signs.
**How to avoid:** one notation table at the top of the note fixing d(·) = log-difference; the moment kit exposes level-level, level-difference, and difference-difference moments as separately named functions; sympy verifies the §1 decomposition as an identity before any plim work.
**Warning signs:** a plim expression with no (1−φ) factors anywhere, or a Tornqvist fraction independent of φ.

### Pitfall 3: Instrument timing dropped from the moments
**What goes wrong:** the pipeline instruments dCU_t with z_{t−1}; using contemporaneous moments Cov(z_t, ·) instead of lag-1 moments changes every κ- and ρ-term by a factor of φ.
**How to avoid:** the moment kit takes an explicit lag argument; the note's plim lemma displays the lag subscripts; the harness corners in Phase 5 will silently disagree otherwise.

### Pitfall 4: Scope creep from "pseudo-true" into Whittle/KL optimisation
**What goes wrong:** interpreting D-01's "pseudo-true" as KL-minimising hyperparameters turns a fixed-gain derivation into a numerical optimisation with no closed form — an unbounded task.
**How to avoid:** the note defines pseudo-true as *trend extraction at the steady-state gain of the calibrated misspecified model* (consistent with "pooled/calibrated hyperparameters, NOT per-cell MLE" in the design doc's out-of-scope list) and states the caveat in one sentence.
**Warning signs:** any task draft containing "fit", "MLE", or "optimize" inside Phase 2.

### Pitfall 5: `equations.py` accidentally growing simulation capability
**What goes wrong:** to "test" the closed forms, someone adds a small AR(1) simulator to `theory/` — violating the phase's constitutional point and tripping the Phase-1 RNG chokepoint test (which scans `theory/` for `default_rng`/`SeedSequence`).
**How to avoid:** verification in this phase is symbolic (sympy) + deterministic numeric spot-evaluation of both sides of hand-derived identities at fixed parameter points — never simulated paths. The chokepoint test is already a hard backstop.

### Pitfall 6: Exact vs linearised forms conflated across the Phase-4 identity boundary
**What goes wrong:** Phase 4's identity test asserts DGP contamination ≡ `theory.equations` contamination *exactly* (D-02); if `equations.py` only ships the first-order-in-γ forms, the identity test can only pass approximately.
**How to avoid:** export both: `cost_shares_exact(mu_t, ...)` / `contamination_exact(...)` (the identity-test targets) and `contamination_linear(...)` (the closed-form-lemma object); the note states the linearisation step and its O(γ²) remainder once.

### Pitfall 7: GitHub math rendering quirks in the note
**What goes wrong:** `$…$` inline math breaks on GitHub when it abuts word characters or contains unescaped underscores inside subscript-heavy identifiers in tables.
**How to avoid:** use `$` with surrounding spaces, `$$` display blocks for anything multi-term, and prefer `\alpha_{j,t}` over raw `alpha_j_t` inside math. Spot-check the rendered note on GitHub (or VS Code preview) once before phase close. (HIGH confidence GitHub renders `$`/`$$` LaTeX since 2022; the quirks are about delimiter adjacency.)

## Code Examples

### Steady-state Kalman gain via pure-NumPy Riccati fixed point (D-01, D-13)

```python
# theory/equations.py — population object, deterministic, no RNG, no scipy.
import numpy as np

def steady_state_kalman(F, H, Q, R, tol=1e-12, max_iter=100_000):
    """Steady-state predicted covariance P and gain K for x' = Fx + w, y = Hx + v.

    Fixed-point iteration on the discrete Riccati recursion; converges for the
    detectable/stabilizable 3-state (tau, c, c_lag) UC model used in the note.
    Implements algebra_note.md App. B step 2.
    """
    n = F.shape[0]
    P = np.eye(n)
    for _ in range(max_iter):
        S = H @ P @ H.T + R
        K = P @ H.T @ np.linalg.solve(S, np.eye(S.shape[0]))
        P_next = F @ (P - K @ S @ K.T) @ F.T + Q
        if np.max(np.abs(P_next - P)) < tol:
            return P_next, F @ K  # predicted-form gain; adjust to convention used in note
        P = P_next
    raise RuntimeError("Riccati iteration did not converge")
```

(Exact gain convention — filtered vs predicted form — must match the note's filter-weight derivation; fix it in the note first, then implement.)

### Import-purity structural gate (THRY-03, mirrors Phase-1 chokepoint idiom)

```python
# tests/test_theory_import_purity.py
import ast
from pathlib import Path

THEORY = Path(__file__).resolve().parent.parent / "theory"
ALLOWED = {"numpy", "dataclasses", "typing", "math", "__future__"}
ALLOWED_SYMBOLIC = ALLOWED | {"sympy", "theory"}  # symbolic_checks may import theory.equations
FORBIDDEN = {"config", "dgp", "estimators", "harness", "experiments", "repro", "data", "deliverable0"}

def _imports(path):
    tree = ast.parse(path.read_text())
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            yield from (a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            yield node.module.split(".")[0]

def test_theory_is_a_leaf_module():
    for py in THEORY.glob("*.py"):
        allowed = ALLOWED_SYMBOLIC if py.name == "symbolic_checks.py" else ALLOWED
        bad = set(_imports(py)) - allowed
        assert not (bad & FORBIDDEN), f"{py.name} imports forbidden package(s): {bad & FORBIDDEN}"
        assert not bad, f"{py.name} imports outside allowlist: {bad}"
```

### sympy verification pattern (D-11 — verifies, never generates)

```python
# theory/symbolic_checks.py
import sympy as sp

def check_contamination_linearisation():
    """Verify algebra_note.md Lemma 1: first-order share deviation under mu_t = mu_bar + gamma*C."""
    alpha_L, mu_bar, gamma, C = sp.symbols("alpha_L mu_bar gamma C", positive=True)
    s_L_exact = alpha_L / (1 + mu_bar + gamma * C)          # Lemma 0 share, exact
    s_L_lin = alpha_L/(1 + mu_bar) - alpha_L/(1 + mu_bar)**2 * gamma * C  # note's linear form
    residual = sp.series(s_L_exact, gamma, 0, 2).removeO() - s_L_lin
    assert sp.simplify(residual) == 0
```

```python
# tests/test_symbolic_checks.py — thin wrapper so pytest (testpaths=["tests"]) collects it
from theory import symbolic_checks

def test_contamination_linearisation():
    symbolic_checks.check_contamination_linearisation()
```

**sympy usage note (MEDIUM confidence):** do NOT reach for `sympy.stats` to represent the AR(1) processes — it has no native AR-process covariance algebra. Encode second moments as plain symbols (e.g. `E_Cu_Cmu = kappa*sigma_u*sigma_mu/(1 - phi_u*phi_mu)`) and verify the *algebraic identities between expressions*, substituting the moment kit both into the hand-derived plim and into the `equations.py` form. Secondary layer: evaluate `equations.py` (NumPy) and the sympy expression numerically at 2–3 fixed parameter points via `sp.lambdify` and assert agreement to 1e-12 — this catches transcription drift between note, sympy, and NumPy.

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Solow residual with revenue shares (Hall 1988 markup critique) | CQST (2024): profit-share level adjustment + CU-survey IV utilisation adjustment, shares held constant at BGP values | 2024 (JEEA) | The constant-share convention is exactly the audited object; the note's Lemma 0 formalises what the convention leaves behind when μ_t is cyclical |
| Correlated-UC estimated per series (MNZ 2003) | This project v1: orthogonal-innovation UC at calibrated hyperparameters; pseudo-true *trend extraction* analysis; correlated-UC deferred to v2 | project decision (CONTEXT Deferred) | The Phase-2 SSM lemma needs only the steady-state gain of the calibrated misspecified model — no MLE, no Whittle |
| Numeric-only sanity checks of derivations | sympy 1.14 symbolic verification wired as pytest gates | current | Exact verification at corner cases (κ=0, δ=0) where numeric checks are least informative |

**Deprecated/outdated:** nothing library-wise; the theory (2SLS plim algebra, DARE fixed points, Tornqvist index linearisation) is decades-stable — training-data staleness is not a risk for this phase's domain content, only for package versions (all live-verified).

## Open Questions

1. **dCU_t convention: level proxy vs growth rate.**
   - What we know: design doc gives both `dCU_t = alpha_L(...) + alpha_M(...)` (a growth-rate construction, eq. 18 route) and the simulation approximation `dCU_t = beta_CU * C_u,t + noise` (a level of the factor).
   - What's unclear: which timing convention the plim lemma should adopt — it changes lag-moment factors of φ_u.
   - Recommendation: the note picks ONE (recommend the design doc's simulation approximation, `beta_CU·C_u,t + noise`, since Phase 4 will implement exactly that) and records the choice in the notation table; the Phase-4 DGP inherits it. Resolve in the first plan task, not mid-derivation.

2. **Theory-only parameters missing from `config.yaml`** (`b_K`, `b_E`, `beta_CU`, `phi_z`, `sigma_u`, `sigma_mu`, `alpha_L`/`alpha_M` split, noise s.d.s).
   - What we know: D-13 forbids `theory/` importing config; `TheoryParams` needs these fields; config.yaml currently carries only the design-doc calibration table (§454–467).
   - Recommendation: define them in `TheoryParams` with note-documented defaults now; extending `config.yaml` is Phase-4 work (the DGP is its consumer). Do not touch `config/` in this phase.

3. **Gain convention (filtered vs predicted) and Δτ̂ vs τ̂ as the SSM output object.**
   - What we know: HARN asserts bias of adjusted TFP *growth*; the UC model's trend is a level random walk.
   - Recommendation: derive the filter weights for Δτ̂_t (first difference of the filtered trend) so the SSM bias object is dimensionally identical to the IV bias object — decide in the note before coding `equations.py`.

4. **Will the Tornqvist closed form predict >80% reduction at calibrated φ?**
   - What we know: the level→ΔC_μ/2 replacement suggests substantial expectation shrinkage at φ ≈ 0.7–0.9; CQST App. C.1 empirically found small changes — these could be reconciled by the covariance structure of the bracket term (difference-driven input growth correlates better with ΔC_μ than levels do).
   - What's unclear: the sign/size until the moment algebra is done — this is genuinely the phase's headline risk output, not a research gap to close now.
   - Recommendation: present the survival fraction as a curve over (φ_u, φ_μ, κ), not a scalar; the ZC-02 scope decision consumes it in Phase 6.

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| Python | everything | ✓ | 3.13.5 (project venv) | — |
| NumPy | `equations.py` | ✓ | 2.5.0 (pinned) | — |
| sympy | `symbolic_checks.py` (D-11) | ✗ (not in venv or pyproject) | PyPI latest = 1.14.0, verified 2026-07-07 | **None needed — install is one `uv add --group dev sympy==1.14.0`; make it the first task** |
| pytest | test wiring | ✓ | 9.1.1 (dev group) | — |
| git | history gate (criterion 4) | ✓ | repo active; dgp/estimators verified to contain only Phase-1 `__init__.py` (commit 199471e) | — |
| uv | dependency add | ✓ | 0.11.21 | — |

**Missing dependencies with no fallback:** none. sympy is missing but trivially installable; no network/API/data dependencies exist in this phase.

## Sources

### Primary (HIGH confidence)
- Project repo, live-inspected 2026-07-07: `pyproject.toml` (pins, testpaths), `config/config.yaml` + `config/__init__.py` (frozen-dataclass + naming conventions), `tests/test_rng_chokepoint.py` + `tests/test_layout.py` (structural-gate idiom; confirms chokepoint scan covers `theory/`), `git log --diff-filter=A -- dgp/ estimators/` (gate satisfiable — only `__init__.py`, commit 199471e).
- `mfp_cyclicality_design_doc.md` §19–46 (Constitution), §48–246 (THEORY: production function, contamination eq., latent factors, instrument, pipeline, Tornqvist Step 3′, SSM spec), §316–330 (0c contract), §419–431 (harness corners), §454–467 (calibration ranges) — the authoritative in-repo spec.
- PyPI JSON API, live query 2026-07-07: sympy latest = 1.14.0, requires-python >=3.9.
- Project venv, live probe: numpy 2.5.0 ✓, scipy 1.18.0 ✓, pytest 9.1.1 ✓, sympy ✗.

### Secondary (MEDIUM confidence)
- Standard econometrics results carried from stable literature (not re-fetched; decades-old, low staleness risk): 2SLS plim as moment ratio and just-identified IV asymptotic variance (Hayashi 2000 ch. 3; Wooldridge 2010 ch. 5); steady-state Kalman filter existence/convergence for detectable-stabilizable systems and DARE fixed-point iteration (Anderson & Moore 1979; Harvey 1989 ch. 3); Morley-Nelson-Zivot (2003) correlated-UC framing behind D-01's "pseudo-true trend extraction"; Hall (1988) markup/residual-share contamination logic; EU KLEMS/national-accounts convention that capital compensation is measured as the ex-post residual (gross operating surplus) — the Lemma-0 basis.
- GitHub-flavored Markdown renders `$…$`/`$$…$$` LaTeX (shipped 2022; delimiter-adjacency quirks persist) — from training knowledge, consequence-light (D-09 already locked the format).

### Tertiary (LOW confidence — flagged for the note to settle)
- The exact CQST measurement-convention details (their eq. 21 share construction and Table 2 elasticity definitions) are cited via the design doc's restatement, not the paper PDF (no local copy staged per CONTEXT). The Lemma-0 skeleton in §0 matches the design doc's own harness-test-3 wording and the DATA-03 profit-share definition, but the note author should sanity-check the (1+μ̄)² deflation factor and the residual-capital-share formula against CQST §appendix when writing D-12 cross-references.
- `sympy.stats` lacking AR-process covariance algebra — asserted from training knowledge; the recommended pattern (moments as plain symbols) sidesteps the question entirely.

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — everything live-verified against the venv, pyproject, and PyPI; only delta is one dev-group `uv add`.
- Architecture (module layout, gates, API shape): HIGH — directly extends verified Phase-1 idioms; import-purity and git-gate patterns tested against actual repo state.
- Derivation map §§0–2, 4, 5: HIGH for the algebra route (mechanical given Lemma 0); MEDIUM-HIGH for Lemma 0 itself (the design doc implies but does not state the residual-capital convention — first derivation task must confirm).
- Derivation map §3 (SSM pseudo-true): MEDIUM — the route (calibrated hyperparameters → steady-state gain → filter weights → moment substitution) is standard, but the gain convention and Δτ̂ object need a note-level decision before coding (Open Questions 3).
- Pitfalls: HIGH — each traced to a specific design-doc constraint or repo test that would catch/miss it.

**Research date:** 2026-07-07
**Valid until:** ~2026-08-06 (stable domain; only package-version claims age — sympy/NumPy pins re-checkable in one PyPI query)
