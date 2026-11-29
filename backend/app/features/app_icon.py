from app.features.projects import P_ID
from app.operations import Op, Param, register
from app.services import app_icon


def read(id: str) -> dict:
    return app_icon.view(id)


def choose(id: str, path: str) -> dict:
    return app_icon.choose(id, path)


def plain(id: str) -> dict:
    return app_icon.stand_in(id)


choose_op = Op("icon_choose", "Choose the app's icon", "The person's own image becomes the app's icon: a PNG on this computer, square and at least 1024 pixels on each side. FormAnything runs the app's own Tauri icon tool, from the app's installed window packages, to write the set under src-tauri/icons. "
               "The window's own; no agent and no command line may call it.", choose, [
    P_ID,
    Param("path", help="The full path of the PNG image.", required=True),
], read_only=False, route=("POST", "/api/projects/{id}/icon/choose"), cli=None, mcp=False)
plain_op = Op("icon_plain", "Use a plain square for now", "A flat square in the app's accent colour becomes a stand-in icon, made by the app's own Tauri icon tool and marked as the stand-in, so Build's desktop steps can run; "
              "Project's Icon card and Submit's App icon item say it is still the stand-in. The window's own; no agent and no command line may call it.", plain, [P_ID], read_only=False, route=("POST", "/api/projects/{id}/icon/plain"), cli=None, mcp=False)
choose_op.person_only = app_icon.AGENT_SAYS
plain_op.person_only = app_icon.AGENT_SAYS

register(
    "app_icon",
    Op("icon_state", "The app's icon", "Whether the app has its icon set under src-tauri/icons (set), whether it is still FormAnything's plain square stand-in (stand_in), the sentence to show when it is not ready (said), the app's accent colour, "
       "and whether the app's window packages, which hold its Tauri icon tool, are installed. The desktop steps need an icon. " + app_icon.AGENT_SAYS, read, [P_ID],
       route=("GET", "/api/projects/{id}/icon"), cli=("icon", "state")),
    choose_op,
    plain_op,
)
