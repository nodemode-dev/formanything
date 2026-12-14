from app.services import agent_programs, brief, claude_code, idea_prompt, terminal
from app.services.errors import OpError

KINDS = ("claude", "codex", "cursor", "antigravity", "grok")
WRITES = ("idea_write", "idea_item", "projects_new")


def _place(idea: str) -> tuple[str, str]:
    try:
        folder = brief.folder(idea)
        text = idea_prompt.ideation(idea)
    except OpError as err:
        raise terminal.Refusal("folder_missing", err.message, "idea")
    return str(folder), text


def _argv(path: str, mcp_file: str, folder: str, text: str | None, env: dict, noted: str | None = None) -> list[str]:
    allowed = [*claude_code.read_only_tools(), *(f"mcp__{claude_code.TAB_SERVER}__formanything_{name}" for name in WRITES)]
    skills = claude_code.skills_plugin()
    told = ["--append-system-prompt-file", noted] if noted else ["--append-system-prompt", claude_code.note(folder, None)]
    flags = ["--mcp-config", mcp_file, "--allowedTools", *allowed, *(["--plugin-dir", str(skills)] if skills else []), *told]
    return agent_programs.start_argv([path, *agent_programs.with_message("claude", flags, text)], env)


def _claude(port: int, folder: str, text: str, cols: int, rows: int) -> dict:
    path = claude_code.found_or_refuse("claude")
    sid = terminal.new_id()
    token = terminal.issue_token(sid)
    mcp_file = claude_code.token_file(port, token)
    env = claude_code.child_env(port, path)
    typed = None
    noted = None
    try:
        try:
            cmd = _argv(path, mcp_file, folder, text, env)
        except agent_programs.Unsafe:
            noted = claude_code.note_file(claude_code.note(folder, None))
            try:
                cmd = _argv(path, mcp_file, folder, text, env, noted)
            except agent_programs.Unsafe:
                cmd, typed = _argv(path, mcp_file, folder, None, env, noted), text
        session = terminal.open_session(folder, cols, rows, "Claude Code · idea", cmd, env, "claude", sid)
    except BaseException as exc:
        terminal.revoke_token(token)
        claude_code.drop_file(mcp_file)
        claude_code.drop_file(noted)
        if isinstance(exc, agent_programs.Unsafe):
            raise terminal.Refusal("start_failed", f"Claude Code was not started: {exc}.")
        raise
    session.on_close.append(lambda: terminal.revoke_token(token))
    session.on_close.append(lambda: claude_code.drop_file(mcp_file))
    session.on_close.append(lambda: claude_code.drop_file(noted))
    if typed:
        terminal.type_when_ready(session, typed.replace("\r\n", "\n").replace("\r", "\n") + "\r")
    return session.describe()


def open_tab(kind: str, port: int, idea: str, cols: int, rows: int) -> dict:
    if kind not in KINDS:
        raise terminal.Refusal("bad_request", f"There is no agent program called {kind}: choose claude, codex, cursor, antigravity or grok.", "kind")
    folder, text = _place(idea)
    running = next((s for s in terminal.SESSIONS.values() if s.kind == kind and s.alive and s.cwd == folder), None)
    if running is not None:
        return running.describe()
    if kind == "claude":
        return _claude(port, folder, text, cols, rows)
    title = agent_programs.PROGRAMS[kind]["title"]
    return agent_programs.open_tab(kind, port, None, cols, rows, text, folder=folder, title=f"{title} · idea")
