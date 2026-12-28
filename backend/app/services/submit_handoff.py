import subprocess
import tempfile
from pathlib import Path

from app.services import paths, runtime
from app.services import submit_sources as sources

TOOL = "tools/handoff.py"
WAIT = 600
HELP_WAIT = 30
FILES = {
    "formcompiler": "formcompiler/apps",
    "formportal": "formportal/catalog/products-row.json",
    "formadaptor": "formadaptor/spec/ids-row.json",
}


def _env() -> dict:
    env = {k: v for k, v in runtime.outside_env().items() if not k.startswith("PYTHON") and k not in ("GH_TOKEN", "GITHUB_TOKEN")}
    env["PYTHONIOENCODING"] = "utf-8"
    return env


def _run(command: list[str], clone: Path, wait: int) -> subprocess.CompletedProcess | None:
    try:
        return subprocess.run(command, cwd=clone, env=_env(), capture_output=True, timeout=wait, stdin=subprocess.DEVNULL, shell=False, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return None


def _local(text: str, places: dict[str, str]) -> str:
    for p, label in sorted(places.items(), key=lambda k: -len(k[0])):
        text = text.replace(p, label)
    return text


def preview(found: dict, folder: Path, python: str) -> dict:
    info = found["registry"]
    clone = Path(info["path"])
    sub = found["submission"]
    out: dict = {"ran": False, "ok": False, "problem": "", "said": [], "files": {}, "entry": None}
    tool = clone / TOOL
    if not tool.is_file() or tool.is_symlink():
        out["problem"] = f"the registry clone has no {TOOL}, so what approval writes is not shown"
        return out
    helped = _run([python, "-I", str(tool), "--help"], clone, HELP_WAIT)
    if helped is None or "--preview" not in helped.stdout.decode("utf-8", "replace"):
        out["problem"] = f"the clone's {TOOL} has no --preview, the read-only run this needs, so nothing is shown rather than a guess; bring the clone up to date with the registry's main"
        return out
    fc = (info.get("family") or {}).get("formcompiler")
    places: dict[str, str] = {}
    with tempfile.TemporaryDirectory(prefix="handoff-", dir=paths.sub("submit")) as tmp:
        dest = Path(tmp) / "preview"
        places[str(dest)] = "a temporary folder"
        command = [python, "-I", str(tool), str(sub["id"]), "--folder", str(folder), "--source", str(found["root"]), "--preview", str(dest)]
        if fc:
            command += ["--formcompiler", fc]
        done = _run(command, clone, WAIT)
        out["ran"] = done is not None
        if done is None:
            out["problem"] = f"the clone's {TOOL} did not finish in {WAIT // 60} minutes or could not start"
            return out
        said = done.stdout.decode("utf-8", "replace").splitlines() + done.stderr.decode("utf-8", "replace").splitlines()
        out["said"] = [_local(line.strip(), places) for line in said if line.strip()]
        out["ok"] = done.returncode == 0
        if not out["ok"] and not out["problem"]:
            out["problem"] = out["said"][-1] if out["said"] else f"the hand-off stopped with exit code {done.returncode}"
        apps = dest / FILES["formcompiler"]
        entries = sorted(apps.glob("*.json")) if apps.is_dir() else []
        if entries:
            out["entry"] = f"apps/{entries[0].name}"
            out["files"]["formcompiler"] = sources.read(dest, f"{FILES['formcompiler']}/{entries[0].name}")
        for key in ("formportal", "formadaptor"):
            out["files"][key] = sources.read(dest, FILES[key])
    return out
