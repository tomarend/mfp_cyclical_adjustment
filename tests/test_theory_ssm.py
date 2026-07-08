"""Deterministic limit/convergence tests for the SSM closed forms (Lemma 4, App. D).

These are population, numeric tests — no RNG, no data, no scipy (mirrors the
purity rules `tests/test_theory_import_purity.py` enforces on `theory/*.py`).
"""

import numpy as np

from theory.equations import (
    TheoryParams,
    ssm_filter_weights,
    ssm_pseudo_true_bias,
    ssm_system_matrices,
    steady_state_kalman,
)


def test_riccati_converges():
    p = TheoryParams()
    F, H, Q, R = ssm_system_matrices(p)
    P_bar, K_f = steady_state_kalman(F, H, Q, R)

    S = H @ P_bar @ H.T + R
    K = P_bar @ H.T @ np.linalg.solve(S, np.eye(S.shape[0]))
    P_next = F @ (P_bar - K @ S @ K.T) @ F.T + Q
    assert np.max(np.abs(P_next - P_bar)) < 1e-10
    assert np.allclose(P_bar, P_bar.T)
    eigvals = np.linalg.eigvalsh(P_bar)
    assert np.min(eigvals) > -1e-8  # positive semi-definite


def test_filter_stable():
    p = TheoryParams()
    F, H, Q, R = ssm_system_matrices(p)
    _, K_f = steady_state_kalman(F, H, Q, R)
    M = (np.eye(F.shape[0]) - K_f @ H) @ F
    spectral_radius = np.max(np.abs(np.linalg.eigvals(M)))
    assert spectral_radius < 1.0


def test_weights_truncate():
    p = TheoryParams()
    F, H, Q, R = ssm_system_matrices(p)
    W = ssm_filter_weights(F, H, Q, R)
    assert W.ndim == 2 and W.shape[1] == 2
    assert np.max(np.abs(W[-1])) < 1e-10
    # geometric decay: later weight norms do not exceed earlier ones (loosely,
    # comparing the tail to a mid-point sample)
    mid = W.shape[0] // 2
    assert np.linalg.norm(W[-1]) <= np.linalg.norm(W[mid]) + 1e-12


def test_null_limit():
    """At gamma=kappa=rho=delta=0 the mean bias vanishes exactly (D.5a/D.5b unit-DC-gain
    identity). The cyclical bias does NOT vanish exactly at this corner (App. D.5's
    remark: a small, gamma- and kappa-independent trend/cycle leakage residual survives,
    the SSM analogue of Appendix B's level-vs-difference utilisation mismatch) — so we
    assert the mean is null and that the (small) cyclical residual is kappa-independent
    at gamma=0, rather than asserting a false exact zero for the covariance object.
    """
    p0 = TheoryParams(gamma=0.0, kappa=0.0, rho=0.0, delta=0.0)
    result0 = ssm_pseudo_true_bias(p0)
    assert abs(result0["mean_bias"]) < 1e-8

    p1 = TheoryParams(gamma=0.0, kappa=0.9, rho=0.0, delta=0.0)
    result1 = ssm_pseudo_true_bias(p1)
    assert abs(result1["mean_bias"]) < 1e-8
    # cyclical bias at gamma=0 is independent of kappa (CONTAM's cyclical term
    # is c_gamma-proportional and drops out entirely when gamma=0)
    assert abs(result0["cyclical_bias"] - result1["cyclical_bias"]) < 1e-10
    # and it is small relative to a calibrated-gamma bias (order of magnitude check)
    p_gamma = TheoryParams(gamma=0.10, kappa=0.5, rho=0.0, delta=0.0)
    result_gamma = ssm_pseudo_true_bias(p_gamma)
    assert abs(result0["cyclical_bias"]) < abs(result_gamma["cyclical_bias"])


def test_bias_schema():
    p = TheoryParams()
    result = ssm_pseudo_true_bias(p)
    assert set(result.keys()) == {"mean_bias", "cyclical_bias"}


def test_grid_wrapper():
    from dataclasses import replace

    p = replace(TheoryParams(), gamma=np.linspace(0.0, 0.2, 3))
    result = ssm_pseudo_true_bias(p)
    assert result["mean_bias"].shape == (3,)
    assert result["cyclical_bias"].shape == (3,)
    # gamma=0 entry of the grid matches the null test's mean-bias result
    assert abs(result["mean_bias"][0]) < 1e-8
