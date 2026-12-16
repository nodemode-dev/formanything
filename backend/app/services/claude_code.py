import json
import os
import secrets
import shutil
import sys
import threading
from pathlib import Path

from app.services import agent_programs, formportal_paths, paths, terminal

TAB_SERVER = "formanything_tab"
HUB = "formmcp"
TOKEN_VAR = "FORMANYTHING_TAB_TOKEN"
URL_VAR = "FORMANYTHING_URL"
MCP_URL_VAR = "FORMANYTHING_MCP_URL"
TAB_VARS = (TOKEN_VAR, MCP_URL_VAR, URL_VAR)
TOKEN_FOLDER = "AgentTokens"
SKILLS_FOLDER = "agent-skills"
HUB_FOLDERS = (".local/bin", ".formmcp/bin", "bin")
_open_lock = threading.Lock()
_swept = {"done": False}


def own_command() -> list[str]:
    if paths.frozen():
        return [sys.executable, "mcp"]
    venv = paths.backend_dir() / "venv" / "Scripts" / "python.exe"
    if os.name == "nt" and venv.is_file():
        return [str(venv), str(paths.backend_dir() / "formanything_engine.py"), "mcp"]
    launcher = paths.repo_root() / ("formanything.bat" if os.name == "nt" else "formanything")
    return [str(launcher), "mcp"]


def hub_command() -> list[str] | None:
    found = os.environ.get("FORMMCP_BIN") or shutil.which(HUB)
    if found and os.path.isfile(found):
        return [found, "mcp"]
    for place in HUB_FOLDERS:
        candidate = Path.home() / place / HUB
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return [str(candidate), "mcp"]
    portal = formportal_paths.program(HUB, (HUB,))
    return [str(portal), "mcp"] if portal else None


def tab_env(port: int, token: str) -> dict:
    return {URL_VAR: terminal.engine_url(port), MCP_URL_VAR: terminal.mcp_url(port), TOKEN_VAR: token}


def mcp_servers(port: int, token: str) -> dict:
    own = own_command()
    servers: dict = {TAB_SERVER: {"type": "stdio", "command": own[0], "args": own[1:], "env": tab_env(port, token)}}
    hub = hub_command()
    if hub:
        servers[HUB] = {"type": "stdio", "command": hub[0], "args": hub[1:]}
    return servers


def _sweep(folder: Path) -> None:
    if _swept["done"]:
        return
    _swept["done"] = True
    for old in [*folder.glob("mcp-*.json"), *folder.glob("note-*.txt")]:
        drop_file(str(old))


def token_file(port: int, token: str) -> str:
    folder = paths.home() / TOKEN_FOLDER
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    _sweep(folder)
    path = folder / f"mcp-{secrets.token_hex(8)}.json"
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(json.dumps({"mcpServers": mcp_servers(port, token)}))
    return str(path)


def note_file(text: str) -> str:
    folder = paths.home() / TOKEN_FOLDER
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    path = folder / f"note-{secrets.token_hex(8)}.txt"
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(text)
    return str(path)


def drop_file(path: str | None) -> None:
    if not path:
        return
    try:
        os.unlink(path)
    except OSError:
        return


def note(folder: str, project: str | None, program: str = "Claude Code") -> str:
    where = f"the Form app project {project}" if project else "no project yet"
    skills = skills_plugin()
    packs = f" FormAnything's skill packs are in {skills / 'skills'}: read formanything-driving/SKILL.md before using the tools and form-app-author/SKILL.md before changing the app." if skills else ""
    return (
        f"You are {program} inside FormAnything, the Form family's app studio, in a tab of its agent dock. "
        f"Your working directory is {folder} ({where}). "
        f"FormAnything's own tools are connected for this tab as the {TAB_SERVER} MCP server: use them to list and open projects, "
        "check an app against the Form App Contract, build it and prepare its submission, and read the contract before changing an app. "
        f"When the {HUB} server is connected, use it to reach the other Form apps. Ask the person before submitting anything.{packs}"
    )


def skills_plugin() -> Path | None:
    source = paths.resource_dir() / "skills"
    if not source.is_dir():
        return None
    root = paths.home() / SKILLS_FOLDER
    try:
        for pack in sorted(p for p in source.iterdir() if (p / "SKILL.md").is_file() and not p.name.endswith("-harness")):
            target = root / "skills" / pack.name
            if _same(pack, target):
                continue
            shutil.rmtree(target, ignore_errors=True)
            shutil.copytree(pack, target, ignore=shutil.ignore_patterns("__pycache__"))
        manifest = root / ".claude-plugin" / "plugin.json"
        text = json.dumps({"name": "formanything", "description": "FormAnything's skill packs for making a Form app through its tools."}, indent=2) + "\n"
        if not manifest.is_file() or manifest.read_text(encoding="utf-8") != text:
            manifest.parent.mkdir(parents=True, exist_ok=True)
            manifest.write_text(text, encoding="utf-8")
    except OSError:
        return None
    return root


def _same(a: Path, b: Path) -> bool:
    if not b.is_dir():
        return False
    def listing(root: Path) -> dict:
        return {p.relative_to(root).as_posix(): p.stat().st_size for p in root.rglob("*") if p.is_file() and "__pycache__" not in p.parts}
    left, right = listing(a), listing(b)
    return left == right and all((a / n).read_bytes() == (b / n).read_bytes() for n in left)


def read_only_tools() -> list[str]:
    try:
        from app import mcp

        return [f"mcp__{TAB_SERVER}__{t['name']}" for t in mcp.tools() if t.get("annotations", {}).get("readOnlyHint")]
    except Exception:
        return []


def argv(path: str, mcp_file: str, folder: str, project: str | None, prompt: str | None, resume: str | None, env: dict | None = None,
         noted: str | None = None) -> list[str]:
    allowed = read_only_tools()
    skills = skills_plugin()
    told = ["--append-system-prompt-file", noted] if noted else ["--append-system-prompt", note(folder, project)]
    cmd = [path, "--mcp-config", mcp_file, *(["--allowedTools", *allowed] if allowed else []), *(["--plugin-dir", str(skills)] if skills else []), *told]
    if resume:
        cmd += ["--resume", resume]
    return agent_programs.start_argv(agent_programs.with_message("claude", cmd, prompt), env)


def child_env(port: int, path: str) -> dict:
    return agent_programs.child_env(path, base=terminal.base_env(port), extra={URL_VAR: terminal.engine_url(port), MCP_URL_VAR: terminal.mcp_url(port)})


def found_or_refuse(kind: str) -> str:
    found = agent_programs.usable(kind)
    if found.state != "runs" or not found.path:
        raise terminal.Refusal("not_installed", agent_programs.sentence(found))
    return found.path


def open_tab(port: int, project: str | None, cols: int, rows: int, prompt: str | None = None, resume: str | None = None) -> dict:
    with _open_lock:
        folder = terminal.folder_for(project)
        running = next((s for s in terminal.SESSIONS.values() if s.kind == "claude" and s.alive and s.cwd == folder), None)
        if running is not None and not resume:
            if prompt:
                terminal.write(running.id, prompt.replace("\r\n", "\n").replace("\r", "\n") + "\r")
            return running.describe()
        path = found_or_refuse("claude")
        sid = terminal.new_id()
        token = terminal.issue_token(sid)
        mcp_file = token_file(port, token)
        title = "Claude Code (from Chat)" if resume else "Claude Code"
        env = child_env(port, path)
        typed = None
        noted = None
        try:
            try:
                cmd = argv(path, mcp_file, folder, project, prompt, resume, env)
            except agent_programs.Unsafe:
                noted = note_file(note(folder, project))
                try:
                    cmd = argv(path, mcp_file, folder, project, prompt, resume, env, noted)
                except agent_programs.Unsafe:
                    if not prompt:
                        raise
                    cmd, typed = argv(path, mcp_file, folder, project, None, resume, env, noted), prompt
            session = terminal.open_session(folder, cols, rows, title, cmd, env, "claude", sid)
        except BaseException as exc:
            terminal.revoke_token(token)
            drop_file(mcp_file)
            drop_file(noted)
            if isinstance(exc, agent_programs.Unsafe):
                raise terminal.Refusal("start_failed", f"Claude Code was not started: {exc}.")
            raise
        session.on_close.append(lambda: terminal.revoke_token(token))
        session.on_close.append(lambda: drop_file(mcp_file))
        session.on_close.append(lambda: drop_file(noted))
        if typed:
            terminal.type_when_ready(session, typed.replace("\r\n", "\n").replace("\r", "\n") + "\r")
        return session.describe()
