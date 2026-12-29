---
name: masivo-verify
description: Prove a change works by running it for real, before and after, and by trying the edge cases. Use before saying anything is done, fixed or passing, before opening a PR, and when checking someone else's change.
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
| Mobile or desktop | Run it on a device or emulator, rotate, background and reopen it |
| Job or queue | Run it, run it again, stop it halfway and restart it |
| Database change | Apply it to a copy with realistic data, run the old code against it, then undo it |
| Build or CI | Run it from a clean checkout |

Use local or test systems and made-up data. Never use production without the user's clear approval for that action.

## 4. Before and after

For a fix, show the failure on the old code and the success on the new code, using the same steps. Use a separate `git worktree` for the old version, so nobody's uncommitted work is touched. If the check passes on both, it does not test the change.

## 5. Edge cases

Go through [edge-cases.md](edge-cases.md). Pick those this change can reach and run them. Try to break it; do not try to confirm it.

## 6. Report

```markdown
| Check | Result |
|---|---|
| <what was done> | <what was seen> |

Not tested: <what, why, and what could go wrong>
```

Only list what was run. If something cannot be run here, say so and give the exact steps for someone who can. A failed check is reported as failed, even if it looks unrelated.

Remove test data and stop anything you started.
