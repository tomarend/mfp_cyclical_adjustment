"""Pytest wrappers for theory/symbolic_checks.py (THRY-01/03, D-11).

Thin one-line wrappers so pytest (testpaths=["tests"]) collects each sympy
verification individually. All derivation content lives in the algebra note
(source of truth) and is re-encoded independently in theory/symbolic_checks.py;
sympy verifies, never generates.
"""

from theory import symbolic_checks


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
