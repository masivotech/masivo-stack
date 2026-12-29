"""Shows how a repo writes Markdown, and checks files against that or against the defaults.

    python markdown.py --habits             how the docs in this repo are written
    python markdown.py README.md            check whole files
    python markdown.py --diff main          check only the lines added since main
    python markdown.py --fix docs/a.md      tidy the table source in these files

Standard library only. The repo's own style wins; defaults apply where it has none. Widths are
estimates for GitHub's page. Exit code 1 means something needs a second look.
"""

import argparse
import re
import subprocess
import sys
import unicodedata
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

PAGE = 830  # pixels for text on a GitHub page
SOURCE_LIMIT = 100  # longest table row that is still lined up in the source
CONFIG = re.compile(r"(^|/)(\.markdownlint[^/]*|\.remarkrc[^/]*|\.prettierrc[^/]*|prettier\.config[^/]*|\.mdformat\.toml|dprint\.json|\.vale\.ini|\.editorconfig)$")
SKIPPED = re.compile(r"(^|/)(node_modules|vendor|third_party|dist|build|target|testdata|fixtures?|tests?|__tests__|licenses?)/|(^|/)(changelog|changes|history|license|news|releases?)[^/]*$", re.I)
SEPARATOR = re.compile(r"^\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?\s*$")
EMOJI = re.compile("[\u2600-\u27bf\U0001f300-\U0001faff]|:[a-z_]+:")
LINK = re.compile(r"(!?)\[((?:[^\[\]]|\[[^\]]*\])*)\]\(\s*<?([^)\s>]+)>?(?:\s+[\"'][^)]*)?\)")
VAGUE = re.compile(r"^(here|click here|this|this link|link|read more|more)$", re.I)
ALERT = re.compile(r"^\s*>\s*\[!(\w+)\]\s*$")
ALERTS = {"NOTE", "TIP", "IMPORTANT", "WARNING", "CAUTION"}
DEFAULTS = {"bullet": "-", "numbers": "1. 2. 3.", "headings": "#", "header alignment": "set with :--", "emoji in headings": "no", "code blocks": "name the language"}
# Shown, but not checked where the repo has no habit.
SUGGESTED = {**DEFAULTS, "table source": "pipes lined up if rows are short", "heading case": "Sentence case", "long paragraphs": "one line"}


@dataclass
class Table:
    line: int  # of the header
    rows: list  # cells, without the separator row
    separator: list
    source: list


@dataclass
class Page:
    lines: list
    code: set = field(default_factory=set)  # numbers of lines that are not Markdown text
    fences: list = field(default_factory=list)  # (line, language)
    open_fence: int = 0
    headings: list = field(default_factory=list)  # (line, level, text, underlined)
    tables: list = field(default_factory=list)

    def text(self):
        return ((i, line) for i, line in enumerate(self.lines, 1) if i not in self.code)


def git(*args, check=True):
    result = subprocess.run(["git", "-c", "core.quotepath=off", *args], capture_output=True, stdin=subprocess.DEVNULL)
    if check and result.returncode:
        sys.exit(result.stderr.decode("utf-8", "replace").strip())
    return result.stdout.decode("utf-8", "replace") if result.returncode == 0 else ""


def cells(line):
    """Splits a row the way GitHub does: every pipe counts, also in code, unless it is escaped."""
    line = line.strip()
    line = line[1:] if line.startswith("|") else line
    line = re.sub(r"(?<!\\)\|$", "", line)
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", line)]


def parse(source):
    lines = source.replace("\r\n", "\n").split("\n")
    page = Page(lines)
    fence = None
    start = 0
    if lines[0] == "---" and "---" in lines[1:]:
        start = lines.index("---", 1) + 1
        page.code.update(range(1, start + 1))
    comment = False
    for number, line in enumerate(lines[start:], start + 1):
        if fence:
            page.code.add(number)
            if re.match(rf"^\s*(?:>\s*)*{re.escape(fence[0])}{{{len(fence)},}}\s*$", line):
                fence, page.open_fence = None, 0
        elif match := re.match(r"^\s*(?:>\s*)*(?:[-*+]\s+|\d+[.)]\s+)?(`{3,}|~{3,})\s*([^`]*)$", line):
            fence, page.open_fence = match[1], number
            page.fences.append((number, match[2].strip()))
            page.code.add(number)
        elif comment or line.lstrip().startswith("<!--"):
            page.code.add(number)
            comment = "-->" not in line
    text = dict(page.text())
    for number, line in text.items():
        if match := re.match(r"^ {0,3}(#{1,6})\s+(.+?)\s*#*\s*$", line):
            page.headings.append((number, len(match[1]), match[2], False))
        elif re.match(r"^(=+|-{3,})\s*$", line) and re.match(r"^[^\s|>#*+-]", text.get(number - 1, "")):
            page.headings.append((number - 1, 1 if line[0] == "=" else 2, text[number - 1].strip(), True))
        elif SEPARATOR.match(line) and "|" in line and "|" in text.get(number - 1, ""):
            header = cells(text[number - 1])
            if len(header) != len(cells(line)):
                continue
            end = number + 1
            while text.get(end, "").strip() and not re.match(r"^\s*(#{1,6}\s|>|[-*+]\s|```)", text[end]):
                end += 1
            body = [cells(text[i]) for i in range(number + 1, end)]
            page.tables.append(Table(number - 1, [header, *body], cells(line), lines[number - 2:end - 1]))
    return page


def shape(table):
    if len(table.rows) < 3:
        return None
    ends = {tuple(m.start() for m in re.finditer(r"(?<!\\)\|", line.rstrip())) for line in table.source}
    padded = sum(bool(re.search(r"\S {2,}\|", line)) for line in table.source)
    if len(ends) == 1 or padded >= len(table.source) / 2:
        return "pipes lined up"
    return "tight" if all(re.search(r"\|\S", line) and not re.search(r"\S \|", line) for line in table.source[2:]) else "one space"


def titled(text):
    words = [w for w in re.findall(r"[A-Za-z][\w'-]*", re.sub(r"`[^`]*`", "", text))[1:] if len(w) > 3]
    return None if len(words) < 2 else "Title Case" if all(w[0].isupper() for w in words) else "Sentence case"


def styles(page, only=None):
    """Which way each thing is written, counted, optionally on some lines only."""
    found = {}

    def add(name, value, line):
        if value and (only is None or line in only):
            found.setdefault(name, []).append((value, line))

    previous = None
    for number, line in page.text():
        if match := re.match(r"^\s*([-*+])\s+\S", line):
            if not re.match(r"^\s*([-*_]\s*){3,}$", line):
                add("bullet", match[1], number)
        if match := re.match(r"^(\s*)(\d+)[.)]\s", line):
            if previous and previous[0] == match[1] and number - previous[2] < 12:
                add("numbers", "1. 1. 1." if match[2] == previous[1] == "1" else "1. 2. 3." if int(match[2]) == int(previous[1]) + 1 else None, number)
            previous = (match[1], match[2], number)
        elif line.startswith("#"):
            previous = None
    tables = {i for t in page.tables for i in range(t.line, t.line + len(t.source))}
    block = []
    for number, line in [*page.text(), (0, "")]:
        if re.match(r"^[A-Za-z*_`\[]", line) and number not in tables:
            block.append((number, line))
            continue
        if sum(len(text) for _, text in block) > 130:
            add("long paragraphs", "wrapped" if len(block) > 1 else "one line", block[0][0])
        block = []
    for number, _, text, underlined in page.headings:
        add("headings", "underlined" if underlined else "#", number)
        add("heading case", titled(text), number)
        add("emoji in headings", "yes" if EMOJI.search(text) else "no", number)
    for number, language in page.fences:
        add("code blocks", "name the language" if language else "no language", number)
    for table in page.tables:
        add("table source", shape(table), table.line)
        add("header alignment", "set with :--" if any(":" in s for s in table.separator) else "plain ---", table.line)
    return found


def settled(found, least=3):
    """The habits clear enough to follow. In the file itself, one example is enough."""
    result = {}
    for name, values in found.items():
        value, count = Counter(v for v, _ in values).most_common(1)[0]
        if len(values) >= least and count >= 0.7 * len(values):
            result[name] = value
    return result


def tracked():
    paths = git("ls-files", check=False).splitlines()
    docs = [p for p in paths if p.lower().endswith((".md", ".markdown")) and not SKIPPED.search(p)]
    docs.sort(key=lambda p: p.count("/"))
    return docs[:60], [p for p in paths if CONFIG.search(p)]


def read(path):
    try:
        return parse(Path(path).read_text(encoding="utf-8-sig", errors="replace"))
    except OSError as error:
        sys.exit(f"Cannot read {path}: {error.strerror}")


def repo_styles(without=()):
    total = {}
    for path in tracked()[0]:
        if path not in without and Path(path).is_file():
            for name, values in styles(read(path)).items():
                total.setdefault(name, []).extend(values)
    return total


def show_habits():
    docs, config = tracked()
    print(f"{len(docs)} Markdown files read. Settings: {', '.join(config) or 'none found'}")
    total = repo_styles()
    clear = settled(total)
    for name in ["bullet", "numbers", "headings", "heading case", "emoji in headings", "long paragraphs", "code blocks", "table source", "header alignment"]:
        counts = Counter(v for v, _ in total.get(name, []))
        seen = ", ".join(f"{v} ({n})" for v, n in counts.most_common()) or "never used"
        verdict = f"follow: {clear[name]}" if name in clear else f"mixed or too few, default: {SUGGESTED[name]}"
        print(f"  {name:20}{seen:44}{verdict}")
    pages = [read(p) for p in docs if Path(p).is_file()]
    alerts = sum(bool(ALERT.match(line)) for p in pages for _, line in p.text())
    details = sum("<details" in line for p in pages for _, line in p.text())
    print(f"  alerts {alerts}, collapsed parts {details}")


def visible(cell):
    cell = re.sub(r"!\[[^\]]*\](\([^)]*\)|\[[^\]]*\])", "image", cell)
    cell = LINK.sub(lambda m: m[2], cell)
    cell = re.sub(r"\[([^\]]+)\]\[[^\]]*\]", r"\1", cell)
    cell = re.sub(r":[a-z0-9_+-]+:", "\u2714", cell)
    return re.sub(r"</?\w[^>]*>", " ", cell).replace("\\|", "|").strip()


def narrowest(cell):
    """Pixels a cell needs even when every space becomes a line break."""
    widest = 0
    for code, text in re.findall(r"`+([^`]+)`+|([^`]+)", visible(cell)):
        for word in (code or text).split():
            widest = max(widest, len(word) * 7.5 + (11 if code else 0))
    return widest + 27


def check_table(table):
    header, *body = table.rows
    count = len(header)
    for offset, row in enumerate(body, 2):
        if len(row) != count:
            yield table.line + offset, f"row has {len(row)} cells, the header has {count}; write \\| for a pipe inside a cell"
    whole = [row for row in body if len(row) == count]
    width = sum(max(narrowest(row[i]) for row in [header, *whole]) for i in range(count))
    if width > PAGE:
        yield table.line, f"about {width:.0f} pixels wide at least, the page has {PAGE}: readers must scroll sideways"
    elif count > 5:
        yield table.line, f"{count} columns; split it or turn it around"
    if count == 1 or len(body) == 1:
        yield table.line, "one column or one row: a list or a sentence is easier"
    if any(not cell for cell in header[1:]):
        yield table.line, "a header is empty"
    if any(not cell for row in whole for cell in row):
        yield table.line, 'empty cells; say "none" or what is meant'
    longest = max((len(visible(c)) for row in whole for c in row), default=0)
    if longest > 120:
        yield table.line, f"a cell has {longest} characters; keep it to a phrase and explain below"
    if any(re.search(r"<br\s*/?>", c) for row in whole for c in row):
        yield table.line, "a line break inside a cell; use another row or a list"
    if any(re.fullmatch(r":-+:", s) for s in table.separator) and not all(len(visible(c)) < 4 for row in whole for c, s in zip(row, table.separator) if re.fullmatch(r":-+:", s)):
        yield table.line, "centred text; align text left and numbers right"


def anchor(text):
    text = re.sub(r"<[^>]+>", "", LINK.sub(lambda m: m[2], text))
    return re.sub(r"[^\w\- ]", "", text.lower()).strip().replace(" ", "-")


def check_page(path, page):
    """Things that are wrong in any style."""
    if page.open_fence:
        yield page.open_fence, "code block is never closed"
    last = 0
    if sum(level == 1 for _, level, *_ in page.headings) > 1:
        yield [n for n, level, *_ in page.headings if level == 1][1], "second top heading"
    for number, level, text, _ in page.headings:
        if last and level > last + 1:
            yield number, f"heading jumps from level {last} to {level}"
        last = level
    for table in page.tables:
        yield from check_table(table)
    known = Counter()
    anchors = set()
    for _, _, text, _ in page.headings:
        name = anchor(text)
        anchors.add(f"{name}-{known[name]}" if known[name] else name)
        known[name] += 1
    anchors |= {a for _, line in page.text() for a in re.findall(r"(?:id|name)=[\"']([^\"']+)", line)}
    root = Path(git("rev-parse", "--show-toplevel", check=False).strip() or ".")
    alerts = []
    for number, line in page.text():
        plain = re.sub(r"(`+)(?:(?!\1).)+\1", lambda m: "x" * len(m[0]), line)
        for image, text, target in LINK.findall(plain):
            if image and not text.strip():
                yield number, "image without alt text"
            if not image and VAGUE.match(text.strip()):
                yield number, f'link text "{text}" does not say where it leads'
            if target.startswith("#"):
                if len(target) > 1 and target[1:].lower() not in anchors and "%" not in target:
                    yield number, f"no heading for {target}"
            elif not re.match(r"[a-z][a-z0-9+.-]*:|//|\{", target, re.I):
                file = re.split(r"[#?]", target)[0].replace("%20", " ")
                place = root / file.lstrip("/") if file.startswith("/") else Path(path).parent / file
                if file and not place.exists():
                    yield number, f"no file at {target}"
        if match := ALERT.match(line):
            alerts.append(number)
            if match[1].upper() not in ALERTS:
                yield number, f"unknown alert {match[1]}"
        if "</summary>" in plain and number < len(page.lines) and page.lines[number].strip() and not page.lines[number].lstrip().startswith("<"):
            yield number, "no empty line after </summary>, so the Markdown below is not formatted"
        if re.match(r"^\*\*[^*]+\*\*:?\s*$", line) and not page.lines[number - 2].strip() and page.lines[number:number + 1] == [""] and len(line) < 60:
            yield number, "bold line used as a heading"
    if len(alerts) > 2:
        yield alerts[2], f"{len(alerts)} alerts on the page; readers stop seeing them"


def check(path, page, only, habits, own):
    """Checks one file; `only` limits it to some lines, `own` is the style the file already had."""
    found = [(n, text) for n, text in check_page(path, page) if only is None or n in only or
             any(t.line == n and only & set(range(t.line, t.line + len(t.source))) for t in page.tables)]
    rules = {**DEFAULTS, **habits, **own}
    for name, values in styles(page, only).items():
        wanted = rules.get(name)
        where = "in this file" if name in own else "in this repo" if name in habits else "the default"
        wrong = [line for value, line in values if wanted and value != wanted]
        if wrong:
            more = f" (and {len(wrong) - 1} more)" if len(wrong) > 1 else ""
            found.append((wrong[0], f"{name}: {where} is {wanted}{more}"))
    for number, text in sorted(set(found)):
        print(f"{path}:{number}: {text}")
    return len(set(found))


def changed_lines(base):
    base = git("merge-base", base, "HEAD", check=False).strip() or base
    added, current = {}, None
    for line in git("diff", "--unified=0", "--no-color", "--no-ext-diff", "--no-renames", base, "--", "*.md", "*.markdown").splitlines():
        if line.startswith("+++ "):
            current = line[6:] if line.startswith("+++ b/") else None
        elif current and (match := re.match(r"@@ -\S+ \+(\d+)(?:,(\d+))? @@", line)):
            added.setdefault(current, set()).update(range(int(match[1]), int(match[1]) + int(match[2] or 1)))
    for path in git("ls-files", "--others", "--exclude-standard", "--", "*.md", "*.markdown").splitlines():
        added[path] = None
    return base, added


def width(text):
    return sum(0 if unicodedata.combining(c) else 2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in text)


def format_table(table, line_up=True):
    """The same table with its pipes lined up, or with single spaces when rows would get too long."""
    count = len(table.rows[0])
    if any(len(row) != count for row in table.rows):
        return table.source
    indent = re.match(r"\s*", table.source[0])[0]
    widths = [max(3, *(width(row[i]) for row in table.rows)) for i in range(count)]
    line_up = line_up and sum(widths) + 3 * count + 1 <= SOURCE_LIMIT
    right = [s.endswith(":") and not s.startswith(":") for s in table.separator]

    def row(items):
        padded = [(" " * (w - width(c)) + c if r else c + " " * (w - width(c))) if line_up else c for c, w, r in zip(items, widths, right)]
        return indent + "| " + " | ".join(padded) + " |"

    def rule(mark, size):
        size = size + 2 if line_up else 3
        return (":" if mark.startswith(":") else "-") + "-" * (size - 2) + (":" if mark.endswith(":") else "-")

    marks = indent + "|" + "|".join(rule(s, w) for s, w in zip(table.separator, widths)) + "|"
    return [row(table.rows[0]), marks, *(row(r) for r in table.rows[1:])]


def fix(path, line_up):
    raw = Path(path).read_bytes().decode("utf-8")
    newline = "\r\n" if "\r\n" in raw else "\n"
    page = parse(raw)
    changed = 0
    for table in page.tables:
        new = format_table(table, line_up)
        changed += new != table.source
        page.lines[table.line - 1:table.line - 1 + len(table.source)] = new
    if changed:
        Path(path).write_bytes(newline.join(page.lines).encode("utf-8"))
    print(f"{path}: {changed} of {len(page.tables)} tables changed")


def main():
    parser = argparse.ArgumentParser(description="Show and check how Markdown is written.")
    parser.add_argument("files", nargs="*")
    parser.add_argument("--habits", action="store_true", help="show how this repo writes Markdown")
    parser.add_argument("--diff", metavar="BASE", help="check only lines added since this branch or commit")
    parser.add_argument("--fix", action="store_true", help="tidy the table source in the given files")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if args.habits:
        show_habits()
        return 0
    if args.fix and args.files:
        style = settled(repo_styles(without=[Path(f).as_posix() for f in args.files])).get("table source", "pipes lined up")
        for path in args.files:
            fix(path, style == "pipes lined up")
        return 0
    if not args.files and not args.diff:
        parser.error("name a file, or use --habits or --diff")
    total = 0
    if args.diff:
        top = git("rev-parse", "--show-toplevel").strip()
        base, targets = changed_lines(args.diff)
        habits = settled(repo_styles(without=targets))
        for path, only in sorted(targets.items()):
            if args.files and path not in args.files:
                continue
            before = git("show", f"{base}:{path}", check=False)
            total += check(path, read(Path(top, path)), only, habits, settled(styles(parse(before)), 1) if before else {})
    else:
        habits = settled(repo_styles(without=[Path(f).as_posix() for f in args.files]))
        for path in args.files:
            page = read(path)
            known = git("ls-files", "--", path, check=False)
            total += check(path, page, None, habits, settled(styles(page), 1) if known else {})
    print(f"{total} to look at again")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
