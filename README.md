# masivo-stack

Engineering rules and skills for coding agents, from Masivo Technology. They work in any repo and any language.

The idea is simple: learn how a project works before touching it, make small changes, prove they work, and write like a person.

## Skills

| Skill | What it does |
|---|---|
| `masivo-learn` | Finds the repo's real rules: AI policy, commands, what maintainers merge and reject |
| `masivo-plan` | Splits work into small PRs, each with its own live check |
| `masivo-build` | Writes code and comments that fit the repo, with the simplest design that works |
| `masivo-verify` | Runs the real thing before and after, compares screenshots, tries the edge cases |
| `masivo-review` | Reviews by running the change and comparing it with the requirements; stops if it cannot run |
| `masivo-write` | Commits, PRs, issues, links and replies in plain language, the way the repo does it now |
| `masivo-improve` | Notes where these skills fell short, and proposes a fix here if you agree |
| `masivo-diagram` | Mermaid and D2 diagrams, checked for crossing lines |
| `masivo-markdown` | Tables, lists, alerts and READMEs that are easy to scan, without restyling existing files |

```mermaid
---
title: How a change moves through masivo-stack
config:
  layout: elk
---
flowchart LR
    learn["masivo-learn<br/>finds the repo's rules"] -->|profile| plan["masivo-plan<br/>cuts small tasks"]
    plan -->|one task| build["masivo-build<br/>writes code and tests"]
    build -->|diff| check["masivo-verify<br/>masivo-review<br/>prove it, question it"]
    check -->|proof| write["masivo-write<br/>drafts the PR for you"]
    check -.->|problems| build
```

Dotted: goes back when something is wrong. `masivo-diagram` and `masivo-markdown` are used by any step that needs them.

## Install

1. Add the skills. This uses the open [`skills`](https://github.com/vercel-labs/skills) installer, which supports Claude Code, Codex, Cursor, Gemini CLI, Copilot and many others:

   ```bash
   npx skills add masivotech/masivo-stack -g
   ```

   Or copy the folders in `skills/` to where your agent looks for skills.

2. Paste [core.md](core.md) into your agent's global instruction file, such as `~/.claude/CLAUDE.md` or `~/.codex/AGENTS.md`. It is short because it is loaded every time.

`masivo-learn` needs the [GitHub CLI](https://cli.github.com), signed in. The scripts in `masivo-build`, `masivo-write`, `masivo-markdown` and `masivo-improve` need Python 3.9 or newer. The line checker in `masivo-diagram` needs Node and Chrome, Chromium or Edge.

## Use

Ask in your own words: "learn this repo", "plan this feature", "review PR 41", "draft a reply". The agent picks the skill.

Repo profiles are kept in `~/.masivo-stack/repos/`, outside your projects, so they never end up in a PR.

## What to expect

- **No blind reviews.** If a change needs a phone, a VM or another system, the agent stops and asks you to set it up. It knows how to use [Twin](https://github.com/ovitrif/twin) for phones and [Petard](https://github.com/guzino/petard) for debugging.
- **You approve what goes public.** Skills draft PRs and comments. They do not post without your yes.
- **It is honest about AI.** It stops where a project bans AI contributions, discloses where that is required, and never denies it.
- **The repo wins.** Project rules replace the defaults here.
- **No approval is guaranteed.** A profile tells you the rules and habits of a project. In our own test it did not help predict which PRs get merged.

## How it improves

When you correct the agent, or a rule fails, `masivo-improve` keeps a short note in `~/.masivo-stack/` on your computer. A habit of one repo goes to that repo's profile, and your own taste goes to your preferences. A fault in the skills becomes an issue or PR here, but only after it was reproduced or happened twice, a scan for private details, and your yes to the exact text. Nothing is sent in the background.

It depends on the agent noticing, so it will miss some. You can also say "improve the skills" yourself. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Changing it

```bash
python tests/check.py
```

That checks structure, links, size and wording. To see whether a rule changes behaviour, run the cases in [tests/README.md](tests/README.md). Remove rules that make no difference.

Language notes so far: TypeScript and JavaScript, Python, Rust, Kotlin, Java, C# and .NET, C. To add a language, add one file in `skills/masivo-build/stacks/` with commands and traps only, and link it from the skill.

## License

[MIT](LICENSE)
