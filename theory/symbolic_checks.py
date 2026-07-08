"""Sympy verification of Lemmas 0-3 and the moment kit (D-11, THRY-01/02).

Sympy **verifies, never generates**: every check re-encodes BOTH sides
independently — the hand-derived expression from ``theory/algebra_note.md``
(the source of truth) and, via ``sp.lambdify`` numeric comparison at fixed
parameter points, the ``theory/equations.py`` NumPy implementation. Symbolic
equality (``sp.simplify(residual) == 0``) is exact even at measure-zero corners
(e.g. ``kappa = 0``) where numeric spot checks are least informative; the
numeric layer catches note-to-code transcription drift.

Second moments of the AR(1) pair are encoded as plain symbols (not
``sympy.stats``) and verified against their defining stationarity recursions.

Collected by ``tests/test_symbolic_checks.py`` (testpaths=["tests"]).
"""

from __future__ import annotations

import sympy as sp

from theory import equations

# Numeric cross-check tolerance (note <-> sympy <-> NumPy agreement).
_TOL = 1e-12

# Three fixed parameter points: (mu_bar, gamma, C_mu, alpha_L, alpha_M).
_SHARE_POINTS = [
    (0.08, 0.10, 0.5, 0.35, 0.52),
    (0.05, 0.20, -1.2, 0.30, 0.55),
    (0.15, 0.05, 2.0, 0.40, 0.45),
]

# Three fixed moment points: (phi_a, phi_b, kappa, sigma_a, sigma_b).
_MOMENT_POINTS = [
    (0.7, 0.7, 0.5, 1.0, 1.0),
    (0.5, 0.9, -0.3, 0.8, 1.3),
    (0.9, 0.6, 0.99, 1.5, 0.4),
]

# Input-growth points used by the contamination checks: (dX_K, dX_L, dX_M).
_GROWTH_POINT = (0.01, 0.03, 0.02)


def _assert_zero(expr, label):
    assert sp.simplify(expr) == 0, f"{label}: symbolic residual != 0: {sp.simplify(expr)}"


def _assert_close(a, b, label):
    assert abs(float(a) - float(b)) <= _TOL, f"{label}: |{a} - {b}| > {_TOL}"


def _exact_shares(mu, alpha_L, alpha_M):
    """Lemma 0(b) exact shares, eqs. (L0.5)-(L0.6) — hand-derived forms."""
    s_L = alpha_L / (1 + mu)
    s_M = alpha_M / (1 + mu)
    s_K = 1 - (alpha_L + alpha_M) / (1 + mu)
    return s_K, s_L, s_M


def _symbols():
    alpha_L, alpha_M, mu_bar, gamma, C = sp.symbols(
        "alpha_L alpha_M mu_bar gamma C", positive=True
    )
    return alpha_L, alpha_M, mu_bar, gamma, C


def check_share_linearisation():
    """Lemma 0(c): first-order-in-gamma expansion of (L0.5)-(L0.6) equals (L0.8)-(L0.9).

    Series-expands each exact share in gamma around 0 and asserts the residual
    against the note's linear form simplifies to zero; then cross-checks
    ``equations.cost_shares_linear`` numerically at three parameter points.
    """
    alpha_L, alpha_M, mu_bar, gamma, C = _symbols()
    mu_t = mu_bar + gamma * C
    exact = _exact_shares(mu_t, alpha_L, alpha_M)

    defl = gamma * C / (1 + mu_bar) ** 2
    linear = (
        1 - (alpha_L + alpha_M) / (1 + mu_bar) + (alpha_L + alpha_M) * defl,  # (L0.9)
        alpha_L / (1 + mu_bar) - alpha_L * defl,  # (L0.8)
        alpha_M / (1 + mu_bar) - alpha_M * defl,  # (L0.8)
    )
    for s_exact, s_lin, name in zip(exact, linear, ("s_K", "s_L", "s_M")):
        residual = sp.series(s_exact, gamma, 0, 2).removeO() - s_lin
        _assert_zero(residual, f"share linearisation {name}")

    # Numeric cross-check: note's linear forms vs equations.cost_shares_linear.
    fns = [sp.lambdify((mu_bar, gamma, C, alpha_L, alpha_M), s, "math") for s in linear]
    for mb, g, c, aL, aM in _SHARE_POINTS:
        got = equations.cost_shares_linear(c, g, mb, 1 - aL - aM, aL, aM)
        for fn, got_j, name in zip(fns, got, ("s_K", "s_L", "s_M")):
            _assert_close(got_j, fn(mb, g, c, aL, aM), f"cost_shares_linear {name}")


def check_share_nondegeneracy():
    """Pitfall-1 guard: d s_K / d mu is NOT identically zero — the channel exists.

    Under the Lemma 0(b) convention the capital share absorbs the margin
    ((L0.6)); its derivative in mu must be a non-vanishing expression, unlike
    the degenerate true-TC convention of Lemma 0(a) where all shares are flat.
    """
    alpha_L, alpha_M, _, _, _ = _symbols()
    mu = sp.Symbol("mu", positive=True)
    s_K, _, _ = _exact_shares(mu, alpha_L, alpha_M)
    d = sp.simplify(sp.diff(s_K, mu))
    assert d != 0, "d s_K / d mu simplified to 0 — contamination channel degenerate"
    # And it equals the note's stated form (alpha_L + alpha_M)/(1+mu)^2.
    _assert_zero(d - (alpha_L + alpha_M) / (1 + mu) ** 2, "d s_K / d mu closed form")


def check_shares_sum_to_one():
    """Lemma 0(b): exact measured shares sum to one; GOS form of s_K agrees.

    Verifies ``s_K + s_L + s_M == 1`` symbolically and that the residual-GOS
    form ``(alpha_K + mu)/(1 + mu)`` of (L0.6) equals the primary form under
    CRS; cross-checks ``equations.cost_shares_exact`` numerically.
    """
    alpha_L, alpha_M, _, _, _ = _symbols()
    mu = sp.Symbol("mu", positive=True)
    s_K, s_L, s_M = _exact_shares(mu, alpha_L, alpha_M)
    _assert_zero(s_K + s_L + s_M - 1, "shares sum to one")

    alpha_K = 1 - alpha_L - alpha_M  # CRS
    _assert_zero(s_K - (alpha_K + mu) / (1 + mu), "s_K GOS-residual form (L0.6)")

    fns = [
        sp.lambdify((mu, alpha_L, alpha_M), s, "math") for s in (s_K, s_L, s_M)
    ]
    for mb, g, c, aL, aM in _SHARE_POINTS:
        mu_val = mb + g * c
        got = equations.cost_shares_exact(mu_val, 1 - aL - aM, aL, aM)
        _assert_close(sum(float(x) for x in got), 1.0, "cost_shares_exact sum")
        for fn, got_j, name in zip(fns, got, ("s_K", "s_L", "s_M")):
            _assert_close(got_j, fn(mu_val, aL, aM), f"cost_shares_exact {name}")


def check_contamination_identity():
    """Lemma 1 (L1.6): definition + Lemma-0 shares reproduce the linearised closed form.

    Substitutes the exact Lemma-0(b) shares into the definition
    ``sum_j (alpha_j_bar - alpha_j_t) * dX_j_t``, expands to first order in
    gamma, and asserts the residual against the note's boxed closed form
    (gamma*C/(1+mu_bar)^2 times the input-growth bracket) simplifies to zero.
    Numerically cross-checks both ``equations.contamination_exact`` and
    ``equations.contamination_linear``.
    """
    alpha_L, alpha_M, mu_bar, gamma, C = _symbols()
    dXK, dXL, dXM = sp.symbols("dXK dXL dXM", real=True)
    mu_t = mu_bar + gamma * C

    shares_t = _exact_shares(mu_t, alpha_L, alpha_M)
    shares_bar = _exact_shares(mu_bar, alpha_L, alpha_M)  # BGP: gamma=0 values
    contam_exact = sum(
        (sb - st) * dx for sb, st, dx in zip(shares_bar, shares_t, (dXK, dXL, dXM))
    )

    bracket = alpha_L * (dXL - dXK) + alpha_M * (dXM - dXK)
    contam_lin = gamma * C / (1 + mu_bar) ** 2 * bracket  # (L1.6)

    residual = sp.series(contam_exact, gamma, 0, 2).removeO() - contam_lin
    _assert_zero(sp.expand(residual), "contamination linearisation (L1.6)")

    args = (mu_bar, gamma, C, alpha_L, alpha_M, dXK, dXL, dXM)
    f_exact = sp.lambdify(args, contam_exact, "math")
    f_lin = sp.lambdify(args, contam_lin, "math")
    dxk, dxl, dxm = _GROWTH_POINT
    for mb, g, c, aL, aM in _SHARE_POINTS:
        got_lin = equations.contamination_linear(c, dxk, dxl, dxm, g, mb, aL, aM)
        _assert_close(got_lin, f_lin(mb, g, c, aL, aM, dxk, dxl, dxm), "contamination_linear")

        sb = equations.cost_shares_exact(mb, 1 - aL - aM, aL, aM)
        st = equations.cost_shares_exact(mb + g * c, 1 - aL - aM, aL, aM)
        got_exact = equations.contamination_exact(
            [sb[0], sb[1], sb[2]], [st[0], st[1], st[2]], [dxk, dxl, dxm]
        )
        _assert_close(got_exact, f_exact(mb, g, c, aL, aM, dxk, dxl, dxm), "contamination_exact")


def check_measured_mfp_decomposition():
    """Lemma 1 (L1.0): measured_MFP = dZ + U + HALL - CONTAMINATION, exact identity.

    Builds dY from the log-differentiated production function (L1.2), the
    researcher's residual (L1.3), and asserts the (L1.4) split into the Hall
    wedge and the contamination term is exact — the sign-bookkeeping box's
    content. Also verifies the exact Hall closed form (L1.5) under CRS.
    """
    alpha_L, alpha_M, mu_bar, gamma, C = _symbols()
    dXK, dXL, dXM, dZ, U = sp.symbols("dXK dXL dXM dZ U", real=True)
    alpha_K = 1 - alpha_L - alpha_M  # CRS
    mu_t = mu_bar + gamma * C

    dX = (dXK, dXL, dXM)
    alphas = (alpha_K, alpha_L, alpha_M)
    shares_t = _exact_shares(mu_t, alpha_L, alpha_M)
    shares_bar = _exact_shares(mu_bar, alpha_L, alpha_M)

    dY = dZ + U + sum(a * dx for a, dx in zip(alphas, dX))  # (L1.2)
    measured = dY - sum(sb * dx for sb, dx in zip(shares_bar, dX))  # (L1.3)

    hall = sum((a - st) * dx for a, st, dx in zip(alphas, shares_t, dX))
    contam = sum((sb - st) * dx for sb, st, dx in zip(shares_bar, shares_t, dX))

    # (L1.0): the decomposition identity, exact (no linearisation).
    _assert_zero(measured - (dZ + U + hall - contam), "measured-MFP decomposition (L1.0)")

    # (L1.5): HALL_t == mu_t/(1+mu_t) * bracket, exact under CRS.
    bracket = alpha_L * (dXL - dXK) + alpha_M * (dXM - dXK)
    _assert_zero(sp.expand(hall - mu_t / (1 + mu_t) * bracket), "Hall wedge closed form (L1.5)")


def check_moment_kit():
    """Appendix A (A.1)-(A.5): moments satisfy their defining stationarity recursions.

    Encodes the AR(1) second moments as plain symbols (not sympy.stats) and
    verifies: the variance and cross-covariance fixed points, the lag
    recursion C(h) = phi_a*C(h-1) (and the phi_b branch for h < 0), and the
    textbook own-factor reductions of (A.4)/(A.5). Numerically cross-checks
    every ``theory.equations`` moment function at three parameter points.
    """
    pa, pb, k, sa, sb = sp.symbols("pa pb k sa sb", positive=True)

    V = sa**2 / (1 - pa**2)  # (A.1)
    _assert_zero(V - (pa**2 * V + sa**2), "AR(1) variance fixed point (A.1)")

    C0 = k * sa * sb / (1 - pa * pb)  # (A.2)
    _assert_zero(C0 - (pa * pb * C0 + k * sa * sb), "cross-cov fixed point (A.2)")

    def C(h):  # (A.3) hand form, concrete integer lag
        return pa ** max(h, 0) * pb ** max(-h, 0) * C0

    for h in (1, 2, 3):
        _assert_zero(C(h) - pa * C(h - 1), f"lag recursion C({h}) = pa*C({h - 1})")
        _assert_zero(C(-h) - pb * C(-(h - 1)), f"lag recursion C({-h}) = pb*C({-(h - 1)})")

    # Own-factor reductions (kappa=1, pa=pb, sa=sb): (A.4) and (A.5) at h=0.
    own = {k: 1, pb: pa, sb: sa}
    _assert_zero(
        (C(0) - C(1)).subs(own) - V * (1 - pa), "own-factor Cov(A, dA) = V*(1-phi)"
    )
    _assert_zero(
        (2 * C(0) - C(1) - C(-1)).subs(own) - 2 * V * (1 - pa),
        "own-factor Var(dA) = 2*V*(1-phi)",
    )

    # Numeric cross-check of every equations.py moment function.
    f_V = sp.lambdify((pa, sa), V, "math")
    for pav, pbv, kv, sav, sbv in _MOMENT_POINTS:
        _assert_close(equations.ar1_var(pav, sav), f_V(pav, sav), "ar1_var")
        subs = {pa: pav, pb: pbv, k: kv, sa: sav, sb: sbv}
        for h in (0, 1, 3, -2):
            _assert_close(
                equations.cross_cov_levels(h, pav, pbv, kv, sav, sbv),
                float(C(h).subs(subs)),
                f"cross_cov_levels h={h}",
            )
        for h in (0, 1, -1):
            _assert_close(
                equations.cov_level_diff(h, pav, pbv, kv, sav, sbv),
                float((C(h) - C(h + 1)).subs(subs)),
                f"cov_level_diff h={h}",
            )
            _assert_close(
                equations.cov_diff_diff(h, pav, pbv, kv, sav, sbv),
                float((2 * C(h) - C(h + 1) - C(h - 1)).subs(subs)),
                f"cov_diff_diff h={h}",
            )


# --------------------------------------------------------------------------
# Lemma 2 / Lemma 3 machinery (Plan 02-02)
#
# A tiny symbolic covariance engine: random objects are linear combinations of
# elementary zero-mean terms keyed by (process, time-index); the covariance
# between two elementary terms is the Appendix-A moment written as a plain
# sympy expression (never sympy.stats). The "expansion" side of every check is
# built from the instrument/residual DEFINITIONS via this engine; the "note"
# side re-encodes the hand-derived closed forms (B.x)/(C.x) independently.
# Assumption B (algebra_note.md App. B.1) enters as the omission of the
# quadratic term C_mu*B_tilde from all linear covariances (Gaussian third
# moments vanish); its retained MEAN is handled separately in the bias checks.
# --------------------------------------------------------------------------

_L2_NAMES = (
    "phi_u phi_mu kappa sigma_u sigma_mu gamma mu_bar B_bar b_lev b_dif "
    "beta_CU phi_z delta rho phi_dz sigma_dz alpha_K alpha_L b_K b_E"
)


def _l2_symbols():
    """Symbol table for the Lemma-2/3 checks, keyed by TheoryParams-style names."""
    syms = sp.symbols(_L2_NAMES, real=True)
    return dict(zip(_L2_NAMES.split(), syms))


def _cov_elem(k1, k2, S):
    """Cov of two elementary terms (process, time). Appendix-A moments as symbols."""
    (f1, t1), (f2, t2) = k1, k2
    h = t1 - t2
    phis = {"u": S["phi_u"], "m": S["phi_mu"], "dz": S["phi_dz"]}
    sigs = {"u": S["sigma_u"], "m": S["sigma_mu"], "dz": S["sigma_dz"]}
    if f1 in ("u", "m") and f2 in ("u", "m"):
        kap = sp.Integer(1) if f1 == f2 else S["kappa"]
        c0 = kap * sigs[f1] * sigs[f2] / (1 - phis[f1] * phis[f2])  # (A.2)
        return phis[f1] ** max(h, 0) * phis[f2] ** max(-h, 0) * c0  # (A.3)
    if f1 == f2 == "dz":  # (B.4): AR(1) technology growth
        return phis["dz"] ** abs(h) * sigs["dz"] ** 2 / (1 - phis["dz"] ** 2)
    return sp.Integer(0)  # eta, nu, eps_B: white, mutually orthogonal, or cross-process


def _cov_lc(lc1, lc2, S):
    """Bilinear covariance of two linear combinations {elementary_key: coeff}."""
    return sp.expand(
        sum(c1 * c2 * _cov_elem(k1, k2, S) for k1, c1 in lc1.items() for k2, c2 in lc2.items())
    )


def _l2_pieces(S):
    """Shared Lemma-2 objects: definitions (engine side) and note closed forms."""
    lam_U = S["alpha_K"] * S["b_K"] + S["alpha_L"] * S["b_E"]
    c_g = S["gamma"] / (1 + S["mu_bar"]) ** 2
    # Definitions (z_{t-1}, y_t linear part, dCU_t) — the expansion side.
    z_lag = {("u", -1): S["phi_z"], ("m", -1): S["delta"], ("dz", -1): S["rho"]}
    y_lin = {
        ("dz", 0): sp.Integer(1),
        ("u", 0): lam_U,
        ("u", -1): -lam_U,
        ("m", 0): -c_g * S["B_bar"],
    }
    dcu = {("u", 0): S["beta_CU"]}
    # Bracket cyclical part B_tilde = b_lev*C_u + b_dif*dC_u (B.3).
    bracket = {("u", 0): S["b_lev"] + S["b_dif"], ("u", -1): -S["b_dif"]}
    # Note closed forms (B.6)-(B.8), typed independently from the hand derivation.
    V_u = S["sigma_u"] ** 2 / (1 - S["phi_u"] ** 2)
    V_m = S["sigma_mu"] ** 2 / (1 - S["phi_mu"] ** 2)
    C0 = S["kappa"] * S["sigma_u"] * S["sigma_mu"] / (1 - S["phi_u"] * S["phi_mu"])
    C_dz1 = S["phi_dz"] * S["sigma_dz"] ** 2 / (1 - S["phi_dz"] ** 2)
    num_note = (
        -lam_U * (1 - S["phi_u"]) * (S["phi_z"] * V_u + S["delta"] * C0)
        - c_g * S["B_bar"] * S["phi_mu"] * (S["phi_z"] * C0 + S["delta"] * V_m)
        + S["rho"] * C_dz1
    )
    den_note = S["beta_CU"] * S["phi_u"] * (S["phi_z"] * V_u + S["delta"] * C0)
    return {
        "lam_U": lam_U,
        "c_g": c_g,
        "z_lag": z_lag,
        "y_lin": y_lin,
        "dcu": dcu,
        "bracket": bracket,
        "V_u": V_u,
        "V_m": V_m,
        "C0": C0,
        "C_dz1": C_dz1,
        "num_note": num_note,
        "den_note": den_note,
    }


def _l2_args(S):
    """Fixed lambdify argument order for the Lemma-2/3 numeric cross-checks."""
    return tuple(S[n] for n in _L2_NAMES.split())


def _l2_vals(p):
    """TheoryParams -> numeric tuple matching _l2_args (alpha_K/alpha_L = *_bar)."""
    return (
        p.phi_u, p.phi_mu, p.kappa, p.sigma_u, p.sigma_mu, p.gamma, p.mu_bar,
        p.B_bar, p.b_lev, p.b_dif, p.beta_CU, p.phi_z, p.delta, p.rho,
        p.phi_dz, p.sigma_dz, p.alpha_K_bar, p.alpha_L_bar, p.b_K, p.b_E,
    )


# Three fixed Lemma-2/3 parameter points (TheoryParams overrides): one at the
# kappa = 0 corner exactly and one at the delta = 0.5 harness corner — where
# numeric checks are least informative and symbolic equality does the work —
# plus one sign-general point (gamma < 0, unequal persistences, live rho).
_L2_POINTS = [
    dict(kappa=0.0, delta=0.0, rho=0.3, phi_dz=0.4),
    dict(kappa=0.5, delta=0.5, rho=0.0, phi_dz=0.0),
    dict(
        kappa=0.99, delta=-0.2, rho=-0.3, phi_dz=0.6,
        phi_u=0.5, phi_mu=0.9, gamma=-0.1, b_lev=0.2,
    ),
]


def check_iv_plim():
    """Lemma 2 (B.5)-(B.8): hand-derived plim == term-by-term Cov expansion.

    The expansion side is built from the instrument and Lemma-1/(B.2)
    definitions via the covariance engine; the note side is the (B.6)-(B.8)
    closed forms. Also verifies the (B.14)-(B.15) bias moments (including the
    hand-simplified delta=0 display of (B.15)) and numerically cross-checks
    ``equations.iv_plim``/``equations.iv_bias`` at the three fixed points.
    """
    S = _l2_symbols()
    P = _l2_pieces(S)

    num_exp = _cov_lc(P["z_lag"], P["y_lin"], S)
    den_exp = _cov_lc(P["z_lag"], P["dcu"], S)
    _assert_zero(num_exp - P["num_note"], "IV plim numerator (B.6)")
    _assert_zero(den_exp - P["den_note"], "IV plim denominator (B.7)")
    _assert_zero(
        sp.cancel(num_exp / den_exp - P["num_note"] / P["den_note"]), "IV plim ratio (B.8)"
    )

    # (B.14): mean bias = -E[CONTAM] = -c_g * Cov(C_mu, B_tilde).
    mean_exp = -P["c_g"] * _cov_lc({("m", 0): sp.Integer(1)}, P["bracket"], S)
    mean_note = -P["c_g"] * P["C0"] * (S["b_lev"] + S["b_dif"] * (1 - S["phi_mu"]))
    _assert_zero(mean_exp - mean_note, "mean bias (B.14)")

    # (B.15) general form: Cov(U, C_u) - Cov(CONTAM, C_u) - plim*Cov(dCU, C_u).
    plim = P["num_note"] / P["den_note"]
    cyc_general = (
        P["lam_U"] * _cov_lc({("u", 0): sp.Integer(1) , ("u", -1): sp.Integer(-1)}, {("u", 0): sp.Integer(1)}, S)
        - P["c_g"] * S["B_bar"] * _cov_lc({("m", 0): sp.Integer(1)}, {("u", 0): sp.Integer(1)}, S)
        - plim * S["beta_CU"] * P["V_u"]
    )
    # Hand-simplified delta = 0 display of (B.15).
    cyc_d0_note = (
        P["lam_U"] * S["sigma_u"] ** 2 / S["phi_u"]
        + P["c_g"] * S["B_bar"] * P["C0"] * (S["phi_mu"] - S["phi_u"]) / S["phi_u"]
        - S["rho"] * P["C_dz1"] / (S["phi_u"] * S["phi_z"])
    )
    _assert_zero(sp.simplify(cyc_general.subs(S["delta"], 0) - cyc_d0_note), "cyclical bias at delta=0 (B.15)")

    # Numeric cross-checks: note forms vs theory.equations at the fixed points.
    args = _l2_args(S)
    f_plim = sp.lambdify(args, plim, "math")
    f_mean = sp.lambdify(args, mean_note, "math")
    f_cyc = sp.lambdify(args, cyc_general, "math")
    for pt in _L2_POINTS:
        p = equations.TheoryParams(**pt)
        v = _l2_vals(p)
        _assert_close(equations.iv_plim(p, "free"), f_plim(*v), f"iv_plim free {pt}")
        _assert_close(
            equations.iv_plim(p, "convention"),
            (p.alpha_K_bar * p.b_K + p.alpha_L_bar * p.b_E) / p.beta_CU,
            f"iv_plim convention {pt}",
        )
        got = equations.iv_bias(p, "free")
        _assert_close(got["mean_bias"], f_mean(*v), f"iv_bias free mean {pt}")
        _assert_close(got["cyclical_bias"], f_cyc(*v), f"iv_bias free cyclical {pt}")
        got_c = equations.iv_bias(p, "convention")
        _assert_close(got_c["mean_bias"], f_mean(*v), f"iv_bias conv mean {pt}")


def check_rho_additivity():
    """Lemma 2 (B.9)-(B.10): the plim is exactly linear in rho (D-07).

    Symbolically: the numerator is linear in rho with coefficient C_dz(1), the
    denominator is rho-free, and ``plim(rho) - plim(0) == rho*C_dz(1)/D``.
    Numerically: ``equations.iv_plim - iv_plim(rho=0) == rho_perturbation_term``
    at the fixed points, and the term vanishes identically at phi_dz = 0 (the
    lag-1-timing neutralisation remark after (B.10)).
    """
    S = _l2_symbols()
    P = _l2_pieces(S)
    plim = P["num_note"] / P["den_note"]

    assert sp.diff(P["den_note"], S["rho"]) == 0, "denominator (B.7) must be rho-free"
    _assert_zero(sp.diff(plim, S["rho"], 2), "plim linear in rho (B.9)")
    _assert_zero(
        sp.simplify(plim - plim.subs(S["rho"], 0) - S["rho"] * P["C_dz1"] / P["den_note"]),
        "additive rho decomposition (B.9)-(B.10)",
    )

    from dataclasses import replace

    for pt in _L2_POINTS:
        p = equations.TheoryParams(**pt)
        lhs = equations.iv_plim(p, "free") - equations.iv_plim(replace(p, rho=0.0), "free")
        _assert_close(lhs, equations.rho_perturbation_term(p), f"rho additivity {pt}")
    # i.i.d. baseline: phi_dz = 0 => the perturbation term is exactly zero.
    p0 = equations.TheoryParams(rho=0.3, phi_dz=0.0)
    _assert_close(equations.rho_perturbation_term(p0), 0.0, "rho term at phi_dz=0")


def check_tornqvist_expectation():
    """Lemma 3 (C.6)-(C.7): Tornqvist expectation and survival fraction.

    The expansion side evaluates ``E[(gamma*dC_mu/2/(1+mu_bar)**2)*B_tilde]``
    with the covariance engine (the level-to-half-difference replacement of
    (C.5)); the note side is the (C.6) closed form. The survival fraction is
    verified equal to (C.7) and symbolically independent of BOTH gamma and
    kappa (first order) — the cancellation claim of App. C.4. Numeric
    cross-checks hit ``equations.tornqvist_contamination_expectation`` and
    ``equations.tornqvist_survival_fraction`` at the three fixed points.
    """
    S = _l2_symbols()
    P = _l2_pieces(S)

    delta_cmu = {("m", 0): sp.Integer(1), ("m", -1): sp.Integer(-1)}
    et_exp = (P["c_g"] / 2) * _cov_lc(delta_cmu, P["bracket"], S)
    et_note = (P["c_g"] * P["C0"] / 2) * (
        S["b_lev"] * (1 - S["phi_u"]) + S["b_dif"] * (2 - S["phi_u"] - S["phi_mu"])
    )
    _assert_zero(sp.simplify(et_exp - et_note), "Tornqvist expectation (C.6)")

    e_bgp_exp = P["c_g"] * _cov_lc({("m", 0): sp.Integer(1)}, P["bracket"], S)
    frac = sp.simplify(et_exp / e_bgp_exp)
    frac_note = (
        S["b_lev"] * (1 - S["phi_u"]) + S["b_dif"] * (2 - S["phi_u"] - S["phi_mu"])
    ) / (2 * (S["b_lev"] + S["b_dif"] * (1 - S["phi_mu"])))
    _assert_zero(sp.simplify(frac - frac_note), "survival fraction (C.7)")
    _assert_zero(sp.diff(frac, S["gamma"]), "survival fraction independent of gamma (C.7)")
    _assert_zero(sp.diff(frac, S["kappa"]), "survival fraction independent of kappa (C.7)")

    args = _l2_args(S)
    f_et = sp.lambdify(args, et_note, "math")
    f_frac = sp.lambdify(args, frac_note, "math")
    for pt in _L2_POINTS:
        p = equations.TheoryParams(**pt)
        v = _l2_vals(p)
        _assert_close(
            equations.tornqvist_contamination_expectation(p), f_et(*v), f"E[CONTAM_T] {pt}"
        )
        _assert_close(
            equations.tornqvist_survival_fraction(
                p.phi_u, p.phi_mu, p.kappa, gamma=p.gamma, b_lev=p.b_lev, b_dif=p.b_dif
            ),
            f_frac(*v),
            f"survival fraction {pt}",
        )


def check_iv_avar():
    """Section 1 (eq. 1.2): textbook just-identified 2SLS AVar in population-moment
    form, sigma_eps^2*E[z_{t-1}^2]/Cov(z_{t-1}, dCU_t)^2 (Hayashi ch.3/Wooldridge
    ch.5 -- cited, not re-derived, per RESEARCH Don't-Hand-Roll).

    The expansion side re-types the same population-moment assembly
    ``theory.equations.iv_asymptotic_variance`` implements (Var/Cov objects
    from the Appendix-A kit plus the noise scales sigma_eta/sigma_nu) as an
    independent sympy expression; lambdify numeric agreement at the three
    fixed Lemma-2/3 points, both with and without the T finite-sample scale.
    """
    S = _l2_symbols()
    sigma_nu, sigma_eta = sp.symbols("sigma_nu sigma_eta", positive=True)

    lam_U = S["alpha_K"] * S["b_K"] + S["alpha_L"] * S["b_E"]
    V_u = S["sigma_u"] ** 2 / (1 - S["phi_u"] ** 2)
    V_mu = S["sigma_mu"] ** 2 / (1 - S["phi_mu"] ** 2)
    V_dz = S["sigma_dz"] ** 2 / (1 - S["phi_dz"] ** 2)
    C0 = S["kappa"] * S["sigma_u"] * S["sigma_mu"] / (1 - S["phi_u"] * S["phi_mu"])
    var_dcu_cyc = 2 * V_u * (1 - S["phi_u"])  # Var(Delta C_u), own-factor (A.5) h=0
    cov_cu_dcu = V_u * (1 - S["phi_u"])  # Cov(C_u, Delta C_u), own-factor (A.4) h=0

    var_y_lin = V_dz + lam_U ** 2 * var_dcu_cyc
    cov_y_dcu = lam_U * S["beta_CU"] * cov_cu_dcu
    var_dcu = S["beta_CU"] ** 2 * V_u + sigma_nu ** 2
    sigma_eps2 = var_y_lin - cov_y_dcu ** 2 / var_dcu

    var_z = (
        S["phi_z"] ** 2 * V_u
        + S["delta"] ** 2 * V_mu
        + 2 * S["phi_z"] * S["delta"] * C0
        + S["rho"] ** 2 * V_dz
        + sigma_eta ** 2
    )
    D = S["beta_CU"] * S["phi_u"] * (S["phi_z"] * V_u + S["delta"] * C0)
    avar_note = sigma_eps2 * var_z / D ** 2

    args = _l2_args(S) + (sigma_nu, sigma_eta)
    f_avar = sp.lambdify(args, avar_note, "math")
    for pt in _L2_POINTS:
        p = equations.TheoryParams(**pt)
        v = _l2_vals(p) + (p.sigma_nu, p.sigma_eta)
        _assert_close(equations.iv_asymptotic_variance(p), f_avar(*v), f"iv_asymptotic_variance {pt}")
        _assert_close(
            equations.iv_asymptotic_variance(p, T=7),
            f_avar(*v) / 7.0,
            f"iv_asymptotic_variance/T {pt}",
        )
