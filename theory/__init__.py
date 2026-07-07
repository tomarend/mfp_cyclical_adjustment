"""Theory layer: hand-derived closed forms made executable (THRY-01/02/03).

Leaf module (D-13): depends on NumPy and the stdlib only — never on config/,
dgp/, estimators/ or any other project package (enforced structurally by
tests/test_theory_import_purity.py). Source of truth: theory/algebra_note.md.
"""

from .equations import (
    TheoryParams,
    ar1_var,
    contamination_exact,
    contamination_linear,
    cost_shares_exact,
    cost_shares_linear,
    cov_diff_diff,
    cov_level_diff,
    cross_cov_levels,
)

__all__ = [
    "TheoryParams",
    "ar1_var",
    "contamination_exact",
    "contamination_linear",
    "cost_shares_exact",
    "cost_shares_linear",
    "cov_diff_diff",
    "cov_level_diff",
    "cross_cov_levels",
]
