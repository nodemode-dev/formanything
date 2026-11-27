from app.features.projects import P_ID
from app.operations import Op, Param, register
from app.services import build


def start(id: str, steps: str = "all") -> dict:
    return build.start(id, steps)


def ready(id: str, steps: str = "all") -> None:
    build.ready(id, steps)


def status(id: str, since: int = 0, lines: int | None = None) -> dict:
    return build.status(id, since, lines)


def cancel(id: str) -> dict:
    return build.cancel(id)


register(
    "build",
    Op("build_start", "Build", "Run the project's own launcher steps as one job, in its folder, with a fixed argument list and no shell: install --lite, install-desktop, then desktop build (the commands the family's build pipeline calls), or one of them with steps. They install the app's dependencies and build its desktop bundle on this computer, so the person approves it first. Answers at once; build_status follows the log.", start, [
        P_ID,
        Param("steps", help="all (the default), or one step: install, install-desktop or desktop-build.", enum=build.CHOICES, default="all", flag="--steps"),
    ], read_only=False, approval=True, precheck=ready, destructive=True, route=("POST", "/api/projects/{id}/build"), cli=("build", "start")),
    Op("build_status", "Build status", "The project's last build job: its state, each step with its exit code, and the log lines from since on (at most 5000 at a time; next is where to continue).", status, [
        P_ID,
        Param("since", "integer", "The first log line to give (default 0).", minimum=0),
        Param("lines", "integer", "At most this many lines (default and most 5000).", minimum=1, maximum=build.READ_MAX),
    ], route=("GET", "/api/projects/{id}/build"), cli=("build", "status")),
    Op("build_cancel", "Cancel build", "Stop the project's running build job: the running step's process group is asked to stop, then ended after five seconds, and the steps after it are skipped.", cancel, [P_ID], read_only=False, route=("POST", "/api/projects/{id}/build/cancel"), cli=("build", "cancel")),
)
