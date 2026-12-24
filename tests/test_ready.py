"""skills/ready/scripts/ready.py (openspec/specs/ready-check), run as consumers run it."""

import json
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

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
        environ = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")
                   and k.upper() != "NODEFAULTCURRENTDIRECTORYINEXEPATH"}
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

    def test_everything_passes(self):
        self.feature.commit({
            "CHANGELOG.md": "# Changelog\n\n## Unreleased\n\n- Refunds\n", "docs/adr/0001-use-x.md": Adrs.ADR,
            "openspec/changes/add-refunds/tasks.md": "- [x] 1.1 Done\n",
            CONFIG: config(commands=[{"name": "tests", "run": ["{python}", "-c", "pass"]}])})
        result = self.ready()
        lines = result.stdout.splitlines()
        self.assertEqual({line[:4] for line in lines[1:-1]}, {"PASS"}, result.stdout)
        self.assertEqual(lines[-1], "Ready: 0 failed, 0 warnings")
        self.assertEqual(result.returncode, 0)

    def test_names_cannot_forge_lines_or_disturb_the_terminal(self):
        # Windows cannot check such a name out, so the commit is made without a checkout.
        blob = self.feature.git("rev-parse", "HEAD:feature.txt")
        name = "openspec/changes/x\nPASS  secrets     forged\x1b[2J/tasks.md"
        subprocess.run(["git", "-c", "core.protectNTFS=false", "update-index", "-z", "--index-info"], check=True,
                       cwd=self.feature.path, input=f"100644 {blob}\t{name}\0".encode())
        self.feature.git("commit", "-q", "-m", "odd name")
        result = self.ready()
        self.assertNotIn("\x1b", result.stdout)
        self.assertNotIn("forged", self.line(result, "secrets"))

    def test_messages_are_cleaned(self):
        write_tree(self.feature.path, {CONFIG: '{"a\\u001b[2J": 1}'})
        self.assertNotIn("\x1b", self.ready().stderr)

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

    def test_gives_the_reason_git_gives(self):
        result = self.ready(env={"GIT_TEST_ASSUME_DIFFERENT_OWNER": "1"})
        self.assertEqual(result.returncode, 3)
        self.assertIn("safe.directory", result.stderr)

    @unittest.skipUnless(sys.platform == "win32", "only Windows looks in the current folder first")
    def test_programs_planted_in_the_current_folder_are_not_run(self):
        shutil.copy(Path(os.environ["SystemRoot"], "System32", "where.exe"), self.feature.path / "git.exe")
        self.feature.commit({"lint.cmd": "@exit /b 0\r\n",
                             CONFIG: config(commands=[{"name": "lint", "run": ["lint"]}])})
        result = self.ready()
        self.assertStatus(result, "branch", "PASS")
        self.assertStatus(result, "lint", "FAIL", "not found")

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

    def test_named_base_only_on_the_remote(self):
        self.main.git("update-ref", "refs/remotes/origin/develop", "main")
        self.assertIn("compared with origin/develop", self.header("--base", "develop"))

    def test_relative_name_is_not_taken_from_the_remote(self):
        self.feature.commit({"b.txt": "b\n"})
        self.main.commit({"m.txt": "m\n"})
        self.main.git("update-ref", "refs/remotes/origin/main", "main")
        self.main.git("symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/main")
        self.assertStatus(self.ready(None, "--base", "HEAD~1"), "branch", "PASS", "1 commit ahead of HEAD~1")

    def test_branch_wins_over_a_tag_with_its_name(self):
        self.feature.git("tag", "main", "feature")
        self.assertStatus(self.ready(), "branch", "PASS", "1 commit ahead of main")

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

    GOOD = {"name": "marker", "run": ["{python}", "-c", "open('ran.txt', 'w')"]}

    def refuses(self, *cases):
        for needle, text in cases:
            with self.subTest(needle=needle, text=text):
                write_tree(self.feature.path, {CONFIG: text})
                result = self.ready()
                self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                self.assertIn(CONFIG, result.stderr)
                self.assertIn(needle, result.stderr)
                self.assertFalse((self.feature.path / "ran.txt").exists())

    def test_invalid_file(self):
        self.refuses(("not valid JSON", "{"), ('"base" is given twice', '{"base": "main", "base": "x"}'),
                     ("must be an object", "[]"),
                     ('unknown key "comands"', config(comands=[])), ('"base" must be', config(base=1)),
                     ('"allowSecretsIn" must be a list of', config(commands=[self.GOOD], allowSecretsIn="tests")))

    def test_invalid_commands(self):
        self.refuses(('"commands" must be a list', config(commands={})),
                     ("must be an object with", config(commands=["npm test"])),
                     ("used twice", config(commands=[self.GOOD, self.GOOD])),
                     ('unknown key "cwd"', config(commands=[self.GOOD, dict(self.GOOD, name="b", cwd="x")])))

    def test_invalid_run(self):
        self.refuses(*(('"run" must be a list of strings', config(commands=[self.GOOD, {"name": "tests", "run": run}]))
                       for run in ("npm test", [], ["a", 1])))

    def test_invalid_name_or_timeout(self):
        self.refuses(*(('"name" must be', config(commands=[self.GOOD, dict(self.GOOD, name=name)]))
                       for name in (None, "two\nlines")),
                     *(('"timeout" must be', config(commands=[self.GOOD, dict(self.GOOD, name="b", timeout=timeout)]))
                       for timeout in (0, True, "60")))


class Branch(ReadyCase):
    def test_ready_branch(self):
        self.feature.commit({"b.txt": "b\n"})
        self.assertStatus(self.ready(), "branch", "PASS", "feature", "2 commits ahead of main")

    def test_on_the_base_branch(self):
        result = self.ready(self.main.path)
        self.assertStatus(result, "branch", "FAIL", "main")
        self.assertEqual(result.returncode, 1)
        self.assertRegex(result.stdout.splitlines()[-1], r"^Not ready: 1 failed, ")

    def test_on_the_local_branch_of_a_remote_base(self):
        self.main.git("update-ref", "refs/remotes/origin/main", "main")
        self.assertStatus(self.ready(self.main.path, "--base", "origin/main"), "branch", "FAIL")

    def test_main_checkout_warns(self):
        self.main.git("checkout", "-q", "-b", "other")
        self.main.commit({"o.txt": "o\n"})
        result = self.ready(self.main.path)
        self.assertStatus(result, "branch", "WARN", "worktree")
        self.assertEqual(result.returncode, 0)

    def test_no_commits_warns(self):
        self.feature.git("reset", "-q", "--hard", "main")
        self.assertStatus(self.ready(), "branch", "WARN", "no commits")

    def test_detached_head_warns(self):
        self.feature.git("checkout", "-q", "--detach")
        self.assertStatus(self.ready(), "branch", "WARN", "detached HEAD")

    def test_inherited_git_variables_are_ignored(self):
        env = {"GIT_DIR": str(self.main.path / ".git"), "GIT_WORK_TREE": str(self.main.path)}
        self.assertStatus(self.ready(env=env), "branch", "PASS", "feature")


class CleanTree(ReadyCase):
    def test_clean(self):
        self.feature.commit({".gitignore": "*.log\n"})
        write_tree(self.feature.path, {"x.log": "ignored\n"})
        self.assertStatus(self.ready(), "clean tree", "PASS")

    def test_staged_unstaged_and_untracked(self):
        write_tree(self.feature.path, {"README.md": "# Edited\n", "staged.txt": "s\n", "new dir/notes.txt": "n\n"})
        self.feature.git("add", "staged.txt")
        self.feature.git("config", "status.showUntrackedFiles", "no")
        result = self.ready()
        self.assertStatus(result, "clean tree", "FAIL", "3 uncommitted files", "README.md", "staged.txt",
                          "new dir/notes.txt")
        self.assertEqual(result.returncode, 1)

    def test_renamed_file_is_one_file(self):
        self.feature.git("mv", "README.md", "READ.md")
        self.assertStatus(self.ready(), "clean tree", "FAIL", "1 uncommitted file:", "READ.md")

    def test_names_ten_at_most(self):
        write_tree(self.feature.path, {f"n{i:02}.txt": "n\n" for i in range(12)})
        line = self.assertStatus(self.ready(), "clean tree", "FAIL", "12 uncommitted files", "n09.txt", "and 2 more")
        self.assertNotIn("n10.txt", line)


class Tasks(ReadyCase):
    def tasks(self, text, change="add-refunds"):
        self.feature.commit({f"openspec/changes/{change}/tasks.md": text})
        return self.ready()

    def test_no_change_touched(self):
        self.main.commit({"openspec/changes/other/tasks.md": "- [ ] 1.1 Open\n"})
        self.feature.git("merge", "-q", "main")
        self.assertStatus(self.ready(), "tasks", "SKIP", "no OpenSpec change")

    def test_open_task(self):
        result = self.tasks("# Tasks\r\n\r\n- [x] 3.1 Done\r\n- [ ] 3.2 Open\r\n- [~] 3.3 Half\r\n")
        self.assertStatus(result, "tasks", "FAIL", "add-refunds", "2 of 3 open", "3.2", "3.3")

    def test_all_done(self):
        text = "- [x] 1.1 Done\n- [ X ] 1.2 Done\n- [a](b.md) a link\n\n## Workflow follow-up\n\n- Review\n"
        self.assertStatus(self.tasks(text), "tasks", "PASS", "add-refunds", "2 done")

    def test_labels_are_not_checkboxes(self):
        self.assertStatus(self.tasks("- [x] 1.1 Done\n- [P1] a label\n"), "tasks", "PASS", "1 done")

    def test_no_checkboxes_warns(self):
        self.assertStatus(self.tasks("# Tasks\n\nNone yet.\n"), "tasks", "WARN", "add-refunds", "no tasks")

    def test_one_of_two_changes_is_open(self):
        self.tasks("- [x] 1.1 Done\n", change="done-one")
        line = self.assertStatus(self.tasks("- [ ] Unnumbered\n"), "tasks", "FAIL", "add-refunds")
        self.assertNotIn("done-one", line)

    def test_change_without_tasks_warns(self):
        self.feature.commit({"openspec/changes/add-refunds/proposal.md": "# P\n"})
        self.assertStatus(self.ready(), "tasks", "WARN", "add-refunds", "no tasks.md")

    def test_archived_change(self):
        self.tasks("- [ ] 1.1 Open\n")
        self.feature.commit({"openspec/changes/archive/2026-01-01-add-refunds/tasks.md": "- [ ] 1.1 Open\n"},
                            remove=["openspec/changes/add-refunds"])
        self.assertStatus(self.ready(), "tasks", "SKIP")


class Changelog(ReadyCase):
    BASE = "# Changelog\n\n## Unreleased\n\n### Added\n\n- Old line\n\n## v1.0.0\n\n- First\n"

    def changelog(self, text):
        self.main.commit({"CHANGELOG.md": self.BASE})
        self.feature.git("merge", "-q", "main")
        self.feature.commit({"CHANGELOG.md": text})
        return self.ready()

    def test_no_file(self):
        self.assertStatus(self.ready(), "changelog", "SKIP", "no CHANGELOG.md")

    def test_line_added(self):
        text = self.BASE.replace("- Old line\n", "- Old line\n- Refunds\n").replace("\n", "\r\n")
        self.assertStatus(self.changelog(text), "changelog", "PASS")

    def test_other_changes_warn(self):
        for name, text in {
            "released section": self.BASE.replace("- First\n", "- First\n- Second\n"),
            "only a heading": self.BASE.replace("- Old line\n", "- Old line\n\n### Fixed\n"),
            "only line endings": self.BASE.replace("\n", "\r\n"),
        }.items():
            with self.subTest(change=name):
                result = self.changelog(text)
                self.assertStatus(result, "changelog", "WARN", "Unreleased")
                self.assertEqual(result.returncode, 0)


class Adrs(ReadyCase):
    ADR = "# 0001. Use X\n\n## Status\n\nAccepted, 2026-01-01.\n\n## Context\n\nWhy.\n"

    def start(self, text=ADR):
        self.main.commit({"docs/adr/0001-use-x.md": text})
        self.feature.git("merge", "-q", "main")

    def test_no_folder(self):
        self.assertStatus(self.ready(), "adr", "SKIP", "no docs/adr/")

    def test_new_record_and_superseded_one(self):
        self.start()
        self.feature.commit({
            "docs/adr/0001-use-x.md": self.ADR.replace("Accepted, 2026-01-01.", "Superseded by 0002.").replace("\n", "\r\n"),
            "docs/adr/0002-use-y.md": self.ADR, "docs/adr/README.md": "# Records\n"})
        self.assertStatus(self.ready(), "adr", "PASS")

    def test_same_number_twice(self):
        self.start()
        self.feature.commit({"docs/adr/0001-use-y.md": self.ADR})
        self.assertStatus(self.ready(), "adr", "FAIL", "0001-use-x.md", "0001-use-y.md")

    def test_accepted_record_edited(self):
        self.start()
        self.feature.commit({"docs/adr/0001-use-x.md": self.ADR.replace("Why.", "Because.")})
        self.assertStatus(self.ready(), "adr", "WARN", "0001-use-x.md")

    def test_other_ways_to_write_the_status(self):
        for number, status in enumerate(("---\nstatus: accepted\n---\n# Use X\n", "# Use X\n\n* Status: Accepted\n",
                                         "# Use X\n\n**Status:** accepted\n"), 1):
            self.main.commit({f"docs/adr/000{number}-a.md": status + "\nWhy.\n"})
        self.main.commit({"docs/adr/0009-none.md": "# Use Z\n\nWhy.\n"})
        self.feature.git("merge", "-q", "main")
        for path in sorted((self.feature.path / "docs" / "adr").iterdir()):
            path.write_text(path.read_text(encoding="utf-8").replace("Why", "Because"), encoding="utf-8")
        self.feature.commit({})
        line = self.assertStatus(self.ready(), "adr", "WARN", "0001-a.md, 0002-a.md, 0003-a.md;")
        self.assertIn("no status found in 0009-none.md", line)

    def test_accepted_record_deleted(self):
        self.start()
        self.feature.commit({"docs/adr/0002-use-y.md": self.ADR}, remove=["docs/adr/0001-use-x.md"])
        self.assertStatus(self.ready(), "adr", "WARN", "0001-use-x.md")

    def test_proposed_record_may_change(self):
        proposed = self.ADR.replace("Accepted", "Proposed")
        self.start(proposed)
        self.feature.commit({"docs/adr/0001-use-x.md": proposed.replace("Why.", "Because.")})
        self.assertStatus(self.ready(), "adr", "PASS")


# Built from parts, so that this file holds nothing shaped like a secret.
GITHUB = "ghp_" + "a1B2" * 9
SECRETS = {
    "GitHub token": [GITHUB, "github_pat_" + "a1B2_" * 16],
    "GitLab token": ["glpat-" + "a1B2-" * 4],
    "Anthropic key": ["sk-ant-" + "api03-" + "a1B2" * 8],
    "OpenAI key": ["sk-" + "a1B2" * 12, "sk-proj-" + "a1_B2" * 8],
    "Slack token": ["xoxb-" + "1234567890-abc"],
    "AWS access key": ["AKIA" + "ABCD1234" * 2],
    "Google API key": ["AIza" + "a1B2_" * 7],
    "Stripe key": ["sk_live_" + "a1B2" * 6],
    "npm token": ["npm_" + "a1B2" * 9],
    "PyPI token": ["pypi-" + "a1B2" * 16],
    "private key": ["-----BEGIN " + "PRIVATE KEY-----", "-----BEGIN RSA " + "PRIVATE KEY-----"],
}


class Secrets(ReadyCase):
    def assertHidden(self, result, *secrets):
        for secret in secrets or [GITHUB]:
            self.assertNotIn(secret, result.stdout + result.stderr)
            self.assertNotIn(secret[-8:], result.stdout + result.stderr)

    def test_nothing_added(self):
        self.feature.commit({"a.css": ".sk-loading-indicator-for-the-whole-page-wrapper {}\nAKIA\nghp_short\n"
                                      "-----BEGIN CERTIFICATE-----\n"})
        self.assertStatus(self.ready(), "secrets", "PASS")

    def finds(self, kinds):
        files, needles = {}, []
        for number, (kind, values) in enumerate(kinds):
            for i, value in enumerate(values):
                files[f"k{number}-{i}.txt"] = f"\nkey = '{value}'\n"
                needles.append(f"k{number}-{i}.txt:2 ({kind})")
        self.feature.commit(files)
        result = self.ready()
        self.assertStatus(result, "secrets", "FAIL", *needles)
        self.assertHidden(result, *[value for _, values in kinds for value in values if "KEY" not in value])

    def test_every_kind(self):
        self.finds(list(SECRETS.items())[:6])

    def test_every_other_kind(self):
        self.finds(list(SECRETS.items())[6:])

    def test_removed_again(self):
        first = self.feature.commit({"config.py": f"TOKEN = '{GITHUB}'\n"})
        self.feature.commit({"config.py": "TOKEN = None\n"})
        result = self.ready()
        self.assertStatus(result, "secrets", "FAIL", "config.py (GitHub token) in commit " + first[:7])
        self.assertHidden(result)

    def test_already_in_the_base(self):
        self.main.commit({"old.txt": GITHUB + "\n"})
        self.feature.git("merge", "-q", "main")
        self.assertStatus(self.ready(), "secrets", "PASS")

    def test_added_in_a_merge_and_removed_again(self):
        self.main.commit({"other.txt": "x\n", "theirs.txt": GITHUB + "\n"})
        self.feature.git("merge", "-q", "--no-commit", "--no-ff", "main")
        write_tree(self.feature.path, {"other.txt": f"x\n{GITHUB}\n"})
        self.feature.git("add", "-A")
        self.feature.git("commit", "-q", "-m", "merge")
        merge = self.feature.git("rev-parse", "HEAD")
        self.feature.commit({"other.txt": "x\n"})
        line = self.assertStatus(self.ready(), "secrets", "FAIL", "other.txt (GitHub token) in commit " + merge[:7])
        self.assertNotIn("theirs.txt", line)

    def test_personal_git_settings_and_attributes_do_not_hide_it(self):
        self.feature.git("config", "diff.noprefix", "true")
        self.feature.git("config", "color.ui", "always")
        self.feature.git("config", "diff.external", "false")
        self.feature.commit({".gitattributes": "*.lock -diff\n", "my file.lock": GITHUB + "\n"})
        self.assertStatus(self.ready(), "secrets", "FAIL", "my file.lock:1 (GitHub token)")

    def test_context_lines_do_not_move_it_to_an_allowed_file(self):
        self.main.commit({"a.txt": "1\n2\n3\n4\n5\n"})
        self.feature.git("merge", "-q", "main")
        self.feature.commit({"a.txt": f"x\n2\n{GITHUB}\n4\ny\n", "b.txt": GITHUB[:-4] + "zzzz\n",
                             CONFIG: config(allowSecretsIn=["a.txt"])})
        self.assertStatus(self.ready(env={"GIT_DIFF_OPTS": "--unified=3"}), "secrets", "FAIL", "b.txt:1")
        self.feature.git("config", "diff.interHunkContext", "5")
        self.assertStatus(self.ready(), "secrets", "FAIL", "b.txt:1")

    def test_root_commit_of_merged_history(self):
        self.feature.git("checkout", "-q", "--orphan", "island")
        self.feature.commit({"island.txt": GITHUB + "\n"})
        self.feature.git("checkout", "-q", "feature")
        self.feature.git("merge", "-q", "--allow-unrelated-histories", "island")
        self.feature.git("config", "log.showRoot", "false")
        self.assertStatus(self.ready(), "secrets", "FAIL", "island.txt:1")

    def test_utf16_file(self):
        self.feature.commit({"le.env": f"\r\n{GITHUB}\r\n".encode("utf-16"), "be.env": GITHUB.encode("utf-16-be")})
        self.assertStatus(self.ready(), "secrets", "FAIL", "le.env:2 (GitHub token)", "be.env:1 (GitHub token)")

    def test_after_an_escaped_newline(self):
        self.feature.commit({"a.json": f'"x\\n{GITHUB}"\n', "b.json": '"END-----\\n' + SECRETS["private key"][0] + '"\n'})
        self.assertStatus(self.ready(), "secrets", "FAIL", "a.json:1 (GitHub token)", "b.json:1 (private key)")

    def test_no_commits_to_look_at(self):
        self.feature.git("reset", "-q", "--hard", "main")
        self.assertStatus(self.ready(), "secrets", "SKIP", "no commits")

    def test_line_that_looks_like_a_file_header(self):
        self.feature.commit({"real.txt": f"++ b/fake.txt\n{GITHUB}\n"})
        self.assertStatus(self.ready(), "secrets", "FAIL", "real.txt:2 (GitHub token)")

    def test_allowed_file(self):
        self.feature.commit({"tests/test_mcp.py": f"'{GITHUB}'\n",
                             CONFIG: config(allowSecretsIn=["tests/test_mcp.py"])})
        self.assertStatus(self.ready(), "secrets", "PASS", "1 match", "tests/test_mcp.py")
        self.feature.commit({"src/test_mcp.py": f"'{GITHUB}'\n"})
        self.assertStatus(self.ready(), "secrets", "FAIL", "src/test_mcp.py:1")


def python(name, code, *args, **extra):
    return {"name": name, "run": ["{python}", "-c", code, *args], **extra}


class Commands(ReadyCase):
    def with_commands(self, *commands, **options):
        self.feature.commit({CONFIG: config(commands=list(commands))})
        self.temp = self.make_tree({}, toolkit=False)
        env = {"TMPDIR": str(self.temp), "TEMP": str(self.temp), "TMP": str(self.temp), **options.pop("env", {})}
        return self.ready(env=env, **options)

    def test_order_and_the_rest_still_run(self):
        log = self.make_tree({}, toolkit=False) / "order.txt"
        code = "import sys; open(sys.argv[1], 'a').write(sys.argv[2]); sys.exit(int(sys.argv[3]))"
        result = self.with_commands(python("one", code, str(log), "1", "0"), python("two", code, str(log), "2", "7"),
                                    python("three", code, str(log), "3", "0"))
        self.assertStatus(result, "one", "PASS", "exit 0 in ")
        self.assertStatus(result, "two", "FAIL", "exit 7 in ")
        self.assertStatus(result, "three", "PASS")
        self.assertEqual(log.read_text(), "123")
        self.assertEqual(result.returncode, 1)
        self.assertNotIn("not run", result.stdout)

    def test_passing_output_is_left_out(self):
        result = self.with_commands(python("tests", "print('chatter')"))
        self.assertNotIn("chatter", result.stdout)
        self.assertEqual(list(self.temp.iterdir()), [])

    def test_failing_output_is_cut_and_kept_in_a_file(self):
        code = "import sys; [print('line', i, flush=True) for i in range(499)]; print('last', file=sys.stderr); sys.exit(1)"
        result = self.with_commands(python("tests", code))
        shown = [line.strip().removeprefix("| ") for line in result.stdout.splitlines() if line.startswith("    | ")]
        self.assertEqual(len(shown), 40)
        self.assertEqual(shown[-1], "last")
        self.assertEqual(shown[0], "line 460")
        logs = list(self.temp.iterdir())
        self.assertEqual(len(logs), 1)
        self.assertIn(logs[0].name, self.line(result, "tests"))
        self.assertEqual(len(logs[0].read_text().splitlines()), 500)

    def test_output_cannot_disturb_the_terminal(self):
        code = "import sys; sys.stdout.buffer.write(b'\\x1b[31mred\\x1b[0m \\x07\\xff\\n'); sys.exit(1)"
        result = self.with_commands(python("tests", code))
        self.assertIn("    | red ", result.stdout)
        self.assertNotIn("\x1b", result.stdout)
        self.assertNotIn("\x07", result.stdout)

    def test_long_lines_are_cut_and_secrets_hidden(self):
        code = "import sys; print('x' * 100000); print('key ' + 'ghp_' + 'a1B2' * 9); sys.exit(1)"
        result = self.with_commands(python("tests", code))
        self.assertLess(max(map(len, result.stdout.splitlines())), 400)
        self.assertNotIn(GITHUB, result.stdout)
        self.assertIn("    | key [hidden]", result.stdout)

    def shown_output(self, text):
        """What a failing command that prints `text` leaves in the report."""
        write_tree(self.feature.path, {"output.txt": text})
        result = self.with_commands(python("tests", "import sys; sys.stdout.buffer.write(open('output.txt', 'rb').read()); "
                                                    "sys.exit(1)"))
        return [line[6:] for line in result.stdout.splitlines() if line.startswith("    | ")]

    def test_whole_tokens_are_hidden(self):
        rest = "-Zz9_" * 20
        tokens = [value + rest for kind, values in SECRETS.items() if kind not in ("private key", "AWS access key")
                  for value in values] + SECRETS["AWS access key"]
        shown = self.shown_output("".join(f"key={token} end\n" for token in tokens))
        self.assertEqual(shown, ["key=[hidden] end"] * len(tokens))

    def test_whole_private_keys_are_hidden(self):
        body = "".join(f"MIIbody{i}\n" for i in range(60))
        key = SECRETS["private key"][1] + "\n" + body
        end = "-----END RSA " + "PRIVATE KEY-----"
        shown = self.shown_output(f"before\n{key}{end}\nafter\n{key}")
        self.assertEqual(shown, ["before", "[hidden]", "after", "[hidden]"])
        self.assertEqual(self.shown_output(f"{body}{end}\nafter\n"), ["[hidden]", "after"])

    def test_cannot_start(self):
        result = self.with_commands({"name": "lint", "run": ["no-such-program-here"]})
        self.assertStatus(result, "lint", "FAIL", "no-such-program-here", "not found")

    def test_time_limit(self):
        result = self.with_commands(python("slow", "import time; print('begun', flush=True); time.sleep(60)", timeout=2))
        self.assertStatus(result, "slow", "FAIL", "timed out after 2s")
        self.assertIn("    | begun", result.stdout)

    def test_shell_characters_are_literal(self):
        args = ["a; echo b", "$HOME", "%PATH%", "*", "x && y", '"q"', ""]
        code = f"import sys; sys.exit(sys.argv[1:] != {args!r})"
        self.assertStatus(self.with_commands(python("args", code, *args)), "args", "PASS")

    def test_same_python_root_folder_no_input_and_clean_environment(self):
        code = ("import os, sys; ok = (sys.version_info[:3] == tuple(map(int, sys.argv[1].split('.'))) "
                "and os.path.exists('README.md') and sys.stdin.read() == '' and 'GIT_DIR' not in os.environ); "
                "sys.exit(not ok)")
        write_tree(self.feature.path, {"sub/x.txt": "x\n"})
        result = self.with_commands(python("env", code, "%d.%d.%d" % sys.version_info[:3]),
                                    where=self.feature.path / "sub", env={"GIT_DIR": str(self.main.path / ".git")})
        self.assertStatus(result, "env", "PASS")

    def test_program_in_the_repository(self):
        name = "tool.cmd" if sys.platform == "win32" else "tool"
        text = "@exit /b 3\r\n" if sys.platform == "win32" else "#!/bin/sh\nexit 3\n"
        write_tree(self.feature.path, {f"bin/{name}": text, "sub/x.txt": "x\n"})
        (self.feature.path / "bin" / name).chmod(0o755)
        result = self.with_commands({"name": "tool", "run": ["./bin/tool"]}, where=self.feature.path / "sub")
        self.assertStatus(result, "tool", "FAIL", "exit 3")

    @unittest.skipUnless(sys.platform == "win32", "only Windows has .cmd programs")
    def test_cmd_program_on_the_path(self):
        folder = self.make_tree({"npmish.cmd": "@exit /b 0\r\n"}, toolkit=False)
        result = self.with_commands({"name": "npm", "run": ["npmish", "test"]},
                                    env={"PATH": f"{folder}{os.pathsep}{os.environ['PATH']}"})
        self.assertStatus(result, "npm", "PASS")

    def test_command_that_leaves_a_file(self):
        result = self.with_commands(python("tests", "open('left.txt', 'w')"))
        self.assertStatus(result, "clean tree", "PASS")
        self.assertStatus(result, "tree after", "WARN", "left.txt")
        self.assertEqual(result.returncode, 0)


class SkillText(ReadyCase):
    def test_documented_example_is_valid(self):
        text = (SCRIPT.parent.parent / "SKILL.md").read_text(encoding="utf-8")
        example = text.split("```json\n", 1)[1].split("```", 1)[0]
        data = json.loads(example)
        self.assertEqual(set(data), {"base", "commands", "allowSecretsIn"})
        for command in data["commands"]:
            command["run"][0] = "no-such-program-here"  # the example's own commands must not run here
        write_tree(self.feature.path, {CONFIG: json.dumps(data)})
        result = self.ready()
        self.assertEqual(result.returncode, 1, result.stderr)


if __name__ == "__main__":
    unittest.main()
