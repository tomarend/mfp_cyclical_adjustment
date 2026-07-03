"""The single seeded entry point (REPRO-01 / REPRO-02).

Run with ``python -m repro.entry`` (or ``uv run python -m repro.entry``). This
is the ONE place that wires the reproducibility contracts together:

    load_config()  ->  set_master_seed(cfg.master_seed)  ->  get_rng(...)  ->  write_sidecar(...)

It mirrors design-doc §510 ("Load config and seeds: print git hash, package
versions"), and running it twice with the same config produces a bit-identical
``config_sha256`` and ``resolved_seeds`` map in the sidecar.
"""

from __future__ import annotations

import json
from pathlib import Path

from config import config_text, load_config
from repro.provenance import write_sidecar
from repro.rng import get_rng, resolved_seed_log, set_master_seed

DEFAULT_RUN_OUTPUT = Path("figures") / "run.json"


def main(run_output: str | Path = DEFAULT_RUN_OUTPUT) -> Path:
    """Configure the RNG from the frozen config, draw a smoke stream, and write
    the provenance sidecar. Returns the sidecar path."""
    cfg = load_config()
    set_master_seed(cfg.master_seed)

    # Draw at least one demonstrator stream so the resolved-seed log is populated.
    get_rng("entry:smoke").standard_normal(3)

    seeds = resolved_seed_log()
    cfg_text = config_text()

    # Mirror design-doc §510: print git hash (if any), versions, resolved seeds.
    sidecar_path = write_sidecar(run_output, cfg_text, seeds)
    sidecar = json.loads(sidecar_path.read_text())

    print(f"master_seed:  {sidecar['master_seed']}")
    print(f"git_hash:     {sidecar['git_hash']}")
    print(f"git_dirty:    {sidecar['git_dirty']}")
    print(f"config_sha256:{sidecar['config_sha256']}")
    print("packages:")
    for pkg, ver in sidecar["packages"].items():
        print(f"  {pkg}: {ver}")
    print("resolved_seeds:")
    for name, seed in sidecar["resolved_seeds"].items():
        print(f"  {name}: {seed}")
    print(f"sidecar written: {sidecar_path}")

    return sidecar_path


if __name__ == "__main__":
    main()
