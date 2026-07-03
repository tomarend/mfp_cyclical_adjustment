---
phase: 01-reproducibility-spine-data-provenance
plan: 02
subsystem: infra
tags: [reproducibility, numpy-seedsequence, blake2b, frozen-dataclass, pyyaml, provenance, pytest]

# Dependency graph
requires:
  - phase: 01-reproducibility-spine-data-provenance (plan 01)
    provides: package skeleton (config/ repro/ tests/ + design-doc §480 dirs), pinned uv env (numpy 2.5, pandas<3.0, pyyaml, pytest), empty __init__ stubs
provides:
  - Frozen YAML-backed Config (config/config.yaml + config.load_config) holding the §454-468 calibration table + master_seed
  - Single RNG choke point repro.rng.get_rng(name) using blake2b + reorder-safe SeedSequence([name_hash, master_seed])
  - Enforced no-rogue-RNG gate (tests/test_rng_chokepoint.py) — REPRO-01 as a build test, not a convention
  - Per-run provenance sidecar repro.provenance.write_sidecar (git hash+dirty, package versions, resolved seeds, master_seed, config_sha256)
  - Single seeded entry point `python -m repro.entry` wiring config -> set_master_seed -> get_rng -> write_sidecar
affects: [phase-04-dgp, phase-05-estimators-harness, phase-06-tiny-monte-carlo]

# Tech tracking
tech-stack:
  added: []  # all deps already pinned in plan 01; this plan is pure application code on the existing stack
  patterns:
    - "String-keyed reproducible RNG: get_rng(name) -> SeedSequence([blake2b(name), master_seed]); name-hash BEFORE master seed = reorder-safe"
    - "Frozen typed config: @dataclass(frozen=True) + yaml.safe_load; YAML keeps per-parameter provenance comments"
    - "Per-run provenance sidecar: git+versions+seeds+config-hash JSON next to each output, git-absence tolerant"
    - "Choke-point-as-test: a pytest greps the source tree and fails the build on any second RNG entry point"

key-files:
  created:
    - config/config.yaml
    - config/__init__.py
    - repro/rng.py
    - repro/provenance.py
    - repro/entry.py
    - tests/test_config_frozen.py
    - tests/test_rng_reproducible.py
    - tests/test_rng_chokepoint.py
    - tests/test_provenance.py
  modified:
    - repro/__init__.py

key-decisions:
  - "master_seed hard-coded to 20260703 (arbitrary but logged); representative in-range defaults for all swept params (kappa/rho/delta)"
  - "Sidecar parses master_seed from raw config text without importing yaml, so a malformed line degrades to None rather than raising"
  - "get_rng logs the name-hash (SeedSequence entropy[0]) as each stream's resolved seed — reorder-independent and stable across runs"
  - "Entry-point run output is figures/run.json; the sidecar figures/run.json.provenance.json is gitignored via the existing *.provenance.json rule"

patterns-established:
  - "Pattern: every module needing randomness imports repro.rng.get_rng; never SeedSequence/default_rng directly (enforced by test)"
  - "Pattern: entry point calls set_master_seed(cfg.master_seed) exactly once; get_rng raises if called before configuration"

requirements-completed: [REPRO-01, REPRO-02]

# Metrics
duration: 5min
completed: 2026-07-03
---

# Phase 1 Plan 02: Reproducibility Spine Summary

**Frozen YAML config + a single blake2b/SeedSequence RNG choke point + a git-tolerant per-run provenance sidecar, tied together by one `python -m repro.entry` entry point and guarded by a source-tree scan that fails the build on any rogue RNG.**

## Performance

- **Duration:** ~5 min
- **Started:** 2026-07-03T17:05:58Z
- **Completed:** 2026-07-03T17:11:00Z
- **Tasks:** 3
- **Files modified:** 10 (9 created, 1 modified)

## Accomplishments
- One frozen `Config` dataclass loaded from `config/config.yaml` holds all ten design-doc §454-468 calibration parameters plus the master seed, with per-parameter provenance comments preserved in YAML; mutation raises `FrozenInstanceError`.
- One RNG entry point `get_rng(name)` derives every stream from `SeedSequence([blake2b(name), master_seed])` with the name-hash placed before the master seed (reorder-safe); two-run draws are bit-identical, distinct names diverge, and a stream's resolved seed is independent of request order.
- `tests/test_rng_chokepoint.py` scans the whole source tree and fails the build if any file other than `repro/rng.py` introduces `default_rng`/`SeedSequence`, or if `np.random.seed`/positional `.spawn(` appear anywhere — turning REPRO-01 into an enforced gate.
- Every run writes a D-10 provenance sidecar (git hash + dirty flag, pinned package versions, resolved seed map, master seed, config sha256) that degrades gracefully to `git_hash=None`/`git_dirty=False` when git is absent.
- `python -m repro.entry` is the single seeded entry point; run twice with the same config it produces an identical `config_sha256` and `resolved_seeds` map.

## Task Commits

Each task was committed atomically:

1. **Task 1: Frozen config from YAML (D-09, REPRO-02)** - `c37d71b` (feat)
2. **Task 2: Single RNG choke point + reproducibility + choke-point gate (D-07/D-08, REPRO-01)** - `f3d54c1` (feat)
3. **Task 3: Provenance sidecar + single seeded entry point (D-10, REPRO-02)** - `b24873d` (feat)

**Plan metadata:** (final docs commit — see git log)

## Files Created/Modified
- `config/config.yaml` - §454-468 calibration table + master_seed, per-parameter provenance comments
- `config/__init__.py` - frozen `Config` dataclass, `load_config` (safe_load only), `config_text` helper
- `repro/rng.py` - `get_rng`, `set_master_seed`, `resolved_seed_log`, `_name_to_int` (blake2b)
- `repro/provenance.py` - `write_sidecar` (D-10 JSON), git-absence-tolerant `_git` helper
- `repro/entry.py` - `main()` seeded entry point, runnable as `python -m repro.entry`
- `repro/__init__.py` - exports the RNG + provenance contract surface
- `tests/test_config_frozen.py` - field/type completeness + FrozenInstanceError
- `tests/test_rng_reproducible.py` - bit-identical two-run draws + reorder-safety proof
- `tests/test_rng_chokepoint.py` - source-tree rogue-RNG gate
- `tests/test_provenance.py` - sidecar keys, no-git degradation, two-run determinism

## Decisions Made
- master_seed fixed at `20260703` (arbitrary but logged); swept params (kappa/rho/delta) set to representative in-range defaults, never presented as estimates (honours the "sensitivity ranges, not estimates" constraint).
- The sidecar extracts `master_seed` by scanning the raw config text (no yaml import), so a malformed config line degrades to `None` instead of raising during provenance capture.
- Logged per-stream seed is the SeedSequence's first entropy word (the blake2b name-hash), which is reorder-independent and identical across runs.

## Deviations from Plan
None - plan executed exactly as written.

Two cosmetic self-corrections during execution (not deviations from plan intent): docstrings/comments in `config/__init__.py` and `repro/rng.py` initially contained the literal forbidden strings (`yaml.load`, `np.random.seed`, `.spawn(`), which tripped the acceptance greps and the choke-point test scanning file *text*. Reworded the prose to describe the forbidden patterns without spelling them literally. No behavioural change.

## Issues Encountered
- `repro/__init__.py` eagerly imported `repro.provenance` before Task 3 created it, breaking the Task-2 test collection. Resolved by scoping the `__init__` export surface to the RNG contract in Task 2 and adding the `write_sidecar` export in Task 3 (the task that creates provenance.py).

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- The four inherited contracts (frozen `Config`, `get_rng`, `write_sidecar`, `python -m repro.entry`) are stable and test-enforced; Phase 4 DGP, Phase 5 estimators/harness, and Phase 6 tiny MC import them unchanged.
- The remaining Phase-1 work (data provenance: EU KLEMS / OECD PDB / EUROPROD-UA staging + manifest, plan 01-03) is independent of this spine and unblocked.
- Note: `.python-version` pins 3.13 and the env runs on CPython 3.13.5; the choke-point test uses `hashlib.blake2b` (stdlib) so it is interpreter-portable.

---
*Phase: 01-reproducibility-spine-data-provenance*
*Completed: 2026-07-03*

## Self-Check: PASSED

All 9 created files verified present; all 3 task commits (c37d71b, f3d54c1, b24873d) verified in git history. Full pytest suite: 33 passed.
