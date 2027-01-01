---
name: masivo-plan
description: Split work into small PRs or tasks, each with its own live check. Use for a feature, refactor, migration or fix with several parts, or too big to review in one sitting.
license: MIT
---

# Plan the work

A one-purpose change that fits in one small PR does not need a plan. Go to `masivo-build`.

## 1. State the goal

One or two sentences: what is wrong or missing now, and what someone can observe when it is fixed. If you cannot write the second part, ask the user.

Read the code involved before planning.

## 2. Settle the decisions first

Look up facts yourself. What is left for the user is scope, priorities, trade-offs and risk.

Sort each open question by what its answer changes:

- **Most of the plan**, such as what the feature is or where it lives: ask before writing any task, then stop and wait. A plan built on a guess gets thrown away.
- **One task**, or whether a small one is added: write the plan now and put it under "Open questions".

Ask a round like this:

```markdown
**1. <the choice, in words a user of the product would understand>**
- <option>: <what it gives, and what it costs>
- <option>: <...>

Recommended: <option>, because <reason>
```

- At most five in a round, the one that changes most first. A question that depends on an open answer waits for the next round.
- Number them, so "1 ok, 2 B" is a full answer. "ok" accepts every recommendation.
- List small choices you made yourself as "My call", one line each, so the user can object.
- An answer is vague or contradicts an earlier one: say so and ask once more.

The user told you to go ahead without asking: use your recommendations and mark them as assumptions.

## 3. Find the unknowns

List what the plan depends on that nobody has checked. Check the cheap ones now by reading code or running something. Put the riskiest remaining one in the first task, so a wrong assumption costs one task and not five.

## 4. Cut the tasks

Each task:

- has one purpose, and a title that fits without "and"
- leaves the main branch working if nothing after it is ever merged
- includes its own tests
- can be checked by running something
- fits the repo's usual PR size; with no profile, aim under about 300 changed lines, not counting generated files

Cut by behaviour a user or caller can see, not by layer. "Export works for one format" is a task. "Add all the models" is not.

Keep moving or renaming code apart from changing what it does. For changes to stored data or public interfaces: add the new form, move callers over, then remove the old form, as separate tasks.

## 5. Write it down

```markdown
## Goal
<now, and after>

## Not doing
<what a reader might expect that is left out, and why>

## Decided
<each decision in the user's words; yours marked "my call">

## Tasks
1. <title>
   - Change: <what, and in which area>
   - Check: <command or action, and the result expected>
   - Edge cases: <the ones that matter here>
   - Needs: <earlier task, or nothing>
   - Undo: <revert is enough, or what else it takes>

## Open questions
<question, the recommended answer, and the task it changes>
```

Add a diagram with `masivo-diagram` only if the order or the data flow is hard to follow in words.

Show the plan and wait for approval. Then take one task at a time: `masivo-build`, `masivo-verify`, `masivo-review`, `masivo-write`. If a task proves the plan wrong, stop and change the plan first.
