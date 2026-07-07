"""Executable closed forms for the algebra note (THRY-03, D-13/D-14/D-15).

Every public function implements a numbered equation of ``theory/algebra_note.md``
(the source of truth — hand-derived; sympy verifies in
``theory/symbolic_checks.py``, never generates). This module is a **leaf**: it
imports NumPy and the stdlib only — never ``config/``, ``dgp/``, ``estimators/``
or any other project package (enforced by ``tests/test_theory_import_purity.py``).
It is deterministic: no RNG, no simulation capability, no scipy.

All functions are pure, stateless, and NumPy-broadcastable (D-15): they accept
scalars or arrays and broadcast per NumPy rules, so harness tolerance checks and
parameter-grid sweeps evaluate in one call. ``TheoryParams`` is an optional
convenience container (D-13); every function takes explicit named arguments.

Naming: ``alpha_K_bar``, ``alpha_L_bar``, ``alpha_M_bar`` follow the
``config/config.yaml`` key convention and denote the constant true output
elasticities (algebra_note.md §2.1 notation table). The BGP *measured* shares
are ``cost_shares_exact`` evaluated at ``mu_bar``.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

__all__ = [
    "TheoryParams",
    "cost_shares_exact",
    "cost_shares_linear",
    "contamination_exact",
    "contamination_linear",
    "ar1_var",
    "cross_cov_levels",
    "cov_level_diff",
    "cov_diff_diff",
]


@dataclass(frozen=True)
class TheoryParams:
    """Frozen parameter bundle for the theory closed forms (D-13).

    The first block mirrors ``config/config.yaml`` key names and defaults —
    parity by eyeball, never by import (``theory/`` is a leaf module). The
    second block holds theory-only parameters documented, with one-line
    justifications, in algebra_note.md Appendix E; ``config.yaml`` is extended
    with them only in Phase 4.

    CRS note: ``alpha_K_bar + alpha_L_bar + alpha_M_bar`` must equal 1.0
    (constant returns, algebra_note.md §2.1). The defaults satisfy
    0.13 + 0.35 + 0.52 = 1.0. Not enforced at construction so that sweeps may
    perturb one elasticity at a time before renormalising.

    ``rho`` and ``delta`` are sensitivity parameters swept over ranges — they
    are never inferred from the panel (Constitution 6).
    """

    # --- config.yaml-mirrored fields (same names, same defaults) ---
    mu_bar: float = 0.08
    gamma: float = 0.10
    alpha_K_bar: float = 0.13
    kappa: float = 0.5
    rho: float = 0.0
    delta: float = 0.0
    phi_u: float = 0.7
    phi_mu: float = 0.7
    # --- theory-only fields (algebra_note.md Appendix E) ---
    alpha_L_bar: float = 0.35
    alpha_M_bar: float = 0.52
    b_K: float = 0.3
    b_E: float = 0.3
    beta_CU: float = 1.0
    phi_z: float = 1.0
    sigma_u: float = 1.0
    sigma_mu: float = 1.0
    sigma_dz: float = 0.01
    sigma_eta: float = 0.1
    sigma_nu: float = 0.05


def cost_shares_exact(mu_t, alpha_K_bar, alpha_L_bar, alpha_M_bar):
    """Exact measured cost shares under the KLEMS/GOS convention.

    Implements Lemma 0(b), algebra_note.md §2.2, eqs. (L0.5)-(L0.6):
    labour and materials compensation over revenue, capital compensation
    measured residually as gross operating surplus. This is the Phase-4
    identity-test target (exact, not linearised — Pitfall 6).

    Under CRS, ``s_K = 1 - (alpha_L_bar + alpha_M_bar)/(1 + mu_t)`` equals
    ``(alpha_K_bar + mu_t)/(1 + mu_t)`` — the capital share absorbs the
    cyclical margin. The first form is used so the three shares sum to one
    identically for any inputs; ``alpha_K_bar`` is accepted for signature
    parity with ``TheoryParams`` and the CRS documentation above.

    Parameters
    ----------
    mu_t : scalar or array — price-cost margin path ``mu_bar + gamma*C_mu``.
    alpha_K_bar, alpha_L_bar, alpha_M_bar : true output elasticities.

    Returns
    -------
    (s_K, s_L, s_M) : tuple of arrays broadcast against ``mu_t``.
    """
    del alpha_K_bar  # enters only via CRS: s_K = (alpha_K_bar + mu_t)/(1 + mu_t)
    mu_t = np.asarray(mu_t, dtype=float)
    s_L = alpha_L_bar / (1.0 + mu_t)
    s_M = alpha_M_bar / (1.0 + mu_t)
    s_K = 1.0 - (alpha_L_bar + alpha_M_bar) / (1.0 + mu_t)
    return s_K, s_L, s_M


def cost_shares_linear(C_mu, gamma, mu_bar, alpha_K_bar, alpha_L_bar, alpha_M_bar):
    """Measured cost shares linearised to first order in gamma.

    Implements Lemma 0(c), algebra_note.md §2.2, eqs. (L0.8)-(L0.9): share
    deviations from BGP are proportional to ``gamma*C_mu/(1+mu_bar)**2`` —
    flexible-input shares fall, the capital share rises, when the margin is
    above trend. This is the closed-form-lemma object; the exact counterpart
    is :func:`cost_shares_exact`.

    Parameters
    ----------
    C_mu : scalar or array — margin-factor level ``C_{mu,t}``.
    gamma, mu_bar : margin cyclicality and BGP margin.
    alpha_K_bar, alpha_L_bar, alpha_M_bar : true output elasticities.

    Returns
    -------
    (s_K, s_L, s_M) : tuple of arrays broadcast against ``C_mu``.
    """
    del alpha_K_bar  # enters only via CRS, as in cost_shares_exact
    C_mu = np.asarray(C_mu, dtype=float)
    defl = gamma * C_mu / (1.0 + mu_bar) ** 2
    s_L = alpha_L_bar / (1.0 + mu_bar) - alpha_L_bar * defl
    s_M = alpha_M_bar / (1.0 + mu_bar) - alpha_M_bar * defl
    s_K = 1.0 - (alpha_L_bar + alpha_M_bar) / (1.0 + mu_bar) + (
        alpha_L_bar + alpha_M_bar
    ) * defl
    return s_K, s_L, s_M


def contamination_exact(shares_bar, shares_t, dX):
    """Generic exact contamination term ``sum_j (alpha_j_bar - alpha_j_t) * dX_j_t``.

    Implements the definition in Lemma 1, algebra_note.md §2.3, eq. (L1.4)
    (design-doc "key equation"): multiplicative in input growth, never an
    additive shock (Constitution 7). This is the Phase-4 identity-test target.

    Parameters
    ----------
    shares_bar : array — BGP shares, leading factor axis of length 3, order K/L/M.
    shares_t : array — time-t measured shares, broadcastable with ``shares_bar``.
    dX : array — observed input growth ``(dX_K, dX_L, dX_M)``, same factor axis.

    Returns
    -------
    array — contamination per period, factor axis summed out.
    """
    shares_bar = np.asarray(shares_bar, dtype=float)
    shares_t = np.asarray(shares_t, dtype=float)
    dX = np.asarray(dX, dtype=float)
    return np.sum((shares_bar - shares_t) * dX, axis=0)


def contamination_linear(C_mu, dX_K, dX_L, dX_M, gamma, mu_bar, alpha_L_bar, alpha_M_bar):
    """Linearised contamination closed form (first order in gamma).

    Implements Lemma 1, algebra_note.md §2.3, eq. (L1.6):
    ``gamma*C_mu/(1+mu_bar)**2 * (alpha_L*(dX_L-dX_K) + alpha_M*(dX_M-dX_K))``.
    Loads on the *level* ``C_{mu,t}`` times input-growth differentials relative
    to capital (the timing box in the note: contrast with ``U_t``, which loads
    on the first difference of ``C_u``). Capital intensity enters through the
    weights ``alpha_L + alpha_M = 1 - alpha_K``.

    Parameters
    ----------
    C_mu : scalar or array — margin-factor level.
    dX_K, dX_L, dX_M : scalar or array — observed input growth rates.
    gamma, mu_bar, alpha_L_bar, alpha_M_bar : parameters as in the note.

    Returns
    -------
    array — linearised contamination, broadcast over all array inputs.
    """
    C_mu = np.asarray(C_mu, dtype=float)
    bracket = alpha_L_bar * (np.asarray(dX_L, dtype=float) - np.asarray(dX_K, dtype=float)) + (
        alpha_M_bar * (np.asarray(dX_M, dtype=float) - np.asarray(dX_K, dtype=float))
    )
    return gamma * C_mu / (1.0 + mu_bar) ** 2 * bracket


def ar1_var(phi, sigma):
    """Stationary variance of an AR(1) process.

    Implements eq. (A.1), algebra_note.md Appendix A:
    ``Var(C) = sigma**2 / (1 - phi**2)``.
    """
    phi = np.asarray(phi, dtype=float)
    return np.asarray(sigma, dtype=float) ** 2 / (1.0 - phi**2)


def cross_cov_levels(h, phi_a, phi_b, kappa, sigma_a, sigma_b):
    """Lag-h cross-covariance of two correlated AR(1) levels, ``Cov(A_t, B_{t-h})``.

    Implements eq. (A.3), algebra_note.md Appendix A:
    ``C_AB(h) = phi_a**max(h,0) * phi_b**max(-h,0) * kappa*sigma_a*sigma_b/(1-phi_a*phi_b)``.
    The lag argument ``h`` is explicit (integer, scalar or array; ``h`` may be
    negative — the ``phi_b`` branch) so instrument timing is never implicit
    (Pitfall 3). Own-factor moments: pass ``kappa=1, phi_a=phi_b, sigma_a=sigma_b``.
    """
    h = np.asarray(h)
    phi_a = np.asarray(phi_a, dtype=float)
    phi_b = np.asarray(phi_b, dtype=float)
    c0 = kappa * sigma_a * sigma_b / (1.0 - phi_a * phi_b)
    return phi_a ** np.maximum(h, 0) * phi_b ** np.maximum(-h, 0) * c0


def cov_level_diff(h, phi_a, phi_b, kappa, sigma_a, sigma_b):
    """Level-difference covariance ``Cov(A_t, dB_{t-h})``.

    Implements eq. (A.4), algebra_note.md Appendix A:
    ``C_AB(h) - C_AB(h+1)``. Used wherever a level (e.g. contamination's
    ``C_mu`` loading) meets a difference (e.g. ``U_t``'s ``ΔC_u`` loading).
    """
    return cross_cov_levels(h, phi_a, phi_b, kappa, sigma_a, sigma_b) - cross_cov_levels(
        np.asarray(h) + 1, phi_a, phi_b, kappa, sigma_a, sigma_b
    )


def cov_diff_diff(h, phi_a, phi_b, kappa, sigma_a, sigma_b):
    """Difference-difference covariance ``Cov(dA_t, dB_{t-h})``.

    Implements eq. (A.5), algebra_note.md Appendix A:
    ``2*C_AB(h) - C_AB(h+1) - C_AB(h-1)``. Own-factor case at ``h=0`` reduces
    to the textbook ``Var(dA) = 2*Var(A)*(1-phi)``.
    """
    h = np.asarray(h)
    c = lambda lag: cross_cov_levels(lag, phi_a, phi_b, kappa, sigma_a, sigma_b)  # noqa: E731
    return 2.0 * c(h) - c(h + 1) - c(h - 1)
