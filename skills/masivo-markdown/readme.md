# README for a new project

A stranger should know in ten seconds what it is, and in a minute have it running. Everything else is a link.

## The order

1. **Name**, as the `#` heading.
2. **One sentence**: what it does and for whom, under about 120 characters. Concrete: "Prints today's tides for a harbour", not "A powerful tide solution".
3. **Proof**: the smallest real example with its output, or one screenshot for something you look at.
4. **Two or three sentences**, only if needed: why it exists, what it does not do, how finished it is.
5. **Install**: one command that can be copied, and what must be there first, with versions. Not published yet: how to run it from a copy of the code.
6. **Use**: the two or three most common tasks. Options in a table when there are three or more facts for each.
7. **Help**: where to ask, and a link for contributors.
8. **License**: one line.

Leave out a section that has nothing to say. Past about 300 lines, move the details to `docs/`.

## By kind of project

| Kind | Proof | Must also say |
|:--|:--|:--|
| Command-line tool | A command and its output | Supported systems |
| Library | Code of 5 to 10 lines that runs | Language versions |
| App | One screenshot | How to start it, or where it runs |
| Service, private or work | One request and its answer | How to run, test and deploy it, who owns it |
| Experiment | A sentence | That it is one, and what was learned |

## Pattern

````markdown
# tide-times

Prints today's high and low tides for a harbour, in your terminal.

```console
$ tide-times dover
Dover, 29 December 2026
  High  02:14   6.4 m
  Low   09:31   0.9 m
```

It works offline for harbours you have used before. Tide data comes from the UK Hydrographic Office.

## Install

```bash
pipx install tide-times
```

Needs Python 3.11 or newer.

## Use

```bash
tide-times dover            # today
tide-times dover --days 3   # the next three days
```

| Option   | Default | What it does               |
|:---------|:--------|:---------------------------|
| `--days` | `1`     | Number of days to show     |
| `--unit` | `m`     | Height in `m` or `ft`      |
| `--json` | off     | Prints JSON for scripts    |

> [!WARNING]
> Do not use this for navigation. Weather can move the real tide by an hour or more.

## Help

Questions and bugs: [open an issue](https://github.com/example/tide-times/issues). To change the code, read [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE)
````

## Rules

- **Run every command** from a clean folder before writing it down, and paste the real output. Not possible yet? Leave it out, or say it is planned.
- **Claim only what is there.** No planned features in the present tense, no "fast" without a number and how it was measured.
- **Badges**: none by default. At most three that help a reader decide, such as build, version and license, and only when they are live.
- **No** logo art, emoji headings, feature grids, tech stack lists, star requests, or a table of contents on a short page.
- **Ask the user** for what you cannot know: the license, where to get help, who maintains it. Never invent them. No answer yet: leave the section out and list the question in your reply, not in the README.
- The first sentence is also the repo description and the one in the package file. Keep them the same.
