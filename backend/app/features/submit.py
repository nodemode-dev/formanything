from app.features.projects import P_ID
from app.operations import Op, Param, register
from app.services import projects, submit


def status(id: str) -> dict:
    return submit.status(id)


def ready(id: str, **_) -> None:
    projects.folder(id)


def choose(id: str, registry: str | None = None, author: str | None = None, contact: str | None = None, login: str | None = None) -> dict:
    return submit.choose(id, registry, author, contact, login)


register(
    "submit",
    Op("submit_status", "Submission status", "Everything a submission to formanything-registry needs for the project, each item with its state (ready, missing, warn or unknown), a sentence and the pane or file that fixes it: the public repository and the commit to review (clean tree, pushed as far as this computer knows, a version tag), the Form App Contract at that commit, the proposed registry entry and products row, a NOTICE row for every direct dependency, the instead-of line, the clean-room statement and provenance, the licence against the accepted list, the names, the README, screenshot and changelog, the credit and the chosen registry clone. Also the submission.json it would write and the fields it has no source for. Reads only; nothing leaves the computer.", status, [P_ID], route=("GET", "/api/projects/{id}/submit"), cli=("submit", "status")),
    Op("submit_choose", "Choose registry clone", "Remember, for this project, the local clone of formanything-registry that Prepare writes into and Check runs, and the credit the submission gives: author, contact (an email address or a URL) and GitHub login. An empty registry forgets the clone, so Prepare writes into the project's own dist/submission/<id>/. Values left out stay as they are. Answers the new status.", choose, [
        P_ID,
        Param("registry", help="An absolute path of a local clone of formanything-registry, or empty to use the project's dist/submission/<id>/.", local_path=True, flag="--registry"),
        Param("author", help="The person or organisation to credit, as they want to be named.", flag="--author"),
        Param("contact", help="An email address or a URL where the owners reach the author during the review.", flag="--contact"),
        Param("login", help="The author's GitHub login, made a maintainer of the fork after approval.", flag="--login"),
    ], read_only=False, approval=True, precheck=ready, route=("POST", "/api/projects/{id}/submit/choose"), cli=("submit", "choose")),
)
