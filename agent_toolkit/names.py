"""The naming rule shared by skills, roles and instruction fragments.

From the Agent Skills specification: 1-64 lowercase letters, digits and single hyphens, not
starting or ending with a hyphen. Names become folder and file names, so this rule also keeps
them from escaping the folders they are installed into.
"""

import re

NAME_RULE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
MAX_NAME = 64


def is_valid_name(name: object) -> bool:
    return isinstance(name, str) and len(name) <= MAX_NAME and NAME_RULE.match(name) is not None
