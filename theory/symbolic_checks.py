"""Sympy verification of Lemmas 0-1 and the moment kit (D-11, THRY-01).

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
