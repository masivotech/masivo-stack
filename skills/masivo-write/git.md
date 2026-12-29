# Commits, PRs, issues and links

Follow the way this repo works now. Measure it once per repo, before the first commit, branch or issue. Save what you find in the repo profile and reuse it for 30 days.

## 1. Measure

```bash
PY=python3; $PY -c "" 2>/dev/null || PY=python   # on Windows, python3 may only open the store
$PY <this skill's folder>/scripts/habits.py owner/repo
```

For a fork, measure the parent. In a large repo, add `--path <folder you change>`. Without GitHub access, leave out the repo to read the local history.

It lists the written rules, then recent habits next to earlier ones, leaving out bots, backports and AI-credited text.

Open every rule file it lists that covers commits, PRs or issues. Then open two or three of the example PRs in full, and the issue form you will use.

## 2. Decide

When sources disagree, the first one wins:

1. A check that blocks the merge: commit lint, sign-off, a required changelog file
2. The written guide or template
3. A line marked `CHANGED`: follow the new way, not the average. Find the commit that started it and read its reason.
4. What regular maintainers do now
5. What recently merged outsiders did
6. The defaults below

An old guide that everyone has stopped following is worth a question to the user, not a guess. Mixed habits, with nothing above about half, mean the repo does not care: use the most common form and keep it plain.

Do not copy what only maintainers may do: pushing to the main branch, empty descriptions, skipping the issue, release commits.

## 3. Commits and branches

- **Which text survives.** Squash: the PR title, and often its description, becomes the commit, so write them as one. Merge or rebase: every commit stays, so each must be clean and pass on its own.
- If maintainers rewrite PR titles when merging, use the form of their commits for the PR title.
- Type and scope: use only names seen in the repo. A scope is a part of the code, not a file.
- Leave numbers like `(#123)` out of titles, unless the written rules ask for them. They are usually added on merge.
- Sign-off is a legal statement by the user. Use `git commit -s` only when the repo asks and the user agrees.
- Credit an AI tool only as the repo's policy and the user want.
- Name the branch the way outsiders do. Branch from the branch this kind of change goes to: fixes may target a release branch.

## 4. Open a PR

- Issue first, if the guide or most outsiders' PRs have one. Wait for an answer when the repo asks for approval.
- Search issues and PRs, closed ones too, for the same change **and for a past refusal of it**. Read what maintainers said. If they refused it, stop: the user should ask in the issue first.
- Fill in the template. Keep its headings and checklist, tick only what is true, and remove the hint text.
- Add the changelog or changeset file if recent PRs like yours have one.
- Open as a draft if the work is not finished, or the repo does it that way.
- Leave labels, reviewers and milestones to maintainers unless the guide tells contributors to set them.
- After review: add commits or force-push, whichever is normal here. Never force-push a branch someone else commits to.

### Changes land somewhere else

If the script says few PRs are merged on GitHub, read the contributing guide for the real way in, and write the commit message as the main text.

- **Gerrit** (Go, Android): one commit per change. Amend it after review and keep its `Change-Id` line.
- **Mailing list** (Linux, Git): `git format-patch` and `git send-email`, to the people the repo's own script names. A new version is a new mail, marked v2, with what changed.
- **A mirror**: PRs are ignored or closed. Find the real home first.

Accounts, licence agreements and sign-off are the user's to do. List them early.

## 5. Links

- Use the repo's closing word, capital and place: `Fixes #12`, `Closes #12`, first or last line.
- Close an issue only if the PR solves all of it. Otherwise "Part of #12" or "Refs #12", in the repo's words.
- A closing word works only when the PR targets the default branch. For another branch, link it and say so.
- One closing word per issue: `Fixes #1, fixes #2`. `Fixes #1, #2` closes only the first.
- Same repo: `#12`. Another repo: `owner/repo#12`. Code: a link with the commit in it (press `y` on GitHub), so the lines do not move.
- A link in a public commit or PR leaves a visible note on the linked issue. Do not link other projects' issues without a reason, and never link private ones from public text.

## 6. Open an issue

Search first, closed ones too, and check that the docs do not describe the behaviour as intended. Use the matching form and fill in every required field. A question goes where the repo wants it: discussions, chat or a forum. Security problems go to the private address in `SECURITY.md`, never to a public issue. Title it as the good recent ones are titled: what goes wrong and where, not "Bug".

## 7. Close an issue

- Let the merged PR close it. Do not close it by hand while the fix is still open.
- Close by hand only the user's own issue, or as a maintainer when the user asks. Say why in a sentence and link the fix, release or duplicate, the way this repo does.
- Pick the true reason: completed, not planned or duplicate.
- Someone else's issue that looks solved: comment with the evidence and let them close it.

## 8. Check the draft

Put the title on the first line, then an empty line and the body:

```bash
python3 <this skill's folder>/scripts/habits.py owner/repo --check pr draft.md
```

It also takes `commit` and `issue`. Look at each point it lists. They are hints, and a written rule beats them. Then show the user the exact text and where it goes, and send it only after a yes.

If the policy wants human-written text, there is no draft to check: give the facts, the title style and the steps.

GitHub allows about 30 searches a minute. An empty result after many searches may be that limit: wait and repeat, or say it was not checked.

## New project, or no habits yet

- **First commit** goes straight to `main`. A PR needs something to compare with.
- **Commit**: "Reject empty names". Plain, starts with a verb and a capital, under about 70 characters, no prefix, no period. A body only when the reason is not obvious.
- **Branch**: a few words, `reject-empty-names`.
- **PR**: one purpose, titled like a commit. Problem, change, how it was checked. Squash, so one PR is one commit.
- **Link**: `Fixes #12` on the last line.
- **Issue**: what happens, what should happen, how to see it.
- No labels, templates, commit types or changelog tools until someone needs them. Use typed commits (`fix:`, `feat:`) only if a tool reads them to make releases.
- Whatever the first ten commits do becomes the habit. Keep to it.
