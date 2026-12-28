import re
import shutil
import subprocess
import tarfile
from pathlib import Path

from app.services import paths, runtime
from app.services.errors import OpError

WAIT = 60
EXPORT_WAIT = 300
OWN_OUTPUT = "dist/submission"
REMOTE_FORMS = (
    re.compile(r"^https://github\.com/([^/\s]+)/([^/\s]+?)(?:\.git)?/?\Z"),
    re.compile(r"^git@github\.com:([^/\s]+)/([^/\s]+?)(?:\.git)?\Z"),
    re.compile(r"^ssh://git@github\.com/([^/\s]+)/([^/\s]+?)(?:\.git)?/?\Z"),
)


def git() -> str | None:
    return shutil.which("git")


def env() -> dict:
    out = {k: v for k, v in runtime.outside_env().items() if not k.startswith("GIT_")}
    out.update({"GIT_TERMINAL_PROMPT": "0", "GIT_ASKPASS": "", "GCM_INTERACTIVE": "never", "LC_ALL": "C", "GIT_OPTIONAL_LOCKS": "0"})
    return out


def run(folder: Path, *args: str, timeout: int = WAIT) -> subprocess.CompletedProcess:
    program = git()
    if paths.android():
        raise OpError("not_on_android", paths.ON_ANDROID.format(what="Submit's git steps"))
    if not program:
        raise OpError("git_missing", "the Submit step reads the app's git history, and git is not on this computer's path")
    try:
        return subprocess.run([program, "-c", "core.hooksPath=/dev/null", "-c", "core.fsmonitor=false", "-C", str(folder), *args], env=env(), capture_output=True, timeout=timeout, stdin=subprocess.DEVNULL, shell=False, check=False)
    except subprocess.TimeoutExpired as exc:
        raise OpError("tool_timeout", f"git {args[0]} did not finish in {timeout} s") from exc
    except OSError as exc:
        raise OpError("git_missing", f"git could not start: {exc}") from exc


def text(folder: Path, *args: str) -> str | None:
    done = run(folder, *args)
    return done.stdout.decode("utf-8", "replace").strip() if done.returncode == 0 else None


def https_address(remote: str | None) -> str | None:
    if not remote:
        return None
    for form in REMOTE_FORMS:
        m = form.match(remote.strip())
        if m:
            return f"https://github.com/{m.group(1)}/{m.group(2)}"
    return None


def facts(folder: Path) -> dict:
    out: dict = {"git": bool(git()), "repo": False, "root": False, "head": None, "branch": None, "dirty": [], "untracked": [], "remote": None, "remote_url": None, "repository": None, "pushed": None, "pushed_on": [], "upstream": None, "ahead": None, "tags": []}
    if not out["git"]:
        return out
    top = text(folder, "rev-parse", "--show-toplevel")
    if top is None:
        return out
    out["repo"] = True
    try:
        out["root"] = Path(top).resolve() == folder.resolve()
    except OSError:
        out["root"] = False
    out["head"] = text(folder, "rev-parse", "--verify", "--quiet", "HEAD^{commit}")
    branch = text(folder, "symbolic-ref", "--quiet", "--short", "HEAD")
    out["branch"] = branch
    status = run(folder, "status", "--porcelain=v1", "-z", "--untracked-files=normal", "--", ".", f":(exclude){OWN_OUTPUT}")
    if status.returncode == 0:
        entries = [e for e in status.stdout.decode("utf-8", "replace").split("\0") if e]
        out["dirty"] = [e[3:] for e in entries if len(e) > 3 and e[2] == " "]
        out["untracked"] = [e[3:] for e in entries if e.startswith("?? ")]
    remote = None
    if branch:
        remote = text(folder, "config", "--get", f"branch.{branch}.remote")
    remotes = (text(folder, "remote") or "").split()
    if remote not in remotes:
        remote = "origin" if "origin" in remotes else (remotes[0] if remotes else None)
    out["remote"] = remote
    if remote:
        out["remote_url"] = text(folder, "remote", "get-url", remote)
        out["repository"] = https_address(out["remote_url"])
    if out["head"]:
        upstream = text(folder, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}")
        out["upstream"] = upstream
        if upstream:
            ahead = text(folder, "rev-list", "--count", f"{upstream}..HEAD")
            out["ahead"] = int(ahead) if ahead and ahead.isdigit() else None
        held = text(folder, "branch", "-r", "--format=%(refname:short)", "--contains", out["head"])
        on = [b for b in (held or "").splitlines() if "/" in b and not b.endswith("/HEAD")]
        first = {upstream, f"{remote}/main", f"{remote}/master"} if remote else {upstream}
        out["pushed_on"] = sorted(on, key=lambda b: (b not in first, b != upstream, b))
        out["pushed"] = bool(out["pushed_on"]) if remotes else False
        tags = text(folder, "tag", "--points-at", out["head"])
        out["tags"] = [t for t in (tags or "").splitlines() if t]
    return out


def export(folder: Path, commit: str, dest: Path) -> int:
    program = git()
    if not program:
        raise OpError("git_missing", "git is not on this computer's path")
    dest.mkdir(parents=True, exist_ok=True)
    proc = subprocess.Popen([program, "-c", "core.hooksPath=/dev/null", "-C", str(folder), "archive", "--format=tar", commit], env=env(), stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL, shell=False)
    count = 0
    try:
        assert proc.stdout is not None
        with tarfile.open(fileobj=proc.stdout, mode="r|") as archive:
            for member in archive:
                if member.issym() or member.islnk():
                    continue
                archive.extract(member, dest, filter="data")
                count += member.isfile()
        proc.wait(timeout=EXPORT_WAIT)
    except (tarfile.TarError, OSError, subprocess.TimeoutExpired) as exc:
        proc.kill()
        raise OpError("tool_failed", f"the commit {commit[:12]} could not be read out of git: {exc}") from exc
    if proc.returncode != 0:
        said = proc.stderr.read().decode("utf-8", "replace").strip() if proc.stderr else ""
        raise OpError("tool_failed", f"git archive {commit[:12]} stopped: {said or proc.returncode}")
    return count
