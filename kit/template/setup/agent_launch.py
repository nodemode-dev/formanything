#!/usr/bin/env python3
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import agents

LOOKUP = os.path.join(ROOT, "backend", "app", "services", "agent_lookup.py")
KINDS = ("claude", "codex", "cursor", "antigravity")
OVERRIDES = {"claude": "FORMSTARTER_CLAUDE_BIN", "codex": "FORMSTARTER_CODEX_BIN", "cursor": "FORMSTARTER_CURSOR_BIN", "antigravity": "FORMSTARTER_ANTIGRAVITY_BIN"}
FILES = {"cursor": (".cursor", "mcp.json"), "antigravity": (".agents", "mcp_config.json")}
SKILL = agents.USE_SKILLS[0]
MESSAGE_VAR = "FORMSTARTER_MESSAGE"
MESSAGE_FILE_VAR = "FORMSTARTER_MESSAGE_FILE"
BATCH_ENDINGS = (".cmd", ".bat")
INTERPRETER_SIGNS = re.compile(r'[&|<>^()%!"\x00-\x1f]')
SHIM_SCRIPT = re.compile(r'"%~?dp0%?\\?([^"%]+\.[cm]?js)"\s+%\*')


class Refused(Exception):
    pass


def first_message() -> str | None:
    text = os.environ.pop(MESSAGE_VAR, None)
    name = os.environ.pop(MESSAGE_FILE_VAR, None)
    if text is not None and name is not None:
        raise Refused(f"give the first message in {MESSAGE_VAR} or in a file named by {MESSAGE_FILE_VAR}, not both")
    if name is not None:
        try:
            text = Path(name).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as err:
            raise Refused(f"the first message file {name} cannot be read ({err})")
        if text.endswith("\n"):
            text = text[:-1].rstrip("\r")
    return text if text else None


def with_message(kind: str, message: str | None) -> list[str]:
    if message is None:
        return []
    if kind == "antigravity":
        return [f"--prompt-interactive={message}"]
    if kind == "cursor":
        return ["agent", "--", message]
    return ["--", message]


def shim_target(path: str, env: dict) -> list[str] | None:
    try:
        text = Path(path).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    found = SHIM_SCRIPT.search(text)
    if not found:
        return None
    folder = Path(path).parent
    script = folder / found.group(1).replace("\\", os.sep)
    if not script.is_file():
        return None
    beside = folder / "node.exe"
    node = str(beside) if beside.is_file() else shutil.which("node", path=env.get("PATH"))
    return [node, str(script)] if node else None


def windows_words(words: list[str], env: dict) -> list[str]:
    if not words[0].lower().endswith(BATCH_ENDINGS):
        return words
    direct = shim_target(words[0], env)
    if direct:
        return [*direct, *words[1:]]
    for word in words[1:]:
        if INTERPRETER_SIGNS.search(word):
            raise Refused(f"{Path(words[0]).name} is a batch file, and the command interpreter would read part of {word[:60]!r} as its own syntax, so it was not started; install the program so that it is not a batch file, or start it from its own folder")
    return words


def say(text: str) -> None:
    print(f"[formstarter] {text}", file=sys.stderr)


def lookup():
    spec = importlib.util.spec_from_file_location("formstarter_agent_lookup", LOOKUP)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def entry() -> dict:
    return {"command": agents.LAUNCH, "args": list(agents.ARGS)}


def note() -> str:
    skill = Path(agents.SOURCE) / SKILL / "SKILL.md"
    return (f"FormStarter, the app on this computer, is attached as the MCP server {agents.SERVER}: its formstarter_* and cmd_* tools "
            f"act on the notes open in its window, and the person answers in that window before a change is made. "
            f"Read {skill} before the first change; it routes to the right sub-skill for each task.")


def claude_args() -> list[str]:
    config = json.dumps({"mcpServers": {agents.SERVER: {"type": "stdio", **entry()}}})
    return ["--mcp-config", config, "--allowedTools", f"mcp__{agents.SERVER}", "--append-system-prompt", note()]


def codex_args() -> list[str]:
    key = f"mcp_servers.{agents.SERVER}"
    return ["-c", f"{key}.command={json.dumps(agents.LAUNCH)}", "-c", f"{key}.args={json.dumps(list(agents.ARGS))}",
            "-c", f"{key}.startup_timeout_sec=90", "-c", f"{key}.tool_timeout_sec=600", "-c", f"developer_instructions={json.dumps(note())}"]


def server_file(kind: str, folder: Path) -> Path:
    return folder.joinpath(*FILES[kind])


def ensure_file(kind: str, folder: Path, dry: bool) -> str:
    path = server_file(kind, folder)
    try:
        data = json.loads(path.read_text(encoding="utf-8") or "{}") if path.exists() else {}
    except (OSError, ValueError):
        data = None
    if not isinstance(data, dict) or not isinstance(data.get("mcpServers", {}), dict):
        raise SystemExit(f"[formstarter] {path} is not an MCP servers file FormStarter can read, so it was left alone and nothing was started.")
    have = data.get("mcpServers", {}).get(agents.SERVER)
    if have is not None:
        problems = []
        agents.check_server(str(path), have, problems)
        mine = agents.ours(have) or not problems
        return f"{path} already names {agents.SERVER}" + ("" if mine else ", in an entry FormStarter did not write; it was left alone")
    if dry:
        return f"would add {agents.SERVER} to {path}"
    data.setdefault("mcpServers", {})[agents.SERVER] = entry()
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + f".part-{os.getpid()}")
    part.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    os.replace(part, path)
    return f"added {agents.SERVER} to {path}; the other servers there were kept"


def skill_hint(kind: str, folder: Path) -> str | None:
    home = Path(os.environ.get("HOME", str(Path.home())))
    places = [folder / (".claude" if kind == "claude" else ".agents") / "skills", agents.user_skills(kind, home)]
    if any((p / SKILL / "SKILL.md").is_file() for p in places):
        return None
    return f"the {SKILL} skill is not installed where this program looks for skills; ./formstarter agents install {kind} copies it for this user"


def main(argv: list[str]) -> int:
    if not argv or argv[0] not in KINDS:
        say(f"usage: ./formstarter claude|codex|cursor|antigravity [--print-config] [arguments for the program]; a first message may also come in {MESSAGE_VAR} or in a file named by {MESSAGE_FILE_VAR}")
        return 2
    kind, rest = argv[0], argv[1:]
    dry = bool(rest) and rest[0] == "--print-config"
    if dry:
        rest = rest[1:]
    folder = Path(os.environ.get("FORMSTARTER_CALLER_DIR") or os.getcwd()).resolve()
    try:
        message = first_message()
    except Refused as err:
        say(str(err))
        return 2
    finder = lookup()
    found = finder.check(finder.find(kind, override_vars=(OVERRIDES[kind],)))
    extra = claude_args() if kind == "claude" else codex_args() if kind == "codex" else []
    placed = with_message(kind, message)
    if dry:
        print(json.dumps({"program": kind, "found": found.path, "state": found.state, "version": found.version, "folder": str(folder),
                          "arguments": extra, "message": placed, "file": ensure_file(kind, folder, True) if kind in FILES else None, "skill": skill_hint(kind, folder)}, indent=2))
        return 0
    if found.state != "runs" or not found.path:
        say(finder.sentence(found, finder.install(kind)))
        return 1
    told = ensure_file(kind, folder, False) if kind in FILES else None
    if told:
        say(told)
    hint = skill_hint(kind, folder)
    if hint:
        say(hint)
    env = finder.child_env(found.path)
    for name in ("FORMSTARTER_TOKEN", "FORMSTARTER_TAB_TOKEN", "FORMSTARTER_MCP_URL", MESSAGE_VAR, MESSAGE_FILE_VAR):
        env.pop(name, None)
    words = [found.path, *extra, *rest, *placed]
    if os.name == "nt":
        try:
            words = windows_words(words, env)
        except Refused as err:
            say(f"{err}. A first message is safest in a file named by {MESSAGE_FILE_VAR}.")
            return 1
    return subprocess.call(words, cwd=str(folder), env=env)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
