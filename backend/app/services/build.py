import json
import logging
import os
import re
import secrets
import shutil
import signal
import subprocess
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from app.services import build_evidence, build_steps, paths, projects, runtime, tool_paths
from app.services.build_steps import BY_NAME
from app.services.bus import bus
from app.services.errors import OpError

CHOICES = ["all", *build_steps.NAMES]
KEEP = 20000
LINE_MAX = 4000
FLUSH = 0.25
BATCH = 200
STOP_WAIT = 5.0
LEFT_WAIT = 2.0
SETTLE_WAIT = 1.0
RECORD_WAIT = 2.0
READ_MAX = 5000
TAIL = 80
SAID_MAX = 280
UP_EVERY = 0.5
UP_WAIT = 300
SELFCHECK_WAIT = 120
ANSI_RE = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b[@-Z\\-_]")
CONTROL_RE = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")
CLAIM = r"#claim=[A-Za-z0-9_-]{16,128}(?![A-Za-z0-9_-])"
_lock = threading.Lock()
_records_lock = threading.Lock()
_jobs: dict[str, "Job"] = {}
_opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
log = logging.getLogger("formanything")


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def clean(raw: str) -> str:
    text = ANSI_RE.sub("", raw)
    if "\r" in text:
        parts = [p for p in text.split("\r") if p.strip()]
        text = parts[-1] if parts else ""
    return CONTROL_RE.sub("", text)[:LINE_MAX]


def _folder(pid: str) -> Path:
    return paths.sub("builds") / pid


def log_file(pid: str, step: str) -> Path:
    return _folder(pid) / f"{step}.log"


def records(pid: str) -> dict:
    try:
        data = json.loads((_folder(pid) / "steps.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    rows = data.get("steps") if isinstance(data, dict) else None
    return {k: v for k, v in rows.items() if k in BY_NAME and isinstance(v, dict)} if isinstance(rows, dict) else {}


def _keep(pid: str, step: str, row: dict) -> None:
    with _records_lock:
        rows = records(pid)
        rows[step] = row
        folder = _folder(pid)
        folder.mkdir(parents=True, exist_ok=True)
        tmp = folder / f"steps.{os.getpid()}.tmp"
        tmp.write_text(json.dumps({"format": "formanything-build-steps", "format_version": 1, "id": pid, "steps": rows}, indent=2) + "\n", encoding="utf-8")
        os.replace(tmp, folder / "steps.json")


class Job:
    def __init__(self, pid: str, root: Path, command: list[str], launcher: str, steps: tuple[str, ...], ports: dict) -> None:
        self.pid = pid
        self.root = root
        self.command = command
        self.launcher = launcher
        self.id = secrets.token_hex(6)
        self.steps = list(steps)
        self.ports = ports
        self.step: str | None = None
        self.address: str | None = None
        self.opens: str | None = None
        self.up = False
        self.left = False
        self.state = "running"
        self.started_at = _now()
        self.ended_at: str | None = None
        self.lines: list[str] = []
        self.first = 0
        self.total = 0
        self.proc: subprocess.Popen | None = None
        self.cancelled = False
        self.engine_stopping = False
        self.lock = threading.Lock()
        self.batch: list[str] = []
        self.batch_from = 0
        self.flushed = time.monotonic()
        self.sink = None
        self.thread: threading.Thread | None = None

    def view(self) -> dict:
        with self.lock:
            return {"job": self.id, "id": self.pid, "folder": str(self.root), "launcher": self.launcher, "state": self.state, "steps": list(self.steps), "step": self.step, "started_at": self.started_at, "ended_at": self.ended_at, "total_lines": self.total, "address": self.opens or self.address, "up": self.up, "ports": self.ports}

    def begin(self, step: str) -> None:
        self.flush()
        with self.lock:
            self.step = step
            self.left = False
            self.lines, self.first, self.total = [], 0, 0
            self.batch, self.batch_from = [], 0

    def add(self, raw: str) -> None:
        line = clean(raw)
        sink = self.sink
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
        if sink is not None:
            try:
                sink.write(line + "\n")
            except (OSError, ValueError):
                pass
        if len(self.batch) >= BATCH or time.monotonic() - self.flushed > FLUSH:
            self.flush()

    def flush(self) -> None:
        with self.lock:
            if not self.batch:
                return
            batch, start, step = self.batch, self.batch_from, self.step
            self.batch = []
            self.flushed = time.monotonic()
        bus.emit("build.log", {"id": self.pid, "job": self.id, "step": step, "from": start, "lines": batch})

    def since(self, start: int, count: int) -> tuple[int, list[str]]:
        with self.lock:
            begin = max(start, self.first)
            return begin, self.lines[begin - self.first : begin - self.first + count]

    def tail(self, count: int) -> list[str]:
        with self.lock:
            return self.lines[-count:]


def launcher(root: Path, pid: str) -> list[str]:
    chosen = build_steps.launcher_name(root, pid)
    if not chosen:
        raise OpError("no_launcher", f"No launcher was found at the root of {root}: an app has a file <app> beside <app>_oc_install (contract clause 1.1); add it as the kit's template has it.", "id")
    if os.name == "nt":
        bat = root / f"{chosen}.bat"
        if not bat.is_file() or bat.is_symlink():
            raise OpError("no_launcher", f"{bat.name} is missing or a link: put the launcher's own .bat file at the root, as the kit's template has it.", "id")
        return [os.environ.get("COMSPEC") or "cmd.exe", "/d", "/c", str(bat)]
    script = root / chosen
    if not script.is_file() or script.is_symlink() or not os.access(script, os.X_OK):
        raise OpError("no_launcher", f"{script.name} at the root is missing, a link or not executable (contract clause 2.1): make it a file and run chmod +x {script.name}.", "id")
    return [str(script)]


OWN = "[formanything] "
LEFT_SAID = "but a process it started is still running"
FAIL_RE = re.compile(r"^\s*FAIL\s+(.+)$")
SAID_RES = (
    re.compile(r"^\[[a-z0-9-]+\] error: (.+)$"),
    re.compile(r"^npm (?:ERR!|error) (?!code\b|errno\b|path\b|syscall\b|A complete log|Log files)(.+)$"),
    re.compile(r"^((?:\S+\(\d+,\d+\): )?)error (TS\d+: .+)$"),
    re.compile(r"^(?:[A-Za-z_][\w.]*(?:Error|Exception): .+)$"),
    re.compile(r"^ERROR: (.+)$"),
    re.compile(r"^.*\berror(?:\[E\d+\])?: (.+)$", re.IGNORECASE),
)
FIRST_SAID = (SAID_RES[1], SAID_RES[2], SAID_RES[5])


def took(seconds: float) -> str:
    whole = int(round(seconds))
    if whole < 60:
        return f"{whole} s"
    minutes, rest = divmod(whole, 60)
    if minutes < 60:
        return f"{minutes} min {rest} s" if rest else f"{minutes} min"
    hours, minutes = divmod(minutes, 60)
    return f"{hours} h {minutes} min"


def said(title: str, tail: list[str], code: int | None) -> str:
    lines = [line.strip() for line in tail if line.strip() and not line.startswith("$ ") and (not line.startswith(OWN) or line.startswith(f"{OWN}error: "))]
    found = "; ".join(m.group(1).strip() for line in lines if (m := FAIL_RE.match(line)))
    if not found:
        for pattern in SAID_RES:
            hits = [("".join(g or "" for g in m.groups()) if m.groups() else m.group(0)).strip() for line in lines if (m := pattern.match(line))]
            if hits:
                found = hits[0] if pattern in FIRST_SAID else hits[-1]
                break
    if not found and lines:
        found = lines[-1]
    text = f"{title} failed: {found}" if found else f"{title} failed"
    if len(text) > SAID_MAX:
        text = text[: SAID_MAX - 3].rstrip() + "..."
    text = text.rstrip(" .:;") + "."
    if code is not None and code != 0:
        text += f" It ended with exit code {code}."
    elif code is None and not found:
        text += " It did not start."
    return text


def _answers(port: int, path: str = "/") -> bool:
    for host in ("127.0.0.1", "[::1]"):
        try:
            with _opener.open(f"http://{host}:{port}{path}", timeout=1):
                return True
        except urllib.error.HTTPError:
            return True
        except (OSError, ValueError):
            continue
    return False


def _opens(job: Job, address: str) -> str:
    keyed = re.compile(re.escape(address) + CLAIM)
    return next((m.group(0) for line in reversed(job.tail(KEEP)) if (m := keyed.search(line))), address)


def _watch(job: Job, proc: subprocess.Popen) -> None:
    window, engine = job.ports.get("window"), job.ports.get("engine")
    end = time.monotonic() + UP_WAIT
    while proc.poll() is None and not job.cancelled:
        if window and _answers(window) and (not engine or _answers(engine, "/api/health")):
            address = f"http://localhost:{window}/"
            opens = _opens(job, address)
            with job.lock:
                job.up, job.address, job.opens = True, address, opens
            job.add(f"{OWN}the app answers at {address}" + (f" with its engine on 127.0.0.1:{engine}" if engine else ""))
            job.flush()
            bus.emit("build.step", {"id": job.pid, "job": job.id, "step": job.step, "state": "running", "address": opens, "up": True})
            return
        if time.monotonic() > end:
            job.add(f"{OWN}nothing answered on port {window} after {took(UP_WAIT)}; the app keeps running until it is stopped")
            job.flush()
            return
        time.sleep(UP_EVERY)


def _doctor_lines(job: Job) -> None:
    found = build_steps.probe()
    build_steps.remember(found)
    job.add(f"{OWN}this computer, as FormAnything reads it:")
    for need, row in build_steps.machine_for(found, job.root)["needs"].items():
        at = f" at {row['path']}, from {row.get('where') or 'the search'}" if row.get("path") else ""
        job.add(f"{OWN}  {need}: {row.get('found') or 'not found'}{at}")
    job.add(f"{OWN}{tool_paths.looked()}")
    for step in build_steps.STEPS:
        why = build_steps.blocked(step.name, found, job.root)
        if why:
            job.add(f"{OWN}cannot run here: {step.title}, because {why}")


def _listen(job: Job, proc: subprocess.Popen) -> None:
    with proc.stdout as pipe:
        for raw in pipe:
            if job.proc is proc:
                job.add(raw.decode("utf-8", "replace").rstrip("\r\n"))


def _spawn(job: Job, argv: list[str], cwd: Path, env: dict, what: str, serves: bool = False, limit: float | None = None) -> int | None:
    if job.cancelled:
        return None
    extra = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt" else {"start_new_session": True}
    try:
        proc = subprocess.Popen(argv, cwd=cwd, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, shell=False, **extra)
    except OSError as exc:
        job.add(f"{OWN}{what} could not start: {exc}")
        return None
    job.proc = proc
    if serves:
        threading.Thread(target=_watch, args=(job, proc), name=f"formanything-run-{job.pid}", daemon=True).start()
    timer = None
    if limit is not None:
        timer = threading.Timer(limit, _overdue, args=(job, proc, what, limit))
        timer.daemon = True
        timer.start()
    listener = threading.Thread(target=_listen, args=(job, proc), name=f"formanything-build-log-{job.pid}", daemon=True)
    listener.start()
    code = proc.wait()
    if timer is not None:
        timer.cancel()
    listener.join(STOP_WAIT if job.cancelled else LEFT_WAIT)
    if listener.is_alive():
        _stop(proc, job.cancelled)
        listener.join(SETTLE_WAIT)
    if listener.is_alive():
        job.left = True
        job.add(f"{OWN}{what} ended, but a process it started is still running with this step's output open: FormAnything goes on without it, and what it writes from here on is not in this log")
    job.proc = None
    _stop(proc, False)
    return code


def _overdue(job: Job, proc: subprocess.Popen, what: str, limit: float) -> None:
    if proc.poll() is None:
        job.add(f"{OWN}{what} gave no answer within {took(limit)}, so it was stopped")
        _stop(proc, True)


def _selfcheck(job: Job, env: dict) -> int | None:
    engine = build_steps.frozen_engine(job.root)
    if engine is None:
        job.add(f"{OWN}error: the freeze ended but no frozen engine was found in src-tauri/engine or src-tauri/binaries")
        return None
    rel = engine.relative_to(job.root).as_posix()
    job.add(f"{OWN}the frozen engine's own self-check, as the desktop app will start it:")
    job.add(f"$ {rel} --selfcheck")
    code = _spawn(job, [str(engine), "--selfcheck"], engine.parent, env, "the frozen engine", limit=SELFCHECK_WAIT)
    if code == 0:
        job.add(f"{OWN}self-check passed: {rel}")
    elif code is not None:
        job.add(f"{OWN}error: the frozen engine's self-check ended with exit code {code}")
    return code


def _made(job: Job, since: float) -> list[dict]:
    made = build_steps.bundles(job.root, since)
    if not made:
        job.add(f"{OWN}no bundle newer than this build was found under {', '.join(str(p / 'release' / 'bundle') for p in build_steps.bundle_roots(job.root))}")
        return made
    job.add(f"{OWN}bundles made, unsigned:")
    for b in made:
        job.add(f"{OWN}  {b['name']} · {size_text(b['bytes'])} · {b['path']}")
    return made


def size_text(count: int) -> str:
    if count < 1024 * 1024:
        return f"{max(1, round(count / 1024))} kB"
    if count < 1024 ** 3:
        return f"{count / 1024 / 1024:.1f} MB"
    return f"{count / 1024 ** 3:.2f} GB"


def _argv(job: Job, step) -> tuple[list[str], Path, str]:
    if step.runs == "cargo":
        cargo = shutil.which("cargo", path=build_steps.child_env().get("PATH")) or "cargo"
        return [cargo, *step.words[1:]], job.root / "src-tauri", f"{' '.join(step.words)}  (in src-tauri)"
    words = list(step.words)
    if step.name == "desktop-build" and build_steps.takes_config(job.root, job.launcher):
        words += ["--config", str(build_steps.desktop_config(_folder(job.pid)))]
    return [*job.command, *words], job.root, f"./{job.launcher} {' '.join(words)}"


def _step(job: Job, name: str) -> str:
    step = BY_NAME[name]
    started = time.monotonic()
    wall = time.time()
    argv, cwd, command = _argv(job, step)
    row = {"state": "running", "job": job.id, "command": command, "started_at": _now(), "ended_at": None, "duration_ms": None, "exit_code": None, "summary": None, "lines": 0, "address": None, "bundles": None}
    _keep(job.pid, name, row)
    job.begin(name)
    bus.emit("build.step", {"id": job.pid, "job": job.id, "step": name, **row})
    target = log_file(job.pid, name)
    target.parent.mkdir(parents=True, exist_ok=True)
    made = None
    with open(target, "w", encoding="utf-8", errors="replace", buffering=1) as sink:
        job.sink = sink
        env, notes = build_steps.build_env(job.root)
        if step.runs == "cargo" or name == "desktop-build":
            opts = build_steps.rust_options()
            job.add(f"{OWN}Rust builds in {opts['target_dir'] or 'src-tauri/target'}" + (f" with {opts['jobs']} jobs" if opts["jobs"] else ""))
            for note in notes:
                job.add(f"{OWN}note: {note}")
        job.add(f"$ {command}")
        code = _spawn(job, argv, cwd, env, "the launcher" if step.runs == "launcher" else step.words[0], serves=step.serves)
        engineless = name == "freeze" and build_steps.stack(job.root) == "web" and build_steps.frozen_engine(job.root) is None
        if name == "freeze" and code == 0 and not job.cancelled and not engineless:
            code = _selfcheck(job, env)
        if name == "desktop-build" and code == 0 and not job.cancelled:
            made = _made(job, wall - 1)
        if name == "doctor" and not job.cancelled:
            _doctor_lines(job)
        if job.cancelled:
            state = "passed" if step.serves and job.up else "cancelled"
        else:
            state = "passed" if code == 0 else "failed"
        seconds = time.monotonic() - started
        summary = None
        if state == "failed":
            summary = said(step.title, job.tail(TAIL), code)
        elif state == "cancelled":
            summary = f"{step.title} was stopped after {took(seconds)}, {LEFT_SAID if job.left else 'with every process it started'}{', because the engine stopped' if job.engine_stopping and not job.left else ''}."
        elif step.serves and job.up:
            summary = f"Ran at {job.address} for {took(seconds)}, then stopped{' with the engine' if job.engine_stopping else ''}{f', {LEFT_SAID}' if job.left else ''}."
        elif engineless:
            summary = "Nothing to freeze: this app has no engine process."
        elif name == "freeze" and state == "passed":
            summary = f"Frozen in {took(seconds)}, and the frozen engine answered its own self-check."
        elif made:
            summary = f"Made {len(made)} unsigned {'bundle' if len(made) == 1 else 'bundles'} in {took(seconds)}: {', '.join(b['name'] for b in made)}."
        job.add(f"{OWN}{step.title} {state} after {took(seconds)}" + (f", exit code {code}" if code is not None else ""))
        job.flush()
        job.sink = None
    row.update(state=state, ended_at=_now(), duration_ms=int(seconds * 1000), exit_code=code, summary=summary, lines=job.total, address=job.address, bundles=made)
    _keep(job.pid, name, row)
    bus.emit("build.step", {"id": job.pid, "job": job.id, "step": name, **row})
    return state


def _stop(proc: subprocess.Popen, hard: bool) -> None:
    try:
        if os.name == "nt":
            if proc.poll() is None:
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(proc.pid)], capture_output=True, check=False, timeout=30)
        else:
            os.killpg(proc.pid, signal.SIGKILL if hard else signal.SIGTERM)
    except (OSError, subprocess.SubprocessError):
        pass


def _pump(job: Job) -> None:
    while job.state == "running":
        time.sleep(FLUSH)
        job.flush()


def _not_ready(job: Job, name: str, why: str) -> str:
    step = BY_NAME[name]
    job.begin(name)
    text = f"{step.title} could not start: {why}."
    with open(log_file(job.pid, name), "w", encoding="utf-8") as sink:
        sink.write(f"{OWN}{text}\n")
    row = {"state": "failed", "job": job.id, "command": None, "started_at": _now(), "ended_at": _now(), "duration_ms": 0, "exit_code": None, "summary": text, "lines": 1, "address": None, "bundles": None}
    _keep(job.pid, name, row)
    bus.emit("build.step", {"id": job.pid, "job": job.id, "step": name, **row})
    return "failed"


def _run(job: Job) -> None:
    final = "passed"
    threading.Thread(target=_pump, args=(job,), name=f"formanything-build-pump-{job.pid}", daemon=True).start()
    try:
        for name in job.steps:
            if job.cancelled:
                final = "cancelled"
                break
            why = build_steps.unready(job.root, name) if len(job.steps) > 1 else None
            state = _not_ready(job, name, why) if why else _step(job, name)
            if state != "passed":
                final = state
                break
    except Exception:
        log.exception("the build of %s stopped inside the engine", job.pid)
        final = "failed"
    if job.cancelled and final == "passed" and not (job.step and BY_NAME[job.step].serves):
        final = "cancelled"
    with job.lock:
        job.state, job.ended_at = final, _now()
    bus.emit("build.ended", {"id": job.pid, "job": job.id, "state": final})


def _live(pid: str) -> "Job | None":
    with _lock:
        job = _jobs.get(pid)
    return job if job is not None and job.state == "running" else None


def running_step(pid: str) -> str | None:
    job = _live(pid)
    return (job.step or "") if job is not None else None


def _plan(pid: str, steps: str) -> tuple[Path, list[str], str, list[str], dict]:
    if steps not in CHOICES:
        raise OpError("bad_request", f"Choose steps from {', '.join(CHOICES)}.", "steps")
    root = projects.folder(pid)
    command = launcher(root, pid)
    cat = build_steps.catalogue(root, pid)
    rows = {r["step"]: r for r in cat["steps"]}
    found = build_steps.facts()
    if steps == "all":
        chosen = [n for n in build_steps.PIPELINE if rows.get(n, {}).get("offered") and not build_steps.blocked(n, found, root)]
        if not chosen:
            raise OpError("not_offered", "The launcher offers no step that can run on this computer: run Doctor to see what is missing.", "steps")
    else:
        row = rows.get(steps)
        if row is None or not row["offered"]:
            said = (row or {}).get("reason") or f"the contract has no {steps} step: choose one of {', '.join(CHOICES)}"
            raise OpError("not_offered", said[:1].upper() + said[1:] + ".", "steps")
        why = build_steps.blocked(steps, found, root)
        if why:
            raise OpError("cannot_run_here", f"{row['title']} cannot run here: {why}. Run Doctor again once it is installed.", "steps")
        why = build_steps.unready(root, steps)
        if why:
            raise OpError("cannot_run_here", f"{row['title']} is not ready: {why}.", "steps")
        chosen = [steps]
    found_ports = build_steps.ports(root)
    if any(BY_NAME[n].serves for n in chosen):
        if not found_ports["window"]:
            raise OpError("not_offered", "The app's window port could not be read from frontend/vite.config.ts (contract clause 4.4), so Run could not say where the app is: give server a port number there, as the kit's template does.", "steps")
        busy = build_steps.clashes(found_ports)
        if busy:
            held = "; ".join(f"Port {c['port']} ({'the engine' if c['role'] == 'engine' else 'the window'}) already has something listening" for c in busy)
            raise OpError("port_busy", f"{held}. Stop what holds it, or change the app's port, before Run.", "steps")
    _refuse_busy(pid)
    return root, command, cat["launcher"] or "", chosen, found_ports


def _busy(held: "Job") -> OpError:
    doing = BY_NAME[held.step].title if held.step else "a step"
    return OpError("build_busy", f"One build at a time: {doing} is already running for {held.pid}. Stop it, or wait for it to end, then start again.", "id")


def _refuse_busy(pid: str) -> None:
    held = _live(pid)
    if held is not None:
        raise _busy(held)


def ready(pid: str, steps: str = "all") -> None:
    _plan(pid, steps)


def start(pid: str, steps: str = "all") -> dict:
    root, command, name, chosen, found_ports = _plan(pid, steps)
    with _lock:
        held = _jobs.get(pid)
        if held is not None and held.state == "running":
            raise _busy(held)
        job = Job(pid, root, command, name, tuple(chosen), found_ports)
        _jobs[pid] = job
    job.thread = threading.Thread(target=_run, args=(job,), name=f"formanything-build-{pid}", daemon=True)
    job.thread.start()
    bus.emit("build.started", {"id": pid, "job": job.id, "steps": list(chosen)})
    return {"build": job.view()}


def _record(name: str, kept: dict | None, live: "Job | None") -> dict:
    out = {"state": "none", "started_at": None, "ended_at": None, "duration_ms": None, "exit_code": None, "summary": None, "lines": 0, "address": None, "bundles": None}
    if kept:
        out.update({k: kept.get(k) for k in out})
    if out["state"] == "running" and not (live is not None and live.step == name and live.id == (kept or {}).get("job")):
        out["state"] = "cancelled"
        out["summary"] = "The engine stopped while this step ran, so the step was stopped with it."
    if live is not None:
        if live.step == name:
            out["state"], out["lines"], out["address"] = "running", live.total, live.opens or live.address
        elif name in live.steps and live.steps.index(name) > live.steps.index(live.step or live.steps[0]):
            out["state"] = "waiting"
    return out


def _latest(kept: dict) -> str | None:
    dated = [(str(v.get("started_at") or ""), k) for k, v in kept.items()]
    return max(dated)[1] if dated else None


def _kept_lines(pid: str, step: str) -> list[str]:
    target = log_file(pid, step)
    if target.is_symlink() or not target.is_file():
        return []
    return target.read_text(encoding="utf-8", errors="replace").splitlines()


def overview(pid: str) -> dict:
    root = projects.folder(pid)
    cat = build_steps.catalogue(root, pid)
    kept = records(pid)
    found = build_steps.facts()
    seen = build_evidence.of_root(root)
    live = _live(pid)
    with _lock:
        job = _jobs.get(pid)
    rows = []
    for row in cat["steps"]:
        rec = _record(row["step"], kept.get(row["step"]), live)
        if isinstance(rec.get("bundles"), list):
            rec["bundles"] = [{**b, "present": Path(str(b.get("path", ""))).exists()} for b in rec["bundles"] if isinstance(b, dict)]
        rows.append({**row, **rec, "evidence": seen.get(row["step"], dict(build_evidence.NONE)), "blocked": build_steps.blocked(row["step"], found, root) if row["offered"] else None, "unready": build_steps.unready(root, row["step"]) if row["offered"] else None})
    rust = {**build_steps.rust_options(), "bundles_in": [str(p / "release" / "bundle") for p in build_steps.bundle_roots(root)], "prefix": build_steps.env_prefix(root)}
    bundles = seen.get("desktop-build", {}).get("bundles") or []
    return {"id": pid, "launcher": cat["launcher"], "steps": rows, "running": live.step if live else None, "build": job.view() if job else None, "machine": build_steps.machine_for(found, root), "bundles": bundles, "ports": build_steps.ports(root), "rust": rust, "limits": build_steps.limits()}


def status(pid: str, step: str | None = None, since: int = 0, lines: int | None = None) -> dict:
    if _live(pid) is None:
        projects.find(pid)
    if step is not None and step not in BY_NAME:
        raise OpError("bad_request", f"Choose step from {', '.join(build_steps.NAMES)}.", "step")
    with _lock:
        job = _jobs.get(pid)
    live = _live(pid)
    kept = records(pid)
    name = step or (live.step if live and live.step else _latest(kept))
    count = min(lines or READ_MAX, READ_MAX)
    out = {"build": job.view() if job else None, "step": name, "record": _record(name, kept.get(name), live) if name else None, "from": since, "lines": [], "next": since, "total": 0}
    if name is None:
        return out
    if live is not None and live.step == name:
        begin, chosen = live.since(since, count)
        out.update({"from": begin, "lines": chosen, "next": begin + len(chosen), "total": live.total})
        return out
    every = _kept_lines(pid, name)
    first = max(0, len(every) - KEEP)
    begin = max(since, first)
    chosen = every[begin : begin + count]
    out.update({"from": begin, "lines": chosen, "next": begin + len(chosen), "total": len(every), "log_file": str(log_file(pid, name))})
    return out


def cancel(pid: str) -> dict:
    with _lock:
        job = _jobs.get(pid)
    if job is None or job.state != "running":
        projects.find(pid)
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
        job.engine_stopping = True
        job.cancelled = True
        job.add(f"{OWN}the engine is stopping, so this step and every process it started are stopped with it")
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
    for job in running:
        if job.thread is not None:
            job.thread.join(max(0.1, deadline + RECORD_WAIT - time.monotonic()))


def _hangup(signum, frame) -> None:
    os.kill(os.getpid(), signal.SIGTERM)


runtime.on_release(stop_all)
if hasattr(signal, "SIGHUP") and threading.current_thread() is threading.main_thread() and signal.getsignal(signal.SIGHUP) is signal.SIG_DFL:
    signal.signal(signal.SIGHUP, _hangup)
