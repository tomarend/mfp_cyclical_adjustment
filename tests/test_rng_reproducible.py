"""D-07 / D-08 (REPRO-01): the RNG choke point is deterministic and reorder-safe."""

from __future__ import annotations

import numpy as np
import pytest

from repro import rng


@pytest.fixture(autouse=True)
def _configured_master_seed():
    rng.set_master_seed(20260703)
    yield
    rng.set_master_seed(20260703)


def test_get_rng_requires_configuration():
    rng._MASTER_SEED = None  # simulate un-configured module
    try:
        with pytest.raises(RuntimeError):
            rng.get_rng("dgp:cell:DEU-C")
    finally:
        rng.set_master_seed(20260703)


def test_same_name_is_bit_identical():
    a = rng.get_rng("dgp:cell:DEU-C").standard_normal(5)
    b = rng.get_rng("dgp:cell:DEU-C").standard_normal(5)
    assert np.array_equal(a, b)


def test_different_names_differ():
    a = rng.get_rng("dgp:cell:DEU-C").standard_normal(5)
    b = rng.get_rng("dgp:cell:ESP-C").standard_normal(5)
    assert not np.array_equal(a, b)


def test_reorder_safety():
    # Resolved seed for one stream must not depend on whether another stream
    # was requested first (name-hash placed BEFORE the master seed).
    rng.set_master_seed(20260703)
    rng.get_rng("mc:tiny:case_i")
    seed_alone = rng.resolved_seed_log()["mc:tiny:case_i"]

    rng.set_master_seed(20260703)
    rng.get_rng("dgp:cell:DEU-C")  # request a different stream first
    rng.get_rng("mc:tiny:case_i")
    seed_after = rng.resolved_seed_log()["mc:tiny:case_i"]

    assert seed_alone == seed_after


def test_draws_reorder_safe():
    rng.set_master_seed(20260703)
    draw_alone = rng.get_rng("mc:tiny:case_i").standard_normal(5)

    rng.set_master_seed(20260703)
    rng.get_rng("dgp:cell:DEU-C").standard_normal(3)
    draw_after = rng.get_rng("mc:tiny:case_i").standard_normal(5)

    assert np.array_equal(draw_alone, draw_after)
