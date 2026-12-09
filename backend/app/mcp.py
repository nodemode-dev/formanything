import argparse
import json
import os
import sys
import threading
import time
import traceback
import urllib.parse
from typing import Any

from app import __version__, operations
from app.services import paths
from app.services.errors import OpError

PROTOCOLS = ["2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"]
PREFIX = "formanything_"
SERVER = "formanything"
CONTRACT_URI = "formanything://kit/contract"
FORWARD_WAIT = 900
PROBE_EVERY = 5.0
AGENT_HEADER = "x-formanything-agent"
TAB_HEADER = "x-formanything-tab"
TAB_ENV = "FORMANYTHING_TAB_TOKEN"
TAB_URL_ENV = "FORMANYTHING_MCP_URL"

INSTRUCTIONS = (
    "FormAnything is the Form family's app studio: it makes a new Form app from the kit's template, checks it against the Form App Contract, "
    "keeps its clean-room papers, builds it with the app's own launcher, and reads how the family's released apps do things. "
    "The loop: formanything_contract once; formanything_projects_new (or formanything_projects_open) for the app; formanything_spec_init, then "
    "formanything_spec_cite for every public source you read; write the app's code in its folder with your own tools; formanything_check until ok is true; "
    "formanything_build_start and formanything_build_status to install and build it. "
    "To learn how a real Form app does something, formanything_family lists the public apps, formanything_source_get pulls one at its released tag "
    "into FormAnything's data folder (read only, never into the project), and formanything_source_search, formanything_source_read and "
    "formanything_skills_list read it. Never copy another vendor's product; cite only public pages, documents, standards, videos or the author's own use. "
    "Tools marked read-only change nothing and never ask. A tool that runs a program, brings code from the network or writes outside FormAnything's data folder "
    "(formanything_projects_new, formanything_projects_open of a folder not yet listed, formanything_spec_init, formanything_spec_cite, a formanything_source_get "
    "that fetches, formanything_build_start) waits for the person to allow it in the FormAnything window, and is refused when no "
    "window is open or the person declines: say so and do not retry on your own. "
    "In a FormAnything dock tab the person may answer Always allow in this project; then those tools run in that tab's project without asking (formanything_trust_list says where), "
    "except formanything_projects_new, every formanything_submit_ tool and stopping a build your tab did not start, which always ask. Leave that choice to the person: never ask them to trust you."
)


def tool_name(op) -> str:
    return PREFIX + op.name


def _schema(op) -> dict:
    props: dict[str, Any] = {}
    for p in op.params:
        spec: dict[str, Any] = {"type": p.type, "description": p.help}
        if p.enum:
            spec["enum"] = list(p.enum)
        if p.default not in (None, False):
            spec["default"] = p.default
        if p.minimum is not None:
            spec["minimum"] = p.minimum
        if p.maximum is not None:
            spec["maximum"] = p.maximum
        if p.items:
            spec["items"] = p.items
        props[p.name] = spec
    out: dict[str, Any] = {"type": "object", "properties": props, "additionalProperties": False}
    required = [p.name for p in op.params if p.required]
    if required:
        out["required"] = required
    return out


def hints(*, title: str, read_only: bool, destructive: bool, idempotent: bool, open_world: bool) -> dict:
    given = {"readOnlyHint": read_only, "destructiveHint": destructive, "idempotentHint": idempotent, "openWorldHint": open_world}
    for name, value in given.items():
        if not isinstance(value, bool):
            raise TypeError(f"the tool {title!r} declares {name} as {value!r}; every hint is true or false")
    if not isinstance(title, str) or not title.strip():
        raise ValueError("every tool needs a human title")
    if read_only and destructive:
        raise ValueError(f"the tool {title!r} is declared read only and destructive; it cannot be both")
    return {"title": title, **given}


def op_hints(op) -> dict:
    idempotent = op.read_only if op.idempotent is None else op.idempotent
    return hints(title=op.title, read_only=op.read_only, destructive=op.destructive, idempotent=idempotent, open_world=op.open_world)


def takes(op) -> str:
    names = [p.name for p in op.params]
    required = [p.name for p in op.params if p.required]
    if not names:
        return f"{tool_name(op)} takes no arguments"
    return f"{tool_name(op)} takes {', '.join(names)}" + (f" (required: {', '.join(required)})" if required else "")


def tools() -> list[dict]:
    out = []
    for op in operations.table():
        if not op.mcp:
            continue
        description = op.summary + (" Needs the person's approval in the FormAnything window." if op.approval and op.asks is None else "")
        out.append({
            "name": tool_name(op),
            "title": op.title,
            "description": description,
            "inputSchema": _schema(op),
            "annotations": op_hints(op),
            "_meta": {"formanything/operation": op.name, "formanything/approval": op.approval},
        })
    return out


def resources() -> list[dict]:
    if not (paths.kit_dir() / "CONTRACT.md").is_file():
        return []
    return [{"uri": CONTRACT_URI, "name": "contract", "title": "Form App Contract", "mimeType": "text/markdown"}]


def _result(data) -> dict:
    out: dict[str, Any] = {"content": [{"type": "text", "text": json.dumps(data, indent=1, ensure_ascii=False)}]}
    if isinstance(data, dict):
        out["structuredContent"] = data
    return out


def _refusal(body: dict) -> dict:
    return {**_result(body), "isError": True}


class Forward:
    def __init__(self) -> None:
        from app.cli import Engine

        self.engine = Engine()
        self.checked = 0.0
        self.lock = threading.Lock()

    def url(self) -> str:
        if os.environ.get(TAB_ENV) and os.environ.get(TAB_URL_ENV):
            return os.environ[TAB_URL_ENV].rstrip("/").removesuffix("/mcp")
        with self.lock:
            if time.time() - self.checked > PROBE_EVERY:
                self.checked = time.time()
                self.engine.probed = False
                self.engine.url = ""
                self.engine.running()
            return self.engine.url

    def call(self, name: str, args: dict, agent: str) -> dict:
        from app.services import agent_token

        base = self.url()
        rpc = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": name, "arguments": args}}
        headers = {AGENT_HEADER: urllib.parse.quote(agent[:80])}
        tab = os.environ.get(TAB_ENV)
        token = tab or agent_token.for_client()
        if token:
            headers["Authorization"] = f"Bearer {token}"
        if tab:
            headers[TAB_HEADER] = tab
        try:
            status, payload = self.engine._http("POST", f"{base}/mcp", FORWARD_WAIT, json.dumps(rpc).encode("utf-8"), headers)
        except OSError as exc:
            return _refusal({"error": {"code": "engine_gone", "message": f"the engine at {base} stopped answering ({exc})", "field": None}})
        try:
            answer = json.loads(payload)
        except ValueError:
            answer = None
        if status >= 400 or not isinstance(answer, dict):
            err = answer.get("error") if isinstance(answer, dict) and isinstance(answer.get("error"), dict) else {"code": "engine_refused", "message": f"the engine answered {status}", "field": None}
            return _refusal({"error": err})
        if "error" in answer:
            return _refusal({"error": {"code": "engine_refused", "message": str((answer.get("error") or {}).get("message")), "field": None}})
        return answer.get("result") or _refusal({"error": {"code": "engine_refused", "message": "the engine gave no result", "field": None}})


class Server:
    def __init__(self, forward: Forward | None = None, out=None) -> None:
        self.forward = forward
        self.out = out
        self.lock = threading.Lock()
        self.agent = ""

    def write(self, message) -> None:
        with self.lock:
            self.out.write(json.dumps(message, ensure_ascii=False) + "\n")
            self.out.flush()

    def call_tool(self, params: dict, agent: str) -> dict:
        name = str(params.get("name") or "")
        op_name = name[len(PREFIX):] if name.startswith(PREFIX) else ""
        try:
            op = operations.find(op_name) if op_name else None
        except OpError:
            op = None
        if op is None or not op.mcp:
            raise LookupError(name)
        args = params.get("arguments") or {}
        if not isinstance(args, dict):
            return _refusal({"error": {"code": "bad_request", "message": f"arguments must be one JSON object; {takes(op)}", "field": None}})
        unknown = sorted(set(args) - {p.name for p in op.params})
        if unknown:
            return _refusal({"error": {"code": "bad_request", "message": f"unknown argument {', '.join(unknown)}: {takes(op)}", "field": unknown[0]}})
        if self.forward is not None and self.forward.url():
            return self.forward.call(name, args, agent)
        try:
            data = operations.call(op.name, args, agent=agent or "An agent")
        except OpError as err:
            return _refusal(err.body())
        except Exception as err:
            traceback.print_exc(file=sys.stderr)
            return _refusal({"error": {"code": "failed", "message": f"{name} failed: {type(err).__name__}: {err}", "field": None}})
        return _result(data)

    def handle(self, msg: Any, agent: str | None = None) -> dict | None:
        if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0" or not isinstance(msg.get("method"), str):
            if isinstance(msg, dict) and "id" in msg and "method" not in msg:
                return None
            return {"jsonrpc": "2.0", "id": msg.get("id") if isinstance(msg, dict) else None, "error": {"code": -32600, "message": "Invalid Request"}}
        mid = msg.get("id")
        method = msg["method"]
        params = msg.get("params") if isinstance(msg.get("params"), dict) else {}
        if mid is None:
            return None
        try:
            if method == "initialize":
                asked = str(params.get("protocolVersion") or "")
                client = params.get("clientInfo") if isinstance(params.get("clientInfo"), dict) else {}
                if isinstance(client.get("name"), str):
                    self.agent = client["name"]
                result = {
                    "protocolVersion": asked if asked in PROTOCOLS else PROTOCOLS[0],
                    "capabilities": {"tools": {"listChanged": False}, "resources": {"listChanged": False, "subscribe": False}},
                    "serverInfo": {"name": SERVER, "title": "FormAnything", "version": __version__},
                    "instructions": INSTRUCTIONS,
                }
            elif method == "ping":
                result = {}
            elif method == "tools/list":
                result = {"tools": tools()}
            elif method == "tools/call":
                try:
                    result = self.call_tool(params, agent if agent is not None else self.agent)
                except LookupError:
                    return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32602, "message": f"Unknown tool: {params.get('name')}"}}
            elif method == "resources/list":
                result = {"resources": resources()}
            elif method == "resources/templates/list":
                result = {"resourceTemplates": []}
            elif method == "resources/read":
                uri = str(params.get("uri") or "")
                source = paths.kit_dir() / "CONTRACT.md"
                if uri != CONTRACT_URI or not source.is_file():
                    return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32002, "message": f"Resource not found: {uri}"}}
                result = {"contents": [{"uri": uri, "mimeType": "text/markdown", "text": source.read_text(encoding="utf-8")}]}
            elif method == "prompts/list":
                result = {"prompts": []}
            elif method == "logging/setLevel":
                result = {}
            else:
                return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"Method not found: {method}"}}
        except Exception as exc:
            traceback.print_exc(file=sys.stderr)
            return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32603, "message": f"Internal error: {type(exc).__name__}: {exc}"}}
        return {"jsonrpc": "2.0", "id": mid, "result": result}

    def answer(self, message, agent: str | None = None):
        if isinstance(message, list):
            return [a for a in (self.handle(m, agent) for m in message) if a] or None
        return self.handle(message, agent)

    def serve(self, stdin) -> None:
        for raw in stdin:
            line = raw.strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
            except ValueError:
                self.write({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}})
                continue
            answer = self.answer(msg)
            if answer:
                self.write(answer)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog=f"{SERVER} mcp", description="The FormAnything MCP server on stdio (newline-delimited JSON-RPC 2.0). With an engine running on the same data folder every tool call goes to its /mcp, so the window sees it and can approve it; otherwise the tools run in this process.")
    parser.add_argument("--local", action="store_true", help="always run the tools in this process")
    parser.add_argument("--list-tools", action="store_true", help="print the tool list as JSON and exit")
    parser.add_argument("--allowed-tools", action="store_true", help="print the tools that only read, as an agent's allow list names them (mcp__formanything__<tool>), one per line, and exit")
    args = parser.parse_args(sys.argv[1:] if argv is None else argv)
    if args.list_tools:
        print(json.dumps(tools(), indent=2))
        return 0
    if args.allowed_tools:
        print("\n".join(f"mcp__{SERVER}__{t['name']}" for t in tools() if t["annotations"]["readOnlyHint"]))
        return 0
    sys.stdout.flush()
    out = open(sys.stdout.fileno(), "w", encoding="utf-8", closefd=False)
    sys.stdout = sys.stderr
    stdin = open(sys.stdin.fileno(), "r", encoding="utf-8", closefd=False)
    server = Server(None if args.local else Forward(), out)
    try:
        server.serve(stdin)
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
