"""REPRO-01 enforced gate: no rogue RNG entry point exists in the source tree.

Recursively scans every ``.py`` file under the project's source packages
(excluding ``tests/`` and virtualenv/cache dirs) and asserts that the forbidden
RNG patterns never appear. The ONLY file permitted to contain ``default_rng`` /
``SeedSequence`` is ``repro/rng.py`` — the single choke point (D-08).

If any later phase introduces ``np.random.seed``, a bare ``default_rng(``, a
positional ``.spawn(`` index, or a second ``SeedSequence`` site, this test
fails the build.
"""

from __future__ import annotations

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

# Source packages to scan (design-doc §480 layout + reproducibility utilities).
SOURCE_DIRS = [
    "config",
    "repro",
    "theory",
    "dgp",
    "estimators",
    "experiments",
    "harness",
    "deliverable0",
    "data",
]

EXCLUDE_DIR_NAMES = {"__pycache__", ".venv", ".git", ".pytest_cache", ".ruff_cache"}

# The single sanctioned RNG file — the only place default_rng / SeedSequence live.
CHOKE_POINT = (REPO_ROOT / "repro" / "rng.py").resolve()

# Patterns forbidden EVERYWHERE (including repro/rng.py itself).
FORBIDDEN_EVERYWHERE = {
    "np.random.seed": re.compile(r"np\.random\.seed"),
    "numpy.random.seed": re.compile(r"numpy\.random\.seed"),
    "positional .spawn(": re.compile(r"\.spawn\s*\("),
}

# Patterns forbidden everywhere EXCEPT the choke point.
FORBIDDEN_OUTSIDE_CHOKE_POINT = {
    "default_rng(": re.compile(r"default_rng\s*\("),
    "SeedSequence(": re.compile(r"SeedSequence\s*\("),
}


def _iter_source_files():
    for d in SOURCE_DIRS:
        base = REPO_ROOT / d
        if not base.is_dir():
            continue
        for path in base.rglob("*.py"):
            if EXCLUDE_DIR_NAMES & set(path.parts):
                continue
            yield path


def test_no_forbidden_rng_anywhere():
    offenders: list[str] = []
    for path in _iter_source_files():
        text = path.read_text()
        for label, pattern in FORBIDDEN_EVERYWHERE.items():
            if pattern.search(text):
                offenders.append(f"{path.relative_to(REPO_ROOT)}: forbidden `{label}`")
    assert not offenders, "Rogue RNG entry point(s):\n" + "\n".join(offenders)


def test_default_rng_and_seedsequence_only_in_choke_point():
    offenders: list[str] = []
    for path in _iter_source_files():
        if path.resolve() == CHOKE_POINT:
            continue
        text = path.read_text()
        for label, pattern in FORBIDDEN_OUTSIDE_CHOKE_POINT.items():
            if pattern.search(text):
                offenders.append(f"{path.relative_to(REPO_ROOT)}: `{label}` outside repro/rng.py")
    assert not offenders, (
        "default_rng/SeedSequence may only appear in repro/rng.py:\n" + "\n".join(offenders)
    )


def test_choke_point_actually_holds_the_rng_machinery():
    # Guard against the exemption silently masking a missing choke point.
    text = CHOKE_POINT.read_text()
    assert "default_rng" in text
    assert "SeedSequence" in text
    assert "def get_rng" in text
