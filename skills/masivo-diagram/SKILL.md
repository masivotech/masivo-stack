---
name: masivo-diagram
description: Draw a readable diagram of a system, flow, sequence, state or data model in Mermaid. Use when asked for a diagram, or when a PR, plan or doc has a flow that is hard to follow in words.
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

## 2. Make it readable

- **Title** that says the subject and the kind of view.
- **At most about 12 boxes** or 6 participants. Need more? Split it.
- **Boxes**: name first, then what it does, then the technology if it matters.
- **Arrows**: one direction, always labelled with a specific verb: "sends order", not "uses". Add the protocol between separate services.
- **Direction**: `LR` for flows, `TD` for hierarchy. Keep the main path straight and failures off to the side. More than about 5 boxes in one row shrinks the text on GitHub, so split it or turn it.
- **Shapes**: rectangle for a service, cylinder for storage, rounded for a person, diamond for a decision.
- **Colour**: at most two, each with one meaning explained below the diagram. The meaning must survive without colour, and set the text colour so it reads in light and dark mode.
- **Groups** only for a real boundary, such as a network, team or deployment.
- Explain any abbreviation or line style in one line under the diagram.

Avoid Mermaid's own C4 diagrams. They are experimental and lay out badly.

## 3. Check it

Render it: preview it on GitHub, at mermaid.live if the content is public, or locally with `npx -y @mermaid-js/mermaid-cli -i in.md -o out.svg` (needs Chrome; set a time limit, it can hang). Then look at the picture:

- Can someone new say what it shows without help?
- Any crossed lines, cut-off text or unlabelled arrows?
- Would removing a box lose anything?

Quote labels that contain brackets, slashes or punctuation; unquoted ones are the usual cause of a broken diagram. Do not use `end` in lower case as a box name.

Keep the source next to what it describes, in the Markdown itself. Update it in the same PR as the code.

See [examples.md](examples.md) for patterns to start from.
