"""Reproducibility spine (REPRO-01 / REPRO-02).

Public contracts inherited unchanged by later phases (DGP, estimators, tiny MC):
    get_rng, set_master_seed, resolved_seed_log   — the single RNG choke point
    write_sidecar                                 — the per-run provenance sidecar
"""

from __future__ import annotations

from repro.provenance import write_sidecar
from repro.rng import get_rng, master_seed, resolved_seed_log, set_master_seed

__all__ = [
    "get_rng",
    "set_master_seed",
    "master_seed",
    "resolved_seed_log",
    "write_sidecar",
]
