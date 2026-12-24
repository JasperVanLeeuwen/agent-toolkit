"""`validate`: checks the toolkit repository's own content and code.

Rules (see openspec/specs/toolkit-validation): skills follow the Agent Skills specification
(https://agentskills.io/specification); no OpenSpec skills (ADR 0003); role briefs have
frontmatter; links work where the content is installed; the standard library only (ADR 0002);
vendored content records its provenance and carries its license; the `core` fragment and the
consumer templates that `install` relies on exist and work; the generated Claude plugin files
are current and nothing at the root leaks into the plugin; adapter notes record their sources;
MCP definitions name environment variables, never values.
"""

from __future__ import annotations

import ast
import json
import os
import re
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from agent_toolkit import generate, mcp
from agent_toolkit.args import ArgumentParser, parse
from agent_toolkit.errors import CheckFailed, UsageError
from agent_toolkit.frontmatter import FrontmatterError, parse_frontmatter
from agent_toolkit.licenses import license_files
from agent_toolkit.manifest import effective_selections, load_manifest
from agent_toolkit.markdown_links import find_links, is_relative_target, link_path
from agent_toolkit.names import is_valid_name
from agent_toolkit.plan import find_block
from agent_toolkit.textfiles import content_hash, folder_hashes, hash_changes
from agent_toolkit.toolkit_root import load_toolkit_pyproject

SUMMARY = "Check this toolkit repository's content and code (run in the toolkit repo)."

SPEC_FIELDS = ("name", "description", "license", "compatibility", "metadata", "allowed-tools")
MIN_DESCRIPTION = 40
MAX_DESCRIPTION = 1024
MAX_COMPATIBILITY = 500
MAX_SKILL_LINES = 500
FORBIDDEN_FILES = ("requirements*.txt", "Pipfile", "Pipfile.lock", "poetry.lock", "uv.lock")
LOCAL_MODULES = {"agent_toolkit", "tests"}
STDLIB_ONLY = "the toolkit must use only the standard library (ADR 0002)"
OPENSPEC = (
    "OpenSpec skills are managed by `openspec update` in each repo and must not be in the "
    "toolkit (ADR 0003)"
)


@dataclass(frozen=True, order=True)
class Problem:
    path: str  # relative to the root, with /
    line: int  # 0 when there is no line
    severity: str  # "error" or "warning"
    message: str

    def format(self) -> str:
        where = f"{self.path}:{self.line}" if self.line else self.path
        return f"{where}: {self.severity}: {self.message}"


@dataclass
class Report:
    root: Path
    problems: list[Problem] = field(default_factory=list)
    skills: int = 0
    roles: int = 0

    def rel(self, path: Path) -> str:
        return path.relative_to(self.root).as_posix()

    def error(self, path: Path | str, message: str, line: int = 0) -> None:
        self._add(path, line, "error", message)

    def warning(self, path: Path | str, message: str, line: int = 0) -> None:
        self._add(path, line, "warning", message)

    def _add(self, path, line, severity, message):
        where = path if isinstance(path, str) else self.rel(path)
        self.problems.append(Problem(where, line or 0, severity, message))

    def count(self, severity: str) -> int:
        return sum(1 for p in self.problems if p.severity == severity)


# -- command ---------------------------------------------------------------------------------


def run(ctx) -> int | None:
    parser = ArgumentParser("agent-toolkit validate", SUMMARY)
    parser.add_argument("--root", help="Toolkit repository to check (default: current folder).")
    parser.add_argument("--strict", action="store_true", help="Fail on warnings too.")
    args = parse(parser, ctx)
    if args is None:
        return 0
    root = (ctx.cwd / args.root if args.root else ctx.cwd).resolve()
    pyproject = load_toolkit_pyproject(root)
    report = validate_tree(root, pyproject)

    for problem in sorted(report.problems):
        ctx.stdout.write(problem.format() + "\n")
    errors, warnings = report.count("error"), report.count("warning")
    if errors or (args.strict and warnings):
        raise CheckFailed(f"validate failed: {plural(errors, 'error')}, {plural(warnings, 'warning')}")
    ctx.stdout.write(
        f"validate: ok ({plural(report.skills, 'skill')}, {plural(report.roles, 'role')} checked; "
        f"{plural(warnings, 'warning')})\n"
    )
    return 0


def plural(n: int, word: str) -> str:
    return f"{n} {word}" + ("" if n == 1 else "s")


def validate_tree(root: Path, pyproject: dict) -> Report:
    report = Report(root)
    check_skills(report)
    check_roles(report)
    check_instructions(report)
    check_dependencies(report, pyproject)
    check_imports(report)
    check_vendor(report)
    check_mcp(report)
    check_templates(report, pyproject)
    check_claude_plugin(report, pyproject)
    check_plugin_root(report)
    check_adapters(report)
    return report


def read_text(path: Path) -> str:
    """Reads UTF-8 text with its original line endings."""
    with path.open(encoding="utf-8", newline="") as handle:
        return handle.read()


def field_line(text: str, key: str) -> int:
    """Line number of a top-level frontmatter key, or 0."""
    pattern = re.compile(rf"{re.escape(key)}\s*:")
    for number, line in enumerate(text.splitlines(), start=1):
        if pattern.match(line):
            return number
    return 0


def read_frontmatter(report: Report, path: Path):
    """(text, Frontmatter) or None after reporting why the file cannot be read."""
    try:
        text = read_text(path)
    except UnicodeDecodeError:
        report.error(path, "not valid UTF-8")
        return None
    try:
        return text, parse_frontmatter(text)
    except FrontmatterError as error:
        report.error(path, error.reason, error.line)
        return None


# -- skills and roles ------------------------------------------------------------------------


def check_name(report, path, text, data, expected, what):
    if "name" not in data:
        report.error(path, 'missing required field "name"')
        return
    name = data["name"]
    line = field_line(text, "name")
    if not isinstance(name, str):
        report.error(path, '"name" must be a string', line)
        return
    if not is_valid_name(name):
        report.error(
            path,
            f'name "{name}" must be 1-64 lowercase letters, digits and single hyphens, '
            "not starting or ending with a hyphen",
            line,
        )
    if name != expected:
        report.error(path, f'name "{name}" must equal the {what} "{expected}"', line)


def check_description(report, path, text, data):
    if "description" not in data:
        report.error(path, 'missing required field "description"')
        return
    description = data["description"]
    line = field_line(text, "description")
    if not isinstance(description, str):
        report.error(path, '"description" must be a string', line)
        return
    length = len(description.strip())
    if length == 0:
        report.error(path, '"description" must not be empty', line)
        return
    if len(description) > MAX_DESCRIPTION:
        report.error(path, f"description is {len(description)} characters; it must be at most {MAX_DESCRIPTION} characters", line)
    if length < MIN_DESCRIPTION:
        report.warning(
            path,
            f"description is too short ({length} characters); say what it does and when to use it",
            line,
        )
    if not re.search(r"\bwhen\b", description, re.IGNORECASE):
        report.warning(path, 'description does not say when to use it (no "when")', line)


def check_skill_fields(report, path, text, data):
    for key in ("license", "allowed-tools"):
        if key in data and not isinstance(data[key], str):
            report.error(path, f'"{key}" must be a string', field_line(text, key))
    if "compatibility" in data:
        value, line = data["compatibility"], field_line(text, "compatibility")
        if not isinstance(value, str) or not value.strip():
            report.error(path, '"compatibility" must be a non-empty string', line)
        elif len(value) > MAX_COMPATIBILITY:
            report.error(path, f'"compatibility" is {len(value)} characters; it must be at most {MAX_COMPATIBILITY} characters', line)
    if "metadata" in data:
        metadata, line = data["metadata"], field_line(text, "metadata")
        if not isinstance(metadata, dict):
            report.error(path, '"metadata" must be a map from strings to strings', line)
        else:
            for key, value in metadata.items():
                if not isinstance(value, str):
                    report.error(path, f'metadata "{key}" must be a string; quote it', line)
    for key in data:
        if key not in SPEC_FIELDS:
            report.warning(
                path,
                f'field "{key}" is not part of the Agent Skills specification; other agents may ignore it',
                field_line(text, key),
            )


def is_openspec_skill(folder_name: str, data: dict | None) -> bool:
    if folder_name.startswith("openspec"):
        return True
    if not data:
        return False
    name = data.get("name")
    metadata = data.get("metadata")
    return (isinstance(name, str) and name.startswith("openspec")) or (
        isinstance(metadata, dict) and metadata.get("author") == "openspec"
    )


def check_skills(report: Report) -> None:
    skills_dir = report.root / "skills"
    if not skills_dir.is_dir():
        return
    for entry in sorted(skills_dir.iterdir()):
        if entry.name.startswith("."):
            continue
        if not entry.is_dir():
            report.error(entry, "skills/ may hold only skill folders")
            continue
        report.skills += 1
        skill_md = entry / "SKILL.md"
        if not skill_md.is_file():
            report.error(entry, "no SKILL.md in this skill folder")
            continue
        loaded = read_frontmatter(report, skill_md)
        if loaded is None:
            continue
        text, fm = loaded
        if is_openspec_skill(entry.name, fm.data):
            report.error(entry, OPENSPEC)
        if fm.data is None:
            report.error(skill_md, "SKILL.md must start with YAML frontmatter (--- ... ---)")
            continue
        check_name(report, skill_md, text, fm.data, entry.name, "folder name")
        check_description(report, skill_md, text, fm.data)
        check_skill_fields(report, skill_md, text, fm.data)
        lines = len(text.splitlines())
        if lines > MAX_SKILL_LINES:
            report.warning(
                skill_md,
                f"SKILL.md has {lines} lines; the Agent Skills specification recommends under "
                f"{MAX_SKILL_LINES} lines (move detail into references/)",
            )
        check_skill_links(report, entry)


def check_roles(report: Report) -> None:
    roles_dir = report.root / "roles"
    if not roles_dir.is_dir():
        return
    for path in sorted(roles_dir.glob("*.md")):
        report.roles += 1
        loaded = read_frontmatter(report, path)
        if loaded is None:
            continue
        text, fm = loaded
        if fm.data is None:
            report.error(path, "role briefs need frontmatter with name and description")
            continue
        check_name(report, path, text, fm.data, path.stem, "file name")
        check_description(report, path, text, fm.data)
        for line, target in relative_links(text, fm.body_offset):
            report.error(
                path,
                f'relative link "{target}": role briefs are copied into other repos '
                "(.agents/roles/, .claude/agents/), where it would break; write the path in a code span",
                line,
            )


# -- links -----------------------------------------------------------------------------------


def relative_links(text: str, body_offset: int = 0):
    """(line, target) for each relative link in the body, with line numbers in the whole file."""
    skipped = text[:body_offset].count("\n")
    for link in find_links(text[body_offset:]):
        if is_relative_target(link.target) and link_path(link.target):
            yield skipped + link.line, link.target


def check_skill_links(report: Report, skill_dir: Path) -> None:
    skill_root = skill_dir.resolve()
    for path in sorted(skill_dir.rglob("*.md")):
        try:
            text = read_text(path)
        except UnicodeDecodeError:
            report.error(path, "not valid UTF-8")
            continue
        try:
            offset = parse_frontmatter(text).body_offset
        except FrontmatterError:
            offset = 0  # SKILL.md errors are reported elsewhere; other files may hold any text
        for line, target in relative_links(text, offset):
            relative = link_path(target)
            resolved = (path.parent / relative).resolve()
            if relative.startswith(("/", "\\")) or not resolved.is_relative_to(skill_root):
                report.error(
                    path,
                    f'link "{target}" must stay inside the skill folder, because skills are '
                    "installed one folder at a time",
                    line,
                )
            elif not resolved.exists():
                report.error(path, f'link target "{target}" does not exist', line)


def check_instructions(report: Report) -> None:
    folder = report.root / "instructions"
    if not folder.is_dir():
        return
    fragments = sorted(folder.glob("*.md"))
    if fragments and not (folder / "core.md").is_file():
        report.error(folder, "instructions/core.md is required: `install` always includes the core fragment")
    for path in fragments:
        text = read_text(path)
        for line, target in relative_links(text):
            report.error(
                path,
                f"relative link \"{target}\": fragments are merged into a consumer's AGENTS.md, "
                "so relative links would point into the consumer repo; write the path in a code span",
                line,
            )


# -- standard library only -------------------------------------------------------------------


def check_dependencies(report: Report, pyproject: dict) -> None:
    project = pyproject.get("project", {})
    if project.get("dependencies"):
        report.error("pyproject.toml", f"project.dependencies lists {project['dependencies']}; {STDLIB_ONLY}")
    if project.get("optional-dependencies"):
        report.error("pyproject.toml", f"project.optional-dependencies is not allowed; {STDLIB_ONLY}")
    if "dependency-groups" in pyproject:
        report.error("pyproject.toml", f"[dependency-groups] is not allowed; {STDLIB_ONLY}")
    for pattern in FORBIDDEN_FILES:
        for path in sorted(report.root.glob(pattern)):
            report.error(path, f"{path.name} is not allowed; {STDLIB_ONLY}")


def python_files(root: Path):
    for folder, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d != "__pycache__")
        for name in sorted(files):
            if name.endswith(".py"):
                yield Path(folder, name)


def check_imports(report: Report) -> None:
    allowed = set(sys.stdlib_module_names) | LOCAL_MODULES
    for path in python_files(report.root):
        try:
            tree = ast.parse(read_text(path), filename=str(path))
        except SyntaxError as error:
            report.error(path, f"does not parse: {error.msg}", error.lineno or 0)
            continue
        except UnicodeDecodeError:
            report.error(path, "not valid UTF-8")
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                modules = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                modules = [node.module]
            else:
                continue
            for module in modules:
                top = module.split(".")[0]
                if top not in allowed:
                    report.error(path, f'imports "{top}", which is not in the standard library; {STDLIB_ONLY}', node.lineno)


# -- vendored content ------------------------------------------------------------------------

VENDOR_FIELDS = ("name", "path", "source", "commit", "license")
COMMIT = re.compile(r"[0-9a-f]{7,40}\Z")
FILE_HASH = re.compile(r"sha256:[0-9a-f]{64}\Z")
CHANGE_WORDS = {"update": "changed", "add": "added", "remove": "removed"}


def _recorded_files(entry: dict) -> dict[str, str] | None:
    files = entry.get("files")
    if not isinstance(files, dict) or not all(
        isinstance(name, str) and isinstance(value, str) and FILE_HASH.match(value) for name, value in files.items()
    ):
        return None
    return files


def _check_vendored_files(report: Report, path: Path, label: str, entry: dict, local: str, resolved: Path) -> None:
    commit = entry.get("commit") if isinstance(entry.get("commit"), str) and entry.get("commit") else "<commit>"
    recorded = _recorded_files(entry)
    if recorded is None:
        if entry.get("localChanges"):
            fix = f"run `vendor record {label}` to record them with the listed local changes"
        else:
            fix = f"run `vendor update {label} --commit {commit}` to record them"
        report.error(
            path,
            f'vendored "{label}": "files" must map each vendored file to "sha256:" and 64 lowercase hex '
            f"characters; {fix}",
        )
        return
    if resolved.is_dir():
        current = folder_hashes(resolved)
        shown = {relative: f"{local.rstrip('/')}/{relative}" for relative in set(current) | set(recorded)}
    else:
        current = {resolved.name: content_hash(resolved.read_bytes())}
        shown = {relative: local for relative in set(current) | set(recorded)}
    diff = hash_changes(recorded, current)
    if not diff:
        return
    listed = ", ".join(f"{CHANGE_WORDS[kind]} {shown[relative]}" for kind, relative in diff)
    if entry.get("localChanges"):
        advice = f"list the change in localChanges and run `vendor record {label}`"
    else:
        advice = (
            f"localChanges is empty: undo the edit with `vendor update {label} --commit {commit}`, "
            f"or list it in localChanges and run `vendor record {label}`"
        )
    report.error(path, f'vendored "{label}": files differ from the recorded hashes ({listed}); {advice}')


def check_vendor(report: Report) -> None:
    path = report.root / "vendor" / "vendor.json"
    if not path.is_file():
        return
    try:
        data = json.loads(read_text(path))
    except json.JSONDecodeError as error:
        report.error(path, f"not valid JSON: {error.msg}", error.lineno)
        return
    if not isinstance(data, dict) or not isinstance(data.get("vendored"), list):
        report.error(path, 'must be an object with a "vendored" list')
        return
    names = set()
    for index, entry in enumerate(data["vendored"], start=1):
        if not isinstance(entry, dict):
            report.error(path, f"vendored entry {index} must be an object")
            continue
        label = entry.get("name") if isinstance(entry.get("name"), str) else f"entry {index}"
        for key in VENDOR_FIELDS:
            value = entry.get(key)
            if not isinstance(value, str) or not value.strip():
                report.error(path, f'vendored "{label}": "{key}" must be a non-empty string')
        changes = entry.get("localChanges")
        if not isinstance(changes, list) or not all(isinstance(c, str) for c in changes):
            report.error(path, f'vendored "{label}": "localChanges" must be a list of strings (empty when unchanged)')
        recorded_changes = entry.get("recordedLocalChanges", [])
        if not isinstance(recorded_changes, list) or not all(isinstance(c, str) for c in recorded_changes):
            report.error(path, f'vendored "{label}": "recordedLocalChanges" must be a list of strings, as `vendor record` writes it')
        if "subpath" in entry and not isinstance(entry["subpath"], str):
            report.error(path, f'vendored "{label}": "subpath" must be a string')
        commit = entry.get("commit")
        if isinstance(commit, str) and commit and not COMMIT.match(commit):
            report.error(path, f'vendored "{label}": "commit" must be 7 to 40 lowercase hex characters, not "{commit}"')
        local = entry.get("path")
        if isinstance(local, str) and local:
            resolved = (report.root / local).resolve()
            if not resolved.is_relative_to(report.root):
                report.error(path, f'vendored "{label}": path "{local}" must be inside the repository')
            elif not resolved.exists():
                report.error(path, f'vendored "{label}": path "{local}" does not exist')
            else:
                if not license_files(resolved if resolved.is_dir() else resolved.parent):
                    report.error(
                        path,
                        f'vendored "{label}": no license file (LICENSE, LICENCE or COPYING) in "{local}"; '
                        f"restore it with `vendor update {label} --commit <commit>`",
                    )
                _check_vendored_files(report, path, label, entry, local, resolved)
        if label in names:
            report.error(path, f'vendored "{label}" is listed twice')
        names.add(label)


# -- consumer templates ----------------------------------------------------------------------

AGENTS_TEMPLATE = "templates/consumer/AGENTS.md"
MANIFEST_TEMPLATE = "templates/consumer/toolkit.json"


def check_templates(report: Report, pyproject: dict) -> None:
    agents = report.root / AGENTS_TEMPLATE
    if agents.is_file():
        try:
            found = find_block(read_text(agents))
        except UsageError:
            found = None
        if found is None:
            report.error(
                agents,
                "must hold exactly one `<!-- agent-toolkit:begin -->` line followed by one "
                "`<!-- agent-toolkit:end -->` line, where install puts the managed block",
            )
    manifest_path = report.root / MANIFEST_TEMPLATE
    if not manifest_path.is_file():
        return
    try:
        manifest = load_manifest(manifest_path)
    except UsageError as error:
        message = str(error).replace(str(manifest_path) + ": ", "").replace(str(manifest_path), "the template")
        report.error(manifest_path, f"is not a valid consumer manifest: {message}")
        return
    release = f"v{pyproject.get('project', {}).get('version', '')}"
    if manifest.ref != release:
        report.error(
            manifest_path,
            f'pins "{manifest.ref}", but this release is {release} (pyproject.toml); '
            f'set "ref" to "{release}" so `init` pins the release it ships in',
        )
    selected = effective_selections(manifest)
    wanted = [("instruction", n, f"instructions/{n}.md") for n in selected["instructions"]]
    wanted += [("skill", n, f"skills/{n}/SKILL.md") for n in selected["skills"]]
    wanted += [("role", n, f"roles/{n}.md") for n in selected["roles"]]
    for kind, name, relative in wanted:
        if not (report.root / relative).is_file():
            report.error(manifest_path, f'selects {kind} "{name}", but {relative} does not exist')
    defined = mcp_servers(report.root)
    for name in selected["mcp"]:
        if name not in defined:
            report.error(manifest_path, f'selects MCP server "{name}", but {mcp.SERVERS_PATH} does not define it')


# -- MCP definitions -------------------------------------------------------------------------


def mcp_servers(root: Path) -> dict:
    """The server definitions in mcp/servers.json, or {} when it is missing or unreadable."""
    path = root / mcp.SERVERS_PATH
    try:
        data = json.loads(read_text(path)) if path.is_file() else {}
    except (json.JSONDecodeError, UnicodeDecodeError):
        return {}
    servers = data.get("servers") if isinstance(data, dict) else None
    return servers if isinstance(servers, dict) else {}


def check_mcp(report: Report) -> None:
    path = report.root / mcp.SERVERS_PATH
    if not path.is_file():
        return
    try:
        data = json.loads(read_text(path))
    except json.JSONDecodeError as error:
        report.error(path, f"not valid JSON: {error.msg}", error.lineno)
        return
    for server, message in mcp.problems(data):
        report.error(path, f'server "{server}": {message}' if server else message)


# -- Claude plugin and adapter notes ---------------------------------------------------------

# Loaded by Claude Code from a plugin's root, which is this repository's root
# (code.claude.com/docs/en/plugins-reference, checked 2026-12-23).
PLUGIN_ROOT_COMPONENTS = ("hooks", "commands", "agents", "output-styles", "bin", "monitors", ".mcp.json", ".lsp.json")
DOCS_CHECKED = re.compile(r"^Docs checked: (\d{4}-\d{2}-\d{2})\s*$", re.MULTILINE)


def check_claude_plugin(report: Report, pyproject: dict) -> None:
    has_table = "claude" in pyproject.get("tool", {}).get("agent-toolkit", {})
    if not has_table and not (report.root / ".claude-plugin").exists():
        return
    try:
        files = generate.render(report.root, pyproject)
    except UsageError as error:
        report.error(report.root / "pyproject.toml", f"cannot generate the Claude plugin manifests: {error}")
        return
    for kind, path in generate.stale(report.root, files):
        state = "is missing" if kind == "create" else "is out of date"
        report.error(report.root / path, f"{state}; run `generate` and commit the result")
    for path in generate.OPTIONAL_GENERATED:
        if path not in files and (report.root / path).exists():
            report.error(report.root / path, "is no longer generated (no recommended plugins); delete it")


def check_plugin_root(report: Report) -> None:
    for name in PLUGIN_ROOT_COMPONENTS:
        if (report.root / name).exists():
            report.error(
                report.root / name,
                "the repository root is the Claude plugin root, so Claude Code would load this into the "
                "plugin for every user; move it elsewhere",
            )


def check_adapters(report: Report) -> None:
    folder = report.root / "adapters"
    if not folder.is_dir():
        return
    for tool in sorted(p for p in folder.iterdir() if p.is_dir()):
        readme = tool / "README.md"
        if not readme.is_file():
            report.error(tool, "every adapter needs a README.md recording its sources and the date checked")
            continue
        text = read_text(readme)
        match = DOCS_CHECKED.search(text)
        valid = False
        if match:
            try:
                date.fromisoformat(match.group(1))
                valid = True
            except ValueError:
                pass
        if not valid:
            report.error(readme, "needs a `Docs checked: YYYY-MM-DD` line with the date the tool's docs were read")
        if "https://" not in text:
            report.error(readme, "needs at least one https:// link to the tool's official docs")
