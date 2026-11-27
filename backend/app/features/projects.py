from app.operations import Op, Param, register
from app.services import projects

P_ID = Param("id", help="The project's id (projects_list lists them).", required=True, positional=True)


def listing(limit: int | None = None) -> dict:
    return {"projects": projects.listing(limit)}


def new(**body) -> dict:
    return projects.create(body)


def opened(path=None) -> dict:
    return {"project": projects.open_folder(path)}


def show(id: str) -> dict:
    return {"project": projects.find(id)}


def forget(id: str) -> dict:
    return projects.forget(id)


register(
    "projects",
    Op("projects_list", "Projects", "The projects FormAnything remembers, newest opened first, each with its folder, version, licence and kind, and whether the folder is still there. limit gives only the newest few (the recent projects).", listing, [
        Param("limit", "integer", "Only the newest N projects.", minimum=1, maximum=1000),
    ], route=("GET", "/api/projects")),
    Op("projects_new", "New app", "Make a new Form app from the kit's template in <folder>/<id> and add it to the projects. The app starts Apache-2.0 unless another licence from the registry's list is chosen; any other licence is weighed by the owners at review.", new, [
        Param("name", help="The app's display name, one word such as FormDemo.", required=True, positional=True),
        Param("id", help="The app's id: 2 to 32 lower-case letters, digits and hyphens, starting with a letter, such as formdemo.", required=True, flag="--id"),
        Param("folder", help="An absolute path of the folder to make <folder>/<id> in.", required=True, local_path=True, cli_default="."),
        Param("identifier", help="The reverse-domain identifier, such as ai.nodemode.formdemo (default: the kit's)."),
        Param("kind", help="The catalogue kind, 2 to 24 lower-case letters and hyphens."),
        Param("summary", help="One sentence on what the app does."),
        Param("licence", help="The SPDX licence (default Apache-2.0)."),
        Param("window_port", "integer", "The window's development port, 1024 to 65535.", minimum=1024, maximum=65535),
        Param("engine_port", "integer", "The engine's port, 1024 to 65535.", minimum=1024, maximum=65535),
    ], read_only=False, checks=False, route=("POST", "/api/projects/new")),
    Op("projects_open", "Open folder", "Add an existing Form app folder to the projects. A symbolic link is refused; open the folder it points to.", opened, [
        Param("path", help="The app's folder, an absolute path.", required=True, positional=True, local_path=True),
    ], read_only=False, checks=False, route=("POST", "/api/projects/open")),
    Op("projects_show", "Project", "One project's row: id, name, folder, version, licence, kind, when it was opened and whether its folder is still there.", show, [P_ID], route=("GET", "/api/projects/{id}")),
    Op("projects_forget", "Forget project", "Remove a project from the list. No file is deleted or moved.", forget, [P_ID], read_only=False, route=("DELETE", "/api/projects/{id}")),
)
