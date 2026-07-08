"""Theory layer: hand-derived closed forms made executable (THRY-01/02/03).

Leaf module (D-13): depends on NumPy and the stdlib only — never on config/,
dgp/, estimators/ or any other project package (enforced structurally by
tests/test_theory_import_purity.py). Source of truth: theory/algebra_note.md.
"""

from .equations import (
    TheoryParams,
    ar1_var,
    bias_by_case,
    classify,
    contamination_exact,
    contamination_linear,
    cost_shares_exact,
    cost_shares_linear,
    cov_diff_diff,
    cov_level_diff,
    cross_cov_levels,
    iv_asymptotic_variance,
    iv_bias,
    iv_plim,
    rho_perturbation_term,
    ssm_filter_weights,
    ssm_pseudo_true_bias,
    ssm_system_matrices,
    steady_state_kalman,
    tornqvist_contamination_expectation,
    tornqvist_survival_fraction,
)

__all__ = [
    "TheoryParams",
    "ar1_var",
    "bias_by_case",
    "classify",
    "contamination_exact",
    "contamination_linear",
    "cost_shares_exact",
    "cost_shares_linear",
    "cov_diff_diff",
    "cov_level_diff",
    "cross_cov_levels",
    "iv_asymptotic_variance",
    "iv_bias",
    "iv_plim",
    "rho_perturbation_term",
    "ssm_filter_weights",
    "ssm_pseudo_true_bias",
    "ssm_system_matrices",
    "steady_state_kalman",
    "tornqvist_contamination_expectation",
    "tornqvist_survival_fraction",
]
