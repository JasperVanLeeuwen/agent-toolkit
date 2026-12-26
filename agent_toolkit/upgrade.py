"""`upgrade <ref>`: move the manifest's pin and reinstall, as one reviewable change.

`install` does the work: it settles the optional items, writes the manifest with the new ref, and
installs from it. The handover runs the new ref's own install code, which reads the manifest from
disk. If install refuses or fails, or this is a dry run, the manifest's original bytes are put back.
"""

from __future__ import annotations

from pathlib import Path

from agent_toolkit import install
from agent_toolkit.approval import refuse_links
from agent_toolkit.args import ArgumentParser, parse
from agent_toolkit.errors import UsageError
from agent_toolkit.manifest import load_manifest, refuse_odd_ref

SUMMARY = "Pin another toolkit ref in the manifest and reinstall, as one change."


def run(ctx) -> int | None:
    parser = ArgumentParser("agent-toolkit upgrade", SUMMARY)
    parser.add_argument("ref", nargs="?", help="The tag, branch or commit to pin.")
    install.add_install_options(parser)
    args = parse(parser, ctx)
    if args is None:
        return 0
    if args.ref is None or not args.ref.strip():
        raise UsageError("upgrade: give the ref to pin, for example `upgrade v0.2.0`")

    refuse_odd_ref(args.ref, "upgrade: the ref")

    name = Path(args.manifest).as_posix()
    path = ctx.cwd / args.manifest
    refuse_links(ctx.cwd.resolve(), args.manifest)
    old_ref = load_manifest(path).ref
    ctx.stdout.write(f"upgrade: {name} {old_ref} -> {args.ref}\n")

    succeeded = False
    try:
        code = install.choose_and_install(ctx, args, args.ref)
        succeeded = code == 0
    finally:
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
