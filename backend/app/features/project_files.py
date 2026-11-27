from app.features.projects import P_ID
from app.operations import Op, Param, register
from app.services import project_files, projects


def tree(id: str) -> dict:
    return project_files.tree(projects.folder(id))


def read(id: str, path: str = "") -> dict:
    return project_files.read_text(projects.folder(id), path)


register(
    "project_files",
    Op("projects_tree", "Project files", "A project's files and folders, sorted by path, without installs and build output; a symbolic link is shown as a link and never entered.", tree, [P_ID], route=("GET", "/api/projects/{id}/tree")),
    Op("projects_file", "Read project file", "One text file inside a project, read only, at most 1 MB. A path outside the project, a symbolic link and a file that is not text are refused.", read, [
        P_ID,
        Param("path", help="The file's path inside the project, such as README.md.", required=True, positional=True),
    ], checks=False, route=("GET", "/api/projects/{id}/file")),
)
