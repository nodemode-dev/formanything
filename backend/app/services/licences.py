LICENCES = ("Apache-2.0", "MIT", "BSD-2-Clause", "BSD-3-Clause", "ISC", "MPL-2.0", "GPL-3.0-only", "GPL-3.0-or-later", "AGPL-3.0-only", "AGPL-3.0-or-later")
DEFAULT = "Apache-2.0"
REVIEW_NOTE = "Apache-2.0 is the family's default. Any other licence on the registry's list is allowed, and the owners weigh it when they review the app."


def note(licence: str) -> str | None:
    return None if licence == DEFAULT else REVIEW_NOTE
