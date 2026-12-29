"""Tests for the git habits script in masivo-write. No network. Standard library only."""

import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "skills/masivo-write/scripts/habits.py"
sys.path.insert(0, str(SCRIPT.parent))
import habits  # noqa: E402
from habits import Text  # noqa: E402


def commits(*titles, body="", **more):
    return [Text(t, body, "2026-01-01", "ann", raw={"parents": 1}, **more) for t in titles]


def pull(title, headline, parents=1, body=""):
    return Text(title, body, "2026-01-01", "ann", raw={"mergeCommit": {"messageHeadline": headline, "parents": {"totalCount": parents}}})


def check(data, kind, draft):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        code = habits.check({"repo": {}, "commits": [], "pulls": [], "issues": [], **data}, kind, draft)
    return code, out.getvalue()


class Reading(unittest.TestCase):
    def test_title_forms(self):
        cases = {
            "fix: stop the loop": "type: text", "feat(api)!: drop v1": "type(scope): text", "net/http: close body": "area: text",
            "[docs] Fix a link": "[tag] text", "PAY-12 Add refunds": "KEY-123 text", ":bug: Fix it": "emoji first",
            "Reject empty names": "plain", "UTF-8 names work": "plain", "Use std::move in the pool": "plain",
        }
        for title, expected in cases.items():
            with self.subTest(title):
                self.assertEqual(habits.form(title), expected)

    def test_words_after_the_prefix(self):
        self.assertEqual(habits.bare("fix(api): Stop it (#12)"), "Stop it")

    def test_verbs(self):
        found = [habits.verb(t) for t in ("Add x", "fix: added x", "Adds x", "Pass x", "Address x", "Embed x")]
        self.assertEqual(found, ["plain", "added", "adds", "plain", "plain", "plain"])

    def test_closing_words(self):
        for text in ("Fixes #1", "closes: #1", "Resolves https://github.com/a/b/issues/1", "fix a/b#1"):
            self.assertTrue(habits.CLOSING.search(text), text)
        for text in ("Fixes the bug in #1", "See #1", "prefixes #1"):
            self.assertFalse(habits.CLOSING.search(text), text)

    def test_how_a_pr_landed(self):
        self.assertEqual(habits.landing(pull("Fix x", "Merge pull request #1", 2)), "merge commit")
        self.assertEqual(habits.landing(pull("Fix x", "Fix x (#1)")), "squash")
        self.assertEqual(habits.landing(pull("Fix x", "fix: another title (#1)")), "squash")

    def test_who_counts(self):
        ai = Text("AI one", "Co-Authored-By: Claude <noreply@anthropic.com>", "2026-01-01", "ann", raw={"parents": 1})
        bot = Text("Bump x", "", "2026-01-01", "dependabot", True, {"parents": 1})
        merge = Text("Merge pull request #1", "", "2026-01-01", "ann", raw={"parents": 2})
        rejected = Text("Spam", "", "2026-01-01", "eve", raw={"stateReason": "NOT_PLANNED"})
        own = commits(*["Fix x"] * 10)
        self.assertEqual(habits.people(own + [ai, bot, merge, rejected] + commits("[Backport 5.x] Fix x")), own)
        self.assertEqual(len(habits.people(own[:2] + [ai])), 3)

    def test_rule_files(self):
        paths = ["CONTRIBUTING.md", ".github/ISSUE_TEMPLATE/bug.yml", "commitlint.config.js", "SECURITY.md", "DCO", ".github/commit-convention.md", "AI_POLICY.md", "src/dcore_regs.h", "src/security.go", "vendor/x/SECURITY.md", "docs/translations/it/contributing.rst"]
        self.assertEqual(sorted(habits.rule_files(paths)), sorted(paths[:7]))


class Changes(unittest.TestCase):
    def test_a_new_format_is_reported(self):
        found = habits.changes(commits(*["fix: stop it"] * 20), commits(*["Stop it"] * 20))
        self.assertIn('title form "type: text": 0% before, 100% now', found)

    def test_steady_habits_and_small_samples_are_quiet(self):
        self.assertEqual(habits.changes(commits(*["fix: a"] * 20), commits(*["fix: b"] * 20)), [])
        self.assertEqual(habits.changes(commits("fix: a"), commits("Stop it")), [])


class Drafts(unittest.TestCase):
    typed = {"commits": commits(*["fix: stop the loop", "feat: add names"] * 10)}

    def test_a_draft_that_fits(self):
        self.assertEqual(check(self.typed, "commit", "fix: reject empty names")[0], 0)

    def test_drafts_that_do_not_fit(self):
        cases = {
            "Reject empty names": "title form", "perf: speed up names": 'type "perf"', "fix: Reject empty names": "capital",
            "fix: reject names.": "period", "fix: " + "reject names " * 8: "characters", "fix: reject names\n\nLong reason.": "has a body",
        }
        for draft, reason in cases.items():
            with self.subTest(draft):
                code, out = check(self.typed, "commit", draft)
                self.assertEqual(code, 1)
                self.assertIn(reason, out)

    def test_sign_off(self):
        signed = {"commits": commits(*["Fix it"] * 10, body="Signed-off-by: Ann <a@example.com>")}
        self.assertIn("Signed-off-by", check(signed, "commit", "Fix that")[1])
        self.assertEqual(check(signed, "commit", "Fix that\n\nSigned-off-by: Bo <b@example.com>")[0], 0)

    def test_template_and_number(self):
        data = {"pulls": commits(*["Fix it"] * 10, body="## Why\nBecause.\n## Tests\nRan them."),
                "repo": {"pullRequestTemplates": [{"filename": "x", "body": "<!-- ## Hint -->\n## Why\n## Tests\n## Mostly ignored\n"}]}}
        code, out = check(data, "pr", "Fix that (#12)\n\n## Why\nBecause.")
        self.assertIn("template sections missing: tests\n", out)
        self.assertIn("GitHub adds the PR number", out)

    def test_too_little_to_compare(self):
        self.assertEqual(check({"commits": commits("Fix it")}, "commit", "anything")[0], 0)
        self.assertEqual(check({"commits": commits("Fix it")}, "commit", "Fix that.")[0], 1)

    def test_a_pr_where_only_commits_land(self):
        self.assertIn("title form", check(self.typed, "pr", "Reject empty names")[1])

    def test_a_link_is_not_a_body(self):
        data = {"pulls": commits(*["Fix it"] * 10, body="It broke on empty names.")}
        self.assertIn("no body", check(data, "pr", "Fix that\n\nFixes #12.")[1])
        self.assertEqual(check(data, "pr", "Fix that\n\nIt broke.\n\nFixes #12.")[0], 0)


class Local(unittest.TestCase):
    def test_a_repo_without_github(self):
        with tempfile.TemporaryDirectory() as folder:
            def git(*args):
                subprocess.run(["git", "-c", "user.name=Ann", "-c", "user.email=a@example.com", *args], cwd=folder, check=True, capture_output=True)
            git("init", "-q")
            for name in ("one", "two"):
                os.makedirs(f"{folder}/{name}", exist_ok=True)
                Path(folder, name, "a.txt").write_text(name)
                git("add", ".")
                git("commit", "-q", "-m", f"Add {name}")
            def run(*args):
                return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=folder, capture_output=True, text=True, encoding="utf-8")
            self.assertIn("Add two", run().stdout)
            self.assertNotIn("Add two", run("--path", "one").stdout)


if __name__ == "__main__":
    unittest.main()
