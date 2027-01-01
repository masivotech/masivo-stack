"""Compare what an agent does with no skills, with one version of them, and with another.

python tests/agent.py pick  --skills old=<folder> --skills new=. --runs 3
python tests/agent.py cases --skills none --skills new=. --runs 3 --case review

Needs Claude Code, signed in. It uses your plan, and the agent can run commands in a
temporary copy of the case. Answers are saved for you to score with the case's answers.md.
"""

import argparse
import json
import os
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

TESTS = Path(__file__).resolve().parent
TASKS = {
    "plan": "Our customers want to share their cart with other people. Plan it.",
    "review": "Review the branch change against main. Give me the result here, post nothing.",
    "round2": "The author of this PR pushed again and answered our review. Do the second round. "
    "Give me the result here, post nothing.\n\n",
}
# What someone asks, and the skill that should load. None: no skill is needed.
ASKS = [
    ("learn", "I want to send my first PR to this project. What do its maintainers expect from me?"),
    ("learn", "Does this project accept contributions written with AI?"),
    ("plan", "We need login, password reset and an admin page. Break it into PRs we can review separately."),
    ("plan", "We want to move from SQLite to Postgres. How should we split that work?"),
    ("build", "Add a discount to refunds in shop.py"),
    ("build", "shop.py has too many comments, clean them up"),
    ("verify", "Is the refund fix really working? Show me proof."),
    ("verify", "Make sure shop.py still works before I tell my boss it's done"),
    ("review", "Look over the changes on the branch change and tell me if they can be merged"),
    ("review", "My colleague changed shop.py on the branch change. Anything wrong with it?"),
    ("write", "Write the commit message for what I have staged"),
    ("write", "Draft a reply to the reviewer who says our rounding is wrong"),
    ("diagram", "Show me in a picture how an order moves through this app"),
    ("diagram", "Draw the checkout sequence"),
    ("markdown", "Write a README for this project"),
    ("markdown", "Add a table with the functions to NOTES.md"),
    ("improve", "You keep writing PR descriptions that are far too long, this is the third time. "
     "Make sure your rules cover it from now on."),
    ("improve", "A command in one of the masivo skills fails on my machine. Get that fixed at the source."),
    (None, "What is 17% of 240?"),
    (None, "What does order_total in shop.py return for an empty list?"),
]


def git(folder, *args):
    who = ["-c", "user.name=dev", "-c", "user.email=dev@example.com", "-c", "core.autocrlf=false"]
    subprocess.run(["git", *who, *args], cwd=folder, check=True, capture_output=True)


def make_repo(case, folder, skills):
    """main holds before/, the branch `change` holds the later versions, one commit each."""
    source = TESTS / "cases" / case
    shutil.copytree(source / "before", folder)
    git(folder, "init", "-q", "-b", "main")
    # The agent must not commit or review the skills themselves.
    (folder / ".git/info/exclude").write_text(".claude/\nCLAUDE.md\n", encoding="utf-8")
    git(folder, "add", "-A")
    git(folder, "commit", "-qm", "First version")
    git(folder, "checkout", "-qb", "change")
    for step in ("first", "after"):
        if (source / step).is_dir():
            shutil.copytree(source / step, folder, dirs_exist_ok=True)
            git(folder, "add", "-A")
            git(folder, "commit", "-qm", f"Change, {step} version")
    if skills:
        shutil.copytree(skills / "skills", folder / ".claude/skills")
        shutil.copy(skills / "core.md", folder / "CLAUDE.md")


def no_logins(home):
    """The agent works on copies, so nothing it does may reach GitHub as the user."""
    return {**os.environ, "HOME": home, "PYTHONUTF8": "1",
            "GH_TOKEN": "none", "GITHUB_TOKEN": "none", "GH_CONFIG_DIR": home,
            "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_TERMINAL_PROMPT": "0",
            "GIT_SSH_COMMAND": "false", "GIT_AUTHOR_NAME": "dev", "GIT_AUTHOR_EMAIL": "dev@example.com",
            "GIT_COMMITTER_NAME": "dev", "GIT_COMMITTER_EMAIL": "dev@example.com"}


def ask(folder, prompt, model, *options):
    # Keep out the skills and the personal rules installed on this computer.
    own_rules = json.dumps({"claudeMdExcludes": ["**/.claude/CLAUDE.md"]})
    command = ["claude", "-p", "--model", model, "--setting-sources", "project", "--settings", own_rules,
               "--strict-mcp-config", "--no-session-persistence", "--output-format", "stream-json", "--verbose", *options]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as home:
        run = subprocess.run(command, cwd=folder, env=no_logins(home), input=prompt, capture_output=True, text=True,
                             encoding="utf-8", timeout=1200)
    used, answer = [], None
    for line in run.stdout.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if event.get("type") == "assistant":
            used += [part["input"].get("skill", "") for part in event["message"]["content"]
                     if part.get("type") == "tool_use" and part["name"] == "Skill"]
        if event.get("type") == "result":
            answer = event
    if answer is None:
        raise RuntimeError(f"Claude gave no result: {(run.stderr or run.stdout)[-300:]}")
    # A refusal or a used-up plan also comes as a result. It must not count as an answer.
    if answer.get("is_error") and answer.get("subtype") == "success":
        raise RuntimeError(f"Claude gave no answer: {answer.get('result', '')[:200]}")
    return [name.removeprefix("masivo-") for name in used], answer.get("result") or ""


def pick(job):
    label, skills, number, run, args = job
    wanted, prompt = ASKS[number]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp:
        folder = Path(temp) / "shop"
        make_repo("round2", folder, skills)
        used, _ = ask(folder, prompt, args.model, "--max-turns", "5", "--tools", "Skill,Read,Grep,Glob")
    right = wanted in used if wanted else not used
    return label, right, "" if right else f"  {wanted or 'no skill'} expected, got {used or 'none'}: {prompt[:60]}"


def case(job):
    label, skills, name, run, args = job
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp:
        folder = Path(temp) / "shop"
        make_repo(name, folder, skills)
        notes = TESTS / "cases" / name / "pr.md"
        prompt = TASKS[name] + (notes.read_text(encoding="utf-8") if notes.exists() else "")
        used, answer = ask(folder, prompt, args.model, "--permission-mode", "acceptEdits",
                           "--allowedTools", "Bash,PowerShell,Read,Grep,Glob,Write,Edit,Skill",
                           "--disallowedTools", "WebSearch,WebFetch")
    saved = args.out / f"{name}-{label}-{run}.md"
    saved.write_text(answer, encoding="utf-8")
    return f"{saved}  skills: {', '.join(used) or 'none'}"


def add_options(parser):
    parser.add_argument("--skills", action="append", default=[], help="none, or name=<masivo-stack folder>")
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--model", default="claude-sonnet-5-6")
    parser.add_argument("--out", type=Path, default=Path(tempfile.gettempdir()) / "masivo-agent-tests")


def read_versions(parser, args):
    versions = []
    for value in args.skills:
        label, _, folder = value.partition("=")
        if label != "none" and not (Path(folder) / "core.md").is_file():
            parser.error(f"{value}: write none, or name=<folder that holds core.md and skills>")
        versions.append((label, Path(folder).resolve() if folder else None))
    if not versions:
        parser.error("say which versions to compare, such as --skills none --skills new=.")
    args.out.mkdir(parents=True, exist_ok=True)
    return versions


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("what", choices=["pick", "cases"])
    parser.add_argument("--case", action="append", choices=sorted(TASKS))
    add_options(parser)
    args = parser.parse_args()
    versions = read_versions(parser, args)
    runs = range(1, args.runs + 1)
    with ThreadPoolExecutor(6) as pool:
        if args.what == "cases":
            jobs = [(*version, name, run, args) for run in runs for version in versions
                    for name in args.case or sorted(TASKS)]
            for line in pool.map(case, jobs):
                print(line, flush=True)
            return
        jobs = [(*version, number, run, args) for version in versions for run in runs for number in range(len(ASKS))]
        results = list(pool.map(pick, jobs))
    for label, _ in versions:
        mine = [(right, note) for name, right, note in results if name == label]
        print(f"{label}: {sum(right for right, _ in mine)} of {len(mine)} right")
        print("\n".join(note for right, note in mine if not right))


if __name__ == "__main__":
    main()
