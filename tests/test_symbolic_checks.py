"""Pytest wrappers for theory/symbolic_checks.py (THRY-01/03, D-11).

Thin one-line wrappers so pytest (testpaths=["tests"]) collects each sympy
verification individually. All derivation content lives in the algebra note
(source of truth) and is re-encoded independently in theory/symbolic_checks.py;
sympy verifies, never generates.
"""

import numpy as np

from theory import equations, symbolic_checks


def test_share_linearisation():
    """Lemma 0(c): first-order-in-gamma shares match the exact (L0.5)-(L0.6) forms."""
    symbolic_checks.check_share_linearisation()


def test_share_nondegeneracy():
    """Lemma 0 non-degeneracy: d s_K / d mu is not identically zero (Pitfall-1 guard)."""
    symbolic_checks.check_share_nondegeneracy()


def test_shares_sum_to_one():
    """Lemma 0(b): exact measured shares sum to one symbolically."""
    symbolic_checks.check_shares_sum_to_one()


def test_contamination_identity():
    """Lemma 1 (L1.6): definition + Lemma-0 shares reproduce the linearised closed form."""
    symbolic_checks.check_contamination_identity()


def test_measured_mfp_decomposition():
    """Lemma 1 (L1.0): measured_MFP = dZ + U + HALL - CONTAMINATION, exact identity."""
    symbolic_checks.check_measured_mfp_decomposition()


def test_moment_kit():
    """Appendix A (A.1)-(A.5): moments satisfy the defining stationarity recursions."""
    symbolic_checks.check_moment_kit()


def test_iv_plim():
    """Lemma 2 (B.8): hand-derived plim equals the term-by-term Cov expansion."""
    symbolic_checks.check_iv_plim()


def test_rho_additivity():
    """Lemma 2 (B.9)-(B.10): plim is exactly linear in rho with the C_dz(1)/D coefficient."""
    symbolic_checks.check_rho_additivity()


def test_tornqvist_expectation():
    """Lemma 3 (C.6)-(C.7): E[CONTAM_T] matches the moment kit; F is gamma/kappa-free."""
    symbolic_checks.check_tornqvist_expectation()


def test_tornqvist_survival_fraction_broadcast():
    """D-15: the survival fraction broadcasts over parameter grids in one call."""
    f = equations.tornqvist_survival_fraction(
        phi_u=np.linspace(0.5, 0.9, 5), phi_mu=0.7, kappa=0.5
    )
    assert np.shape(f) == (5,)


def test_iv_avar():
    """Section 1 (eq. 1.2): iv_asymptotic_variance matches the population-moment
    2SLS AVar formula (Hayashi ch.3/Wooldridge ch.5), independently re-typed."""
    symbolic_checks.check_iv_avar()
