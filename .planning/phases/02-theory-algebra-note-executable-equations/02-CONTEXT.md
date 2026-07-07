# Phase 2: Theory — Algebra Note + Executable Equations - Context

**Gathered:** 2026-07-07
**Status:** Ready for planning

<domain>
## Phase Boundary

Derive each estimator's bias relative to planted technology analytically — in prose (`theory/algebra_note.md`) and executable code (`theory/equations.py`) — before a single line of DGP, estimator, or harness code exists. Deliverables:

1. **`theory/algebra_note.md`** — bias derivations for the IV (CQST-style) and SSM estimators in the stripped-down two-cyclical-factor model, the region proposition over (κ, γ, δ, ρ, capital intensity) with estimand cases (i)/(ii)/(iii) named, and the Tornqvist-survival lemma.
2. **`theory/equations.py`** — closed-form cost-share, contamination-term, bias-by-case, Tornqvist-fraction, and region-classifier expressions; importable with zero dependency on `dgp/` or `estimators/`.
3. **`theory/symbolic_checks.py`** — sympy verification of the key closed forms, wired as pytest tests.
4. **Git-history gate** — algebra note + `equations.py` committed before any substantive `dgp/` or `estimators/` module exists (bare Phase-1 `__init__.py` scaffolding is already present and acceptable; no functional code may land there before this phase's commits).

**In scope:** THRY-01, THRY-02, THRY-03, plus the Tornqvist closed form that HARN-05 (Phase 5) will assert against.
**Out of scope (later phases):** any simulation, any estimator implementation, the tiny Monte Carlo (Phase 6), real-data computation (Phase 3), the `.tex` paper draft (Phase 6 stub).

</domain>

<decisions>
## Implementation Decisions

### Model & derivation depth
- **D-01: SSM bias = steady-state pseudo-true bias.** Derive the SSM's bias at the steady-state Kalman gain under the misspecified (no-margin-state) model — the population pseudo-true trend extraction, standard in the MNZ correlated-UC literature. No finite-T smoother algebra. This gives an explicit expression in (κ, γ, loadings) the tiny MC can be asserted against.
- **D-02: Full three-input model (K, L, M) as in the design doc.** The algebra note works with the exact production function `Y = Z (u_K K)^α_K (E H N)^α_L M^α_M` that the Phase-4 DGP will implement — not a two-input reduction. This makes the Phase-4 identity test (DGP contamination ≡ `theory.equations` contamination) exact, not approximate. Log-linearised throughout.
- **D-03: Sign-general γ algebra.** All derivations hold for γ of either sign (countercyclical and procyclical margin); region statements written in terms of sign products (e.g. sign(γκ)). The countercyclical case is the empirically-motivated lead example in prose. Resolves design-doc open decision 5 at the theory level — no re-derivation when Phase 4+ runs both signs.
- **D-04: MSE-dominance = bias² analytic + variance where closed-form.** Same-sign/opposite-sign regions come from pure sign algebra. The dominance boundary is an explicit formula in the closed-form biases plus the IV asymptotic variance (standard); evaluated numerically by `equations.py` on parameter grids. The SSM variance under misspecification is NOT derived; the Phase-6 tiny MC confirms the full-MSE picture.

### Tornqvist closed form (scope addition)
- **D-05: The Tornqvist-survival expectation is Phase 2 work.** The note gets a Tornqvist section/lemma: E[contamination] under two-year moving-average realised shares (α_j_t = (cs_t + cs_{t-1})/2) as a function of factor persistence (φ_μ) and γ, and the survival fraction relative to BGP-share contamination. Exported from `equations.py` so Phase 5's HARN-05 only imports — no theory work happens in the simulation phase. Rationale: the harness must assert against theory, so the theory phase must contain the expression; deriving it later would weaken the algebra-before-simulation gate.

### Proposition structure
- **D-06: Primary bias object = per-period adjusted-TFP growth bias, with a cumulation corollary.** The proposition classifies the population bias of adjusted TFP growth vs planted dZ_t (what the harness measures). A short corollary maps per-period bias to the cumulated (2008–12-style) deceleration object so Deliverable 0b and E_macro read directly off the proposition. The IV coefficient plim appears as an intermediate lemma, not the headline.
- **D-07: ρ handled as ρ=0 baseline + additive perturbation term.** Cases (i)/(ii)/(iii) and the sign regions are stated at ρ=0 (matching the harness tests); the exclusion-violation contribution of ρ ≠ 0 is derived as a separate additive term in the IV plim, showing how regions shift continuously in ρ. ρ and δ remain sensitivity ranges — never "estimated" (Constitution 6).
- **D-08: Classifier = continuous diagnostics + canonical corners.** `classify()` returns continuous quantities everywhere (bias expressions, sign products, dominance ratio) plus discrete case labels defined at the harness's canonical corner values (κ=0.99 → case i, κ=0/δ=0 → case ii, δ=0.5 → case iii). No arbitrary interior thresholds are baked into theory. E_map (v2) builds its lookup on the continuous surface.

### Note format & verification
- **D-09: Markdown with LaTeX math** (`theory/algebra_note.md`, `$…$` blocks). Renders on GitHub/VS Code, diffs cleanly. `.tex` enters only at the Phase-6 paper stub.
- **D-10: Two-page main result + derivation appendix in the same file.** The proposition, three cases, and key bias expressions fit ~2 pages; full derivation steps, the SSM pseudo-true algebra, and the Tornqvist lemma live in an appendix section. Honors the doc's brevity intent without hiding steps.
- **D-11: Sympy verifies, hand derivation drives.** Derivations are done by hand in the note (the note is the source of truth); `theory/symbolic_checks.py` sympy-verifies the contamination term, the IV plim, and the Tornqvist expectation, wired as pytest tests. Sympy never generates the expressions.
- **D-12: CQST notation + inline equation cross-refs.** Follow CQST notation wherever the design doc does; cite their eq. 18 (CU), eq. 21 (IV regression), Table 2 (elasticities), App. C.1 (Tornqvist) inline at point of use. Supports the "residual channel their convention leaves in place" framing and speeds the Phase-6 paper stub.

### equations.py API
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

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Source specification (the equations to implement)
- `mfp_cyclicality_design_doc.md` — the source spec; implement its equations, not paraphrases. Specifically:
  - §48–130 THEORY — production function, markup/cost shares, **the contamination term (§106–130, "the key equation")**, latent factors, instrument, CU survey.
  - §189–212 Estimation pipeline + Tornqvist variant (Step 3′) — what the IV bias is a bias *of*; the Tornqvist weights D-05's lemma must handle.
  - §215–246 State-space estimator — the bivariate UC model whose misspecification (no margin state) drives the SSM pseudo-true bias (D-01); note the benchmark restriction cov(ζ,ξ)=0 that the DGP violates.
  - §29–36 Constitution 5 & 6 — case (i)/(ii)/(iii) definitions; ρ and δ are sensitivity ranges, never estimated.
  - §316–330 Deliverable 0c spec — algebra-note output contract.
  - §419–431 Harness tests — the canonical corner values (κ=0.99, κ=0, δ=0.5) that D-08's classifier labels and Phase 5 asserts.
  - §454–467 Calibration table — parameter ranges (μ_bar, γ, α_K, κ, ρ, δ, φ's, T) the region grids should span.

### Phase requirements & prior decisions
- `.planning/ROADMAP.md` §35–44 — Phase 2 goal + four success criteria (note the git-history gate, criterion 4).
- `.planning/REQUIREMENTS.md` — THRY-01, THRY-02, THRY-03 exact wording; also HARN-05 wording ("closed-form expectation imported from theory/equations.py") that motivates D-05.
- `.planning/phases/01-reproducibility-spine-data-provenance/01-CONTEXT.md` — Phase-1 decisions inherited (frozen config, layout, seven-country set D-11); `theory/` deliberately does NOT import the config layer (D-13).
- `CLAUDE.md` — stack pins (NumPy 2.5, sympy 1.14 optional, pytest 9.1.1); "Method" constraints restated (algebra before simulation; name the estimand case; multiplicative contamination).

### Benchmark paper
- CQST — Comin, Quintana, Schmitz & Trigari (2024, JEEA). Cited equations: eq. 18 (CU survey), eq. 21 (IV regression), Table 2 (elasticities), App. C.1 (Tornqvist robustness). The note follows CQST notation per D-12. No local copy staged — cross-refs are to the published paper; the design doc's THEORY section is the authoritative in-repo restatement.

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `theory/__init__.py` exists (empty) — the package slot for `algebra_note.md`, `equations.py`, `symbolic_checks.py`.
- `tests/` suite + pytest wiring from Phase 1 — `symbolic_checks.py` tests slot in alongside `test_rng_chokepoint.py` etc.
- `config/config.yaml` — parameter naming (`kappa`, `gamma`, …) that `TheoryParams` field names should mirror for a friction-free Phase-4/5 mapping (without importing it).

### Established Patterns
- Frozen-dataclass convention (Phase 1 Config) — `TheoryParams` follows the same frozen pattern.
- `tests/test_layout.py` and `tests/test_rng_chokepoint.py` show the "structural gate as pytest test" idiom — a Phase-2 analogue can assert `theory/` imports nothing from `dgp/`/`estimators/`/`config/` (enforcing D-13 and THRY-03 structurally).

### Integration Points
- **Phase 4 (DGP):** identity test asserts simulated contamination ≡ `theory.equations` contamination (ROADMAP Phase 4, criterion 3).
- **Phase 5 (harness):** HARN-01–05 assert simulated bias against D-14 exports — the harness never asserts against the simulation's own output.
- **Phase 6 (tiny MC):** uses the D-08 classifier to pick its 2–3 cells (one per case); confirms the D-04 MSE picture numerically.
- **Phase 3 (0b):** the contamination formula (D-14 export 1) is what the real-data magnitude estimate computes with CQST Table 2 elasticities.
- **Git gate:** no functional code may land in `dgp/` or `estimators/` before this phase's commits (bare `__init__.py` scaffolding already exists from Phase 1 and is acceptable).

</code_context>

<specifics>
## Specific Ideas

- The user chose the **full three-input model over a stripped two-input version** specifically so the Phase-4 identity test is exact — the algebra note and the DGP share one production function, one contamination formula.
- "Every closed form the harness uses lives in the theory phase" — the organizing principle behind D-05 (Tornqvist in Phase 2) and D-14 (mandatory exports).
- Epistemics of verification stated explicitly: hand derivation → note → code → sympy check → (later) tiny MC. Sympy never generates; the MC never defines truth.

</specifics>

<deferred>
## Deferred Ideas

- SSM variance under misspecification (full-MSE dominance boundary analytically) — v2 if E_map needs it; v1 relies on the tiny MC for the variance leg (D-04).
- `.tex` version of the algebra note — Phase 6 paper-draft stub.
- Interior case thresholds / full region lookup table (`region_map.py`) — v2 E_map, builds on the D-08 continuous surface.
- Correlated-UC (MNZ) estimator algebra — v2 alongside SSM-01; v1's SSM leg is the orthogonal-innovation benchmark only.

</deferred>

---

*Phase: 02-theory-algebra-note-executable-equations*
*Context gathered: 2026-07-07*
