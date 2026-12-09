from app.features.projects import P_ID
from app.operations import Op, Param, register
from app.services import projects, submit


def status(id: str) -> dict:
    return submit.status(id)


def ready(id: str, **_) -> None:
    projects.folder(id)


def choose(id: str, registry: str | None = None, author: str | None = None, contact: str | None = None, login: str | None = None, repository: str | None = None, origin: str | None = None) -> dict:
    return submit.choose(id, registry, author, contact, login, repository, origin)


def prepare(id: str) -> dict:
    from app.services import submit_prepare

    return submit_prepare.prepare(id)


def preview(id: str) -> dict:
    from app.services import submit_prepare

    return submit_prepare.preview(id)


def check(id: str) -> dict:
    from app.services import submit_check

    return submit_check.check(id)


def commands(id: str) -> dict:
    from app.services import submit_commands

    return submit_commands.commands(id)


register(
    "submit",
    Op("submit_status", "Submission status", "Everything a submission to formanything-registry needs for the project, each item with its state (ready, missing, warn or unknown), a sentence and the pane or file that fixes it: "
       "the public repository and the commit to review (clean tree, pushed as far as this computer knows, a version tag), the Form App Contract at that commit, the proposed registry entry and products row, a NOTICE row for every direct dependency, "
       "the instead-of line, the clean-room statement and provenance, the licence against the accepted list, the names, the README, screenshot and changelog, the credit and the chosen registry clone. "
       "Also the submission.json it would write and the fields it has no source for, and dock_entries: the files in the project holding an open dock tab's own temporary MCP entry, which the clean-tree item does not count as a change. Reads only; nothing leaves the computer.",
       status, [P_ID], route=("GET", "/api/projects/{id}/submit"), cli=("submit", "status")),
    Op("submit_choose", "Choose registry clone", "Remember, for this project, the local clone of formanything-registry that Prepare writes into and Check runs, and the credit the submission gives: author, contact (an email address or a URL) and GitHub login. "
       "Also the submitted repository, when it is not the one the app's git remote names, and the original repository to credit, when the submitted repository is itself a fork of someone else's work; the fork is always nodemode-dev/<repo> after the submitted repository, which for an app already in nodemode-dev is that repository itself. "
       "An empty registry forgets the clone, so Prepare writes into the project's own dist/submission/<id>/; an empty value forgets what was given. Values left out stay as they are. All of it is kept in the data folder's submission state. Answers the new status.", choose, [
        P_ID,
        Param("registry", help="An absolute path of a local clone of formanything-registry, or empty to use the project's dist/submission/<id>/.", local_path=True, flag="--registry"),
        Param("author", help="The person or organisation to credit, as they want to be named.", flag="--author"),
        Param("contact", help="An email address or a URL where the owners reach the author during the review.", flag="--contact"),
        Param("login", help="The GitHub login of the person made a maintainer of the fork after approval; for an organisation's app, a person who speaks for it (nodemode-dev itself is refused).", flag="--login"),
        Param("repository", help="The public repository the app is submitted from, https://github.com/<owner>/<repo>, when it is not the app's git remote; empty uses the remote.", flag="--repository"),
        Param("origin", help="The original repository to credit, https://github.com/<owner>/<repo>, when the submitted repository is a fork of it; empty credits the submitted repository.", flag="--origin"),
    ], read_only=False, approval=True, precheck=ready, destructive=True, route=("POST", "/api/projects/{id}/submit/choose"), cli=("submit", "choose")),
    Op("submit_prepare", "Prepare submission", "Write the submission folder: submission.json, README.md, PROVENANCE.md and CHANGELOG.md and the app's screenshot, into submissions/<id>/ of the chosen registry clone, or into the project's own dist/submission/<id>/ when none is chosen. "
       "Every word comes from the project's own files (its registry entry, tauri.conf.json, README, spec/PROVENANCE.md, NOTICE.md and CHANGELOG.md); a part with no source is left out and listed in missing with the file that would hold it, never made up. "
       "It is refused while a file it reads is changed in the app's folder and not committed, since the files would then say what the commit does not. "
       "A file the previous Prepare wrote there and this one does not (an old screenshot's name) is removed and listed in removed; nothing else in the folder is touched, and files already there that Prepare did not write are listed in extra, since the registry refuses them. "
       "It also writes the pull request's text, the registry's template filled in from these files, into the data folder. Nothing leaves the computer.",
       prepare, [P_ID], read_only=False, approval=True, precheck=ready, destructive=True, route=("POST", "/api/projects/{id}/submit/prepare"), cli=("submit", "prepare")),
    Op("submit_check", "Check submission", "Run the registry's eight checks (Shape, Repository, The Form App Contract, The proposed registry entry, Dependencies, Refusals, Names, Block list) on the prepared folder: "
       "with a registry clone chosen, its own tools/check.py from that clone, which only reads files, with --source pointing at the project so the commit is read locally and nothing is fetched, "
       "and with formcompiler, formadaptor and formportal when their checkouts sit beside the clone; with no clone, FormAnything's own checks for what it can (Shape, Repository, the contract at the commit, the entry, Dependencies) and NOT RUN for the rest. "
       "Answers each check's status (PASS, FAIL, NOT RUN) with its errors (rule, file, line, message) and notes. "
       "With a clone, once Shape passes, it also runs the clone's tools/handoff.py --preview into a temporary folder and answers handoff: the three files approval would write for formcompiler, FormPortal and formadaptor, read only. "
       "The pull request's text is written again with the report. It runs a program, so the person approves it first.",
       check, [P_ID], read_only=False, approval=True, precheck=ready, route=("POST", "/api/projects/{id}/submit/check"), cli=("submit", "check")),
    Op("submit_commands", "Pull request commands", "The exact commands that branch, commit and push the prepared submission and open the pull request to formanything-registry, in order, for the person to run themselves: "
       "When the app's own commit is not pushed yet, its push comes first. FormAnything never pushes, never signs and never opens the pull request. Each step has its command, a sentence and, when the gh program is on the path, its gh one-line form as text; nothing is run. "
       "The last is the address that opens the pull request with its title and the prepared text (the gh form passes the text's file with --body-file).",
       commands, [P_ID], route=("GET", "/api/projects/{id}/submit/commands"), cli=("submit", "commands")),
    Op("submit_files", "Prepared files", "The submission files as Prepare last wrote them, read back from their folder, with where and when they were written, what was missing and what else is in the folder, "
       "and the pull request's text (body) with the file it is kept in (body_file).", preview, [P_ID], route=("GET", "/api/projects/{id}/submit/files"), cli=("submit", "files")),
)
