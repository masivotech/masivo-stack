---
name: masivo-learn
description: Learn a repo's real rules before contributing - its AI policy, written guidelines, what maintainers merge, reject and ask for in review. Use before the first change or PR in any repo without a current profile, or when asked what a project's maintainers want.
license: MIT
compatibility: Needs git and the GitHub CLI, signed in, with internet access
---

# Learn the repo

Output: one short profile, every rule backed by evidence.

Reuse a profile under 30 days old, but redo step 2: AI policies change quickly.

## 1. Identify the repo

```bash
R=owner/repo
gh repo view $R --json nameWithOwner,visibility,isFork,parent,viewerPermission,defaultBranchRef
```

For a fork, study the parent: that is where the PR goes.

| Situation | Where the profile goes |
|---|---|
| Not the user's repo, or public with other maintainers | `~/.masivo-stack/repos/<owner>__<repo>.md`. Never commit it. |
| User's own or team's private repo | Same place. Offer to add it to the repo's agent file; the user decides. |

In a private repo, keep its content out of web searches and public text.

No GitHub access: use the local files and `git log`, and write "PR history not checked" in the profile.

## 2. Can we contribute at all?

Check in this order, and stop at a clear ban:

1. Repo files: contributing guide, PR template, `AGENTS.md`, `CLAUDE.md`, any AI policy file, and the README.
2. The organisation's `.github` repo, and contributing pages those files link to.
3. Reasons given on recently closed PRs. Open every policy link found there.
4. PR and issue templates that ask about AI use.
5. Public repo: a web search for the project's AI policy. It may be a blog post.

```bash
gh api "repos/$R/git/trees/HEAD?recursive=1" --jq '.tree[].path' |
  grep -iE '(^|/)(contributing|agents|claude|ai[_-]?policy|codeowners|pull_request_template|governance|style)[^/]*$|^\.github/|(^|/)\.(editorconfig|pre-commit-config\.yaml)$'

gh api "repos/${R%%/*}/.github/git/trees/HEAD?recursive=1" --jq '.tree[].path'

# Read a file from either repo
gh api "repos/$R/contents/CONTRIBUTING.md" -H "Accept: application/vnd.github.raw"

# Why PRs were closed: last three human comments and review texts
gh pr list -R $R --state closed --search "is:unmerged sort:updated-desc" --limit 40 \
  --json number,title,author,closedAt,labels,comments,reviews \
  --jq '.[] | "#\(.number) \(.closedAt[0:10]) \(.author.login) [\([.labels[].name]|join(","))] \(.title)",
    ([.comments[], .reviews[]] | map(select((.body // "") != "" and ((.author.login // "") | test("bot|actions|socket|codecov";"i") | not))) | .[-3:][]
      | "    \(.author.login): \(.body[0:250]|gsub("\\s+";" "))")'

# What maintainers said about AI anywhere in issues and PRs
for q in '"AI generated"' 'LLM' 'slop'; do
  gh search issues "$q" -R $R --include-prs --match comments --sort updated --limit 8 \
    --json number,title,url --jq '.[] | "\(.url) \(.title)"'
done
```

One maintainer's comment is not a policy, unless others follow it. Note any linked policy you cannot open.

Record one verdict, with its link and a short quote:

| Verdict | Meaning | Next |
|---|---|---|
| **Banned** | AI-written contributions are refused | Save a short profile with the verdict and skip steps 3 to 6. Tell the user, and offer only help the policy clearly allows. If it does not say whether AI may explain the code, tell them that too. |
| **Allowed with conditions** | Disclosure, human-written text, human review, limits | List every condition. They bind `masivo-write`. |
| **Allowed** | Explicitly fine | Continue. |
| **Not stated** | Checked all five places, found nothing | Tell the user and let them decide whether to mention AI. |

Also stop and report if outside PRs are not accepted, the issue is locked, or a required claim or approval is missing.

## 3. How to build and check it

Read the CI files, and any shared workflow they call from another repo. They hold the commands that decide whether a PR passes. Record the exact install, build, lint, type, single-test and full-test commands. Take versions from the lock or tool files.

## 4. What gets merged

Look at about 30 merged PRs that are not backports or bot updates. Judge by outsiders' PRs.

```bash
gh pr list -R $R --state merged --search "sort:updated-desc" --limit 60 \
  --json number,title,author,additions,deletions,changedFiles,mergedBy,labels,createdAt,mergedAt \
  --jq '.[] | select((.author.is_bot | not) and (.title | test("backport";"i") | not)) | "#\(.number) +\(.additions)/-\(.deletions) files:\(.changedFiles) by:\(.author.login) merged:\(.mergedBy.login) \(.createdAt[0:10])>\(.mergedAt[0:10]) \(.title)"'
```

Read three recent merged outsider PRs in full. Note size, tests, changelog, docs and time to merge. For commits, PRs, issues and links, follow `git.md` in `masivo-write`. For code comments, use the script in `masivo-build`.

## 5. What gets pushed back

People who merge or close PRs are the maintainers, whatever their GitHub label says.

```bash
M='login1|login2'   # people who merge PRs, from step 4
for page in 1 2 3; do
  gh api "repos/$R/pulls/comments?per_page=100&page=$page&sort=created&direction=desc" \
    --jq '[.[] | select(.user.login | test("^('"$M"')$"))] | group_by([.pull_request_url, .path])[]
      | "#\(.[0].pull_request_url | split("/") | last) \(.[0].path)", (.[] | "  \(.user.login) r\(.id): \(.body[0:300]|gsub("\\s+";" "))")'
done
```

`#12` with `r345` links to `https://github.com/$R/pull/12#discussion_r345`. Group the comments by what they ask for. Ignore PRs closed as duplicate, stale or by their author.

## 6. Write the profile

Use [profile-template.md](profile-template.md). Rules for entries:

- **Rule**: written in a repo or project document, or seen from maintainers at least twice. Link it.
- **Hint**: seen once. Label it as a hint.
- Anything else stays out. Write "no evidence found" instead of guessing.
- Each entry says what to do.
- If a document and recent practice disagree, record both and follow the document.
- About 60 lines at most. Drop what linters enforce.

Done when: contributions are banned and the short profile says so with a link; or the AI verdict has a link or lists the five places checked, every command comes from a real file, and every entry has a link or a "hint" label.
