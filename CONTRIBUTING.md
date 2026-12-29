# Contributing

Reports and fixes from real use are welcome, from people and from agents. Say when an agent helped write one. A person must have read it and approved sending it.

## Report a problem

Open an issue that says what happened, which rule led there, how to make it happen again, and what would have helped. Leave out private code, names and links.

## Change a rule

- One rule per PR.
- It must come from a failure that was reproduced, or that happened in at least two separate tasks.
- Show the same case with the old text and with the new. A single good run is a hint, not proof; say how many you did.
- Say who the change could be wrong for.
- Taste, and habits of one repo, stay out. They belong in the local preferences or the repo profile.
- Shorten or replace before adding. Rules that no longer help should go.

## Before opening the PR

```bash
python tests/check.py
python tests/test_comments.py
python tests/test_habits.py
python tests/test_markdown.py
python tests/test_private.py
```

For diagrams, also run the line checker described in [tests/README.md](tests/README.md).

Maintainers decide what gets merged. Nothing is merged automatically.
