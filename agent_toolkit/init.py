"""`init`: write a consumer's first manifest from this toolkit copy's template."""

from __future__ import annotations

from pathlib import Path

from agent_toolkit import approval
from agent_toolkit.approval import TEMPLATE
from agent_toolkit.args import ArgumentParser, parse
from agent_toolkit.errors import ToolkitEnvironmentError, UsageError
from agent_toolkit.manifest import MANIFEST_PATH, parse_manifest, set_json_string
from agent_toolkit.source import LAUNCHER, TOOLKIT_ROOT

SUMMARY = "Write a starting manifest (.agents/toolkit.json) from this toolkit's template."


def run(ctx) -> int | None:
    parser = ArgumentParser("agent-toolkit init", SUMMARY)
    parser.add_argument("--manifest", default=MANIFEST_PATH, help=f"Manifest path (default: {MANIFEST_PATH}).")
    parser.add_argument("--source", help="Toolkit repository URL or path (default: the template's).")
    parser.add_argument("--ref", help="Tag, branch or commit to pin (default: the template's, this release).")
    args = parse(parser, ctx)
    if args is None:
        return 0
    for option, value in (("--source", args.source), ("--ref", args.ref)):
        if value is not None and not value.strip():
            raise UsageError(f"init: {option} must not be blank")

    approval.refuse_links(ctx.cwd.resolve(), args.manifest)
    target = ctx.cwd / args.manifest
    if target.exists():
        raise UsageError(
            f"{args.manifest} already exists; init never overwrites it. "
            "To move the pinned ref, run `upgrade <ref>`."
        )
    template = TOOLKIT_ROOT / TEMPLATE
    if not template.is_file():
        raise ToolkitEnvironmentError(
            f"this toolkit copy has no {TEMPLATE}; run init from a git checkout of the toolkit"
        )
    text = template.read_text(encoding="utf-8").replace("\r\n", "\n")
    for key, value in (("source", args.source), ("ref", args.ref)):
        if value is not None:
            text, _ = set_json_string(text, key, value)

    manifest = parse_manifest(text, Path(args.manifest).as_posix())  # never write one install would refuse
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("x", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    launcher = Path(TOOLKIT_ROOT, LAUNCHER)
    ctx.stdout.write(
        f"init: wrote {Path(args.manifest).as_posix()} pinning {manifest.ref} from {manifest.source}\n"
        f"Next: edit its selections if needed, then run: python \"{launcher}\" install\n"
    )
    ctx.stdout.write(approval_note(manifest.source, ctx.cwd.resolve()))
    return 0


def approval_note(source: str, root: Path) -> str:
    never = approval.never_approved(source, root)
    if never:
        return f"But `install` will refuse it: {never}.\n"
    location = approval.absolute_source(source, root)
    if approval.approved_from_the_start(location, TOOLKIT_ROOT):
        return ""
    return ("`install` runs this source's code, so it needs your approval first, once on each machine:\n"
            f"{approval.how_to_approve(location)}\n")
