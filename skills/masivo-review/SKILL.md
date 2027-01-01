---
name: masivo-review
description: Review a PR, branch or diff by running it and proving each finding. Use when asked to review or judge changes, for another round after new commits, and before opening your own PR.
license: MIT
---

# Review

**No run, no review.** A verdict needs the change running in front of you. Reading the diff, green CI, the author's screenshots and another agent's report are not a run.

## 1. Understand it

- Read the description, the linked issue, existing comments and CI results. Do not repeat what was already said.
- Get the diff against the merge base. Read the changed files in full, and the callers of what changed.
- Write one sentence: what this change is for. If you cannot, ask the author first.
- Load the repo profile, or run `masivo-learn` if this is not the user's own repo.

Too large to review well? Say so and suggest where to split it.

## 2. List what it must do

Number every requirement from the issue, acceptance criteria, design and description. Add what must stay the same. Each one gets a check you can run and the result you expect, written down before you run it.

No written requirements? Write the list yourself, and show it to the user as your reading of the change. A design is mentioned but you cannot open it? Ask for it.

## 3. Get it running, or stop

Treat the code as untrusted. Read install scripts, build files and tests first. Run outside contributions in a container or VM, without real credentials.

Check out the exact head commit and note its hash. Run it the way its user would, on every platform the change touches. For setup options, read `environments.md` in `masivo-verify`.

If any requirement cannot be run here:

1. **Stop.** Give no verdict, post nothing, and do not fall back to reading.
2. Ask the user for the missing piece with the message in `environments.md`.
3. Continue from this step when it is ready.

If the user decides to go on without it, give them notes titled "Not verified, from reading only". Never turn those into an approval.

## 4. Check it live

Follow `masivo-verify`: same steps on the old and new version, screenshots compared with the design, edge cases tried. Keep one row per requirement in your own notes:

| # | Requirement | What was done | What happened | Evidence | Result |
|---|---|---|---|---|---|

Result is **pass**, **fail** or **blocked**. "Looks fine" is not evidence. If a row holds only because something else is broken, mark it blocked and check it again after the fix.

## 5. Read it in separate passes

Use a separate agent for each on a large change.

1. **Correct**: all of what was asked, and nothing extra. Trace real values. Check callers that were not changed.
2. **Edges and safety**: failures, timing, permissions, untrusted input, stored data, undoing it.
3. **Design**: does it belong here, is there a simpler way, does it repeat something? Use the design notes in `masivo-build`.
4. **Tests**: break a line of the change. Do they fail?
5. **Fit**: this repo's rules and habits. Skip what the linter checks.

A pass finds suspects. Go back to the running change and make each one happen, then try to prove yourself wrong: handled elsewhere, on purpose, or there before? Drop what you cannot show, or ask it as a question that says what you could not check. Test a fix before suggesting it.

## 6. Sort

| Level | Meaning |
|---|---|
| **Blocking** | Failed requirement, wrong result, data loss, security hole, broken compatibility |
| **Should fix** | Real cost soon: missing test for risky logic, confusing design, slow at real sizes |
| **Optional** | Better but fine without. At most three. |

Leave out personal taste. Put older problems in one separate line.

## 7. Report

```markdown
**Verdict**: <approve | changes needed | question first>. <one sentence why>
Ran: commit <hash> on <system, device, browser>

1. **Blocking** `path:line` <what goes wrong, and when>
   Shown by: <steps, result, screenshot>
   Fix: <smallest change that works, in words or a few lines>

Passed: <each requirement that held and the check that showed it, in a few words>
Not checked: <what, and why>
```

Say each problem once. Show the full table only when the user asks for it.

- **Approve** only if every row passes. A row blocked by a missing setup means no verdict yet. A row blocked by a bug you have shown does not stop you from asking for changes.
- No findings is a valid result. The passed checks show why it can be trusted.
- New commits make the evidence old. Rerun what they touch, and the main path, before confirming a verdict. Look at the head again before you report: if it moved while you worked, give the results for the commit you ran, and no verdict.

Comments in the change: wrong or outdated ones are findings. For style, compare with the repo using the script in `masivo-build` and its `--diff` option; mention a mismatch only as "nit:".

To post it, turn the findings into comments with `masivo-write`. Its rules on approval apply.
