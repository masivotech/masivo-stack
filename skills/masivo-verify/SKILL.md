---
name: masivo-verify
description: Prove a change works by running it for real, before and after, comparing screenshots with the design or requirements, and trying the edge cases. Use before saying anything is done, fixed or passing, before opening a PR, and when checking someone else's change.
license: MIT
---

# Verify

A claim needs a result you saw, from the code as it is now. Any edit after a check makes that check old.

## 1. List what must be true

Take it from the request: the behaviour asked for, plus what must not change. Each line needs its own check.

## 2. Run the repo's checks

Use the commands CI uses. Read the output, not only the exit code: look for skipped tests, zero tests collected, and new warnings. If something fails, run it on the base version too, to see whether this change caused it.

## 3. Run the real thing

Tests passing is not the same as the product working. Use the change the way its user does:

| Change | Live check |
|---|---|
| Web page | Open it in a browser, use it, read the console, try a narrow screen, take a screenshot |
| API | Start the server, send real requests, check the status, body and stored data |
| Command line | Run the built command; check output, exit code and bad arguments |
| Library | Call it from a small script outside the repo, as installed |
| Mobile or desktop | Run it on a device or emulator, rotate, background and reopen it, take screenshots |
| Job or queue | Run it, run it again, stop it halfway and restart it |
| Database change | Apply it to a copy with realistic data, run the old code against it, then undo it |
| Build or CI | Run it from a clean checkout |
| Docs | Follow the steps as written, run the commands, open the rendered page |

**Cannot run it here?** Stop and ask for the setup, using [environments.md](environments.md). Do not replace the run with reading the code.

Use local or test systems and made-up data. Never use production without the user's clear approval for that action.

## 4. Before and after

For a fix, show the failure on the old code and the success on the new code, using the same steps. Use a separate `git worktree` for the old version, so nobody's uncommitted work is touched. If the check passes on both, it does not test the change.

## 5. Compare what you see

For anything with a screen:

1. Take screenshots with the size, theme and data the design uses. Add the smallest supported size, and the loading, empty and error states.
2. Open every screenshot and look at it. A saved file proves nothing.
3. Put it next to the design or the acceptance criteria. Check what is there, text, order, spacing, colour, cut-off or overlapping parts, and each state.
4. List every difference. Say whether it breaks a requirement or is only different data.

No design? Compare with the old version and the nearest similar screen, and say that is what you used.

Before sharing a screenshot, check it for names, tokens and other private data.

## 6. Can the check be trusted?

- **Right version**: the running build comes from the commit being checked. Stale builds, caches and old servers are the usual trap.
- **Can fail**: the check fails on the old code, or when you break the change on purpose.
- **Second source**: the screen says "saved", so look in the database. The API says 200, so read the record back.
- **Repeatable**: run it again from a clean start. For timing problems, run it many times and give the count.
- **Your own eyes**: do not pass on results from the author, CI or another agent as yours.

## 7. Edge cases

Go through [edge-cases.md](edge-cases.md). Pick those this change can reach and run them. Try to break it; do not try to confirm it.

## 8. Report

```markdown
Ran: commit <hash> on <system, device, browser>

| Check | Result | Evidence |
|---|---|---|
| <what was done> | <what was seen> | <output or screenshot> |

Not tested: <what, why, and what could go wrong>
```

Only list what was run. "Not tested" is for small leftovers; if a main requirement could not be run, the work is not verified. A failed check is reported as failed, even if it looks unrelated.

Remove test data and stop anything you started.
