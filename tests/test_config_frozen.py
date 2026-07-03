"""D-09 / REPRO-02: the single config is complete, correctly typed, and frozen."""

from __future__ import annotations

import dataclasses

import pytest

from config import Config, load_config

EXPECTED_FIELDS = {
    "master_seed": int,
    "mu_bar": float,
    "gamma": float,
    "alpha_K_bar": float,
    "kappa": float,
    "rho": float,
    "delta": float,
    "phi_u": float,
    "phi_mu": float,
    "T": int,
}


def test_load_config_populates_all_fields_with_correct_types():
    cfg = load_config()
    field_names = {f.name for f in dataclasses.fields(Config)}
    assert field_names == set(EXPECTED_FIELDS), "config fields drifted from §454-468 table"
    for name, typ in EXPECTED_FIELDS.items():
        value = getattr(cfg, name)
        assert value is not None, f"{name} unpopulated"
        assert isinstance(value, typ), f"{name} should be {typ.__name__}, got {type(value).__name__}"


def test_representative_values_match_yaml():
    cfg = load_config()
    assert cfg.master_seed == 20260703
    assert cfg.kappa == 0.5
    assert cfg.T == 23


def test_config_is_frozen():
    cfg = load_config()
    with pytest.raises(dataclasses.FrozenInstanceError):
        cfg.gamma = 0.2  # type: ignore[misc]
