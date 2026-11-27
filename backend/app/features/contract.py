from app.operations import Op, Param, register
from app.services import contract


def whole(clause: str | None = None) -> dict:
    if clause:
        return {"clause": contract.clause(clause)}
    return contract.read()


register(
    "contract",
    Op("contract", "Form App Contract", "The kit's Form App Contract as data: its title and version, each section with its clauses, and per clause its number, MUST or SHOULD, whether the kit's tool or an owner's review checks it, and its text. clause gives one clause, such as 6.4.", whole, [
        Param("clause", help="One clause's number, such as 6.4.", positional=True),
    ], route=("GET", "/api/contract")),
)
