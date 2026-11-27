from app.features.projects import P_ID
from app.operations import Op, Param, register
from app.services import build


def start(id: str, steps: str = "all") -> dict:
    return build.start(id, steps)


def ready(id: str, steps: str = "all") -> None:
    build.ready(id, steps)


def asked_for(id: str, steps: str = "all") -> str:
    if steps == "all":
        return "every step this computer can run, up to the desktop build"
    row = build.build_steps.BY_NAME.get(steps)
    return f"the {row.title} step" if row else steps


def status(id: str, step: str | None = None, since: int = 0, lines: int | None = None) -> dict:
    return build.status(id, step, since, lines)


def steps(id: str) -> dict:
    return build.overview(id)


def cancel(id: str) -> dict:
    return build.cancel(id)


register(
    "build",
    Op("build_steps", "Build steps", "The build steps the project's own launcher offers, in order (doctor, install, build, install-desktop, freeze, desktop-build, run), read from the launcher against the contract's command list: "
       "each with its command, the launcher's own words for it, whether it is offered (and why not), whether this computer cannot run it (as the last doctor found: Rust, the platform's web view, Node, Python), "
       "and its last run: state (none, waiting, running, passed, failed, cancelled), when, how long, the exit code and, for a failure, one sentence from the end of its log. "
       "Also the app's ports as its files set them, and Run's address while it serves.",
       steps, [P_ID], route=("GET", "/api/projects/{id}/build/steps"), cli=("build", "steps")),
    Op("build_start", "Build", "Run one of the project's own launcher steps in its folder, with a fixed argument list, no shell and FormAnything's own settings and secrets removed from the environment: "
       "doctor, install (--lite), build (the window), install-desktop, freeze (the engine), desktop-build, or run (boot the app's engine and window on the ports its files set, after checking nothing already listens there; it serves until build_cancel stops it). "
       "all runs every offered step up to the desktop build that this computer can run, stopping at the first failure. One step runs at a time for a project. "
       "They install packages and build on this computer, so the person approves it first. Answers at once; build_status follows the log.", start, [
        P_ID,
        Param("steps", help="all (the default), or one step: doctor, install, build, install-desktop, freeze, desktop-build or run.", enum=build.CHOICES, default="all", flag="--steps"),
    ], read_only=False, approval=True, precheck=ready, destructive=True, target=asked_for, route=("POST", "/api/projects/{id}/build"), cli=("build", "start")),
    Op("build_status", "Build status", "One step's log and its last run: the running step, or the step named, or the one that ran last. The engine keeps each step's last log, so this also reads a step that ended before the engine restarted. Lines from since on (at most 5000 at a time; next is where to continue; total is how many there are).", status, [
        P_ID,
        Param("step", help="The step to read (default: the running one, else the last one run).", enum=list(build.build_steps.NAMES), flag="--step"),
        Param("since", "integer", "The first log line to give (default 0).", minimum=0),
        Param("lines", "integer", "At most this many lines (default and most 5000).", minimum=1, maximum=build.READ_MAX),
    ], route=("GET", "/api/projects/{id}/build"), cli=("build", "status")),
    Op("build_cancel", "Cancel build", "Stop the project's running step, or stop the app that run is serving: the step's whole process group is asked to stop, then ended after five seconds, and any steps after it are skipped.", cancel, [P_ID], read_only=False, route=("POST", "/api/projects/{id}/build/cancel"), cli=("build", "cancel")),
)
