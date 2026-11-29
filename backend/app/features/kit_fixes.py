from app.features.projects import P_ID
from app.operations import Op, register
from app.services import kit_fixes

SUMMARY = (
    "The fixes to the kit's app template that this project's app lacks, read from the app's files without running it: {id, count, missing}, "
    "each missing fix as {id, since, title, sees, files, how}, where how says in plain words what to change and where the template does it. "
    "An app that does a fix its own way names it in a HASHOUT_LOG.md as kit fix <id>."
)


def lacking(id: str) -> dict:
    found = kit_fixes.missing(id)
    return {"id": id, "count": len(found), "missing": found}


register(
    "kit_fixes",
    Op("kit_fixes", "Kit fixes missing", SUMMARY, lacking, [P_ID], route=("GET", "/api/projects/{id}/kit-fixes"), cli=("kit-fixes",)),
)
