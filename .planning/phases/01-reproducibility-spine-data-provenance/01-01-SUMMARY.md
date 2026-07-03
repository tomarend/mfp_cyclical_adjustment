---
phase: 01-reproducibility-spine-data-provenance
plan: 01
subsystem: infra
tags: [uv, pyproject, pytest, numpy, pandas, statsmodels, linearmodels, sdmx1]

# Dependency graph
requires: []
provides:
  - Pinned reproducible Python 3.13 environment (pyproject.toml + hash-verified uv.lock) honouring all CLAUDE.md version pins with pandas<3.0
  - Full design-doc §480 package tree extended with repro/, data/{fetch,prep,raw,derived}/, notebooks/, tests/
  - .gitignore encoding the D-03 raw-data policy and D-10 provenance-sidecar policy
  - pytest wired via testpaths=["tests"] with two passing smoke/pin test files
affects: [01-02-reproducibility-spine, 01-03-data-staging, phase-02-theory, phase-03-real-data-gates, phase-04-dgp, phase-05-estimators]

# Tech tracking
tech-stack:
  added: [uv, numpy==2.5.0, scipy==1.18.0, pandas 2.3.3 (>=2.2,<3.0), pyyaml==6.0.3, sdmx1==2.26.0, openpyxl==3.1.5, pyarrow, requests, statsmodels==0.14.6, linearmodels==7.0, matplotlib==3.11.0, pytest==9.1.1, ruff]
  patterns: [uv application-mode project, testpaths-scoped pytest, gitkeep-tracked empty dirs, negation-tracked data/raw/.gitkeep placeholder]

key-files:
  created: [pyproject.toml, uv.lock, .python-version, .gitignore, tests/test_env_pins.py, tests/test_layout.py]
  modified: []

key-decisions:
  - "Pinned Python to 3.13 (requires-python >=3.12,<3.14) rather than the uv-init default 3.14, staying inside CLAUDE.md's recommended 3.12/3.13 band"
  - "pandas resolved to 2.3.3 under the >=2.2,<3.0 constraint, keeping the stack off the unvalidated pandas 3.0 line"
  - "uv application mode (no wheel-build packaging) for a flat multi-package research layout"

patterns-established:
  - "Empty package dirs carry __init__.py; empty data/output dirs carry .gitkeep so they are tracked"
  - "data/raw/ is gitignored (D-03) with an explicit !data/raw/.gitkeep negation to keep the placeholder"
  - "Env-pin assertions live in tests/ and run under uv run pytest as an automated gate"

requirements-completed: [REPRO-03]

# Metrics
duration: 3min
completed: 2026-07-03
---

# Phase 01 Plan 01: Reproducibility Spine — Environment & Package Skeleton Summary

**Pinned uv/Python-3.13 environment (pandas 2.3.3 <3.0, full CLAUDE.md stack) plus the design-doc §480 package tree and two passing pytest env-pin/layout smoke tests.**

## Performance

- **Duration:** 3 min
- **Started:** 2026-07-03T17:00:09Z
- **Completed:** 2026-07-03T17:03:01Z
- **Tasks:** 2
- **Files modified:** 24 (created)

## Accomplishments
- Reproducible uv project: `pyproject.toml` pins the exact CLAUDE.md stack (numpy 2.5.0, scipy 1.18.0, pandas>=2.2,<3.0, statsmodels 0.14.6, linearmodels 7.0, sdmx1 2.26.0, matplotlib 3.11.0, pyyaml, openpyxl, pyarrow, requests; dev: pytest 9.1.1, ruff) with a hash-verified `uv.lock`; pandas resolved to 2.3.3.
- Python pinned to 3.13 via `.python-version` and `requires-python = ">=3.12,<3.14"`.
- Full package tree created: config/ repro/ theory/ dgp/ estimators/ experiments/ harness/ deliverable0/ data/{fetch,prep,raw,derived}/ figures/ notebooks/ tests/.
- `.gitignore` encodes the D-03 raw-data policy (`data/raw/*` ignored, `!data/raw/.gitkeep` negated) and D-10 `*.provenance.json` sidecar policy; verified via `git check-ignore` (raw ignored, derived tracked).
- `pytest` wired via `testpaths=["tests"]`; two test files pass (18 tests: pandas<3.0 + core pin assertions, and parametrised required-dir existence).

## Task Commits

Each task was committed atomically:

1. **Task 1: Initialise uv project and pin the exact dependency set** - `39436d7` (chore)
2. **Task 2: Package layout, .gitignore, and pytest smoke/pin tests** - `199471e` (feat)

**Plan metadata:** see final docs commit.

## Files Created/Modified
- `pyproject.toml` - Pinned dependency set + pytest testpaths config
- `uv.lock` - Hash-verified reproducible lockfile
- `.python-version` - Pins interpreter to 3.13
- `.gitignore` - D-03 raw-data policy + D-10 provenance sidecars + standard Python ignores
- `config/ repro/ theory/ dgp/ estimators/ experiments/ harness/ deliverable0/ data/ data/fetch/ data/prep/ tests/` - package dirs with `__init__.py`
- `data/raw/.gitkeep data/derived/.gitkeep figures/.gitkeep notebooks/.gitkeep` - tracked placeholders for empty output/data dirs
- `tests/test_env_pins.py` - Asserts pandas<3.0 and numpy/statsmodels/linearmodels pins
- `tests/test_layout.py` - Parametrised assertion that every required package/data dir exists

## Decisions Made
- Pinned Python to 3.13 (not uv-init's default 3.14) to stay inside CLAUDE.md's recommended 3.12/3.13 band while keeping wheel availability for the full stack.
- Kept `pandas>=2.2,<3.0` constraint verbatim; it resolved to 2.3.3, avoiding the unvalidated pandas 3.0 line per CLAUDE.md's "What NOT to Use".
- Used uv application mode (no build-system/packaging block) since the research layout is a set of flat sibling packages, not a distributable wheel.

## Deviations from Plan

None - plan executed exactly as written. (`uv init` defaulted to Python 3.14 and produced a scaffold `main.py`; setting `.python-version`/`requires-python` to the plan-mandated 3.12–3.13 band and removing the unused scaffold file are part of the specified Task 1 action, not deviations.)

## Issues Encountered
None.

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- Plan 01-02 (reproducibility spine: seeded entry point, config, provenance) and plan 01-03 (data staging) can now write into a stable tree with a working `uv run pytest` gate.
- No blockers introduced. Data-sourcing access uncertainty (EU KLEMS / OECD MFP / CQST Zenodo 14011869 / DLEU) remains an open concern for the data-staging plan, unchanged by this plan.

## Known Stubs
None — all created files are either pinned config, empty package markers (`__init__.py`), tracked-dir placeholders (`.gitkeep`), or passing tests. No data-rendering placeholders exist.

## Self-Check: PASSED

All 6 tracked files + SUMMARY.md present on disk; both task commits (39436d7, 199471e) present in git history.

---
*Phase: 01-reproducibility-spine-data-provenance*
*Completed: 2026-07-03*
