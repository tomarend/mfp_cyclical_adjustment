# Stack Research

**Domain:** Structural Monte-Carlo design-audit / econometric estimator comparison (Python), replication-grade economics paper artefact
**Researched:** 2026-07-03
**Confidence:** HIGH (core stack, versions, statsmodels correlated-innovation verdict — verified against live PyPI metadata and statsmodels source code); MEDIUM (packaging/reproducibility conventions — verified against current docs/blog consensus, not a single normative spec); LOW (EU KLEMS-specific ingestion tooling — no official KLEMS Python client exists, recommendation is generic)

## Recommended Stack

### Core Technologies

| Technology | Version | Purpose | Why Recommended |
|------------|---------|---------|-----------------|
| Python | 3.12 or 3.13 | Runtime | All core libraries (statsmodels 0.14.6, linearmodels 7.0, NumPy 2.5) ship wheels for 3.12–3.14; 3.11 also fine (statsmodels floor is 3.9, but 3.12+ gets faster CPython + better error messages for a solo research build). Avoid 3.9–3.10 for a fresh 2026 project — no upside, only misses interpreter perf gains. |
| NumPy | 2.5.0 | Structural DGP, `Generator`-based RNG, array math | The doc's own pick is correct and remains the 2025/2026 standard. Confirmed current on PyPI. Use `numpy.random.Generator` (PCG64) via `numpy.random.SeedSequence`, not the legacy global `np.random.seed()` — see Reproducibility section. |
| SciPy | 1.18.0 | Numerical optimisation (feeds `statsmodels`/`linearmodels` MLE, and any custom Kalman filter's `minimize` calls), linear algebra, `scipy.optimize` for the hand-rolled SSM likelihood | Required transitive dependency of statsmodels; also directly useful for the custom Kalman filter's Cholesky-parameterised MLE (see verdict below). |
| pandas | **2.3.x** (pin `<3.0`, NOT 3.0.3) | Panel data container (country-sector-year), merges of DGP output with real KLEMS/OECD panels | See explicit version-compatibility warning below — pandas 3.0 (Jan 2026) postdates the current statsmodels (Dec 2025) and linearmodels (Oct 2025) releases; don't be the first to find the incompatibility on a replication artefact. |
| `linearmodels` | 7.0 | IV/GMM estimator (CQST-style utilisation adjustment): `IV2SLS`, `IVGMM`, `IVLIML`; panel FE via `PanelOLS`/`AbsorbingLS` | Confirmed correct pick. This is *the* standard Python IV/panel package (statsmodels' own IV/GMM support is comparatively minimal — `linearmodels` exists specifically to fill that gap, maintained by the same author who maintains large parts of statsmodels' statespace code, Kevin Sheppard). Current stable release 7.0 (PyPI, Oct 2025), wheels for Py3.12–3.14. |
| `statsmodels` | 0.14.6 | (a) Benchmark orthogonal-innovation UC/Kalman model via `tsa.statespace.structural.UnobservedComponents`; (b) base class `tsa.statespace.mlemodel.MLEModel` for the correlated-UC robustness model | Confirmed correct pick for (a). For (b), see the critical verdict below — the *class* you need for the correlated-innovation model is not `UnobservedComponents` but `MLEModel`, still inside statsmodels. Current stable release 0.14.6 (PyPI, Dec 2025). |

### Supporting Libraries

| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| `matplotlib` | 3.11.0 | Seeded figures (`overlap_scatter.pdf`, `contamination_by_gamma.pdf`, `tiny_mc_confirmation.pdf`, later grid figures) | Always. Centralise `rcParams`/style in one `figures/style.py` so every figure-producing script is visually consistent and deterministic. Save as PDF (vector, journal-ready) per the doc's own output spec. |
| `PyYAML` | 6.0.3 | The one YAML config file (calibration params, seeds) | Use if you want human-diffable config. See config-format note below. |
| `pytest` | 9.1.1 | The harness rig (5 automated tests: null, collinear-absorption, convention-bias, exclusion-failure, Tornqvist-reduction) | This is the natural implementation vehicle for "harness runs before every experiment batch; any failure = STOP" — wire it as a pytest suite with `pytest -x` (stop on first failure) invoked at the top of every experiment-batch entry point, or as a CI-style pre-check script. |
| `sympy` | 1.14.0 | Optional symbolic checks for the Deliverable 0c algebra note (`theory/symbolic_checks.py`) | Only if you want the analytic bias expressions symbolically verified rather than hand-derived; doc marks this optional. |
| `joblib` | 1.5.3 | Caching / trivially parallel Monte-Carlo replications across seeded cells | Optional in v1 (small grids); becomes worth it once the full E_taxonomy/E_sign grid (v2) runs many seeded cells. Use `joblib.Parallel` with explicit per-worker `SeedSequence.spawn()` children, never shared global RNG state. |
| `sdmx1` | 2.26.0 | SDMX API client for OECD MFP database and Eurostat series | Confirmed active fork/successor of the older `pandaSDMX` (itself a fork of `pysdmx`); supports OECD, Eurostat, IMF, World Bank endpoints and converts responses directly to pandas objects. Use for OECD MFP database (`doi.org/10.1787/data-00686-en`) programmatic pulls; fall back to manual CSV/Excel export from the OECD Data Explorer UI if the SDMX query structure for that specific dataset proves awkward (real Phase-0 access uncertainty per PROJECT.md — budget both paths). |
| `openpyxl` | 3.1.5 | Reading EU KLEMS Excel release files | EU KLEMS is distributed as per-country/per-release Excel workbooks, not an API. `pandas.read_excel(engine="openpyxl")` is the standard route. No dedicated "EU KLEMS Python client" exists (LOW confidence claim — could not find one; treat KLEMS ingestion as bespoke parsing code, not a library problem). |
| `requests` | latest | Fetching CQST's published adjusted series from `tomgschmitz.wordpress.com` and any other ad hoc HTTP downloads | Standard library-adjacent tool; nothing domain-specific needed here. |

### Development / Reproducibility Tools

| Tool | Purpose | Notes |
|------|---------|-------|
| `uv` | Environment + dependency management, lockfile | Current (2025/2026) de facto standard for new Python research projects, superseding the pip+virtualenv / Poetry / Conda mix for pure-Python-plus-PyPI-wheel stacks like this one (NumPy/SciPy/pandas/statsmodels all ship prebuilt wheels — no compiled-toolchain reason to need Conda). Use `pyproject.toml` (PEP 621) + `uv.lock` for a fully pinned, hash-verified, reproducible environment — exactly what a replication-grade artefact needs. `uv run` also gives you a single reproducible entry-point command, matching the doc's "one seeded entry point" constraint. |
| `git` | Version control, provenance | The doc's own notebook scaffold already wants "print git hash if available" — make this automatic: log `git rev-parse HEAD` (and dirty/clean status) into every results/figure metadata sidecar. |
| `pytest` | Harness rig | See above — doubles as dev tool and pipeline gate. |
| `ruff` | Lint/format (optional) | Fast, current standard single-tool replacement for flake8+black+isort. Not required by the doc but cheap insurance for a multi-module package (`dgp/`, `estimators/`, `experiments/`, `harness/`). |

## Installation

```bash
# Project setup (uv-based, recommended)
uv init
uv add "numpy==2.5.*" "scipy==1.18.*" "pandas>=2.2,<3.0" \
       "statsmodels==0.14.*" "linearmodels==7.*" \
       matplotlib pyyaml sympy joblib sdmx1 openpyxl requests

uv add --dev pytest ruff

# Reproducible install elsewhere (from lockfile)
uv sync
```

If not using `uv`, the pip equivalent (still pin pandas below 3.0):

```bash
pip install "numpy==2.5.*" "scipy==1.18.*" "pandas>=2.2,<3.0" \
            "statsmodels==0.14.*" "linearmodels==7.*" \
            matplotlib pyyaml sympy joblib sdmx1 openpyxl requests
pip install pytest ruff  # dev
```

## Critical Verdict: Does `statsmodels` Support Correlated Trend-Cycle Innovations Out of the Box?

**Verdict: NO — not in the `UnobservedComponents` convenience class. YES, achievably, via `statsmodels.tsa.statespace.mlemodel.MLEModel` subclassing. This is NOT a from-scratch hand-rolled Kalman filter; it is a custom state-space *specification* running on statsmodels' existing (compiled) Kalman filter/smoother/MLE engine.**

**Confidence: HIGH.** Verified directly against the current statsmodels source (`statsmodels/tsa/statespace/structural.py`, `main` branch, matching the released 0.14.6), not just documentation prose.

Evidence:

1. In `UnobservedComponentsResults.__init__` / parameter setup, every stochastic component (`level_var`, `trend_var`, `seasonal_var`, `cycle_var`, `ar_var`, etc.) contributes **exactly one variance parameter** to `parameters_state_cov`. There is no parameter slot representing a covariance *between* components.
2. The code that writes these parameters into the actual state-space `state_cov` (Q) matrix is:
   ```python
   idx = np.diag_indices(self.ssm.k_posdef)
   self._idx_state_cov = ("state_cov", idx[0], idx[1])
   ...
   self.ssm[self._idx_state_cov] = variances
   ```
   `np.diag_indices(...)` restricts every write to the **diagonal** of the state covariance matrix. There is no code path in this class that ever populates an off-diagonal entry. This is a hard structural restriction, not a missing keyword argument you can pass around.
3. The official docs for `UnobservedComponents` corroborate this at the description level (cycle/trend disturbances documented as independent `N(0, σ²)` draws), but the source-code check above is the stronger, version-current evidence (checked live against the currently-released 0.14.6 codebase).
4. For contrast: statsmodels' **`VARMAX`** class *does* expose an `error_cov_type={'diagonal','unstructured'}` argument — but that governs correlation across the **observation** equations of a multivariate VAR, a different model class solving a different problem (not the trend/cycle **state**-disturbance covariance the design doc needs, and not directly reusable for a univariate-trend + AR(2)-cycle-in-companion-form spec). Its existence does show that statsmodels' *architecture* has no principled objection to non-diagonal covariance — it's just not wired up for `UnobservedComponents`.

**What this means for the project:** the benchmark model (`cov(ζ,ξ)=0`) can use `statsmodels.tsa.statespace.structural.UnobservedComponents(trend="rwalk", cycle=True, stochastic_cycle=True, stochastic_trend=True)` directly. The **correlated-UC robustness** variant required by the design doc (Constitution point 4, THEORY section, `cov(zeta,xi) != 0`) cannot be expressed through that class's public API at all, regardless of keyword arguments. You must subclass `MLEModel` and supply the four state-space matrices yourself:

- **Design (Z)**: maps state `[τ_t, c_t, c_{t-1}]` to observations `[measured_MFP_t, dCU_t]`.
- **Transition (T)**: random walk for τ, companion-form AR(2) for the cycle.
- **Selection (R)** and **state covariance (Q)**: this is where the correlation lives. Parameterise the 2×2 innovation covariance for `(ζ_t, ξ_t)` via a Cholesky factor — a lower-triangular `L` with a positivity transform (e.g. `exp()`) on the diagonal and a free real-valued off-diagonal entry, then set `Q = L @ L.T`. This guarantees a valid positive-semi-definite covariance matrix for *any* unconstrained parameter vector, which is exactly the mechanism needed to let `cov(ζ,ξ)` be freely estimated (or calibrated/swept, per the doc's constraint 5/6 that these are sensitivity parameters, not MLE-estimated per cell).
- Once `update(params)` populates these matrices, `.filter()`, `.smooth()`, `.loglike()`, `.fit()`, and the simulation smoother all work automatically — this is the standard, actively-used pattern documented in statsmodels' own "Custom statespace models" and "Local Linear Trend" example notebooks, and is precisely the technique researchers use to reproduce Morley-Nelson-Zivot (2003)-style correlated-UC decompositions in Python (no ready-made "MNZ package" exists on PyPI; everyone who does this builds a small custom `MLEModel`).

**Effort estimate:** this is a medium, well-scoped lift (roughly 100–200 lines: `update()`, a `start_params`/`transform_params`/`untransform_params` triplet for the Cholesky parameterisation, and parameter names) — not a "write a Kalman filter from linear algebra primitives" project. Budget it explicitly for v2 exactly as `PROJECT.md` already flags ("Full state-space estimator... correlated-UC robustness, hand-rolled Kalman if needed — v2").

**Secondary gotcha (worth flagging now even though v1 doesn't need the full SSM):** the design doc's THEORY section specifies the cycle as a free AR(2), `c_t = φ₁c_{t-1} + φ₂c_{t-2} + ξ_t`. Statsmodels' built-in `UnobservedComponents` cycle is *not* parameterised this way — it uses Harvey/Koopman's damped trigonometric form (damping factor `ρ ∈ (0,1)`, frequency `λ`), which is representationally equivalent to a stationary AR(2) (`φ₁ = 2ρcos(λ)`, `φ₂ = -ρ²`) but is a different parameterisation. If the benchmark (orthogonal) model uses the built-in class and the robustness (correlated) model uses a custom `MLEModel` with a literal companion-form AR(2), you will have **two different cycle parameterisations to reconcile** across the two model variants. Recommended fix: build *one* custom `MLEModel` (companion-form AR(2), literal `φ₁, φ₂`) used for **both** the benchmark (`Q` off-diagonal forced to zero) and the robustness (`Q` off-diagonal free) variants, so the two runs differ only in the parameter being tested, not in the underlying model class. This is a stronger design for a paper whose entire point is a controlled A/B comparison.

## What NOT to Use

| Avoid | Why | Use Instead |
|-------|-----|-------------|
| `pykalman` for the correlated-UC model | Unmaintained (last substantive release years ago), no MLE/optimizer integration, no shared machinery with the benchmark model — you'd be maintaining two unrelated Kalman implementations for what should be one controlled comparison | `statsmodels.tsa.statespace.mlemodel.MLEModel` subclass (see verdict above) — same Kalman engine family as the benchmark model, actively maintained, gives `.fit()`/`.smooth()`/simulation-smoother for free |
| `pandas 3.0.3` (current PyPI latest) pinned as-is | pandas 3.0.0 shipped Jan 2026 with copy-on-write finalised and PyArrow-backed strings as the new default string dtype — both are known historical sources of breakage in numerically-heavy libraries. `statsmodels` 0.14.6 (Dec 2025) and `linearmodels` 7.0 (Oct 2025) were both released **before** pandas 3.0 existed; there is no evidence either has been validated against it | Pin `pandas>=2.2,<3.0` (e.g. 2.3.x) for this project; revisit once a statsmodels/linearmodels release explicitly claims pandas-3.x support |
| Legacy `np.random.seed(int)` global-state seeding | Global mutable RNG state is exactly the "hidden state" the doc's reproducibility constraint forbids — any import-order or call-order change silently changes downstream draws | `numpy.random.Generator` from `numpy.random.default_rng(seed)`, or better, one master `numpy.random.SeedSequence(seed).spawn(n)` to hand each country-sector cell / each experiment its own independent, logged child seed |
| Hydra / OmegaConf for the config file | The doc explicitly wants "one config file (YAML or JSON), no hidden state." Hydra's compose/multirun/override system is built to *merge* configuration from multiple sources at runtime — directly at odds with "no hidden state" and overkill for a single flat calibration table | Plain `PyYAML` (or the stdlib `json` module) loading into one typed dataclass (optionally validated with `pydantic` if you want schema enforcement — optional, not required by the doc) |
| Conda / a full scientific distribution | No compiled non-Python dependencies in this stack (NumPy/SciPy/pandas/statsmodels all ship PyPI wheels with bundled BLAS); Conda adds environment-solving overhead and a second packaging ecosystem to keep in sync with `pyproject.toml` for no benefit here | `uv` + `pyproject.toml` + `uv.lock` |
| Rolling your own from-scratch Kalman filter (raw NumPy linear algebra, no statsmodels) | Throws away statsmodels' tested filtering/smoothing/diffuse-initialization/log-likelihood code, and throws away consistency with the benchmark model (built on the same statsmodels statespace engine) — much larger surface area for silent bugs in a component the whole paper's SSM result depends on | `MLEModel` subclass (see verdict) — "hand-rolled" only in the sense of supplying custom state-space matrices, not in the sense of reimplementing the filter/smoother/optimizer |

## Stack Patterns by Variant

**If v1 scope (Deliverable 0 + harness rig only, per PROJECT.md):**
- Use `linearmodels` (IV2SLS/IVGMM) for the tiny Monte Carlo's IV estimator and the built-in `statsmodels.tsa.statespace.structural.UnobservedComponents` for the benchmark (orthogonal) SSM only — the doc's v1 scope explicitly excludes the correlated-UC robustness check ("Full state-space estimator... correlated-UC robustness... v2").
- Because: the custom `MLEModel` build (needed only for the correlated-innovation case) is deferred work per PROJECT.md's own Out-of-Scope list; don't build it in v1.

**If/when v2 scope (full grid, correlated-UC robustness):**
- Build the single custom `MLEModel` subclass described in the verdict above, used for both benchmark and robustness variants via a zero-vs-free off-diagonal `Q` parameter.
- Because: this is the only way to get `cov(ζ,ξ) != 0` at all, and reusing one model class for both variants avoids introducing a second, inconsistent cycle parameterisation (see secondary gotcha above).

**If EU KLEMS / OECD access proves difficult (real Phase-0 risk per PROJECT.md):**
- Fall back from `sdmx1` programmatic queries to manual bulk CSV/Excel export via each provider's web UI, ingested with `pandas.read_csv`/`read_excel`.
- Because: data staging is explicitly flagged in PROJECT.md as "real Phase 0 work with genuine access uncertainty" — don't let a brittle API integration block Deliverable 0a/0b, which only need the data in a dataframe, not a live query pipeline.

## Version Compatibility

| Package A | Compatible With | Notes |
|-----------|-----------------|-------|
| `statsmodels==0.14.6` | `numpy==2.5.x`, `scipy==1.18.x`, `pandas>=2.2,<3.0` | This combination is the "current, mutually released together" set; pandas 3.0.x postdates both `statsmodels` 0.14.6 and `linearmodels` 7.0 and is unverified against them (see What NOT to Use). |
| `linearmodels==7.0` | Python 3.12–3.14 (wheels published); `statsmodels` (soft dependency for some formula/testing utilities) | Released Oct 21, 2025; changelog claims forward-looking compatibility work for NumPy 2.4+/pandas 3+, but no confirmed release has been validated against pandas 3.0 as of this research date — treat as MEDIUM confidence for future pandas-3 compatibility, HIGH confidence for pandas 2.2–2.3. |
| `sdmx1==2.26.0` | pandas (any recent 2.x) | Actively released (latest as of Apr 2026); converts SDMX responses directly to pandas objects, so keep it on the same pandas major version as the rest of the stack. |
| `uv` | Any of the above | Dependency resolution is independent of the numerical stack; `uv.lock` will pin the exact validated combination once you run `uv add` with the version constraints above. |

## Sources

- statsmodels source, `structural.py`, `main` branch (matches released 0.14.6) — fetched and grepped directly; confirms diagonal-only `state_cov` writes for `UnobservedComponents`. https://github.com/statsmodels/statsmodels/blob/main/statsmodels/tsa/statespace/structural.py (HIGH confidence — primary source)
- statsmodels official docs, `UnobservedComponents` — https://www.statsmodels.org/stable/generated/statsmodels.tsa.statespace.structural.UnobservedComponents.html (HIGH confidence, corroborating)
- statsmodels "Custom statespace models" notebook — https://www.statsmodels.org/dev/examples/notebooks/generated/statespace_custom_models.html (HIGH confidence — confirms `MLEModel` subclassing pattern, diagonal-by-example but no restriction against off-diagonal `state_cov` assignment)
- statsmodels "Local Linear Trend" notebook — https://www.statsmodels.org/stable/examples/notebooks/generated/statespace_local_linear_trend.html (MEDIUM confidence — template for the custom SSM build)
- Chad Fulton (statsmodels statespace module author), "Estimating time series models by state space methods in Python: Statsmodels" — http://www.chadfulton.com/files/fulton_statsmodels_2017_v1.pdf (MEDIUM confidence — background on architecture, not directly re-verified for 0.14.6)
- Morley, Nelson & Zivot (2003) on correlated trend-cycle UC decomposition (motivates why the robustness check matters; no ready-made Python package implements it, confirmed by absence in search results) — LOW/MEDIUM confidence on "no package exists" (absence-of-evidence claim)
- PyPI JSON API, live-queried for current versions of: numpy (2.5.0), scipy (1.18.0), pandas (3.0.3), statsmodels (0.14.6), linearmodels (7.0), matplotlib (3.11.0), PyYAML (6.0.3), pytest (9.1.1), sympy (1.14.0), joblib (1.5.3), uv (0.11.26), ruff (0.15.20), sdmx1 (2.26.0), pandaSDMX (1.10.0), openpyxl (3.1.5) — HIGH confidence (live query, not training data)
- pandas 3.0.0 release notes — https://pandas.pydata.org/docs/whatsnew/v3.0.0.html (HIGH confidence — release date Jan 21, 2026, copy-on-write finalisation, PyArrow-backed strings default)
- PyPI, `linearmodels` project page and GitHub releases — https://pypi.org/project/linearmodels/, https://github.com/bashtage/linearmodels (HIGH confidence — release date Oct 21, 2025, Python 3.12–3.14 wheels)
- PyPI, `sdmx1` project page — https://pypi.org/project/sdmx1/ (HIGH confidence — confirms fork lineage `sdmx1` ← `pandaSDMX` ← `pysdmx`, OECD/Eurostat/IMF/World Bank support, latest release Apr 4, 2026)
- Reproducible Python packaging with `uv`/`pyproject.toml`, general 2025 ecosystem consensus (Real Python, Astral docs, multiple 2025 blog posts) — MEDIUM confidence (community consensus, not a single normative standard)

---
*Stack research for: Structural Monte-Carlo design-audit of cyclical MFP-adjustment methods (Python)*
*Researched: 2026-07-03*
