from pathlib import Path

from app.operations import Op, Param, register
from app.services import build, licences, projects, summary_rule
from app.services.errors import OpError

P_ID = Param("id", help="The project's id (projects_list lists them).", required=True, positional=True)


def listing(limit: int | None = None) -> dict:
    return {"projects": projects.listing(limit)}


def new(**body) -> dict:
    return projects.create(body)


def opened(path=None) -> dict:
    return {"project": projects.open_folder(path)}


def new_ready(**body) -> None:
    projects.validate_new(body)


def _place(path) -> Path | None:
    if not isinstance(path, str) or not path.strip() or not Path(path.strip()).expanduser().is_absolute():
        return None
    try:
        return Path(path.strip()).expanduser().resolve()
    except (OSError, RuntimeError):
        return None


def open_ready(path=None) -> None:
    place = _place(path)
    if place is None:
        raise OpError("invalid_path", "Give the app's folder as a full path, such as /home/you/apps/formdemo, or start it with ~/.", "path")
    if not place.is_dir():
        raise OpError("not_found", f"There is no folder at {place}: check the path's spelling, or choose the folder again.", "path")
    projects.identity(place)


def open_asks(path=None) -> bool:
    place = _place(path)
    return place is None or str(place) not in {row["path"] for row in projects.listing()}


def show(id: str) -> dict:
    return {"project": projects.find(id)}


def forget_ready(id: str) -> None:
    step = build.running_step(id)
    if step is None:
        return
    row = build.build_steps.BY_NAME.get(step)
    raise OpError("build_busy", f"{row.title if row else 'A build step'} is still running for {id}: stop it in Build first, then forget the project. Forgotten now, it would keep running with no Stop to end it.", "id")


def forget(id: str) -> dict:
    forget_ready(id)
    return projects.forget(id)


def ports() -> dict:
    return projects.propose_ports()


def licence_choices(licence: str | None = None) -> dict:
    return licences.choices(licence)


register(
    "projects",
    Op("projects_list", "Projects", "The projects FormAnything remembers, newest opened first, each with its folder, version, licence and kind, and whether the folder is still there. limit gives only the newest few (the recent projects).", listing, [
        Param("limit", "integer", "Only the newest N projects.", minimum=1, maximum=1000),
    ], route=("GET", "/api/projects")),
    Op("projects_new", "New app", "Make a new Form app from one of the kit's starter kits in <folder>/<id> and add it to the projects. "
       "The app starts Apache-2.0 unless another licence is chosen: one of the registry's eight (projects_licences lists them) or any other SPDX id, which is allowed and marked for the owners' decision, never refused. "
       "The kit writes the chosen licence into LICENSE and everywhere the app names it. Answers the project, its starter kit (stack), the licence written, whether it is copyleft, the note on review and the kit's own notes.", new, [
        Param("name", help="The app's display name: one word of 2 to 40 letters and digits, starting with a letter, such as FormDemo (\"Form Demo\" is refused).", required=True, positional=True),
        Param("id", help="The app's id: 2 to 32 lower-case letters and digits, starting with a letter, no hyphen, such as formdemo.", required=True, flag="--id"),
        Param("folder", help="An absolute path of the folder to make <folder>/<id> in.", required=True, local_path=True, cli_default="."),
        Param("identifier", help="The reverse-domain identifier, such as ai.nodemode.formdemo (default: the kit's)."),
        Param("kind", help="The catalogue kind, 2 to 24 lower-case letters and hyphens (default: the id without form, never the template's starter)."),
        Param("summary", help=f"One sentence on what the app does, at most {summary_rule.MAX} characters, without long dashes or emoji."),
        Param("hue", help="The app's hue, its accent and its colour in FormPortal, #rrggbb (default: one the kit picks from the id, far from every family app's hue)."),
        Param("licence", help="The SPDX licence id: " + ", ".join(licences.LICENCES) + " (default " + licences.DEFAULT + "), or any other SPDX id, marked for the owners' decision.", flag="--licence"),
        Param("window_port", "integer", "The window's development port, 1024 to 65535 (default, with engine_port: the block projects_ports proposes).", minimum=1024, maximum=65535),
        Param("engine_port", "integer", "The engine's port, 1024 to 65535.", minimum=1024, maximum=65535),
        Param("stack", help="The starter kit, what the engine is written in: python (the default), go, rust or web (no engine process). stacks_suggest says which suits the idea, stacks_list what each is good for."),
        Param("idea", help="A settled brief's idea id (idea_list): the new app's brief, tied to the project so the stages work through its items."),
    ], read_only=False, approval=True, precheck=new_ready, checks=False, route=("POST", "/api/projects/new")),
    Op("projects_ports", "Ports for a new app", "The window, preview and engine ports New gives an app when none are named: the first block from 6300 and 8300, in steps of ten, that no family app or known project uses and nothing on this computer listens on, so two made apps never share ports.", ports, [], route=("GET", "/api/new/ports"), cli=("projects", "ports")),
    Op("projects_licences", "Licences for a new app", "The licences New offers, from the one list the engine keeps: the registry's eight accepted SPDX ids with Apache-2.0 the default, "
       "each with whether it is copyleft (such an app cannot share code with the family's Apache-2.0 apps) and the sentence on review shown when it is chosen. "
       "Any other SPDX id may be typed instead: with licence, the answer also says of that id whether it is well formed, listed and copyleft, and its sentence.", licence_choices, [
        Param("licence", help="An SPDX id to judge, such as EUPL-1.2.", flag="--licence"),
    ], route=("GET", "/api/new/licences"), cli=("projects", "licences")),
    Op("projects_open", "Open folder", "Add an existing Form app folder to the projects. A symbolic link is refused; open the folder it points to. A folder FormAnything does not list yet needs the person's approval in the FormAnything window, because its files become readable through these tools; a listed one is opened again at once.", opened, [
        Param("path", help="The app's folder, an absolute path.", required=True, positional=True, local_path=True),
    ], read_only=False, approval=True, precheck=open_ready, asks=open_asks, checks=False, route=("POST", "/api/projects/open")),
    Op("projects_show", "Project", "One project's row: id, name, folder, version, licence, kind, bundle identifier, the window, preview and engine ports its files set, when it was opened and whether its folder is still there.", show, [P_ID], route=("GET", "/api/projects/{id}")),
    Op("projects_forget", "Forget project", "Remove a project from the list. No file is deleted or moved. Refused as build_busy while one of its build steps, or the app that Run serves, is running.", forget, [P_ID], read_only=False, approval=True, precheck=forget_ready, destructive=True, route=("DELETE", "/api/projects/{id}")),
)
