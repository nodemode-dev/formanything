import json
import re
import tomllib
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", "dist", "target", ".venv", "venv", "__pycache__", ".pytest_cache", ".mypy_cache"}
NPM_SECTIONS = ("dependencies", "devDependencies", "optionalDependencies")
CARGO_SECTIONS = ("dependencies", "build-dependencies", "dev-dependencies")
PY_LOCKS = ("uv.lock", "poetry.lock", "pdm.lock", "Pipfile.lock")
REQUIREMENT = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)\s*(\[[^\]]*\])?\s*(.*)$")
TEXT_MAX = 4 * 1024 * 1024


def _read(path: Path) -> str:
    try:
        if path.is_symlink() or path.stat().st_size > TEXT_MAX:
            return ""
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def _line(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def _key_line(text: str, *keys: str) -> int:
    pos = 0
    for key in keys:
        m = re.compile(r'"%s"\s*:' % re.escape(key)).search(text, pos)
        if not m:
            break
        pos = m.start()
    return _line(text, pos)


def files(root: Path) -> list[Path]:
    found: list[Path] = []
    stack = [root]
    while stack:
        here = stack.pop()
        try:
            entries = sorted(here.iterdir())
        except OSError:
            continue
        for p in entries:
            if p.is_symlink():
                continue
            if p.is_dir():
                if p.name not in SKIP_DIRS:
                    stack.append(p)
            elif p.is_file():
                found.append(p)
    return sorted(found)


def _npm(root: Path, path: Path) -> list[dict]:
    text = _read(path)
    try:
        doc = json.loads(text)
    except ValueError:
        return []
    rel = path.relative_to(root).as_posix()
    out = []
    for section in NPM_SECTIONS:
        deps = doc.get(section) if isinstance(doc, dict) else None
        for name in deps or {}:
            out.append({"name": name, "file": rel, "line": _key_line(text, section, name)})
    return out


def _python(root: Path, path: Path, problems: list[dict]) -> list[dict]:
    rel = path.relative_to(root).as_posix()
    out = []
    for n, raw in enumerate(_read(path).splitlines(), 1):
        line = raw.split(" #", 1)[0].split("\t#", 1)[0].strip()
        if not line or line.startswith("#") or line.startswith(("-r ", "-c ", "--requirement", "--constraint")):
            continue
        if line.startswith("-"):
            problems.append({"file": rel, "line": n, "message": f"the option {line.split()[0]} is not allowed in a requirements file"})
            continue
        m = REQUIREMENT.match(line)
        if not m:
            continue
        spec = m.group(3).split(";", 1)[0].strip()
        if not re.match(r"^===?\s*[A-Za-z0-9.+!-]+$", spec):
            problems.append({"file": rel, "line": n, "message": f"{m.group(1)} is not pinned to one version with =="})
        out.append({"name": m.group(1), "file": rel, "line": n})
    return out


def _cargo(root: Path, path: Path) -> list[dict]:
    rel = path.relative_to(root).as_posix()
    text = _read(path)
    try:
        doc = tomllib.loads(text)
    except tomllib.TOMLDecodeError:
        return []
    tables = [doc] + [t for t in (doc.get("target") or {}).values() if isinstance(t, dict)]
    out = []
    for table in tables:
        for section in CARGO_SECTIONS:
            for name in table.get(section) or {}:
                m = re.search(r"^\s*(?:\[[^\]]*dependencies\.)?%s\b" % re.escape(name), text, flags=re.M)
                out.append({"name": name, "file": rel, "line": _line(text, m.start()) if m else 1})
    return out


def _notice_names(text: str) -> set[str]:
    return {m.lower() for m in re.findall(r"@?[A-Za-z0-9][A-Za-z0-9._/-]*", text)}


def named(name: str, names: set[str], body: str) -> bool:
    low = name.lower()
    variants = {low, low.replace("_", "-"), low.replace("-", "_")}
    return bool(variants & names) or any(re.search(r"(?<![\w@/.-])%s(?![\w/-])" % re.escape(v), body) for v in variants)


def survey(root: Path, toolchain: dict | None = None) -> dict:
    toolchain = toolchain or {}
    every = files(root)
    deps: list[dict] = []
    problems: list[dict] = []
    package_jsons = [p for p in every if p.name == "package.json"]
    for p in package_jsons:
        if not any((p.parent / n).is_file() for n in ("package-lock.json", "npm-shrinkwrap.json")):
            problems.append({"file": p.relative_to(root).as_posix(), "line": 0, "message": "package.json has no package-lock.json beside it"})
        deps += _npm(root, p)
    requirements = [p for p in every if re.fullmatch(r"requirements[\w.-]*\.txt", p.name)]
    for p in requirements:
        deps += _python(root, p, problems)
    if toolchain.get("python") and not requirements and not any(p.name in PY_LOCKS for p in every):
        problems.append({"file": "", "line": 0, "message": f"the entry asks for Python {toolchain.get('python')} but there is no pinned requirements file or lock file"})
    cargo_tomls = [p for p in every if p.name == "Cargo.toml"]
    for p in cargo_tomls:
        deps += _cargo(root, p)
        if not any((d / "Cargo.lock").is_file() for d in [p.parent, *p.parent.parents] if d.is_relative_to(root)):
            problems.append({"file": p.relative_to(root).as_posix(), "line": 0, "message": "Cargo.toml has no Cargo.lock beside it or above it"})
    notice = root / "NOTICE.md"
    has_notice = notice.is_file() and not notice.is_symlink()
    body = _read(notice).lower() if has_notice else ""
    names = _notice_names(body)
    seen: set[str] = set()
    unique: list[dict] = []
    missing: list[dict] = []
    for dep in deps:
        if dep["name"].lower() in seen:
            continue
        seen.add(dep["name"].lower())
        unique.append(dep)
        if not has_notice or not named(dep["name"], names, body):
            missing.append(dep)
    return {
        "notice": has_notice,
        "dependencies": len(unique),
        "missing": missing,
        "problems": problems,
        "manifests": {"package.json": len(package_jsons), "requirements": len(requirements), "Cargo.toml": len(cargo_tomls)},
    }
