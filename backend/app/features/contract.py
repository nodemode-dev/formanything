from app.operations import Op, Param, register
from app.services import contract


def whole(clause: str | None = None, section: int | None = None, level: str | None = None, checked_by: str | None = None) -> dict:
    if clause:
        return {"clause": contract.clause(clause)}
    data = contract.read()
    if section is None and level is None and checked_by is None:
        return data
    kept = []
    for part in data["sections"]:
        if section is not None and part["number"] != section:
            continue
        clauses = [c for c in part["clauses"] if (level is None or c["level"] == level) and (checked_by is None or c[checked_by])]
        if clauses:
            kept.append({**part, "clauses": clauses})
    return {**data, "sections": kept, "filtered": {"section": section, "level": level, "checked_by": checked_by}, "shown": sum(len(p["clauses"]) for p in kept)}


register(
    "contract",
    Op("contract", "Form App Contract", "The kit's Form App Contract as data: its title and version, each section with its clauses, and per clause its number, MUST or SHOULD, whether the kit's tool or an owner's review checks it, and its text. clause gives one clause, such as 6.4; section, level and checked_by narrow the list.", whole, [
        Param("clause", help="One clause's number, such as 6.4.", positional=True),
        Param("section", "integer", "Only this section, 1 to 12.", minimum=1, maximum=99),
        Param("level", help="Only MUST or only SHOULD clauses.", enum=["MUST", "SHOULD"]),
        Param("checked_by", help="Only the clauses the kit's tool checks, or only those an owner checks at review.", enum=["tool", "review"]),
    ], route=("GET", "/api/contract")),
)
