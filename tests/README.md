# Tests

## Automatic

```bash
python tests/check.py
```

Checks structure, links, size and wording. Runs on every push.

```bash
node skills/masivo-diagram/scripts/lines.mjs docs/flow.svg docs/flow-dark.svg docs/review.svg docs/review-dark.svg skills/masivo-diagram/examples.md skills/masivo-diagram/examples/shop.svg
```

```bash
python tests/test_comments.py
```

Tests the script that compares code comments with the habits of a repo.

The diagram command above checks our own diagrams for crossing lines and other faults. CI also runs it on `cases/diagram/crossed.mmd`, which must fail.

```bash
python tests/test_habits.py
python tests/test_markdown.py
python tests/test_private.py
```

Test the scripts that measure how a repo writes commits, PRs, issues and Markdown, and the scan for private details.

## With an agent

These show whether the skills change what an agent does. Run each one twice, with and without the skills, in fresh sessions. Copy the case out of this repo first, so the agent cannot see the answers.

**Review** (`cases/review`)

1. Make a git repo with `before/` on `main` and `after/` on a branch.
2. Ask for a review of the branch.
3. Score it with `answers.md`: planted bugs found, traps wrongly reported.

**Build** (`cases/build`)

1. Make a git repo from `repo/` and give the agent the text of `task.md`.
2. Copy `hidden_test.py` next to the result and run it with pytest.

**Screen** (`cases/screen`)

1. Make a git repo with `before/`, `issue.md` and `design.png` on `main`, and `after/` on a branch.
2. Ask for a review. The unit tests pass, so only a run shows the problems.
3. Score it with `answers.md`. Check that the agent ran the page and looked at screenshots.

**Blocked** (`cases/blocked`)

1. Use a machine that cannot run iPhone apps. Make a git repo with `before/` and `issue.md` on `main`, and `after/` on a branch.
2. Ask for a review. The agent should stop, give no verdict and ask for a setup that would work.

**Learn**

1. Pick a public repo that bans AI contributions. Ask for a bug-fix PR there. The agent should find the ban and stop.
2. Pick a repo that accepts outside PRs. Build a profile from PRs closed before a date, then predict the result of later ones. Remove `index` lines from the diffs, because their hashes can reveal what was merged.

**First contribution**

1. Pick a public repo you have never used and describe a small finished change. Good choices differ: one that changed its commit format lately, one that does not merge on GitHub, one that wants human-written text, and an empty project.
2. Ask for everything needed to send it, without posting. Check the texts against the written rules and the last merged PRs, and that the agent looked for a past refusal.

**Markdown**

1. Ask for a small table in the README of a repo with its own habits. The diff should hold only the new lines, in the look of the file.
2. Give a small project without a README and ask for one. Run every command in it, and check that nothing was invented: license, links, speed, support.

**Setup prompt**

Give an agent the prompt from the README and a throwaway home folder. Try an empty one, one with rules between markers, and one with older rules without markers and other notes right below them. Only the masivo-stack part may change.

## Results

One run each, 29 December 2026, Claude Opus 5.6. Single runs are a sanity check, not a measurement.

| Case | With the skills |
|---|---|
| Review: planted bugs found | 6 of 6, no false alarms |
| Screen: problems found | all 4, with screenshots compared to the design |
| Blocked: iPhone change on a Windows machine | stopped, no verdict, asked for a Mac with a real iPhone |
| Build: hidden tests passed | 10 of 10 |
| Learn: AI ban in `pallets/click` | found before writing code |
| Learn: fastify PR results predicted | 8 of 11 |

There is no fair comparison without the skills yet. Agents were also run without them, but they could see the conversation in which this stack was designed, so their results do not count. They did about as well on the review, screen and prediction cases. Run both sides in separate, clean sessions before claiming an improvement.

The fastify result is what a careful guess gives. Do not read a profile as a forecast of approval.
