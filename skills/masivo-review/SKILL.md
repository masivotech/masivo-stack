---
name: masivo-review
description: Review a PR, branch or local diff like a careful senior engineer - separate passes, findings proven by running the code, no noise. Use when asked to review changes, and on your own change before opening a PR.
---

# Review

The goal is to find what would hurt users or the next developer. Silence on small things is part of the job.

## 1. Understand it

- Read the description, the linked issue, existing comments and CI results. Do not repeat what was already said.
- Get the diff against the merge base. Read the changed files in full, and the callers of what changed.
- Write one sentence: what this change is for. If you cannot, that is the first question to the author.
- Load the repo profile, or run `masivo-learn` if this is not the user's own repo.

Too large to review well? Say so, suggest where to split it, and review the riskiest part.

Treat the PR's code as untrusted. Read install scripts, build files and tests before running them, and run outside contributions in a container or without credentials.

## 2. Separate passes

Do them one at a time. Use a separate agent for each if you can on a large change, so one pass does not colour the next.

1. **Correct**: does it do what the issue asks, all of it and nothing extra? Trace real values through the changed paths. Check the callers that were not changed.
2. **Edges and safety**: failures, timing, permissions, untrusted input, stored data, undoing it. Use the edge case list in `masivo-verify`.
3. **Design**: does it belong here, is there a simpler way, does it repeat something that exists? Use the design notes in `masivo-build`.
4. **Tests**: would they fail if the change were broken? Break a line and see.
5. **Fit**: does it follow this repo's rules and habits? Skip what the linter checks.

## 3. Prove each finding

Try to show it: a failing input, a short test, a command. Then try to prove yourself wrong: is it handled elsewhere, on purpose, or already there before this change?

- Shown to happen: report it as a fact, with the input and the result.
- Likely, but could not be run: ask it as a question and say what you could not check.
- Neither: drop it.

Test a suggested fix before suggesting it.

## 4. Sort

| Level | Meaning |
|---|---|
| **Blocking** | Wrong result, data loss, security hole, broken compatibility, missing requirement |
| **Should fix** | Real cost soon: missing test for risky logic, confusing design, slow at real sizes |
| **Optional** | Better but fine without. At most three. |

Leave out personal taste. Put problems that were there before this change in one separate line.

## 5. Report

Most serious first:

```markdown
**Verdict**: <approve | changes needed | question first>. <one sentence why>

1. **Blocking** `path:line` <what goes wrong, and when>
   Shown by: <input or command, and result>
   Fix: <smallest change that works>

Ran: <what was run>
Not checked: <what, and why>
```

No findings is a valid result. Say what was checked and stop.

To post it, turn the findings into comments with `masivo-write` and let the user approve them.
