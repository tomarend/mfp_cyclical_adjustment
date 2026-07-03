"""D-10 / REPRO-02: the provenance sidecar is complete, git-tolerant, deterministic."""

from __future__ import annotations

import json

import pytest

from repro import entry, provenance

REQUIRED_KEYS = {
    "git_hash",
    "git_dirty",
    "packages",
    "resolved_seeds",
    "master_seed",
    "config_sha256",
}

CONFIG_TEXT = "master_seed: 20260703\nkappa: 0.5\n"


def test_write_sidecar_has_all_keys(tmp_path):
    out = provenance.write_sidecar(
        tmp_path / "run.json", CONFIG_TEXT, {"entry:smoke": 123}
    )
    assert out.name == "run.json.provenance.json"
    data = json.loads(out.read_text())
    assert REQUIRED_KEYS <= set(data)
    assert data["resolved_seeds"] == {"entry:smoke": 123}
    assert data["master_seed"] == 20260703
    # config_sha256 is a stable hash of the exact config text.
    import hashlib

    assert data["config_sha256"] == hashlib.sha256(CONFIG_TEXT.encode()).hexdigest()


def test_write_sidecar_git_absent_degrades(tmp_path, monkeypatch):
    # Make git unavailable: empty PATH so subprocess cannot find the git binary.
    monkeypatch.setenv("PATH", "")
    out = provenance.write_sidecar(
        tmp_path / "run.json", CONFIG_TEXT, {"entry:smoke": 1}
    )
    data = json.loads(out.read_text())
    assert data["git_hash"] is None  # None, not a raised exception
    assert data["git_dirty"] is False


def test_git_helper_never_raises(monkeypatch):
    monkeypatch.setenv("PATH", "")
    assert provenance._git("rev-parse", "HEAD") is None


def test_entry_is_deterministic_across_runs(tmp_path):
    first = entry.main(tmp_path / "run_a.json")
    second = entry.main(tmp_path / "run_b.json")
    a = json.loads(first.read_text())
    b = json.loads(second.read_text())
    # The REPRO-02 headline: identical config hash + identical resolved seeds.
    assert a["config_sha256"] == b["config_sha256"]
    assert a["resolved_seeds"] == b["resolved_seeds"]
    assert a["resolved_seeds"], "entry point must populate the resolved-seed log"
