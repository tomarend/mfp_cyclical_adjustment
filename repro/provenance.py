"""Per-run provenance sidecar (D-10, REPRO-02).

Every run writes a JSON sidecar next to its output recording enough to detect a
stale or config-drifted result: the git commit + dirty flag, package versions,
the resolved seed map from the RNG choke point, the resolved master seed, and a
content hash of the config file. It degrades gracefully when git is absent or
the repo is not initialised — ``git_hash`` becomes ``None`` and ``git_dirty``
becomes ``False`` rather than raising.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

# Packages whose exact versions are logged for reproducibility (the pinned stack).
_TRACKED_PACKAGES = (
    "numpy",
    "scipy",
    "pandas",
    "statsmodels",
    "linearmodels",
    "sdmx1",
    "matplotlib",
    "pyyaml",
)


def _git(*args: str) -> str | None:
    """Run a git command, returning stripped stdout or ``None`` on any failure.

    Never raises: git may be absent or the tree may not be a repository yet.
    """
    try:
        return subprocess.check_output(
            ["git", *args], text=True, stderr=subprocess.DEVNULL
        ).strip()
    except Exception:
        return None


def _package_versions() -> dict[str, str | None]:
    versions: dict[str, str | None] = {}
    for pkg in _TRACKED_PACKAGES:
        try:
            versions[pkg] = version(pkg)
        except PackageNotFoundError:
            versions[pkg] = None
    return versions


def write_sidecar(
    output_path: str | Path,
    config_text: str,
    seeds: dict[str, int],
) -> Path:
    """Write ``<output>.provenance.json`` next to ``output_path`` and return it.

    Contents (D-10):
        git_hash       — ``git rev-parse HEAD`` or ``None`` if git unavailable
        git_dirty      — bool; ``False`` when git is absent
        packages       — version() per tracked package (``None`` if not installed)
        resolved_seeds — the passed ``{name -> resolved seed}`` map
        master_seed    — the configured master seed
        config_sha256  — sha256 of the raw config file text
    """
    porcelain = _git("status", "--porcelain")
    sidecar = {
        "git_hash": _git("rev-parse", "HEAD"),
        "git_dirty": bool(porcelain),  # None -> False when git absent
        "packages": _package_versions(),
        "resolved_seeds": dict(seeds),
        "master_seed": _extract_master_seed(config_text),
        "config_sha256": hashlib.sha256(config_text.encode()).hexdigest(),
    }
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    out = output_path.with_suffix(output_path.suffix + ".provenance.json")
    out.write_text(json.dumps(sidecar, indent=2, sort_keys=True))
    return out


def _extract_master_seed(config_text: str) -> int | None:
    """Best-effort parse of ``master_seed`` from the raw config text.

    Kept dependency-light (no yaml import) and tolerant: returns ``None`` if the
    key is absent or unparseable, so the sidecar never fails on a malformed line.
    """
    for line in config_text.splitlines():
        stripped = line.split("#", 1)[0].strip()
        if stripped.startswith("master_seed:"):
            value = stripped.split(":", 1)[1].strip()
            try:
                return int(value)
            except ValueError:
                return None
    return None
