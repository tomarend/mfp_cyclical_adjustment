from pathlib import Path

import pytest

REQUIRED = [
    "config", "repro", "theory", "dgp", "estimators", "experiments",
    "harness", "deliverable0", "data", "data/fetch", "data/prep",
    "data/raw", "data/derived", "figures", "notebooks", "tests",
]


@pytest.mark.parametrize("d", REQUIRED)
def test_dir_exists(d):
    assert Path(d).is_dir(), f"missing package/data dir: {d}"
