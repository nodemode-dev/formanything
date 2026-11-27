from app.operations import Op, Param, register
from app.services import family


def listing(refresh: bool = False) -> dict:
    return family.family(refresh)


def one(app: str) -> dict:
    return {"app": family.app(app)}


register(
    "family",
    Op("family", "Form family", "Every public Form app as formadaptor publishes it in family.json: its id, name, repository, kind, launcher, licence, whether it has an MCP server and where its skills live, and its newest release with tag and date. Read from the network at most every ten minutes and kept in the data folder; when the file cannot be reached the answer says so plainly and gives the kept copy, or no app when there is none.", listing, [
        Param("refresh", "boolean", "Fetch the file now even when the kept copy is recent."),
    ], open_world=True, route=("GET", "/api/family")),
    Op("family_app", "Family app", "One public Form app from family.json, found by its id, registry name, repository name or launcher, such as formcad or formCAD.", one, [
        Param("app", help="The app's id, registry name or repository name.", required=True, positional=True),
    ], open_world=True, route=("GET", "/api/family/{app}"), cli=("family-app",)),
)
