---
name: masivo-markdown
description: Write clean, readable Markdown - tables, lists, alerts, code blocks, links - and READMEs for new projects, without restyling what a repo already has. Use when creating or editing any .md file, adding a table, writing docs or a README, or formatting a long PR or issue.
license: MIT
compatibility: The Markdown script needs Python 3.9+ and git
---

# Markdown

Readers scan first: headings, first sentences and code blocks must make sense alone.

## 1. Whose style

```bash
PY=python3; $PY -c "" 2>/dev/null || PY=python   # on Windows, python3 may only open the store
$PY <this skill's folder>/scripts/markdown.py --habits
```

It shows how this repo writes Markdown. The first one that says something wins:

1. A linter or formatter setting, or a written docs guide
2. The file you are editing
3. The other docs in the repo
4. The defaults below

**Existing files keep their look.** Change the lines your task needs and nothing else: no reflowed paragraphs, realigned tables or swapped bullets. Tell the user about anything worth improving; do not do it.

## 2. Pick the right piece

| What you have | Use |
|:--|:--|
| One fact per item | List |
| A name and a short explanation | List: `- **name**: explanation` |
| Three or more facts per item, or things to compare | Table |
| Steps in order | Numbered list, one action each |
| A command, file or output | Code block |
| Real harm if missed | One alert |
| Long output few people need | `<details>` |
| A flow or structure | `masivo-diagram` |
| Anything else | A short paragraph |

## 3. Tables

```markdown
| Option    | Default | What it does                      |
|:----------|--------:|:----------------------------------|
| `timeout` |    30 s | How long to wait for an answer    |
| `retries` |       2 | Extra tries after a network fault |
```

- **The subject goes in the first column**, short and unique, the longest text last.
- **2 to 4 columns.** Five is the limit. With more, split it or swap rows and columns.
- **A cell is a phrase**, up to about 80 characters, without `<br>`. Explain below the table.
- **Align text left with `:--` and numbers right with `--:`.** Plain `---` centres the header above left-aligned text. Never centre text.
- **Long code or a bare link cannot wrap** and pushes the table wide. Use link text, and move long names to a list.
- **Units in the header or every cell**, equal decimals, yes and no in words, not only icons.
- **No empty cells.** Write "none" or "not tested". A column with the same value everywhere becomes a sentence.
- **Same kind of phrase down a column**, sorted by what the reader looks for.
- Write `\|` for a pipe inside a cell, also in code.

In the source, line up the pipes when rows stay under about 100 characters. Otherwise use one space around each cell. The script does it, in the repo's way if it has one. For new files or your own tables:

```bash
python3 <this skill's folder>/scripts/markdown.py --fix docs/options.md
```

## 4. The other pieces

- **Headings**: one `#`, then `##` and `###` without skipping. Sentence case, a few words, no emoji, no number, no period. Not bold text in place of a heading.
- **Paragraphs**: up to about four lines. The main point is the first sentence.
- **Lists**: `-`, up to about seven items, same kind of phrase, one level of nesting.
- **Code blocks**: name the language: `bash`, `json`, `text`. Commands without `$` so they can be copied; `console` when you show output too. Indent inside a list item to the item's text.
- **Inline code**: commands, paths, names and values from code only.
- **Bold**: the word a scanning reader needs, never a whole sentence.
- **Links**: the text says where it leads, never "here". Relative links inside the repo.
- **Alerts**: `> [!WARNING]` for harm, `> [!NOTE]` for a trap. One or two per page, never in a row. Other sites may show them as plain quotes.
- **Collapsed parts**: `<details>` with a summary that says what is inside. Leave an empty line after `</summary>`, or the Markdown inside is not formatted. Never hide a warning or a needed step.
- **Images**: alt text that says what is to be seen. No screenshots of text.
- **Line breaks in the source**: one line per paragraph, unless the repo wraps.
- **Leave out**: decorative emoji, centred text, `---` between sections, a hand-made table of contents.

## 5. README

New project: read [readme.md](readme.md) and start from its pattern.

**A README that exists stays as it is.** Add or correct only what your change needs, in its own place and tone. No new sections, badges, order or layout unless the user asks.

## 6. Check it

```bash
python3 <this skill's folder>/scripts/markdown.py README.md     # a new file, or one of yours
python3 <this skill's folder>/scripts/markdown.py --diff main   # only your lines; HEAD for uncommitted work
```

It finds broken or too wide tables, dead links, and lines that do not match the repo. A reason to differ is fine.

Then look at the rendered page. No preview at hand: `gh api markdown -F text=@README.md -f mode=gfm` gives GitHub's HTML. It sends the text to GitHub, so ask first for private work.
