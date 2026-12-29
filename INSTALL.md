# Install or update masivo-stack

The same steps work for a person and for an agent, the first time and for updates.

1. Add the skills with the open [`skills`](https://github.com/vercel-labs/skills) installer:

   ```bash
   npx -y skills add masivotech/masivo-stack -g
   ```

2. Put the exact text of [core.md](https://raw.githubusercontent.com/masivotech/masivo-stack/main/core.md) in the agent's global instruction file, such as `~/.claude/CLAUDE.md` or `~/.codex/AGENTS.md`. These short rules are always on and tell the agent when to use each skill.

3. Start a new session.

## For agents

- Install without questions, with your own name in place of `codex`, such as `claude-code` or `cursor`:

  ```bash
  npx -y skills add masivotech/masivo-stack -g --skill '*' -y -a codex
  ```

- Download `core.md` with curl or similar. A page reader may shorten it.
- Save a dated copy of the instruction file before changing it. Touch only the masivo-stack part:
  - **Not there yet**: add it at the end, and create the file if needed.
  - **Between masivo-stack markers**: replace that part, markers included.
  - **Older rules without markers**: compare the headings with `core.md` and replace only those sections. The user's own text can sit right below them. If you cannot tell which is which, ask.
- Your tool has no such file: give the user the text and say where to paste it.
- Run `node`, `python3` (or `python`, `py`; 3.9 or newer) and `gh auth status`, and say what is missing. Ask before installing anything else.
- At the end, show what changed, where the copy is, and any warning from the installer.

## Security ratings

The installer shows [ratings](https://www.skills.sh/masivotech/masivo-stack) made by other companies. Most warnings are there because the skills read public issues and PRs. `masivo-improve` is rated higher because it scans your drafts for secrets before anything is sent. It never prints them.
