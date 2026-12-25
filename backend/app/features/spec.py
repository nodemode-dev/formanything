from app.features.projects import P_ID
from app.operations import Op, Param, register
from app.services import projects, spec
from app.services.errors import OpError


def init(id: str) -> dict:
    return spec.init(id)


def read(id: str) -> dict:
    return spec.read(id)


def ready(id: str, **_) -> None:
    projects.folder(id)


def cite(id: str, address: str, kind: str, established: str, title: str | None = None, read: str | None = None) -> dict:
    return spec.cite(id, address, kind, established, title, read)


def write(id=None, section=None, text=None, base=None) -> dict:
    if not isinstance(id, str):
        raise OpError("bad_request", "id is required", "id")
    if text is None:
        raise OpError("bad_request", "text is required (an empty text empties the section)", "text")
    return spec.write(id, section, text, base)


def write_ready(id=None, section=None, text=None, **_) -> None:
    if not isinstance(id, str):
        raise OpError("bad_request", "id is required", "id")
    if text is None:
        raise OpError("bad_request", "text is required (an empty text empties the section)", "text")
    projects.folder(id)
    spec.checked(section, text)


def undo(id: str) -> dict:
    return spec.undo(id)


def borrow(id: str, app: str, path: str, used_for: str) -> dict:
    return spec.borrow(id, app, path, used_for)


register(
    "spec",
    Op("spec_init", "Start the spec", "Make the project's clean-room papers from FormAnything's templates: spec/SPEC.md (the app's behaviour as outcomes, each with its source) "
       "and spec/PROVENANCE.md (each public source, when it was read and what it established). A file that is already there is kept as it is.",
       init, [P_ID], read_only=False, approval=True, precheck=ready, route=("POST", "/api/projects/{id}/spec"), cli=("spec", "init")),
    Op("spec_read", "Read the spec", "The project's spec/SPEC.md and spec/PROVENANCE.md, and the provenance entries as data: source id, date read and what each established.", read, [P_ID], route=("GET", "/api/projects/{id}/spec"), cli=("spec", "read")),
    Op("spec_cite", "Add a source", "Append one public source to the project's spec/PROVENANCE.md as the next [Sn] entry: its address, kind, title, the date it was read and what it established. Cite only public pages, documents, standards, videos or the author's own use; never another product's source, binary, help text or data.", cite, [
        P_ID,
        Param("address", help="Where the source is: its web address, or for the author's own use a short description.", required=True),
        Param("kind", help="What kind of source it is, such as \"vendor help page, public\" or \"file format standard\".", required=True),
        Param("established", help="What the source established, in your own words.", required=True),
        Param("title", help="The source's title."),
        Param("read", help="The date it was read, YYYY-MM-DD (default today)."),
    ], read_only=False, approval=True, precheck=ready, route=("POST", "/api/projects/{id}/spec/sources"), cli=("spec", "cite")),
    Op("spec_write", "Write a spec section", "Replace one section of the project's specification with new plain text (Markdown, no heading of level one or two). "
       "Sections: goal, non_goals, audience and features, open_questions in spec/SPEC.md; statement (the clean-room statement), sources and borrowed in spec/PROVENANCE.md; "
       "instead_of, the one line saying what the app stands in for, kept as alt_of in apps/products-row.json (at most 60 characters; empty means nothing). A missing section is added in its place. "
       "Give base, the section's base from spec_read, so a change made since is not overwritten. Each write can be undone with spec_undo while the engine runs. Long dashes, emoji and a code block that is not closed are refused.", write, [
        P_ID,
        Param("section", help="Which section.", required=True, enum=list(spec.SECTION)),
        Param("text", help=f"The section's new text, at most {spec.SECTION_MAX} characters; empty empties it.", required=True, shown_max=spec.SECTION_MAX),
        Param("base", help="The section's base from spec_read; a section changed since is refused."),
    ], read_only=False, approval=True, checks=False, precheck=write_ready, route=("POST", "/api/projects/{id}/spec/section"), cli=("spec", "write")),
    Op("spec_undo", "Undo the last spec edit", "Undo the last section write made through spec_write since the engine started, one step each call, putting the section back as it was. Refused when the section has been changed in another way since.", undo, [P_ID], read_only=False, approval=True, precheck=ready, route=("POST", "/api/projects/{id}/spec/undo"), cli=("spec", "undo")),
    Op("spec_borrow", "Record a borrowed part", "Record in the project's spec/PROVENANCE.md, under Borrowed parts, one piece of code taken from a pulled Form family source: "
       "the next [Bn] entry with the app, its repository, the path, the tag and commit it was pulled at, its licence (a folder's own licence file wins over the repository's) and what it is used for. "
       "The answer gives the family rule's verdict for this project (take, read or review); a part the rule says to read only is recorded all the same and the spec's checklist fails until it is gone. "
       "Pull the source first with source_get.", borrow, [
        P_ID,
        Param("app", help="The pulled family app the code came from, such as formcad.", required=True),
        Param("path", help="The file or folder inside that source, such as backend/app/core/guard.py.", required=True),
        Param("used_for", help="What it is used for in this app, in a few words.", required=True),
    ], read_only=False, approval=True, precheck=ready, route=("POST", "/api/projects/{id}/spec/borrowed"), cli=("spec", "borrow")),
)
