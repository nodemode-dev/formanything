import os
from pathlib import Path

from app.services import family, project_files, sources
from app.services.errors import OpError

FALLBACKS = ("skills", ".claude/skills", ".agents/skills")
FRONT_MAX = 64 * 1024
DESCRIPTION_MAX = 1024


def front_matter(text: str) -> dict:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    out: dict[str, str] = {}
    key = ""
    folded: list[str] = []
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if key and (line.startswith(" ") or not line.strip()):
            folded.append(line.strip())
            continue
        if key:
            out[key] = " ".join(p for p in folded if p)
            key, folded = "", []
        name, sep, value = line.partition(":")
        if not sep or not name.strip() or name.startswith(" "):
            continue
        value = value.strip()
        if value in (">", "|", ">-", "|-"):
            key = name.strip()
            continue
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        out[name.strip()] = value
    if key:
        out[key] = " ".join(p for p in folded if p)
    return out


def _page(folder: Path, rel: str) -> dict:
    try:
        found = project_files.read_text(folder, rel)
    except OpError:
        return {}
    return front_matter(found["text"][:FRONT_MAX])


def _plain_dir(path: Path) -> bool:
    return path.is_dir() and not path.is_symlink()


def _root(folder: Path, entry: dict) -> str:
    named = str(entry.get("skills_folder") or "").strip("/")
    for rel in ([named] if named else []) + list(FALLBACKS):
        try:
            where, clean = project_files.inside(folder, rel)
        except OpError:
            continue
        if _plain_dir(where) and any((where / d / "SKILL.md").is_file() for d in os.listdir(where) if _plain_dir(where / d)):
            return clean
    return ""


def _count(folder: Path) -> int:
    total = 0
    for _current, dirs, names in os.walk(folder, followlinks=False):
        dirs[:] = [d for d in dirs if not (Path(_current) / d).is_symlink()]
        total += len(names)
    return total


def _released(app: str) -> dict:
    row = family.app(app)
    release = row.get("release") or {}
    return {
        "app": row["id"],
        "tag": release.get("tag"),
        "pulled": False,
        "skills_folder": (row.get("agents") or {}).get("skills") or "",
        "release_skills": release.get("skills") or [],
        "count": 0,
        "packs": [],
        "note": f"the source of {row.get('name') or row['id']} is not on this computer, so only the skill names its release lists are known; source_get pulls it to read the packs",
    }


def listing(app: str) -> dict:
    try:
        key, entry, folder = sources.find(app)
    except OpError as err:
        if err.code != "no_source":
            raise
        return _released(app)
    rel = _root(folder, entry)
    packs = []
    if rel:
        base = folder / rel
        for name in sorted(os.listdir(base)):
            pack = base / name
            if not _plain_dir(pack) or not (pack / "SKILL.md").is_file() or (pack / "SKILL.md").is_symlink():
                continue
            meta = _page(folder, f"{rel}/{name}/SKILL.md")
            subs = []
            holder = pack / "sub-skills"
            if _plain_dir(holder):
                for sub in sorted(os.listdir(holder)):
                    if _plain_dir(holder / sub) and (holder / sub / "SUB-SKILL.md").is_file():
                        sub_meta = _page(folder, f"{rel}/{name}/sub-skills/{sub}/SUB-SKILL.md")
                        subs.append({"name": sub_meta.get("name") or sub, "folder": sub, "description": (sub_meta.get("description") or "")[:DESCRIPTION_MAX]})
            packs.append({
                "name": meta.get("name") or name,
                "folder": name,
                "path": f"{rel}/{name}",
                "description": (meta.get("description") or "")[:DESCRIPTION_MAX],
                "files": _count(pack),
                "sub_skills": subs,
            })
    return {
        "app": key,
        "tag": entry.get("tag"),
        "pulled": True,
        "skills_folder": rel,
        "release_skills": entry.get("release_skills") or [],
        "count": len(packs),
        "packs": packs,
        "note": "" if packs else f"the source of {entry.get('name') or key} at {entry.get('tag')} holds no skill pack (no folder with a SKILL.md)",
    }


def read(app: str, pack: str, path: str | None = None) -> dict:
    found = listing(app)
    if not found["pulled"]:
        raise OpError("no_source", found["note"], "app")
    chosen = next((p for p in found["packs"] if pack in (p["folder"], p["name"])), None)
    if chosen is None:
        names = ", ".join(p["folder"] for p in found["packs"]) or "none"
        raise OpError("not_found", f"{found['app']} has no skill pack {pack}; its packs: {names}", "pack")
    inner = project_files.clean_rel(path or "SKILL.md")
    _key, _entry, folder = sources.find(app)
    text = project_files.read_text(folder, f"{chosen['path']}/{inner}")
    return {"app": found["app"], "tag": found["tag"], "pack": chosen["folder"], **text}
