---
name: masivo-diagram
description: Draw a readable diagram of a system, flow, sequence, state or data model, with no crossing lines, in Mermaid or D2. Use when asked for a diagram, or when a PR, plan or doc has a flow that is hard to follow in words.
license: MIT
compatibility: The line checker needs Node 18+ and Chrome, Chromium or Edge. D2 images need npx and internet access
---

# Diagram

Draw one only if it answers a question faster than two sentences would. Read the code first: every box and arrow must exist in it, or be marked as planned.

## 1. One question, one diagram

Write down the question it answers. That picks the type:

| Question | Type |
|---|---|
| What are the parts and who talks to whom? | `flowchart` |
| In what order do things happen between parts? | `sequenceDiagram` |
| What are the steps and decisions? | `flowchart` |
| What states can it be in, and what moves it? | `stateDiagram-v2` |
| How is the data related? | `erDiagram` |
| What changed? | Before and after, same layout |

Do not mix levels: people and systems, the apps and databases inside one system, or the modules inside one app.

## 2. What goes in it

- **Title** that says the subject and the kind of view.
- **At most about 8 boxes** or 6 participants. Need more? Split it by question.
- **Boxes**: name first, then what it does, then the technology if it matters.
- **Arrows**: one direction, always labelled with a specific verb: "sends order", not "uses". Add the protocol between separate services.
- **Groups** only for a real boundary, such as a network, team or deployment.

## 3. Lines

- **No line crosses another**, shares its path, or runs behind a box or label.
- **Horizontal and vertical lines only**, with as few bends as possible.
- **One main direction**: `LR` for flows, `TD` for hierarchy or with 5 or more boxes in a row, which makes the text too small. The main path runs straight; failures go to the side.
- **At most about 3 arrows out of one box.** More usually means two diagrams, except in an overview.
- **No long arrow back to the start.** Repeat the box at the end and give both the same name.
- **Several arrows into one end point** pile up. In a state diagram, leave out the end dot and say below which states are final.

A crossing that will not go away: list the boxes in the order they should appear, turn the diagram, then split it. Never delete a real connection to get a clean picture; move it to another diagram or say below what is left out.

## 4. Shapes and colours

One look, one meaning, the same in every diagram of a repo:

| Meaning | Shape | Colour |
|---|---|---|
| Ours | Rectangle | Blue outline |
| Storage | Cylinder | Grey |
| Queue | Bars at the sides in Mermaid, double border in D2 | Grey |
| Outside our control | Dashed outline | White |
| Person | Rounded ends in Mermaid | White, dashed |
| Decision | Diamond | Same as ours |

Use one extra colour at most, such as green for "added by this change", and explain it below. Set the text colour too, so it reads in dark mode. Copy the styles from [examples.md](examples.md).

## 5. Mermaid first, D2 for the big ones

**Mermaid** is the default. GitHub draws it and the source stays in the Markdown. Put `layout: elk` in its config for right-angled lines. Avoid its own C4 diagrams: they are experimental and lay out badly.

**D2** is for a large picture that would lose its meaning if split, usually an overview with groups, after Mermaid has failed the check below. Set `layout-engine: tala` in the file and run:

```bash
npx -y @d2lang/d2 system.d2 system.svg
```

**Place the boxes yourself** with `top` and `left`, and let TALA route the lines. Otherwise a small edit can redraw everything. Use a grid: one row per group, connected boxes in the same column, under 1400 wide. Make a busy box wide enough to span the columns it connects to. When a line takes a detour or crosses, move a box, not the line.

Commit both files side by side and link the image with a text description. Make the image again in the same PR whenever the source changes. Start from [examples/shop.d2](examples/shop.d2).

## 6. Prove it is clean

Run the checker in this skill's folder. It needs Node and Chrome, Chromium or Edge:

```bash
node scripts/lines.mjs README.md system.svg --png check.png
```

It draws each diagram at GitHub's width and fails on crossings, shared, slanted or curved lines, lines through boxes or labels, labels on boxes, and text under 9 pixels. Fix and repeat until it says `ok`. Do not commit `check.png`. Sequence diagrams are drawn but not measured.

Then **open the picture and look**. The checker misses crowded arrowheads, long detours and labels closer to the wrong line. Could someone new say what it shows?

If the checker cannot run, preview it on GitHub, or at mermaid.live if the content is public, and say the lines were checked by eye only.

Quote Mermaid labels that contain brackets, slashes or punctuation; unquoted ones are the usual cause of a broken diagram. Do not use `end` in lower case as a box name.
