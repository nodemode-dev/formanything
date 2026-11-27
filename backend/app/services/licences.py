import re

LICENCES = ("Apache-2.0", "MIT", "BSD-2-Clause", "BSD-3-Clause", "ISC", "MPL-2.0", "GPL-3.0-only", "GPL-3.0-or-later")
SPDX_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.+-]{1,40}\Z")
SHAPE = "licence is an SPDX id such as Apache-2.0: a letter or digit, then 1 to 40 letters, digits, dots, plus signs and hyphens"
DEFAULT = "Apache-2.0"
GPL = "GPL-3.0-only"
REVIEW_NOTE = "{licence} is on the registry's list, so it is allowed; Apache-2.0 is the family's default, and the owners weigh any other choice when they review the app."
OUTSIDE_NOTE = "{licence} is not on the registry's list of accepted licences (" + ", ".join(LICENCES) + "). It is not refused here: it is marked for the owners' decision at review. The family's rule for dependencies is unchanged: no AGPL dependency in any app."
NEW_OUTSIDE_NOTE = "{licence} is not on the registry's list: it is not refused, and the owners decide on it at review. New writes LICENSE as a placeholder that you replace with the full text of {licence}."
COPYLEFT = ("MPL-2.0", "GPL-3.0-only", "GPL-3.0-or-later")
COPYLEFT_PREFIXES = ("GPL-", "LGPL-", "AGPL-", "MPL-", "EPL-", "EUPL-", "CDDL-", "OSL-", "CC-BY-SA-")
COPYLEFT_NOTE = "{licence} is a copyleft licence, so the app cannot share code with the family's Apache-2.0 apps: none of its code may be taken into them."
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


def spelled(licence: str) -> str:
    return next((lic for lic in LICENCES if lic.lower() == licence.strip().lower()), licence.strip())


def copyleft(licence: str | None) -> bool:
    chosen = (licence or "").strip()
    return chosen in COPYLEFT or chosen.startswith(COPYLEFT_PREFIXES)


def notes(licence: str | None) -> list[str]:
    chosen = (licence or "").strip()
    if chosen == DEFAULT:
        return []
    out = [(REVIEW_NOTE if accepted(chosen) else OUTSIDE_NOTE).format(licence=chosen or "No licence")]
    if copyleft(chosen):
        out.append(COPYLEFT_NOTE.format(licence=chosen))
    return out


def note(licence: str | None) -> str | None:
    return " ".join(notes(licence)) or None


def choices(licence: str | None = None) -> dict:
    out = {
        "default": DEFAULT,
        "licences": [{"id": lic, "copyleft": copyleft(lic), "note": note(lic)} for lic in LICENCES],
        "shape": SHAPE,
    }
    if licence is not None:
        chosen = spelled(licence)
        good = well_formed(chosen)
        said = note(chosen) if accepted(chosen) or chosen == DEFAULT else " ".join([NEW_OUTSIDE_NOTE.format(licence=chosen), *notes(chosen)[1:]])
        out["chosen"] = {"licence": chosen, "well_formed": good, "listed": accepted(chosen), "copyleft": copyleft(chosen), "note": said if good else None}
    return out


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
