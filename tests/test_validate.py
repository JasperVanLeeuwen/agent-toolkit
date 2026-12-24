import hashlib
import json
import unittest

from tests.fixtures import GOOD_DESCRIPTION, TOOLKIT_PYPROJECT, TreeCase, skill_md
from tests.helpers import REPO_ROOT

GOOD_ROLE = "---\nname: reviewer\ndescription: Reviews a change before merge. Use when a branch is ready for review.\n---\n# Reviewer\n"


class ValidateCase(TreeCase):
    def validate(self, files, *args, toolkit=True):
        root = self.make_tree(files, toolkit=toolkit)
        return self.cli(root, "validate", *args)

    def assertProblem(self, out, path, severity, text):
        lines = [line for line in out.splitlines() if line.startswith(path) and f": {severity}: " in line]
        self.assertTrue(any(text in line for line in lines), f"no {severity} for {path} containing {text!r} in:\n{out}")

    def assertClean(self, files):
        code, out, err = self.validate(files, "--strict")
        self.assertEqual(code, 0, out + err)


class Reporting(ValidateCase):
    def test_clean_tree_prints_summary_and_exits_0(self):
        code, out, err = self.validate({"skills/c4/SKILL.md": skill_md("c4"), "roles/reviewer.md": GOOD_ROLE})
        self.assertEqual(code, 0, out + err)
        self.assertIn("1 skill", out)
        self.assertIn("1 role", out)

    def test_empty_toolkit_is_clean(self):
        code, out, err = self.validate({})
        self.assertEqual(code, 0, out + err)

    def test_not_a_toolkit_tree_exits_2(self):
        code, out, err = self.validate({"pyproject.toml": '[project]\nname = "web-app"\n'}, toolkit=False)
        self.assertEqual(code, 2)
        self.assertIn("not the agent-toolkit repository", err)

    def test_no_pyproject_exits_2(self):
        code, _, err = self.validate({}, toolkit=False)
        self.assertEqual(code, 2)
        self.assertIn("not the agent-toolkit repository", err)

    def test_warnings_pass_unless_strict(self):
        files = {"skills/c4/SKILL.md": skill_md("c4", description="Draws diagrams when asked.")}
        code, out, _ = self.validate(files)
        self.assertEqual(code, 0)
        self.assertProblem(out, "skills/c4/SKILL.md", "warning", "too short")
        code, _, err = self.validate(files, "--strict")
        self.assertEqual(code, 1)
        self.assertIn("1 warning", err)

    def test_errors_fail_and_lines_have_path_line_severity(self):
        files = {"skills/c4/SKILL.md": skill_md("c4", extra="metadata: &a x")}
        code, out, err = self.validate(files)
        self.assertEqual(code, 1)
        self.assertRegex(out, r"(?m)^skills/c4/SKILL\.md:4: error: .*anchor")
        self.assertIn("1 error", err)

    def test_root_option(self):
        root = self.make_tree({"skills/c4/SKILL.md": skill_md("c4")})
        elsewhere = self.make_tree({}, toolkit=False)
        code, out, err = self.cli(elsewhere, "validate", "--root", str(root))
        self.assertEqual(code, 0, out + err)
        self.assertIn("1 skill", out)

    def test_unknown_option_is_usage_error(self):
        code, _, err = self.validate({}, "--frobnicate")
        self.assertEqual(code, 2)
        self.assertIn("--frobnicate", err)

    def test_listed_in_help(self):
        root = self.make_tree({})
        _, out, _ = self.cli(root, "--help")
        self.assertRegex(out, r"(?m)^\s+validate\s+\S")


class Skills(ValidateCase):
    def test_name_must_match_folder(self):
        _, out, _ = self.validate({"skills/pdf-tools/SKILL.md": skill_md("pdf")})
        self.assertProblem(out, "skills/pdf-tools/SKILL.md", "error", 'must equal the folder name "pdf-tools"')

    def test_name_rules(self):
        for bad in ("PDF--tools", "-pdf", "pdf-", "pdf--tools", "pdf_tools", "a" * 65):
            with self.subTest(name=bad):
                _, out, _ = self.validate({f"skills/{bad}/SKILL.md": skill_md(bad)})
                self.assertProblem(out, f"skills/{bad}/SKILL.md", "error", "lowercase letters, digits and single hyphens")

    def test_missing_name_and_description(self):
        _, out, _ = self.validate({"skills/x/SKILL.md": "---\nlicense: MIT\n---\nbody\n"})
        self.assertProblem(out, "skills/x/SKILL.md", "error", "missing required field \"name\"")
        self.assertProblem(out, "skills/x/SKILL.md", "error", "missing required field \"description\"")

    def test_description_too_long(self):
        _, out, _ = self.validate({"skills/x/SKILL.md": skill_md("x", description="when " + "a" * 1020)})
        self.assertProblem(out, "skills/x/SKILL.md", "error", "at most 1024 characters")

    def test_non_string_fields(self):
        _, out, _ = self.validate({"skills/x/SKILL.md": skill_md("x", extra="license: true\nallowed-tools: [Read]")})
        self.assertProblem(out, "skills/x/SKILL.md", "error", '"license" must be a string')
        self.assertProblem(out, "skills/x/SKILL.md", "error", '"allowed-tools" must be a string')

    def test_compatibility_length(self):
        _, out, _ = self.validate({"skills/x/SKILL.md": skill_md("x", extra="compatibility: " + "c" * 501)})
        self.assertProblem(out, "skills/x/SKILL.md", "error", "at most 500 characters")

    def test_metadata_must_map_strings_to_strings(self):
        _, out, _ = self.validate({"skills/x/SKILL.md": skill_md("x", extra="metadata:\n  version: 1.0\n  internal: true")})
        self.assertProblem(out, "skills/x/SKILL.md", "error", 'metadata "internal" must be a string')
        self.assertNotIn('metadata "version"', out)
        _, out, _ = self.validate({"skills/x/SKILL.md": skill_md("x", extra="metadata: plain")})
        self.assertProblem(out, "skills/x/SKILL.md", "error", '"metadata" must be a map')

    def test_folder_without_skill_md(self):
        _, out, _ = self.validate({"skills/empty/README.md": "x"})
        self.assertProblem(out, "skills/empty", "error", "no SKILL.md")

    def test_skill_md_without_frontmatter(self):
        _, out, _ = self.validate({"skills/x/SKILL.md": "# Just markdown\n"})
        self.assertProblem(out, "skills/x/SKILL.md", "error", "must start with YAML frontmatter")

    def test_loose_file_in_skills(self):
        _, out, _ = self.validate({"skills/notes.md": "x"})
        self.assertProblem(out, "skills/notes.md", "error", "only skill folders")

    def test_short_description_without_when(self):
        _, out, _ = self.validate({"skills/x/SKILL.md": skill_md("x", description="Helps with PDFs.")})
        self.assertProblem(out, "skills/x/SKILL.md", "warning", "too short")
        self.assertProblem(out, "skills/x/SKILL.md", "warning", "when to use")

    def test_unknown_field_warns(self):
        _, out, _ = self.validate({"skills/x/SKILL.md": skill_md("x", extra="disable-model-invocation: true")})
        self.assertProblem(out, "skills/x/SKILL.md", "warning", '"disable-model-invocation" is not part of the Agent Skills specification')

    def test_long_skill_md_warns(self):
        _, out, _ = self.validate({"skills/x/SKILL.md": skill_md("x", body="line\n" * 501)})
        self.assertProblem(out, "skills/x/SKILL.md", "warning", "500 lines")

    def test_all_specification_fields_are_clean(self):
        extra = 'license: MIT\ncompatibility: Needs git.\nallowed-tools: Bash(git:*) Read\nmetadata:\n  author: someone\n  version: "1.0"'
        self.assertClean({"skills/x/SKILL.md": skill_md("x", extra=extra)})

    def test_crlf_skill_is_clean(self):
        self.assertClean({"skills/x/SKILL.md": skill_md("x").replace("\n", "\r\n")})


class Roles(ValidateCase):
    def test_role_without_frontmatter(self):
        _, out, _ = self.validate({"roles/reviewer.md": "# Reviewer\n"})
        self.assertProblem(out, "roles/reviewer.md", "error", "need frontmatter with name and description")

    def test_role_name_must_match_file(self):
        _, out, _ = self.validate({"roles/planner.md": GOOD_ROLE})
        self.assertProblem(out, "roles/planner.md", "error", 'must equal the file name "planner"')

    def test_role_description_quality(self):
        _, out, _ = self.validate({"roles/reviewer.md": "---\nname: reviewer\ndescription: Reviews.\n---\n"})
        self.assertProblem(out, "roles/reviewer.md", "warning", "too short")

    def test_role_tool_specific_fields_do_not_warn(self):
        role = GOOD_ROLE.replace("---\n# Reviewer", "tools: Read, Grep\n---\n# Reviewer")
        self.assertClean({"roles/reviewer.md": role})


class OpenSpecExclusion(ValidateCase):
    MESSAGE = "OpenSpec skills are managed by `openspec update`"

    def test_openspec_folder_and_name(self):
        _, out, _ = self.validate({"skills/openspec-propose/SKILL.md": skill_md("openspec-propose")})
        self.assertProblem(out, "skills/openspec-propose", "error", self.MESSAGE)

    def test_bare_openspec_name(self):
        _, out, _ = self.validate({"skills/openspec/SKILL.md": skill_md("openspec")})
        self.assertProblem(out, "skills/openspec", "error", self.MESSAGE)

    def test_renamed_skill_with_openspec_author(self):
        _, out, _ = self.validate({"skills/propose-change/SKILL.md": skill_md("propose-change", extra="metadata:\n  author: openspec")})
        self.assertProblem(out, "skills/propose-change", "error", self.MESSAGE)

    def test_other_authors_are_fine(self):
        self.assertClean({"skills/c4/SKILL.md": skill_md("c4", extra="metadata:\n  author: softaworks")})


class Links(ValidateCase):
    def test_valid_links_inside_skill(self):
        body = "See [guide](references/guide.md#part), [dir](references/), [web](https://x.y) and [top](#skill).\n"
        self.assertClean({
            "skills/x/SKILL.md": skill_md("x", body=body),
            "skills/x/references/guide.md": "Back to [skill](../SKILL.md).\n",
        })

    def test_broken_link(self):
        _, out, _ = self.validate({"skills/x/SKILL.md": skill_md("x", body="\n\n[m](references/missing.md)\n")})
        self.assertProblem(out, "skills/x/SKILL.md:7", "error", "references/missing.md")

    def test_link_escaping_skill(self):
        files = {
            "skills/x/SKILL.md": skill_md("x", body="[o](../other/SKILL.md)\n"),
            "skills/other/SKILL.md": skill_md("other"),
        }
        _, out, _ = self.validate(files)
        self.assertProblem(out, "skills/x/SKILL.md", "error", "must stay inside the skill")

    def test_absolute_path_link(self):
        _, out, _ = self.validate({"skills/x/SKILL.md": skill_md("x", body="[a](/etc/passwd)\n")})
        self.assertProblem(out, "skills/x/SKILL.md", "error", "must stay inside the skill")

    def test_links_in_reference_files_are_checked(self):
        files = {"skills/x/SKILL.md": skill_md("x"), "skills/x/references/a.md": "[b](b.md)\n"}
        _, out, _ = self.validate(files)
        self.assertProblem(out, "skills/x/references/a.md:1", "error", "b.md")

    def test_code_examples_are_not_links(self):
        self.assertClean({"skills/x/SKILL.md": skill_md("x", body="```\n[x](nowhere.md)\n```\nand `[y](nope.md)`\n")})

    def test_relative_link_in_instruction_fragment(self):
        _, out, _ = self.validate({"instructions/git.md": "# Git\n\nSee [branches](docs/branches.md).\n"})
        self.assertProblem(out, "instructions/git.md:3", "error", "merged into a consumer's AGENTS.md")

    def test_absolute_links_in_fragments_are_fine(self):
        self.assertClean({"instructions/core.md": "## Core\n",
                          "instructions/git.md": "# Git\n\nSee [docs](https://git-scm.com/docs) and `docs/architecture/`.\n"})

    def test_relative_link_in_role(self):
        role = GOOD_ROLE + "\nSee [workflow](../instructions/workflow.md).\n"
        _, out, _ = self.validate({"roles/reviewer.md": role})
        self.assertProblem(out, "roles/reviewer.md", "error", "relative link")


class StandardLibraryOnly(ValidateCase):
    def test_declared_dependency(self):
        pyproject = TOOLKIT_PYPROJECT.replace("dependencies = []", 'dependencies = ["requests"]')
        _, out, _ = self.validate({"pyproject.toml": pyproject})
        self.assertProblem(out, "pyproject.toml", "error", "only the standard library")

    def test_optional_and_grouped_dependencies(self):
        pyproject = TOOLKIT_PYPROJECT + '\n[project.optional-dependencies]\ndev = ["pytest"]\n\n[dependency-groups]\ntest = ["pytest"]\n'
        _, out, _ = self.validate({"pyproject.toml": pyproject})
        self.assertProblem(out, "pyproject.toml", "error", "optional-dependencies")
        self.assertProblem(out, "pyproject.toml", "error", "dependency-groups")

    def test_requirement_and_lock_files(self):
        files = {name: "" for name in ("requirements.txt", "requirements-dev.txt", "Pipfile", "Pipfile.lock", "poetry.lock", "uv.lock")}
        _, out, _ = self.validate(files)
        for name in files:
            self.assertProblem(out, name, "error", "only the standard library")

    def test_third_party_import(self):
        _, out, _ = self.validate({"agent_toolkit/install.py": "import os\n\nimport yaml\n"})
        self.assertProblem(out, "agent_toolkit/install.py:3", "error", '"yaml"')

    def test_from_import_of_third_party(self):
        _, out, _ = self.validate({"tests/test_x.py": "from requests.adapters import HTTPAdapter\n"})
        self.assertProblem(out, "tests/test_x.py:1", "error", '"requests"')

    def test_allowed_imports(self):
        source = "from __future__ import annotations\nimport os.path\nfrom . import sibling\nfrom .cli import run\nimport agent_toolkit.cli\nfrom tests.helpers import REPO_ROOT\n"
        self.assertClean({"agent_toolkit/x.py": source})

    def test_unparseable_python(self):
        _, out, _ = self.validate({"agent_toolkit/broken.py": "def broken(:\n"})
        self.assertProblem(out, "agent_toolkit/broken.py:1", "error", "does not parse")

    def test_hidden_folders_are_skipped(self):
        self.assertClean({".venv/lib/thing.py": "import numpy\n", ".git/hooks/x.py": "import yaml\n"})


class Vendored(ValidateCase):
    ENTRY = {
        "name": "c4-architecture",
        "path": "skills/c4-architecture",
        "source": "https://github.com/softaworks/agent-toolkit",
        "subpath": "skills/c4-architecture",
        "commit": "3027f20",
        "license": "MIT",
        "localChanges": [],
        "files": "AUTO",  # replaced by the hashes of the files as the test passes them to validate
    }
    FOLDER = "skills/c4-architecture/"

    def hashes(self, files):
        """The `files` map for the folder as `files` holds it, text hashed with LF line endings."""
        result = {}
        for path, content in sorted(files.items()):
            if path.startswith(self.FOLDER):
                data = content.encode("utf-8") if isinstance(content, str) else content
                result[path[len(self.FOLDER):]] = "sha256:" + hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()
        return result

    def validate(self, files, *args, toolkit=True):
        """Fills in `"files": "AUTO"` with the hashes of the folder as passed, then validates."""
        files = dict(files)
        if '"AUTO"' in files.get("vendor/vendor.json", ""):
            data = json.loads(files["vendor/vendor.json"])
            for entry in data["vendored"]:
                if entry.get("files") == "AUTO":
                    entry["files"] = self.hashes(files)
            files["vendor/vendor.json"] = json.dumps(data, indent=2)
        return super().validate(files, *args, toolkit=toolkit)

    def edited(self, changes, entry=None):
        """Validates the folder recorded as `vendor_files` makes it, then changed by `changes`.

        `changes` maps a path under FOLDER to its new content, or to None to remove it.
        """
        files = self.vendor_files([dict(entry or self.ENTRY, files="AUTO")])
        data = json.loads(files["vendor/vendor.json"])
        data["vendored"][0]["files"] = self.hashes(files)
        files["vendor/vendor.json"] = json.dumps(data, indent=2)
        for path, content in changes.items():
            if content is None:
                del files[self.FOLDER + path]
            else:
                files[self.FOLDER + path] = content
        return super().validate(files)

    def vendor_files(self, entries):
        return {
            "skills/c4-architecture/SKILL.md": skill_md("c4-architecture"),
            "skills/c4-architecture/LICENSE": "MIT License\n",
            "vendor/vendor.json": json.dumps({"vendored": entries}, indent=2),
        }

    def test_license_file_names(self):
        for name in ("LICENSE", "LICENSE.md", "licence.txt", "COPYING", "LICENSE-MIT"):
            with self.subTest(name=name):
                files = self.vendor_files([self.ENTRY])
                del files["skills/c4-architecture/LICENSE"]
                files[f"skills/c4-architecture/{name}"] = "MIT License\n"
                self.assertClean(files)

    def test_missing_license_file(self):
        files = self.vendor_files([self.ENTRY])
        del files["skills/c4-architecture/LICENSE"]
        _, out, _ = self.validate(files)
        self.assertProblem(out, "vendor/vendor.json", "error", "license file")
        self.assertProblem(out, "vendor/vendor.json", "error", "vendor update c4-architecture")

    def test_license_in_subfolder_does_not_count(self):
        files = self.vendor_files([self.ENTRY])
        del files["skills/c4-architecture/LICENSE"]
        files["skills/c4-architecture/references/LICENSE"] = "MIT License\n"
        _, out, _ = self.validate(files)
        self.assertProblem(out, "vendor/vendor.json", "error", "license file")

    def test_valid_entry(self):
        self.assertClean(self.vendor_files([self.ENTRY]))

    def test_missing_fields(self):
        for field in ("name", "path", "source", "commit", "license", "localChanges", "files"):
            with self.subTest(field=field):
                entry = {k: v for k, v in self.ENTRY.items() if k != field}
                _, out, _ = self.validate(self.vendor_files([entry]))
                self.assertProblem(out, "vendor/vendor.json", "error", f'"{field}"')

    def test_missing_files_says_to_run_vendor_update(self):
        entry = {k: v for k, v in self.ENTRY.items() if k != "files"}
        _, out, _ = self.validate(self.vendor_files([entry]))
        self.assertProblem(out, "vendor/vendor.json", "error", "vendor update c4-architecture --commit 3027f20")

    def test_missing_files_with_local_changes_says_to_run_vendor_record(self):
        entry = {k: v for k, v in self.ENTRY.items() if k != "files"}
        entry["localChanges"] = ["shortened the description"]
        _, out, _ = self.validate(self.vendor_files([entry]))
        self.assertProblem(out, "vendor/vendor.json", "error", "vendor record c4-architecture")
        lines = [line for line in out.splitlines() if '"files"' in line]
        self.assertFalse(any("vendor update" in line for line in lines), out)

    def test_recorded_local_changes_must_be_a_list_of_strings(self):
        _, out, _ = self.validate(self.vendor_files([dict(self.ENTRY, recordedLocalChanges="x")]))
        self.assertProblem(out, "vendor/vendor.json", "error", '"recordedLocalChanges"')

    def test_hidden_file_counts(self):
        _, out, _ = self.edited({".hidden": "x\n"})
        self.assertProblem(out, "vendor/vendor.json", "error", "added skills/c4-architecture/.hidden")

    def test_malformed_files(self):
        for files in ([], {"SKILL.md": "abc"}, {"SKILL.md": "sha256:" + "A" * 64}, {"SKILL.md": 1}):
            with self.subTest(files=files):
                _, out, _ = self.validate(self.vendor_files([dict(self.ENTRY, files=files)]))
                self.assertProblem(out, "vendor/vendor.json", "error", '"files"')

    def test_edited_file_without_local_changes(self):
        code, out, _ = self.edited({"SKILL.md": "edited\n"})
        self.assertEqual(code, 1, out)
        self.assertProblem(out, "vendor/vendor.json", "error", "changed skills/c4-architecture/SKILL.md")
        self.assertProblem(out, "vendor/vendor.json", "error", "vendor update c4-architecture --commit 3027f20")
        self.assertProblem(out, "vendor/vendor.json", "error", "vendor record c4-architecture")

    def test_added_and_removed_files(self):
        _, out, _ = self.edited({"references/new.md": "# New\n", "LICENSE": None})
        self.assertProblem(out, "vendor/vendor.json", "error", "added skills/c4-architecture/references/new.md")
        self.assertProblem(out, "vendor/vendor.json", "error", "removed skills/c4-architecture/LICENSE")

    def test_edit_after_a_recorded_change(self):
        entry = dict(self.ENTRY, localChanges=["shortened the description"])
        _, out, _ = self.edited({"SKILL.md": "edited again\n"}, entry)
        self.assertProblem(out, "vendor/vendor.json", "error", "changed skills/c4-architecture/SKILL.md")
        self.assertProblem(out, "vendor/vendor.json", "error", "vendor record c4-architecture")
        lines = [line for line in out.splitlines() if "SKILL.md" in line]
        self.assertFalse(any("vendor update" in line for line in lines), out)

    def test_crlf_copy_is_clean(self):
        files = self.vendor_files([self.ENTRY])
        for name in ("SKILL.md", "LICENSE"):
            files[self.FOLDER + name] = files[self.FOLDER + name].replace("\n", "\r\n").encode("utf-8")
        code, out, err = self.validate(files, "--strict")
        self.assertEqual(code, 0, out + err)

    def test_bad_commit(self):
        _, out, _ = self.validate(self.vendor_files([dict(self.ENTRY, commit="main")]))
        self.assertProblem(out, "vendor/vendor.json", "error", "commit")

    def test_missing_path(self):
        _, out, _ = self.validate(self.vendor_files([dict(self.ENTRY, path="skills/gone")]))
        self.assertProblem(out, "vendor/vendor.json", "error", "skills/gone")

    def test_path_outside_repo(self):
        _, out, _ = self.validate(self.vendor_files([dict(self.ENTRY, path="../elsewhere")]))
        self.assertProblem(out, "vendor/vendor.json", "error", "inside the repository")

    def test_malformed_json(self):
        _, out, _ = self.validate({"vendor/vendor.json": '{"vendored": [\n  {"name": }\n]}'})
        self.assertProblem(out, "vendor/vendor.json:2", "error", "not valid JSON")

    def test_wrong_shape(self):
        _, out, _ = self.validate({"vendor/vendor.json": "[]"})
        self.assertProblem(out, "vendor/vendor.json", "error", '"vendored" list')


class CoreFragment(ValidateCase):
    def test_core_present(self):
        self.assertClean({"instructions/core.md": "## Core\n", "instructions/workflow.md": "## Workflow\n"})

    def test_core_missing(self):
        _, out, _ = self.validate({"instructions/workflow.md": "## Workflow\n"})
        self.assertProblem(out, "instructions", "error", "instructions/core.md")

    def test_no_instructions_no_error(self):
        self.assertClean({})


TEMPLATE_OK = "# Repo\n\n<!-- agent-toolkit:begin -->\n<!-- agent-toolkit:end -->\n"


def manifest_template(**changes):
    data = {"source": "https://example.invalid/toolkit.git", "ref": "v0.0.0", "instructions": ["core"],
            "skills": ["c4-architecture"], "roles": ["reviewer"], "mcp": [], "targets": ["agents", "claude"]}
    data.update(changes)
    return json.dumps(data, indent=2) + "\n"


class Templates(ValidateCase):
    CONTENT = {
        "instructions/core.md": "## Core\n",
        "skills/c4-architecture/SKILL.md": skill_md("c4-architecture"),
        "roles/reviewer.md": GOOD_ROLE,
    }

    def files(self, **extra):
        return dict(self.CONTENT, **extra)

    def test_good_templates(self):
        self.assertClean(self.files(**{"templates/consumer/AGENTS.md": TEMPLATE_OK,
                                        "templates/consumer/toolkit.json": manifest_template()}))

    def test_agents_template_without_markers(self):
        _, out, _ = self.validate(self.files(**{"templates/consumer/AGENTS.md": "# Repo\n"}))
        self.assertProblem(out, "templates/consumer/AGENTS.md", "error", "agent-toolkit:begin")

    def test_agents_template_with_unbalanced_markers(self):
        text = "# Repo\n<!-- agent-toolkit:begin -->\n<!-- agent-toolkit:begin -->\n<!-- agent-toolkit:end -->\n"
        _, out, _ = self.validate(self.files(**{"templates/consumer/AGENTS.md": text}))
        self.assertProblem(out, "templates/consumer/AGENTS.md", "error", "agent-toolkit:begin")

    def test_manifest_template_does_not_load(self):
        _, out, _ = self.validate(self.files(**{"templates/consumer/toolkit.json": manifest_template(extra=1)}))
        self.assertProblem(out, "templates/consumer/toolkit.json", "error", "unknown key")

    def test_manifest_template_selects_missing_content(self):
        for key, value, missing in (("skills", ["c4-architecture", "nope"], "nope"),
                                    ("roles", ["ghost"], "ghost"),
                                    ("instructions", ["core", "absent"], "absent")):
            with self.subTest(key=key):
                text = manifest_template(**{key: value})
                _, out, _ = self.validate(self.files(**{"templates/consumer/toolkit.json": text}))
                self.assertProblem(out, "templates/consumer/toolkit.json", "error", missing)

    def test_manifest_template_pins_another_release(self):
        files = self.files(**{"templates/consumer/toolkit.json": manifest_template(ref="v0.1.0"),
                              "pyproject.toml": TOOLKIT_PYPROJECT.replace('"0.0.0"', '"0.2.0"')})
        code, out, _ = self.validate(files)
        self.assertEqual(code, 1, out)
        self.assertProblem(out, "templates/consumer/toolkit.json", "error", "v0.1.0")
        self.assertProblem(out, "templates/consumer/toolkit.json", "error", "v0.2.0")

    def test_manifest_template_pins_a_branch(self):
        _, out, _ = self.validate(self.files(**{"templates/consumer/toolkit.json": manifest_template(ref="main")}))
        self.assertProblem(out, "templates/consumer/toolkit.json", "error", "v0.0.0")

    def test_manifest_template_pins_this_release(self):
        files = self.files(**{"templates/consumer/toolkit.json": manifest_template(ref="v0.2.0"),
                              "pyproject.toml": TOOLKIT_PYPROJECT.replace('"0.0.0"', '"0.2.0"')})
        self.assertClean(files)


class ClaudePlugin(ValidateCase):
    def plugin_tree(self, extra=""):
        from tests.test_generate import PYPROJECT, role

        root = self.make_tree({"skills/c4-architecture/SKILL.md": skill_md("c4-architecture"),
                               "roles/reviewer.md": role("reviewer"),
                               "adapters/claude/README.md": ADAPTER_README})
        (root / "pyproject.toml").write_text(PYPROJECT + extra, encoding="utf-8", newline="\n")
        code, out, err = self.cli(root, "generate")
        self.assertEqual(code, 0, out + err)
        return root

    def run_validate(self, root):
        return self.cli(root, "validate", "--strict")

    def test_current_files_pass(self):
        code, out, err = self.run_validate(self.plugin_tree())
        self.assertEqual(code, 0, out + err)

    def test_stale_plugin_manifest(self):
        from tests.test_generate import role

        root = self.plugin_tree()
        (root / "roles/tester.md").write_text(role("tester"), encoding="utf-8")
        code, out, _ = self.run_validate(root)
        self.assertEqual(code, 1)
        self.assertProblem(out, ".claude-plugin/plugin.json", "error", "run `generate`")

    def test_missing_generated_file(self):
        root = self.plugin_tree()
        (root / "adapters/claude/settings.json").unlink()
        _, out, _ = self.run_validate(root)
        self.assertProblem(out, "adapters/claude/settings.json", "error", "run `generate`")

    def test_recommended_only_snippet_missing_or_stale(self):
        from tests.test_generate import recommended

        root = self.plugin_tree(recommended())
        path = root / "adapters/claude/settings-recommended.json"
        for damage in ("delete", "edit"):
            with self.subTest(damage=damage):
                self.assertEqual(self.cli(root, "generate")[0], 0)
                if damage == "delete":
                    path.unlink()
                else:
                    path.write_text("{}\n", encoding="utf-8", newline="\n")
                code, out, _ = self.run_validate(root)
                self.assertEqual(code, 1)
                self.assertProblem(out, "adapters/claude/settings-recommended.json", "error", "run `generate`")

    def test_leftover_recommended_only_snippet(self):
        root = self.plugin_tree()  # nothing recommended
        path = root / "adapters/claude/settings-recommended.json"
        path.write_text("{}\n", encoding="utf-8", newline="\n")
        code, out, _ = self.run_validate(root)
        self.assertEqual(code, 1)
        self.assertProblem(out, "adapters/claude/settings-recommended.json", "error", "no longer generated")

    def test_crlf_copy_is_current(self):
        root = self.plugin_tree()
        path = root / ".claude-plugin/marketplace.json"
        path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
        code, out, err = self.run_validate(root)
        self.assertEqual(code, 0, out + err)

    def test_plugin_folder_without_settings_table(self):
        _, out, _ = self.validate({".claude-plugin/marketplace.json": "{}\n"})
        self.assertProblem(out, "pyproject.toml", "error", "[tool.agent-toolkit.claude]")


class PluginRootReserved(ValidateCase):
    def test_each_reserved_path(self):
        for name in ("hooks/hooks.json", "commands/x.md", "agents/x.md", "output-styles/x.md", "bin/tool",
                     "monitors/monitors.json", ".mcp.json", ".lsp.json"):
            with self.subTest(name=name):
                _, out, _ = self.validate({name: "{}\n"})
                self.assertProblem(out, name.split("/")[0], "error", "plugin")


ADAPTER_README = "# Tool\n\nDocs checked: 2026-12-23\n\nSource: https://example.invalid/docs\n"


class AdapterNotes(ValidateCase):
    def test_good_readme(self):
        self.assertClean({"adapters/tool/README.md": ADAPTER_README})

    def test_missing_date(self):
        _, out, _ = self.validate({"adapters/tool/README.md": "# Tool\n\nSource: https://example.invalid/docs\n"})
        self.assertProblem(out, "adapters/tool/README.md", "error", "Docs checked")

    def test_bad_date(self):
        text = ADAPTER_README.replace("2026-12-23", "2026-13-40")
        _, out, _ = self.validate({"adapters/tool/README.md": text})
        self.assertProblem(out, "adapters/tool/README.md", "error", "Docs checked")

    def test_missing_link(self):
        _, out, _ = self.validate({"adapters/tool/README.md": "# Tool\n\nDocs checked: 2026-12-23\n"})
        self.assertProblem(out, "adapters/tool/README.md", "error", "https://")

    def test_folder_without_readme(self):
        _, out, _ = self.validate({"adapters/tool/notes.txt": "x\n"})
        self.assertProblem(out, "adapters/tool", "error", "README.md")


MCP_OK = json.dumps({"servers": {"github": {"description": "GitHub issues.", "command": "npx",
                                             "env": {"GITHUB_PERSONAL_ACCESS_TOKEN": "GITHUB_TOKEN"}}}})


class McpDefinitions(ValidateCase):
    def test_valid_file(self):
        self.assertClean({"mcp/servers.json": MCP_OK})

    def test_rule_violation_names_the_server(self):
        bad = json.dumps({"servers": {"github": {"description": "x", "command": "npx", "env": {"T": "abc"}}}})
        _, out, _ = self.validate({"mcp/servers.json": bad})
        self.assertProblem(out, "mcp/servers.json", "error", "github")

    def test_token_like_argument(self):
        bad = json.dumps({"servers": {"github": {"description": "x", "command": "npx",
                                                 "args": ["--token=ghp_abcdefghijklmnop1234"]}}})
        _, out, _ = self.validate({"mcp/servers.json": bad})
        self.assertProblem(out, "mcp/servers.json", "error", "secret")

    def test_invalid_json(self):
        _, out, _ = self.validate({"mcp/servers.json": "{\n  nope\n}"})
        self.assertProblem(out, "mcp/servers.json:2", "error", "not valid JSON")

    def test_manifest_template_selects_undefined_server(self):
        files = dict(Templates.CONTENT, **{"mcp/servers.json": MCP_OK,
                                           "templates/consumer/toolkit.json": manifest_template(mcp=["docs"])})
        _, out, _ = self.validate(files)
        self.assertProblem(out, "templates/consumer/toolkit.json", "error", "docs")

    def test_manifest_template_selects_defined_server(self):
        files = dict(Templates.CONTENT, **{"mcp/servers.json": MCP_OK,
                                           "templates/consumer/toolkit.json": manifest_template(mcp=["github"])})
        self.assertClean(files)


class ThisRepository(ValidateCase):
    def test_this_repository_validates_strictly(self):
        code, out, err = self.cli(REPO_ROOT, "validate", "--strict")
        self.assertEqual(code, 0, out + err)


if __name__ == "__main__":
    unittest.main()
