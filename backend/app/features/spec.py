from app.features.projects import P_ID
from app.operations import Op, Param, register
from app.services import projects, spec


def init(id: str) -> dict:
    return spec.init(id)


def read(id: str) -> dict:
    return spec.read(id)


def ready(id: str, **_) -> None:
    projects.folder(id)


def cite(id: str, address: str, kind: str, established: str, title: str | None = None, read: str | None = None) -> dict:
    return spec.cite(id, address, kind, established, title, read)


register(
    "spec",
    Op("spec_init", "Start the spec", "Make the project's clean-room papers from FormAnything's templates: spec/SPEC.md (the app's behaviour as outcomes, each with its source) and spec/PROVENANCE.md (each public source, when it was read and what it established). A file that is already there is kept as it is.", init, [P_ID], read_only=False, approval=True, precheck=ready, route=("POST", "/api/projects/{id}/spec"), cli=("spec", "init")),
    Op("spec_read", "Read the spec", "The project's spec/SPEC.md and spec/PROVENANCE.md, and the provenance entries as data: source id, date read and what each established.", read, [P_ID], route=("GET", "/api/projects/{id}/spec"), cli=("spec", "read")),
    Op("spec_cite", "Add a source", "Append one public source to the project's spec/PROVENANCE.md as the next [Sn] entry: its address, kind, title, the date it was read and what it established. Cite only public pages, documents, standards, videos or the author's own use; never another product's source, binary, help text or data.", cite, [
        P_ID,
        Param("address", help="Where the source is: its web address, or for the author's own use a short description.", required=True),
        Param("kind", help="What kind of source it is, such as \"vendor help page, public\" or \"file format standard\".", required=True),
        Param("established", help="What the source established, in your own words.", required=True),
        Param("title", help="The source's title."),
        Param("read", help="The date it was read, YYYY-MM-DD (default today)."),
    ], read_only=False, approval=True, precheck=ready, route=("POST", "/api/projects/{id}/spec/sources"), cli=("spec", "cite")),
)
