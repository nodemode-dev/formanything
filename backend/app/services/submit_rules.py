import re

from app.services import licences

REGISTRY ="nodemode-dev/formanything-registry"
REGISTRY_URL = f"https://github.com/{REGISTRY}"
FORK_OWNER = "nodemode-dev"
TEMPLATE_HOLDER = "NodeAgentc, Inc."
FILES = ("submission.json", "README.md", "PROVENANCE.md", "CHANGELOG.md")
SCREENSHOT_TYPES = {"PNG": (".png",), "JPEG": (".jpg", ".jpeg"), "WebP": (".webp",)}
IMAGE_EXT = tuple(ext for exts in SCREENSHOT_TYPES.values() for ext in exts)
SCREENSHOT_MAX = 5 << 20
ARCHIVE_EXT = (".zip", ".tar", ".tgz", ".tbz", ".tbz2", ".txz", ".gz", ".bz2", ".xz", ".zst", ".lz", ".lzma", ".7z", ".rar", ".cab", ".whl", ".egg", ".nupkg", ".vsix", ".crx", ".xpi")


def image_type(head: bytes) -> str | None:
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        return "PNG"
    if head.startswith(b"\xff\xd8\xff"):
        return "JPEG"
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return "WebP"
    return None

ID_RE = re.compile(r"^[a-z][a-z0-9-]{1,31}\Z")
NAME_MAX = 40
KIND_RE = re.compile(r"^[a-z][a-z-]{1,23}\Z")
SUMMARY_MAX = 160
ALT_MAX = 60
VERSION_RE = re.compile(r"^[0-9]\.(?:0|[1-9][0-9]?)\.[0-9]\Z")
IDENTIFIER_RE = re.compile(r"^[a-z0-9]+(\.[a-z0-9-]+)+\Z")
REPOSITORY_RE = re.compile(r"^https://github\.com/([A-Za-z0-9](?:[A-Za-z0-9-]{0,38}))/([A-Za-z0-9._-]{1,100})\Z")
LOGIN_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})\Z")
COMMIT_RE = re.compile(r"^[0-9a-f]{40}\Z")
PLATFORMS = ("macos-arm64", "macos-x64", "macos-universal", "linux-x64", "linux-arm64", "windows-x64", "windows-x86", "windows-arm64")

MARKED = (
    {"id": "Apache-2.0", "copyleft": False, "markers": ("Apache License", "Version 2.0, January 2004"), "absent": ()},
    {"id": "MIT", "copyleft": False, "markers": ("Permission is hereby granted, free of charge, to any person obtaining a copy",), "absent": ()},
    {"id": "BSD-2-Clause", "copyleft": False, "markers": ("Redistribution and use in source and binary forms, with or without modification, are permitted",), "absent": ("endorse or promote products derived",)},
    {"id": "BSD-3-Clause", "copyleft": False, "markers": ("Redistribution and use in source and binary forms, with or without modification, are permitted", "endorse or promote products derived"), "absent": ()},
    {"id": "ISC", "copyleft": False, "markers": ("Permission to use, copy, modify, and", "distribute this software for any purpose with or without fee is hereby granted"), "absent": ()},
    {"id": "MPL-2.0", "copyleft": True, "markers": ("Mozilla Public License", "Version 2.0"), "absent": ()},
    {"id": "GPL-3.0-only", "copyleft": True, "markers": ("GNU GENERAL PUBLIC LICENSE", "Version 3, 29 June 2007"), "absent": ("Version 3, 19 November 2007", "incorporates the terms and conditions of version 3 of the GNU General Public License")},
    {"id": "GPL-3.0-or-later", "copyleft": True, "markers": ("GNU GENERAL PUBLIC LICENSE", "Version 3, 29 June 2007"), "absent": ("Version 3, 19 November 2007", "incorporates the terms and conditions of version 3 of the GNU General Public License")},
)
ACCEPTED = tuple(r for r in MARKED if r["id"] in licences.LICENCES)
LICENCE_PLACEHOLDER = "LICENSE PLACEHOLDER"
LICENCE_FILES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "LICENCE", "LICENCE.md", "LICENCE.txt", "COPYING")


def collapse(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


def normalise(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", str(text).lower())


def licence_row(rows, spdx: str) -> dict | None:
    return next((r for r in rows if r.get("id") == spdx), None)


def identify(text: str, rows) -> list[str]:
    body = collapse(text)
    found = []
    for row in rows:
        markers = row.get("markers") or ()
        if markers and all(collapse(m) in body for m in markers) and not any(collapse(a) in body for a in row.get("absent") or ()):
            found.append(str(row.get("id")))
    return found


def parse_repository(url: str) -> tuple[str, str] | None:
    m = REPOSITORY_RE.match(str(url))
    if not m:
        return None
    owner, repo = m.groups()
    repo = repo[:-4] if repo.endswith(".git") else repo
    if repo in ("", ".", "..") or repo.lower().endswith(".git"):
        return None
    return owner, repo


def fork_of(url: str) -> str | None:
    parsed = parse_repository(url)
    return f"{FORK_OWNER}/{parsed[1]}" if parsed else None


def in_organisation(url: str | None) -> bool:
    parsed = parse_repository(url or "")
    return bool(parsed) and parsed[0].lower() == FORK_OWNER.lower()


def address(text: str) -> str | None:
    value = text.strip().rstrip("/")
    value = value[:-4] if value.endswith(".git") else value
    parsed = parse_repository(value)
    return f"https://github.com/{parsed[0]}/{parsed[1]}" if parsed else None


def origin_problems(repository: str | None, origin: str | None) -> list[str]:
    if not repository or not origin:
        return []
    if in_organisation(origin) and origin.lower() != repository.lower():
        return [f"the original repository {origin} is in {FORK_OWNER}, but the submitted repository is {repository}: an app already in {FORK_OWNER} is submitted from that repository and names it in both, and an app from elsewhere credits the repository it was written in"]
    return []


def version_advice(version: str) -> str:
    m = re.match(r"^(\d+)\.(\d+)\.(\d+)", str(version))
    if not m:
        return "a version is x.yy.z: x 0 to 9, yy 0 to 99, z 0 to 9, no zero padding"
    if "-" in str(version):
        return "the registry takes released versions only, x.yy.z with no suffix"
    return "x is 0 to 9, yy 0 to 99 and z 0 to 9, written without zero padding"
