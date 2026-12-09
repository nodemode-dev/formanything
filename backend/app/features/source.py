from app.operations import Op, Param, register
from app.services import family, source_read, sources
from app.services.errors import OpError

P_APP = Param("app", help="A public Form app's id, registry name or repository name, such as formcad.", required=True, positional=True)


def pull(app: str) -> dict:
    return sources.get(app)


def pull_ready(app: str) -> None:
    row = family.app(app)
    if not row.get("release"):
        raise OpError("no_release", f"{row['name']} has no published release yet, so there is no released tag to read", "app")


def pull_fetches(app: str) -> bool:
    row = family.app(app)
    tag = (row.get("release") or {}).get("tag")
    held = next((s for s in sources.listing()["sources"] if s["app"] == row["id"]), None)
    return held is None or not held["present"] or held["tag"] != tag


def listing() -> dict:
    return sources.listing()


def remove(app: str) -> dict:
    return sources.remove(app)


register(
    "source",
    Op("source_get", "Get source", "Bring a public Form app's source onto this computer at its newest released tag: a shallow clone of its public repository into the data folder's sources/, made read only, never into a project. "
       "When FORMANYTHING_SOURCES_FROM names a folder holding a git clone of the repository under its own name, the copy is taken from that clone instead, at the released tag when the clone has it and at its checked-out commit when it does not, and the answer says so. "
       "When that tag is already here nothing is fetched. Answers where it is, the tag, the commit, how and from where it was pulled, when, its file count and size, and the licence; source_files, source_read and source_search then read it. "
       "A pull that fetches needs the person's approval in the FormAnything window, because it brings code from the network onto this computer.", pull, [P_APP], read_only=False, approval=True, precheck=pull_ready, asks=pull_fetches, open_world=True, route=("POST", "/api/sources/{app}")),
    Op("source_list", "Sources", "The family apps whose source is on this computer, with tag, commit, licence and folder.", listing, route=("GET", "/api/sources")),
    Op("source_remove", "Remove source", "Delete the copy of a family app's source from the data folder. Nothing outside the data folder's sources/ is touched.", remove, [P_APP], read_only=False, approval=True, destructive=True, route=("DELETE", "/api/sources/{app}")),
    Op("source_files", "Source files", "The files of a pulled source with their sizes: all of them, one folder (under) or those matching a glob such as *.py or backend/app/*.", source_read.files, [
        P_APP,
        Param("under", help="Only this folder of the source, such as backend/app."),
        Param("glob", help="Only paths or file names matching this pattern."),
        Param("limit", "integer", "At most this many rows (default 2000).", minimum=1, maximum=source_read.LIST_MAX),
    ], route=("GET", "/api/sources/{app}/files"), cli=("source", "files")),
    Op("source_read", "Read source file", "Read one text file of a pulled source by lines, 400 at a time unless lines says otherwise. Symbolic links and paths outside the source are refused.", source_read.read, [
        P_APP,
        Param("path", help="The file's path inside the source, such as README.md.", required=True, positional=True),
        Param("start", "integer", "The first line to read (default 1).", minimum=1),
        Param("lines", "integer", "How many lines (default 400, at most 2000).", minimum=1, maximum=source_read.LINES_MAX),
    ], route=("GET", "/api/sources/{app}/file")),
    Op("source_search", "Search source", "Search a pulled source for words, or a regular expression with regex: each match with its file, line and text. Binary files and files over 1 MB are skipped.", source_read.search, [
        P_APP,
        Param("query", help="The words to find, or a regular expression with regex.", required=True, positional=True),
        Param("glob", help="Only files whose path or name matches this pattern, such as *.ts."),
        Param("under", help="Only this folder of the source, such as backend/app."),
        Param("regex", "boolean", "Treat query as a regular expression."),
        Param("case", "boolean", "Match upper and lower case exactly."),
        Param("limit", "integer", "At most this many matches (default 60, at most 500).", minimum=1, maximum=source_read.SEARCH_MAX),
        Param("context", "integer", "Lines of context before and after each match (default 0, at most 5).", minimum=0, maximum=source_read.CONTEXT_MAX),
    ], route=("GET", "/api/sources/{app}/search")),
    Op("source_search_all", "Search all pulled source", "Search every pulled family source at once (or those named in apps) for a symbol or phrase: results grouped by app and file, each match with its line, a few lines of context around it, and the tag and commit it was read at. Reads only what source_get already brought onto this computer; never reaches the network.", source_read.search_all, [
        Param("query", help="The symbol or phrase to find, or a regular expression with regex.", required=True, positional=True),
        Param("apps", help="Only these pulled apps, comma separated, such as formcad,formvis."),
        Param("glob", help="Only files whose path or name matches this pattern, such as *.ts."),
        Param("regex", "boolean", "Treat query as a regular expression."),
        Param("case", "boolean", "Match upper and lower case exactly."),
        Param("limit", "integer", "At most this many matches in all (default 60, at most 500).", minimum=1, maximum=source_read.SEARCH_MAX),
        Param("context", "integer", "Lines of context before and after each match (default 0, at most 5).", minimum=0, maximum=source_read.CONTEXT_MAX),
    ], route=("GET", "/api/source-search"), cli=("source", "search-all")),
)
