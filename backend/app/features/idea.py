from app.operations import Op, Param, register
from app.services import brief, idea_prompt, projects
from app.services.errors import OpError

P_IDEA = Param("idea", help="The idea's id (idea_list lists them, idea_start makes one).", required=True, positional=True)
TEXT = {
    "name": "The app's name: one word, Form and a noun, 2 to 40 letters and digits, such as FormDemo. The id is made from it.",
    "id": "The app's id, 2 to 32 lower-case letters and digits; made from the name when not given.",
    "kind": "The kind of work it does, 2 to 24 lower-case letters and hyphens, such as viewer.",
    "summary": f"One line, at most {brief.LIMITS['summary']} characters, on what the app does, without long dashes or emoji.",
    "instead_of": "What a person uses today that this app stands in for, at most 120 characters; empty for an original app. The only field that may name another product.",
    "who_for": "Who the app is for, at most 300 characters.",
    "rules": "What every stage must respect, such as a licence rule, at most 2000 characters.",
    "words": "The idea in the person's own words, at most 2000 characters.",
}
PERSON = "Settling a brief is the person's own step, in Ideas or the project's Brief in the FormAnything window: an agent cannot settle or reopen one. Read the brief back to the person and ask them to press Settle."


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


def item(idea: str, action: str, index: int | None = None, title: str | None = None, detail: str | None = None, to: int | None = None, evidence: str | None = None, round: int | None = None, state: str | None = None) -> dict:
    if state is not None and action != "add":
        raise OpError("bad_request", "state is given only with add: todo, or proposed for an item the person has not agreed to yet.", "state")
    return {"brief": brief.item(idea, action, index, title, detail, state, to, evidence, round)}


def propose(project: str, items: list | None = None, notes: str = "") -> dict:
    projects.find(project)
    return {"brief": brief.propose(project, items if items is not None else [], notes)}


def accept(idea: str, index: int) -> dict:
    return {"brief": brief.accept(idea, index)}


def drop(idea: str, index: int) -> dict:
    return {"brief": brief.drop(idea, index)}


def order(idea: str, index: int, to: int) -> dict:
    return {"brief": brief.order(idea, index, to)}


def round_start(idea: str) -> dict:
    return {"brief": brief.round_start(idea)}


def tick_found(idea: str) -> dict:
    return brief.tick_found(idea)


def settle(idea: str) -> dict:
    return {"brief": brief.settle(idea)}


def reopen(idea: str) -> dict:
    return {"brief": brief.reopen(idea)}


def of_project(id: str) -> dict:
    projects.find(id)
    return {"id": id, "brief": brief.read_brief(id)}


def prompt(idea: str) -> dict:
    return {"idea": idea, "prompt": idea_prompt.ideation(idea)}


settle_op = Op("idea_settle", "Settle the brief", "Mark a brief settled, so New can make the app from it. The person's own step in the window: an agent's call is refused.", settle, [P_IDEA], read_only=False, route=("POST", "/api/ideas/{idea}/settle"))
reopen_op = Op("idea_reopen", "Reopen the brief", "Make a settled brief a draft again, so it can change. The person's own step in the window: an agent's call is refused.", reopen, [P_IDEA], read_only=False, route=("POST", "/api/ideas/{idea}/reopen"))
settle_op.person_only = PERSON
reopen_op.person_only = PERSON
P_INDEX = Param("index", "integer", "The item's place in the brief, from 0.", required=True, minimum=0, maximum=39)
ROUNDS = "Accepting, dropping and ordering proposed items, starting a round and ticking what was found built are the person's own steps, in the project's Brief in the FormAnything window: an agent cannot take them. Tell the person what you proposed or found and ask them to look in Brief."
person_ops = [
    Op("idea_accept", "Accept a proposed item", "The person takes a proposed item into the brief: it becomes todo in the round it was proposed for. The window's own.", accept, [P_IDEA, P_INDEX], read_only=False, route=("POST", "/api/ideas/{idea}/accept")),
    Op("idea_drop", "Drop a proposed item", "The person leaves a proposed item out of the brief. Only a proposed item can be dropped here. The window's own.", drop, [P_IDEA, P_INDEX], read_only=False, route=("POST", "/api/ideas/{idea}/drop")),
    Op("idea_order", "Move an item", "The person moves an item of the brief to another place, settled or not. The window's own.", order, [
        P_IDEA, P_INDEX, Param("to", "integer", "The new place, from 0.", required=True, minimum=0, maximum=39),
    ], read_only=False, route=("POST", "/api/ideas/{idea}/order")),
    Op("idea_round_start", "Start the next round", "The person starts the next round of the brief once every item of this round is ticked done, no proposed item waits and the next round has items. The window's own.", round_start, [P_IDEA], read_only=False, route=("POST", "/api/ideas/{idea}/round")),
    Op("idea_tick_found", "Tick what the agent found built", "The person ticks done every item an agent found already working in an app that exists (each item with evidence). The window's own.", tick_found, [P_IDEA], read_only=False, route=("POST", "/api/ideas/{idea}/tick-found")),
]
for _op in person_ops:
    _op.person_only = ROUNDS
    _op.cli = None
    _op.mcp = False

register(
    "idea",
    Op("idea_start", "Start an idea", "Start a new brief from the person's own words, kept in FormAnything's data folder. With project, start the brief of an app made before FormAnything kept briefs (or answer the one it has). Answers the brief, with its idea id.", start, [
        Param("words", help=TEXT["words"], positional=True),
        Param("project", help="A project's id, to write the brief of an existing app."),
    ], read_only=False, route=("POST", "/api/ideas")),
    Op("idea_list", "Ideas", "Every brief FormAnything keeps, newest changed first: drafts, settled ones and those tied to a project.", listing, [], route=("GET", "/api/ideas")),
    Op("idea_read", "Read a brief", "One brief: name, id, kind, summary, instead_of, who_for, items (each title, detail, state todo, doing, done, stuck or proposed, its round and any evidence), rules, state draft or settled, "
       "the round being built, the reviews, the project it is tied to, its revision and what it still needs before it can be settled.", read, [P_IDEA], route=("GET", "/api/ideas/{idea}")),
    Op("idea_write", "Write brief fields", "Write one or more fields of a draft brief; fields not given are left as they are, and an empty text clears a field. Text is plain text. Writes only inside FormAnything's data folder.", write, [
        P_IDEA, *[Param(key, help=TEXT[key]) for key in brief.FIELDS],
    ], read_only=False, route=("POST", "/api/ideas/{idea}")),
    Op("idea_item", "Change the brief's list", "Change the ordered list of what a person must be able to do: add (title, detail, at index or at the end), edit (index, title and or detail), move (index to to) or remove (index). "
       "At most 40 items; a new item starts todo. An item's state is the stages' business: an agent marks it doing or stuck with stage_item, and only the person ticks it done in the window.", item, [
        P_IDEA,
        Param("action", help="add, edit, move or remove.", required=True, enum=["add", "edit", "move", "remove"]),
        Param("index", "integer", "The item's place, from 0.", minimum=0, maximum=39),
        Param("title", help="What a person must be able to do, in a few words, at most 120 characters."),
        Param("detail", help="One or two sentences on it, at most 600 characters."),
        Param("to", "integer", "With move: the new place, from 0.", minimum=0, maximum=39),
        Param("evidence", help="For the brief of an app that already exists: where you saw this item working (the command, the menu entry or the file), at most 600 characters. The person ticks such items done after looking."),
        Param("round", "integer", "The round the item belongs to, from 1 (default the brief's round, or the next one for a proposed item). Things the person wants later go in round 2 or more.", minimum=1, maximum=brief.ROUND_MAX),
        Param("state", help="With add only: todo (the default), or proposed for something missing that the person has not agreed to yet.", enum=list(brief.ADD_STATES)),
    ], read_only=False, route=("POST", "/api/ideas/{idea}/items")),
    Op("idea_propose", "Propose the next round", "After a review of a settled brief's round: propose what a person still needs, as items for the next round, and the review's notes. Each item lands proposed, after the others, and waits for the person to accept or drop it in the Idea pane; no existing item changes. "
       "An agent never accepts an item, starts a round or ticks an item done.", propose, [
        Param("project", help="The project's id (projects_list lists them).", required=True, positional=True),
        Param("items", "array", f"The proposed items, at most {brief.PROPOSE_MAX}, in the order that matters: each {{\"title\": what a person must be able to do, at most 120 characters, \"detail\": one or two sentences, at most 600}}.",
              items={"type": "object", "properties": {"title": {"type": "string", "maxLength": brief.LIMITS["title"]}, "detail": {"type": "string", "maxLength": brief.LIMITS["detail"]}}, "required": ["title"], "additionalProperties": False}),
        Param("notes", help=f"The review's notes in plain text, at most {brief.NOTES_MAX} characters: what a first-time person tripped on, what is missing and why the items are proposed."),
    ], read_only=False, route=("POST", "/api/projects/{project}/brief/propose"), cli=("idea", "propose")),
    settle_op,
    reopen_op,
    *person_ops,
    Op("idea_prompt", "Ideation prompt", "The first message FormAnything gives an agent tab that works out this idea with the person.", prompt, [P_IDEA], route=("GET", "/api/ideas/{idea}/prompt")),
    Op("idea_of_project", "A project's brief", "The brief tied to a project, or null for a project made before FormAnything kept briefs.", of_project, [
        Param("id", help="The project's id (projects_list lists them).", required=True, positional=True),
    ], route=("GET", "/api/projects/{id}/brief"), cli=("idea", "project")),
)
