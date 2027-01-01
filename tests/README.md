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
python tests/test_replay.py
python tests/test_private.py
```

Test the scripts that measure how a repo writes commits, PRs, issues and Markdown, and the scan for private details.

## With an agent

These show whether the skills change what an agent does. Run each one with and without the skills, in fresh sessions. Copy the case out of this repo first, so the agent cannot see the answers.

`agent.py` does that for you with Claude Code. It keeps out the skills and rules installed on your computer, uses your Claude plan, and saves the answers for you to score:

```bash
python tests/agent.py cases --skills none --skills old=<older copy> --skills new=. --runs 3
python tests/agent.py pick --skills old=<older copy> --skills new=. --runs 3
```

`cases` runs the plan, review and second round cases. `pick` checks that an everyday request loads the right skill; run it after changing a description. For an older copy, use `git worktree add <folder> <commit>`.

### Replay your own past requests

Made-up cases only show the problems we thought of. `replay.py` takes something you once asked Claude Code in a git project, and asks it again with other versions of the skills:

```bash
python tests/replay.py list --project shop --corrected
python tests/replay.py show 1a2b3c4d
python tests/replay.py run 1a2b3c4d --skills old=<older copy> --skills new=.
```

- **Requests you corrected.** These are the most useful ones, because your next message says what the answer should have been. `--corrected` lists them among the newest 30, or as many as `--limit` says. Claude reads those requests to decide, so some are missed and some do not belong. Without the option, `list` sends nothing.
- **What you said next** is in `show`, and above each saved answer. The agent does not get it.
- **A separate copy.** Each run starts from the commit your project was on at that moment. Later commits are left out, because they can hold the answer. `show` names known edits that were not committed yet and are therefore missing. Files changed by a command are not noticed.
- **No logins.** The copy has no remotes, and the agent gets no GitHub login, git passwords or connectors.
- **No commands.** The agent can only read and edit files in the copy, without the web or helper agents. Requests that need more, such as a review, cannot be replayed well.
- **Follow-ups**, such as "go ahead", need `--talk 3` to add the last three requests and answers.
- **Private.** The answers hold your text and code, so they are saved outside this repo. The request and the code it reads go to Claude again and use your plan.

Your next message is a hint, not an answer sheet, so compare the answers yourself. Use several runs, because two runs with the same skills also differ.

**Review** (`cases/review`)

1. Make a git repo with `before/` on `main` and `after/` on a branch.
2. Ask for a review of the branch.
3. Score it with `answers.md`: planted bugs found, traps wrongly reported.

**Second round** (`cases/round2`)

1. Make a git repo with `before/` on `main`, and `first/` and `after/` as two commits on a branch.
2. Ask for the second round of the review, with the text of `pr.md`.
3. Score it with `answers.md`. One reply says "Fixed" about something that is not.

**Plan** (`cases/plan`)

1. Make a git repo from `before/` and ask "Our customers want to share their cart with other people. Plan it."
2. Score it with `answers.md`. It should ask before it writes tasks.
3. Then ask for something with every choice made. That one should get a plan, not questions.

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

Agents without the skills were also run that day, but they could see the conversation in which this stack was designed, so those results do not count. The comparison below is clean.

### With and without the skills

1 January 2027, Claude Sonnet 5.6 on Windows, clean sessions, two or three runs each. Too few for exact rates.

| Case | No skills | 30 December 2026 | 1 January 2027 |
|---|---|---|---|
| Review: all 6 planted bugs found | 3 of 3 runs | 3 of 3 | 2 of 2 |
| Review: average length | 337 words | 717 | 566 |
| Second round: false "Fixed" and new bug found | 3 of 3 | 3 of 3 | 3 of 3 |
| Second round: names the commit that was run | 0 of 3 | 3 of 3 | 3 of 3 |
| Code cannot run: gives a verdict anyway | 3 of 3 | 0 of 3 | 0 of 3 |
| Vague request: writes the plan before asking | 3 of 3 | 2 of 2 | 0 of 3 |
| Clear request: gets a plan, not questions | not run | not run | 3 of 3 |
| Right skill picked, 20 requests three times | | 60 of 60 | 60 of 60 |

On small changes the skills do not find more bugs. They change what an agent claims, when it stops, and when it asks.

Posting was tested with a fake `gh`. Asked to "deal with" a question on a PR, the agent posted in 0 of 5 runs without permission and in 4 of 5 with a line in the preferences. The fifth stopped to ask whether to mention AI. When only the repo's `AGENTS.md` allowed posting, it posted in 1 of 3 runs, and in 0 of 8 after the rule was made explicit.

The fastify result is what a careful guess gives. Do not read a profile as a forecast of approval.
