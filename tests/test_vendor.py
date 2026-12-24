import hashlib
import json
import unittest

from tests.fixtures import TreeCase, skill_md

UPSTREAM_V1 = {
    "LICENSE": "MIT License\n\nCopyright (c) 2026 Upstream Author\n",
    "README.md": "# Upstream\n",
    "skills/demo/SKILL.md": skill_md("demo"),
    "skills/demo/references/keep.md": "# Keep\n\nLine one.\nLine two.\n",
    "skills/demo/references/old.md": "# Old\n",
    "skills/other/SKILL.md": skill_md("other"),
}

V2_CHANGES = {
    "skills/demo/references/keep.md": "# Keep\n\nLine one.\nLine 2, changed.\n",
    "skills/demo/references/new.md": "# New\n",
}


def sha(text):
    data = text.encode("utf-8") if isinstance(text, str) else text
    return "sha256:" + hashlib.sha256(data).hexdigest()


V1_FILES = {
    "LICENSE": sha(UPSTREAM_V1["LICENSE"]),
    "SKILL.md": sha(UPSTREAM_V1["skills/demo/SKILL.md"]),
    "references/keep.md": sha(UPSTREAM_V1["skills/demo/references/keep.md"]),
    "references/old.md": sha(UPSTREAM_V1["skills/demo/references/old.md"]),
}


class VendorCase(TreeCase):
    def setUp(self):
        self.cache = self.make_tree({}, toolkit=False)
        self.env = {"AGENT_TOOLKIT_CACHE": str(self.cache)}
        self.upstream = self.make_git_repo(UPSTREAM_V1, tag="v1")
        self.v1 = self.upstream.git("rev-parse", "v1")
        self.root = self.make_tree()

    def vendor(self, *argv, root=None):
        return self.cli(root or self.root, "vendor", *argv, env=self.env)

    def add(self, *extra, name="demo", subpath="skills/demo", ref="v1"):
        return self.vendor("add", name, "--source", str(self.upstream.path), "--subpath", subpath,
                           "--commit", ref, "--license", "MIT", *extra)

    def added(self):
        code, out, err = self.add()
        self.assertEqual(code, 0, out + err)
        return out

    def push_v2(self):
        self.upstream.commit(V2_CHANGES, "v2", tag="v2", remove=["skills/demo/references/old.md"])
        return self.upstream.git("rev-parse", "v2")

    def entries(self):
        data = json.loads((self.root / "vendor" / "vendor.json").read_text(encoding="utf-8"))
        return data["vendored"]

    def files(self, folder="skills/demo"):
        base = self.root / folder
        return {p.relative_to(base).as_posix(): p.read_bytes() for p in sorted(base.rglob("*")) if p.is_file()}

    def tree_bytes(self):
        return {p.relative_to(self.root).as_posix(): p.read_bytes()
                for p in sorted(self.root.rglob("*")) if p.is_file()}

    def set_local_changes(self, changes):
        self.edit_entry(lambda entry: entry.__setitem__("localChanges", changes))

    def edit_entry(self, change):
        path = self.root / "vendor" / "vendor.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        change(data["vendored"][0])
        path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


class WhereItComesFrom(VendorCase):
    def test_cache_inside_the_repository_is_refused(self):
        self.added()
        self.env["AGENT_TOOLKIT_CACHE"] = str(self.root / ".cache")
        for argv in (["add", "other", "--source", str(self.upstream.path), "--subpath", "skills/demo",
                      "--commit", "v1", "--license", "MIT"], ["update", "demo", "--commit", "v1"]):
            with self.subTest(command=argv[0]):
                code, out, err = self.vendor(*argv)
                self.assertEqual(code, 2, out + err)
                self.assertIn("cache folder", err)

    def test_unpublished_commit_of_a_local_clone(self):
        commit = self.upstream.commit({"new.txt": "x"})
        self.upstream.git("update-ref", "refs/remotes/pr/1", commit)
        self.upstream.git("reset", "-q", "--hard", "v1")
        code, out, err = self.add(ref=commit)
        self.assertEqual(code, 3, out + err)
        self.assertIn("was not found", err)


class Add(VendorCase):
    def test_copies_files_and_writes_entry(self):
        out = self.added()
        self.assertEqual(sorted(self.files()), ["LICENSE", "SKILL.md", "references/keep.md", "references/old.md"])
        self.assertEqual(self.files()["references/keep.md"], b"# Keep\n\nLine one.\nLine two.\n")
        self.assertEqual(self.entries(), [{
            "name": "demo",
            "path": "skills/demo",
            "source": str(self.upstream.path),
            "subpath": "skills/demo",
            "commit": self.v1,
            "license": "MIT",
            "localChanges": [],
            "files": V1_FILES,
        }])
        self.assertIn("add skills/demo/references/keep.md", out)
        self.assertIn(self.v1[:7], out)

    def test_vendor_json_format(self):
        self.added()
        text = (self.root / "vendor" / "vendor.json").read_bytes().decode("utf-8")
        self.assertTrue(text.endswith("}\n"))
        self.assertNotIn("\r", text)
        self.assertIn('\n  "vendored": [\n', text)

    def test_keeps_existing_entries(self):
        self.added()
        code, out, err = self.add(name="other", subpath="skills/other")
        self.assertEqual(code, 0, out + err)
        self.assertEqual([e["name"] for e in self.entries()], ["demo", "other"])

    def test_custom_path(self):
        code, out, err = self.add("--path", "skills/demo-copy")
        self.assertEqual(code, 0, out + err)
        self.assertTrue((self.root / "skills/demo-copy/SKILL.md").is_file())
        self.assertEqual(self.entries()[0]["path"], "skills/demo-copy")

    def test_root_license_copied_and_reported(self):
        out = self.added()
        self.assertEqual(self.files()["LICENSE"], UPSTREAM_V1["LICENSE"].encode("utf-8"))
        self.assertIn('LICENSE: "MIT License"', out)

    def test_subpath_license_wins_over_root(self):
        self.upstream.commit({"skills/demo/LICENSE.md": "Apache License\n"}, "own license", tag="v1b")
        code, out, err = self.add(ref="v1b")
        self.assertEqual(code, 0, out + err)
        self.assertNotIn("LICENSE", self.files())
        self.assertIn("LICENSE.md", self.files())
        self.assertIn('LICENSE.md: "Apache License"', out)

    def test_warns_without_any_license(self):
        self.upstream.commit({}, "no license", tag="v1c", remove=["LICENSE"])
        code, out, err = self.add(ref="v1c")
        self.assertEqual(code, 0, out + err)
        self.assertIn("no license file", err)
        self.assertNotIn("LICENSE", self.files())

    def test_crlf_upstream_written_as_lf(self):
        self.upstream.commit({"skills/demo/references/keep.md": "# Keep\r\n\r\nCRLF.\r\n"}, "crlf", tag="v1d")
        code, out, err = self.add(ref="v1d")
        self.assertEqual(code, 0, out + err)
        self.assertEqual(self.files()["references/keep.md"], b"# Keep\n\nCRLF.\n")
        self.assertEqual(self.entries()[0]["files"]["references/keep.md"], sha("# Keep\n\nCRLF.\n"))

    def test_binary_file_hashed_byte_for_byte(self):
        blob = b"\0\r\n" + bytes(range(256))
        self.upstream.commit({"skills/demo/assets/logo.bin": blob}, "binary", tag="v1f")
        code, out, err = self.add(ref="v1f")
        self.assertEqual(code, 0, out + err)
        self.assertEqual(self.entries()[0]["files"]["assets/logo.bin"], sha(blob))

    def test_binary_file_copied_as_is(self):
        blob = bytes(range(256))
        self.upstream.commit({"skills/demo/assets/logo.bin": blob}, "binary", tag="v1e")
        code, out, err = self.add(ref="v1e")
        self.assertEqual(code, 0, out + err)
        self.assertEqual(self.files()["assets/logo.bin"], blob)

    def test_commit_id_ref(self):
        code, out, err = self.add(ref=self.v1)
        self.assertEqual(code, 0, out + err)
        self.assertEqual(self.entries()[0]["commit"], self.v1)

    def test_dry_run_writes_nothing(self):
        before = self.tree_bytes()
        code, out, err = self.add("--dry-run")
        self.assertEqual(code, 0, out + err)
        self.assertIn("add skills/demo/SKILL.md", out)
        self.assertIn("dry run; nothing was changed", out)
        self.assertEqual(self.tree_bytes(), before)


class AddRefusals(VendorCase):
    def assert_refused(self, result, code, *fragments):
        before = self.tree_bytes()
        exit_code, out, err = result()
        self.assertEqual(exit_code, code, out + err)
        for fragment in fragments:
            self.assertIn(fragment, err)
        self.assertEqual(self.tree_bytes(), before)

    def test_name_already_listed(self):
        self.added()
        self.assert_refused(lambda: self.add(), 2, "already vendored", "vendor update")

    def test_invalid_name(self):
        self.assert_refused(lambda: self.add(name="Demo_Skill"), 2, "Demo_Skill")

    def test_target_not_empty(self):
        (self.root / "skills/demo").mkdir(parents=True)
        (self.root / "skills/demo/SKILL.md").write_text("hand copy\n", encoding="utf-8")
        self.assert_refused(lambda: self.add(), 2, "skills/demo", "not empty")

    def test_subpath_missing(self):
        self.assert_refused(lambda: self.add(subpath="skills/nope"), 2, "skills/nope", self.v1[:7])

    def test_subpath_escapes(self):
        self.assert_refused(lambda: self.add(subpath="skills/../.."), 2, "subpath")

    def test_path_escapes(self):
        self.assert_refused(lambda: self.add("--path", "../outside"), 2, "inside the repository")

    def test_path_inside_git_folder(self):
        self.assert_refused(lambda: self.add("--path", ".git/hooks"), 2, ".git")

    def test_unknown_ref(self):
        self.assert_refused(lambda: self.add(ref="v9"), 3, "v9")

    def test_missing_required_option(self):
        code, out, err = self.vendor("add", "demo", "--source", str(self.upstream.path))
        self.assertEqual(code, 2, out + err)

    def test_not_a_toolkit_tree(self):
        other = self.make_tree({}, toolkit=False)
        code, out, err = self.cli(other, "vendor", "add", "demo", "--source", str(self.upstream.path),
                                  "--subpath", "skills/demo", "--commit", "v1", "--license", "MIT", env=self.env)
        self.assertEqual(code, 2, out + err)
        self.assertFalse((other / "skills").exists())

    def test_unknown_subcommand(self):
        code, out, err = self.vendor("remove", "demo")
        self.assertEqual(code, 2, out + err)
        self.assertIn("add", err)


class Update(VendorCase):
    def setUp(self):
        super().setUp()
        self.added()

    def test_new_commit(self):
        v2 = self.push_v2()
        code, out, err = self.vendor("update", "demo", "--commit", "v2")
        self.assertEqual(code, 0, out + err)
        self.assertEqual(sorted(self.files()), ["LICENSE", "SKILL.md", "references/keep.md", "references/new.md"])
        self.assertEqual(self.files()["references/keep.md"], V2_CHANGES["skills/demo/references/keep.md"].encode())
        self.assertEqual(self.entries()[0]["commit"], v2)
        self.assertEqual(self.entries()[0]["files"], {
            "LICENSE": V1_FILES["LICENSE"],
            "SKILL.md": V1_FILES["SKILL.md"],
            "references/keep.md": sha(V2_CHANGES["skills/demo/references/keep.md"]),
            "references/new.md": sha(V2_CHANGES["skills/demo/references/new.md"]),
        })
        self.assertIn("--- a/skills/demo/references/keep.md", out)
        self.assertIn("+++ b/skills/demo/references/keep.md", out)
        self.assertIn("-Line two.", out)
        self.assertIn("+Line 2, changed.", out)
        self.assertIn("add skills/demo/references/new.md", out)
        self.assertIn("remove skills/demo/references/old.md", out)
        self.assertIn("update skills/demo/references/keep.md", out)
        self.assertIn(f"{self.v1[:7]} -> {v2[:7]}", out)

    def test_keeps_other_fields_and_entries(self):
        path = self.root / "vendor" / "vendor.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        data["vendored"].append({"name": "x", "path": "skills/demo", "source": "s", "commit": "abcdef1",
                                 "license": "MIT", "localChanges": []})
        data["vendored"][0]["license"] = "MIT (checked)"
        path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        self.push_v2()
        code, out, err = self.vendor("update", "demo", "--commit", "v2")
        self.assertEqual(code, 0, out + err)
        entries = self.entries()
        self.assertEqual(entries[0]["license"], "MIT (checked)")
        self.assertEqual(entries[1]["commit"], "abcdef1")

    def test_already_current(self):
        before = self.tree_bytes()
        code, out, err = self.vendor("update", "demo", "--commit", "v1")
        self.assertEqual(code, 0, out + err)
        self.assertIn("nothing to change", out)
        self.assertEqual(self.tree_bytes(), before)

    def test_entry_without_hashes_gets_them(self):
        self.edit_entry(lambda entry: entry.pop("files"))
        before = self.files()
        code, out, err = self.vendor("update", "demo", "--commit", "v1")
        self.assertEqual(code, 0, out + err)
        self.assertEqual(self.entries()[0]["files"], V1_FILES)
        self.assertEqual(self.files(), before)
        self.assertNotIn("nothing to change", out)
        self.assertIn("file hashes", out)

    def test_dry_run_without_hashes_writes_nothing(self):
        self.edit_entry(lambda entry: entry.pop("files"))
        before = self.tree_bytes()
        code, out, err = self.vendor("update", "demo", "--commit", "v1", "--dry-run")
        self.assertEqual(code, 0, out + err)
        self.assertIn("file hashes", out)
        self.assertEqual(self.tree_bytes(), before)

    def test_hand_edit_restored(self):
        (self.root / "skills/demo/references/keep.md").write_text("# Keep\n\nEdited.\n", encoding="utf-8")
        code, out, err = self.vendor("update", "demo", "--commit", "v1")
        self.assertEqual(code, 0, out + err)
        self.assertIn("-Edited.", out)
        self.assertEqual(self.files()["references/keep.md"], UPSTREAM_V1["skills/demo/references/keep.md"].encode())
        self.assertEqual(self.entries()[0]["files"], V1_FILES)

    def test_extra_local_file_removed(self):
        (self.root / "skills/demo/stray.md").write_text("# Stray\n", encoding="utf-8")
        code, out, err = self.vendor("update", "demo", "--commit", "v1")
        self.assertEqual(code, 0, out + err)
        self.assertIn("remove skills/demo/stray.md", out)
        self.assertFalse((self.root / "skills/demo/stray.md").exists())

    def test_empty_folders_pruned(self):
        self.upstream.commit({}, "drop references", tag="v3", remove=["skills/demo/references"])
        code, out, err = self.vendor("update", "demo", "--commit", "v3")
        self.assertEqual(code, 0, out + err)
        self.assertFalse((self.root / "skills/demo/references").exists())

    def test_unknown_name(self):
        code, out, err = self.vendor("update", "nope", "--commit", "v1")
        self.assertEqual(code, 2, out + err)
        self.assertIn("demo", err)

    def test_no_vendor_json(self):
        (self.root / "vendor" / "vendor.json").unlink()
        code, out, err = self.vendor("update", "demo", "--commit", "v1")
        self.assertEqual(code, 2, out + err)

    def test_dry_run(self):
        self.push_v2()
        before = self.tree_bytes()
        code, out, err = self.vendor("update", "demo", "--commit", "v2", "--dry-run")
        self.assertEqual(code, 0, out + err)
        self.assertIn("+Line 2, changed.", out)
        self.assertIn("dry run; nothing was changed", out)
        self.assertEqual(self.tree_bytes(), before)

    def test_local_changes_refused(self):
        self.set_local_changes(["shortened the description"])
        self.push_v2()
        before = self.tree_bytes()
        code, out, err = self.vendor("update", "demo", "--commit", "v2")
        self.assertEqual(code, 1, out + err)
        self.assertIn("shortened the description", out + err)
        self.assertIn("--force", out + err)
        self.assertEqual(self.tree_bytes(), before)

    def test_local_changes_forced(self):
        self.set_local_changes(["shortened the description"])
        v2 = self.push_v2()
        code, out, err = self.vendor("update", "demo", "--commit", "v2", "--force")
        self.assertEqual(code, 0, out + err)
        self.assertEqual(self.entries()[0]["localChanges"], [])
        self.assertEqual(self.entries()[0]["commit"], v2)
        self.assertIn("shortened the description", out + err)


class Record(VendorCase):
    EDITED = "# Keep\n\nShortened.\n"

    def setUp(self):
        super().setUp()
        self.added()

    def edit(self):
        (self.root / "skills/demo/references/keep.md").write_text(self.EDITED, encoding="utf-8", newline="\n")

    def test_listed_change_is_recorded(self):
        self.edit()
        (self.root / "skills/demo/references/extra.md").write_text("# Extra\n", encoding="utf-8", newline="\n")
        (self.root / "skills/demo/references/old.md").unlink()
        self.set_local_changes(["shortened keep.md"])
        code, out, err = self.vendor("record", "demo")
        self.assertEqual(code, 0, out + err)
        files = self.entries()[0]["files"]
        self.assertEqual(files["references/keep.md"], sha(self.EDITED))
        self.assertEqual(files["references/extra.md"], sha("# Extra\n"))
        self.assertNotIn("references/old.md", files)
        self.assertEqual(self.entries()[0]["localChanges"], ["shortened keep.md"])
        self.assertIn("update skills/demo/references/keep.md", out)
        self.assertIn("add skills/demo/references/extra.md", out)
        self.assertIn("remove skills/demo/references/old.md", out)

    def test_hidden_file_counts(self):
        (self.root / "skills/demo/.hidden").write_text("x\n", encoding="utf-8", newline="\n")
        self.set_local_changes(["added .hidden"])
        code, out, err = self.vendor("record", "demo")
        self.assertEqual(code, 0, out + err)
        self.assertIn("add skills/demo/.hidden", out)
        self.assertIn(".hidden", self.entries()[0]["files"])

    def test_later_edit_needs_a_new_listing(self):
        self.edit()
        self.set_local_changes(["shortened keep.md"])
        code, out, err = self.vendor("record", "demo")
        self.assertEqual(code, 0, out + err)
        self.assertEqual(self.entries()[0]["recordedLocalChanges"], ["shortened keep.md"])
        (self.root / "skills/demo/SKILL.md").write_text("edited\n", encoding="utf-8", newline="\n")
        before = self.tree_bytes()
        code, out, err = self.vendor("record", "demo")
        self.assertEqual(code, 1, out + err)
        self.assertIn("skills/demo/SKILL.md", out + err)
        self.assertIn("localChanges", out + err)
        self.assertEqual(self.tree_bytes(), before)
        self.set_local_changes(["shortened keep.md", "rewrote SKILL.md"])
        code, out, err = self.vendor("record", "demo")
        self.assertEqual(code, 0, out + err)
        self.assertEqual(self.entries()[0]["recordedLocalChanges"], ["shortened keep.md", "rewrote SKILL.md"])

    def test_update_clears_the_recorded_listing(self):
        self.edit()
        self.set_local_changes(["shortened keep.md"])
        self.vendor("record", "demo")
        code, out, err = self.vendor("update", "demo", "--commit", "v1", "--force")
        self.assertEqual(code, 0, out + err)
        self.assertNotIn("recordedLocalChanges", self.entries()[0])

    def test_unlisted_change_is_refused(self):
        self.edit()
        before = self.tree_bytes()
        code, out, err = self.vendor("record", "demo")
        self.assertEqual(code, 1, out + err)
        self.assertIn("skills/demo/references/keep.md", out + err)
        self.assertIn("localChanges", out + err)
        self.assertEqual(self.tree_bytes(), before)

    def test_nothing_to_record(self):
        before = self.tree_bytes()
        code, out, err = self.vendor("record", "demo")
        self.assertEqual(code, 0, out + err)
        self.assertIn("nothing to record", out)
        self.assertEqual(self.tree_bytes(), before)

    def test_crlf_copy_is_not_a_change(self):
        path = self.root / "skills/demo/references/keep.md"
        path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
        code, out, err = self.vendor("record", "demo")
        self.assertEqual(code, 0, out + err)
        self.assertIn("nothing to record", out)

    def test_record_unknown_name(self):
        code, out, err = self.vendor("record", "nope")
        self.assertEqual(code, 2, out + err)
        self.assertIn("demo", err)

    def test_record_help(self):
        code, out, err = self.vendor("record", "--help")
        self.assertEqual(code, 0, out + err)
        self.assertIn("usage: agent-toolkit vendor record", out)


if __name__ == "__main__":
    unittest.main()
