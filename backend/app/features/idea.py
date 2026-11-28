from app.operations import Op, Param, register
from app.services import brief, idea_prompt, projects

P_IDEA = Param("idea", help="The idea's id (idea_list lists them, idea_start makes one).", required=True, positional=True)
TEXT = {
    "name": "The app's name: one word, Form and a noun, 2 to 40 letters and digits, such as FormDemo. The id is made from it.",
    "id": "The app's id, 2 to 32 lower-case letters and digits; made from the name when not given.",
    "kind": "The kind of work it does, 2 to 24 lower-case letters and hyphens, such as viewer.",
    "summary": "One line, at most 200 characters, on what the app does.",
    "instead_of": "What a person uses today that this app stands in for, at most 120 characters; empty for an original app. The only field that may name another product.",
    "who_for": "Who the app is for, at most 300 characters.",
    "rules": "What every stage must respect, such as a licence rule, at most 2000 characters.",
    "words": "The idea in the person's own words, at most 2000 characters.",
}
PERSON = "Settling a brief is the person's own step, in the Idea pane of the FormAnything window: an agent cannot settle or reopen one. Read the brief back to the person and ask them to press Settle."


def start(words: str = "", project: str | None = None) -> dict:
    if project is not None:
        projects.find(project)
    return {"brief": brief.start(words, project)}


def listing() -> dict:
    return {"ideas": brief.listing()}


def read(idea: str) -> dict:
    return {"brief": brief.read(idea)}


def write(idea: str, **fields) -> dict:
    return {"brief": brief.write(idea, fields)}


def item(idea: str, action: str, index: int | None = None, title: str | None = None, detail: str | None = None, state: str | None = None, to: int | None = None) -> dict:
    return {"brief": brief.item(idea, action, index, title, detail, state, to)}


def settle(idea: str) -> dict:
    return {"brief": brief.settle(idea)}


def reopen(idea: str) -> dict:
    return {"brief": brief.reopen(idea)}


def of_project(id: str) -> dict:
    projects.find(id)
    return {"id": id, "brief": brief.read_brief(id)}


def item_state(id: str, index: int, state: str) -> dict:
    return {"brief": brief.set_item_state(id, index, state)}


def prompt(idea: str) -> dict:
    return {"idea": idea, "prompt": idea_prompt.ideation(idea)}


settle_op = Op("idea_settle", "Settle the brief", "Mark a brief settled, so New can make the app from it. The person's own step in the window: an agent's call is refused.", settle, [P_IDEA], read_only=False, route=("POST", "/api/ideas/{idea}/settle"))
reopen_op = Op("idea_reopen", "Reopen the brief", "Make a settled brief a draft again, so it can change. The person's own step in the window: an agent's call is refused.", reopen, [P_IDEA], read_only=False, route=("POST", "/api/ideas/{idea}/reopen"))
settle_op.person_only = PERSON
reopen_op.person_only = PERSON

register(
    "idea",
    Op("idea_start", "Start an idea", "Start a new brief from the person's own words, kept in FormAnything's data folder. With project, start the brief of an app made before FormAnything kept briefs (or answer the one it has). Answers the brief, with its idea id.", start, [
        Param("words", help=TEXT["words"], positional=True),
        Param("project", help="A project's id, to write the brief of an existing app."),
    ], read_only=False, route=("POST", "/api/ideas")),
    Op("idea_list", "Ideas", "Every brief FormAnything keeps, newest changed first: drafts, settled ones and those tied to a project.", listing, [], route=("GET", "/api/ideas")),
    Op("idea_read", "Read a brief", "One brief: name, id, kind, summary, instead_of, who_for, items (each title, detail and state todo, doing, done or stuck), rules, state draft or settled, the project it is tied to, its revision and what it still needs before it can be settled.", read, [P_IDEA], route=("GET", "/api/ideas/{idea}")),
    Op("idea_write", "Write brief fields", "Write one or more fields of a draft brief; fields not given are left as they are, and an empty text clears a field. Text is plain text. Writes only inside FormAnything's data folder.", write, [
        P_IDEA, *[Param(key, help=TEXT[key]) for key in brief.FIELDS],
    ], read_only=False, route=("POST", "/api/ideas/{idea}")),
    Op("idea_item", "Change the brief's list", "Change the ordered list of what a person must be able to do: add (title, detail, at index or at the end), edit (index, title and or detail), move (index to to), remove (index), or state (index, state todo, doing, done or stuck). At most 40 items.", item, [
        P_IDEA,
        Param("action", help="add, edit, move, remove or state.", required=True, enum=["add", "edit", "move", "remove", "state"]),
        Param("index", "integer", "The item's place, from 0.", minimum=0, maximum=39),
        Param("title", help="What a person must be able to do, in a few words, at most 120 characters."),
        Param("detail", help="One or two sentences on it, at most 600 characters."),
        Param("state", help="todo, doing, done or stuck.", enum=list(brief.STATES)),
        Param("to", "integer", "With move: the new place, from 0.", minimum=0, maximum=39),
    ], read_only=False, route=("POST", "/api/ideas/{idea}/items")),
    settle_op,
    reopen_op,
    Op("idea_prompt", "Ideation prompt", "The first message FormAnything gives an agent tab that works out this idea with the person.", prompt, [P_IDEA], route=("GET", "/api/ideas/{idea}/prompt")),
    Op("idea_of_project", "A project's brief", "The brief tied to a project, or null for a project made before FormAnything kept briefs.", of_project, [
        Param("id", help="The project's id (projects_list lists them).", required=True, positional=True),
    ], route=("GET", "/api/projects/{id}/brief"), cli=("idea", "project")),
    Op("idea_item_state", "Mark a brief's item", "Set one item of a project's brief to todo, doing, done or stuck, as the stages go.", item_state, [
        Param("id", help="The project's id.", required=True, positional=True),
        Param("index", "integer", "The item's place, from 0.", required=True, minimum=0, maximum=39),
        Param("state", help="todo, doing, done or stuck.", required=True, enum=list(brief.STATES)),
    ], read_only=False, route=("POST", "/api/projects/{id}/brief/item"), cli=("idea", "mark")),
)
