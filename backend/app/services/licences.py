import re

LICENCES = ("Apache-2.0", "MIT", "BSD-2-Clause", "BSD-3-Clause", "ISC", "MPL-2.0", "GPL-3.0-only", "GPL-3.0-or-later")
SPDX_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.+-]{1,40}\Z")
SHAPE = "licence is an SPDX id such as Apache-2.0: a letter or digit, then 1 to 40 letters, digits, dots, plus signs and hyphens"
DEFAULT = "Apache-2.0"
GPL = "GPL-3.0-only"
REVIEW_NOTE = "Apache-2.0 is the family's default. Any other licence on the registry's list is allowed, and the owners weigh it when they review the app."
OUTSIDE_NOTE = "{licence} is not on the registry's list of accepted licences (" + ", ".join(LICENCES) + "). It is not refused here: it is marked for the owners' decision at review. The family's rule for dependencies is unchanged: no AGPL dependency in any app."
TAKE, READ, REVIEW = "take", "read", "review"


MARKERS = (
    ("AGPL-3.0", ("GNU AFFERO GENERAL PUBLIC LICENSE",)),
    ("LGPL", ("GNU LESSER GENERAL PUBLIC LICENSE",)),
    ("GPL-3.0", ("GNU GENERAL PUBLIC LICENSE", "Version 3")),
    ("GPL-2.0", ("GNU GENERAL PUBLIC LICENSE", "Version 2")),
    ("Apache-2.0", ("Apache License", "Version 2.0")),
    ("MPL-2.0", ("Mozilla Public License", "2.0")),
    ("BSD-3-Clause", ("Redistribution and use in source and binary forms", "Neither the name")),
    ("BSD-2-Clause", ("Redistribution and use in source and binary forms",)),
    ("ISC", ("Permission to use, copy, modify, and/or distribute",)),
    ("MIT", ("Permission is hereby granted, free of charge",)),
)


def identify(text: str) -> str | None:
    head = " ".join(text[:6000].split())
    for name, marks in MARKERS:
        if all(mark in head for mark in marks):
            return name
    return None


def accepted(licence: str | None) -> bool:
    return (licence or "").strip() in LICENCES


def well_formed(licence) -> bool:
    return isinstance(licence, str) and SPDX_RE.match(licence) is not None


def note(licence: str) -> str | None:
    if licence == DEFAULT:
        return None
    if accepted(licence):
        return REVIEW_NOTE
    return OUTSIDE_NOTE.format(licence=licence or "No licence")


def rights(project: str | None, repository: str | None) -> dict:
    mine = (project or "").strip()
    theirs = (repository or "").strip()
    if not mine:
        return {"verdict": REVIEW, "reason": "The project states no licence, so whether its code may be taken is for the owners' review."}
    if not theirs:
        return {"verdict": REVIEW, "reason": "This repository states no licence in the family file, so taking its code is for the owners' review."}
    if mine == DEFAULT:
        if theirs == DEFAULT:
            return {"verdict": TAKE, "reason": "Both are Apache-2.0: code may be copied and adapted, keeping its attribution."}
        return {"verdict": READ, "reason": f"Code under {theirs} never goes into an Apache-2.0 app: read it and describe what it does in your own words."}
    if mine == GPL:
        return {"verdict": TAKE, "reason": f"A GPL-3.0-only app may take family code under {theirs}, keeping its attribution and licence notice."}
    if not accepted(mine):
        return {"verdict": REVIEW, "reason": f"{mine} is not on the registry's list of accepted licences, so the owners decide on the app's licence and on taking {theirs} code into it."}
    return {"verdict": REVIEW, "reason": f"The family rule covers Apache-2.0 and GPL-3.0-only apps; taking {theirs} code into a {mine} app is for the owners' review."}
