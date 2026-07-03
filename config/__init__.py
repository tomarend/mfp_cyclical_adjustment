"""Frozen typed configuration loader (D-09, REPRO-02).

One human-diffable YAML file (``config/config.yaml``) holds every calibration
parameter from design-doc §454-468 plus the master seed. It is loaded into a
``@dataclass(frozen=True)`` so the config object cannot be mutated — frozen =
no hidden state. YAML (over JSON) is chosen to preserve inline per-parameter
provenance comments in the source file.

Public surface:
    Config              — frozen dataclass, one typed field per config key
    load_config(path)   — parse the YAML into a Config
    config_text(path)   — raw file text (feeds the sidecar's config-content hash)
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

DEFAULT_CONFIG_PATH = Path(__file__).resolve().parent / "config.yaml"


@dataclass(frozen=True)
class Config:
    """Immutable calibration table (design-doc §454-468) + master seed.

    Frozen: any attribute assignment raises ``dataclasses.FrozenInstanceError``,
    enforcing the "no hidden state" reproducibility contract.
    """

    master_seed: int  # reproducibility root seed
    mu_bar: float  # BGP markup; range 0.03-0.15
    gamma: float  # margin cyclicality; range 0.0-0.20
    alpha_K_bar: float  # capital elasticity; range 0.09-0.17
    kappa: float  # factor correlation (swept); range 0.0-1.0
    rho: float  # instrument-technology corr (swept); range -0.3..0.3
    delta: float  # instrument-margin exposure (swept); range -0.3..0.3
    phi_u: float  # utilisation AR(1) persistence; range 0.5-0.9
    phi_mu: float  # margin AR(1) persistence; range 0.5-0.9
    T: int  # sample length; range 23-28

    def as_yaml_text(self, path: str | Path = DEFAULT_CONFIG_PATH) -> str:
        """Return the raw config file text (for the sidecar config-content hash)."""
        return config_text(path)


def config_text(path: str | Path = DEFAULT_CONFIG_PATH) -> str:
    """Return the raw YAML source text — hashed by the provenance sidecar (D-10)."""
    return Path(path).read_text()


def load_config(path: str | Path = DEFAULT_CONFIG_PATH) -> Config:
    """Load ``config.yaml`` into a frozen :class:`Config`.

    Uses ``yaml.safe_load`` only (never the unsafe full loader) — no arbitrary
    object construction from the config file.
    """
    with open(path) as f:
        data = yaml.safe_load(f)
    return Config(
        master_seed=int(data["master_seed"]),
        mu_bar=float(data["mu_bar"]),
        gamma=float(data["gamma"]),
        alpha_K_bar=float(data["alpha_K_bar"]),
        kappa=float(data["kappa"]),
        rho=float(data["rho"]),
        delta=float(data["delta"]),
        phi_u=float(data["phi_u"]),
        phi_mu=float(data["phi_mu"]),
        T=int(data["T"]),
    )
