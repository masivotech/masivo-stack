---
name: masivo-write
description: Write PR descriptions, commit messages, issues, review comments and replies to reviewers in short, plain, human language. Use for commit and PR summaries and any text that other people will read on GitHub or a similar site.
---

# Write to people

## Before writing

Check the AI policy in the repo profile; run `masivo-learn` if there is none.

- **Human-written text required**: do not draft it. Give the user the facts as notes and let them write it.
- **Disclosure required**: add it in the form the repo asks for.
- **Not stated**: ask the user once per repo whether to mention AI, and record the answer in the profile. Nobody to ask: keep it as a draft and say this is still open.
- **Someone asks whether AI was used**: the answer is the truth.

Use the repo's template and fill in every section. Write in the language of the thread.

## Summaries: match the repo first

Before a commit message or PR description, read what this team really writes. Skip bots, and give recent ones and those by regular maintainers more weight.

```bash
git log -15 --no-merges --format='--- %an%n%B' -- <the folder you changed> | head -150
gh pr list -R owner/repo --state merged --limit 25 --json number,author,title,body \
  --jq '[.[] | select(.author.is_bot | not)] | .[:8][] | "--- #\(.number) \(.author.login): \(.title)\n\(.body | gsub("<!--[\\s\\S]*?-->"; "") | gsub("\\s*\\n"; "\n") | .[0:900])"'
```

Match the title format, length, sections, tense, how issues are linked, and whether a body is normal at all. If most commits are one line, write one line. A template or written rule beats what you saw. The honesty and AI rules above always apply.

New project: a subject under about 70 characters that says what changes ("Reject empty names"), a body only when the reason is not obvious, and the PR shape below.

## Voice

Write as one engineer to another who is busy.

- Start with the point. One idea per comment.
- Use common words and short sentences. Contractions are fine.
- Facts: what happens, when, and how you know. Mark guesses: "I think", "I haven't tested this".
- Talk about the code, not the person.
- Ask a question when you want to know something, not to hide an instruction.
- Vary it. A set of comments with the same shape reads like a form.

Leave out:

- openers and closers: "Great work!", "I hope this helps", "Let me know if"
- agreement for show: "You're absolutely right"
- inflated words: robust, seamless, comprehensive, leverage, crucial, delve
- headings, bold and lists in a comment of a few sentences
- a summary of what the reader just read
- emoji, unless the thread uses them

Thank someone when they did something specific, in a few words. Never invent experience, tests or opinions the user does not have.

## What each text needs

**Commit**: follow the repo's format. The subject says what changes, the body says why. No list of edited files.

**PR description**: the problem, what changed in behaviour, how it was checked, and anything risky or left out. Most need under 150 words. Add before/after proof from `masivo-verify`: a screenshot for visual changes, output for the rest. Add a diagram only when the flow is the hard part.

**Issue**: what you did, what happened, what you expected, version, and the smallest way to reproduce it. Search for duplicates first.

**Review comment**: the problem, when it happens, and a suggestion. Say "nit:" or "not blocking" when it is.

**Reply to a reviewer**: read all the comments first, and check each against the code.

- They are right: fix it, then say what changed in a sentence.
- Unclear: ask one specific question before changing anything.
- You disagree: give the reason and the evidence, once. The maintainer decides how their project works.
- You were wrong: say so briefly and move on.
- Out of scope: say so and offer a follow-up.

Reply in the thread. Leave resolving it to the reviewer unless the repo does it differently.

See [examples.md](examples.md) for the tone.

## Last check

Read it aloud. Cut the first sentence if the second still works alone. Check every claim against something that was run or read. Then show the exact text to the user, say where it will go, and post only after they approve.
