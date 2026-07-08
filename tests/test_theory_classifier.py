"""Corner-label, continuity, and composition tests for classify() (Proposition 1,
algebra_note.md Section 1, D-08). Population, deterministic — no RNG, no data.
"""

import numpy as np

from theory.equations import TheoryParams, classify, iv_asymptotic_variance, iv_bias, ssm_pseudo_true_bias


def test_corner_case_i():
    p = TheoryParams(kappa=0.99, gamma=0.1)
    r = classify(p)
    assert r["case_label"] == "i"


def test_corner_case_ii():
    p = TheoryParams(kappa=0.0, delta=0.0, gamma=0.1)
    r = classify(p)
    assert r["case_label"] == "ii"


def test_corner_case_iii():
    p = TheoryParams(kappa=0.5, delta=0.5, gamma=0.1)
    r = classify(p)
    assert r["case_label"] == "iii"


def test_interior_label():
    """No invented interior thresholds (D-08): an off-corner point is "interior"."""
    p = TheoryParams(kappa=0.5, delta=0.1)
    r = classify(p)
    assert r["case_label"] == "interior"


def test_continuous_everywhere():
    """Diagnostics are finite floats at an interior point; only the label is discrete."""
    p = TheoryParams(kappa=0.5, delta=0.1, gamma=0.15)
    r = classify(p)
    for key in ("sign_product", "dominance_ratio"):
        val = r[key]
        assert isinstance(val, float)
        assert np.isfinite(val)
    for bias_key in ("bias_iv", "bias_ssm"):
        for sub in ("mean_bias", "cyclical_bias"):
            val = r[bias_key][sub]
            assert np.isfinite(val)


def test_sign_product_null():
    """At gamma=kappa=delta=rho=0 both mean biases vanish (Lemma 4a) -> sign_product 0."""
    p = TheoryParams(gamma=0.0, kappa=0.0, delta=0.0, rho=0.0)
    r = classify(p)
    assert abs(r["bias_iv"]["mean_bias"]) < 1e-12
    assert abs(r["bias_ssm"]["mean_bias"]) < 1e-12
    assert r["sign_product"] == 0.0


def test_sign_product_never_opposite():
    """Structural finding (Proposition 1a): mean biases are exactly identical
    (Lemma 4's unit-DC-gain identity), so sign_product in {0, +1} everywhere --
    never -1 -- across a sweep of gamma, kappa, delta, rho."""
    rng_free_grid = {
        "gamma": np.linspace(-0.2, 0.2, 3),
        "kappa": np.linspace(0.0, 0.99, 3),
        "delta": np.linspace(-0.3, 0.3, 3),
        "rho": np.linspace(-0.3, 0.3, 3),
    }
    for gamma in rng_free_grid["gamma"]:
        for kappa in rng_free_grid["kappa"]:
            for delta in rng_free_grid["delta"]:
                for rho in rng_free_grid["rho"]:
                    p = TheoryParams(gamma=float(gamma), kappa=float(kappa), delta=float(delta), rho=float(rho))
                    r = classify(p)
                    assert r["sign_product"] in (0.0, 1.0)


def test_dominance_ratio_composition():
    """No magic numbers: dominance_ratio recomposes from the exported pieces."""
    p = TheoryParams(kappa=0.5, delta=0.1, gamma=0.12, phi_dz=0.3)
    T = 23
    r = classify(p, T=T)
    bias_iv_mean = iv_bias(p, "free")["mean_bias"]
    bias_ssm_mean = ssm_pseudo_true_bias(p)["mean_bias"]
    avar = iv_asymptotic_variance(p, T)
    expected = (bias_iv_mean**2 + avar) / bias_ssm_mean**2
    assert abs(r["dominance_ratio"] - expected) < 1e-10


def test_grid_broadcast():
    p = TheoryParams(kappa=np.linspace(0.0, 0.99, 4))
    r = classify(p)
    assert np.shape(r["sign_product"]) == (4,)
    assert np.shape(r["dominance_ratio"]) == (4,)
    assert np.shape(r["case_label"]) == (4,)
    # kappa=0 (delta default 0.0) -> case ii; kappa=0.99 -> case i.
    assert r["case_label"][0] == "ii"
    assert r["case_label"][-1] == "i"
