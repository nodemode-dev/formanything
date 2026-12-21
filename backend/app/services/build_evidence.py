import os
import re
import tomllib
from datetime import datetime, timezone
from pathlib import Path

from app.services import build_steps, projects

NONE = {"found": False, "what": "", "when": ""}


def _when(stamp: float) -> str:
    return datetime.fromtimestamp(stamp, timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _stamp(path: Path) -> float | None:
    try:
        return path.stat().st_mtime
    except OSError:
        return None


def _real(path: Path, folder: bool = False) -> bool:
    try:
        return not path.is_symlink() and (path.is_dir() if folder else path.is_file())
    except OSError:
        return False


def _row(what: str, stamps: list[float | None], **more) -> dict:
    kept = [s for s in stamps if s is not None]
    return {"found": True, "what": what, "when": _when(max(kept)) if kept else "", **more}


def _venv_python(root: Path) -> Path | None:
    venv = root / "backend" / "venv"
    for rel in ("bin/python", "Scripts/python.exe"):
        if (venv / rel).exists():
            return venv / rel
    return None


def _install(root: Path) -> dict:
    modules = root / "frontend" / "node_modules"
    lock = modules / ".package-lock.json"
    if build_steps.stack(root) != "python":
        return _row("frontend/node_modules", [_stamp(lock if lock.exists() else modules)]) if _real(modules, True) else dict(NONE)
    if _venv_python(root) is None or not _real(modules, True):
        return dict(NONE)
    return _row("backend/venv and frontend/node_modules", [_stamp(root / "backend" / "venv" / "pyvenv.cfg"), _stamp(lock if lock.exists() else modules)])


def _install_desktop(root: Path) -> dict:
    venv = root / "backend" / "venv"
    found = [p for p in [*venv.glob("lib/python3*/site-packages/PyInstaller"), venv / "Lib" / "site-packages" / "PyInstaller"] if _real(p, True)]
    tauri = [p for p in (root / "frontend" / "node_modules" / ".bin" / "tauri", root / "frontend" / "node_modules" / ".bin" / "tauri.cmd") if p.exists()]
    if tauri and build_steps.stack(root) != "python":
        return _row("the Tauri command line in frontend/node_modules", [_stamp(tauri[0])])
    if not found or not tauri:
        return dict(NONE)
    return _row("PyInstaller in backend/venv and the Tauri command line in frontend/node_modules", [_stamp(found[0]), _stamp(tauri[0])])


def _window(root: Path) -> dict:
    index = root / "frontend" / "dist" / "index.html"
    return _row("frontend/dist/index.html", [_stamp(index)]) if _real(index) else dict(NONE)


def _freeze(root: Path) -> dict:
    engine = build_steps.frozen_engine(root)
    if engine is None:
        return dict(NONE)
    return _row(engine.relative_to(root).as_posix(), [_stamp(engine)])


def _crate(root: Path) -> str | None:
    try:
        data = tomllib.loads((root / "src-tauri" / "Cargo.toml").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    name = (data.get("package") or {}).get("name") if isinstance(data, dict) else None
    return name if isinstance(name, str) and re.fullmatch(r"[A-Za-z0-9_-]+", name) else None


def _shown(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return str(path)


def _cargo(root: Path) -> dict:
    crate = _crate(root)
    if crate is None:
        return dict(NONE)
    names = {crate, crate.replace("-", "_")}
    for base in build_steps.bundle_roots(root):
        for profile in ("debug", "release"):
            prints = base / profile / ".fingerprint"
            if not _real(prints, True):
                continue
            hits = [p for p in prints.iterdir() if p.is_dir() and p.name.rsplit("-", 1)[0] in names]
            if hits:
                newest = max(hits, key=lambda p: _stamp(p) or 0)
                return _row(f"the shell's Rust code compiled in {_shown(base / profile, root)}", [_stamp(newest)])
    return dict(NONE)


def _product(root: Path) -> str | None:
    name = build_steps._shell_conf(root).get("productName")
    return name if isinstance(name, str) and name.strip() else None


def bundles(root: Path) -> list[dict]:
    own = root / "src-tauri" / "target"
    product = (_product(root) or "").lower()
    keys = {product, product.replace(" ", "-"), product.replace(" ", "_")} - {""}
    out = []
    for made in build_steps.bundles(root, 0):
        path = Path(made["path"])
        if not str(path).startswith(str(own) + os.sep) and not any(path.name.lower().startswith(k) for k in keys):
            continue
        stamp = _stamp(path)
        out.append({**made, "when": _when(stamp) if stamp else ""})
    return out


def _desktop(root: Path) -> dict:
    made = bundles(root)
    if not made:
        return dict(NONE)
    what = ", ".join(f"{b['name']} ({build_size(b['bytes'])})" for b in made)
    return _row(what, [_stamp(Path(b["path"])) for b in made], bundles=made)


def build_size(count: int) -> str:
    if count < 1024 * 1024:
        return f"{max(1, round(count / 1024))} kB"
    if count < 1024 ** 3:
        return f"{count / 1024 / 1024:.1f} MB"
    return f"{count / 1024 ** 3:.2f} GB"


READERS = {
    "install": _install,
    "install-desktop": _install_desktop,
    "build": _window,
    "freeze": _freeze,
    "cargo-check": _cargo,
    "desktop-build": _desktop,
}


def of_root(root: Path) -> dict[str, dict]:
    out = {}
    for name in build_steps.NAMES:
        reader = READERS.get(name)
        try:
            out[name] = reader(root) if reader else dict(NONE)
        except OSError:
            out[name] = dict(NONE)
    return out


def evidence(project_id: str) -> dict[str, dict]:
    return of_root(projects.folder(project_id))
