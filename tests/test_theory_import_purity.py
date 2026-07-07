"""THRY-03 / D-13 structural gate: theory/ is a dependency-free leaf module.

AST-parses every ``theory/*.py`` and asserts its absolute imports lie inside a
strict allowlist. ``theory/`` may depend on NumPy and the stdlib only;
``theory/symbolic_checks.py`` may additionally import sympy and
``theory.equations`` (it cross-checks the NumPy closed forms symbolically).

Unlike a "dgp/ is empty" assertion, this gate stays green forever: when Phase 4
populates ``dgp/`` and ``estimators/``, the rule "theory/ never imports them"
remains exactly as enforceable as it is today.

Why AST, not regex (the Phase-1 chokepoint idiom): imports are structured
syntax — ``ast.parse`` exactly catches ``from dgp import x`` and
``import dgp.core as c`` while ignoring the string "dgp" in comments or
docstrings. Relative imports (level >= 1) are intra-package and allowed.
"""

from __future__ import annotations

import ast
from pathlib import Path

THEORY = Path(__file__).resolve().parent.parent / "theory"

# Allowlist for every theory/*.py module.
ALLOWED = {"numpy", "dataclasses", "typing", "math", "__future__"}
# symbolic_checks.py only: sympy (verification) + theory (cross-checks equations.py).
ALLOWED_SYMBOLIC = ALLOWED | {"sympy", "theory"}

# Project packages theory/ must never touch (D-13: leaf module, zero project deps).
FORBIDDEN = {
    "config",
    "dgp",
    "estimators",
    "harness",
    "experiments",
    "repro",
    "data",
    "deliverable0",
}


def _top_level_imports(path: Path) -> set[str]:
    """Top-level package names from absolute imports in ``path``.

    Collects ``ast.Import`` names and absolute ``ast.ImportFrom`` modules
    (level == 0). Relative imports (level >= 1) are intra-package and skipped.
    """
    tree = ast.parse(path.read_text())
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            names.add(node.module.split(".")[0])
    return names


def _theory_modules() -> list[Path]:
    return sorted(THEORY.glob("*.py"))


def test_theory_is_a_leaf_module():
    """No theory/*.py imports any project package (config, dgp, estimators, ...)."""
    offenders: list[str] = []
    for py in _theory_modules():
        bad = _top_level_imports(py) & FORBIDDEN
        if bad:
            offenders.append(f"theory/{py.name}: forbidden import(s) {sorted(bad)}")
    assert not offenders, (
        "theory/ must stay a leaf module (D-13/THRY-03):\n" + "\n".join(offenders)
    )


def test_theory_imports_within_allowlist():
    """Every theory/*.py import is inside the explicit allowlist."""
    offenders: list[str] = []
    for py in _theory_modules():
        allowed = ALLOWED_SYMBOLIC if py.name == "symbolic_checks.py" else ALLOWED
        extra = _top_level_imports(py) - allowed
        if extra:
            offenders.append(f"theory/{py.name}: import(s) outside allowlist {sorted(extra)}")
    assert not offenders, (
        "theory/ imports must lie inside the allowlist:\n" + "\n".join(offenders)
    )
