import os
import secrets
import signal
import subprocess
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

from app.services import paths, projects, runtime
from app.services.bus import bus
from app.services.errors import OpError

STEPS = {
    "install": ("install", "--lite"),
    "install-desktop": ("install-desktop",),
    "desktop-build": ("desktop", "build"),
}
ORDER = ("install", "install-desktop", "desktop-build")
CHOICES = ["all", *ORDER]
KEEP = 20000
LINE_MAX = 4000
FLUSH = 0.25
BATCH = 200
STOP_WAIT = 5.0
READ_MAX = 5000
DROPPED = ("VIRTUAL_ENV", "PYTHONHOME", "PYTHONPATH", "PYTHONSTARTUP")
_lock = threading.Lock()
_jobs: dict[str, "Job"] = {}


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


class Job:
    def __init__(self, pid: str, root: Path, command: list[str], steps: tuple[str, ...]) -> None:
        self.pid = pid
        self.root = root
        self.command = command
        self.id = secrets.token_hex(6)
        self.steps = [{"step": s, "args": list(STEPS[s]), "state": "waiting", "exit_code": None, "started_at": None, "ended_at": None} for s in steps]
        self.state = "running"
        self.started_at = _now()
        self.ended_at: str | None = None
        self.lines: list[str] = []
        self.first = 0
        self.total = 0
        self.proc: subprocess.Popen | None = None
        self.cancelled = False
        self.lock = threading.Lock()
        self.batch: list[str] = []
        self.batch_from = 0
        self.flushed = time.monotonic()
        self.log_file = paths.sub("builds") / f"{pid}.log"

    def view(self) -> dict:
        with self.lock:
            return {"job": self.id, "id": self.pid, "folder": str(self.root), "launcher": self.command[-1],"state": self.state, "steps": [dict(s) for s in self.steps], "started_at": self.started_at, "ended_at": self.ended_at, "total_lines": self.total, "log_file": str(self.log_file)}

    def add(self, line: str, sink) -> None:
        line = line[:LINE_MAX]
        with self.lock:
            if not self.batch:
                self.batch_from = self.total
            self.lines.append(line)
            self.batch.append(line)
            self.total += 1
            if len(self.lines) > KEEP:
                drop = len(self.lines) - KEEP
                del self.lines[:drop]
                self.first += drop
        try:
            sink.write(line + "\n")
        except OSError:
            pass
        if len(self.batch) >= BATCH or time.monotonic() - self.flushed > FLUSH:
            self.flush()

    def flush(self) -> None:
        with self.lock:
            if not self.batch:
                return
            batch, start = self.batch, self.batch_from
            self.batch = []
            self.flushed = time.monotonic()
        bus.emit("build.log", {"id": self.pid, "job": self.id, "from": start, "lines": batch})

    def since(self, start: int, count: int) -> tuple[int, list[str]]:
        with self.lock:
            begin = max(start, self.first)
            return begin, self.lines[begin - self.first : begin - self.first + count]


def launcher(root: Path, pid: str) -> list[str]:
    names = sorted(p.name[: -len("_oc_install")] for p in root.glob("*_oc_install") if p.is_file() and not p.is_symlink())
    chosen = next((n for n in names if n.lower() == pid), names[0] if len(names) == 1 else None)
    if not chosen:
        raise OpError("no_launcher", f"no launcher was found at the root of {root} (a file <app> beside <app>_oc_install, contract clause 1.1)", "id")
    if os.name == "nt":
        bat = root / f"{chosen}.bat"
        if not bat.is_file() or bat.is_symlink():
            raise OpError("no_launcher", f"{bat.name} is missing or a link", "id")
        return [os.environ.get("COMSPEC") or "cmd.exe", "/d", "/c", str(bat)]
    script = root / chosen
    if not script.is_file() or script.is_symlink() or not os.access(script, os.X_OK):
        raise OpError("no_launcher", f"{script.name} at the root is missing, a link or not executable (contract clause 2.1)", "id")
    return [str(script)]


def _env() -> dict:
    env = {k: v for k, v in os.environ.items() if not k.startswith("FORMANYTHING_") and k not in DROPPED}
    env["PYTHONUNBUFFERED"] = "1"
    return env


def _stop(proc: subprocess.Popen, hard: bool) -> None:
    if proc.poll() is not None:
        return
    try:
        if os.name == "nt":
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(proc.pid)], capture_output=True, check=False, timeout=30)
        else:
            os.killpg(proc.pid, signal.SIGKILL if hard else signal.SIGTERM)
    except (OSError, subprocess.SubprocessError):
        pass


def _run(job: Job) -> None:
    job.log_file.parent.mkdir(parents=True, exist_ok=True)
    with open(job.log_file, "w", encoding="utf-8", errors="replace") as sink:
        for step in job.steps:
            if job.cancelled:
                step["state"] = "skipped"
                continue
            argv = [*job.command, *step["args"]]
            with job.lock:
                step["state"], step["started_at"] = "running", _now()
            bus.emit("build.step", {"id": job.pid, "job": job.id, "step": step["step"], "state": "running"})
            job.add(f"$ ./{Path(job.command[-1]).name} {' '.join(step['args'])}", sink)
            extra = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt" else {"start_new_session": True}
            try:
                proc = subprocess.Popen(argv, cwd=job.root, env=_env(), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, shell=False, **extra)
            except OSError as exc:
                job.add(f"the launcher could not start: {exc}", sink)
                with job.lock:
                    step["state"], step["ended_at"], step["exit_code"] = "failed", _now(), None
                break
            job.proc = proc
            for raw in proc.stdout:
                job.add(raw.decode("utf-8", "replace").rstrip("\r\n"), sink)
            code = proc.wait()
            job.proc = None
            ok = code == 0 and not job.cancelled
            with job.lock:
                step["exit_code"], step["ended_at"] = code, _now()
                step["state"] = "done" if ok else "cancelled" if job.cancelled else "failed"
            bus.emit("build.step", {"id": job.pid, "job": job.id, "step": step["step"], "state": step["state"], "exit_code": code})
            if not ok:
                break
        for step in job.steps:
            if step["state"] == "waiting":
                step["state"] = "skipped"
        states = [s["state"] for s in job.steps]
        final = "cancelled" if job.cancelled else "done" if all(s == "done" for s in states) else "failed"
        job.add(f"build {final}", sink)
    job.flush()
    with job.lock:
        job.state, job.ended_at = final, _now()
    bus.emit("build.ended", {"id": job.pid, "job": job.id, "state": final})


def ready(pid: str, steps: str = "all") -> None:
    if steps not in CHOICES:
        raise OpError("bad_request", f"steps is one of {', '.join(CHOICES)}", "steps")
    launcher(projects.folder(pid), pid)
    with _lock:
        held = _jobs.get(pid)
        if held and held.state == "running":
            raise OpError("build_busy", f"{pid} is already building (job {held.id}); cancel it or wait", "id")


def start(pid: str, steps: str = "all") -> dict:
    if steps not in CHOICES:
        raise OpError("bad_request", f"steps is one of {', '.join(CHOICES)}", "steps")
    root = projects.folder(pid)
    command = launcher(root, pid)
    chosen = ORDER if steps == "all" else (steps,)
    with _lock:
        held = _jobs.get(pid)
        if held and held.state == "running":
            raise OpError("build_busy", f"{pid} is already building (job {held.id}); cancel it or wait", "id")
        job = Job(pid, root, command, chosen)
        _jobs[pid] = job
    threading.Thread(target=_run, args=(job,), name=f"formanything-build-{pid}", daemon=True).start()
    bus.emit("build.started", {"id": pid, "job": job.id, "steps": list(chosen)})
    return {"build": job.view()}


def status(pid: str, since: int = 0, lines: int | None = None) -> dict:
    projects.find(pid)
    with _lock:
        job = _jobs.get(pid)
    if job is None:
        kept = paths.sub("builds") / f"{pid}.log"
        if not kept.is_file() or kept.is_symlink():
            return {"build": None, "from": 0, "lines": [], "next": 0}
        every = kept.read_text(encoding="utf-8", errors="replace").splitlines()[-KEEP:]
        chosen = every[since : since + min(lines or READ_MAX, READ_MAX)]
        return {"build": None, "earlier_log": str(kept), "from": since, "lines": chosen, "next": since + len(chosen)}
    begin, chosen = job.since(since, min(lines or READ_MAX, READ_MAX))
    return {"build": job.view(), "from": begin, "lines": chosen, "next": begin + len(chosen)}


def cancel(pid: str) -> dict:
    projects.find(pid)
    with _lock:
        job = _jobs.get(pid)
    if job is None or job.state != "running":
        return {"cancelled": False, "build": job.view() if job else None}
    job.cancelled = True
    proc = job.proc
    if proc is not None:
        _stop(proc, False)

        def harder() -> None:
            time.sleep(STOP_WAIT)
            _stop(proc, True)

        threading.Thread(target=harder, name=f"formanything-build-stop-{pid}", daemon=True).start()
    bus.emit("build.cancelling", {"id": pid, "job": job.id})
    return {"cancelled": True, "build": job.view()}


def stop_all() -> None:
    with _lock:
        running = [j for j in _jobs.values() if j.state == "running"]
    for job in running:
        job.cancelled = True
        proc = job.proc
        if proc is not None:
            _stop(proc, False)
    deadline = time.monotonic() + STOP_WAIT
    for job in running:
        proc = job.proc
        if proc is None:
            continue
        try:
            proc.wait(max(0.1, deadline - time.monotonic()))
        except subprocess.TimeoutExpired:
            _stop(proc, True)


runtime.on_release(stop_all)
