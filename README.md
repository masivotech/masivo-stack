# masivo-stack

Engineering rules and skills for coding agents: learn the repo, make small changes, prove they work, write like a person.

The skills work in any repo and any language. The repo's own rules always win; the defaults here only fill the gaps.

## How it works

### Your own change

Each step hands its result to the next. Problems found in review go back to the build step.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/flow-dark.svg">
  <img alt="A change moves from learn to plan, build, verify, review and write, then to GitHub after your yes. Review sends problems back to build. Diagram, markdown and improve are used at any step." src="docs/flow.svg">
</picture>

### Someone else's PR

The agent runs the change instead of writing it, and nothing is posted without your yes. The amber steps are yours.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/review-dark.svg">
  <img alt="Their PR goes through learn, review and verify, which runs the old and new version. If it cannot run, you add the setup. Review then proves each finding, write drafts the comments, and the review is posted on GitHub after you approve the text. New commits start another round." src="docs/review.svg">
</picture>

## Install

Paste this into your coding agent, now and whenever you want to update:

```text
Install or update https://github.com/masivotech/masivo-stack for me. Follow its INSTALL.md.
```

To do it by hand, follow [INSTALL.md](INSTALL.md) yourself.

You need:

- **Node**: for the installer and the diagram checker, which also needs Chrome, Chromium or Edge
- **Python 3.9 or newer**: for the scripts that measure a repo's habits
- **[GitHub CLI](https://cli.github.com), signed in**: to read a project's PRs and issues

## Use

Ask in your own words. The agent picks the skill.

| Skill | Ask, for example | What you get |
|:--|:--|:--|
| `masivo-learn` | "Learn this repo" | A short profile of its rules, commands and AI policy |
| `masivo-plan` | "Plan this feature" | Small PRs, each with its own live check |
| `masivo-build` | "Build the first task" | Code and comments that fit the repo |
| `masivo-verify` | "Prove it works" | A real run before and after, with screenshots |
| `masivo-review` | "Review PR 41" | Findings from running the change, not only reading it |
| `masivo-write` | "Prepare this for a PR" | Commit, PR, issue or reply the way the repo writes them |
| `masivo-diagram` | "Draw the login flow" | A Mermaid or D2 diagram, checked for crossing lines |
| `masivo-markdown` | "Write a README" | Docs and tables that are easy to scan |
| `masivo-improve` | "Improve the skills" | A private note, or a fix proposed here if you agree |

## What to expect

- **No blind reviews.** If a change needs a phone, a VM or another system, the agent stops and asks you to set it up. It knows [Twin](https://github.com/ovitrif/twin) for phones and [Petard](https://github.com/guzino/petard) for debugging.
- **You approve what goes public.** Skills draft commits, PRs and comments. They do not post without your yes. To run a review bot, you can allow one kind of post in one repo ahead of time. Merging stays with you.
- **Honest about AI.** The agent stops where a project bans AI contributions, says so where that is required, and never denies it.
- **Notes stay with you.** Repo profiles, preferences and lessons are kept in `~/.masivo-stack/` on your computer, never in a PR. Nothing is sent in the background.
- **No promise of approval.** A profile tells you a project's rules and habits. In our own test it did not help predict which PRs get merged.

## Help

See what changed in [CHANGELOG.md](CHANGELOG.md).

Something went wrong or is missing: [open an issue](https://github.com/masivotech/masivo-stack/issues). To change a rule or add a language, read [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE), Masivo Technology
