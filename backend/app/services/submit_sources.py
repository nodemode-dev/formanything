import json
import re
from pathlib import Path

from app.services import submit_rules as rules
from app.services.spec import entries as spec_entries

TEXT_MAX = 2 * 1024 * 1024
CONF = "src-tauri/tauri.conf.json"
SIDE_FILES = ("products-row.json", "form-app.json")
INSTEAD_FILES = ("README.md", "spec/README.md", "spec/SPEC.md")
INSTEAD = re.compile(r"\b[Ii]nstead of\s+([A-Z0-9][^:.<>\n*]{1,79}?)\s*:")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
DRAWN = re.compile(r"network|first run|download|licen[cs]", re.I)
SCREENSHOT_PLACES = ("docs", "assets", "spec", ".")
CLEAN_ROOM = re.compile(r"\b(?:no|never|not)\b[^.]{0,240}\b(?:source|code|binary|binaries)\b[^.]{0,240}\b(?:opened|copied|used|decompiled|read)\b", re.I | re.S)
COPYRIGHT = re.compile(r"^\s*Copyright\s+(?:\(c\)\s*)?\d{4}(?:\s*[-,]\s*\d{4})*\s+(.+?)\s*$", re.I | re.M)


def read(root: Path, rel: str) -> str | None:
    path = root / rel
    current = root
    for part in Path(rel).parts:
        current = current / part
        if current.is_symlink():
            return None
    try:
        if not path.is_file() or path.stat().st_size > TEXT_MAX:
            return None
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


def read_json(root: Path, rel: str):
    text = read(root, rel)
    if text is None:
        return None
    try:
        return json.loads(text)
    except ValueError:
        return None


def entry(root: Path, app_id: str) -> tuple[str, dict | None]:
    direct = f"apps/{app_id}.json"
    doc = read_json(root, direct)
    if isinstance(doc, dict):
        return direct, doc
    apps = root / "apps"
    if apps.is_dir() and not apps.is_symlink():
        for p in sorted(apps.glob("*.json")):
            if p.name in SIDE_FILES:
                continue
            doc = read_json(root, f"apps/{p.name}")
            if isinstance(doc, dict) and isinstance(doc.get("catalog"), dict) and doc["catalog"].get("id") == app_id:
                return f"apps/{p.name}", doc
    return direct, None


def conf(root: Path) -> dict:
    doc = read_json(root, CONF)
    return doc if isinstance(doc, dict) else {}


def products_row(root: Path) -> dict | None:
    doc = read_json(root, "apps/products-row.json")
    return doc if isinstance(doc, dict) else None


def instead_of(root: Path) -> dict | None:
    row = products_row(root)
    if row is not None and isinstance(row.get("alt_of"), str):
        text = read(root, "apps/products-row.json") or ""
        m = re.search(r'"alt_of"\s*:', text)
        return {"value": " ".join(row["alt_of"].split()), "file": "apps/products-row.json", "line": text.count("\n", 0, m.start()) + 1 if m else 1}
    for rel in INSTEAD_FILES:
        text = read(root, rel)
        if not text:
            continue
        for n, line in enumerate(text.splitlines(), 1):
            m = INSTEAD.search(re.sub(r"<[^>]+>", " ", line))
            if m:
                return {"value": " ".join(m.group(1).split()), "file": rel, "line": n}
    return None


def sections(text: str) -> list[dict]:
    out: list[dict] = []
    fenced = False
    for n, line in enumerate(text.splitlines(), 1):
        if line.strip().startswith("```"):
            fenced = not fenced
        m = None if fenced else HEADING.match(line)
        if m:
            out.append({"level": len(m.group(1)), "title": m.group(2), "line": n, "body": []})
        elif out:
            out[-1]["body"].append(line)
    return out


def _plain(lines: list[str]) -> str:
    kept = []
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("<") or re.search(r"!\[[^\]]*\]\(", stripped):
            continue
        kept.append(line.rstrip())
    return re.sub(r"\n{3,}", "\n\n", "\n".join(kept)).strip()


def readme_parts(root: Path) -> dict:
    text = read(root, "README.md")
    if text is None:
        return {"exists": False, "about": None, "drawn": []}
    found = [s for s in sections(text) if s["level"] == 2]
    about = next((s for s in found if _plain(s["body"])), None)
    drawn = [s for s in found if DRAWN.search(s["title"]) and s is not about and _plain(s["body"])]
    shape = lambda s: {"title": s["title"], "line": s["line"], "text": _plain(s["body"])}
    return {"exists": True, "about": shape(about) if about else None, "drawn": [shape(s) for s in drawn]}


VERSION_AT = r"(?<![\w.])v?(%s)(?!\d|\.\d|-[0-9A-Za-z])"
ANY_VERSION = r"\d+\.\d+\.\d+"


def md_headings(text: str) -> list[tuple[int, int, str]]:
    lines = text.removeprefix("﻿").splitlines()
    out: list[tuple[int, int, str]] = []
    fence = ""
    for i, line in enumerate(lines):
        opens = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if fence:
            if opens and opens.group(1)[0] == fence[0] and len(opens.group(1)) >= len(fence) and not line.strip(" `~"):
                fence = ""
            continue
        if opens:
            fence = opens.group(1)
            continue
        atx = re.match(r"^ {0,3}(#{1,6})(?:[ \t](.*))?$", line)
        if atx:
            out.append((i, len(atx.group(1)), (atx.group(2) or "").rstrip(" \t#")))
            continue
        under = re.match(r"^ {0,3}(=+|-+)[ \t]*$", lines[i + 1]) if i + 1 < len(lines) else None
        if line.strip() and under and not re.match(r"^ {0,3}(?:[-*+]|\d+[.)])(?:\s|$)", line):
            out.append((i, 1 if under.group(1)[0] == "=" else 2, line.strip()))
    return out


def changelog_entry(root: Path, version: str | None) -> dict | None:
    text = read(root, "CHANGELOG.md")
    if text is None or not version:
        return None
    lines = text.removeprefix("﻿").splitlines()
    found = md_headings(text)
    for k, (i, level, title) in enumerate(found):
        if not re.search(VERSION_AT % re.escape(version), title):
            continue
        end = next((j for j, lv, _t in found[k + 1:] if lv <= level), len(lines))
        return {"line": i + 1, "text": "\n".join(lines[i:end]).strip()}
    return None


def changelog_newest(root: Path) -> dict | None:
    text = read(root, "CHANGELOG.md")
    if text is None:
        return None
    for i, _level, title in md_headings(text):
        m = re.search(VERSION_AT % ANY_VERSION, title)
        if m:
            return {"version": m.group(1), "line": i + 1}
    return None


def provenance(root: Path) -> dict:
    text = read(root, "spec/PROVENANCE.md")
    if text is None:
        return {"exists": False, "sources": 0, "statement": None, "text": None}
    found = spec_entries(text)
    flat = " ".join(text.split())
    statement = CLEAN_ROOM.search(flat)
    return {"exists": True, "sources": len(found), "statement": statement.group(0)[:300] if statement else None, "text": text}


def notice_works(root: Path) -> str | None:
    text = read(root, "NOTICE.md")
    if text is None:
        return None
    lines = text.splitlines()
    for i, line in enumerate(lines):
        h = HEADING.match(line)
        if h and re.search(r"third.party", h.group(2), re.I):
            level = len(h.group(1))
            end = len(lines)
            for j in range(i + 1, len(lines)):
                k = HEADING.match(lines[j])
                if k and len(k.group(1)) <= level:
                    end = j
                    break
            return "\n".join(lines[i + 1:end]).strip() or None
    return None


def screenshot(root: Path) -> str | None:
    for place in SCREENSHOT_PLACES:
        folder = root / place
        if not folder.is_dir() or folder.is_symlink():
            continue
        for p in sorted(folder.iterdir()):
            if p.is_file() and not p.is_symlink() and "screenshot" in p.name.lower() and p.suffix.lower() in rules.IMAGE_EXT:
                try:
                    with p.open("rb") as f:
                        kind = rules.image_type(f.read(16))
                    if p.stat().st_size <= rules.SCREENSHOT_MAX and kind and p.suffix.lower() in rules.SCREENSHOT_TYPES[kind]:
                        return p.relative_to(root).as_posix()
                except OSError:
                    continue
    return None


def screenshot_refused(root: Path) -> dict | None:
    for place in SCREENSHOT_PLACES:
        folder = root / place
        if not folder.is_dir() or folder.is_symlink():
            continue
        for p in sorted(folder.iterdir()):
            if not p.is_file() or p.is_symlink() or "screenshot" not in p.name.lower():
                continue
            rel = p.relative_to(root).as_posix()
            try:
                size = p.stat().st_size
                with p.open("rb") as f:
                    kind = rules.image_type(f.read(16))
            except OSError:
                continue
            if kind is None:
                if p.suffix.lower() in rules.IMAGE_EXT or p.suffix.lower() in (".gif", ".bmp", ".tif", ".tiff", ".svg", ".avif", ".heic"):
                    return {"file": rel, "why": f"{rel} is not a PNG, JPEG or WebP image by its first bytes, whatever its name says; save it as one of those"}
                continue
            if p.suffix.lower() not in rules.SCREENSHOT_TYPES[kind]:
                return {"file": rel, "why": f"{rel} holds a {kind} image by its first bytes, so its name must end in {' or '.join(rules.SCREENSHOT_TYPES[kind])}; rename it to {p.stem}{rules.SCREENSHOT_TYPES[kind][0]}"}
            if size > rules.SCREENSHOT_MAX:
                return {"file": rel, "why": f"{rel} is {size / (1 << 20):.1f} MiB, and the registry takes a screenshot of at most {rules.SCREENSHOT_MAX >> 20} MiB; save it smaller, or as JPEG or WebP"}
    return None


def licence_file(root: Path) -> dict:
    for name in rules.LICENCE_FILES:
        text = read(root, name)
        if text is not None:
            return {"file": name, "matches": rules.identify(text, rules.ACCEPTED)}
    return {"file": None, "matches": []}


def copyright_holder(root: Path) -> dict | None:
    for rel in ("NOTICE.md", "LICENSE"):
        text = read(root, rel)
        if not text:
            continue
        m = COPYRIGHT.search(text)
        if m and "[" not in m.group(1) and "{" not in m.group(1):
            return {"value": m.group(1),"file": rel, "line": text.count("\n", 0, m.start()) + 1}
    return None
