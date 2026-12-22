#!/usr/bin/env python3
"""./formanything agents: FormAnything's agent kit.

  sync [--check]   mirror skills/ into .claude/skills and .agents/skills, ask the MCP server (./formanything mcp) for its
                   tools over stdio, and write agents/manifest.json and skills/formanything-driving/references/tools.md
                   from that answer; --check changes nothing and exits 1 on any drift or failed gate
  check            the same as sync --check
  install [--user] [--dry-run] [claude|codex|cursor|antigravity|grok|opencode ...]
                   register the formanything server (and formMCP when it is installed) with the six agent programs for
                   this user account (Grok Build in ~/.grok/config.toml, OpenCode in ~/.config/opencode/opencode.json), and copy the packs an agent uses into their skills
                   folders; files are backed up before they change, and a second run changes nothing
  status           what is set up on this computer, client by client
  allowed          the read-only tools, as Claude Code names them, that ./formanything claude lets run without asking
  launch claude|codex|cursor|antigravity|grok [--in <folder or project id>] [args ...]
                   start the program in that folder (default: the folder you are in) with the formanything server
                   registered for that run only: Claude Code by a private --mcp-config file with the packs as a session
                   plugin, Codex by its -c overrides, Cursor, Antigravity and Grok by an entry lent into the folder's
                   .cursor/mcp.json, your ~/.gemini/config/mcp_config.json or the folder's .mcp.json and given back
                   when the program ends
  arm claude|codex|cursor|antigravity|grok [--in <folder or project id>] [args ...]
                   what ./formanything claude|codex|cursor|antigravity|grok runs: launch, except that claude without --in
                   opens Claude Code in this repository with .mcp.json and the read-only tools allowed
  launcher <command> [args ...]
                   what formanything.bat runs for agents and the five arms, with its whole line, command word first

  A first message for the program, on any arm: after -- on the line (./formanything claude --in formdemo -- "text"),
  or, from formanything.bat or another program, in FORMANYTHING_MESSAGE or in a file named by FORMANYTHING_MESSAGE_FILE
  that only you can write, so the command interpreter never reads it. It is given as each program reads one: after -- for
  Claude Code and Codex, as agent -- <text> for Cursor, as --prompt-interactive=<text> for Antigravity; Grok starts
  without it, to be typed once it is ready.
"""

import ast
import hashlib
import json
import os
import queue
import re
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = "formanything"
SKILLS = ROOT / "skills"
MIRRORS = (ROOT / ".claude" / "skills", ROOT / ".agents" / "skills")
MANIFEST = ROOT / "agents" / "manifest.json"
DRIVING = "formanything-driving"
REFERENCE = SKILLS / DRIVING / "references" / "tools.md"
ENGINE = ROOT / "backend" / "formanything_engine.py"
STARTER = ROOT / "backend" / "engine_start.py"
TAURI = ROOT / "src-tauri" / "tauri.conf.json"
PORTAL_PATHS = ROOT / "backend" / "app" / "services" / "formportal_paths.py"
ROUTERS = ROOT / "backend" / "app" / "routers"
DOCK_DIR = ROOT / "frontend" / "src" / "dock"
ADAPTER = ROOT / "frontend" / "src" / "dock-adapter.ts"
LAUNCH = str(ROOT / ("formanything.bat" if os.name == "nt" else "formanything"))
CLIENTS = ("claude", "codex", "cursor", "antigravity", "grok")
REGISTERS = (*CLIENTS, "opencode")
HUB = "formmcp"
HUB_PLACES = (".local/bin/formmcp", ".cargo/bin/formmcp", "Applications/formMCP.app/Contents/MacOS/formmcp")
HUB_READS = ("family_apps", "suggest_app", "app_tools", "app_resources", "read_app_resource", "app_prompts", "get_app_prompt", "extensions_list")
HUB_SYSTEM = ("/Applications/formMCP.app/Contents/MacOS/formmcp", "/usr/local/bin/formmcp", "/opt/homebrew/bin/formmcp", "/usr/bin/formmcp")
CLAUDE_PLACES = (".local/bin/claude", ".claude/local/claude", ".npm-global/bin/claude")
PROTOCOL = "2025-06-18"
WAIT = float(os.environ.get("FORMANYTHING_MCP_WAIT", "60"))
ARCHIVES = (".zip", ".tar", ".gz", ".tgz", ".bz2", ".xz", ".7z", ".rar", ".skill")
EMOJI = re.compile("[" + chr(0x1F000) + "-" + chr(0x1FAFF) + chr(0x2600) + "-" + chr(0x27BF) + chr(0x2B00) + "-" + chr(0x2BFF) + chr(0xFE0F) + chr(0x200D) + "]")
DASHES = (chr(0x2014), chr(0x2013))
TAG = re.compile(r"</?[A-Za-z][A-Za-z0-9_.:-]*(\s[^<>]*)?/?>")
NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,79}$")


class ServerError(Exception):
    pass


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def packs() -> list[str]:
    return sorted(p.name for p in SKILLS.iterdir() if (p / "SKILL.md").is_file()) if SKILLS.is_dir() else []


def user_packs() -> list[str]:
    return [n for n in packs() if not n.endswith("-harness")]


def sub_skills(pack: str) -> list[str]:
    folder = SKILLS / pack / "sub-skills"
    return sorted(p.name for p in folder.iterdir() if (p / "SUB-SKILL.md").is_file()) if folder.is_dir() else []


def files(folder: Path) -> dict:
    if not folder.is_dir():
        return {}
    return {p.relative_to(folder).as_posix(): p.read_bytes() for p in sorted(folder.rglob("*")) if p.is_file() and "__pycache__" not in p.parts}


def server_command() -> list[str]:
    return [sys.executable, str(ENGINE), "mcp", "--local"]


def ask_server() -> tuple[dict, list[dict]]:
    if not ENGINE.is_file():
        raise ServerError(f"{rel(ENGINE)} is missing")
    try:
        proc = subprocess.Popen(server_command(), cwd=str(ROOT / "backend"), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8")
    except OSError as err:
        raise ServerError(f"the MCP server did not start: {err}") from err
    lines: queue.Queue = queue.Queue()
    errors: list[str] = []

    def pump() -> None:
        for line in proc.stdout:
            lines.put(line)
        lines.put(None)

    def drain() -> None:
        for line in proc.stderr:
            errors.append(line.rstrip())

    threading.Thread(target=pump, daemon=True).start()
    threading.Thread(target=drain, daemon=True).start()

    def send(message: dict) -> None:
        try:
            proc.stdin.write(json.dumps(message) + "\n")
            proc.stdin.flush()
        except OSError as err:
            raise ServerError(f"the MCP server closed its input: {err}") from err

    def answer(ident: int) -> dict:
        end = time.monotonic() + WAIT
        while True:
            try:
                line = lines.get(timeout=max(0.1, end - time.monotonic()))
            except queue.Empty:
                raise ServerError(f"the MCP server did not answer within {WAIT:g} seconds") from None
            if line is None:
                proc.wait(timeout=5)
                said = "; ".join(e for e in errors[-3:] if e) or "no message"
                raise ServerError(f"the MCP server stopped (exit {proc.returncode}): {said}")
            line = line.strip()
            if not line:
                continue
            try:
                message = json.loads(line)
            except ValueError:
                raise ServerError(f"the MCP server wrote a line that is not JSON on stdout: {line[:120]}") from None
            if message.get("id") != ident:
                continue
            if "error" in message:
                raise ServerError(f"the MCP server refused: {message['error'].get('message', message['error'])}")
            return message.get("result") or {}

    try:
        send({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": PROTOCOL, "capabilities": {}, "clientInfo": {"name": f"{APP}-agents-sync", "version": "1"}}})
        hello = answer(1)
        send({"jsonrpc": "2.0", "method": "notifications/initialized"})
        tools: list[dict] = []
        cursor, ident = None, 2
        while True:
            send({"jsonrpc": "2.0", "id": ident, "method": "tools/list", "params": {"cursor": cursor} if cursor else {}})
            page = answer(ident)
            tools.extend(page.get("tools") or [])
            cursor = page.get("nextCursor")
            ident += 1
            if not cursor:
                break
        return hello, tools
    finally:
        try:
            proc.stdin.close()
        except OSError:
            pass
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()


def read_only(tool: dict) -> bool:
    return (tool.get("annotations") or {}).get("readOnlyHint") is True


def approval_gated(tool: dict) -> bool:
    meta = tool.get("_meta") or {}
    return any(meta.get(key) is True for key in (f"{APP}/approval", "approval_gated", "approval"))


def transports() -> list[str]:
    found = ["stdio"]
    for path in sorted(ROUTERS.glob("*.py")) if ROUTERS.is_dir() else []:
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except (OSError, SyntaxError, ValueError):
            continue
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for d in node.decorator_list:
                    if isinstance(d, ast.Call) and isinstance(d.func, ast.Attribute) and d.func.attr == "post" and d.args and isinstance(d.args[0], ast.Constant) and d.args[0].value == "/mcp":
                        return ["stdio", "http"]
    return found


def dock() -> dict:
    present = (DOCK_DIR / "MANIFEST.json").is_file()
    if not present:
        return {"present": False, "positions": [], "tabs": []}
    adapter = ADAPTER.read_text(encoding="utf-8") if ADAPTER.is_file() else ""
    state = DOCK_DIR / "state.ts"
    sides = re.search(r"type DockSide = ([^;\n]+)", state.read_text(encoding="utf-8")) if state.is_file() else None
    positions = re.findall(r"'([a-z]+)'", sides.group(1)) if sides else ["bottom"]
    mode = re.search(r"mode:\s*'([a-z-]+)'", adapter)
    if (mode and mode.group(1) != "own") or re.search(r"canDockRight:\s*\(\)\s*=>\s*false", adapter):
        positions = ["bottom"]
    builtin = re.search(r"builtin:\s*([^}\n]*)", adapter)
    tabs: list[str] = []
    if builtin:
        for token in re.findall(r"'([A-Za-z0-9._-]+)'|\b([A-Z][A-Z0-9_]*)\b", builtin.group(1)):
            names = [token[0]] if token[0] else []
            if token[1]:
                held = re.search(r"const " + token[1] + r"\b[^=]*=\s*\[([^\]]*)\]", adapter)
                names = re.findall(r"'([A-Za-z0-9._-]+)'", held.group(1)) if held else []
            tabs += [n for n in names if n not in tabs]
    if re.search(r"=== 'agent'", adapter) and "agent" not in tabs:
        tabs.append("agent")
    return {"present": True, "positions": positions, "tabs": tabs}


def server_launch() -> dict | None:
    try:
        bundled = json.loads(TAURI.read_text(encoding="utf-8"))["bundle"]["externalBin"]
        entry, start = ENGINE.read_text(encoding="utf-8"), STARTER.read_text(encoding="utf-8")
    except (OSError, ValueError, KeyError):
        return None
    program = next((Path(b).name for b in bundled if Path(b).name == ENGINE.stem.replace("_", "-")), None)
    words = re.search(r'(?m)^MCP_WORDS = \((\[[^\]]+\])', start)
    if not program or not words or not re.search(r"(?m)^def main\(\)[^\n]*:\n    engine_start\.prepare\(\)", entry):
        return None
    return {"binary": program, "args": json.loads(words.group(1))}


def manifest(tools: list[dict]) -> str:
    names = [t["name"] for t in tools]
    doc = {
        "format": "form-agent-manifest",
        "version": 1,
        "app": APP,
        "mcp": {
            "tools": names,
            "read_only": [t["name"] for t in tools if read_only(t)],
            "approval_gated": [t["name"] for t in tools if approval_gated(t)],
            "transports": transports(),
            "launch": server_launch(),
        },
        "skills": [{"name": n, "sub_skills": sub_skills(n)} for n in packs()],
        "dock": dock(),
        "extensions": None,
    }
    return json.dumps(doc, indent=2) + "\n"


def manifest_problems(text: str) -> list[str]:
    doc = json.loads(text)
    out = []
    mcp = doc["mcp"]
    lists = [("mcp.tools", mcp["tools"]), ("mcp.read_only", mcp["read_only"]), ("mcp.approval_gated", mcp["approval_gated"]), ("dock.tabs", doc["dock"]["tabs"])]
    lists += [(f"skills.{s['name']}.sub_skills", s["sub_skills"]) for s in doc["skills"]]
    lists.append(("skills", [s["name"] for s in doc["skills"]]))
    for where, items in lists:
        for item in items:
            if not NAME.match(item):
                out.append(f"agents/manifest.json: {where} holds {item!r}, not a manifest name")
        if len(set(items)) != len(items):
            out.append(f"agents/manifest.json: {where} repeats a name")
    if not mcp["tools"]:
        out.append("agents/manifest.json: the MCP server lists no tool")
    if not mcp["launch"]:
        out.append("agents/manifest.json: mcp.launch is empty, because tauri.conf.json bundles no engine or its entry no longer starts with engine_start.prepare()")
    for p in doc["dock"]["positions"]:
        if p not in ("left", "right", "bottom", "floating"):
            out.append(f"agents/manifest.json: dock position {p!r} is not one the manifest knows")
    return out


def cell(text: str) -> str:
    return " ".join(str(text).split()).replace("|", "\\|")


def plain(text: str) -> str:
    return re.sub(r"<([^<>\n]*)>", r"[\1]", str(text or "").strip())


def kind(spec: dict) -> str:
    if "enum" in spec:
        return "one of " + ", ".join(f"`{v}`" for v in spec["enum"])
    value = spec.get("type")
    if isinstance(value, list):
        return " or ".join(value)
    if value == "array" and isinstance(spec.get("items"), dict) and spec["items"].get("type"):
        return f"array of {spec['items']['type']}"
    if not value and ("anyOf" in spec or "oneOf" in spec):
        return " or ".join(str(s.get("type", "value")) for s in spec.get("anyOf") or spec.get("oneOf") if isinstance(s, dict))
    return str(value or "value")


WRAP = 100
BLOCK_START = re.compile(r"(?:[-+*>|=#~]|\d{1,9}[.)]|```)")


def wrapped(text: str, lead: str = "", more: str = "") -> list[str]:
    lines: list[str] = []
    line = lead
    fresh = True
    for word in str(text).split():
        if fresh:
            line += word
            fresh = False
        elif len(line) + 1 + len(word) > WRAP and not BLOCK_START.match(word):
            lines.append(line)
            line = more + word
        else:
            line += " " + word
    lines.append(line)
    return lines


def paragraphs(text: str) -> list[str]:
    out: list[str] = []
    for part in re.split(r"\n\s*\n", str(text)):
        if part.strip():
            out += [*wrapped(part), ""]
    return out


def reference(hello: dict, tools: list[dict]) -> str:
    ro = sum(1 for t in tools if read_only(t))
    gated = sum(1 for t in tools if approval_gated(t))
    out = [
        "# FormAnything MCP tools",
        "",
        *paragraphs("Written by `./formanything agents sync` from the answer of FormAnything's own MCP server (`./formanything mcp`, `tools/list`). Never edit it by hand: change the engine, then run the sync; `./formanything agents check` fails while this file and the server differ."),
        *paragraphs(f"{len(tools)} tools: {ro} only read, {len(tools) - ro} can change something" + (f", {gated} of which {'waits' if gated == 1 else 'wait'} for the person's approval in the window." if gated else ".")),
    ]
    said = plain(hello.get("instructions"))
    if said:
        out += ["## What the server tells an agent first", "", *paragraphs(said)]
    out += ["## Contents", ""]
    for t in tools:
        first = plain(t.get("description")).split("\n")[0]
        out += wrapped(f"`{t['name']}` ({'reads only' if read_only(t) else 'can change something'}): {first}", "- ", "  ")
    out.append("")
    for t in tools:
        notes = (t.get("annotations") or {})
        out += [f"## {t['name']}", ""]
        title = t.get("title") or notes.get("title")
        if title:
            out += [f"**{cell(plain(title))}**", ""]
        out += paragraphs(plain(t.get("description")) or "No description.")
        flags = ["reads only" if read_only(t) else "can change something"]
        if notes.get("destructiveHint") is True and not read_only(t):
            flags.append("may remove or replace something")
        if notes.get("idempotentHint") is True:
            flags.append("the same call twice has the effect of one")
        if approval_gated(t):
            flags.append("waits for the person's approval in the window")
        out += [*wrapped("This tool " + ", ".join(flags) + "."), ""]
        schema = t.get("inputSchema") or {}
        props = schema.get("properties") or {}
        needed = set(schema.get("required") or [])
        if props:
            out += ["Arguments:", ""]
            for name, spec in props.items():
                spec = spec if isinstance(spec, dict) else {}
                what = plain(spec.get("description"))
                if "default" in spec:
                    what = (what + " " if what else "") + f"Default `{json.dumps(spec['default'])}`."
                out += wrapped(f"`{name}` ({kind(spec)}, {'required' if name in needed else 'optional'}): {what or 'no description.'}", "- ", "  ")
        else:
            out.append("No arguments.")
        out.append("")
    return "\n".join(out).rstrip("\n") + "\n"


def front_matter(text: str) -> dict | None:
    head = re.match(r"---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    if not head:
        return None
    fields = {}
    for key, value in re.findall(r"^(name|description):[ \t]*(.*)$", head.group(1), re.M):
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
            value = value[1:-1]
        fields[key] = value
    return fields


def gate_problems() -> list[str]:
    out = []
    if not SKILLS.is_dir():
        return ["skills/: missing (the folder apps/formanything.json names in agents.skills)"]
    names = packs()
    if not names:
        out.append("skills/: holds no pack (a folder with a SKILL.md)")
    if f"{APP}-harness" not in names:
        out.append(f"skills/: no {APP}-harness pack")
    for name in names:
        folder = SKILLS / name
        held = [p for p in folder.rglob("*") if p.is_file() and "__pycache__" not in p.parts]
        if len(held) > 200:
            out.append(f"skills/{name}: {len(held)} files, over 200")
        size = sum(p.stat().st_size for p in held)
        if size >= 30 * 1024 * 1024:
            out.append(f"skills/{name}: {size} bytes, not under 30 MB")
        for p in held:
            where = rel(p)
            if p.name.lower().endswith(ARCHIVES):
                out.append(f"{where}: an archive file")
                continue
            if p.suffix.lower() not in (".md", ".json", ".py", ".txt", ".sh", ".toml", ".yml", ".yaml", ".ts", ".js", ".css", ".html", ".svg"):
                continue
            try:
                text = p.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                out.append(f"{where}: not UTF-8 text")
                continue
            if any(d in text for d in DASHES):
                out.append(f"{where}: an em or en dash")
            if EMOJI.search(text):
                out.append(f"{where}: an emoji or pictograph")
            if p.suffix == ".md" and TAG.search(text):
                out.append(f"{where}: tag-shaped text in markdown (write [name], not angle brackets)")
            if p.name in ("SKILL.md", "SUB-SKILL.md"):
                fields = front_matter(text)
                if not fields or not fields.get("name") or not fields.get("description"):
                    out.append(f"{where}: front matter needs a name and a description")
                    continue
                if p.name == "SKILL.md" and fields["name"] != name:
                    out.append(f"{where}: name {fields['name']!r} is not the folder's name {name!r}")
                if len(fields["name"]) > 64:
                    out.append(f"{where}: name over 64 characters")
                if len(fields["description"]) > 1024:
                    out.append(f"{where}: description over 1024 characters")
                if TAG.search(fields["name"] + " " + fields["description"]):
                    out.append(f"{where}: an XML tag in the front matter")
    return out


def dock_problems() -> list[str]:
    listing = DOCK_DIR / "MANIFEST.json"
    if not listing.is_file():
        return []
    try:
        data = json.loads(listing.read_text(encoding="utf-8"))
    except ValueError:
        return ["frontend/src/dock/MANIFEST.json: not JSON"]
    wanted = data.get("files") or {}
    found = {p.relative_to(DOCK_DIR).as_posix(): p for p in DOCK_DIR.rglob("*") if p.is_file() and p.name != "MANIFEST.json"}
    out = []
    for name in sorted(set(wanted) | set(found)):
        if name not in found:
            out.append(f"frontend/src/dock/{name}: missing")
        elif name not in wanted:
            out.append(f"frontend/src/dock/{name}: not listed in MANIFEST.json")
        elif hashlib.sha256(found[name].read_bytes()).hexdigest() != wanted[name]:
            out.append(f"frontend/src/dock/{name}: differs from MANIFEST.json (the shared dock module is never edited in an app)")
    return out


def config_problems() -> list[str]:
    out = []
    try:
        servers = json.loads((ROOT / ".mcp.json").read_text(encoding="utf-8")).get("mcpServers") or {}
        if servers.get(APP, {}).get("args") != ["mcp"] or not str(servers.get(APP, {}).get("command", "")).endswith(f"/{APP}"):
            out.append(f".mcp.json: the {APP} server does not run the launcher with mcp")
    except (OSError, ValueError):
        out.append(".mcp.json: missing or not JSON")
    try:
        servers = json.loads((ROOT / ".cursor" / "mcp.json").read_text(encoding="utf-8")).get("mcpServers") or {}
        if servers.get(APP, {}).get("args") != ["mcp"] or not str(servers.get(APP, {}).get("command", "")).endswith(f"/{APP}"):
            out.append(f".cursor/mcp.json: the {APP} server does not run the launcher with mcp")
    except (OSError, ValueError):
        out.append(".cursor/mcp.json: missing or not JSON")
    codex = ROOT / ".codex" / "config.toml"
    text = codex.read_text(encoding="utf-8") if codex.is_file() else ""
    block = re.search(r"(?ms)^\[mcp_servers\." + APP + r"\]\n(.*?)(?=^\[|\Z)", text)
    if not block or f"/{APP}\\\" mcp" not in block.group(1):
        out.append(f".codex/config.toml: the {APP} server does not run the launcher with mcp")
    elif not re.search(r'(?m)^env_vars\s*=\s*\[[^\]]*"FORMANYTHING_HOME"', block.group(1)):
        out.append(f".codex/config.toml: the {APP} server does not pass FORMANYTHING_HOME (env_vars), so Codex would hide the data folder from it")
    for name, needs in (("AGENTS.md", (f"skills/{DRIVING}", ".codex/config.toml")), ("CLAUDE.md", (".mcp.json",)),
                        (".cursor/rules/formanything.mdc", ("alwaysApply: true", "AGENTS.md", f"skills/{DRIVING}", ".cursor/mcp.json"))):
        path = ROOT / name
        body = path.read_text(encoding="utf-8") if path.is_file() else None
        if body is None:
            out.append(f"{name}: missing (the instructions an agent program reads when it starts here)")
            continue
        out += [f"{name}: does not name {n}" for n in needs if n not in body]
    lent = ROOT / ".agents" / "mcp_config.json"
    if lent.is_file() and "_tab" in json.dumps(json_names(lent)):
        out.append(".agents/mcp_config.json: a dock tab's entry was left behind; close the tab in FormAnything or remove the entry")
    launcher = (ROOT / APP).read_text(encoding="utf-8") if (ROOT / APP).is_file() else ""
    twin = (ROOT / f"{APP}.bat").read_text(encoding="utf-8") if (ROOT / f"{APP}.bat").is_file() else ""
    for arm in CLIENTS:
        script = ROOT / "setup" / arm
        if not script.is_file() or not os.access(script, os.X_OK) or not (ROOT / "setup" / f"{arm}.bat").is_file():
            out.append(f"setup/{arm}: missing, not executable or without its .bat twin")
        if not re.search(r"(?m)^\s*([a-z|]*\|)?" + arm + r"(\|[a-z|]*)?\)", launcher):
            out.append(f"{APP}: the launcher does not dispatch {arm}")
        if f'"%CMD%"=="{arm}"' not in twin:
            out.append(f"{APP}.bat: the launcher does not dispatch {arm}")
    for batch in [ROOT / f"{APP}.bat", *[ROOT / "setup" / f"{a}.bat" for a in (*CLIENTS, "cli", "mcp", "agents")]]:
        text = batch.read_text(encoding="utf-8", errors="replace") if batch.is_file() else ""
        if text and "DisableDelayedExpansion" not in text:
            out.append(f"{rel(batch)}: delayed expansion is not turned off, so a ! in a message could be expanded")
        for row in text.splitlines():
            if "%REST%" in row or ("%*" in row and re.match(r"(?i)\s*@?(call|set|for|if|shift|echo)\b", row)):
                out.append(f"{rel(batch)}: '{row.strip()[:70]}' reads the person's words again instead of handing %* to Python once (setup/HASHOUT_LOG.md)")
    adapter = ADAPTER.read_text(encoding="utf-8") if ADAPTER.is_file() else ""
    offered = re.search(r"const PROGRAMS[^=]*=\s*\[([^\]]*)\]", adapter)
    for arm in CLIENTS:
        if not offered or f"'{arm}'" not in offered.group(1):
            out.append(f"frontend/src/dock-adapter.ts: the dock does not offer {arm}")
    return out


def entry_problems(tools: list[dict] | None) -> list[str]:
    path = ROOT / "apps" / f"{APP}.json"
    try:
        said = json.loads(path.read_text(encoding="utf-8")).get("agents") or {}
    except (OSError, ValueError, AttributeError):
        return [f"apps/{APP}.json: missing or not JSON"]
    out = []
    if said.get("skills") != SKILLS.name:
        out.append(f"apps/{APP}.json: agents.skills is {said.get('skills')!r}, the packs are in {SKILLS.name}/")
    if tools is not None and said.get("mcp") is not bool(tools):
        out.append(f"apps/{APP}.json: agents.mcp is {said.get('mcp')!r} but the server lists {len(tools)} tools")
    return out


def sync(check: bool) -> int:
    drift: list[str] = []
    problems: list[str] = []
    try:
        hello, tools = ask_server()
    except ServerError as err:
        print(f"agents: {err}", file=sys.stderr)
        print("agents: agents/manifest.json and the tool reference were left as they are; run ./formanything install, then ./formanything mcp to see the server's own message", file=sys.stderr)
        hello, tools = None, None
    for t in tools or []:
        if not isinstance(t, dict) or not isinstance(t.get("name"), str):
            problems.append(f"the MCP server listed a tool without a name: {str(t)[:80]}")
    if tools is not None and not problems:
        want = manifest(tools)
        problems += manifest_problems(want)
        if not MANIFEST.is_file() or MANIFEST.read_text(encoding="utf-8") != want:
            drift.append(rel(MANIFEST))
            if not check:
                write(MANIFEST, want)
        if (SKILLS / DRIVING / "SKILL.md").is_file():
            text = reference(hello, tools)
            if not REFERENCE.is_file() or REFERENCE.read_text(encoding="utf-8") != text:
                drift.append(rel(REFERENCE))
                if not check:
                    write(REFERENCE, text)
        else:
            problems.append(f"skills/{DRIVING}: missing, so the tool reference has nowhere to go")
    names = packs()
    for mirror_root in MIRRORS:
        for name in names:
            mirror = mirror_root / name
            if files(mirror) != files(SKILLS / name):
                drift.append(rel(mirror))
                if not check:
                    shutil.rmtree(mirror, ignore_errors=True)
                    shutil.copytree(SKILLS / name, mirror, ignore=shutil.ignore_patterns("__pycache__"))
        if mirror_root.is_dir():
            for stale in sorted(p for p in mirror_root.iterdir() if p.is_dir() and p.name not in names):
                drift.append(rel(stale) + " (no such pack in skills/)")
                if not check:
                    shutil.rmtree(stale, ignore_errors=True)
    problems += gate_problems() + dock_problems() + config_problems() + entry_problems(tools)
    failed = tools is None
    if check:
        if drift:
            print("agents: drifted: " + ", ".join(drift) + " (run ./formanything agents sync)")
        elif not failed:
            print("agents: in step")
    else:
        print("agents: " + ("updated " + ", ".join(drift) if drift else "already in step"))
    for line in problems:
        print("agents: " + line)
    return 1 if failed or problems or (check and drift) else 0


def hub_command() -> list[str] | None:
    found = os.environ.get("FORMMCP_BIN") or shutil.which("formmcp")
    if found and os.path.isfile(found):
        return [found, "mcp"]
    home = Path.home()
    for p in [home / c for c in HUB_PLACES] + [Path(s) for s in HUB_SYSTEM] + [ROOT.parent / "formMCP" / "formmcp", ROOT.parent / "formmcp" / "formmcp"]:
        if p.is_file() and os.access(p, os.X_OK):
            return [str(p), "mcp"]
    portal = portal_paths().program(HUB, (HUB,))
    return [str(portal), "mcp"] if portal else None


def portal_paths():
    import importlib.util

    spec = importlib.util.spec_from_file_location("formportal_paths", PORTAL_PATHS)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def own_server() -> list:
    venv = ROOT / "backend" / "venv" / "Scripts" / "python.exe"
    if os.name == "nt" and venv.is_file():
        return [str(venv), [str(ENGINE), "mcp"]]
    return [LAUNCH, ["mcp"]]


def servers() -> dict:
    out = {APP: own_server()}
    hub = hub_command()
    if hub:
        out[HUB] = [hub[0], hub[1:]]
    return out


def claude_program(home: Path) -> str | None:
    found = os.environ.get("FORMANYTHING_CLAUDE_BIN") or shutil.which("claude")
    if found and os.path.isfile(found):
        return found
    for c in CLAUDE_PLACES:
        if (home / c).is_file() and os.access(home / c, os.X_OK):
            return str(home / c)
    return None


def claude_file(home: Path) -> Path:
    return Path(os.environ["CLAUDE_CONFIG_DIR"]) / ".claude.json" if os.environ.get("CLAUDE_CONFIG_DIR") else home / ".claude.json"


def claude_user_servers(home: Path) -> dict:
    return json_names(claude_file(home))


def run(cmd: list[str], home: Path) -> subprocess.CompletedProcess:
    env = dict(os.environ, HOME=str(home))
    try:
        return subprocess.run(cmd, env=env, cwd=str(home) if home.is_dir() else None, capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired) as err:
        return subprocess.CompletedProcess(cmd, 1, "", str(err))


def backup(path: Path) -> None:
    if path.exists():
        shutil.copy2(path, path.with_name(path.name + f".bak-{time.strftime('%Y%m%d-%H%M%S')}"))


def hub_note(said: list) -> None:
    if HUB not in servers():
        said.append("formMCP is not installed here, so only the formanything server is set; install formMCP (https://github.com/nodemode-dev/formMCP) and run this again to reach every Form app's own tools")


def copy_packs(root: Path, dry: bool, said: list) -> None:
    for name in user_packs():
        to = root / name
        if to.is_dir() and files(to) == files(SKILLS / name):
            said.append(f"  skill {name} already at {to}")
            continue
        said.append(f"  skill {name} -> {to}")
        if not dry:
            shutil.rmtree(to, ignore_errors=True)
            to.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(SKILLS / name, to, ignore=shutil.ignore_patterns("__pycache__"))


def install_claude(home: Path, dry: bool, said: list) -> None:
    said.append("Claude Code:")
    claude = claude_program(home)
    held = claude_user_servers(home)
    if claude:
        for name, (cmd, args) in servers().items():
            have = held.get(name)
            if isinstance(have, dict) and have.get("command") == cmd and have.get("args") == args:
                said.append(f"  MCP server {name} already set (user scope, {claude_file(home)})")
                continue
            said.append(f"  claude mcp add --scope user {name} -- {subprocess.list2cmdline([cmd, *args])}")
            if not dry:
                if have is not None:
                    run([claude, "mcp", "remove", name, "--scope", "user"], home)
                done = run([claude, "mcp", "add", "--scope", "user", name, "--", cmd, *args], home)
                if done.returncode != 0:
                    said.append(f"  that failed: {(done.stderr or done.stdout).strip()[:200]}")
    else:
        said.append(f"  the claude command is not installed (https://claude.com/claude-code); once it is: claude mcp add --scope user {APP} -- {subprocess.list2cmdline([own_server()[0], *own_server()[1]])}")
    copy_packs(home / ".claude" / "skills", dry, said)


def install_codex(home: Path, dry: bool, said: list) -> None:
    said.append("Codex:")
    cfg = Path(os.environ.get("CODEX_HOME") or home / ".codex") / "config.toml"
    text = cfg.read_text(encoding="utf-8") if cfg.is_file() else ""
    new = text
    for name, (cmd, args) in servers().items():
        block = f"[mcp_servers.{name}]\ncommand = {json.dumps(cmd)}\nargs = [{', '.join(json.dumps(a) for a in args)}]\nstartup_timeout_sec = 90\ntool_timeout_sec = 600\n"
        found = re.search(r"(?ms)^\[mcp_servers\." + re.escape(name) + r"\]\n.*?(?=^\[|\Z)", new)
        if found and found.group(0).strip() == block.strip():
            said.append(f"  MCP server {name} already in {cfg}")
            continue
        said.append(f"  MCP server {name} -> {cfg}")
        new = new[:found.start()] + block + "\n" + new[found.end():] if found else (new.rstrip("\n") + "\n\n" if new.strip() else "") + block
    if new != text and not dry:
        backup(cfg)
        write(cfg, new)
    copy_packs(home / ".agents" / "skills", dry, said)


def install_grok(home: Path, dry: bool, said: list) -> None:
    said.append("Grok Build:")
    cfg = home / ".grok" / "config.toml"
    text = cfg.read_text(encoding="utf-8") if cfg.is_file() else ""
    new = text
    for name, (cmd, args) in servers().items():
        block = f"[mcp_servers.{name}]\ncommand = {json.dumps(cmd)}\nargs = [{', '.join(json.dumps(a) for a in args)}]\n"
        found = re.search(r"(?ms)^\[mcp_servers\." + re.escape(name) + r"\]\n.*?(?=^\[|\Z)", new)
        if found and found.group(0).strip() == block.strip():
            said.append(f"  MCP server {name} already in {cfg}")
            continue
        said.append(f"  MCP server {name} -> {cfg}")
        new = new[:found.start()] + block + "\n" + new[found.end():] if found else (new.rstrip("\n") + "\n\n" if new.strip() else "") + block
    if new != text and not dry:
        backup(cfg)
        write(cfg, new)
    copy_packs(home / ".agents" / "skills", dry, said)


def install_opencode(home: Path, dry: bool, said: list) -> None:
    said.append("OpenCode:")
    cfg = Path(os.environ.get("XDG_CONFIG_HOME") or home / ".config") / "opencode" / "opencode.json"
    try:
        data = json.loads(cfg.read_text(encoding="utf-8") or "{}") if cfg.is_file() else {}
    except (OSError, ValueError):
        data = None
    box = data.get("mcp", {}) if isinstance(data, dict) else None
    held = box.get("servers", {}) if isinstance(box, dict) else None
    if not isinstance(held, dict):
        said.append(f"  {cfg} is not an OpenCode settings file FormAnything can read; left alone")
        return
    changed = False
    for name, (cmd, args) in servers().items():
        entry = {"type": "local", "command": [cmd, *args]}
        have = held.get(name)
        if have == entry:
            said.append(f"  MCP server {name} already in {cfg}")
        elif isinstance(have, dict) and (have.get("command") or [None])[-1:] != args[-1:]:
            said.append(f"  {cfg} has a server named {name} that FormAnything did not write; left alone")
        else:
            said.append(f"  MCP server {name} -> {cfg}")
            held[name] = entry
            changed = True
    if changed and not dry:
        backup(cfg)
        data.setdefault("$schema", "https://opencode.ai/config.json")
        data.setdefault("mcp", {})["servers"] = held
        write(cfg, json.dumps(data, indent=2) + "\n")
    copy_packs(home / ".agents" / "skills", dry, said)


def json_servers(cfg: Path, dry: bool, said: list, guard: bool) -> None:
    try:
        data = json.loads(cfg.read_text(encoding="utf-8") or "{}") if cfg.is_file() else {}
    except (OSError, ValueError):
        data = None
    if not isinstance(data, dict) or not isinstance(data.get("mcpServers", {}), dict):
        said.append(f"  {cfg} is not an MCP servers file FormAnything can read; left alone")
        return
    changed = False
    for name, (cmd, args) in servers().items():
        entry = {"command": cmd, "args": args}
        have = data.get("mcpServers", {}).get(name)
        if have == entry:
            said.append(f"  MCP server {name} already in {cfg}")
        elif guard and have is not None and not (isinstance(have, dict) and have.get("args") == args and Path(str(have.get("command") or "")).name == Path(cmd).name):
            said.append(f"  {cfg} has a server named {name} that FormAnything did not write; left alone")
        else:
            said.append(f"  MCP server {name} -> {cfg}")
            data.setdefault("mcpServers", {})[name] = entry
            changed = True
    if changed and not dry:
        backup(cfg)
        part = cfg.with_name(cfg.name + f".part-{os.getpid()}")
        write(part, json.dumps(data, indent=2) + "\n")
        os.replace(part, cfg)


def install_cursor(home: Path, dry: bool, said: list) -> None:
    said.append("Cursor:")
    json_servers(home / ".cursor" / "mcp.json", dry, said, False)
    copy_packs(home / ".agents" / "skills", dry, said)


def install_antigravity(home: Path, dry: bool, said: list) -> None:
    said.append("Antigravity:")
    json_servers(home / ".gemini" / "config" / "mcp_config.json", dry, said, True)
    copy_packs(home / ".gemini" / "config" / "skills", dry, said)


def installed_packs(root: Path) -> int:
    return sum(1 for n in user_packs() if files(root / n) and files(root / n) == files(SKILLS / n))


def json_names(cfg: Path) -> dict:
    try:
        held = json.loads(cfg.read_text(encoding="utf-8") or "{}").get("mcpServers", {}) if cfg.is_file() else {}
    except (OSError, ValueError, AttributeError):
        held = {}
    return held if isinstance(held, dict) else {}


def status() -> int:
    home = Path(os.environ.get("HOME") or Path.home())
    want = servers()
    hub = hub_command()
    count = len(user_packs())
    print(f"FormAnything at {ROOT}")
    print(f"MCP server: {subprocess.list2cmdline([own_server()[0], *own_server()[1]])}")
    print(f"formMCP: {' '.join(hub) if hub else 'not installed (the family hub that reaches every installed Form app)'}")
    print(f"skill packs in skills/: {len(packs())}, of which {count} are copied to an agent program ({', '.join(user_packs()) or 'none'})")
    try:
        programs = engine_module("agent_programs")
        found = {kind: programs.located(kind) for kind in CLIENTS}
    except Exception as err:
        programs, found = None, {}
        print(f"programs: not looked for ({err})")

    def program(kind: str, arm: str) -> None:
        f = found.get(kind)
        if f is None:
            return
        if f.state == "runs":
            signed = programs.signed_in(kind, f.path)
            said = "signed in" if signed else "not signed in" if signed is False else "sign-in state not known (it has no status command)"
            print(f"  program: {f.path}, version {f.version or 'unknown'}, {said}")
        elif f.state == "broken":
            print(f"  program: {f.path}, does not start: {f.error}")
        else:
            print(f"  program: not installed; looked in {', '.join(f.looked)}; install it with: {programs.install(kind)}")
        print(f"  start it: {arm} [-- first message]; or the dock's {f.title} button, in the open project with a token of its own")

    def line(name: str, there: bool, where: Path, kind: str) -> None:
        print(f"  MCP {name}: " + (f"set in {where}" if there else f"not set in {where} (./formanything agents install {kind} sets it)"))

    def packs_line(root: Path) -> None:
        have = installed_packs(root)
        print(f"  skills in {root}: {have} of {count} current" + ("" if have == count else f" (./formanything agents install copies {', '.join(user_packs())})"))

    claude = claude_program(home)
    print("Claude Code:")
    program("claude", "./formanything claude [--in <folder or project id>]")
    if not found:
        print(f"  program: {claude or 'not installed'}")
    held = claude_user_servers(home)
    for name, (cmd, args) in want.items():
        same = isinstance(held.get(name), dict) and held[name].get("command") == cmd and held[name].get("args") == args
        line(name, same, claude_file(home), "claude")
    packs_line(home / ".claude" / "skills")
    cfg = Path(os.environ.get("CODEX_HOME") or home / ".codex") / "config.toml"
    text = cfg.read_text(encoding="utf-8") if cfg.is_file() else ""
    print("Codex:")
    program("codex", "./formanything codex [--in <folder or project id>]")
    for name in want:
        line(name, f"[mcp_servers.{name}]" in text, cfg, "codex")
    packs_line(home / ".agents" / "skills")
    cur = home / ".cursor" / "mcp.json"
    held = json_names(cur)
    print("Cursor:")
    program("cursor", "./formanything cursor [--in <folder or project id>]")
    for name in want:
        line(name, name in held, cur, "cursor")
    print(f"  skills: Cursor reads {home / '.agents' / 'skills'}, the folder counted under Codex")
    gem = home / ".gemini" / "config" / "mcp_config.json"
    held = json_names(gem)
    print("Antigravity:")
    program("antigravity", "./formanything antigravity [--in <folder or project id>]")
    for name in want:
        line(name, name in held, gem, "antigravity")
    packs_line(home / ".gemini" / "config" / "skills")
    grok = home / ".grok" / "config.toml"
    text = grok.read_text(encoding="utf-8") if grok.is_file() else ""
    print("Grok:")
    program("grok", "./formanything grok [--in <folder or project id>]")
    for name in want:
        line(name, f"[mcp_servers.{name}]" in text, grok, "grok")
    print(f"  skills: Grok reads {home / '.agents' / 'skills'}, the folder counted under Codex")
    print("In this repository, .mcp.json, .codex/config.toml and .cursor/mcp.json with .cursor/rules name the server for a program started here, whatever is set above.")
    print(f"Antigravity 1.5.18 was seen reading only {gem} before sign-in, not the folder's .agents/mcp_config.json, so for it the line above under Antigravity is the one that counts.")
    print(f"On Windows give a first message in {MESSAGE_VAR}, or in a file named by {MESSAGE_FILE_VAR}, rather than on the command line.")
    return 0


def allowed() -> int:
    try:
        doc = json.loads(MANIFEST.read_text(encoding="utf-8"))
        reads = list(doc["mcp"]["read_only"]) if doc.get("mcp") else []
    except (OSError, ValueError, KeyError, TypeError):
        print("agents: agents/manifest.json is missing or unreadable; run ./formanything agents sync", file=sys.stderr)
        return 1
    names = [f"mcp__{APP}__{n}" for n in reads]
    if hub_command():
        names += [f"mcp__{HUB}__{n}" for n in HUB_READS]
    print(" ".join(names))
    return 0


def install(rest: list[str]) -> int:
    dry = "--dry-run" in rest
    unknown = [a for a in rest if a.startswith("-") and a not in ("--user", "--dry-run")]
    if unknown:
        print(f"agents: unknown option {', '.join(unknown)} (--user or --dry-run)", file=sys.stderr)
        return 2
    which = [a for a in rest if not a.startswith("-")] or list(REGISTERS)
    bad = [w for w in which if w not in REGISTERS]
    if bad:
        print(f"agents: unknown agent program {', '.join(bad)} (claude, codex, cursor, antigravity, grok or opencode)", file=sys.stderr)
        return 2
    home, said = Path(os.environ.get("HOME") or Path.home()), []
    steps = {"claude": install_claude, "codex": install_codex, "cursor": install_cursor, "antigravity": install_antigravity, "grok": install_grok, "opencode": install_opencode}
    for w in which:
        steps[w](home, dry, said)
    hub_note(said)
    print(("Would do (dry run, nothing changed):\n" if dry else "") + "\n".join(said))
    if not dry:
        print("\nRestart the agent programs. Then ask, for example: make a new Form app called FormDemo and check it.")
    return 0


ARMS = ("claude", "codex", "cursor", "antigravity", "grok")
PASSED = ("FORMANYTHING_HOME", "FORMANYTHING_PORT")


def engine_module(name: str):
    backend = str(ROOT / "backend")
    if backend not in sys.path:
        sys.path.insert(0, backend)
    __import__(f"app.services.{name}")
    return sys.modules[f"app.services.{name}"]


def arm_folder(given: str | None) -> Path:
    if not given:
        return Path(os.environ.get("FORMANYTHING_CALLER_DIR") or os.getcwd()).resolve()
    place = Path(given).expanduser()
    if not place.is_absolute():
        place = Path(os.environ.get("FORMANYTHING_CALLER_DIR") or os.getcwd()) / place
    if place.is_dir():
        return place.resolve()
    try:
        return Path(engine_module("projects").folder(given)).resolve()
    except Exception:
        raise SystemExit(f"agents: {given} is neither a folder nor a project FormAnything lists")


QUIET_SIGNALS = tuple(getattr(signal, name) for name in ("SIGINT", "SIGHUP") if hasattr(signal, name))
MESSAGE_VAR = "FORMANYTHING_MESSAGE"
MESSAGE_FILE_VAR = "FORMANYTHING_MESSAGE_FILE"


def first_message() -> str | None:
    text = os.environ.pop(MESSAGE_VAR, None)
    name = os.environ.pop(MESSAGE_FILE_VAR, None)
    if name:
        path = Path(name).expanduser()
        try:
            with open(path, "rb") as handle:
                st = os.fstat(handle.fileno())
                if os.name != "nt" and (st.st_uid != os.getuid() or st.st_mode & 0o022 or not stat.S_ISREG(st.st_mode)):
                    raise SystemExit(f"agents: {path} can be changed by another account; a first message is read only from a file only you can write (chmod 600 it)")
                text = handle.read().decode("utf-8-sig")
        except (OSError, UnicodeDecodeError) as err:
            raise SystemExit(f"agents: the first message in {path} could not be read: {err}")
        text = text[:-2] if text.endswith("\r\n") else text[:-1] if text.endswith("\n") else text
    return text or None


def with_message(kind: str, args: list[str], message: str | None) -> list[str]:
    if message is None:
        return args
    if kind == "cursor":
        return ["agent", *args, "--", message]
    if kind == "antigravity":
        return [f"--prompt-interactive={message}", *args]
    if kind == "grok":
        print("[formanything] Grok is started without the first message; type it once Grok is ready.", file=sys.stderr)
        return args
    return [*args, "--", message]


def here_claude(args: list[str]) -> int:
    message = first_message()
    if message is not None and "--" in args:
        print(f"agents: give the first message either after -- or in {MESSAGE_VAR} or {MESSAGE_FILE_VAR}, not both", file=sys.stderr)
        return 2
    programs = engine_module("agent_programs")
    found = programs.usable("claude")
    if found.state != "runs" or not found.path:
        print(f"agents: {programs.sentence(found)}", file=sys.stderr)
        return 1
    if not MANIFEST.is_file():
        print("agents: agents/manifest.json is missing; run ./formanything agents sync first", file=sys.stderr)
        return 1
    reads = [f"mcp__{APP}__{n}" for n in json.loads(MANIFEST.read_text(encoding="utf-8"))["mcp"]["read_only"]]
    if hub_command():
        reads += [f"mcp__{HUB}__{n}" for n in HUB_READS]
    env = programs.child_env(found.path, extra={"CLAUDE_PROJECT_DIR": str(ROOT)})
    words = [found.path, "--mcp-config", str(ROOT / ".mcp.json"), *(["--allowedTools", *reads] if reads else []), *with_message("claude", args, message)]
    try:
        argv = programs.windows_argv(words, env) if os.name == "nt" else words
    except programs.Unsafe as err:
        print(f"agents: {err}. Put a first message in {MESSAGE_FILE_VAR} instead.", file=sys.stderr)
        return 1
    kept = {s: signal.signal(s, lambda _signum, _frame: None) for s in QUIET_SIGNALS}
    try:
        return subprocess.call(argv, cwd=str(ROOT), env=env)
    except OSError as err:
        print(f"agents: Claude Code did not start: {err}", file=sys.stderr)
        return 1
    finally:
        for sig, handler in kept.items():
            signal.signal(sig, handler)


def arm(rest: list[str]) -> int:
    if rest[:1] == ["claude"] and rest[1:2] != ["--in"]:
        return here_claude(rest[1:])
    return launch(rest)


def launcher(rest: list[str]) -> int:
    if rest[:1] == ["agents"]:
        return main(rest[1:])
    return arm(rest)


def launch(rest: list[str]) -> int:
    if not rest or rest[0] not in ARMS:
        print(f"agents: launch takes one of {', '.join(ARMS)}", file=sys.stderr)
        return 2
    kind, args = rest[0], rest[1:]
    given = None
    if args[:1] == ["--in"]:
        if len(args) < 2:
            print("agents: --in needs a folder or a project id", file=sys.stderr)
            return 2
        given, args = args[1], args[2:]
    message = first_message()
    if message is not None and "--" in args:
        print(f"agents: give the first message either after -- or in {MESSAGE_VAR} or {MESSAGE_FILE_VAR}, not both", file=sys.stderr)
        return 2
    if message is None and kind in ("cursor", "antigravity", "grok") and "--" in args:
        cut = args.index("--")
        args, message = args[:cut], " ".join(args[cut + 1:]) or None
    folder = arm_folder(given)
    programs = engine_module("agent_programs")
    found = programs.usable(kind)
    if found.state != "runs" or not found.path:
        print(f"agents: {programs.sentence(found)}", file=sys.stderr)
        return 1
    passed = [n for n in PASSED if os.environ.get(n)]
    extra: list[str] = []
    made: list[Path] = []
    lent = None
    command, command_args = own_server()
    entry = {"command": command, "args": command_args}
    if kind == "claude":
        if passed:
            entry["env"] = {n: os.environ[n] for n in passed}
        reads = [f"mcp__{APP}__{n}" for n in json.loads(MANIFEST.read_text(encoding="utf-8"))["mcp"]["read_only"]] if MANIFEST.is_file() else []
        skills = engine_module("claude_code").skills_plugin()
        note = (f"FormAnything, the Form family's app studio, started you in {folder}. Its tools are connected as the {APP} MCP server: "
                "read the Form App Contract with them before changing an app, and check the app with them before saying it is done."
                + (f" Its skill packs are in {skills / 'skills'}: read formanything-driving/SKILL.md before using the tools." if skills else ""))
        private = Path(tempfile.mkdtemp(prefix="formanything-claude-"))
        made.append(private)
        settings, noted = private / "mcp.json", private / "note.txt"
        for path, text in ((settings, json.dumps({"mcpServers": {APP: {"type": "stdio", **entry}}})), (noted, note)):
            with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w", encoding="utf-8") as handle:
                handle.write(text)
        extra = ["--mcp-config", str(settings), *(["--allowedTools", *reads] if reads else []),
                 *(["--plugin-dir", str(skills)] if skills else []), "--append-system-prompt-file", str(noted)]
    elif kind == "codex":
        key = f"mcp_servers.{APP}"
        extra = ["-c", f"{key}.command={json.dumps(command)}", "-c", f"{key}.args={json.dumps(command_args)}", "-c", f"{key}.env_vars={json.dumps(passed)}",
                 "-c", f"{key}.startup_timeout_sec=90", "-c", f"{key}.tool_timeout_sec=600"]
    elif passed:
        entry["env"] = {n: os.environ[n] for n in passed}
    env = programs.child_env(found.path)
    try:
        words = [found.path, *extra, *with_message(kind, args, message)]
        argv = programs.windows_argv(words, env) if os.name == "nt" else words
    except programs.Unsafe as err:
        tidy(made)
        print(f"agents: {err}. Put a first message in {MESSAGE_FILE_VAR} instead, or start {found.title} from its own folder.", file=sys.stderr)
        return 1
    if kind not in ("claude", "codex"):
        lent = programs.servers_file(kind, Path.home() if kind == "antigravity" else folder)
        try:
            programs.lend(lent, APP, entry)
        except (OSError, ValueError) as err:
            print(f"agents: {err}", file=sys.stderr)
            return 1
    print(f"[formanything] {found.title} in {folder}, with the {APP} server" + (f" lent into {lent} until it ends" if lent else " given for this run"), file=sys.stderr)
    child: list[subprocess.Popen] = []

    def forward(signum, _frame) -> None:
        if child and child[0].poll() is None:
            child[0].send_signal(signum)

    kept = {s: signal.signal(s, lambda _signum, _frame: None) for s in QUIET_SIGNALS}
    kept[signal.SIGTERM] = signal.signal(signal.SIGTERM, forward)
    try:
        child.append(subprocess.Popen(argv, cwd=str(folder), env=env))
        code = child[0].wait()
    except OSError as err:
        print(f"agents: {found.title} did not start: {err}", file=sys.stderr)
        code = 1
    finally:
        for sig, handler in kept.items():
            signal.signal(sig, handler)
        if lent:
            programs.give_back(lent, APP, entry)
        tidy(made)
    return 128 - code if code < 0 else code


def tidy(made: list[Path]) -> None:
    for folder in made:
        shutil.rmtree(folder, ignore_errors=True)


def main(argv: list[str]) -> int:
    cmd = argv[0] if argv else "help"
    rest = argv[1:]
    if cmd == "sync":
        unknown = [a for a in rest if a != "--check"]
        if unknown:
            print(f"agents: unknown option {', '.join(unknown)} (sync takes --check)", file=sys.stderr)
            return 2
        return sync("--check" in rest)
    if cmd == "check":
        return sync(True)
    if cmd == "status":
        return status()
    if cmd == "allowed":
        return allowed()
    if cmd == "install":
        return install(rest)
    if cmd == "launch":
        return launch(rest)
    if cmd == "arm":
        return arm(rest)
    if cmd == "launcher":
        return launcher(rest)
    print(__doc__.strip())
    return 0 if cmd in ("help", "-h", "--help") else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
