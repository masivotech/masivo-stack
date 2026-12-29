"""Tests for the privacy scan in masivo-improve. Standard library only."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "skills/masivo-improve/scripts/private.py"


class Scan(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        self.repo = Path(folder.name) / "falcon-billing"
        self.repo.mkdir()
        os.chdir(self.repo)
        self.git("init", "-q")
        self.git("config", "user.name", "Dana Okoro")
        self.git("config", "user.email", "dokoro77@corp.example.com")
        self.git("remote", "add", "origin", "git@github.com:acme-labs/invoice-engine.git")

    def git(self, *args):
        subprocess.run(["git", *args], check=True, capture_output=True)

    def scan(self, text, *args):
        Path("draft.md").write_text(text, encoding="utf-8")
        return subprocess.run([sys.executable, str(SCRIPT), "draft.md", *args], capture_output=True, text=True, encoding="utf-8")

    def test_private_details_are_found(self):
        cases = {
            "Mail dana@corp.io about it": "email address",
            "It failed in /home/dana/work/x.py": "path on a computer",
            r"It failed in C:\Users\dana\x.py": "path on a computer",
            "It failed in ~/work/x.py": "path on a computer",
            "Used ghp_" + "a1B2" * 9: "secret",
            "password = hunter2hunter2": "secret",
            "The key was " + "9f8e7d6c" * 5: "long random value",
            "The server is 10.2.3.4": "IP address",
            "See https://github.com/acme/thing/pull/3": "link",
            "See https://github.com/masivotech/masivo-stack-private": "link",
            "As @someone said": "mention",
            "Dana wanted fewer comments": "your name",
            "Written by dokoro77": "your email name",
            "In the acme-labs style": "the owner of the repo",
            "While fixing invoice-engine": "the repo you are in",
            "While fixing falcon-billing": "the folder you are in",
        }
        for text, reason in cases.items():
            with self.subTest(text):
                result = self.scan(text)
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn(reason, result.stdout)

    def test_secrets_are_not_repeated(self):
        secret = "ghp_" + "a1B2" * 9
        shown = self.scan(secret).stdout
        self.assertIn("secret", shown)
        self.assertNotIn(secret[:6], shown)

    def test_extra_words(self):
        self.assertEqual(self.scan("Built for Initech").returncode, 0)
        self.assertEqual(self.scan("Built for initech", "--word", "Initech").returncode, 1)

    def test_a_clean_report_passes(self):
        text = (
            "### What happened\nThe agent wrote `python x.py`, but only `python3` exists there.\n"
            "### Which rule\n`skills/masivo-build/comments.md`, section 1, and ~/.masivo-stack/lessons.md\n"
            "See https://github.com/masivotech/masivo-stack/issues/3 and https://example.com/a.\n"
            "```python\n@dataclass\nclass Order: ...\n```\nInstall `@types/node`. Mail a@example.com. Version 1.2.3.\n"
        )
        result = self.scan(text)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_missing_file_fails_clearly(self):
        result = subprocess.run([sys.executable, str(SCRIPT), "none.md"], capture_output=True, text=True)
        self.assertIn("Cannot read none.md", result.stderr)
        self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
