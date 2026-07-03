# Architecture Research

**Domain:** Reproducible structural-DGP Monte-Carlo econometrics package (cyclical MFP adjustment audit)
**Researched:** 2026-07-03
**Confidence:** MEDIUM-HIGH (numpy seeding API verified against official docs; DGP/estimator/harness separation and "tidy simulation" conventions verified against a 2025 methodological paper on reproducible Monte Carlo software design; domain-specific component boundaries are derived directly from the project's own design doc, which is the authoritative spec for this codebase)

## Standard Architecture

### System Overview

```
┌──────────────────────────────────────────────────────────────────────┐
│  ENTRY POINT (one seeded entry point — the only place randomness     │
│  is rooted)                                                           │
│    run.py  /  harness/run_all.py                                     │
│    - loads config/config.yaml -> Config (immutable)                  │
│    - builds master SeedSequence(config.seed)                         │
│    - spawns child seed sequences per cell / per test (keyed, not     │
│      order-dependent)                                                │
│    - writes run_manifest.json (config hash, git hash, seeds used,    │
│      package versions)                                                │
└───────────────────────────┬────────────────────────────────────────┘
                            │ Config + Generator (explicit args, no globals)
        ┌───────────────────┼────────────────────────┐
        ▼                                            ▼
┌───────────────────┐                      ┌──────────────────────┐
│  theory/           │  imported by everything below (single      │
│  - algebra_note.md │  source of truth for the closed-form math) │
│  - equations.py    │──────────────────────────────────────────┐ │
│  - symbolic_checks │                                          │ │
└───────────────────┘                                          │ │
        │ pure functions (contamination term, closed-form bias) │ │
        ▼                                                        ▼ ▼
┌───────────────────┐   Truth (planted, private)    ┌──────────────────────┐
│  dgp/              │──────────────┐                │  deliverable0/        │
│  simulate_cell(     │              │                │  0a overlap_check.py  │
│    config, rng)     │              │                │  0b magnitude_est.py  │
│  -> (Observables,   │  Observables │                │  (REAL DATA — no dgp  │
│      Truth)         │  (public)    │                │   dependency, only    │
└──────────┬──────────┘              │                │   theory/equations)   │
           │ one-way                │                └──────────────────────┘
           ▼                        │
┌───────────────────┐               │
│  estimators/        │             │
│  estimate(          │             │
│    observables, spec)│            │
│  -> Estimate         │            │
│  (IV/BGP, IV/Tornqvist,          │
│   labour-only; SSM v2)          │
└──────────┬──────────┘             │
           │ Estimate                │ Truth (private channel)
           ▼                        ▼
        ┌────────────────────────────────────┐
        │  harness/                           │
        │  run_cell() -> bias = Estimate      │
        │                     - Truth         │
        │  assert bias against theory's       │
        │  closed-form expectation            │
        │  5 tests: null, collinear-absorption,│
        │  convention-bias, exclusion-failure, │
        │  tornqvist-reduction                 │
        │  ALSO backs deliverable0/0c tiny MC  │
        └───────────────────┬────────────────┘
                            │ results, figures data
                            ▼
                    ┌───────────────┐
                    │  figures/      │  (artifacts only, no logic)
                    └───────┬───────┘
                            ▼
                    ┌───────────────────────────┐
                    │  notebooks/                │
                    │  00_design_audit.ipynb     │
                    │  — reporting layer only.   │
                    │  Imports and calls modules;│
                    │  no logic lives here.      │
                    └───────────────────────────┘
```

### Component Responsibilities

| Component | Responsibility | Typical Implementation |
|-----------|----------------|-------------------------|
| `config/` | Single source of calibration parameters, master seed, named presets (null / collinear-absorption / convention-bias / exclusion-failure / tornqvist-reduction) | One YAML/JSON file + a small typed loader (`dataclass`/`pydantic`) returning an immutable `Config` object; no module reads it directly from disk except the loader |
| `theory/` | The analytic derivation (algebra note) and the *executable* form of that derivation (closed-form cost-share, contamination-term, and bias-by-case functions) | `algebra_note.md` (prose + LaTeX) plus `equations.py` — pure, stateless functions imported by `dgp/`, `estimators/`, `deliverable0/`, and `harness/`. Optional `symbolic_checks.py` (SymPy) to mechanically verify the algebra before it is trusted |
| `dgp/` | Structural simulation: generates **Observables** (what the researcher sees) and **Truth** (planted, unobserved) from `Config` + a seeded `Generator` | `simulate_cell(config, rng) -> (Observables, Truth)`; internally implements the production function, two correlated AR(1) factors, markup/cost-share equations, CU survey, instrument — all per the design doc's THEORY section, using `theory.equations` for any formula shared with the researcher's pipeline |
| `estimators/` | The researcher's estimation pipeline: constructs the residual from **Observables only**, using the BGP-share convention (not an additive error) | `estimate(observables, spec) -> Estimate`; IV/BGP (free & convention sub-variants), IV/Tornqvist variant, labour-only IV (v1); SSM/Kalman (v2). Function signatures never accept a `Truth` object — this is enforced by never importing the `Truth` type into this package |
| `harness/` | The only component allowed to see both `Estimate` and `Truth` simultaneously; computes bias against planted truth and against theory's closed-form expectation | `run_cell(preset) -> BiasResult`; five automated tests as parametrized functions; also the shared runner reused by `deliverable0/0c`'s tiny MC and (in v2) by `experiments/` |
| `deliverable0/` | Real-data-only gates (0a, 0b) plus the glue script for 0c's tiny confirming MC | `overlap_check.py`, `magnitude_estimate.py` (no `dgp`/`estimators` dependency — real KLEMS/OECD data + `theory.equations`); `tiny_mc.py` (depends on `dgp`, `estimators`, `harness.run_cell`) |
| `experiments/` (v2) | Full parameter-grid sweeps reusing the harness runner at scale | Out of v1 scope; placeholder/README only |
| `figures/` | Output artifacts only | Matplotlib figures written by whichever module produced the result; a small `figures/style.py` for consistent styling — no analysis logic |
| `notebooks/00_design_audit.ipynb` | Readable execution/reporting layer | Imports functions from the modules above and displays results/figures in the order of the design doc's notebook scaffold; contains no DGP math, no estimator regressions, no hardcoded calibration values |

## Recommended Project Structure

```
project/
├── config/
│   ├── config.yaml              # calibration params + master seed + named presets
│   └── loader.py                # load_config(path) -> Config (immutable, typed)
├── theory/
│   ├── algebra_note.md           # the derivation; written and reviewed BEFORE any sim code
│   ├── equations.py              # pure fns: cost_share(), contamination_term(),
│   │                             #   bias_case_i/ii/iii() — imported everywhere else
│   └── symbolic_checks.py        # optional SymPy verification of algebra_note.md
├── dgp/
│   ├── factors.py                # two correlated AR(1) latent factors (C_u, C_mu)
│   ├── production.py             # Y_t, u_K,t, E_t, cost shares, markup
│   ├── instrument.py             # z_t construction
│   └── simulate.py               # simulate_cell(config, rng) -> (Observables, Truth)
├── estimators/
│   ├── types.py                  # Observables, Estimate (frozen dataclasses)
│   ├── iv_bgp.py                 # BGP-share IV (free + convention sub-variants)
│   ├── iv_tornqvist.py           # Tornqvist-weight variant
│   └── iv_labour_only.py         # deliberate-failure benchmark
│   # ssm.py deferred to v2
├── harness/
│   ├── runner.py                 # run_cell(preset) -> BiasResult; shared by tests + 0c
│   └── test_rig.py                # 5 automated tests, each asserting against
│                                   #   theory.equations closed forms, not hardcoded numbers
├── deliverable0/
│   ├── data_loaders.py            # EU KLEMS / OECD MFP / CQST-published / DLEU staging
│   ├── overlap_check.py           # 0a
│   ├── magnitude_estimate.py      # 0b
│   └── tiny_mc.py                 # 0c glue: theory + dgp + estimators + harness.runner
├── figures/
│   └── style.py                   # shared matplotlib style; output *.pdf land here
├── notebooks/
│   └── 00_design_audit.ipynb      # reporting layer only — imports the above
├── run.py                         # THE single seeded entry point (see below)
└── run_manifest.json              # written by run.py each run: git hash, config hash,
                                    #   package versions, seeds actually used
```

### Structure Rationale

- **`theory/equations.py` is the load-bearing file.** Both the "algebra before simulation" constitution rule and the "no additive error term" rule are enforced *structurally*, not just by discipline, if `dgp/` and `estimators/` are required to import the contamination-term and cost-share functions from `theory/equations.py` rather than re-deriving them inline. Two independent re-implementations of the same formula (one in the algebra note, one in the DGP) is exactly the kind of silent drift this project cannot afford — the DGP and the theory note must share code, not just share intent.
- **`dgp/` returns two objects, never one.** Splitting the simulator's return value into a public `Observables` and a private `Truth` is the single most important structural decision in this package. It makes "the estimator never sees planted truth" a type-level property (estimators/ simply never imports the `Truth` type) rather than a code-review convention that will eventually be violated under deadline pressure.
- **`harness/` is the only module with both dependencies.** It is deliberately the sole place `Truth` and `Estimate` are compared. This concentrates the "did we cheat" risk into one small, heavily-tested module instead of spreading truth-access across every experiment script.
- **`deliverable0/` splits cleanly into real-data (0a, 0b) vs. simulated (0c).** 0a/0b never touch `dgp/` or `estimators/` — they operate on staged real panels and `theory/equations.py` only. This means Deliverable 0's real-data gates can be built and run before the DGP exists at all, which matches the doc's own sequencing (0a and 0b are explicitly "no simulation needed").
- **`config/` holds named presets, not just raw parameters.** The five harness tests and 0c's three MC cells are each a specific point in `(kappa, gamma, delta, rho, ...)` space. Naming these presets in `config.yaml` (rather than hardcoding parameter tuples inside `harness/test_rig.py`) keeps "one config file" true in practice, not just in the folder layout.
- **`figures/` and `notebooks/` hold no logic.** Both are pure consumers. This is what keeps the notebook from becoming a second source of truth (see Anti-Patterns).

## Architectural Patterns

### Pattern 1: Observables/Truth split return type

**What:** `dgp.simulate_cell(config, rng)` returns a `(Observables, Truth)` tuple of two frozen dataclasses. `Observables` contains exactly what the design doc lists as observed (`Y, K, H, N, M`, factor prices, `CU`, `z`). `Truth` contains exactly what is listed as unobserved (`Z, C_u, C_mu, E, u_K, mu, true alpha_j,t`).
**When to use:** Every call into the DGP, everywhere in the codebase, with no exceptions.
**Trade-offs:** Slightly more verbose than a single dict/DataFrame return, but it makes "estimator sees only observables" a structural invariant instead of a discipline problem. This is worth the verbosity for a project whose central intellectual claim depends on that boundary being real.

**Example:**
```python
# dgp/simulate.py
@dataclass(frozen=True)
class Observables:
    Y: np.ndarray; K: np.ndarray; H: np.ndarray; N: np.ndarray; M: np.ndarray
    factor_prices: dict; CU: np.ndarray; z: np.ndarray

@dataclass(frozen=True)
class Truth:
    Z: np.ndarray; C_u: np.ndarray; C_mu: np.ndarray
    E: np.ndarray; u_K: np.ndarray; mu: np.ndarray; alpha_true: dict

def simulate_cell(config: Config, rng: np.random.Generator) -> tuple[Observables, Truth]:
    ...
    return Observables(...), Truth(...)
```

### Pattern 2: Shared equations module (theory as code, not just prose)

**What:** `theory/equations.py` implements the cost-share formula, the contamination term (`sum_j (alpha_j_bar - alpha_j_t) * dX_j_t`), and the closed-form bias-by-case expressions from the algebra note as plain functions with no side effects. `dgp/`, `estimators/`, `deliverable0/magnitude_estimate.py`, and `harness/test_rig.py` all import from here.
**When to use:** Any time a formula appears in both the algebra note and somewhere in the executable code.
**Trade-offs:** Requires writing the algebra note in a form precise enough to transcribe into functions early (forces rigor before simulation, which is exactly the constitution's intent). Slightly slows down the theory phase, but removes an entire class of "simulation quietly diverged from the derivation" bugs.

### Pattern 3: Keyed seed derivation, not sequential spawning

**What:** Rather than calling `master_seed_seq.spawn(N)` once and relying on list order to map cells to seeds (fragile if the cell list is later reordered or extended), derive each cell's / test's seed from a stable key: `np.random.SeedSequence(entropy=(config.master_seed, *stable_hash(cell_key)))`, then `np.random.default_rng(that_seed_seq)`.
**When to use:** For the 5 named harness presets and the 2-3 named MC cells in v1; becomes essential once v2's full grid (country × sector × parameter sweep) makes ordering-by-list-position unsafe.
**Trade-offs:** A few more lines than `spawn(N)`, but reproducibility no longer depends on iteration order — re-running a subset of cells, or adding a cell, cannot perturb any other cell's random stream. Verified against NumPy's official parallel-RNG guidance (`SeedSequence`/`spawn`/`default_rng` is the documented pattern for exactly this problem; see Sources).

**Example:**
```python
# run.py — the single seeded entry point
root = np.random.SeedSequence(config.master_seed)

def rng_for(key: str) -> np.random.Generator:
    child = np.random.SeedSequence(entropy=(config.master_seed, *[ord(c) for c in key]))
    return np.random.default_rng(child)

# harness/test_rig.py
def test_null():
    rng = rng_for("harness:null")
    obs, truth = dgp.simulate_cell(config.presets["null"], rng)
    ...
```

## Data Flow

### One-way observable flow, truth confined to the harness boundary

```
config.yaml ──► load_config() ──► Config (immutable)
                                       │
                     master_seed ─────┤
                                       ▼
                          rng_for(stable_key)  (deterministic, order-independent)
                                       │
                                       ▼
                          dgp.simulate_cell(config, rng)
                                       │
                     ┌─────────────────┴─────────────────┐
                     ▼                                    ▼
               Observables                              Truth
           (Y,K,H,N,M,prices,CU,z)          (Z,C_u,C_mu,E,u_K,mu,alpha_true)
                     │                                    │
                     ▼                                    │
          estimators.estimate(Observables, spec)          │
                     │                                    │
                     ▼                                    │
                 Estimate                                 │
                     │                                    │
                     └──────────────► harness.run_cell ◄──┘
                                    bias = Estimate - Truth
                                    (checked against theory.equations
                                     closed-form expectation)
                                       │
                                       ▼
                              BiasResult, figures data
                                       │
                                       ▼
                          notebooks/00_design_audit.ipynb
                              (display only)
```

### Key Data Flows

1. **Config/seed flow (single root):** `run.py` (or `harness/run_all.py`) is the *only* place a `SeedSequence` is rooted from `config.master_seed`. Every other function receives an already-constructed `Generator` (or a `Config` object) as an explicit argument. No module calls `np.random.seed()`, no module calls `default_rng()` with no argument, no module reads `config.yaml` directly except `config/loader.py`. This is what "no hidden state" means operationally: given the same `config.yaml`, the same run produces bit-identical seeds, bit-identical `Observables`/`Truth`, and bit-identical `BiasResult`s.
2. **Observable flow (DGP → researcher, one-way):** `Observables` moves from `dgp/` to `estimators/` and nowhere else needs it except `harness/` (for logging/plots) and `deliverable0/tiny_mc.py`. It is never mutated after creation (frozen dataclass) — the researcher's pipeline is a pure function of it.
3. **Truth flow (confined channel):** `Truth` moves from `dgp/` directly to `harness/` only. `estimators/` and `experiments/` (v2) never import the `Truth` type. `deliverable0/0a` and `0b` never see simulated `Truth` at all — they only see real data plus `theory.equations`, which is what keeps the real-data gates honest (there is no planted truth on real data, only external elasticities from CQST).
4. **Theory flow (algebra → executable, both directions checked):** `theory/equations.py` is imported downstream by `dgp/`, `estimators/`, `deliverable0/magnitude_estimate.py`, and `harness/test_rig.py`. `harness/test_rig.py` additionally imports the closed-form bias-by-case functions to compute the *expected* bias for each preset, then asserts the simulated bias against that expectation — so the simulation is checked against the algebra, not merely self-consistent.
5. **Reporting flow (modules → notebook, one-way, display only):** The notebook imports and calls functions from `config/`, `deliverable0/`, `harness/`, and `figures/`. It never defines an equation, a regression, or a calibration constant inline. If a notebook cell needs a number not already produced by a module function, that is a signal the module is incomplete — the fix is to add the function to the module, not to compute the number in the notebook.

## V1 Build Order

The project has two hard sequencing gates: **algebra before simulation** (Constitution #1) and **Deliverable 0 before the grid** (Constitution + PROJECT.md sequencing). The build order below respects both and is a dependency-ordered decomposition of the v1 scope in PROJECT.md ("Active" list).

1. **`config/` schema + loader.** Trivial but first — every later stage needs `Config` and the seed. Include named presets (`null`, `collinear_absorption`, `convention_bias`, `exclusion_failure`, `tornqvist_reduction`) even before their consumers exist, so the file is the single place these parameter tuples live.
2. **`theory/algebra_note.md` + `theory/equations.py`.** The derivation must exist and be reviewed *before* a line of `dgp/` or `estimators/` code is written — this is the hard gate. Writing `equations.py` alongside the note (not after) forces the note to be precise enough to be executable, and gives `dgp/`/`estimators/`/`harness/` something concrete to import later. `symbolic_checks.py` (SymPy) is optional but cheap insurance against transcription errors before anything is "confirmed" by simulation.
3. **`deliverable0/` 0a + 0b (real data track).** These depend only on staged real panels (Phase 0 data sourcing, already flagged as genuinely uncertain in PROJECT.md) and `theory.equations`'s contamination-term formula — not on the DGP or estimators at all. They can be built and run in parallel with step 2's later half, and their pass/fail result (Spearman ρ > 0.3; ranking-flip feasibility) is itself a go/no-go signal independent of any simulation code existing yet.
4. **`dgp/` minimal simulator.** Only after step 2 is reviewed. Build only what 0c's tiny MC needs: the stripped-down two-factor model (one representative cell, not the full 20-country panel). Implement in the order the production function depends on: latent factors → utilisation/effort/markup loadings → cost shares → output → CU survey → instrument. Defer capital-stock accumulation dynamics and the full calibration grid (both explicitly out of v1 scope).
5. **`estimators/` minimal set.** IV/BGP-share (free and convention sub-variants) and the Tornqvist variant — the Tornqvist-reduction harness test is in v1 scope, so the Tornqvist estimator cannot be deferred. Labour-only IV (the deliberate-failure benchmark) is needed only if `E_capital`'s harness-relevant behavior is exercised in v1; otherwise defer to v2 alongside the SSM/Kalman estimator (explicitly deferred in PROJECT.md).
6. **`harness/`.** Build `runner.py` (`run_cell`) first as the shared entry point, then the five tests against it, each asserting simulated bias against `theory.equations`'s closed-form expectation for that preset. The null test must pass before any other test is trusted (it validates the rig itself); a failure here means the DGP or estimator has a bug, not that the theory is wrong.
7. **`deliverable0/tiny_mc.py` (0c) + written finding.** Glues `theory` + `dgp` + `estimators` + `harness.runner` for the 2-3 seeded cells (one per case i/ii/iii). This is the last content-producing step of v1. Its output, together with 0a/0b, feeds the STOP-and-report gate — no `experiments/` code should be started before this gate clears.
8. **`figures/` + `notebooks/00_design_audit.ipynb`.** Built last, as thin consumers, once there is something real to display. The notebook is assembled section-by-section in the order of the design doc's scaffold (load config/seeds → 0a → 0b → 0c → harness results → explicit "STOP — grid not in v1 scope" marker). Because the notebook contains no unique logic, it cannot meaningfully be built before steps 1–7 exist — this ordering is not just a convenience, it is close to unavoidable.

**Do not build in v1:** `experiments/` internals (E_taxonomy, E_sign, E_map, E_macro, E_capital, E_bartik), the SSM/Kalman estimator, the full parameter grid, or capital-accumulation dynamics. Leave `experiments/` as an empty package with a README noting it is gated on the Deliverable-0 STOP-and-report outcome.

## Anti-Patterns

### Anti-Pattern 1: Additive noise standing in for the contamination term

**What people do:** Implement the DGP as "true residual + noise shaped like the expected bias," because it's faster to code and easier to tune than the full structural chain (factors → markup → cost shares → contamination).
**Why it's wrong:** This is explicitly forbidden by the design doc (Constitution #7): the contamination term must emerge endogenously, multiplicatively, from the gap between BGP and true cost shares applied to input growth. An additive shock is "tuned code" that a referee (or the project's own harness) should reject — it proves nothing about the mechanism because the mechanism was never simulated.
**Do this instead:** Generate `mu_t`, true `alpha_j,t`, and BGP `alpha_j_bar` from the structural equations, and let `CONTAMINATION_t = sum_j (alpha_j_bar - alpha_j_t) * dX_j_t` fall out of that construction, computed by a shared function in `theory/equations.py`.

### Anti-Pattern 2: Single common shock loaded onto both utilisation and margin

**What people do:** Use one latent AR(1) factor and load it differently onto utilisation and margin (`C_u,t = C_mu,t` by construction, different loadings `b_K`, `gamma`), which is simpler than two correlated factors.
**Why it's wrong:** Constitution #4 (HARD requirement) — a single common shock lets a freely-estimated utilisation coefficient absorb the margin term entirely, which would make the "convention bias" result (Case ii) a collinearity artifact rather than a real, distinct-but-correlated-factor phenomenon. This directly undermines the paper's central claim.
**Do this instead:** Implement two AR(1) processes with `corr(e_u, e_mu) = kappa` as an explicit, swept parameter (0 to 1), never collapse them to one process even as a "simplification."

### Anti-Pattern 3: Harness tests that assert against the simulation's own output

**What people do:** Write a harness test that runs the simulation twice (e.g., with and without a parameter) and asserts the *difference* looks reasonable, without an independent closed-form target.
**Why it's wrong:** This only checks internal consistency, not correctness against the algebra. A bug present in both runs would pass silently. It also inverts the "algebra before simulation" gate into "simulation before algebra," since the test's pass criterion is defined by what the code already does.
**Do this instead:** Every harness test's pass criterion is a closed-form expression imported from `theory/equations.py` (e.g., "bias ≈ 0 within 0.5×SE" for the null test; "bias = gamma × loading" for the convention-bias test). The simulation is graded against the algebra, not against itself.

### Anti-Pattern 4: Notebook as a second implementation

**What people do:** Paste a regression formula, a calibration constant, or a plotting computation directly into a notebook cell "just to check something quickly," and that cell becomes load-bearing for a figure that ships in the paper.
**Why it's wrong:** Creates an undetected second source of truth. When the module's equivalent function is later fixed or refactored, the notebook's inline version silently diverges, and nobody notices because the notebook still runs.
**Do this instead:** Anything that produces a number or figure used downstream lives in a module function; the notebook only imports and calls it. If a quick check is genuinely exploratory and disposable, keep it in a clearly-marked scratch cell that is deleted before the notebook is considered part of the deliverable.

### Anti-Pattern 5: Implicit or order-dependent randomness

**What people do:** Call `np.random.seed(42)` once at the top of a script, or call `default_rng()` with no seed, or derive per-cell seeds by `base_seed + i` where `i` is a loop index.
**Why it's wrong:** Global `np.random.seed()` is hidden state shared across the whole process — any import order change or added call elsewhere silently changes downstream draws. `base_seed + i` is not a cryptographically/statistically safe way to get independent streams and is exactly the anti-pattern NumPy's own parallel-RNG documentation warns against ("unsafe pattern of adding worker IDs to root seeds"). Both make reproducibility depend on incidental details (script order, loop order) rather than on `config.yaml` alone.
**Do this instead:** One root `SeedSequence(config.master_seed)` in the single entry point; every other stream is derived via `SeedSequence(entropy=(master_seed, *stable_key))` or `.spawn(n)`, and every function receives its `Generator` as an explicit argument.

## Panel-Scale Considerations (v1 → v2, not "users")

This is a research-code project, not a user-facing service, so the relevant scaling axis is *panel/grid size*, not concurrent users.

| Scale | Architecture Adjustments |
|-------|---------------------------|
| v1: 1 representative cell, 2-3 seeded MC replications (0c), 5 harness presets | Everything can run serially, in-process, in seconds; no need for parallelism, caching, or a results database — plain dataclasses and a `results.csv`/`figures/*.pdf` are sufficient |
| v2: full grid (~20 countries × CQST sector set × parameter sweep over kappa/gamma/delta/rho) | The keyed-seed-derivation pattern (Pattern 3) becomes necessary rather than optional, since `spawn(N)` order-dependence becomes a real risk once the grid changes shape between runs; consider `joblib`/`multiprocessing` with the shared `harness.runner.run_cell` as the parallel unit, and a results Parquet/DataFrame rather than ad hoc file outputs |
| v2: SSM/Kalman estimator on the same grid | Per-cell MLE is explicitly rejected (too fragile at ~28 obs/cell) in favor of pooled/calibrated hyperparameters — this is a modeling decision already made in PROJECT.md/design doc, not an open architecture question, but it does mean `estimators/ssm.py`'s `spec` argument should carry pooled hyperparameters rather than exposing a per-cell fit interface |

### Scaling Priorities

1. **First thing that would break if skipped:** the Observables/Truth split and the keyed-seed pattern. Both are cheap to build correctly in v1 (single cell) and expensive to retrofit once `experiments/` and the full grid exist in v2 — build them right the first time even though v1 itself doesn't stress them.
2. **Second:** the shared `harness.runner.run_cell` function. If v1 hardcodes the "run one cell, compute bias" logic separately inside each of the 5 tests, v2's `experiments/` modules will each reinvent it. Factor it out once, in v1, even though v1 only calls it 5(+3) times.

## Integration Points

### External Services

| Service | Integration Pattern | Notes |
|---------|----------------------|-------|
| EU KLEMS release | Download + local cache in `deliverable0/data_loaders.py`; no live API dependency at runtime | Data-sourcing itself is genuinely uncertain (flagged as Phase 0 work in PROJECT.md) — treat as an external, versioned input file, not a live call |
| OECD MFP database (`doi.org/10.1787/data-00686-en`) | Same pattern — cached local extract, loader function returns a typed DataFrame | Keep raw downloads out of version control; commit only the loader + a checksum/manifest of the source file |
| CQST published series (tomgschmitz.wordpress.com) | Manual download, cached locally, loader normalizes to the same schema as EU KLEMS/OECD extracts | Used both as a comparison series (0a) and as the elasticity source (0b, Table 2) |
| DLEU (De Loecker–Eeckhout–Unger 2020) markups | Optional secondary input for 0a's margin-cyclicality measure | Treated as "if available" per the design doc — the loader should degrade gracefully (fall back to profit-share-based margin cyclicality) if this input is missing |
| `linearmodels` (IV/GMM) | Library dependency inside `estimators/iv_bgp.py` etc. | Pin version in project dependencies; IV estimation is the only place this library is used |
| `statsmodels` (`UnobservedComponents`) | Deferred to v2 (SSM estimator) | Per PROJECT.md, correlated-innovation support must be checked before committing to this library for the SSM; budget a hand-rolled Kalman filter as fallback — this is a v2 concern, not v1 |

### Internal Boundaries

| Boundary | Communication | Notes |
|----------|----------------|-------|
| `config/` ↔ everything | Explicit `Config` object passed as a function argument | No module reads `config.yaml` directly except `config/loader.py`; no module-level globals derived from config |
| `theory/` ↔ `dgp/`, `estimators/`, `deliverable0/`, `harness/` | Direct function import (`theory.equations`) | One-directional: theory has no dependency on any other package; everything else may depend on theory |
| `dgp/` ↔ `estimators/` | `Observables` value only | `estimators/` must never import the `Truth` type from `dgp/` |
| `dgp/` ↔ `harness/` | `Truth` value only, alongside `Observables` | This is the sole boundary where truth and estimate meet |
| `estimators/` ↔ `harness/` | `Estimate` value only | Harness calls `estimators.estimate(observables, spec)` then compares to `Truth` obtained separately from the same `dgp.simulate_cell` call |
| `harness/` ↔ `deliverable0/tiny_mc.py` | `harness.runner.run_cell` reused directly | 0c is not a reimplementation of the harness rig; it is the harness rig invoked on 3 named presets (one per case) plus a report-generation step |
| any module ↔ `notebooks/` | One-directional import + display | The notebook never feeds computed values back into a module; it is a leaf node in the dependency graph |
| `run.py` ↔ everything | Seed/config distribution only | `run.py` is the only place a `SeedSequence` is rooted; it never contains DGP, estimator, or harness logic itself — it is orchestration only, structurally identical in role to the notebook but for automated (non-interactive) runs |

## Sources

- [Tidy simulation: Designing robust, reproducible, and scalable Monte Carlo simulations (arXiv 2509.11741, 2025)](https://arxiv.org/pdf/2509.11741) — MEDIUM-HIGH confidence; verified via WebFetch summary covering DGP/estimator/harness separation, centralized config, deterministic seed derivation, and explicit pitfalls (hidden state, ground-truth leakage, non-reproducible seeding) that match this project's own constraints.
- [NumPy: Parallel Random Number Generation (official docs)](https://numpy.org/doc/stable/reference/random/parallel.html) — HIGH confidence; verified via WebFetch. Confirms `SeedSequence` → `.spawn()` → `default_rng()` as the documented, order-independent pattern for reproducible independent random streams, and explicitly warns against the `base_seed + worker_id` anti-pattern.
- `mfp_cyclicality_design_doc.md` (project root) — HIGH confidence, authoritative project spec. Source for all domain-specific component boundaries, the THEORY equations, the estimation pipeline steps, the project layout (`config/ theory/ dgp/ estimators/ experiments/ harness/ deliverable0/ figures/`), and the notebook scaffold.
- `.planning/PROJECT.md` — HIGH confidence, authoritative project scope document. Source for v1/v2 scope boundaries (minimal DGP/estimators for 0c only, SSM/full-grid deferred to v2) and the hard sequencing constraints (algebra-before-simulation, Deliverable-0-before-grid).

---
*Architecture research for: reproducible structural-DGP Monte-Carlo econometrics package*
*Researched: 2026-07-03*
