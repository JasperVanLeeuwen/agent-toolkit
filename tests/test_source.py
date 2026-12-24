import os
import shutil
import unittest
from pathlib import Path
from unittest import mock

from agent_toolkit.errors import ToolkitEnvironmentError, UsageError
from agent_toolkit.source import cache_dir, default_cache_dir, open_toolkit
from tests.consumer import ConsumerCase
from tests.fixtures import TreeCase


class CacheLocation(unittest.TestCase):
    HOME = Path("/home/me")

    def test_windows(self):
        self.assertEqual(default_cache_dir({"LOCALAPPDATA": r"C:\Users\me\AppData\Local"}, "win32", self.HOME),
                         Path(r"C:\Users\me\AppData\Local") / "agent-toolkit")
        self.assertEqual(default_cache_dir({}, "win32", self.HOME), self.HOME / "AppData" / "Local" / "agent-toolkit")

    def test_macos(self):
        self.assertEqual(default_cache_dir({}, "darwin", self.HOME), self.HOME / "Library" / "Caches" / "agent-toolkit")

    def test_linux(self):
        self.assertEqual(default_cache_dir({}, "linux", self.HOME), self.HOME / ".cache" / "agent-toolkit")
        self.assertEqual(default_cache_dir({"XDG_CACHE_HOME": "/xdg"}, "linux", self.HOME), Path("/xdg") / "agent-toolkit")

    def test_overrides(self):
        self.assertEqual(cache_dir(None, {"AGENT_TOOLKIT_CACHE": "/env"}), Path("/env"))
        self.assertEqual(cache_dir("/opt", {"AGENT_TOOLKIT_CACHE": "/env"}), Path("/opt"))


class Fetching(TreeCase):
    def setUp(self):
        self.cache = self.make_tree({}, toolkit=False)
        self.consumer = self.make_tree({"README.md": "consumer\n"}, toolkit=False)
        self.repo = self.make_git_repo({"skills/a/SKILL.md": "v1\n"}, tag="v1.0.0")
        self.approve(self.repo.path)

    def open(self, ref, source=None):
        return open_toolkit(self.cache, str(source or self.repo.path), ref, self.consumer)

    def test_tag(self):
        tree = self.open("v1.0.0")
        self.assertEqual(tree.read("skills/a/SKILL.md"), b"v1\n")
        self.assertEqual(tree.commit, self.repo.git("rev-parse", "v1.0.0"))
        self.assertEqual(tree.ref, "v1.0.0")

    def test_branch_is_refetched(self):
        self.assertEqual(self.open("main").read("skills/a/SKILL.md"), b"v1\n")
        second = self.repo.commit({"skills/a/SKILL.md": "v2\n"})
        tree = self.open("main")
        self.assertEqual(tree.commit, second)
        self.assertEqual(tree.read("skills/a/SKILL.md"), b"v2\n")

    def test_full_commit_id(self):
        commit = self.repo.git("rev-parse", "HEAD")
        self.assertEqual(self.open(commit).commit, commit)

    def test_unknown_ref_is_an_environment_error(self):
        with self.assertRaisesRegex(ToolkitEnvironmentError, r'ref "v9" was not found'):
            self.open("v9")

    def test_unreachable_source(self):
        missing = self.make_tree({}, toolkit=False) / "no-such-repo"
        self.approve(missing)
        with self.assertRaises(ToolkitEnvironmentError):
            self.open("v1.0.0", source=missing)

    def test_ref_that_looks_like_an_option_is_refused(self):
        with self.assertRaises(UsageError):
            self.open("--upload-pack=evil")

    def test_source_that_looks_like_an_option_never_reaches_git(self):
        import subprocess
        real = subprocess.run
        calls = []
        def record(argv, *args, **kwargs):
            calls.append(argv)
            return real(argv, *args, **kwargs)
        with mock.patch("agent_toolkit.source.subprocess.run", side_effect=record):
            with self.assertRaisesRegex(UsageError, r"must not start with"):
                self.open("v1.0.0", source="--upload-pack=touch x://host/repo")
        self.assertEqual(calls, [])

    def test_source_follows_a_double_dash_in_clone_and_fetch(self):
        import subprocess
        real = subprocess.run
        calls = []
        def record(argv, *args, **kwargs):
            calls.append(list(map(str, argv)))
            return real(argv, *args, **kwargs)
        source = str(self.repo.path.resolve())  # as absolute_source() passes it (macOS /private/var)
        with mock.patch("agent_toolkit.source.subprocess.run", side_effect=record):
            self.open("main")  # clones
            self.open("main")  # fetches the branch
        used = [argv for argv in calls if source in argv and ("clone" in argv or "fetch" in argv)]
        self.assertTrue(any("clone" in argv for argv in used), calls)
        self.assertTrue(any("fetch" in argv for argv in used), calls)
        for argv in used:
            with self.subTest(argv=argv):
                self.assertEqual(argv[argv.index(source) - 1], "--")

    def test_cached_tag_works_offline(self):
        self.open("v1.0.0")
        shutil.rmtree(self.repo.path, ignore_errors=True)
        self.assertEqual(self.open("v1.0.0").read("skills/a/SKILL.md"), b"v1\n")

    def test_nothing_is_written_into_the_consumer(self):
        before = sorted(p.relative_to(self.consumer) for p in self.consumer.rglob("*"))
        self.open("v1.0.0")
        after = sorted(p.relative_to(self.consumer) for p in self.consumer.rglob("*"))
        self.assertEqual(after, before)

    def test_relative_local_source_is_resolved_against_the_consumer(self):
        relative = os.path.relpath(self.repo.path, self.consumer)
        self.assertEqual(self.open("v1.0.0", source=relative).read("skills/a/SKILL.md"), b"v1\n")

    def test_snapshot_text_has_lf_even_with_autocrlf(self):
        self.repo.commit({"skills/a/SKILL.md": "line 1\r\nline 2\r\n"}, tag="v1.1.0")
        env = {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "core.autocrlf", "GIT_CONFIG_VALUE_0": "true"}
        with mock.patch.dict(os.environ, env):
            tree = self.open("v1.1.0")
        self.assertEqual(tree.read("skills/a/SKILL.md"), b"line 1\nline 2\n")

    def test_tree_listing_skips_dotfiles(self):
        self.repo.commit({"skills/a/.hidden": "x", "skills/a/references/r.md": "r\n", "skills/a/.cache/x.md": "x"}, tag="v1.2.0")
        tree = self.open("v1.2.0")
        self.assertEqual(tree.files_under("skills/a"), ["SKILL.md", "references/r.md"])
        self.assertTrue(tree.exists("skills/a/SKILL.md"))
        self.assertFalse(tree.exists("skills/b/SKILL.md"))


class WhatIsFetched(TreeCase):
    """Git reads what the source names, not something the branch put in its place."""

    def setUp(self):
        self.cache = self.make_tree({}, toolkit=False)
        self.consumer = self.make_tree({}, toolkit=False)
        self.repo = self.make_git_repo({"a.txt": "v1\n"}, tag="v1.0.0")
        self.approve(self.repo.path)

    def test_clone_starts_outside_the_current_folder(self):
        import subprocess
        real = subprocess.run
        folders = []
        def record(argv, *args, **kwargs):
            if "clone" in argv:
                folders.append(Path(kwargs["cwd"] or "."))
            return real(argv, *args, **kwargs)
        with mock.patch("agent_toolkit.source.subprocess.run", side_effect=record):
            open_toolkit(self.cache, str(self.repo.path), "v1.0.0", self.consumer)
        self.assertEqual([f.resolve() for f in folders], [(self.cache / "repos").resolve()])

    @unittest.skipIf(os.name == "nt", "Windows file names cannot hold a colon")
    def test_folder_named_like_an_ssh_address(self):
        address = "git@toolkit.invalid:team/toolkit.git"
        folder = self.consumer / address
        folder.parent.mkdir(parents=True)
        shutil.copytree(self.repo.path / ".git", folder)
        self.approve(address)
        before = os.getcwd()
        self.addCleanup(os.chdir, before)
        os.chdir(self.consumer)
        with mock.patch.dict(os.environ, {"GIT_SSH_COMMAND": "false"}):
            with self.assertRaisesRegex(ToolkitEnvironmentError, "could not fetch"):
                open_toolkit(self.cache, address, "v1.0.0", self.consumer)

    def unpublished_commit(self):
        self.repo.git("checkout", "-q", "-b", "pr")
        commit = self.repo.commit({"a.txt": "from a pull request\n"})
        self.repo.git("update-ref", "refs/remotes/pr/1", commit)
        self.repo.git("checkout", "-q", "main")
        self.repo.git("branch", "-q", "-D", "pr")
        return commit

    def test_unpublished_commit_of_a_local_clone(self):
        commit = self.unpublished_commit()
        with self.assertRaises(ToolkitEnvironmentError):
            open_toolkit(self.cache, str(self.repo.path), commit, self.consumer)

    def test_unpublished_commit_that_the_cache_already_holds(self):
        commit = self.unpublished_commit()
        open_toolkit(self.cache, str(self.repo.path), "v1.0.0", self.consumer)
        bare = next((self.cache / "repos").glob("*.git"))
        self.repo.git("push", "-q", str(bare), f"{commit}:refs/heads/temporary")
        self.repo.git("push", "-q", str(bare), ":refs/heads/temporary")
        with self.assertRaisesRegex(ToolkitEnvironmentError, "no branch or tag"):
            open_toolkit(self.cache, str(self.repo.path), commit, self.consumer)

    def test_cached_commit_that_was_published_since(self):
        commit = self.unpublished_commit()
        open_toolkit(self.cache, str(self.repo.path), "v1.0.0", self.consumer)
        bare = next((self.cache / "repos").glob("*.git"))
        self.repo.git("push", "-q", str(bare), f"{commit}:refs/heads/temporary")
        self.repo.git("push", "-q", str(bare), ":refs/heads/temporary")
        self.repo.git("branch", "published", commit)
        self.assertEqual(open_toolkit(self.cache, str(self.repo.path), commit, self.consumer).commit, commit)


class CacheInsideTheRepository(ConsumerCase):
    def assertRefused(self, folder, *argv, **env):
        for command in ("install", "check"):
            with self.subTest(command=command):
                result = self.launch(folder, command, *argv, **env)
                self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                self.assertIn("cache folder", result.stderr)

    def test_refused(self):
        root = self.consumer()
        self.install(root)
        self.assertRefused(root, AGENT_TOOLKIT_CACHE=".cache")
        self.assertRefused(root, AGENT_TOOLKIT_CACHE=str(root / ".cache"))
        self.assertRefused(root, "--cache-dir", ".cache")
        self.assertFalse((root / ".cache").exists())

    def test_refused_from_a_subfolder_project(self):
        top = self.make_git_repo()
        project = top.path / "app"
        shutil.copytree(self.consumer(), project)
        self.install(project)
        self.assertRefused(project, AGENT_TOOLKIT_CACHE=os.path.join("..", ".cache"))


class PlantedGit(ConsumerCase):
    """A git in the consumer repository must not run in place of the one on PATH."""

    def setUp(self):
        super().setUp()
        self.root = self.consumer()
        self.plant_git(self.root)

    def test_in_the_current_folder(self):
        result = self.launch(self.root, "install")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        result = self.launch(self.root, "check")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_through_a_relative_folder_on_path(self):
        (self.root / "bin").mkdir()
        self.plant_git(self.root / "bin")
        path = os.pathsep.join([".", "", "bin", os.environ["PATH"]])
        result = self.launch(self.root, "install", PATH=path)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_programs_that_git_starts(self):
        from agent_toolkit.source import git
        self.plant_git(self.root, "git-planted")  # `git planted` looks for git-planted on PATH
        with mock.patch.dict(os.environ, {"PATH": "." + os.pathsep + os.environ["PATH"]}):
            with self.assertRaisesRegex(ToolkitEnvironmentError, "is not a git command"):
                git("planted", cwd=self.root)

    def test_no_other_git(self):
        result = self.launch(self.root, "install", PATH=str(self.make_tree({}, toolkit=False)))
        self.assertEqual(result.returncode, 3, result.stdout + result.stderr)
        self.assertIn("git was not found on PATH", result.stderr)


class InheritedGitEnvironment(TreeCase):
    """Git hooks export GIT_DIR and friends; the toolkit's own git calls must ignore them."""

    def test_git_dir_from_the_environment_is_ignored(self):
        from agent_toolkit.source import git
        mine = self.make_git_repo({"a.txt": "a\n"})
        other = self.make_git_repo({"b.txt": "b\n"})
        with mock.patch.dict(os.environ, {"GIT_DIR": str(other.path / ".git"), "GIT_WORK_TREE": str(other.path)}):
            top = git("rev-parse", "--show-toplevel", cwd=mine.path)
        self.assertEqual(Path(top).resolve(), mine.path.resolve())


if __name__ == "__main__":
    unittest.main()
