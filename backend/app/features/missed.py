from app.operations import Op, Param, register
from app.services import missed

PERSON = "Only the person answers a missed question, in the FormAnything window. Ask them to look at missed questions in the status bar, or ask again once."
P_QID = Param("id", help="The missed question's id, from missed_list.", required=True)


def listing(project: str | None = None) -> dict:
    return missed.listing(project)


def allow(id: str) -> dict:
    return missed.allow(id)


def dismiss(id: str) -> dict:
    return missed.dismiss(id)


allow_op = Op("missed_allow", "Allow when it asks again", "The person's answer to one missed question: the same operation, with exactly the same arguments, from the same program in the same project, runs once without asking if it comes within 30 minutes. "
              "Used once, then gone; nothing broader is allowed. The window's own; no agent and no command line may call it.", allow, [P_QID], read_only=False, route=("POST", "/api/missed/allow"), cli=None, mcp=False)
dismiss_op = Op("missed_dismiss", "Dismiss a missed question", "Forget one missed question, and the allowance on it if there was one. The window's own; no agent and no command line may call it.", dismiss, [P_QID], read_only=False, route=("POST", "/api/missed/dismiss"), cli=None, mcp=False)
allow_op.person_only = PERSON
dismiss_op.person_only = PERSON

register(
    "missed",
    Op("missed_list", "Missed questions", "The questions FormAnything asked the person for an agent's call and nobody answered within two minutes, newest first, kept only while the engine runs: what was asked in the words the window used, "
       "the operation and its arguments, who asked, the project, when, and state, missed or allowed (the person chose Allow when it asks again; until is when that ends). An agent reads this to see what it is waiting for; only the person answers.", listing, [
        Param("project", help="Only this project's missed questions (its id).", flag="--project"),
    ], route=("GET", "/api/missed"), cli=("missed", "list")),
    allow_op,
    dismiss_op,
)
