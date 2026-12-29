---
name: masivo-plan
description: Split work into small, separately reviewable tasks or PRs, each with its own live check. Use for a feature, refactor, migration or fix that has several parts, touches several areas, or is too big to review in one sitting.
license: MIT
---

# Plan the work

A one-purpose change that fits in one small PR does not need a plan. Go to `masivo-build`.

## 1. State the goal

One or two sentences: what is wrong or missing now, and what someone can observe when it is fixed. If you cannot write the second part, ask the user.

Read the code involved before planning. Ask only questions whose answer changes the plan, and bring a recommended answer to each.

## 2. Find the unknowns

List what the plan depends on that nobody has checked. Check the cheap ones now by reading code or running something. Put the riskiest remaining one in the first task, so a wrong assumption costs one task and not five.

## 3. Cut the tasks

Each task:

- has one purpose, and a title that fits without "and"
- leaves the main branch working if nothing after it is ever merged
- includes its own tests
- can be checked by running something
- fits the repo's usual PR size; with no profile, aim under about 300 changed lines, not counting generated files

Cut by behaviour a user or caller can see, not by layer. "Export works for one format" is a task. "Add all the models" is not.

Keep moving or renaming code apart from changing what it does. For changes to stored data or public interfaces: add the new form, move callers over, then remove the old form, as separate tasks.

## 4. Write it down

```markdown
## Goal
<now, and after>

## Not doing
<what a reader might expect that is left out, and why>

## Tasks
1. <title>
   - Change: <what, and in which area>
   - Check: <command or action, and the result expected>
   - Edge cases: <the ones that matter here>
   - Needs: <earlier task, or nothing>
   - Undo: <revert is enough, or what else it takes>

## Open questions
<question, and the recommended answer>
```

Add a diagram with `masivo-diagram` only if the order or the data flow is hard to follow in words.

Show the plan and wait for approval. Then take one task at a time: `masivo-build`, `masivo-verify`, `masivo-review`, `masivo-write`. If a task proves the plan wrong, stop and change the plan first.
