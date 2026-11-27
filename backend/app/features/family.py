from app.features.projects import P_ID
from app.operations import Op, Param, register
from app.services import family, licences, projects, sources

RULE = "An Apache-2.0 project takes code only from Apache-2.0 family repositories and reads the rest; a GPL-3.0-only project may take from any family repository; anything else is for the owners' review."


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


def rights(id: str) -> dict:
    project = projects.find(id)
    mine = project.get("licence")
    found = family.family(cached=True)
    held = {s["app"]: s for s in sources.listing()["sources"] if s["present"]}
    rows, counts = [], {licences.TAKE: 0, licences.READ: 0, licences.REVIEW: 0}
    for row in found["apps"]:
        verdict = licences.rights(mine, row.get("licence"))
        counts[verdict["verdict"]] += 1
        folders = []
        for part in (held.get(row["id"]) or {}).get("licences") or []:
            if not part.get("path") or not part.get("licence") or str(row.get("licence") or "").startswith(part["licence"]):
                continue
            folders.append({"path": part["path"], "file": part.get("file"), "licence": part["licence"], **licences.rights(mine, part["licence"])})
        rows.append({"app": row["id"], "name": row.get("name"), "repository": row.get("repository"), "licence": row.get("licence"), **verdict, "folders": folders})
    return {
        "id": id,
        "licence": mine,
        "accepted": licences.accepted(mine),
        "note": licences.note(mine) if mine else licences.OUTSIDE_NOTE.format(licence="No licence"),
        "rule": RULE,
        "family": {k: found[k] for k in ("from", "fetched_at", "message", "count")},
        "counts": counts,
        "apps": rows,
    }


register(
    "family",
    Op("family", "Form family", "Every public Form app as formadaptor publishes it in family.json: its id, name, repository, kind, launcher, licence, "
       "what it offers (MCP tools, skill packs, the agent dock, an extension host; null where its manifest does not say), and its newest release with tag and date. "
       "Read from the network at most every ten minutes and kept in the data folder; with cached the network is never reached. "
       "When the file cannot be reached the answer says so plainly and gives the kept copy, or no app when there is none.", listing, [
        Param("refresh", "boolean", "Fetch the file now even when the kept copy is recent."),
        Param("query", help="Only apps whose id, name, kind or summary holds every one of these words, such as \"3d model\"."),
        Param("kind", help="Only apps of this catalogue kind, such as cad."),
        Param("mcp", "boolean", "true: only apps with an MCP server; false: only those without."),
        Param("cached", "boolean", "Never reach the network: answer from the kept copy, or with no app when nothing has been fetched yet."),
    ], open_world=True, route=("GET", "/api/family")),
    Op("family_app", "Family app", "One public Form app from family.json, found by its id, registry name, repository name or launcher, such as formcad or formCAD.", one, [
        Param("app", help="The app's id, registry name or repository name.", required=True, positional=True),
    ], open_world=True, route=("GET", "/api/family/{app}"), cli=("family-app",)),
    Op("family_rights", "Where code may come from", "For one project, every family app from the kept family list with its licence and a verdict by the family's licence rule: "
       "take (its code may be copied and adapted, keeping attribution), read (read it and describe it in your own words; copy nothing) or review (the owners decide). "
       "The rule: an Apache-2.0 project takes code only from Apache-2.0 repositories; a GPL-3.0-only project may take from any; anything else is for review. "
       "Where an app's source has been pulled, folders whose own licence file names another licence (such as form.ext's Apache-2.0 sdk/ and templates/) get a verdict of their own in folders. "
       "Never reaches the network; fetch the list with family first.",
       rights, [P_ID], route=("GET", "/api/projects/{id}/family"), cli=("family-rights",)),
)
