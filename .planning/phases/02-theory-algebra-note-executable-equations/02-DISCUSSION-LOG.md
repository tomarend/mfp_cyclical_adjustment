# Phase 2: Theory — Algebra Note + Executable Equations - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-07-07
**Phase:** 02-theory-algebra-note-executable-equations
**Areas discussed:** Proposition depth / SSM tractability; Tornqvist closed form scope; Note format & verification; equations.py API & parameterisation; Bias metric; ρ-handling; Case-boundary conventions; CQST cross-referencing

---

## Proposition depth / SSM tractability

### SSM bias derivation depth

| Option | Description | Selected |
|--------|-------------|----------|
| Steady-state pseudo-true bias | Population bias at the steady-state Kalman gain under the misspecified no-margin-state model (MNZ-literature standard) | ✓ |
| Qualitative sign result only | Sign + comparative statics only; proposition becomes a sketch | |
| Full closed-form attempt first | Exact finite-T smoother bias, fall back if intractable | |

### Stripped-down model size

| Option | Description | Selected |
|--------|-------------|----------|
| Two inputs: K + composite variable | Smallest model where capital intensity appears | |
| Three inputs: K, L, M as in the doc | Exact production function the DGP will implement | ✓ |
| One composite input + K extension | Two passes through the algebra | |

**Notes:** User chose the non-recommended three-input option — priority is an exact (not approximate) Phase-4 identity test between DGP contamination and theory.equations.

### MSE-dominance comparison

| Option | Description | Selected |
|--------|-------------|----------|
| Bias² analytic + variance where closed-form | Sign regions analytic; dominance formula includes IV asymptotic variance; SSM variance left to the tiny MC | ✓ |
| Squared-bias comparison only | Variance treated as second-order | |
| Full MSE with variance for both | Requires SSM misspecification variance — hardest object in the phase | |

### Margin-sign convention

| Option | Description | Selected |
|--------|-------------|----------|
| Sign-general algebra | Derive for γ of either sign; countercyclical as lead prose example | ✓ |
| Fix countercyclical, note symmetry | Shorter, but the symmetry claim needs proof anyway | |

---

## Tornqvist closed form — in or out of Phase 2

| Option | Description | Selected |
|--------|-------------|----------|
| Yes — derive in Phase 2 | Tornqvist-survival expectation in the note + equations.py; HARN-05 only imports | ✓ |
| No — defer to Phase 5 | Smaller Phase 2 but theory work leaks into the simulation phase | |
| Approximate bound only | Bound sufficient for the >80% scope gate | |

---

## Note format & verification

### Format

| Option | Description | Selected |
|--------|-------------|----------|
| Markdown with LaTeX math | Renders on GitHub/VS Code, diffs cleanly; .tex at Phase-6 paper stub | ✓ |
| LaTeX (.tex) from the start | Journal-ready immediately; adds TeX toolchain | |
| Both: .md source + pandoc export | Extra moving part | |

### Length discipline

| Option | Description | Selected |
|--------|-------------|----------|
| Two-page main result + appendix | Proposition + cases in ~2 pages; derivations in appendix of same file | ✓ |
| Strict two pages total | Referee-style gaps | |
| As long as needed | Risks becoming a paper chapter early | |

### Sympy verification

| Option | Description | Selected |
|--------|-------------|----------|
| Yes — verify key closed forms | Hand-derive first; sympy-verify contamination, IV plim, Tornqvist as pytest tests | ✓ |
| No — hand derivation only | Slip surfaces three phases later | |
| Sympy-first derivation | Inverts the epistemics | |

---

## equations.py API & parameterisation

### API shape

| Option | Description | Selected |
|--------|-------------|----------|
| Pure functions + local TheoryParams | Stateless functions, frozen dataclass inside theory/; no config/dgp/estimators imports | ✓ |
| Functions consume Phase-1 Config directly | Couples theory to run-time config schema | |
| Class-based TheoryModel | Stateful-looking for pure algebra | |

### Mandatory exports (multi-select — all four chosen)

| Option | Selected |
|--------|----------|
| Cost shares + contamination term | ✓ |
| IV plim + SSM pseudo-true bias by case | ✓ |
| Tornqvist survival fraction | ✓ |
| Region classifier function | ✓ |

### Vectorisation

| Option | Description | Selected |
|--------|-------------|----------|
| NumPy-broadcastable | Scalars or arrays; grids in one call | ✓ |
| Scalars only | Sweeps loop in Python | |

---

## Bias metric — what object is "biased"?

| Option | Description | Selected |
|--------|-------------|----------|
| Adjusted-TFP growth bias + cumulation corollary | Per-period population bias as primary; corollary maps to deceleration object; β plim as lemma | ✓ |
| IV coefficient β plim only | Leaves the TFP-series implication informal | |
| Deceleration object directly | Drags sample windows into timeless algebra | |

---

## ρ-handling in the proposition

| Option | Description | Selected |
|--------|-------------|----------|
| ρ=0 baseline + additive ρ term | Cases stated at ρ=0 (harness-aligned); ρ contribution derived as separate additive plim term | ✓ |
| Fully joint 5-parameter statement | Unreadable region statements | |
| ρ relegated to a remark | Under-delivers on THRY-02 | |

---

## Case-boundary conventions in the classifier

| Option | Description | Selected |
|--------|-------------|----------|
| Continuous diagnostics + canonical corners | Continuous bias/sign/dominance surfaces everywhere; discrete labels at κ=0.99, κ=0, δ=0.5 | ✓ |
| Hard thresholds | Conventions the algebra doesn't supply | |
| Labels only | Throws away the surface E_map needs | |

---

## CQST notation & equation cross-referencing

| Option | Description | Selected |
|--------|-------------|----------|
| CQST notation + inline eq. cross-refs | Cite eq. 18, eq. 21, Table 2, App. C.1 at point of use | ✓ |
| Self-contained + one mapping table | Extra indirection for referees | |

---

## Claude's Discretion

- Internal organisation of note and equations.py (module layout, lemma numbering)
- Sympy test granularity beyond the three named expressions
- Cumulation corollary: formal corollary vs worked remark
- ASCII parameter naming consistent with config.yaml keys

## Deferred Ideas

- SSM misspecification variance (full-MSE boundary) — v2
- .tex note version — Phase 6 paper stub
- Interior thresholds / region_map.py lookup — v2 E_map
- Correlated-UC (MNZ) algebra — v2
