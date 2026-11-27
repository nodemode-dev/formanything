from app.operations import Op, Param, register
from app.services import family, sources


def _with_source(row: dict, held: dict) -> dict:
    kept = held.get(row["id"])
    release = row.get("release") or {}
    if not kept:
        return {**row, "source": None}
    return {**row, "source": {"tag": kept["tag"], "commit": kept["commit"], "path": kept["path"], "current": kept["tag"] == release.get("tag")}}


def _wanted(row: dict, query: str | None, kind: str | None, mcp: bool | None) -> bool:
    if kind and str(row.get("kind") or "").lower() != kind.lower():
        return False
    if mcp is not None and bool((row.get("agents") or {}).get("mcp")) != mcp:
        return False
    if query:
        words = " ".join(str(row.get(k) or "") for k in ("id", "app", "name", "kind", "summary")).lower()
        return all(part in words for part in query.lower().split())
    return True


def listing(refresh: bool = False, query: str | None = None, kind: str | None = None, mcp: bool | None = None, cached: bool = False) -> dict:
    found = family.family(refresh, cached)
    held = {s["app"]: s for s in sources.listing()["sources"] if s["present"]}
    rows = [_with_source(row, held) for row in found["apps"] if _wanted(row, query, kind, mcp)]
    return {**found, "count": len(rows), "apps": rows}


def one(app: str) -> dict:
    held = {s["app"]: s for s in sources.listing()["sources"] if s["present"]}
    return {"app": _with_source(family.app(app), held)}


register(
    "family",
    Op("family", "Form family", "Every public Form app as formadaptor publishes it in family.json: its id, name, repository, kind, launcher, licence, what it offers (MCP tools, skill packs, the agent dock, an extension host; null where its manifest does not say), and its newest release with tag and date. Read from the network at most every ten minutes and kept in the data folder; with cached the network is never reached. When the file cannot be reached the answer says so plainly and gives the kept copy, or no app when there is none.", listing, [
        Param("refresh", "boolean", "Fetch the file now even when the kept copy is recent."),
        Param("query", help="Only apps whose id, name, kind or summary holds every one of these words, such as \"3d model\"."),
        Param("kind", help="Only apps of this catalogue kind, such as cad."),
        Param("mcp", "boolean", "true: only apps with an MCP server; false: only those without."),
        Param("cached", "boolean", "Never reach the network: answer from the kept copy, or with no app when nothing has been fetched yet."),
    ], open_world=True, route=("GET", "/api/family")),
    Op("family_app", "Family app", "One public Form app from family.json, found by its id, registry name, repository name or launcher, such as formcad or formCAD.", one, [
        Param("app", help="The app's id, registry name or repository name.", required=True, positional=True),
    ], open_world=True, route=("GET", "/api/family/{app}"), cli=("family-app",)),
)
