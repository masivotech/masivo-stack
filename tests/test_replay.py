"""Tests for replay.py, without running an agent. Standard library only."""

import argparse
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import agent
import replay

STACK = Path(__file__).resolve().parent.parent


class Replay(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.temp = Path(temp.name).resolve()
        # The normal cleanup cannot remove paths this long on Windows.
        self.addCleanup(shutil.rmtree, replay.long_path(self.temp / "claude"), ignore_errors=True)
        self.repo = self.temp / "shop"
        self.repo.mkdir()
        self.git("init", "-q", "-b", "main")
        self.git("remote", "add", "origin", "https://example.invalid/shop.git")
        self.old = self.commit("2026-05-01T10:00:00Z", "price = 1\n")
        self.events = []

    def git(self, *args, **env):
        run = subprocess.run(["git", "-c", "user.name=dev", "-c", "user.email=dev@example.com", *args], cwd=self.repo,
                             env={**os.environ, **env}, check=True, capture_output=True, text=True)
        return run.stdout.strip()

    def commit(self, time, text, name="shop.py"):
        (self.repo / name).write_text(text, encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "Change", GIT_COMMITTER_DATE=time, GIT_AUTHOR_DATE=time)
        return self.git("rev-parse", "HEAD")

    def event(self, time, content, kind="user", **more):
        self.events.append({
            "type": kind, "uuid": f"{len(self.events):08d}-0000", "timestamp": time, "cwd": str(self.repo),
            "gitBranch": "main", "entrypoint": "cli", "message": {"content": content}, **more})

    def requests(self, folder="project"):
        sessions = replay.long_path(self.temp / "claude/projects" / folder)
        sessions.mkdir(parents=True, exist_ok=True)
        lines = "\n".join(json.dumps(event) for event in self.events)
        (sessions / "one.jsonl").write_text(f"{lines}\n{{\"half a li", encoding="utf-8")
        with mock.patch.dict(os.environ, CLAUDE_CONFIG_DIR=str(self.temp / "claude")):
            return replay.all_requests()

    def copy(self, request, commit, skills=None):
        folder = self.temp / "copy"
        replay.make_copy(request, commit, folder, skills)
        return folder

    def test_lists_only_what_the_user_typed(self):
        day = "2026-05-01T11:00:0"
        self.event(day + "0Z", "<system-reminder>A note</system-reminder>\nFix the price", origin={"kind": "human"})
        self.event(day + "1Z", "A task ended", origin={"kind": "task-notification"})
        self.event(day + "2Z", "A skill's text", isMeta=True)
        self.event(day + "3Z", "A subagent's task", isSidechain=True)
        self.event(day + "4Z", "The story so far", isCompactSummary=True)
        self.event(day + "5Z", "A script's prompt", entrypoint="sdk-cli")
        self.event(day + "6Z", "<command-name>/clear</command-name>")
        self.event(day + "7Z", [{"type": "tool_result", "content": "ok"}])
        self.event(day + "7Z", "<side-sessions-event>A session ended</side-sessions-event>")
        self.event(day + "7Z", '<wake reason="mention">Look</wake>', origin={"kind": "human"})
        page = "<artifact-view-context>A page</artifact-view-context>"
        self.event(day + "8Z", [{"type": "image"}, {"type": "text", "text": f"{page}\nLike this"}])
        found = self.requests()
        self.assertEqual([request["text"] for request in found], ["Like this", "Fix the price"])
        self.assertEqual(found[0]["pictures"], 1)

    def test_reads_sessions_with_long_paths_and_skips_repeats(self):
        self.event("2026-05-01T11:00:00Z", "Fix the price")
        self.requests("a" * 200)
        self.assertEqual(len(self.requests("b" * 240)), 1)

    def test_copy_has_that_moment_and_nothing_later(self):
        self.git("checkout", "-qb", "fix")
        self.event("2026-05-01T11:00:00Z", "Fix the price", gitBranch="fix")
        later = self.commit("2026-05-02T10:00:00Z", "price = 2\n")
        request = self.requests()[0]
        self.assertEqual(replay.commit_at(request), self.old)
        folder = self.copy(request, self.old)
        self.assertEqual((folder / "shop.py").read_text(encoding="utf-8"), "price = 1\n")
        self.assertEqual(replay.git(folder, "branch", "--show-current"), "fix")
        self.assertEqual(replay.git(folder, "rev-parse", "main"), self.old)
        self.assertEqual(replay.git(folder, "cat-file", "-t", later), "")
        self.assertEqual(replay.git(folder, "remote"), "")
        for file in (folder / ".git").rglob("*"):
            if file.is_file():
                self.assertNotIn(self.repo.as_posix().encode(), file.read_bytes().replace(b"\\", b"/"), file)

    def test_unknown_moment_has_no_commit(self):
        self.event("2020-01-01T11:00:00Z", "Too old")
        request = self.requests()[0]
        self.assertEqual(replay.commit_at(request), "")
        self.assertEqual(replay.commit_at({**request, "folder": str(self.temp / "gone")}), "")

    def test_says_what_is_missing(self):
        edit = [{"type": "tool_use", "name": "Edit", "input": {"file_path": "shop.py"}}]
        self.event("2026-05-01T09:00:00Z", "First")
        self.event("2026-05-01T09:30:00Z", edit, kind="assistant")
        self.event("2026-05-01T11:00:00Z", "Second")
        self.event("2026-05-01T11:30:00Z", edit, kind="assistant")
        self.event("2026-05-01T12:00:00Z", "Third")
        third, second, _ = self.requests()
        self.assertEqual(replay.missing(second, self.old), [])
        self.assertIn("1 file", replay.missing(third, self.old)[0])

    def test_skills_join_the_projects_own_rules(self):
        commit = self.commit("2026-05-01T10:30:00Z", "Use tabs.\n", "CLAUDE.md")
        self.event("2026-05-01T11:00:00Z", "Fix the price")
        folder = self.copy(self.requests()[0], commit, STACK)
        rules = (folder / "CLAUDE.md").read_text(encoding="utf-8")
        self.assertIn("Use tabs.", rules)
        self.assertIn("masivo-stack:start", rules)
        self.assertTrue((folder / ".claude/skills/masivo-build/SKILL.md").is_file())
        self.assertEqual(replay.git(folder, "status", "--short"), "")

    def test_refuses_a_project_that_holds_the_rules(self):
        commit = self.commit("2026-05-01T10:30:00Z", "<!-- masivo-stack:start -->\n", "CLAUDE.md")
        self.event("2026-05-01T11:00:00Z", "Fix the price")
        with self.assertRaises(SystemExit):
            self.copy(self.requests()[0], commit)

    def run_replay(self, talk=0, request=None):
        """Runs one replay with an agent that writes two files, and returns what it was given."""
        given = {}

        def fake(folder, prompt, model, *options):
            given.update(folder=folder, prompt=prompt, options=" ".join(options))
            (folder / "shop.py").write_text("price = 3\n", encoding="utf-8")
            (folder / "new.py").write_text("tax = 1\n", encoding="utf-8")
            return [], "Done."

        args = argparse.Namespace(talk=talk, model="m", out=self.temp)
        with mock.patch.object(agent, "ask", fake):
            replay.replay(("new", STACK, 1, request or self.requests()[0], self.old, args))
        return given, next(self.temp.glob("*-new-1.md")).read_text(encoding="utf-8")

    def test_runs_without_commands(self):
        self.event("2026-05-01T11:00:00Z", f"Fix the price in {self.repo}")
        given, saved = self.run_replay()
        self.assertNotIn("Bash", given["options"])
        self.assertNotIn("PowerShell", given["options"])
        self.assertNotIn(str(self.repo), given["prompt"])
        self.assertIn(str(given["folder"]), given["prompt"])
        for part in ("Done.", "+price = 3", "+tax = 1"):
            self.assertIn(part, saved)
        self.assertNotIn("masivo-build", saved)
        self.assertEqual((self.repo / "shop.py").read_text(encoding="utf-8"), "price = 1\n")

    def test_a_refusal_is_not_an_answer(self):
        result = {"type": "result", "subtype": "success", "is_error": True, "result": "API Error: flagged"}
        done = subprocess.CompletedProcess([], 1, json.dumps(result), "")
        with mock.patch.object(subprocess, "run", return_value=done), self.assertRaisesRegex(RuntimeError, "flagged"):
            agent.ask(self.temp, "Hello", "m")

    def test_talk_adds_the_last_requests_and_answers(self):
        self.event("2026-05-01T10:10:00Z", "Too early")
        self.event("2026-05-01T10:20:00Z", "How?")
        self.event("2026-05-01T10:30:00Z", [{"type": "text", "text": "With tax."}], kind="assistant")
        self.event("2026-05-01T11:00:00Z", "Go ahead")
        self.assertEqual(self.run_replay()[0]["prompt"], "Go ahead")
        prompt = self.run_replay(talk=1)[0]["prompt"]
        self.assertIn("User: How?\n\nYou: With tax.", prompt)
        self.assertNotIn("Too early", prompt)

    def test_keeps_what_the_user_said_next(self):
        self.event("2026-05-01T11:00:00Z", "Fix the price")
        self.event("2026-05-01T11:10:00Z", [{"type": "text", "text": "Done, it is 2."}], kind="assistant")
        self.event("2026-05-01T11:20:00Z", "A task ended", origin={"kind": "task-notification"})
        self.event("2026-05-01T11:30:00Z", "No, it should be 3")
        last, first = self.requests()
        self.assertEqual((first["answer"], first["next"]), ("Done, it is 2.", "No, it should be 3"))
        self.assertEqual(last["next"], "")

    def test_the_next_message_is_saved_but_not_given_to_the_agent(self):
        self.event("2026-05-01T11:00:00Z", "Fix the price")
        self.event("2026-05-01T11:30:00Z", "No, it should be 3")
        request = self.requests()[1]
        given, saved = self.run_replay(request=request)
        self.assertNotIn("it should be 3", given["prompt"])
        self.assertIn("No, it should be 3", saved)

    def test_lists_only_corrected_requests(self):
        for minute, text in enumerate(("Fix the price", "No, it should be 3", "Thanks, now the tax", "Good")):
            self.event(f"2026-05-01T11:0{minute}:00Z", text)
        requests = self.requests()
        asked = []

        def fake(folder, prompt, model, *options):
            asked.append(prompt)
            return [], "[3]"

        with mock.patch.object(agent, "ask", fake):
            found, skipped = replay.corrected(requests, "m")
        self.assertEqual(skipped, 0)
        # The last message has no next one, so three are judged, newest first.
        self.assertEqual([request["text"] for request in found], ["Fix the price"])
        self.assertEqual(asked[0].count("<turn "), 3)
        with mock.patch.object(agent, "ask", lambda *_: ([], "I cannot tell")):
            self.assertEqual(replay.corrected(requests, "m"), ([], 3))
        with mock.patch.object(agent, "ask", side_effect=RuntimeError("flagged")):
            self.assertEqual(replay.corrected(requests, "m"), ([], 3))

    def test_answers_stay_out_of_this_repo(self):
        self.event("2026-05-01T11:00:00Z", "Fix the price")
        self.requests()
        command = ["replay.py", "run", "00000000", "--skills", "none", "--out", str(STACK / "tests")]
        error = io.StringIO()
        with mock.patch.dict(os.environ, CLAUDE_CONFIG_DIR=str(self.temp / "claude")), \
                mock.patch.object(sys, "argv", command), contextlib.redirect_stderr(error), \
                self.assertRaises(SystemExit):
            replay.main()
        self.assertIn("private", error.getvalue())


if __name__ == "__main__":
    unittest.main()
