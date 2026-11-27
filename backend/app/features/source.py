from app.operations import Op, Param, register
from app.services import sources

P_APP = Param("app", help="A public Form app's id, registry name or repository name, such as formcad.", required=True, positional=True)


def pull(app: str) -> dict:
    return sources.get(app)


def listing() -> dict:
    return sources.listing()


def remove(app: str) -> dict:
    return sources.remove(app)


register(
    "source",
    Op("source_get", "Get source", "Bring a public Form app's source onto this computer at its newest released tag: a shallow clone of its public repository into the data folder's sources/, made read only, never into a project. When that tag is already here nothing is fetched. Answers where it is, the tag, the commit and the licence; source_files, source_read and source_search then read it.", pull, [P_APP], read_only=False, open_world=True, route=("POST", "/api/sources/{app}")),
    Op("source_list", "Sources", "The family apps whose source is on this computer, with tag, commit, licence and folder.", listing, route=("GET", "/api/sources")),
    Op("source_remove", "Remove source", "Delete the copy of a family app's source from the data folder. Nothing outside the data folder's sources/ is touched.", remove, [P_APP], read_only=False, route=("DELETE", "/api/sources/{app}")),
)
