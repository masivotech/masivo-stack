---
name: masivo-build
description: Write or change production code, comments and docstrings so they fit the repo and stay simple. Use when implementing a feature, fixing a bug, refactoring, or adding or cleaning up comments in any language.
license: MIT
compatibility: The comment script needs Python 3.9+ and git
---

# Build

## 1. Read first

- The repo profile, if there is one.
- The code being changed, its callers and its tests.
- The nearest code that does something similar. Its naming, error handling, structure and test style are the default.
- Search for an existing helper before writing one.

For a language you have notes on, read the matching file: [TypeScript](stacks/typescript.md), [Python](stacks/python.md), [Rust](stacks/rust.md), [Kotlin](stacks/kotlin.md), [Java](stacks/java.md), [C# and .NET](stacks/csharp.md), [C](stacks/c.md). For any other, take the commands from CI and the style from the code.

## 2. Bugs: reproduce, then find the cause

Make the bug happen and save that as a failing test. Follow the bad value back to where it first goes wrong, and fix it there. Search for other callers or copies with the same fault. Fix nearby ones with the same cause and say what else now behaves differently. Report the rest.

Cannot reproduce it? Say so, and say what would be needed. Do not ship a guess as a fix.

## 3. Choose the design

Start with the plainest code that handles the known cases. Reach for more structure only when a problem listed in [design.md](design.md) is present in this change. Read that file when adding a type, an interface, a module, or a pattern.

Ask before adding a dependency, changing a public interface, or changing stored data.

## 4. Write it

- **Small diff.** Every changed line serves the task. No drive-by formatting or renames.
- **Names say what it is** in the words the codebase already uses.
- **Validate at the edges**: input, network, files, database. Trust it inside.
- **Errors**: say what failed and with which value, never including secrets. Catch only what you can handle. Keep the original cause.
- **State**: keep it in as few places as possible. Make invalid combinations impossible where the language allows it.
- **Resources**: whatever is opened gets closed on the error path too. Every network call has a timeout. Retry only what is safe to repeat.
- **Security**: never build queries, shell commands, paths or HTML by joining untrusted text. Check permission where the data is accessed.
- **Speed**: watch for queries in loops, unbounded reads and unbounded growth. Optimise anything else only after measuring.

## 5. Comments

Before writing the first comment or doc, follow [comments.md](comments.md):

- **Existing repo**: run its script to see when, where and how this team comments, then match it. This comes before your own taste and the defaults.
- **New project**: few comments, each for a reason the code cannot show: a constraint, a surprising choice, a trap.

```python
# The API counts from 1 and returns page 1 again for page 0.
page = max(page, 1)
```

- **Before finishing**: run it again with `--diff` and reread every comment you added, changed or removed.

## 6. Tests

- Test behaviour through the same entry point callers use, so a refactor does not break the test.
- A bug fix has a test that fails without the fix. Run it both ways. If the bug comes and goes, make the test force the bad moment: fake the clock, the delay or the random value.
- Cover the normal case, the edges that matter, and one failure.
- Fake only what is slow, random or outside your control.

## 7. Finish

Read the whole diff as a reviewer would. Remove debug output, dead code and anything unrelated. Then run `masivo-verify`.
