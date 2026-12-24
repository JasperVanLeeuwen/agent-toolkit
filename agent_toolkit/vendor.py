"""`vendor add`, `vendor update` and `vendor record`: bring third-party content in, refresh it,
and record a deliberate local change.

Rules (openspec/specs/vendored-content): the vendored folder is replaced with the files under
the upstream subpath at the resolved commit, plus the upstream root license file when the
subpath has none; `vendor/vendor.json` records the full commit ID and a hash of every file. Everything is checked and
compared in memory first, so a refusal or a dry run writes nothing.
"""

from __future__ import annotations

import difflib
import json
from dataclasses import dataclass, replace
from pathlib import Path, PurePosixPath

from agent_toolkit.args import ArgumentParser, parse
from agent_toolkit.errors import CheckFailed, UsageError
from agent_toolkit.licenses import first_line, is_license_name, license_files
from agent_toolkit.names import is_valid_name
from agent_toolkit.source import SNAPSHOT_MARKER, absolute_source, cache_outside, resolve, snapshot
from agent_toolkit.textfiles import content_hash, folder_hashes, hash_changes, is_text, normalize
from agent_toolkit.toolkit_root import load_toolkit_pyproject

SUMMARY = "Vendor third-party content: `vendor add` brings it in, `vendor update` refreshes it, `vendor record` records a local change."

VENDOR_JSON = "vendor/vendor.json"
SUBCOMMANDS = ("add", "update", "record")
USAGE = (
    "usage: agent-toolkit vendor add|update|record ...\n\n"
    "  add     Vendor a folder from another git repository.\n"
    "  update  Refresh a vendored entry to another upstream commit.\n"
    "  record  Record the files of an entry after a change listed in localChanges.\n\n"
    "Run `agent-toolkit vendor <command> --help` for the options.\n"
)


# -- vendor.json -----------------------------------------------------------------------------


def load_vendor_json(root: Path, required: bool) -> dict:
    path = root / VENDOR_JSON
    if not path.is_file():
        if required:
            raise UsageError(f"{VENDOR_JSON} does not exist; use `vendor add` to vendor something first")
        return {"vendored": []}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        raise UsageError(f"{VENDOR_JSON} is not valid JSON ({error}); fix it by hand") from None
    if not isinstance(data, dict) or not isinstance(data.get("vendored"), list):
        raise UsageError(f'{VENDOR_JSON} must be an object with a "vendored" list; run `validate` for details')
    return data


def dump_vendor_json(data: dict) -> bytes:
    return (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def find_entry(data: dict, name: str) -> dict | None:
    for entry in data["vendored"]:
        if isinstance(entry, dict) and entry.get("name") == name:
            return entry
    return None


def require_entry(data: dict, name: str) -> dict:
    entry = find_entry(data, name)
    if entry is None:
        names = ", ".join(sorted(e.get("name", "?") for e in data["vendored"] if isinstance(e, dict)))
        raise UsageError(f'"{name}" is not vendored (vendored: {names or "nothing yet"})')
    return entry


def entry_field(entry: dict, key: str, default: str | None = None) -> str:
    value = entry.get(key, default)
    if not isinstance(value, str) or (default is None and not value):
        raise UsageError(f'{VENDOR_JSON}: "{entry.get("name")}" needs a "{key}" string; run `validate` for details')
    return value


# -- paths -----------------------------------------------------------------------------------


def local_folder(root: Path, path: str) -> Path:
    """The vendored folder for a repo-relative `path`, which must stay inside the repository."""
    resolved = (root / path).resolve()
    if resolved == root.resolve() or not resolved.is_relative_to(root.resolve()):
        raise UsageError(f'path "{path}" must be a folder inside the repository')
    if ".git" in resolved.relative_to(root.resolve()).parts:
        raise UsageError(f'path "{path}" must not be inside .git, where git would run or read the files')
    return resolved


def clean_subpath(subpath: str) -> str:
    pure = PurePosixPath(subpath.replace("\\", "/"))
    if pure.is_absolute() or ".." in pure.parts or ":" in subpath:
        raise UsageError(f'subpath "{subpath}" must be a relative path inside the upstream repository')
    return pure.as_posix()


# -- upstream files --------------------------------------------------------------------------


@dataclass
class Upstream:
    source: str
    commit: str
    files: dict[str, bytes]  # path relative to the vendored folder -> bytes (text in LF)
    license: str | None  # name of the license file in `files`, if any
    license_copied: bool  # True when it came from the repository root


def read_files(folder: Path, skip_marker: bool = False) -> dict[str, bytes]:
    files = {}
    for path in sorted(folder.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(folder).as_posix()
        if skip_marker and relative == SNAPSHOT_MARKER:
            continue
        files[relative] = normalize(path.read_bytes())
    return files


def fetch_upstream(ctx, cache: Path, root: Path, source: str, subpath: str, ref: str) -> Upstream:
    location = absolute_source(source, root)
    commit = resolve(cache, location, ref)
    snap = snapshot(cache, location, commit)
    base = snap / subpath if subpath not in ("", ".") else snap
    if not base.is_dir():
        raise UsageError(f'"{subpath}" does not exist (as a folder) at {commit[:7]} in {source}')
    files = read_files(base, skip_marker=base == snap)
    own = [name for name in files if "/" not in name and is_license_name(name)]
    if own:
        return Upstream(source, commit, files, sorted(own)[0], False)
    at_root = [name for name in license_files(snap) if name != SNAPSHOT_MARKER]
    if at_root:
        name = "LICENSE" if "LICENSE" in at_root else at_root[0]
        files[name] = normalize((snap / name).read_bytes())
        return Upstream(source, commit, files, name, True)
    ctx.stderr.write(
        f"vendor: warning: no license file in {subpath or 'the repository'} or at the repository root "
        f"at {commit[:7]}; check the license by hand before committing\n"
    )
    return Upstream(source, commit, files, None, False)


# -- comparing and writing -------------------------------------------------------------------


def upstream_hashes(upstream: Upstream) -> dict[str, str]:
    return {path: content_hash(data) for path, data in sorted(upstream.files.items())}


def changes(current: dict[str, bytes], new: dict[str, bytes]) -> list[tuple[str, str]]:
    """(kind, relative path) for every difference, kind being add, update or remove."""
    result = []
    for path in sorted(set(current) | set(new)):
        if path not in current:
            result.append(("add", path))
        elif path not in new:
            result.append(("remove", path))
        elif normalize(current[path]) != new[path]:
            result.append(("update", path))
    return result


def unified_diff(path: str, old: bytes, new: bytes) -> str:
    if not (is_text(old) and is_text(new)):
        return f"binary file {path} differs\n"
    lines = difflib.unified_diff(
        normalize(old).decode("utf-8").splitlines(keepends=True),
        new.decode("utf-8").splitlines(keepends=True),
        fromfile=f"a/{path}",
        tofile=f"b/{path}",
    )
    return "".join(line if line.endswith("\n") else line + "\n" for line in lines)


def write(folder: Path, upstream: Upstream, diff: list[tuple[str, str]]) -> None:
    for kind, relative in diff:
        target = folder / relative
        if kind == "remove":
            target.unlink()
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(upstream.files[relative])
    for path in sorted(folder.rglob("*"), key=lambda p: len(p.parts), reverse=True):
        if path.is_dir() and not any(path.iterdir()):
            path.rmdir()


def write_vendor_json(root: Path, data: dict) -> None:
    path = root / VENDOR_JSON
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(dump_vendor_json(data))


def report(ctx, local_path: str, upstream: Upstream, diff, show_diff: bool, current: dict[str, bytes]) -> None:
    if upstream.license:
        origin = " (copied from the repository root)" if upstream.license_copied else ""
        line = first_line(upstream.files[upstream.license])
        ctx.stdout.write(f'vendor: license file {upstream.license}: "{line}"{origin}\n')
    if show_diff:
        for kind, relative in diff:
            if kind == "update":
                ctx.stdout.write(unified_diff(f"{local_path}/{relative}", current[relative], upstream.files[relative]))
    for kind, relative in diff:
        ctx.stdout.write(f"  {kind} {local_path}/{relative}\n")


def finish(ctx, dry_run: bool, diff) -> None:
    if dry_run:
        ctx.stdout.write("vendor: dry run; nothing was changed\n")
        return
    counts = {kind: sum(1 for k, _ in diff if k == kind) for kind in ("add", "update", "remove")}
    ctx.stdout.write(
        f"vendor: {counts['add']} added, {counts['update']} updated, {counts['remove']} removed; "
        "review the diff and run `validate` before committing\n"
    )


# -- commands --------------------------------------------------------------------------------


def _add_parser() -> ArgumentParser:
    parser = ArgumentParser("agent-toolkit vendor add", "Vendor a folder from another git repository.")
    parser.add_argument("name", help="Name of the vendored entry (a valid skill name).")
    parser.add_argument("--source", required=True, help="Upstream git URL or local path.")
    parser.add_argument("--subpath", required=True, help="Folder in the upstream repository to vendor.")
    parser.add_argument("--commit", required=True, metavar="REF", help="Commit ID or tag to vendor.")
    parser.add_argument("--license", required=True, help="SPDX license identifier you checked, e.g. MIT.")
    parser.add_argument("--path", help="Where to put it in this repository (default: skills/<name>).")
    parser.add_argument("--dry-run", action="store_true", help="Show what would change; write nothing.")
    parser.add_argument("--cache-dir", help="Cache folder (default: AGENT_TOOLKIT_CACHE or the per-user cache).")
    return parser


def _update_parser() -> ArgumentParser:
    parser = ArgumentParser("agent-toolkit vendor update", "Refresh a vendored entry to another upstream commit.")
    parser.add_argument("name", help="Name of the vendored entry.")
    parser.add_argument("--commit", required=True, metavar="REF", help="Commit ID or tag to update to.")
    parser.add_argument("--force", action="store_true", help="Update even when localChanges is not empty.")
    parser.add_argument("--dry-run", action="store_true", help="Show the diff; write nothing.")
    parser.add_argument("--cache-dir", help="Cache folder (default: AGENT_TOOLKIT_CACHE or the per-user cache).")
    return parser


def _record_parser() -> ArgumentParser:
    parser = ArgumentParser(
        "agent-toolkit vendor record",
        "Record the files of a vendored entry as they are now, after a change listed in localChanges.",
    )
    parser.add_argument("name", help="Name of the vendored entry.")
    return parser


PARSERS = {"add": _add_parser, "update": _update_parser, "record": _record_parser}


def run_add(ctx, args) -> int:
    root = ctx.cwd
    load_toolkit_pyproject(root)
    data = load_vendor_json(root, required=False)
    if not is_valid_name(args.name):
        raise UsageError(f'"{args.name}" is not a valid name: use lowercase letters, digits and single hyphens')
    if find_entry(data, args.name) is not None:
        raise UsageError(f'"{args.name}" is already vendored; use `vendor update {args.name} --commit <ref>`')
    local_path = PurePosixPath((args.path or f"skills/{args.name}").replace("\\", "/")).as_posix()
    folder = local_folder(root, local_path)
    if folder.is_file() or (folder.is_dir() and any(folder.iterdir())):
        raise UsageError(f"{local_path} is not empty; remove the hand copy first or choose another --path")
    subpath = clean_subpath(args.subpath)
    upstream = fetch_upstream(ctx, cache_outside(args.cache_dir, ctx.env, root), root, args.source, subpath, args.commit)

    diff = changes({}, upstream.files)
    ctx.stdout.write(f"vendor: {args.name} at {upstream.commit[:7]} from {args.source} ({subpath})\n")
    report(ctx, local_path, upstream, diff, show_diff=False, current={})
    if not args.dry_run:
        write(folder, upstream, diff)
        data["vendored"].append({
            "name": args.name,
            "path": local_path,
            "source": args.source,
            "subpath": subpath,
            "commit": upstream.commit,
            "license": args.license,
            "localChanges": [],
            "files": upstream_hashes(upstream),
        })
        write_vendor_json(root, data)
    finish(ctx, args.dry_run, diff)
    return 0


def run_update(ctx, args) -> int:
    root = ctx.cwd
    load_toolkit_pyproject(root)
    data = load_vendor_json(root, required=True)
    entry = require_entry(data, args.name)
    local_changes = entry.get("localChanges") or []
    if local_changes and not args.force:
        listed = "".join(f"\n  - {change}" for change in local_changes)
        raise CheckFailed(
            f'"{args.name}" has recorded local changes that an update would overwrite:{listed}\n'
            f"Run `vendor update {args.name} --commit {args.commit} --force`, then apply them again "
            "and list them in localChanges."
        )
    local_path = entry_field(entry, "path")
    folder = local_folder(root, local_path)
    subpath = clean_subpath(entry_field(entry, "subpath", ""))
    source = entry_field(entry, "source")
    upstream = fetch_upstream(ctx, cache_outside(args.cache_dir, ctx.env, root), root, source, subpath, args.commit)

    current = read_files(folder) if folder.is_dir() else {}
    diff = changes(current, upstream.files)
    old = entry.get("commit") if isinstance(entry.get("commit"), str) else "?"
    if not diff and old == upstream.commit and not local_changes and entry.get("files") == upstream_hashes(upstream):
        ctx.stdout.write(f"vendor: {args.name} is already at {upstream.commit[:7]}; nothing to change\n")
        return 0
    ctx.stdout.write(f"vendor: {args.name} {old[:7]} -> {upstream.commit[:7]} from {source} ({subpath})\n")
    if not diff and entry.get("files") != upstream_hashes(upstream):
        ctx.stdout.write(f"vendor: recording the file hashes in {VENDOR_JSON}\n")
    if local_changes:
        listed = "".join(f"\n  - {change}" for change in local_changes)
        ctx.stdout.write(f"vendor: discarding the recorded local changes; apply them again:{listed}\n")
    report(ctx, local_path, upstream, diff, show_diff=True, current=current)
    if not args.dry_run:
        write(folder, upstream, diff)
        entry["commit"] = upstream.commit
        entry["localChanges"] = []
        entry["files"] = upstream_hashes(upstream)
        entry.pop("recordedLocalChanges", None)
        write_vendor_json(root, data)
    finish(ctx, args.dry_run, diff)
    return 0


def run_record(ctx, args) -> int:
    root = ctx.cwd
    load_toolkit_pyproject(root)
    data = load_vendor_json(root, required=True)
    entry = require_entry(data, args.name)
    local_path = entry_field(entry, "path")
    folder = local_folder(root, local_path)
    if not folder.is_dir():
        raise UsageError(f"{local_path} is not a folder; restore it with `vendor update {args.name} --commit <commit>`")
    recorded = entry.get("files") if isinstance(entry.get("files"), dict) else {}
    current = folder_hashes(folder)
    diff = hash_changes(recorded, current)
    if not diff:
        ctx.stdout.write(f"vendor: {args.name} matches its recorded files; nothing to record\n")
        return 0
    listed = "".join(f"\n  {kind} {local_path}/{relative}" for kind, relative in diff)
    local_changes = entry.get("localChanges") or []
    commit = entry.get("commit") if isinstance(entry.get("commit"), str) and entry.get("commit") else "<commit>"
    if not local_changes or local_changes == entry.get("recordedLocalChanges"):
        why = "localChanges is empty" if not local_changes else "localChanges has not changed since the last record"
        raise CheckFailed(
            f'"{args.name}" differs from its recorded files, and {why}:{listed}\n'
            f"List the change in localChanges in {VENDOR_JSON} first, or undo it with "
            f"`vendor update {args.name} --commit {commit}`. Nothing was changed."
        )
    entry["files"] = current
    entry["recordedLocalChanges"] = list(local_changes)
    write_vendor_json(root, data)
    ctx.stdout.write(f"vendor: recorded the files of {args.name}:{listed}\n")
    return 0


def run(ctx) -> int | None:
    argv = list(ctx.argv)
    if argv[:1] in (["-h"], ["--help"]):
        ctx.stdout.write(USAGE)
        return 0
    if not argv or argv[0] not in SUBCOMMANDS:
        found = f'unknown vendor command "{argv[0]}"' if argv else "vendor needs a command"
        raise UsageError(f"{found}; use `vendor add`, `vendor update` or `vendor record`")
    command, rest = argv[0], argv[1:]
    args = parse(PARSERS[command](), replace(ctx, argv=rest))
    if args is None:
        return 0
    return {"add": run_add, "update": run_update, "record": run_record}[command](ctx, args)
