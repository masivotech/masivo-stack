"""Tests for the Markdown script in masivo-markdown. Standard library only."""

import contextlib
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "skills/masivo-markdown/scripts/markdown.py"
sys.path.insert(0, str(SCRIPT.parent))
import markdown  # noqa: E402


def problems(text):
    return [message for _, message in markdown.check_page("x.md", markdown.parse(text))]


def table(*rows, separator="|:--|:--|"):
    return "\n".join(["| A | B |", separator, *rows, ""])


class Tables(unittest.TestCase):
    def test_a_good_table(self):
        self.assertEqual(problems(table("| `a` | one |", "| `b` | two |")), [])

    def test_faults(self):
        cases = {
            "row has 3 cells": table("| `a|b` | one |", "| c | two |"),
            "one column or one row": table("| a | one |"),
            "empty cells": table("| a | |", "| b | two |"),
            "keep it to a phrase": table("| a | " + "word " * 30 + "|", "| b | two |"),
            "scroll sideways": table("| a | `" + "x" * 120 + "` |", "| b | two |"),
            "line break inside": table("| a | one<br>two |", "| b | two |"),
            "centred text": table("| alpha | one |", "| beta | two |", separator="|:-:|:-:|"),
        }
        for reason, text in cases.items():
            with self.subTest(reason):
                self.assertTrue(any(reason in p for p in problems(text)), problems(text))

    def test_an_escaped_pipe_is_one_cell(self):
        self.assertEqual(markdown.cells(r"| `a\|b` | c |"), [r"`a\|b`", "c"])

    def test_tables_in_code_are_ignored(self):
        self.assertEqual(problems("```text\n| a | b |\n|---|---|\n| c |\n```\n"), [])

    def test_formatting(self):
        page = markdown.parse("| Name | Size |\n|:--|--:|\n| a | 10 |\n| 日本 | 5 |\n")
        self.assertEqual(markdown.format_table(page.tables[0]),
                         ["| Name | Size |", "|:-----|-----:|", "| a    |   10 |", "| 日本 |    5 |"])
        self.assertEqual(markdown.format_table(page.tables[0], False)[2], "| a | 10 |")

    def test_long_rows_are_not_padded(self):
        page = markdown.parse(table("| a | " + "x" * 110 + " |", "| b | c |"))
        self.assertEqual(markdown.format_table(page.tables[0])[3], "| b | c |")

    def test_badges_and_link_targets_have_no_width(self):
        self.assertLess(markdown.narrowest("[![Build][" + "x" * 90 + "]](https://example.com/" + "y" * 90 + ") :white_check_mark:"), 120)

    def test_a_broken_table_is_left_alone(self):
        page = markdown.parse(table("| a | b | c |"))
        self.assertEqual(markdown.format_table(page.tables[0]), page.tables[0].source)


class Pages(unittest.TestCase):
    def test_faults(self):
        cases = {
            "never closed": "```bash\nls\n",
            "jumps from level 1 to 3": "# A\n\n### B\n",
            "second top heading": "# A\n\n# B\n",
            "does not say where": "See [here](https://example.com).\n",
            "without alt text": "![](https://example.com/a.png)\n",
            "no file at": "[Guide](missing.md)\n",
            "no heading for": "# A\n\n[B](#b)\n",
            "unknown alert": "> [!DANGER]\n> x\n",
            "3 alerts": "> [!NOTE]\n> x\n\n" * 3,
            "no empty line after </summary>": "<details>\n<summary>Log</summary>\n**x**\n</details>\n",
            "used as a heading": "Text.\n\n**Setup**\n\nMore.\n",
        }
        for reason, text in cases.items():
            with self.subTest(reason):
                self.assertTrue(any(reason in p for p in problems(text)), problems(text))

    def test_code_inside_a_quote_ends(self):
        self.assertEqual(problems("# A\n\n> ```sh\n> ls\n> ```\n\n## B\n\n[B](#b)\n"), [])

    def test_good_links(self):
        self.assertEqual(problems("# Use `a-b`, now\n\n[Up](#use-a-b-now), [mail](mailto:a@example.com), `[x](y.md)`\n"), [])


class Repo(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(folder.name)
        self.git("init", "-q")
        self.write("README.md", "Title\n=====\n\n* one\n* two\n* three\n\n```\nrun\n```\n\n```\nrun\n```\n\n```\nrun\n```\n")
        self.git("add", ".")
        self.git("commit", "-q", "-m", "Start")

    def git(self, *args):
        subprocess.run(["git", "-c", "user.name=Ann", "-c", "user.email=a@example.com", *args], check=True, capture_output=True)

    def write(self, name, text, mode="w"):
        with open(name, mode, encoding="utf-8", newline="\n") as handle:
            handle.write(text)

    def run_script(self, *args):
        result = subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(result.stderr, "")
        return result.stdout

    def test_the_style_of_the_repo_wins(self):
        self.write("README.md", "\n* four\n\n```\nrun\n```\n", "a")
        self.assertIn("0 to look at again", self.run_script("--diff", "HEAD"))
        self.write("README.md", "\n- five\n", "a")
        self.assertIn("in this file is *", self.run_script("--diff", "HEAD"))
        self.write("new.md", "- one\n")
        self.assertIn("in this repo is *", self.run_script("new.md"))

    def test_one_table_in_the_file_sets_the_style(self):
        plain = "| Name  | Size |\n| ----- | ---- |\n| a     | 1    |\n| b     | 2    |\n"
        self.write("README.md", "\n" + plain, "a")
        self.git("commit", "-q", "-am", "Table")
        self.write("README.md", "\n" + plain.replace("Size", "Time"), "a")
        self.assertIn("0 to look at again", self.run_script("--diff", "HEAD"))
        self.write("README.md", "\n" + plain.replace("| ----- |", "| :---- |"), "a")
        self.assertIn("in this file is plain ---", self.run_script("--diff", "HEAD"))

    def test_old_faults_are_not_reported(self):
        self.write("README.md", "\nSee [here](https://example.com).\n", "a")
        self.git("commit", "-q", "-am", "Link")
        self.write("README.md", "\nMore text.\n", "a")
        self.assertIn("0 to look at again", self.run_script("--diff", "HEAD"))

    def test_an_edited_row_checks_its_table(self):
        self.write("t.md", table("| a | one |", "| b | two |"))
        self.git("add", ".")
        self.git("commit", "-q", "-m", "Table")
        self.write("t.md", "| c | |\n", "a")
        self.write("t.md", Path("t.md").read_text().replace("|\n\n", "|\n").replace("\n\n", "\n"))
        self.assertIn("empty cells", self.run_script("--diff", "HEAD"))

    def test_fix_changes_tables_only(self):
        self.write("t.md", "#  Odd   heading\n\n" + table("| a | one |", "| bbbb | two |") + "\ntext  \n")
        self.run_script("--fix", "t.md")
        self.assertEqual(Path("t.md").read_text(), "#  Odd   heading\n\n| A    | B   |\n|:-----|:----|\n| a    | one |\n| bbbb | two |\n\ntext  \n")

    def test_an_empty_repo_shows_the_defaults(self):
        Path("README.md").unlink()
        self.git("rm", "-q", "--cached", "README.md")
        self.assertIn("default: set with :--", self.run_script("--habits"))


if __name__ == "__main__":
    with contextlib.suppress(AttributeError):
        sys.stdout.reconfigure(encoding="utf-8")
    unittest.main()
