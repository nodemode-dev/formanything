from fastapi import APIRouter

from app.services import project_files, projects
from app.services.errors import OpError, answer

router = APIRouter(prefix="/api/projects", tags=["projects"])


@router.get("/{pid}/tree")
def project_tree(pid: str):
    try:
        return project_files.tree(projects.folder(pid))
    except OpError as err:
        return answer(err)


@router.get("/{pid}/file")
def project_file(pid: str, path: str = ""):
    try:
        return project_files.read_text(projects.folder(pid), path)
    except OpError as err:
        return answer(err)
