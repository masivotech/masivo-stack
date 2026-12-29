# Comments and docs in code

Decide how to comment before writing the first one. An existing repo decides it for you. Only a new project uses the defaults.

## 1. Existing repo: measure, then match

Name the file you are about to change or create, from the top folder of the repo:

```bash
PY=python3; $PY -c "" 2>/dev/null || PY=python   # on Windows, python3 may only open the store
$PY <this skill's folder>/scripts/comments.py src/orders.py
```

It compares nearby files, recent commits and the whole repo, and shows real examples to copy, starting with the file itself. If they disagree, follow in this order:

1. Written rules: contributing guide, agent files, and linter settings for docs or comments
2. The file you are in, then files nearby
3. Recent commits
4. The whole repo

One exception: when the items right beside yours all word their docs another way than the written rule, match them and say so.

If nearby files are old or mixed, trust recent commits. Also open the one or two files whose job is most like yours; they are often the best model.

Settle these before you write:

| Question | Look at |
|---|---|
| **When** | How often, and for what: reasons, traps, steps, every public item? |
| **Where** | Above the line, at the end of it, in the doc, at the top of the file? |
| **Shape** | One line or several, doc sections, markers such as `TODO(name):` |
| **Wording** | Capital, period, "Return" or "Returns", "we" or none, how formal |
| **Links** | Are issue numbers and links normal here? |

- Match the form, not the faults. If every public function has a doc, write one. If nearby comments repeat the code, do not add another.
- The numbers show habits. Never add a comment to reach one, and never drop a needed warning to stay under it.
- Tests often have their own style. Name a test file to see it.
- Leave existing comments alone unless your change makes them wrong. Then fix them in the same change. Do not restyle them.

The script cannot run, or does not know the language? Read the three nearest files and the last few merged changes, and answer the same questions.

## 2. New project: the defaults

Use these when there are fewer than three files to learn from, or for any question the repo leaves open.

**Most functions need no comment.** First try a better name, a smaller function or a clearer type. Then write one only if a careful reader would still get something wrong or have to go and find out.

Worth writing:

| What | Example |
|---|---|
| A reason | `# Charge first: the bank rejects a refund for an unsaved order.` |
| A trap | `# The API counts from 1 and returns page 1 again for page 0.` |
| A limit from outside | `# Windows rejects paths longer than 260 characters.` |
| A choice that looks wrong | `# Linear search on purpose: the list never exceeds ten items.` |
| Hard code explained | What a regular expression or formula matches, in words |

Docs on public items: one sentence on what it is for. Add only what the signature does not show: units, limits, errors, side effects, who closes it. If the name and types already say everything, write none.

```python
def reserve(order_id: str, minutes: int = 15) -> Reservation:
    """Hold stock for an order until it is paid or the time runs out.

    Raises OutOfStock if any item is missing; nothing is held in that case.
    """
```

Form:

- A full sentence with a capital and a period, in the present tense, on the line above.
- One or two lines, or three when there are two reasons. Longer means the code or a design note should carry it.
- Docs start the way the language does: Python "Return the total.", Go "Total returns ...", Rust, Java, Kotlin, C# and TypeScript "Returns the total."
- `TODO:` only with what is missing and when it can be removed.

Leave out: what the next line does, banners and step numbers, commented-out code, author names and dates, what the code used to be, who asked for it, file names, issue numbers. Link a source only when a reader would otherwise get something wrong, such as a workaround that can go once a bug is fixed.

On a new project, offer to save these choices in its agent or contributing file, so the next person follows them too.

## 3. Check before finishing

```bash
python3 <this skill's folder>/scripts/comments.py --diff <base branch>
```

It also works before the first commit and includes files not yet added to git. It lists every comment you added, changed or removed next to the local habits, and marks the ones to look at again. A mark is a question, not a verdict. Then read each one and ask:

- Would the code be harder to use or easier to break without it?
- Is it true for the code as it is now?
- Does it read like the comments around it?

Delete any that fail.
