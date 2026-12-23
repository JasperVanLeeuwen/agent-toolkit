"""Entry point for `python -m agent_toolkit`. Same version check as the launcher."""
import sys

MINIMUM = (3, 11)

if tuple(sys.version_info[:2]) < MINIMUM:
    sys.stderr.write(
        "agent-toolkit needs Python %d.%d or later; this is %s\n"
        % (MINIMUM[0], MINIMUM[1], ".".join(str(part) for part in sys.version_info[:3]))
    )
    sys.exit(3)

from agent_toolkit.cli import main  # noqa: E402  (must follow the version check)

sys.exit(main())
