"""Checks structure, links, size and wording. Standard library only."""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CORE_MAX_LINES = 62
SKILL_MAX_WORDS = 900
# Some agents cut longer ones off, and the end says when to use the skill.
DESCRIPTION_MAX = 200
FILLER = re.compile(
    r"\b(robust|seamless|comprehensive|leverage|crucial|delve|cutting-edge|game-changer)\b", re.I
)
# These two list the filler words as things to avoid.
FILLER_ALLOWED = {"skills/masivo-write/SKILL.md", "skills/masivo-write/examples.md"}
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
FENCE = re.compile(r"^```.*?^```", re.M | re.S)


def frontmatter(text):
    match = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not match:
        return {}
    pairs = (line.split(":", 1) for line in match[1].splitlines() if ":" in line)
    return {key.strip(): value.strip() for key, value in pairs}


def check_skill(folder):
    path = folder / "SKILL.md"
    if not path.exists():
        return ["no SKILL.md"]
    text = path.read_text(encoding="utf-8")
    meta = frontmatter(text)
    problems = []
    if meta.get("name") != folder.name:
        problems.append("name does not match the folder")
    description = meta.get("description", "")
    if not 40 <= len(description) <= DESCRIPTION_MAX:
        problems.append(f"description must be 40 to {DESCRIPTION_MAX} characters, it has {len(description)}")
    if "Use " not in description:
        problems.append("description does not say when to use it")
    # Some parsers read an unquoted colon and space as a nested key.
    if ": " in description:
        problems.append("description contains ': '")
    if meta.get("license") != "MIT":
        problems.append("needs 'license: MIT', the folder is installed without the LICENSE file")
    if len(text.split("\n---\n", 1)[-1].split()) > SKILL_MAX_WORDS:
        problems.append(f"over {SKILL_MAX_WORDS} words")
    linked = {(folder / target).resolve() for target in LINK.findall(text)}
    for extra in folder.rglob("*.md"):
        if extra != path and extra.resolve() not in linked:
            problems.append(f"{extra.name} is not linked, so an agent will not find it")
    return problems


def check_text(path):
    text = path.read_text(encoding="utf-8")
    name = path.relative_to(ROOT).as_posix()
    problems = []
    if len(re.findall(r"^```", text, re.M)) % 2:
        problems.append("unclosed code block")
    for target in LINK.findall(FENCE.sub("", text)):
        if "://" in target or target.startswith("#"):
            continue
        resolved = (path.parent / target.split("#")[0]).resolve()
        if not resolved.exists():
            problems.append(f"broken link {target}")
        elif name.startswith("skills/"):
            # Installers copy each skill folder on its own.
            skill = ROOT.joinpath(*path.relative_to(ROOT).parts[:2])
            if not resolved.is_relative_to(skill):
                problems.append(f"link leaves the skill folder: {target}")
    if name not in FILLER_ALLOWED:
        problems += [f"filler word '{word}'" for word in FILLER.findall(text)]
    if "\u2014" in text:
        problems.append("contains a long dash")
    return problems


def main():
    results = {}
    skills = sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir())
    if not skills:
        results["skills"] = ["no skills found"]
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for folder in skills:
        problems = check_skill(folder)
        if f"`{folder.name}`" not in readme:
            problems.append("missing from README.md")
        results[folder.name] = problems
    for path in sorted(ROOT.rglob("*.md")):
        if any(part.startswith(".") for part in path.relative_to(ROOT).parts):
            continue
        results[path.relative_to(ROOT).as_posix()] = check_text(path)
    core = (ROOT / "core.md").read_text(encoding="utf-8").splitlines()
    if len(core) > CORE_MAX_LINES:
        results["core.md"].append(f"over {CORE_MAX_LINES} lines")
    if core[0] != "<!-- masivo-stack:start -->" or core[-1] != "<!-- masivo-stack:end -->":
        results["core.md"].append("must start and end with its markers, setup and updates need them")

    failed = {name: found for name, found in results.items() if found}
    for name, found in failed.items():
        for problem in found:
            print(f"{name}: {problem}")
    print(f"{len(results)} checked, {len(failed)} with problems")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
