Two problems with durations in `settings.py`:

- `timeout = 0s` should turn the timeout off, but we get the default.
- `timeout = 1h30m` is refused. It should be 5400 seconds.
