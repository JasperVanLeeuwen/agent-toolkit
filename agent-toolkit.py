#!/usr/bin/env python3
"""agent-toolkit launcher: run it as `python agent-toolkit.py <command>` from a checkout.

This file must stay parseable by any Python (2.7 included), so that an old interpreter
reports the version problem instead of a syntax error. Keep modern syntax out of it.
"""
import os
import sys

MINIMUM = (3, 11)

if tuple(sys.version_info[:2]) < MINIMUM:
    sys.stderr.write(
        "agent-toolkit needs Python %d.%d or later; this is %s\n"
        % (MINIMUM[0], MINIMUM[1], ".".join(str(part) for part in sys.version_info[:3]))
    )
    sys.exit(3)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agent_toolkit.cli import main  # noqa: E402  (must follow the version check)

sys.exit(main())
