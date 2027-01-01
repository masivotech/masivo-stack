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
- Keep a skill's description under 200 characters and say when to use it. Some agents cut longer ones off.

## Add a language

Add one file in `skills/masivo-build/stacks/` with commands and traps only, and link it from `skills/masivo-build/SKILL.md`. There are notes for TypeScript and JavaScript, Python, Rust, Kotlin, Java, C# and .NET, and C.

## Change the README pictures

There are two: `docs/flow.d2` and `docs/review.d2`. The dark colours are in the matching `-dark.d2` file. After an edit, make both images again. For `flow`:

```bash
npx -y @d2lang/d2 docs/flow.d2 docs/flow.svg
cat docs/flow.d2 docs/flow-dark.d2 > dark.tmp.d2
npx -y @d2lang/d2 dark.tmp.d2 docs/flow-dark.svg
rm dark.tmp.d2
node skills/masivo-diagram/scripts/lines.mjs docs/flow.svg docs/flow-dark.svg
```

## Before opening the PR

```bash
python tests/check.py
python tests/test_comments.py
python tests/test_habits.py
python tests/test_markdown.py
python tests/test_replay.py
python tests/test_private.py
```

To see whether a rule changes what an agent does, run the cases in [tests/README.md](tests/README.md). For diagrams, also run the line checker described in [tests/README.md](tests/README.md).

GitHub also checks every skill against the [Agent Skills specification](https://agentskills.io/specification). To run that yourself, with [pipx](https://pipx.pypa.io):

```bash
pipx run --spec skills-ref==0.1.1 agentskills validate skills/masivo-write
```

Add a line for users under `Unreleased` in [CHANGELOG.md](CHANGELOG.md) if the change affects them.

Maintainers decide what gets merged. Nothing is merged automatically.

## Release

For maintainers. Versions follow [Semantic Versioning](https://semver.org): a new skill or behaviour raises the middle number, a fix or wording the last one.

1. In `CHANGELOG.md`, give the `Unreleased` section the version and the date, and add an empty `Unreleased` above it.
2. Commit it, and wait for the checks to pass on `main`.
3. Tag that commit `v<version>`, and make a GitHub release with that section as its text.
