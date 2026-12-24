"""`upgrade <ref>`: move the manifest's pin and reinstall, as one reviewable change.

The manifest is written with the new ref, then `install` runs on it. `install` reads the
manifest from disk, so the handover runs the new ref's own install code. If install refuses
or fails, or this is a dry run, the manifest's original bytes are put back.
"""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from agent_toolkit import install
from agent_toolkit.approval import refuse_links
from agent_toolkit.args import ArgumentParser, parse
from agent_toolkit.errors import UsageError
from agent_toolkit.manifest import MANIFEST_PATH, load_manifest, set_json_string

SUMMARY = "Pin another toolkit ref in the manifest and reinstall, as one change."


def run(ctx) -> int | None:
    parser = ArgumentParser("agent-toolkit upgrade", SUMMARY)
    parser.add_argument("ref", nargs="?", help="The tag, branch or commit to pin.")
    install.add_common_options(parser)
    parser.add_argument("--dry-run", action="store_true", help="Show what would change; change nothing.")
    parser.add_argument("--adopt", action="append", default=[], metavar="NAME",
                        help="Passed on to install: replace an unmanaged or hand-edited copy of this item.")
    claude = parser.add_mutually_exclusive_group()
    claude.add_argument("--migrate-claude-md", action="store_true", help="Passed on to install.")
    claude.add_argument("--keep-claude-md", action="store_true", help="Passed on to install.")
    args = parse(parser, ctx)
    if args is None:
        return 0
    if args.ref is None or not args.ref.strip():
        raise UsageError("upgrade: give the ref to pin, for example `upgrade v0.2.0`")

    name = Path(args.manifest).as_posix()
    path = ctx.cwd / args.manifest
    refuse_links(ctx.cwd.resolve(), args.manifest)
    old_ref = load_manifest(path).ref
    original = path.read_bytes()
    text, reformatted = set_json_string(original.decode("utf-8"), "ref", args.ref)
    ctx.stdout.write(f"upgrade: {name} {old_ref} -> {args.ref}\n")
    if reformatted:
        ctx.stdout.write(f"  note: {name} could not be edited in place and is written with two-space indents\n")

    path.write_bytes(text.encode("utf-8"))
    succeeded = False
    try:
        code = install.run(replace(ctx, argv=_install_argv(args)))
        code = 0 if code is None else code
        succeeded = code == 0
    finally:
        if not succeeded or args.dry_run:
            path.write_bytes(original)
            if not succeeded:
                ctx.stderr.write(f"upgrade: {name} still pins {old_ref}\n")
    if not succeeded:
        return code
    if args.dry_run:
        ctx.stdout.write(f"upgrade: dry run; {name} still pins {old_ref}\n")
    elif old_ref != args.ref:
        ctx.stdout.write(
            f"upgrade: {name} now pins {args.ref}. Read the toolkit's CHANGELOG.md for migration notes "
            "between the two refs, review the changes, and commit them together.\n"
        )
    return 0


def _install_argv(args) -> list[str]:
    argv = ["--manifest", args.manifest]
    if args.cache_dir:
        argv += ["--cache-dir", args.cache_dir]
    if args.dry_run:
        argv.append("--dry-run")
    for name in args.adopt:
        argv += ["--adopt", name]
    if args.migrate_claude_md:
        argv.append("--migrate-claude-md")
    if args.keep_claude_md:
        argv.append("--keep-claude-md")
    return argv
