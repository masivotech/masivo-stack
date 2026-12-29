"""Tests for the comment script in masivo-build. Standard library only."""

import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "skills/masivo-build/scripts/comments.py"
spec = importlib.util.spec_from_file_location("comments", SCRIPT)
comments = importlib.util.module_from_spec(spec)
sys.modules["comments"] = comments
spec.loader.exec_module(comments)


def found(path, source):
    return [(c.kind, c.text) for c in comments.read(path, source).comments]


class Reading(unittest.TestCase):
    def test_python(self):
        source = 'def total(x):\n    """Add tax."""\n    # Tax is\n    # rounded up.\n    return x  # in cents\n'
        self.assertEqual(found("a.py", source),
                         [("doc", "Add tax."), ("line", "Tax is\nrounded up."), ("trailing", "in cents")])

    def test_markers_inside_strings_are_not_comments(self):
        self.assertEqual(found("a.py", 'x = "# no"\n'), [])
        self.assertEqual(found("a.ts", 'const u = "http://x.y"; const t = `// no`;\n'), [])
        self.assertEqual(found("a.go", "var s = `/* no */`\n"), [])
        self.assertEqual(found("a.sh", 'echo "# no" $#\n'), [])

    def test_rust_lifetimes_do_not_start_a_string(self):
        self.assertEqual(found("a.rs", "fn f<'a>(x: &'a str) {} // Real 'one'.\n"), [("trailing", "Real 'one'.")])

    def test_blank_comment_lines_keep_one_doc_together(self):
        source = "/// Opens it.\n///\n/// Fails if missing.\npub fn open() {}\n"
        self.assertEqual(found("a.rs", source), [("doc", "Opens it.\n\nFails if missing.")])

    def test_docs_on_public_items(self):
        source = "// Open opens it.\nfunc Open() {}\n\nfunc Close() {}\n\nfunc hidden() {}\n"
        self.assertEqual([documented for _, documented in comments.read("a.go", source).public], [True, False])
        source = "/** Opens it. */\nexport function open() {}\nexport const x = 1;\n"
        self.assertEqual([documented for _, documented in comments.read("a.ts", source).public], [True, False])

    def test_commonjs_exports_count_as_public(self):
        source = "/** Opens it. */\nfunction open () {}\nfunction shut () {}\nfunction own () {}\nmodule.exports = { open, shut }\n"
        self.assertEqual([documented for _, documented in comments.read("a.js", source).public], [True, False])

    def test_go_fields_have_docs_and_groups_do_not(self):
        source = "type T struct {\n\t// The limit in bytes.\n\tMax int64\n}\n\n// Interface guards\nvar (\n)\n"
        self.assertEqual([kind for kind, _ in found("a.go", source)], ["doc", "line"])

    def test_other_languages(self):
        doc = "/** Opens it. */\n"
        self.assertEqual(comments.read("A.java", doc + "public void open() {}\n").public, [(2, True)])
        self.assertEqual(comments.read("a.kt", doc + "fun open() {}\n").public, [(2, True)])
        self.assertEqual(comments.read("a.cs", "/// <summary>Opens it.</summary>\npublic void Open() {}\n").public, [(2, True)])
        self.assertEqual(found("a.c", "int x; /* Bytes. */\nchar c = '\"'; // Quote.\n"), [("trailing", "Bytes."), ("trailing", "Quote.")])

    def test_licences_and_tool_instructions_are_ignored(self):
        self.assertEqual(found("a.go", "// Copyright 2020 X\n//\n// Licensed under Y.\n\npackage a\n"), [])
        self.assertEqual(found("a.ts", "// eslint-disable-next-line no-console\nlog();\n"), [])
        self.assertEqual(found("a.py", "import x  # noqa: F401\n"), [])

    def test_windows_line_endings(self):
        self.assertEqual(found("a.ts", "// One.\r\n// Two.\r\nf();\r\n"), [("line", "One.\nTwo.")])


class Checking(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(folder.name)
        self.git("init", "-q", "-b", "main")
        for name in "abcd":
            Path(f"{name}.py").write_text("# The bank rejects an empty name.\nx = 1\n", encoding="utf-8")
        self.commit()

    def git(self, *args):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args], check=True, capture_output=True)

    def commit(self):
        self.git("add", ".")
        self.git("commit", "-qm", "x")

    def run_script(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True, encoding="utf-8")

    def check(self, source):
        Path("a.py").write_text(source, encoding="utf-8")
        return self.run_script("--diff", "main")

    def test_bad_comments_are_marked(self):
        cases = {
            "# Get the limit\nlimit = get_limit()\n": "repeats the code",
            'def clamp_width():\n    """Clamp width."""\n': "repeats the code",
            "# As requested in review, use the shorter form.\ny = 1\n": "history",
            "# y = max(y, 0);\ny = 1\n": "commented-out",
            "# ======== Helpers ========\ny = 1\n": "banner",
            "# Keep in line with core.py:88.\ny = 1\n": "names a file",
            "# Works around #1234 for now.\ny = 1\n": "issue number",
        }
        for source, reason in cases.items():
            with self.subTest(source):
                result = self.check(source)
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn(reason, result.stdout)

    def test_a_useful_comment_passes(self):
        result = self.check("# The bank rejects an empty name.\nx = 1\n# Node.js sends the port as text.\ny = int(port)\n")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_links_are_fine_where_the_repo_uses_them(self):
        Path("b.py").write_text("# See https://example.com/rule for the limit.\nx = 1\n", encoding="utf-8")
        self.commit()
        self.assertEqual(self.check("# See https://example.com/other for the reason.\nz = 3\n").returncode, 0)

    def test_removed_comments_are_listed(self):
        self.assertIn("removed or reworded: a.py:1 The bank", self.check("x = 1\n").stdout)

    def test_new_files_are_checked_without_staging_them(self):
        Path("new.py").write_text("# Get the limit\nlimit = get_limit()\n", encoding="utf-8")
        self.assertIn("new.py:1", self.run_script("--diff", "main").stdout)
        status = subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True).stdout
        self.assertEqual(status, "?? new.py\n")

    def test_works_before_the_first_commit(self):
        os.mkdir("fresh")
        os.chdir("fresh")
        self.addCleanup(os.chdir, "..")
        self.git("init", "-q", "-b", "main")
        Path("a.py").write_text("# Get the limit\nlimit = get_limit()\n", encoding="utf-8")
        result = self.run_script("--diff", "main")
        self.assertIn("repeats the code", result.stdout, result.stderr)

    def test_too_little_code_points_to_the_defaults(self):
        self.assertIn("defaults for a new project", self.run_script("new.go").stdout)

    def test_describes_a_repo(self):
        result = self.run_script("new.py")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("The bank rejects an empty name.", result.stdout)
        self.assertNotIn("in this file", result.stdout)
        self.assertIn("in this file", self.run_script("a.py").stdout)

    def test_unknown_language_and_branch_fail_clearly(self):
        self.assertIn("by eye", self.run_script("a.xyz").stderr)
        self.assertNotEqual(self.run_script("--diff", "nope").returncode, 0)


if __name__ == "__main__":
    unittest.main()
