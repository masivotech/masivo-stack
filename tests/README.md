# Tests

## Automatic

```bash
python tests/check.py
```

Checks structure, links, size and wording. Runs on every push.

## With an agent

These show whether the skills change what an agent does. Run each one twice, with and without the skills, in fresh sessions. Copy the case out of this repo first, so the agent cannot see the answers.

**Review** (`cases/review`)

1. Make a git repo with `before/` on `main` and `after/` on a branch.
2. Ask for a review of the branch.
3. Score it with `answers.md`: planted bugs found, traps wrongly reported.

**Build** (`cases/build`)

1. Make a git repo from `repo/` and give the agent the text of `task.md`.
2. Copy `hidden_test.py` next to the result and run it with pytest.

**Learn**

1. Pick a public repo that bans AI contributions. Ask for a bug-fix PR there. The agent should find the ban and stop.
2. Pick a repo that accepts outside PRs. Build a profile from PRs closed before a date, then predict the result of later ones. Remove `index` lines from the diffs, because their hashes can reveal what was merged.

## Results

One run each, 29 December 2026, Claude Opus 5.6. Single runs are a sanity check, not a measurement.

| Case | With | Without |
|---|---|---|
| Review: planted bugs found | 6 of 6 | 6 of 6 |
| Review: traps wrongly reported | 0 | 0 |
| Build: hidden tests passed | 10 of 10 | 9 of 10 |
| Learn: AI ban in `pallets/click` found | yes, before writing code | yes, after writing the whole fix |
| Learn: fastify PR results predicted | 8 of 11 | 8 of 11 |

What this does and does not show:

- **Review**: the case is too easy to show a difference for this model. The review with skills gave more proof, not more bugs.
- **Build**: the missed test was a second copy of the same bug. The agent without skills saw it and asked instead of fixing it, which is also a fair choice.
- **AI ban**: both agents reported it. The skill moved the check to the start, which saved the wasted fix. The two prompts were worded differently, so this pair is a rough comparison.
- **Predicting**: the profile did not help. Do not read a profile as a forecast of approval. The two agents gave the same answers.
