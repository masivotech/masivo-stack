"""Looks for private details in text that is about to become public.

    python private.py draft.md [more files] [--word "client name"]

Run it from the repo you were working in, so it knows which names to look for.
Standard library only. Exit code 1 means something was found.
"""

import argparse
import getpass
import re
import subprocess
import sys
from pathlib import Path

PUBLIC_REPO = "masivotech/masivo-stack"
PATTERNS = {
    "email address": r"[\w.+-]+@[\w-]+\.[\w.-]+",
    "path on a computer": r"(?<![\w/])(/(home|Users|root|mnt|Volumes)/[^\s\"'`)]+|~/(?!\.masivo-stack)[^\s\"'`)]+)|\b[A-Za-z]:[\\/][^\s\"'`)]+",
    "secret": r"\b(gh[pousr]_\w{20,}|github_pat_\w{20,}|sk-[\w-]{16,}|xox[abprs]-[\w-]{10,}|AKIA[0-9A-Z]{16}|AIza[\w-]{30,}"
              r"|eyJ[\w-]{10,}\.[\w-]{10,}\.[\w-]*)|-----BEGIN [A-Z ]*PRIVATE KEY-----"
              r"|\b(password|passwd|secret|token|api[_-]?key)\b\s*[:=]\s*[\"']?[^\s\"'<]{6,}",
    "long random value": r"\b(?=\w*\d)(?=\w*[A-Za-z])[A-Za-z0-9_]{32,}\b",
    "IP address": r"\b(?!127\.0\.0\.1\b|0\.0\.0\.0\b)(\d{1,3}\.){3}\d{1,3}\b",
    "link": r"https?://[^\s)>\"'`]+",
    "mention": r"(?<![\w.`/@])@[A-Za-z][\w-]+(?!/)",
}
SAFE_LINK = re.compile(rf"https?://(github\.com/{PUBLIC_REPO}(?=[/#?]|$)|([\w-]+\.)*example\.(com|org|net)\b|localhost\b)", re.I)
SAFE_EMAIL = re.compile(r"@(([\w-]+\.)*example\.(com|org|net)|users\.noreply\.github\.com)$", re.I)
# Folder and account names that say nothing about anyone.
COMMON = set("main master src app api web test tests user users admin root runner home work code repo project origin git github".split())


def output(*command):
    try:
        result = subprocess.run(command, capture_output=True, stdin=subprocess.DEVNULL, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return result.stdout.decode("utf-8", "replace").strip() if result.returncode == 0 else ""


def local_names():
    """Names that belong to this user and the repo they are working in."""
    names = {getpass.getuser(): "your user name", Path.home().name: "your user name"}
    author = output("git", "config", "user.name")
    names[author] = "your name"
    for part in author.split():
        names[part] = "your name"
    names[output("git", "config", "user.email").split("@")[0]] = "your email name"
    for url in output("git", "remote", "-v").splitlines():
        match = re.search(r"[:/]([\w.-]+)/([\w.-]+?)(\.git)?\s", url)
        if match and f"{match[1]}/{match[2]}".lower() != PUBLIC_REPO:
            names[match[1]] = "the owner of the repo you are in"
            names[match[2]] = "the repo you are in"
    root = Path(output("git", "rev-parse", "--show-toplevel") or Path.cwd()).name
    if root != PUBLIC_REPO.split("/")[1]:
        names[root] = "the folder you are in"
    return {name: why for name, why in names.items() if len(name) > 2 and name.lower() not in COMMON}


def scan(text, names):
    found = []
    in_code = False
    for number, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("```"):
            in_code = not in_code
        for kind, pattern in PATTERNS.items():
            for match in re.finditer(pattern, line, re.I if kind == "secret" else 0):
                value = match[0].rstrip(".,;:")
                # A decorator or annotation in a code sample, not a person.
                if kind == "mention" and in_code and not line[:match.start()].strip():
                    continue
                if kind == "link" and SAFE_LINK.match(value) or kind == "email address" and SAFE_EMAIL.search(value):
                    continue
                shown = value[:6] + "..." if kind in ("secret", "long random value") else value
                found.append((number, kind, shown))
        for name, why in names.items():
            if re.search(rf"(?<![A-Za-z0-9]){re.escape(name)}(?![A-Za-z0-9])", line, re.I):
                found.append((number, why, name))
    return found


def main():
    parser = argparse.ArgumentParser(description="Look for private details in text.")
    parser.add_argument("files", nargs="+")
    parser.add_argument("--word", action="append", default=[], help="another private word to look for")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    names = {**local_names(), **{word: "a word you named" for word in args.word if word}}
    total = 0
    for file in args.files:
        try:
            text = Path(file).read_text(encoding="utf-8-sig", errors="replace")
        except OSError as error:
            sys.exit(f"Cannot read {file}: {error.strerror}")
        for number, kind, value in scan(text, names):
            total += 1
            print(f"{file}:{number}: {kind}: {value}")
    print(f"{total} found. " + ("Remove or replace them, then run this again." if total else "Read it yourself too; this cannot know every secret."))
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
