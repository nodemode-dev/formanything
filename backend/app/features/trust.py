from app.operations import Op, Param, register
from app.services import trust


def listing(project: str | None = None) -> dict:
    return trust.listing(project)


def revoke(project: str, program: str) -> dict:
    return trust.revoke(project, program)


register(
    "trust",
    Op("trust_list", "Trusted agents", "Which agent programs the person trusts, each in one project: the project's id and name, the program (claude, codex, cursor, antigravity or grok) and its name, the folder the trust was given for, "
       "when it was given, and in_force, false when that folder has moved or been replaced since, so the trust no longer applies. A trusted program's calls in a dock tab of its project run without the person's question, "
       "except making a new app, every Submit operation and stopping a build that tab did not start, which always ask. Trust is given only by the person in the FormAnything window and is never given to an agent outside the dock.", listing, [
        Param("project", help="Only this project's trusts (its id).", flag="--project"),
    ], route=("GET", "/api/trust"), cli=("trust", "list")),
    Op("trust_revoke", "Take back trust", "Take back the trust in one program for one project, at once: its next call asks the person again, in a tab that is open too. Only the person's window can do this.", revoke, [
        Param("project", help="The project's id.", required=True),
        Param("program", help="The trusted program.", required=True, enum=list(trust.PROGRAMS)),
    ], read_only=False, route=("POST", "/api/trust/revoke"), cli=None, mcp=False),
)
