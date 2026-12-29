import pytest

from settings import Settings, SettingsError


def test_size():
    assert Settings({"cache": "10MB"}).size("cache", 1) == 10 * 1024**2


def test_duration():
    assert Settings({"timeout": "5m"}).duration("timeout", 1) == 300


@pytest.mark.parametrize("values", [{}, {"timeout": " "}])
def test_blank_uses_default(values):
    assert Settings(values).duration("timeout", 30) == 30


def test_unknown_unit():
    with pytest.raises(SettingsError, match="timeout"):
        Settings({"timeout": "5x"}).duration("timeout", 1)
