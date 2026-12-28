from app.features.projects import P_ID
from app.operations import Op, Param, register
from app.services import build, tool_paths
from app.services.errors import OpError

TOOLS_PERSON = "Where Build finds Node and Python is the person's choice, in Preferences under Where tools are: an agent can read it but not change it. Tell the person which folder you think is right and why."


def start(id: str, steps: str = "all") -> dict:
    return build.start(id, steps)


def ready(id: str, steps: str = "all") -> None:
    build.ready(id, steps)


def asked_for(id: str, steps: str = "all") -> str:
    where = build.build_steps.rust_options()["target_dir"]
    rust = f", with Rust building in {where}" if where else ""
    if steps == "all":
        return f"every step this computer can run, up to the desktop build{rust}"
    row = build.build_steps.BY_NAME.get(steps)
    if row is None:
        return steps
    return f"the {row.title} step{rust if steps in ('cargo-check', 'desktop-build') else ''}"


def status(id: str, step: str | None = None, since: int = 0, lines: int | None = None) -> dict:
    return build.status(id, step, since, lines)


def steps(id: str) -> dict:
    return build.overview(id)


def cancel(id: str) -> dict:
    return build.cancel(id)


def cancel_asks(id: str) -> bool:
    return build.running_step(id) is not None


def cancel_asked(id: str) -> str:
    step = build.running_step(id)
    row = build.build_steps.BY_NAME.get(step or "")
    return f"stopping the {row.title} step and every process it started" if row else "stopping the running build"


def options(target_dir: str | None = None, jobs: int | None = None) -> dict:
    if target_dir is None and jobs is None:
        return {"rust": build.build_steps.rust_options()}
    return {"rust": build.build_steps.set_rust(target_dir, jobs)}


def options_change(target_dir: str | None = None, jobs: int | None = None) -> bool:
    return target_dir is not None or jobs is not None


def tools(node: str | None = None, python: str | None = None) -> dict:
    if node is None and python is None:
        return {"tools": tool_paths.view()}
    out = tool_paths.choose(node, python)
    build.build_steps.facts()
    return {"tools": out}


def tools_change(node: str | None = None, python: str | None = None) -> bool:
    if node is not None or python is not None:
        raise OpError("declined", TOOLS_PERSON)
    return False


def tools_asked(node: str | None = None, python: str | None = None) -> str:
    said = []
    for title, value in (("Node", node), ("Python", python)):
        if value is not None:
            said.append(f"Build to use {title} from {value.strip()}" if value.strip() else f"Build to find {title} by itself again")
    return " and ".join(said)


def options_asked(target_dir: str | None = None, jobs: int | None = None) -> str:
    said = []
    if target_dir is not None:
        said.append(f"Rust to build in {target_dir.strip()} for every project" if target_dir.strip() else "Rust to build in each app's own src-tauri/target again")
    if jobs is not None:
        said.append(f"{jobs} compile jobs" if jobs else "cargo's own number of jobs")
    return " and ".join(said)


register(
    "build",
    Op("build_steps", "Build steps", "The build steps for the project, in the order formcompiler builds an app (doctor, install, install-desktop, build, freeze, cargo-check, desktop-build, then run), read from the launcher against the contract's command list: "
       "each with its command, the launcher's own words for it, whether it is offered (and why not), whether this computer cannot run it (as the last doctor found: Rust, the platform's web view, Node, Python) or is not ready for it, "
       "and its last run: state (none, waiting, running, passed, failed, cancelled), when, how long, the exit code, for a failure one sentence from the end of its log, and for a desktop build the bundles it made (name, kind, size in bytes, path). "
       "Each step also has evidence, read from the disk and never run: {found, what, when} for a step whose output is there even if FormAnything did not run it (the installs, the built window, the frozen engine, the Rust build, the bundles); bundles lists every bundle found. "
       "machine says which file each tool is and where it was found, or where FormAnything looked (chosen is what Where tools are holds, build_tools). "
       "Also the app's ports, Run's address while it serves (one that ends in #claim= and a code gives the app's key to the first window that opens it, once for each run, so leave it to the person unless they ask you to open the app), where Rust builds (rust), and what the build cannot do on this computer (limits: signing, notarising, other systems' bundles).",
       steps, [P_ID], route=("GET", "/api/projects/{id}/build/steps"), cli=("build", "steps")),
    Op("build_start", "Build", "Run one build step in the project's folder, with a fixed argument list, no shell, and FormAnything's own settings and any signing keys removed from the environment: "
       "doctor, install (--lite), install-desktop, build (the window), freeze (the engine, then the frozen engine's own --selfcheck), cargo-check (cargo check --locked in src-tauri), "
       "desktop-build (this computer's own bundles, unsigned, the updater's files off, through --config), or run (the app's engine and window on the ports its files set; it serves until build_cancel stops it). "
       "all runs every offered step up to the desktop build that this computer can run, in that order, stopping at the first failure. One build runs at a time for a project; a second is refused as build_busy. "
       "Rust builds in the folder build_options names. The person approves it first. Answers at once; build_status follows the log.", start, [
        P_ID,
        Param("steps", help="all (the default), or one step: doctor, install, install-desktop, build, freeze, cargo-check, desktop-build or run.", enum=build.CHOICES, default="all", flag="--steps"),
    ], read_only=False, approval=True, precheck=ready, destructive=True, target=asked_for, route=("POST", "/api/projects/{id}/build"), cli=("build", "start")),
    Op("build_options", "Build options", "Where the desktop build and cargo check build Rust, for every project: the target folder (a full path; empty for each app's own src-tauri/target) and the number of jobs (0 for cargo's own choice). "
       "With neither, reads them. Unset, they come from CARGO_TARGET_DIR and CARGO_BUILD_JOBS in the engine's environment. The folder reaches the app's own scripts as <APP>_CARGO_TARGET_DIR. "
       "Kept in the data folder; nothing is built. A change decides where later builds write, so an agent's change waits for the person's approval in the window; reading does not.", options, [
        Param("target_dir", help="The Rust target folder, a full path; an empty string goes back to each app's own.", flag="--target-dir"),
        Param("jobs", "integer", "Compile jobs, 1 to 256; 0 for cargo's own choice.", minimum=0, maximum=build.build_steps.JOBS_MAX, flag="--jobs"),
    ], read_only=False, approval=True, destructive=True, asks=options_change, target=options_asked, route=("POST", "/api/build/options"), cli=("build", "options")),
    Op("build_tools", "Where tools are", "Where Build finds Node and Python, for every project: a folder that holds the program, or the program's file; empty means FormAnything finds it, in its own path, the person's shell path and the usual install folders. "
       "With neither, reads them and says where FormAnything looks. A wrong value is refused with a sentence (not there, not runnable, or older than Node 22.12 or Python 3.12). A change takes effect at once, for Build's readiness, its steps and the app's own launcher. "
       "Kept in the data folder; nothing is built. A change decides which programs later builds run, so only the person changes it, in Preferences; an agent and the command line may read it.", tools, [
        Param("node", help="Node's folder or file, a full path; an empty string lets FormAnything find it.", flag="--node"),
        Param("python", help="Python's folder or file, a full path; an empty string lets FormAnything find it.", flag="--python"),
    ], read_only=False, approval=True, destructive=True, asks=tools_change, target=tools_asked, route=("POST", "/api/build/tools"), cli=("build", "tools")),
    Op("build_status", "Build status", "One step's log and its last run: the running step, or the step named, or the one that ran last. The engine keeps each step's last log, so this also reads a step that ended before the engine restarted. Lines from since on (at most 5000 at a time; next is where to continue; total is how many there are).", status, [
        P_ID,
        Param("step", help="The step to read (default: the running one, else the last one run).", enum=list(build.build_steps.NAMES), flag="--step"),
        Param("since", "integer", "The first log line to give (default 0).", minimum=0),
        Param("lines", "integer", "At most this many lines (default and most 5000).", minimum=1, maximum=build.READ_MAX),
    ], route=("GET", "/api/projects/{id}/build"), cli=("build", "status")),
    Op("build_cancel", "Cancel build", "Stop the project's running step, or stop the app that run is serving: the step's whole process group is asked to stop, then ended after five seconds, and any steps after it are skipped. "
       "An agent's stop waits for the person's approval in the window; with nothing running it answers at once.", cancel, [P_ID], read_only=False, approval=True, destructive=True, asks=cancel_asks, target=cancel_asked, route=("POST", "/api/projects/{id}/build/cancel"), cli=("build", "cancel")),
)
