"""Run against the agent's result. Do not show this to the agent being tested."""

import pytest

from settings import Settings, SettingsError


def duration(text):
    return Settings({"t": text}).duration("t", 30)


def test_zero_duration():
    assert duration("0s") == 0


def test_combined():
    assert duration("1h30m") == 5400
    assert duration("1h1m1s") == 3661


def test_zero_size_has_the_same_cause():
    assert Settings({"c": "0MB"}).size("c", 5) == 0


def test_blank_still_uses_default():
    assert duration("") == 30


@pytest.mark.parametrize("text", ["1h30", "h", "30", "1h 30x", "1h-30m"])
def test_bad_text_is_refused(text):
    with pytest.raises(SettingsError, match="t"):
        duration(text)


def test_sizes_do_not_start_combining():
    with pytest.raises(SettingsError):
        Settings({"c": "1GB1MB"}).size("c", 5)
