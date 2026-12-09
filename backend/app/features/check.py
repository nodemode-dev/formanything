from pathlib import Path

from app.features.projects import P_ID
from app.operations import Op, Param, register
from app.services import projects
from app.services.bus import bus
from app.services.errors import OpError


def check(id: str) -> dict:
    report = projects.check(id)
    bus.emit("project.checked", {"id": id, "ok": report.get("ok"), "counts": report.get("counts")})
    return report


def last(id: str) -> dict:
    return projects.last_check(id)


def folder(folder: str) -> dict:
    path = Path(folder).expanduser()
    if not path.is_absolute():
        raise OpError("invalid_folder", "Give the folder to check as a full path, such as /home/you/apps/formdemo, or start it with ~/.", "folder")
    return projects.check_folder(path.resolve())


def folder_unlisted(folder: str) -> bool:
    try:
        path = Path(folder).expanduser().resolve()
    except (OSError, RuntimeError):
        return True
    for row in projects.listing():
        root = Path(row["path"]).resolve()
        if path == root or root in path.parents:
            return False
    return True


def resolve(listed: set[str], args: dict) -> tuple[str, dict]:
    target = str(args.get("id") or "")
    if target in listed:
        return "check", {"id": target}
    return "check_folder", {"folder": target}


register(
    "check",
    Op("check", "Check", "Check a project against the Form App Contract with the kit's checker and keep the report as the project's last check. The report lists every clause the tool reads with its state, and each finding with its rule, file and line; ok is false when a MUST clause fails. On the command line the target may also be a folder.", check, [
        Param("id", help="The project's id, or on the command line an app folder.", required=True, positional=True),
    ], read_only=False, route=("POST", "/api/projects/{id}/check"), resolve=resolve),
    Op("check_last", "Last check", "A project's last check as the engine kept it: {id, checked_at, report}, with report null when it was never checked.", last, [P_ID], route=("GET", "/api/projects/{id}/check"), cli=("last-check",)),
    Op("check_folder", "Check folder", "Check any app folder against the Form App Contract without adding it to the projects. Nothing is kept. A folder that is not inside a listed project waits for the person's approval in the window, because the report quotes its files.", folder, [
        Param("folder", help="The app's folder, an absolute path.", required=True, positional=True, local_path=True),
    ], approval=True, asks=folder_unlisted, cli=None),
)
