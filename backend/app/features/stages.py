from app.features.projects import P_ID
from app.operations import Op, Param, register
from app.services import build_steps, stages


def listing(id: str) -> dict:
    return stages.listing(id)


def prompt(id: str, stage: str, did: str | None = None, saw: str | None = None, expected: str | None = None, step: str | None = None, item: int | None = None) -> dict:
    return stages.prompt(id, stage, did, saw, expected, step, item)


def agent_mark(id: str, item: int, state: str) -> dict:
    return stages.mark(id, item, state, by_agent=True)


def person_mark(id: str, item: int, state: str) -> dict:
    return stages.mark(id, item, state, by_agent=False)


P_ITEM = Param("item", "integer", "The item's place in the brief, counted from 1.", required=True, minimum=1, maximum=1000)

tick_op = Op("stage_tick", "Tick an item", "The person's mark on one item of the brief: done after trying it, or back to todo, doing or stuck. The window's own; no agent and no command line may call it.", person_mark, [
    P_ID,
    P_ITEM,
    Param("state", help="todo, doing, done or stuck.", required=True, enum=list(stages.ITEM_STATES)),
], read_only=False, route=("POST", "/api/projects/{id}/stages/item"), cli=None, mcp=False)
tick_op.person_only = "Only the person ticks an item done, in FormAnything's window, after trying it. Mark it doing or stuck with stage_item."

register(
    "stages",
    Op("stage_list", "The path", "Where the project is on FormAnything's path from an idea to a submission, worked out from its brief and its files: the idea, the app made, the specification, each item of the brief's current round, the round's review, the check, build and run, the desktop app, the papers and Submit, "
       "each with its state and a sentence, and next, the one next thing to do: the stage text to hand an agent (stage_prompt gives it) or the pane where the person does it. A project with no brief still has a path; next says so and offers to write a brief. kit_fixes counts the kit's fixes the app lacks.", listing, [P_ID],
       route=("GET", "/api/projects/{id}/stages"), cli=("stage", "list")),
    Op("stage_prompt", "Stage text", "FormAnything's own text for one stage of the project, filled from its brief and its files, for the person to hand to an agent: specification, build_item (the next item not done, or item), continue, "
       "fault (with did, saw and expected: what the person did, saw and expected), check_failed (the last check's failed clauses), build_step_failed (the failed step, or step, and where its log is), papers, submit_blocked (what Submit lacks), "
       "review (use the app as a first-time person once a round is ticked, then propose the next round with idea_propose), kit_fixes (the kit's fixes this app was made before). Only reads.", prompt, [
        P_ID,
        Param("stage", help="Which stage's text.", required=True, enum=list(stages.STAGES)),
        Param("did", help="For fault: what the person did, step by step."),
        Param("saw", help="For fault: what happened, word for word where there was a message."),
        Param("expected", help="For fault: what should have happened."),
        Param("step", help="For build_step_failed: the build step (default the one that failed).", enum=list(build_steps.NAMES)),
        Param("item", "integer", "For build_item and fault: the item's place in the brief, counted from 1 (default the next not done).", minimum=1, maximum=1000),
    ], route=("POST", "/api/projects/{id}/stages/prompt"), cli=("stage", "prompt")),
    Op("stage_item", "Mark an item", "Mark one item of the project's brief as doing while you build it, or stuck when you cannot go on. Only the person marks an item done, in the window, after trying it.", agent_mark, [
        P_ID,
        P_ITEM,
        Param("state", help="doing or stuck.", required=True, enum=list(stages.AGENT_STATES)),
    ], read_only=False, cli=("stage", "item")),
    tick_op,
)
