from app.operations import Op, Param, register
from app.services import family, sources


def _with_source(row: dict, held: dict) -> dict:
    kept = held.get(row["id"])
    release = row.get("release") or {}
    if not kept:
        return {**row, "source": None}
    return {**row, "source": {"tag": kept["tag"], "commit": kept["commit"], "path": kept["path"], "current": kept["tag"] == release.get("tag")}}


def listing(refresh: bool = False) -> dict:
    found = family.family(refresh)
    held = {s["app"]: s for s in sources.listing()["sources"] if s["present"]}
    return {**found, "apps": [_with_source(row, held) for row in found["apps"]]}


def one(app: str) -> dict:
    held = {s["app"]: s for s in sources.listing()["sources"] if s["present"]}
    return {"app": _with_source(family.app(app), held)}


register(
    "family",
    Op("family", "Form family", "Every public Form app as formadaptor publishes it in family.json: its id, name, repository, kind, launcher, licence, whether it has an MCP server and where its skills live, and its newest release with tag and date. Read from the network at most every ten minutes and kept in the data folder; when the file cannot be reached the answer says so plainly and gives the kept copy, or no app when there is none.", listing, [
        Param("refresh", "boolean", "Fetch the file now even when the kept copy is recent."),
    ], open_world=True, route=("GET", "/api/family")),
    Op("family_app", "Family app", "One public Form app from family.json, found by its id, registry name, repository name or launcher, such as formcad or formCAD.", one, [
        Param("app", help="The app's id, registry name or repository name.", required=True, positional=True),
    ], open_world=True, route=("GET", "/api/family/{app}"), cli=("family-app",)),
)
