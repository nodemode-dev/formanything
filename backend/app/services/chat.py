import asyncio
import atexit
import json
import subprocess
import threading
import time

from app.services import agent_programs, claude_code, terminal

CHAT_ID = "chat"
MODES = {"ask": "manual","auto-edits": "acceptEdits", "plan": "plan"}
PERMISSION_WAIT = 600
LOG_KEEP = 3000
QUEUE_MAX = 4000


class Agent:
    def __init__(self) -> None:
        self.proc: subprocess.Popen | None = None
        self.gen = 0
        self.mode = "ask"
        self.session: str | None = None
        self.project: str | None = None
        self.state = "idle"
        self.log: list[dict] = []
        self.subscribers: set[asyncio.Queue] = set()
        self.lock = threading.Lock()
        self.waiting: dict[str, dict] = {}
        self.streamed: set[str] = set()
        self.message_id = ""
        self.stderr_tail: list[str] = []
        self.token: str | None = None
        self.mcp_file: str | None = None
        self.note_file: str | None = None

    def running(self) -> bool:
        return self.proc is not None and self.proc.poll() is None

    def describe(self) -> dict:
        return {"running": self.running(), "state": self.state, "mode": self.mode, "session": self.session, "project": self.project}


AGENT = Agent()


def _deliver(msg: dict) -> None:
    for q in list(AGENT.subscribers):
        if q.qsize() < QUEUE_MAX:
            q.put_nowait(msg)


def publish(msg: dict, keep: bool = True) -> None:
    if keep:
        with AGENT.lock:
            AGENT.log.append(msg)
            del AGENT.log[:-LOG_KEEP]
    terminal.call_in_loop(_deliver, msg)


def set_state(state: str) -> None:
    AGENT.state = state
    publish({"type": "state", **AGENT.describe()}, keep=False)


def backlog() -> list[dict]:
    with AGENT.lock:
        return list(AGENT.log)


def _write(obj: dict) -> bool:
    proc = AGENT.proc
    if proc is None or proc.poll() is not None or proc.stdin is None or proc.stdin.closed:
        return False
    try:
        proc.stdin.write(json.dumps(obj) + "\n")
        proc.stdin.flush()
        return True
    except (BrokenPipeError, ValueError, OSError):
        return False


def _respond(request_id: str, body: dict) -> None:
    _write({"type": "control_response", "response": {"subtype": "success", "request_id": request_id, "response": body}})


def summary(name: str, inp: dict) -> str:
    if name == "Bash":
        return str(inp.get("command") or "")[:400]
    path = inp.get("file_path") or inp.get("notebook_path") or inp.get("path")
    if path:
        return str(path)[:400]
    return json.dumps(inp, ensure_ascii=False)[:240] if inp else ""


def _decide(request_id: str, req: dict, gen: int) -> None:
    name, inp = str(req.get("tool_name") or ""), req.get("input") or {}
    if AGENT.mode == "plan" or name == "ExitPlanMode":
        _respond(request_id, {"behavior": "deny", "message": "Plan mode is on in FormAnything: describe the plan and the person will switch modes to carry it out."})
        return
    if name == "AskUserQuestion":
        _respond(request_id, {"behavior": "deny", "message": "Questions cannot be shown here: ask in your reply instead."})
        return
    gate = {"event": threading.Event(), "allow": False}
    AGENT.waiting[request_id] = gate
    publish({"type": "permission", "id": request_id, "tool": name, "summary": summary(name, inp)})
    gate["event"].wait(PERMISSION_WAIT)
    AGENT.waiting.pop(request_id, None)
    publish({"type": "permission_done", "id": request_id, "allowed": bool(gate["allow"])})
    if AGENT.gen != gen:
        return
    if gate["allow"]:
        _respond(request_id, {"behavior": "allow", "updatedInput": inp})
    else:
        _respond(request_id, {"behavior": "deny", "message": f"The person declined this {name} call. Do not retry it the same way; say what you would have done instead."})


def answer(request_id: str, allow: bool) -> None:
    gate = AGENT.waiting.get(request_id)
    if gate is None:
        raise terminal.Refusal("no_question", "That question is no longer waiting.", "id")
    gate["allow"] = allow
    gate["event"].set()


def _text_of(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(str(x.get("text") or "") for x in content if isinstance(x, dict) and x.get("type") == "text")
    return ""


def _on_stream(e: dict) -> None:
    t = e.get("type")
    if t == "message_start":
        AGENT.message_id = str((e.get("message") or {}).get("id") or time.time())
    elif t == "content_block_start":
        kind = (e.get("content_block") or {}).get("type")
        if kind in ("text", "thinking"):
            AGENT.streamed.add(AGENT.message_id)
            publish({"type": "block", "id": f"{AGENT.message_id}:{e.get('index', 0)}", "kind": kind})
    elif t == "content_block_delta":
        d = e.get("delta") or {}
        piece = d.get("text") if d.get("type") == "text_delta" else d.get("thinking") if d.get("type") == "thinking_delta" else None
        if piece:
            publish({"type": "delta", "id": f"{AGENT.message_id}:{e.get('index', 0)}", "text": piece})


def _on_assistant(message: dict) -> None:
    mid = str(message.get("id") or "")
    for i, b in enumerate(message.get("content") or []):
        if not isinstance(b, dict):
            continue
        if b.get("type") == "tool_use":
            name, inp = str(b.get("name") or ""), b.get("input") or {}
            publish({"type": "tool", "id": str(b.get("id") or ""), "name": name, "summary": summary(name, inp)})
        elif b.get("type") in ("text", "thinking") and mid not in AGENT.streamed:
            key = "text" if b["type"] == "text" else "thinking"
            publish({"type": "block", "id": f"{mid}:{i}", "kind": b["type"]})
            publish({"type": "delta", "id": f"{mid}:{i}", "text": str(b.get(key) or "")})


def _on_results(message: dict) -> None:
    content = message.get("content")
    if not isinstance(content, list):
        return
    for b in content:
        if isinstance(b, dict) and b.get("type") == "tool_result":
            publish({"type": "tool_result", "id": str(b.get("tool_use_id") or ""), "text": _text_of(b.get("content"))[:2000], "error": bool(b.get("is_error"))})


def _meta(ev: dict) -> str:
    cost = ev.get("total_cost_usd")
    took = ev.get("duration_ms")
    parts = []
    if isinstance(took, (int, float)):
        parts.append(f"{took / 1000:.1f} s")
    if isinstance(cost, (int, float)):
        parts.append(f"{cost:.4f} USD")
    return " · ".join(parts)


def _read(proc: subprocess.Popen, gen: int) -> None:
    for line in proc.stdout:
        if AGENT.gen != gen:
            return
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        t, parent = ev.get("type"), ev.get("parent_tool_use_id")
        if t == "stream_event" and not parent:
            _on_stream(ev.get("event") or {})
        elif t == "assistant":
            _on_assistant(ev.get("message") or {})
        elif t == "user" and not parent:
            _on_results(ev.get("message") or {})
        elif t == "system" and ev.get("subtype") == "init":
            AGENT.session = ev.get("session_id") or AGENT.session
            set_state("busy" if AGENT.state == "busy" else "ready")
        elif t == "control_request":
            req = ev.get("request") or {}
            if req.get("subtype") == "can_use_tool":
                threading.Thread(target=_decide, args=(ev.get("request_id"), req, gen), daemon=True).start()
            else:
                _respond(ev.get("request_id"), {})
        elif t == "result":
            AGENT.session = ev.get("session_id") or AGENT.session
            bad = bool(ev.get("is_error")) or ev.get("subtype") not in (None, "success")
            text = str(ev.get("result") or "")
            if bad and ("login" in text.lower() or "api key" in text.lower()):
                text += " Open a Claude Code tab, sign in with /login, then send again."
            meta = _meta(ev)
            publish({"type": "result", "ok": not bad, "text": text if bad else "", **({"meta": meta} if meta else {})})
            set_state("ready")
    if AGENT.gen != gen:
        return
    tail = " ".join(AGENT.stderr_tail[-3:]).strip()
    AGENT.proc = None
    _release()
    publish({"type": "notice", "text": f"Claude Code stopped{': ' + tail if tail else '.'}"})
    set_state("exited")


def _drain(proc: subprocess.Popen, gen: int) -> None:
    for line in proc.stderr:
        if AGENT.gen != gen:
            return
        AGENT.stderr_tail.append(line.rstrip())
        del AGENT.stderr_tail[:-20]


def _release() -> None:
    terminal.revoke_token(AGENT.token)
    claude_code.drop_file(AGENT.mcp_file)
    claude_code.drop_file(AGENT.note_file)
    AGENT.token = None
    AGENT.mcp_file = None
    AGENT.note_file = None


def status(project: str | None) -> dict:
    programs = agent_programs.status()
    claude = programs.get("claude") or {}
    try:
        folder = terminal.folder_for(project)
    except terminal.Refusal:
        folder = None
    return {
        "installed": bool(claude.get("installed")),
        "version": claude.get("version"),
        "signedIn": claude.get("signedIn"),
        "install": claude.get("install", ""),
        **AGENT.describe(),
        "modes": list(MODES),
        "folder": folder,
        "formmcp": claude_code.hub_command() is not None,
    }


def start(mode: str, fresh: bool, port: int, project: str | None) -> dict:
    if mode not in MODES:
        raise terminal.Refusal("bad_request", "The mode is ask, auto-edits or plan.", "mode")
    folder = terminal.folder_for(project)
    path = claude_code.found_or_refuse("claude")
    if AGENT.running() and AGENT.mode == mode and not fresh and AGENT.project == project:
        return AGENT.describe()
    if AGENT.proc is not None:
        stop(quiet=True)
    if fresh or AGENT.project != project:
        AGENT.session = None
        with AGENT.lock:
            AGENT.log.clear()
        publish({"type": "reset"}, keep=False)
    AGENT.mode = mode
    AGENT.project = project
    AGENT.token = terminal.issue_token(CHAT_ID)
    AGENT.mcp_file = claude_code.token_file(port, AGENT.token)
    args = [path, "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose", "--include-partial-messages",
            "--permission-prompt-tool", "stdio", "--permission-mode", MODES[mode], "--append-system-prompt", claude_code.note(folder, project),
            "--mcp-config", AGENT.mcp_file]
    allowed = claude_code.read_only_tools()
    if allowed:
        args += ["--allowedTools", *allowed]
    skills = claude_code.skills_plugin()
    if skills:
        args += ["--plugin-dir", str(skills)]
    if AGENT.session:
        args += ["--resume", AGENT.session]
    AGENT.gen += 1
    gen = AGENT.gen
    AGENT.stderr_tail.clear()
    AGENT.streamed.clear()
    set_state("starting")
    env = claude_code.child_env(port, path)
    try:
        try:
            words = agent_programs.start_argv(args, env)
        except agent_programs.Unsafe:
            at = args.index("--append-system-prompt")
            AGENT.note_file = claude_code.note_file(args[at + 1])
            args[at:at + 2] = ["--append-system-prompt-file", AGENT.note_file]
            words = agent_programs.start_argv(args, env)
        proc = subprocess.Popen(words, cwd=folder, env=env, stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=1)
    except (OSError, agent_programs.Unsafe) as exc:
        _release()
        set_state("exited")
        said = exc if isinstance(exc, agent_programs.Unsafe) else exc.strerror or exc
        raise terminal.Refusal("start_failed", f"Claude Code could not start: {said}.")
    AGENT.proc = proc
    threading.Thread(target=_read, args=(proc, gen), name="chat-read", daemon=True).start()
    threading.Thread(target=_drain, args=(proc, gen), name="chat-err", daemon=True).start()
    _write({"type": "control_request", "request_id": "formanything-init", "request": {"subtype": "initialize", "hooks": None}})
    set_state("ready")
    return AGENT.describe()


def send(text: str) -> dict:
    if not AGENT.running():
        raise terminal.Refusal("not_running", "Claude Code is not running in Chat: start it first.")
    if AGENT.state == "busy":
        raise terminal.Refusal("busy", "Claude Code is still answering: wait for it, or stop it first.")
    publish({"type": "user", "text": text})
    if not _write({"type": "user", "message": {"role": "user", "content": [{"type": "text", "text": text}]}, "parent_tool_use_id": None, "session_id": ""}):
        raise terminal.Refusal("not_running", "Claude Code did not take the message.")
    set_state("busy")
    return AGENT.describe()


def stop(quiet: bool = False) -> dict:
    proc = AGENT.proc
    was_busy = AGENT.state == "busy"
    AGENT.gen += 1
    AGENT.proc = None
    _release()
    for gate in list(AGENT.waiting.values()):
        gate["allow"] = False
        gate["event"].set()
    if proc is not None:
        try:
            proc.terminate()
            proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            proc.kill()
        except OSError:
            pass
    if was_busy:
        publish({"type": "result", "ok": False, "text": "Stopped."})
    elif not quiet:
        publish({"type": "notice", "text": "Stopped."})
    set_state("stopped")
    return AGENT.describe()


def _at_exit() -> None:
    if AGENT.proc is not None:
        stop(quiet=True)


atexit.register(_at_exit)
