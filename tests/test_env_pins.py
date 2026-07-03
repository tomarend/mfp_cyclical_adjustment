from importlib.metadata import version


def test_pandas_below_3():
    major = int(version("pandas").split(".")[0])
    assert major == 2, f"pandas must be <3.0, got {version('pandas')}"


def test_core_pins():
    assert version("numpy").startswith("2.5")
    assert version("statsmodels") == "0.14.6"
    assert version("linearmodels") == "7.0"
