"""Single RNG choke point (D-07 / D-08, REPRO-01).

Every stream of randomness in the whole project comes from exactly one place:
``get_rng(name)``. There is no other legitimate RNG entry point — no legacy
global seeding, no bare generator construction, no positional spawn-index
indexing, no index-additive seeds. ``tests/test_rng_chokepoint.py`` turns that
from a convention into an enforced build gate.

Design (from the numpy parallel-RNG docs):
    ss = SeedSequence([_name_to_int(name), master_seed])
The string name is hashed with ``hashlib.blake2b`` (NOT the builtin ``hash()``,
which is ``PYTHONHASHSEED``-salted and non-reproducible across processes), and
the name-hash is placed BEFORE the master seed. That ordering is reorder-safe:
adding or removing a stream never shifts any other stream's resolved seed.

The master seed is injected once by the seeded entry point via
``set_master_seed`` (read from the frozen Config). Callers never pass raw seeds
around; ``get_rng`` raises if the module was not configured first.
"""

from __future__ import annotations

import hashlib

import numpy as np

# Module-level configuration + audit log. The log records every resolved
# (name -> seed) pair for the D-10 provenance sidecar.
_MASTER_SEED: int | None = None
_LOG: dict[str, int] = {}


def _name_to_int(name: str) -> int:
    """Deterministically hash a stream name to a 64-bit int.

    Uses ``hashlib.blake2b`` — reproducible across processes. The builtin
    ``hash()`` is salted by ``PYTHONHASHSEED`` and would silently break
    REPRO-01 (Pitfall 4).
    """
    return int.from_bytes(hashlib.blake2b(name.encode(), digest_size=8).digest(), "big")


def set_master_seed(seed: int) -> None:
    """Configure the single master seed once (called by the entry point).

    Resets the resolved-seed log so a fresh run starts clean.
    """
    global _MASTER_SEED
    _MASTER_SEED = int(seed)
    _LOG.clear()


def master_seed() -> int:
    """Return the configured master seed, or raise if unset."""
    if _MASTER_SEED is None:
        raise RuntimeError(
            "RNG not configured: call repro.rng.set_master_seed(cfg.master_seed) "
            "at the seeded entry point before requesting any stream."
        )
    return _MASTER_SEED


def get_rng(name: str) -> np.random.Generator:
    """Return the ``Generator`` for the named stream (the ONLY RNG entry point).

    Builds ``SeedSequence([name_hash, master_seed])`` with the name-hash before
    the master seed (reorder-safe), logs the resolved seed, and returns
    ``default_rng`` seeded by it.
    """
    root = master_seed()
    ss = np.random.SeedSequence([_name_to_int(name), root])
    # entropy is the list we passed in; the reproducible, stream-identifying word
    # is the name hash (first element) — log it as this stream's resolved seed.
    entropy = ss.entropy
    resolved = int(entropy[0]) if isinstance(entropy, (list, tuple)) else int(entropy)
    _LOG[name] = resolved
    return np.random.default_rng(ss)


def resolved_seed_log() -> dict[str, int]:
    """Return a copy of the ``{name -> resolved seed}`` log (for the sidecar)."""
    return dict(_LOG)
