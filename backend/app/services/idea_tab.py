from pathlib import Path

from app.services import agent_programs, brief, claude_code, idea_prompt, terminal
from app.services.errors import OpError

KINDS = ("claude", "codex", "cursor", "antigravity")
WRITES = ("idea_write", "idea_item", "projects_new")


def _message(kind: str, args: list[str], message: str) -> list[str]:
    if kind == "cursor":
        return ["agent", *args, "--", message]
    if kind == "antigravity":
        return [f"--prompt-interactive={message}", *args]
    return [*args, "--", message]


def _place(idea: str) -> tuple[str, str]:
    try:
        folder = brief.folder(idea)
        text = idea_prompt.ideation(idea)
    except OpError as err:
        raise terminal.Refusal("folder_missing", err.message, "idea")
    return str(folder), text


def _argv(path: str, mcp_file: str, folder: str, text: str | None, env: dict) -> list[str]:
    allowed = [*claude_code.read_only_tools(), *(f"mcp__{claude_code.TAB_SERVER}__formanything_{name}" for name in WRITES)]
    skills = claude_code.skills_plugin()
    cmd = [path, "--mcp-config", mcp_file, "--allowedTools", *allowed, *(["--plugin-dir", str(skills)] if skills else []),
           "--append-system-prompt", claude_code.note(folder, None)]
    if text:
        cmd += ["--", text]
    return agent_programs.start_argv(cmd, env)


def _claude(port: int, folder: str, text: str, cols: int, rows: int) -> dict:
    path = claude_code.found_or_refuse("claude")
    sid = terminal.new_id()
    token = terminal.issue_token(sid)
    mcp_file = claude_code.token_file(port, token)
    env = claude_code.child_env(port, path)
    typed = None
    try:
        try:
            cmd = _argv(path, mcp_file, folder, text, env)
        except agent_programs.Unsafe:
            cmd, typed = _argv(path, mcp_file, folder, None, env), text
        session = terminal.open_session(folder, cols, rows, "Claude Code · idea", cmd, env, "claude", sid)
    except BaseException as exc:
        terminal.revoke_token(token)
        claude_code.drop_file(mcp_file)
        if isinstance(exc, agent_programs.Unsafe):
            raise terminal.Refusal("start_failed", f"Claude Code was not started: {exc}.")
        raise
    session.on_close.append(lambda: terminal.revoke_token(token))
    session.on_close.append(lambda: claude_code.drop_file(mcp_file))
    if typed:
        terminal.type_when_ready(session, typed.replace("\r\n", "\n").replace("\r", "\n") + "\r")
    return session.describe()


def _program(kind: str, port: int, folder: str, text: str, cols: int, rows: int) -> dict:
    title = agent_programs.PROGRAMS[kind]["title"]
    path = claude_code.found_or_refuse(kind)
    sid = terminal.new_id()
    token = terminal.issue_token(sid)
    env = agent_programs.child_env(path, base=terminal.base_env(port), extra=claude_code.tab_env(port, token))
    extra = agent_programs.codex_args(claude_code.note(folder, None, title)) if kind == "codex" else []
    lent = agent_programs.servers_file(kind, Path.home() if kind in agent_programs.USER_LENT else Path(folder)) if kind in agent_programs.SERVERS_FILES else None
    entry = agent_programs.tab_entry(kind, port, token)
    typed = None
    try:
        try:
            argv = agent_programs.start_argv([path, *_message(kind, extra, text)], env)
        except agent_programs.Unsafe:
            argv, typed = agent_programs.start_argv([path, *extra], env), text
    except agent_programs.Unsafe as exc:
        terminal.revoke_token(token)
        raise terminal.Refusal("start_failed", f"{title} was not started: {exc}.")
    try:
        if lent:
            agent_programs.lend(lent, claude_code.TAB_SERVER, entry)
        session = terminal.open_session(folder, cols, rows, f"{title} · idea", argv, env, kind, sid)
    except BaseException as exc:
        terminal.revoke_token(token)
        if lent:
            agent_programs.give_back(lent, claude_code.TAB_SERVER, entry)
        if isinstance(exc, OSError):
            raise terminal.Refusal("start_failed", f"{title} could not start: {exc}")
        raise
    session.on_close.append(lambda: terminal.revoke_token(token))
    if lent:
        session.on_close.append(lambda: agent_programs.give_back(lent, claude_code.TAB_SERVER, entry))
    if typed:
        terminal.type_when_ready(session, typed.replace("\r\n", "\n").replace("\r", "\n") + "\r")
    return session.describe()


def open_tab(kind: str, port: int, idea: str, cols: int, rows: int) -> dict:
    if kind not in KINDS:
        raise terminal.Refusal("bad_request", f"There is no agent program called {kind}: choose claude, codex, cursor or antigravity.", "kind")
    folder, text = _place(idea)
    running = next((s for s in terminal.SESSIONS.values() if s.kind == kind and s.alive and s.cwd == folder), None)
    if running is not None:
        return running.describe()
    if kind == "claude":
        return _claude(port, folder, text, cols, rows)
    return _program(kind, port, folder, text, cols, rows)
