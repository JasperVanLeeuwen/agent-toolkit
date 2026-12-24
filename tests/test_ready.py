"""skills/ready/scripts/ready.py (openspec/specs/ready-check), run as consumers run it."""

import json
import os
import subprocess
import sys
import unittest

from tests.fixtures import GitRepo, TreeCase, write_tree
from tests.helpers import REPO_ROOT, find_python

SCRIPT = REPO_ROOT / "skills" / "ready" / "scripts" / "ready.py"
CONFIG = ".agents/ready.json"


def config(**data):
    return json.dumps(data)


class ReadyCase(TreeCase):
    """A repository whose `feature` branch, in a linked worktree, is ready but for its commands."""

    def setUp(self):
        self.main = GitRepo(self.make_tree({}, toolkit=False))
        self.main.commit({"README.md": "# Demo\n"}, "initial")
        self.feature = self.worktree(self.main, "feature")

    def worktree(self, repo, branch):
        path = self.make_tree({}, toolkit=False) / "wt"
        repo.git("worktree", "add", "-q", "-b", branch, str(path))
        linked = GitRepo.__new__(GitRepo)
        linked.path = path
        linked.commit({f"{branch}.txt": "work\n"}, f"work on {branch}")
        return linked

    def ready(self, where=None, *args, env=None, python=None, script=SCRIPT):
        environ = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
        environ.update(env or {})
        return subprocess.run([*(python or [sys.executable]), str(script), *args], cwd=where or self.feature.path,
                              env=environ, capture_output=True, text=True, encoding="utf-8", timeout=100)

    def line(self, result, check):
        """The one output line for `check`."""
        found = [line for line in result.stdout.splitlines()
                 if line[:4] in ("PASS", "WARN", "FAIL", "SKIP") and line[6:].startswith(check + " ")]
        self.assertEqual(len(found), 1, f"{check}: {result.stdout}{result.stderr}")
        return found[0]

    def assertStatus(self, result, check, status, *needles):
        line = self.line(result, check)
        self.assertEqual(line[:4], status, line)
        for needle in needles:
            self.assertIn(needle, line)
        return line


class Report(ReadyCase):
    def test_header_names_branch_commit_and_base(self):
        first = self.ready().stdout.splitlines()[0]
        for needle in ("feature", self.feature.git("rev-parse", "--short", "HEAD"), "main"):
            self.assertIn(needle, first)

    def test_warnings_only_is_ready(self):
        result = self.ready()
        self.assertEqual(result.stdout.splitlines()[-1], "Ready: 0 failed, 1 warning")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_runs_from_a_subfolder(self):
        self.feature.commit({"src/a.txt": "a\n"})
        self.assertEqual(self.ready(self.feature.path / "src").returncode, 0)


class Environment(ReadyCase):
    def test_not_a_repository(self):
        result = self.ready(self.make_tree({}, toolkit=False), env={"GIT_CEILING_DIRECTORIES": os.path.abspath(os.sep)})
        self.assertEqual(result.returncode, 3)
        self.assertIn("not a git repository", result.stderr)

    def test_no_git(self):
        result = self.ready(env={"PATH": str(self.make_tree({}, toolkit=False))})
        self.assertEqual(result.returncode, 3)
        self.assertIn("git was not found", result.stderr)

    def test_old_python(self):
        old = find_python("3.10")
        if old is None:
            self.skipTest("needs Python 3.10")
        result = self.ready(python=old)
        self.assertEqual(result.returncode, 3)
        self.assertIn("3.11", result.stderr)

    def test_unknown_option(self):
        self.assertEqual(self.ready(None, "--nope").returncode, 2)


class Base(ReadyCase):
    def header(self, *args):
        result = self.ready(None, *args)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout.splitlines()[0]

    def test_option_wins_over_the_file(self):
        self.main.git("branch", "develop")
        self.feature.commit({CONFIG: config(base="main")})
        self.assertIn("compared with develop", self.header("--base", "develop"))

    def test_file_wins_over_the_default(self):
        self.main.git("branch", "develop")
        self.feature.commit({CONFIG: config(base="develop")})
        self.assertIn("compared with develop", self.header())

    def test_remote_default_branch(self):
        remote = self.make_tree({}, toolkit=False)
        subprocess.run(["git", "clone", "-q", "--bare", str(self.main.path), str(remote / "r.git")],
                       check=True, capture_output=True)
        self.main.git("remote", "add", "origin", str(remote / "r.git"))
        self.main.git("fetch", "-q", "origin")
        self.main.git("remote", "set-head", "origin", "main")
        self.assertIn("compared with origin/main", self.header())

    def test_master(self):
        self.main.git("branch", "-m", "main", "master")
        self.assertIn("compared with master", self.header())

    def test_none_found(self):
        self.main.git("branch", "-m", "main", "trunk")
        result = self.ready()
        self.assertEqual(result.returncode, 2)
        self.assertIn("--base", result.stderr)
        self.assertIn(CONFIG, result.stderr)

    def test_unknown_base(self):
        for base in ("nope", "--all"):
            with self.subTest(base=base):
                result = self.ready(None, f"--base={base}")
                self.assertEqual(result.returncode, 2)
                self.assertIn(base, result.stderr)


class Configuration(ReadyCase):
    def test_no_commands_is_said(self):
        for files in ({}, {CONFIG: "{}"}, {CONFIG: config(commands=[])}):
            with self.subTest(files=files):
                self.feature.commit(files)
                self.assertStatus(self.ready(), "commands", "WARN", "tests were not run")

    def test_invalid_file_runs_nothing(self):
        marker = [sys.executable, "-c", "open('ran.txt', 'w')"]
        good = {"name": "marker", "run": marker}
        cases = {
            "not valid JSON": "{",
            "must be an object": "[]",
            'unknown key "comands"': config(comands=[]),
            '"base" must be': config(base=1),
            '"commands" must be a list': config(commands={}),
            "must be an object with": config(commands=["npm test"]),
            '"run" must be a list of strings': config(commands=[good, {"name": "tests", "run": "npm test"}]),
            '"run" must be a list of strings ': config(commands=[good, {"name": "tests", "run": []}]),
            '"name" must be': config(commands=[good, {"run": ["x"]}]),
            '"name" must be ': config(commands=[good, {"name": "two\nlines", "run": ["x"]}]),
            "used twice": config(commands=[good, good]),
            'unknown key "cwd"': config(commands=[good, dict(good, name="b", cwd="x")]),
            '"timeout" must be': config(commands=[good, {"name": "b", "run": ["x"], "timeout": 0}]),
            '"timeout" must be ': config(commands=[good, {"name": "b", "run": ["x"], "timeout": True}]),
            '"allowSecretsIn" must be a list of': config(commands=[good], allowSecretsIn="tests"),
        }
        for needle, text in cases.items():
            with self.subTest(needle=needle, text=text):
                self.feature.commit({CONFIG: text})
                result = self.ready()
                self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                self.assertIn(CONFIG, result.stderr)
                self.assertIn(needle.strip(), result.stderr)
                self.assertFalse((self.feature.path / "ran.txt").exists())


if __name__ == "__main__":
    unittest.main()
