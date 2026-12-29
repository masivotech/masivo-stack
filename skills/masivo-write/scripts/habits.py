"""Measures how a repo writes commits, PRs and issues, and compares a draft with it.

    python habits.py owner/repo                          recent habits next to earlier ones
    python habits.py owner/repo --check pr draft.md      a draft: title, empty line, body
    python habits.py                                     the local git history only

--path src/net looks at commits in one folder, for repos where each part has its own style.
--check takes commit, pr or issue. Needs the GitHub CLI, signed in, except for the last form.
Standard library only. The numbers describe habits; written rules come first. Exit code 1 with
--check means something needs a second look.
"""

import argparse
import json
import re
import statistics
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

RECENT = 30
TYPES = "feat|feature|fix|docs?|chore|refactor|tests?|ci|build|perf|style|revert|deps|release|types|bench"
FORMS = {
    "type: text": rf"({TYPES})!?:\s",
    "type(scope): text": rf"({TYPES})\([^)]*\)!?:\s",
    "[tag] text": r"\[[^\]]+\]",
    "KEY-123 text": r"(?!UTF|SHA|ISO|CVE|RFC)[A-Z][A-Z0-9]+-\d+\b",
    "emoji first": r":\w+:|[\u2600-\u27bf\U0001f300-\U0001faff]",
    "area: text": r"[\w./*@{},+ -]{1,40}:\s",
}
NUMBER_AT_END = re.compile(r"\s*\((?:#|GH-)\d+\)\s*$")
AI = re.compile(r"(co-authored-by|generated (with|by)|assisted-by)\W.{0,40}\b(claude|copilot|cursor|codex|chatgpt|gemini|aider|devin|openai|anthropic)", re.I)
CLOSING = re.compile(r"\b(close[sd]?|fix(?:e[sd])?|resolve[sd]?):?\s+(?=#\d|GH-\d|https?://\S+/issues/\d|[\w.-]+/[\w.-]+#\d)", re.I)
MENTION = re.compile(r"\b(refs?|references|related to|relates to|part of|see(?: also)?|follow[- ]?up (?:to|of)|supersedes|backport of|for|updates?)\b:?\s+(?=#\d|GH-\d|https?://\S+/(?:issues|pull)/\d)", re.I)
ONLY_LINK = re.compile(rf"[-*\s]*(?:{CLOSING.pattern}|{MENTION.pattern})\S+", re.I)
LINKS = {
    "#123": r"(?<![\w/&])#\d+\b", "GH-123": r"\bGH-\d+\b", "owner/repo#123": r"\b[\w.-]+/[\w.-]+#\d+\b",
    "full link": r"https?://\S+/(?:issues|pull)/\d+",
}
TRAILER = re.compile(r"^(signed-off-by|co-authored-by|reviewed-by|reviewed-on|tested-by|reported-by|acked-by|suggested-by|change-id|cc|link|refs?|fixes|closes|pr-url|bug):", re.I | re.M)
BACKPORT = re.compile(r"\bback-?port|cherry[- ]pick", re.I)
ODD_VERBS = set("embed need seed feed speed shed exceed proceed embed address pass process bypass focus access compress express "
                "suppress discuss canvas miss guess class alias this its always docs tests types deps bring string ping sing "
                "settings bindings missing red led bed".split())
RULE_FILES = re.compile(
    r"(^|/)(contributing|pull_request_template|commitlint\.config|\.commitlintrc|\.gitmessage|\.releaserc|release\.config"
    r"|release-please-config|cliff\.toml|\.czrc|dco\b|maintain(ers|ing)|releasing|submitting|security\.(md|rst|txt|adoc)|commit[-_]convention|(ai|llm)[-_]?policy|agents\.md|claude\.md|copilot-instructions)[^/]*$|(^|/)issue_template/|(^|/)pull_request_template/"
    r"|^\.husky/commit-msg$|^\.changeset/config|^(changelog\.d|newsfragments|changes)/", re.I)

PERSON = "login __typename"
QUERIES = {
    "repo": """viewerPermission squashMergeAllowed mergeCommitAllowed rebaseMergeAllowed squashMergeCommitTitle
      squashMergeCommitMessage defaultBranchRef{name} parent{nameWithOwner} hasIssuesEnabled hasDiscussionsEnabled
      pullRequestTemplates{filename body} issueTemplates{name title}""",
    "commits": """defaultBranchRef{target{... on Commit{history(first:100PATH){nodes{
      message committedDate parents{totalCount} author{name user{login}}}}}}}""",
    "pulls": f"""pullRequests(first:60,states:MERGED,orderBy:{{field:CREATED_AT,direction:DESC}}){{nodes{{
      number title body createdAt baseRefName headRefName author{{{PERSON}}} mergedBy{{login}} commits{{totalCount}}
      closingIssuesReferences{{totalCount}} timelineItems(itemTypes:HEAD_REF_FORCE_PUSHED_EVENT){{filteredCount}} mergeCommit{{messageHeadline parents{{totalCount}}}} labels(first:6){{nodes{{name}}}}}}}}""",
    "issues": f"""issues(first:60,orderBy:{{field:CREATED_AT,direction:DESC}}){{nodes{{
      number title body createdAt stateReason author{{{PERSON}}} labels(first:6){{nodes{{name}}}}}}}}""",
    "closed": f"""issues(first:50,states:CLOSED,orderBy:{{field:UPDATED_AT,direction:DESC}}){{nodes{{
      number stateReason author{{login}} timelineItems(last:1,itemTypes:CLOSED_EVENT){{nodes{{... on ClosedEvent{{
      createdAt actor{{{PERSON}}} closer{{__typename}}}}}}}} comments(last:3){{nodes{{createdAt body author{{{PERSON}}}}}}}}}}}""",
}


@dataclass
class Text:
    title: str
    body: str = ""
    date: str = ""
    author: str = ""
    bot: bool = False
    raw: dict = field(default_factory=dict)

    @property
    def ai(self):
        return bool(AI.search(self.body))


def run(*command):
    try:
        result = subprocess.run(command, capture_output=True, stdin=subprocess.DEVNULL, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as error:
        return None, str(error)
    out, err = (part.decode("utf-8", "replace") for part in (result.stdout, result.stderr))
    return (out if result.returncode == 0 else None), err.strip()


def ask(repo, fields):
    owner, name = repo.split("/")
    query = f"query($o:String!,$n:String!){{repository(owner:$o,name:$n){{{fields}}}}}"
    out, error = run("gh", "api", "graphql", "-f", f"query={query}", "-f", f"o={owner}", "-f", f"n={name}")
    if out is None:
        return None, error
    return json.loads(out)["data"]["repository"], ""


def is_bot(author):
    login = (author or {}).get("login") or ""
    return (author or {}).get("__typename") == "Bot" or bool(re.search(r"\[bot\]$|-bot$|^bot-|^(dependabot|renovate|github-actions)", login, re.I))


def clean(body):
    return re.sub(r"<!--.*?-->", "", (body or "").replace("\r\n", "\n"), flags=re.S).strip()


def text_of(node):
    return Text(node["title"], clean(node["body"]), node["createdAt"][:10], (node["author"] or {}).get("login", ""), is_bot(node["author"]), node)


def split_message(message):
    title, _, body = message.replace("\r\n", "\n").strip().partition("\n")
    return title.strip(), body.strip()


def rule_files(paths):
    found = [p for p in paths if RULE_FILES.search(p) and not re.search(r"(^|/)(translations|vendor|third_party|node_modules)/", p)]
    return sorted(found, key=lambda p: p.removeprefix(".github/").count("/"))


def fetch(repo, path=""):
    queries = dict(QUERIES, commits=QUERIES["commits"].replace("PATH", f",path:{json.dumps(path)}" if path else ""))
    with ThreadPoolExecutor() as pool:
        jobs = {name: pool.submit(ask, repo, fields) for name, fields in queries.items()}
        tree = pool.submit(run, "gh", "api", f"repos/{repo}/git/trees/HEAD?recursive=1", "--jq", ".tree[].path")
        shared = pool.submit(run, "gh", "api", f"repos/{repo.split('/')[0]}/.github/git/trees/HEAD?recursive=1", "--jq", ".tree[].path")
        found = {name: job.result() for name, job in jobs.items()}
        files = (tree.result()[0] or "").splitlines()
        org_files = (shared.result()[0] or "").splitlines()
    if found["repo"][0] is None:
        sys.exit(f"Cannot read {repo}: {found['repo'][1]}")
    data = {"name": repo, "path": path, "repo": found["repo"][0], "missing": [n for n, (value, _) in found.items() if value is None]}
    history = (((found["commits"][0] or {}).get("defaultBranchRef") or {}).get("target") or {}).get("history", {}).get("nodes", [])
    data["commits"] = []
    for node in history:
        title, body = split_message(node["message"])
        author = node["author"] or {}
        login = (author.get("user") or {}).get("login") or author.get("name") or ""
        data["commits"].append(Text(title, body, node["committedDate"][:10], login, is_bot({"login": login}), {"parents": node["parents"]["totalCount"]}))
    data["pulls"] = [text_of(n) for n in ((found["pulls"][0] or {}).get("pullRequests") or {}).get("nodes", [])]
    data["issues"] = [text_of(n) for n in ((found["issues"][0] or {}).get("issues") or {}).get("nodes", [])]
    data["closed"] = ((found["closed"][0] or {}).get("issues") or {}).get("nodes", [])
    data["files"] = rule_files(files) + [f"{repo.split('/')[0]}/.github: {p}" for p in rule_files(org_files)]
    return data


def local(path=""):
    out, error = run("git", "log", "-100", "--format=%cs%x1f%an%x1f%P%x1f%B%x1e", "--", *([path] if path else []))
    if out is None:
        sys.exit(f"Cannot read the git history: {error}")
    commits = []
    for record in out.split("\x1e"):
        if record.strip():
            date, author, parents, message = record.strip("\n").split("\x1f")
            commits.append(Text(*split_message(message), date, author, is_bot({"login": author}), {"parents": len(parents.split())}))
    files = (run("git", "ls-files")[0] or "").splitlines()
    return {"name": "", "commits": commits, "pulls": [], "issues": [], "closed": [], "repo": {}, "missing": [],
            "files": rule_files(files)}


def people(texts):
    """Written by people and accepted. AI-credited ones only count when there is little else."""
    human = [t for t in texts if not t.bot and t.raw.get("parents", 1) < 2 and not BACKPORT.search(t.title)
             and t.raw.get("stateReason") not in ("NOT_PLANNED", "DUPLICATE")]
    own = [t for t in human if not t.ai]
    return own if len(own) >= 10 or len(own) == len(human) else human


def form(title):
    return next((name for name, pattern in FORMS.items() if re.match(pattern, title)), "plain")


def bare(title):
    """The words after any prefix, without a number at the end."""
    title = NUMBER_AT_END.sub("", title)
    pattern = FORMS.get(form(title))
    return re.sub(rf"^(?:{pattern})", "", title).strip() if pattern else title


def share(part, whole):
    return f"{round(100 * part / whole)}%" if whole else "-"


def common(values, count=2):
    values = list(values)
    return ", ".join(f"{name} {share(n, len(values))}" for name, n in Counter(values).most_common(count)) or "-"


def verb(title):
    word = (re.findall(r"[A-Za-z]+", bare(title)) or [""])[0].lower()
    if word in ODD_VERBS or len(word) < 4:
        return "plain"
    return "added" if word.endswith("ed") else "adding" if word.endswith("ing") else "adds" if re.search(r"[^s]s$", word) else "plain"


def body_only(text):
    return "\n".join(line for line in text.body.split("\n") if not TRAILER.match(line) and not ONLY_LINK.fullmatch(line.strip())).strip()


def link_place(text):
    lines = [line for line in text.body.split("\n") if line.strip()]
    for number, line in enumerate(lines):
        if CLOSING.search(line):
            return "first line" if number == 0 else "last line" if number >= len(lines) - 2 else "middle"
    return None


def measure(texts, kind):
    size = len(texts)
    if not size:
        return {}
    bodies = [b for t in texts if (b := body_only(t))]
    rows = {
        "how many, since": f"{size}, {min(t.date for t in texts)}",
        "title form": common(form(t.title) for t in texts),
        "capital after the prefix": share(sum(bare(t.title)[:1].isupper() for t in texts), size),
        "verb like add / added / adds": " / ".join(share(sum(verb(t.title) == v for t in texts), size) for v in ("plain", "added", "adds")),
        "typical title length": f"{statistics.median(len(NUMBER_AT_END.sub('', t.title)) for t in texts):.0f}",
        "ends in a period": share(sum(t.title.endswith(".") for t in texts), size),
        "has a body": share(len(bodies), size),
        "typical words in a body": f"{statistics.median(len(b.split()) for b in bodies):.0f}" if bodies else "-",
        "closes an issue in the text": share(sum(bool(CLOSING.search(t.body)) for t in texts), size),
    }
    if kind == "commit":
        rows["ends in (#123)"] = share(sum(bool(NUMBER_AT_END.search(t.title)) for t in texts), size)
    else:
        rows["body has headings"] = share(sum(bool(re.search(r"^#{1,4} |^\*\*[^*]+\*\*:?$", b, re.M)) for b in bodies), len(bodies))
        rows["body has a checklist"] = share(sum(bool(re.search(r"^\s*[-*] \[[ x]\]", b, re.M | re.I)) for b in bodies), len(bodies))
        if kind == "pr":
            rows["linked to an issue"] = share(sum(bool(t.raw["closingIssuesReferences"]["totalCount"]) for t in texts), size)
        rows["has labels"] = share(sum(bool(t.raw["labels"]["nodes"]) for t in texts), size)
    return rows


def print_table(title, columns):
    columns = {name: rows for name, rows in columns.items() if rows}
    if not columns:
        return
    names = list(next(iter(columns.values())))
    width = max(map(len, names)) + 4
    widths = [max(len(name), *(len(col[r]) for r in names)) + 2 for name, col in columns.items()]
    print(f"\n{title}")
    print(" " * width + "".join(name.ljust(w) for name, w in zip(columns, widths)).rstrip())
    for row in names:
        print(("  " + row).ljust(width) + "".join(col[row].ljust(w) for col, w in zip(columns.values(), widths)).rstrip())


def changes(recent, earlier):
    """What moved a lot between the two groups, so an average would mislead."""
    if len(recent) < 10 or len(earlier) < 10:
        return []
    tests = {f'title form "{name}"': (lambda t, name=name: form(t.title) == name) for name in [*FORMS, "plain"]}
    tests |= {"capital after the prefix": lambda t: bare(t.title)[:1].isupper(), "has a body": lambda t: bool(body_only(t)),
              "ends in (#123)": lambda t: bool(NUMBER_AT_END.search(t.title)), "closes an issue": lambda t: bool(CLOSING.search(t.body))}
    found = []
    for name, test in tests.items():
        now, before = (sum(map(test, group)) / len(group) for group in (recent, earlier))
        if abs(now - before) >= 0.3:
            found.append(f"{name}: {before:.0%} before, {now:.0%} now")
    return found


def print_words(texts, label):
    used = [t.title for t in texts if form(t.title) != "plain"]
    prefixes = Counter(m[0].strip() for t in used if (m := re.match(FORMS[form(t)], t)))
    if prefixes and len(used) >= len(texts) * 0.15:
        print(f"{label} prefixes: " + ", ".join(f"{p} ({n})" for p, n in prefixes.most_common(9)))


def print_links(texts):
    joined = [t.body for t in texts]
    words = Counter(m[1].capitalize() for b in joined for m in CLOSING.finditer(b))
    soft = Counter(m[1].capitalize() for b in joined for m in MENTION.finditer(b))
    places = Counter(p for t in texts if (p := link_place(t)))
    shapes = {name: sum(len(re.findall(p, b)) for b in joined) for name, p in LINKS.items()}
    if words:
        print("Closing words: " + ", ".join(f"{w} ({n})" for w, n in words.most_common(4)) + ". Place: " + ", ".join(f"{p} ({n})" for p, n in places.most_common()))
    if soft:
        print("Mentions without closing: " + ", ".join(f"{w} ({n})" for w, n in soft.most_common(4)))
    if any(shapes.values()):
        print("Link shapes: " + ", ".join(f"{s} ({n})" for s, n in sorted(shapes.items(), key=lambda i: -i[1]) if n))


def print_trailers(texts):
    used = Counter(name for t in texts for name in {m[1].capitalize() for m in TRAILER.finditer(t.body)})
    if used := [(name, n) for name, n in used.most_common(6) if n > 1]:
        print("Lines at the end: " + ", ".join(f"{name} {share(n, len(texts))}" for name, n in used))


def one_line(text, limit=170):
    text = " ".join(text.split())
    return text if len(text) <= limit else text[:limit - 3] + "..."


def landing(pull):
    commit = pull.raw.get("mergeCommit")
    if not commit:
        return "unknown"
    if commit["parents"]["totalCount"] > 1:
        return "merge commit"
    title = NUMBER_AT_END.sub("", commit["messageHeadline"]).rstrip("…. ")
    if pull.title.startswith(title[:50]) or NUMBER_AT_END.search(commit["messageHeadline"]):
        return "squash"
    return "squash or rebase, own message"


def print_landing(data, pulls):
    repo = data["repo"]
    allowed = [name for name, key in (("squash", "squashMergeAllowed"), ("merge commit", "mergeCommitAllowed"), ("rebase", "rebaseMergeAllowed")) if repo.get(key)]
    print("\nHow PRs land")
    print(f"  allowed: {', '.join(allowed) or 'unknown'}. Recent: {common((landing(p) for p in pulls[:RECENT]), 3)}")
    if "squash" in allowed:
        title = {"PR_TITLE": "the PR title", "COMMIT_OR_PR_TITLE": "the commit title for one commit, else the PR title"}.get(repo["squashMergeCommitTitle"], "unknown")
        body = {"PR_BODY": "the PR description", "COMMIT_MESSAGES": "your commit messages", "BLANK": "empty"}.get(repo["squashMergeCommitMessage"], "unknown")
        print(f"  a squash suggests: title from {title}, body from {body}. The person merging can edit both.")
    squashed = [p for p in pulls[:RECENT] if landing(p).startswith("squash")]
    if len(squashed) >= 5:
        kept = sum(NUMBER_AT_END.sub("", p.raw["mergeCommit"]["messageHeadline"]).rstrip("…. ") in p.title for p in squashed)
        print(f"  the commit keeps the PR title: {share(kept, len(squashed))}" + (". Maintainers often rewrite it, so the commit style is the one they want." if kept < len(squashed) * 0.7 else ""))
    pushed = sum(bool(p.raw["timelineItems"]["filteredCount"]) for p in pulls[:RECENT])
    print(f"  force-pushed while open: {share(pushed, len(pulls[:RECENT]))}")
    print(f"  target branch: {common((p.raw['baseRefName'] for p in pulls[:RECENT]), 3)}. Commits per PR: {statistics.median(p.raw['commits']['totalCount'] for p in pulls[:RECENT]):.0f}")
    def shape(name):
        start = name.split("/")[0]
        return f"{start}/..." if "/" in name else "no folder"
    print(f"  branch names: {common((shape(p.raw['headRefName']) for p in pulls[:RECENT]), 4)}. Examples: {', '.join(p.raw['headRefName'] for p in pulls[:4])}")


def print_closing(closed, maintainers):
    ways, reasons, comments, spoken = Counter(), Counter(), [], 0
    by_hand = 0
    for issue in closed:
        event = (issue["timelineItems"]["nodes"] or [None])[0]
        if not event:
            continue
        actor = event["actor"] or {}
        closer = (event["closer"] or {}).get("__typename")
        who = "a bot" if is_bot(actor) else "the author" if actor.get("login") == (issue["author"] or {}).get("login") else "someone else, by hand"
        way = {"PullRequest": "a PR", "Commit": "a commit"}.get(closer, who)
        ways[way] += 1
        reasons[(issue["stateReason"] or "").lower().replace("_", " ")] += 1
        if closer or way == "a bot":
            continue
        by_hand += 1
        near = [c for c in issue["comments"]["nodes"] if (c["author"] or {}).get("login") == actor.get("login") and c["createdAt"][:10] == event["createdAt"][:10]]
        if near:
            spoken += 1
            if actor.get("login") in maintainers:
                comments.append((issue["number"], one_line(clean(near[-1]["body"]))))
    total = sum(ways.values())
    if not total:
        return
    print(f"\nHow issues close (last {total})")
    print("  closed by: " + ", ".join(f"{w} {share(n, total)}" for w, n in ways.most_common()))
    print("  reason: " + ", ".join(f"{r or 'none'} {share(n, total)}" for r, n in reasons.most_common()))
    print(f"  closed by hand with a comment the same day: {share(spoken, by_hand)} of {by_hand}")
    for number, body in comments[:4]:
        print(f"    #{number}  {body}")


def examples(texts, title, count=4, body=True):
    print(f"\n{title}")
    for text in texts[:count]:
        number = f"#{text.raw['number']} " if "number" in text.raw else ""
        print(f"  {number}{text.title}")
        if body and text.body:
            print(f"      {one_line(text.body, 260)}")


def report(data):
    commits, pulls, issues = (people(data[k]) for k in ("commits", "pulls", "issues"))
    repo = data["repo"]
    print(f"{data['name'] or 'local git history'}")
    if repo.get("parent"):
        print(f"This is a fork of {repo['parent']['nameWithOwner']}. A PR to the parent follows the parent's habits: measure that one.")
    if data["missing"]:
        print("Could not read: " + ", ".join(data["missing"]))
    print("\nWritten rules, read these first: " + (", ".join(data["files"][:14]) or "none found"))
    for name, all_texts in (("commits", data["commits"]), ("PRs", data["pulls"])):
        if all_texts:
            print(f"{name}: {len(all_texts)} read, {sum(t.bot for t in all_texts)} by bots, {sum(t.ai for t in all_texts)} credit an AI tool")
    mergers = {(p.raw.get("mergedBy") or {}).get("login") for p in data["pulls"]} - {None}
    if commits:
        recent, earlier = commits[:RECENT], commits[RECENT:]
        print_table(f"Commits on the main branch, by {len({c.author for c in recent})} people recently",
                    {"recent": measure(recent, "commit"), "earlier": measure(earlier, "commit")})
        print_words(recent, "Recent")
        for change in changes(recent, earlier):
            print(f"  CHANGED  {change}")
        print_trailers(recent)
        if len(pulls) < 5:
            print_links(recent)
    if data["name"] and commits and len(pulls) < 5:
        print(f"\nPRs by people merged on GitHub: {len(pulls)}. Changes land some other way: direct pushes, another review site or a mailing list. "
              "Read the contributing guide before opening a PR.")
    if data.get("path"):
        print(f"\nThe commits above are from {data['path']}. PRs and issues below are from the whole repo.")
    if len(pulls) >= 5:
        recent, earlier = pulls[:RECENT], pulls[RECENT:]
        outside = [p for p in pulls if p.author not in mergers]
        print_table("Merged PRs", {"recent": measure(recent, "pr"), "earlier": measure(earlier, "pr"), "by outsiders": measure(outside, "pr")})
        print_words(recent, "Recent")
        for change in changes(recent, earlier):
            print(f"  CHANGED  {change}")
        print_links(recent)
        print_landing(data, pulls)
    if issues:
        print_table("Issues, without the rejected ones", {"recent": measure(issues[:RECENT], "issue"), "earlier": measure(issues[RECENT:], "issue")})
        labels = Counter(label["name"] for i in issues for label in i.raw["labels"]["nodes"])
        if labels:
            print("Labels: " + ", ".join(f"{name} ({n})" for name, n in labels.most_common(8)))
    if data["closed"]:
        print_closing(data["closed"], mergers)
    if commits:
        examples(commits, "Commits to copy the style of")
    if len(pulls) >= 5:
        examples([p for p in pulls if p.author not in mergers] or pulls, "Merged PRs to copy the style of, outsiders first")
    if repo.get("viewerPermission"):
        allowed = "can" if repo["viewerPermission"] in ("ADMIN", "MAINTAIN", "WRITE", "TRIAGE") else "cannot"
        print(f"\nYou {allowed} label, assign or close other people's issues here.")


def check(data, kind, draft):
    texts = people(data[{"commit": "commits", "pr": "pulls", "issue": "issues"}[kind]])[:RECENT]
    title, body = split_message(draft)
    if len(texts) < 5 and kind == "pr" and len(people(data["commits"])) >= 5:
        print("Too few merged PRs here, so this compares with the commits.")
        texts, kind = people(data["commits"])[:RECENT], "commit"
    found = []
    if len(texts) < 5:
        if len(title) > 70:
            found.append(f"title has {len(title)} characters; the default is 70 at most")
        if title.endswith("."):
            found.append("title ends in a period")
        for item in found:
            print(f"  {item}")
        print(f"{len(found)} to look at again, compared with the defaults: only {len(texts)} here to learn from")
        return 1 if found else 0
    size = len(texts)
    forms = Counter(form(t.title) for t in texts)
    own = form(title)
    prefixed = {"type: text", "type(scope): text"}
    alike = sum(n for name, n in forms.items() if name == own or {name, own} <= prefixed)
    if alike < size * 0.15:
        best = forms.most_common(1)[0]
        found.append(f'title form is "{own}"; most here use "{best[0]}" ({share(best[1], size)})')
    if own in prefixed and alike >= size * 0.15:
        used = {re.match(r"\w+", t.title)[0].lower() for t in texts if form(t.title) in prefixed}
        word = re.match(r"\w+", title)[0]
        if word.lower() not in used:
            found.append(f'type "{word}" is not used recently; used: {", ".join(sorted(used))}')
    capitals = sum(bare(t.title)[:1].isupper() for t in texts) / size
    if bare(title)[:1].isalpha() and (capitals >= 0.9 and bare(title)[:1].islower() or capitals <= 0.1 and re.match(r"[A-Z][a-z]", bare(title))):
        found.append(f"capital after the prefix: {capitals:.0%} have one here")
    lengths = sorted(len(NUMBER_AT_END.sub("", t.title)) for t in texts)
    if len(title) > max(lengths[-2], 50):
        found.append(f"title has {len(title)} characters; nearly all here have {lengths[-2]} or fewer")
    if title.endswith(".") and not any(t.title.endswith(".") for t in texts):
        found.append("title ends in a period; none do here")
    if NUMBER_AT_END.search(title) and (kind == "pr" or data["repo"].get("squashMergeAllowed")):
        found.append("number at the end of the title: GitHub adds the PR number itself when it squashes")
    bodies = [len(body_only(t).split()) for t in texts if body_only(t)]
    words = len(body_only(Text(title, clean(body))).split())
    if words and len(bodies) < size * 0.2:
        found.append(f"has a body; only {share(len(bodies), size)} do here")
    if not words and len(bodies) >= size * 0.9:
        found.append(f"no body; {share(len(bodies), size)} have one here")
    if bodies and words > max(sorted(bodies)[-min(2, len(bodies))], 60):
        found.append(f"body has {words} words; nearly all here have {sorted(bodies)[-min(2, len(bodies))]} or fewer")
    if kind == "commit" and sum("signed-off-by:" in t.body.lower() for t in texts) > size * 0.8 and "signed-off-by:" not in body.lower():
        found.append("no Signed-off-by line; nearly all have one here. Use git commit -s")
    if kind == "pr":
        headings = {h.strip().lower() for template in data["repo"].get("pullRequestTemplates") or [] for h in re.findall(r"^#{1,4}\s+(.+)$", clean(template["body"]), re.M)}
        # Sections that most people drop are left out: the template may ask, but the repo does not insist.
        missing = [h for h in headings if h not in body.lower() and sum(h in t.body.lower() for t in texts) >= size / 2]
        if missing and len(data["repo"]["pullRequestTemplates"]) == 1:
            found.append("template sections missing: " + ", ".join(sorted(missing)))
    for item in found:
        print(f"  {item}")
    print(f"{len(found)} to look at again, compared with {size} recent ones")
    return 1 if found else 0


def main():
    parser = argparse.ArgumentParser(description="Measure how a repo writes commits, PRs and issues.")
    parser.add_argument("repo", nargs="?", help="owner/repo; left out, only the local git history is read")
    parser.add_argument("--path", default="", help="only commits that touch this folder or file")
    parser.add_argument("--check", nargs=2, metavar=("KIND", "FILE"), help="compare a draft: commit, pr or issue")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if args.repo and not re.fullmatch(r"[\w.-]+/[\w.-]+", args.repo):
        sys.exit("Give the repo as owner/repo")
    if args.check and args.check[0] not in ("commit", "pr", "issue"):
        sys.exit("--check takes commit, pr or issue")
    data = fetch(args.repo, args.path) if args.repo else local(args.path)
    if not data["commits"] and not data["pulls"]:
        print("No history to learn from. Use the written rules, or the defaults.")
        return 0
    if args.check:
        return check(data, args.check[0], Path(args.check[1]).read_text(encoding="utf-8-sig"))
    report(data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
