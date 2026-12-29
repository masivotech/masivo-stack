# Python

- **Commands**: read `pyproject.toml`, `tox.ini`, `noxfile.py` and CI. Use the project's own tool (uv, poetry, pip, tox, nox) and its virtual environment. Support the oldest version in `requires-python`.
- **Types**: match how strictly the repo types its code. Check outside data at the edge. Prefer a dataclass to a dict with known keys.
- **Errors**: no bare `except`. Keep the cause with `raise ... from err`. `assert` is removed under `-O`, so do not validate with it.
- **Traps**: mutable default arguments are shared between calls. Closures in loops see the last value. `if x` treats `0`, `""` and empty lists as missing; use `is None` when that matters. Generators can be read once. Naive and aware datetimes do not mix. Use `Decimal` for money.
- **Files**: use `with`, pass `encoding="utf-8"` for text, and prefer `pathlib` when the repo does.
- **Async**: no blocking calls inside `async def`. Keep a reference to created tasks. Let cancellation through.
- **Data**: no queries inside loops. Pass query values as parameters, never by formatting text.
- **Tests**: use the repo's fixtures. Parametrize cases that differ only in data. Patch where a name is used, not where it is defined.
