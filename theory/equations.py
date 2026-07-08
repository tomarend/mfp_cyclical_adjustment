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

from dataclasses import dataclass, replace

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
    "iv_plim",
    "rho_perturbation_term",
    "iv_bias",
    "bias_by_case",
    "tornqvist_contamination_expectation",
    "tornqvist_survival_fraction",
    "ssm_system_matrices",
    "steady_state_kalman",
    "ssm_filter_weights",
    "ssm_pseudo_true_bias",
    "iv_asymptotic_variance",
    "classify",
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
    # --- Plan 02-02 extensions (algebra_note.md Appendix B/E; extend, never rename) ---
    B_bar: float = 0.01
    b_lev: float = 0.0
    b_dif: float = 0.5
    phi_dz: float = 0.0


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


# --------------------------------------------------------------------------
# Lemma 2 — IV plim, per-period bias, estimand cases (algebra_note.md App. B)
# --------------------------------------------------------------------------


def _lambda_util(p: TheoryParams):
    """Utilisation+effort loading ``lambda_U = alpha_K*b_K + alpha_L*b_E`` (Lemma 1)."""
    return p.alpha_K_bar * p.b_K + p.alpha_L_bar * p.b_E


def _c_gamma(p: TheoryParams):
    """Contamination deflation coefficient ``c_gamma = gamma/(1+mu_bar)**2`` (L1.6)."""
    return p.gamma / (1.0 + p.mu_bar) ** 2


def _iv_denominator(p: TheoryParams):
    """First-stage covariance ``Cov(z_{t-1}, dCU_t)``, Lemma 2, eq. (B.7).

    Assembled from the Appendix-A moment kit with the explicit instrument lag
    ``h = -1`` (``Cov(X_{t-1}, C_{u,t}) = C_XU(-1)`` for each z-side component
    ``X``; Pitfall 3 — the lag is never implicit). Equals
    ``beta_CU*phi_u*(phi_z*V_u + delta*C_0)``.
    """
    cov_zu = p.phi_z * cross_cov_levels(
        -1, p.phi_u, p.phi_u, 1.0, p.sigma_u, p.sigma_u
    ) + p.delta * cross_cov_levels(-1, p.phi_mu, p.phi_u, p.kappa, p.sigma_mu, p.sigma_u)
    return p.beta_CU * cov_zu


def iv_plim(params: TheoryParams, variant: str = "free"):
    """Population 2SLS estimand of the CQST eq.-21 regression (Lemma 2).

    ``variant="free"`` implements the closed form of algebra_note.md eq. (B.8):
    ``Cov(z_{t-1}, y_t)/Cov(z_{t-1}, dCU_t)`` for the profit-level-adjusted
    residual ``y_t = dZ_t + U_t - CONTAMINATION_t`` (eq. (B.2) — the note states
    explicitly which adjusted residual the lemma analyses). Every moment is a
    named Appendix-A kit call with the explicit instrument lag ``h = -1``
    (``z_{t-1}`` vs time-``t`` regressand); the rho term uses the lag-1
    technology-growth autocovariance ``C_dz(1)`` of eq. (B.4) and is identically
    zero at the i.i.d. baseline ``phi_dz = 0`` (remark after (B.10)).

    ``variant="convention"`` returns the fixed true-utilisation-loading
    coefficient ``(alpha_K_bar*b_K + alpha_L_bar*b_E)/beta_CU`` (eq. (B.11)):
    the researcher removes the utilisation component with a known loading, so
    the convention residual bias is pure contamination (eq. (B.12)).

    ``rho`` and ``delta`` are sensitivity parameters swept over ranges; they are
    never inferred from the panel (Constitution 6).
    """
    if variant == "convention":
        return _lambda_util(params) / params.beta_CU
    if variant != "free":
        raise ValueError(f"variant must be 'free' or 'convention', got {variant!r}")
    p = params
    # (B.6) numerator, term by term. Utilisation: Cov(X_{t-1}, dC_{u,t}), kit (A.4) at h=-1.
    num_util = _lambda_util(p) * (
        p.phi_z * cov_level_diff(-1, p.phi_u, p.phi_u, 1.0, p.sigma_u, p.sigma_u)
        + p.delta * cov_level_diff(-1, p.phi_mu, p.phi_u, p.kappa, p.sigma_mu, p.sigma_u)
    )
    # Contamination: -c_gamma*B_bar*Cov(X_{t-1}, C_{mu,t}), kit (A.3) at h=-1.
    num_contam = -_c_gamma(p) * p.B_bar * (
        p.phi_z * cross_cov_levels(-1, p.phi_u, p.phi_mu, p.kappa, p.sigma_u, p.sigma_mu)
        + p.delta * cross_cov_levels(-1, p.phi_mu, p.phi_mu, 1.0, p.sigma_mu, p.sigma_mu)
    )
    # Exclusion violation: rho*C_dz(1), kit (A.3) own-factor at h=1 (eq. (B.4)).
    num_rho = p.rho * cross_cov_levels(1, p.phi_dz, p.phi_dz, 1.0, p.sigma_dz, p.sigma_dz)
    return (num_util + num_contam + num_rho) / _iv_denominator(p)


def rho_perturbation_term(params: TheoryParams):
    """Additive exclusion-violation term of the IV plim (D-07), eq. (B.10).

    Implements Lemma 2, eqs. (B.9)-(B.10) of algebra_note.md: because ``z`` is
    linear in its components, ``iv_plim(rho) == iv_plim(rho=0) +
    rho_perturbation_term(params)`` exactly, with the term equal to
    ``rho*C_dz(1)/D = rho*phi_dz*sigma_dz**2/(1-phi_dz**2) / Cov(z_{t-1}, dCU_t)``.
    At the i.i.d. baseline ``phi_dz = 0`` the term is identically zero: the
    lag-1 instrument timing mechanically neutralises an i.i.d. exclusion
    violation (remark after (B.10)). ``rho`` is a sensitivity parameter swept
    over a range, never inferred from the panel (Constitution 6).
    """
    p = params
    c_dz_1 = cross_cov_levels(1, p.phi_dz, p.phi_dz, 1.0, p.sigma_dz, p.sigma_dz)
    return p.rho * c_dz_1 / _iv_denominator(p)


def iv_bias(params: TheoryParams, variant: str = "free"):
    """Per-period adjusted-TFP-growth bias vs planted dZ_t (D-06 headline object).

    Implements Lemma 2, algebra_note.md eqs. (B.13)-(B.16), at the population
    plim. Returns a dict with keys:

    - ``"mean_bias"``: ``E[B_IV] = -c_gamma*C_0*(b_lev + b_dif*(1-phi_mu))``
      (eq. (B.14)) — identical across variants, driven by the bracket's
      *cyclical* loadings (the mean-bracket term drops since ``E[C_mu] = 0``;
      only the margin-factor/bracket cross-moments survive).
    - ``"cyclical_bias"``: ``Cov(B_IV, C_{u,t})`` (eqs. (B.15)-(B.16)) — the
      systematic cyclical component that the cumulation corollary (Plan 02-04)
      conditions on, driven by the *mean* bracket ``B_bar``.
    """
    p = params
    mean_bias = -_c_gamma(p) * (
        p.b_lev * cross_cov_levels(0, p.phi_mu, p.phi_u, p.kappa, p.sigma_mu, p.sigma_u)
        + p.b_dif * cov_level_diff(0, p.phi_mu, p.phi_u, p.kappa, p.sigma_mu, p.sigma_u)
    )
    # Margin term of the cyclical bias: -c_gamma*B_bar*C_0 (both variants' shared piece).
    contam_cyc = -_c_gamma(p) * p.B_bar * cross_cov_levels(
        0, p.phi_mu, p.phi_u, p.kappa, p.sigma_mu, p.sigma_u
    )
    if variant == "convention":
        # (B.16): pure contamination — the survey-noise term is acyclical.
        cyclical = contam_cyc
    elif variant == "free":
        # (B.15), general form: Cov(U_t, C_u) - Cov(CONTAM, C_u) - plim*Cov(dCU, C_u).
        cyclical = (
            _lambda_util(p) * cov_level_diff(0, p.phi_u, p.phi_u, 1.0, p.sigma_u, p.sigma_u)
            + contam_cyc
            - iv_plim(p, "free") * p.beta_CU * ar1_var(p.phi_u, p.sigma_u)
        )
    else:
        raise ValueError(f"variant must be 'free' or 'convention', got {variant!r}")
    return {"mean_bias": mean_bias, "cyclical_bias": cyclical}


_CASE_CORNERS = {
    "i": dict(kappa=0.99, delta=0.0, rho=0.0),
    "ii": dict(kappa=0.0, delta=0.0, rho=0.0),
    "iii": dict(kappa=0.5, delta=0.5, rho=0.0),
}

_CASE_LABELS = {
    "i": "collinear/absorbed",
    "ii": "convention bias",
    "iii": "exclusion failure",
}


def bias_by_case(case: str, params: TheoryParams):
    """Estimand-case dispatcher (Constitution 5 made executable; D-08).

    Implements Lemma 2 §B.6 of algebra_note.md, evaluating the closed-form
    biases (B.14)-(B.16) and plims (B.8)/(B.11) at the harness corner
    semantics (design-doc harness tests 2-4):

    - ``"i"`` — estimand case (i), collinear/absorbed: ``kappa = 0.99``,
      ``delta = 0``. The free coefficient absorbs the margin loading; the
      convention variant retains the gamma-proportional bias.
    - ``"ii"`` — estimand case (ii), convention bias: ``kappa = 0``,
      ``delta = 0``. The instrument is orthogonal to the margin; the residual
      bias IS the contamination term.
    - ``"iii"`` — estimand case (iii), exclusion failure: ``delta = 0.5``,
      ``kappa = 0.5``. The instrument transmits the margin directly; the free
      bias exceeds the convention bias by the delta-proportional term.

    Never report cases (ii) or (iii) as "valid exclusion yet biased" without
    the case name (Constitution 5). ``rho = 0`` at every corner (D-07); the
    additive (B.10) term shifts the corners continuously in rho.
    """
    if case not in _CASE_CORNERS:
        raise ValueError(f"case must be one of 'i', 'ii', 'iii'; got {case!r}")
    corner = replace(params, **_CASE_CORNERS[case])
    return {
        "case": case,
        "label": _CASE_LABELS[case],
        "corner": dict(_CASE_CORNERS[case]),
        "free": {**iv_bias(corner, "free"), "plim": iv_plim(corner, "free")},
        "convention": {
            **iv_bias(corner, "convention"),
            "plim": iv_plim(corner, "convention"),
        },
    }


# --------------------------------------------------------------------------
# Lemma 3 — Tornqvist survival (algebra_note.md App. C)
# --------------------------------------------------------------------------


def tornqvist_contamination_expectation(params: TheoryParams):
    """Expected contamination under two-year moving-average (Tornqvist) shares.

    Implements Lemma 3, algebra_note.md eq. (C.6):
    ``E[CONTAM_T] = (c_gamma*C_0/2)*(b_lev*(1-phi_u) + b_dif*(2-phi_u-phi_mu))``,
    assembled from the Appendix-A kit — the level-difference moment (A.4) and
    the difference-difference moment (A.5), both at ``h = 0`` — after the
    level-to-half-difference replacement ``C_{mu,t} -> dC_{mu,t}/2`` of
    eq. (C.5). Proportional to ``kappa`` (through ``C_0``) and to ``gamma``.
    """
    p = params
    return 0.5 * _c_gamma(p) * (
        p.b_lev * cov_level_diff(0, p.phi_u, p.phi_mu, p.kappa, p.sigma_u, p.sigma_mu)
        + p.b_dif * cov_diff_diff(0, p.phi_u, p.phi_mu, p.kappa, p.sigma_u, p.sigma_mu)
    )


def tornqvist_survival_fraction(phi_u, phi_mu, kappa, gamma=None, b_lev=None, b_dif=None, **kwargs):
    """Tornqvist survival fraction ``F = E[CONTAM_T]/E[CONTAM_BGP]`` (Lemma 3).

    Implements algebra_note.md eq. (C.7) — the projection-weight choice HARN-05
    measures (the ratio of mean, hence cumulated, contamination; see the
    "Projection weight" paragraph of App. C.4):
    ``F = (b_lev*(1-phi_u) + b_dif*(2-phi_u-phi_mu)) / (2*(b_lev + b_dif*(1-phi_mu)))``.

    ``kappa`` and ``gamma`` are accepted per the D-14 export wording even
    though both cancel to first order (App. C.4: ``gamma`` scales, and
    ``kappa`` scales via ``C_0``, both expectations equally); the cancellation
    is sympy-verified in ``check_tornqvist_expectation``. The returned array
    broadcasts over all supplied parameter grids (D-15). Extra keyword
    arguments (e.g. sigmas, which also cancel) are accepted and ignored.
    ``b_lev``/``b_dif`` default to the ``TheoryParams`` values (App. E).
    """
    if b_lev is None:
        b_lev = TheoryParams.b_lev
    if b_dif is None:
        b_dif = TheoryParams.b_dif
    phi_u = np.asarray(phi_u, dtype=float)
    phi_mu = np.asarray(phi_mu, dtype=float)
    num = b_lev * (1.0 - phi_u) + b_dif * (2.0 - phi_u - phi_mu)
    den = 2.0 * (b_lev + b_dif * (1.0 - phi_mu))
    frac = num / den
    # kappa/gamma cancel analytically (C.7) but participate in broadcasting.
    frac = frac + 0.0 * np.asarray(kappa, dtype=float)
    if gamma is not None:
        frac = frac + 0.0 * np.asarray(gamma, dtype=float)
    return frac


# --------------------------------------------------------------------------
# Lemma 4 — SSM pseudo-true bias (algebra_note.md App. D)
# --------------------------------------------------------------------------


def ssm_system_matrices(params: TheoryParams):
    """Misspecified bivariate UC model's state-space matrices (Lemma 4, eq. D.1/D.2).

    Hard-codes ``algebra_note.md`` Appendix D's calibration mapping (D.2a)-(D.2d):
    the 3-state ``[tau, c, c_lag]`` companion-form cycle is calibrated to track
    ``C_u,t`` *exactly* (``phi_1=phi_u``, ``phi_2=0``, ``sigma_xi=sigma_u``); the
    observation loading ``(h_c, h_c_lag) = (lambda_U, -lambda_U)`` reproduces
    ``U_t = lambda_U*Delta C_u,t`` exactly via the companion-form lag (the D.1
    box generalising the design doc's schematic ``tau_t + c_t``); the CU-survey
    loading ``lambda = beta_CU`` reproduces ``dCU_t`` exactly. Trend innovation
    ``sigma_zeta = sigma_dz`` (D.2, boxed); ``sigma_epsilon = 0`` (D.2d) since
    the calibration is exact at gamma=0 up to the trend's own random-walk
    assumption (D.2's closing paragraph — the only remaining misspecification).

    Returns
    -------
    (F, H, Q, R) : 3x3, 2x3, 3x3, 2x2 ndarrays.
    """
    p = params
    lambda_U = _lambda_util(p)
    F = np.array(
        [[1.0, 0.0, 0.0], [0.0, p.phi_u, 0.0], [0.0, 1.0, 0.0]], dtype=float
    )
    H = np.array([[1.0, lambda_U, -lambda_U], [0.0, p.beta_CU, 0.0]], dtype=float)
    Q = np.diag([p.sigma_dz**2, p.sigma_u**2, 0.0])
    R = np.diag([0.0, p.sigma_nu**2])
    return F, H, Q, R


def steady_state_kalman(F, H, Q, R, tol=1e-12, max_iter=100_000):
    """Steady-state predicted covariance and filtered gain (Lemma 4, eq. D.3).

    Fixed-point iteration on the discrete Riccati recursion for
    ``x' = Fx + w``, ``y = Hx + v``; pure NumPy, deterministic, no scipy.
    Returns the **filtered (a posteriori)** gain ``K_f = P_bar @ H.T @ inv(S)``
    (algebra_note.md's boxed gain convention, eq. D.3) — not the predicted-form
    gain ``F @ K_f`` used by some textbook presentations. Uses
    ``np.linalg.solve``, never explicit matrix inversion.

    Raises
    ------
    RuntimeError
        If the recursion does not converge within ``max_iter`` steps.
    """
    n = F.shape[0]
    P = np.eye(n)
    for _ in range(max_iter):
        S = H @ P @ H.T + R
        K = P @ H.T @ np.linalg.solve(S, np.eye(S.shape[0]))
        P_next = F @ (P - K @ S @ K.T) @ F.T + Q
        if np.max(np.abs(P_next - P)) < tol:
            S_bar = H @ P_next @ H.T + R
            K_f = P_next @ H.T @ np.linalg.solve(S_bar, np.eye(S_bar.shape[0]))
            return P_next, K_f
        P = P_next
    raise RuntimeError("Riccati fixed-point iteration did not converge")


def ssm_filter_weights(F, H, Q, R, weight_tol=1e-10):
    """Truncated trend-extraction filter weights (Lemma 4, eq. D.4a-D.4b).

    At the steady-state filtered gain ``K_f`` (:func:`steady_state_kalman`),
    the trend estimate is the fixed linear filter
    ``tau_hat_{t|t} = sum_h w_h' y_{t-h}`` with ``w_h' = e1' M^h K_f`` and
    ``M = (I - K_f H) F`` (the boxed closed-loop transition, eq. D.3's gain
    convention). Truncates when ``max_i |w_h,i| < weight_tol``; geometric
    decay is guaranteed by ``spec(M) < 1`` (``test_filter_stable``).

    Returns
    -------
    ndarray, shape ``(H*+1, 2)`` — row ``h`` is ``w_h`` (2-vector on
    ``[measured_MFP_{t-h}, dCU_{t-h}]``).
    """
    n = F.shape[0]
    _, K_f = steady_state_kalman(F, H, Q, R)
    M = (np.eye(n) - K_f @ H) @ F
    weights = []
    M_h = np.eye(n)
    max_h = 10_000
    for h in range(max_h):
        w_h = (M_h @ K_f)[0, :]
        weights.append(w_h)
        if h > 5 and np.max(np.abs(w_h)) < weight_tol:
            break
        M_h = M_h @ M
    else:
        raise RuntimeError("SSM filter weights did not truncate within max_h lags")
    return np.array(weights)


def _ssm_bias_scalar(p: TheoryParams):
    """Scalar core of :func:`ssm_pseudo_true_bias` — assumes every field of
    ``p`` is a plain Python/NumPy scalar (RESEARCH Pattern 4: the Riccati
    fixed point is a per-point matrix computation, never einsum-vectorised
    across a grid).
    """
    F, H, Q, R = ssm_system_matrices(p)
    W = ssm_filter_weights(F, H, Q, R)
    w1 = W[:, 0]
    w2 = W[:, 1]
    h = np.arange(len(w1), dtype=float)

    # Mean bias: unit-DC-gain identity (D.5a-D.5b) — identical to iv_bias's
    # variant-independent mean_bias (B.14); reused directly (same formula).
    mean_bias = -_c_gamma(p) * (
        p.b_lev * cross_cov_levels(0, p.phi_mu, p.phi_u, p.kappa, p.sigma_mu, p.sigma_u)
        + p.b_dif * cov_level_diff(0, p.phi_mu, p.phi_u, p.kappa, p.sigma_mu, p.sigma_u)
    )

    # Cyclical bias: eq. (D.5c)-(D.5), a convergent lag-h sum over the
    # (population, numerically-solved) filter weights.
    lambda_U = _lambda_util(p)
    c_gamma = _c_gamma(p)
    cov_y1 = lambda_U * cov_level_diff(
        h, p.phi_u, p.phi_u, 1.0, p.sigma_u, p.sigma_u
    ) - c_gamma * p.B_bar * cross_cov_levels(
        h, p.phi_u, p.phi_mu, p.kappa, p.sigma_u, p.sigma_mu
    )
    cov_y2 = p.beta_CU * cross_cov_levels(h, p.phi_u, p.phi_u, 1.0, p.sigma_u, p.sigma_u)
    cyclical_bias = np.sum(w1 * cov_y1 + w2 * cov_y2)

    return float(mean_bias), float(cyclical_bias)


def ssm_pseudo_true_bias(params: TheoryParams):
    """Population pseudo-true bias of the SSM trend-growth object (Lemma 4).

    Implements algebra_note.md eqs. (D.5a)-(D.5): substitutes the true laws of
    motion into the fixed steady-state filter (:func:`ssm_filter_weights`) and
    evaluates the bias against the planted ``dZ_t`` using the Appendix-A
    moment kit. Returns ``{"mean_bias": ..., "cyclical_bias": ...}`` — schema-
    identical to :func:`iv_bias`, so Plan 02-04's classifier consumes both
    estimators uniformly.

    ``mean_bias`` is *exactly* :func:`iv_bias`'s mean bias by the unit-DC-gain
    identity (D.5a-D.5b) — both estimators share the identical mean-bias term.
    ``cyclical_bias`` is a convergent lag-``h`` sum (eq. D.5) over the
    (population, numerically-solved) filter weights; it does not vanish
    exactly at ``gamma=0`` (App. D.5's remark: a small, gamma/kappa-
    independent trend/cycle leakage residual survives, the SSM analogue of
    Appendix B's level-vs-difference utilisation mismatch).

    Grid inputs (any ``TheoryParams`` field an array) broadcast per D-15 via
    an explicit Python loop over the broadcast parameter combinations
    (RESEARCH Pattern 4 anti-pattern note: never einsum-vectorise the
    Riccati across a grid).
    """
    from dataclasses import fields

    field_names = [f.name for f in fields(TheoryParams)]
    values = {name: getattr(params, name) for name in field_names}
    if not any(np.ndim(v) > 0 for v in values.values()):
        mean_bias, cyclical_bias = _ssm_bias_scalar(params)
        return {"mean_bias": mean_bias, "cyclical_bias": cyclical_bias}

    broadcast = np.broadcast_arrays(*(np.asarray(v) for v in values.values()))
    shape = broadcast[0].shape
    flat = {name: arr.ravel() for name, arr in zip(field_names, broadcast)}
    n = flat[field_names[0]].size
    mean_out = np.empty(n)
    cyc_out = np.empty(n)
    for i in range(n):
        point = TheoryParams(**{name: flat[name][i].item() for name in field_names})
        mean_out[i], cyc_out[i] = _ssm_bias_scalar(point)
    return {"mean_bias": mean_out.reshape(shape), "cyclical_bias": cyc_out.reshape(shape)}


# --------------------------------------------------------------------------
# Section 1 — Proposition 1 made executable (algebra_note.md, Plan 02-04)
# --------------------------------------------------------------------------


def iv_asymptotic_variance(params: TheoryParams, T: int | float | None = None):
    """Textbook just-identified 2SLS asymptotic variance (Section 1, eq. 1.2).

    Implements the population-moment form ``sigma_eps**2 * E[z_{t-1}**2] /
    Cov(z_{t-1}, dCU_t)**2`` (Hayashi ch. 3 / Wooldridge ch. 5 — a standard,
    cited result, not re-derived; RESEARCH Don't-Hand-Roll), assembled
    entirely from the Appendix-A moment kit plus ``TheoryParams``' noise
    scales (``sigma_eta``, ``sigma_nu``).

    ``sigma_eps**2`` is the population residual variance of the *linear*
    (pre-contamination) part of the adjusted residual against ``dCU_t``,
    ``y^{lin}_t = dZ_t + U_t``, i.e. ``Var(y^{lin}) - Cov(y^{lin}, dCU)**2 /
    Var(dCU)``. Deliberately omitted: ``CONTAMINATION_t``'s own variance
    contribution, which is a product of two cyclical factors and would
    require a new fourth-moment (Isserlis) derivation outside the existing
    second-moment kit — exactly the "re-deriving from scratch" this function
    is scoped to avoid (Don't-Hand-Roll). This keeps ``iv_asymptotic_variance``
    a supporting quantity for the partial MSE-dominance metric of Proposition
    1(c); the SSM's own sampling variance, and the full bias-plus-variance
    comparison, are deferred to the Phase-6 tiny Monte Carlo (D-04).

    ``E[z_{t-1}**2] = Var(z_{t-1})`` (mean zero) is assembled from the same
    instrument components as :func:`iv_plim`'s denominator (A.1)-(A.2).

    With ``T`` given, returns the finite-sample-scaled ``AVar/T`` consumed by
    :func:`classify`'s dominance ratio; with ``T=None``, returns the
    population ``AVar``.
    """
    p = params
    lambda_U = _lambda_util(p)
    var_dz = ar1_var(p.phi_dz, p.sigma_dz)
    var_dcu_cyc = cov_diff_diff(0, p.phi_u, p.phi_u, 1.0, p.sigma_u, p.sigma_u)  # Var(Delta C_u)
    cov_cu_dcu = cov_level_diff(0, p.phi_u, p.phi_u, 1.0, p.sigma_u, p.sigma_u)  # Cov(C_u, Delta C_u)

    var_y_lin = var_dz + lambda_U**2 * var_dcu_cyc
    cov_y_dcu = lambda_U * p.beta_CU * cov_cu_dcu
    var_dcu = p.beta_CU**2 * ar1_var(p.phi_u, p.sigma_u) + p.sigma_nu**2
    sigma_eps2 = var_y_lin - cov_y_dcu**2 / var_dcu

    var_u = ar1_var(p.phi_u, p.sigma_u)
    var_mu = ar1_var(p.phi_mu, p.sigma_mu)
    c0 = cross_cov_levels(0, p.phi_u, p.phi_mu, p.kappa, p.sigma_u, p.sigma_mu)
    var_z = (
        p.phi_z**2 * var_u
        + p.delta**2 * var_mu
        + 2.0 * p.phi_z * p.delta * c0
        + p.rho**2 * var_dz
        + p.sigma_eta**2
    )

    D = _iv_denominator(p)
    avar = sigma_eps2 * var_z / D**2
    if T is not None:
        return avar / T
    return avar


def classify(params: TheoryParams, variant: str = "free", T: int = 23):
    """Proposition 1 (algebra_note.md Section 1) made executable (D-08).

    Continuous everywhere; discrete ``case_label`` ONLY at the canonical
    harness corners (no invented interior thresholds). Returns a dict:

    - ``"bias_iv"``: :func:`iv_bias` passthrough (``{"mean_bias",
      "cyclical_bias"}``) for the requested ``variant``.
    - ``"bias_ssm"``: :func:`ssm_pseudo_true_bias` passthrough.
    - ``"sign_product"``: ``sign(mean_bias_iv * mean_bias_ssm)`` — the
      *mean/cumulation* object Proposition 1(a) classifies. ``+1`` means
      same-signed (collusion region), ``0`` on the boundary
      (gamma=kappa=0). By Lemma 4's unit-DC-gain identity (eq. D.5a-D.5b)
      ``mean_bias_iv == mean_bias_ssm`` exactly for every parameter value,
      so this quantity **never returns -1** for this model class — a
      structural finding (Proposition 1a), not a parametric one:
      opposite-signed bias in the mean/cumulation-relevant object is
      analytically impossible. Bracketing (Proposition 1b) instead requires
      the *cyclical* components returned in ``bias_iv["cyclical_bias"]`` /
      ``bias_ssm["cyclical_bias"]``, conditioned on a realized cycle phase
      (Corollary 1) — not summarised by this single field.
    - ``"dominance_ratio"``: ``(mean_bias_iv**2 + iv_asymptotic_variance(params,
      T)) / mean_bias_ssm**2`` (Proposition 1c, eq. 1.2-1.3). Because the mean
      biases coincide exactly, this reduces to ``1 +
      AVar_IV/(T*mean_bias**2)`` — the SSM's own sampling variance is
      intentionally absent (D-04); the Phase-6 tiny MC carries the full
      bias-plus-variance MSE comparison for both estimators.
    - ``"case_label"``: canonical-corner labels only — ``"i"`` if
      ``kappa >= 0.99``; ``"ii"`` if ``kappa == 0`` and ``delta == 0``;
      ``"iii"`` if ``delta == 0.5`` (equality corners via ``np.isclose``,
      ``atol=1e-12`` — these are canonical harness values, not invented
      thresholds); else ``"interior"``.

    Broadcastable (D-15): array-valued ``TheoryParams`` fields (e.g.
    ``kappa``) produce array-valued diagnostics and an object array of
    labels of the same broadcast shape.
    """
    p = params
    bias_iv = iv_bias(p, variant)
    bias_ssm = ssm_pseudo_true_bias(p)
    mean_iv = np.asarray(bias_iv["mean_bias"], dtype=float)
    mean_ssm = np.asarray(bias_ssm["mean_bias"], dtype=float)
    kappa = np.asarray(p.kappa, dtype=float)
    delta = np.asarray(p.delta, dtype=float)

    with np.errstate(divide="ignore", invalid="ignore"):
        sign_product = np.sign(mean_iv) * np.sign(mean_ssm)
        avar = iv_asymptotic_variance(p, T)
        dominance_ratio = (mean_iv**2 + avar) / mean_ssm**2

    shape = np.broadcast(mean_iv, mean_ssm, kappa, delta).shape
    if shape == ():
        kappa_s, delta_s = float(kappa), float(delta)
        if kappa_s >= 0.99:
            case_label = "i"
        elif np.isclose(kappa_s, 0.0, atol=1e-12) and np.isclose(delta_s, 0.0, atol=1e-12):
            case_label = "ii"
        elif np.isclose(delta_s, 0.5, atol=1e-12):
            case_label = "iii"
        else:
            case_label = "interior"
        sign_product = float(sign_product)
        dominance_ratio = float(dominance_ratio)
    else:
        kappa_b = np.broadcast_to(kappa, shape)
        delta_b = np.broadcast_to(delta, shape)
        is_i = kappa_b >= 0.99
        is_ii = np.isclose(kappa_b, 0.0, atol=1e-12) & np.isclose(delta_b, 0.0, atol=1e-12)
        is_iii = np.isclose(delta_b, 0.5, atol=1e-12)
        case_label = np.full(shape, "interior", dtype=object)
        case_label[is_iii] = "iii"
        case_label[is_ii] = "ii"
        case_label[is_i] = "i"

    return {
        "bias_iv": bias_iv,
        "bias_ssm": bias_ssm,
        "sign_product": sign_product,
        "dominance_ratio": dominance_ratio,
        "case_label": case_label,
    }
