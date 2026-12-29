import re


class SettingsError(ValueError):
    pass


SIZES = {"B": 1, "KB": 1024, "MB": 1024**2, "GB": 1024**3}
SECONDS = {"s": 1, "m": 60, "h": 3600}


def _amount(name, text, units):
    match = re.fullmatch(r"(\d+)([A-Za-z]+)", text.strip())
    if not match or match[2] not in units:
        raise SettingsError(f"{name}: cannot read {text!r}")
    return int(match[1]) * units[match[2]]


class Settings:
    def __init__(self, values):
        self._values = values

    def _read(self, name, units):
        text = self._values.get(name, "")
        return _amount(name, text, units) if text.strip() else None

    def size(self, name, default):
        return self._read(name, SIZES) or default

    def duration(self, name, default):
        return self._read(name, SECONDS) or default
