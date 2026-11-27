#!/usr/bin/env python3
"""Drive FormAnything's MCP server over stdio and check the answers an agent depends on.

usage: python3 mcp_check.py [--root DIR] [--tool NAME --args JSON ...] [--local]

Starts `./formanything mcp`, then: initialize, tools/list (every name starts formanything_, every tool has its
read-only mark), formanything_projects_list, a refused call (an unknown project must come back with isError and an
error code), and an unknown tool (must be a protocol error). Each --tool adds one call whose answer is printed.
Exit 0 when every check held, 1 when one did not, 2 when the checkout is not found.
Use your own FORMANYTHING_HOME and FORMANYTHING_PORT on a shared machine.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

WAIT = 120


def find_root(given: str | None) -> Path | None:
    start = Path(given).resolve() if given else Path.cwd()
    try:
        top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=start, capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        top = str(start)
    root = Path(top)
    return root if (root / "formanything").is_file() else None


class Client:
    def __init__(self, cmd: list[str], cwd: Path) -> None:
        self.proc = subprocess.Popen(cmd, cwd=cwd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        self.next = 0

    def send(self, message: dict) -> None:
        self.proc.stdin.write(json.dumps(message) + "\n")
        self.proc.stdin.flush()

    def call(self, method: str, params: dict | None = None) -> dict:
        self.next += 1
        message = {"jsonrpc": "2.0", "id": self.next, "method": method}
        if params is not None:
            message["params"] = params
        self.send(message)
        while True:
            line = self.proc.stdout.readline()
            if not line:
                raise RuntimeError("the server closed its output")
            answer = json.loads(line)
            if answer.get("id") == self.next:
                return answer

    def close(self) -> None:
        self.proc.stdin.close()
        try:
            self.proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            self.proc.kill()


def text_of(result: dict) -> str:
    parts = result.get("content") or []
    return parts[0].get("text", "") if parts else ""


def main() -> int:
    parser = argparse.ArgumentParser(description="Check FormAnything's MCP server over stdio.")
    parser.add_argument("--root", help="the FormAnything checkout (default: the git top folder of the current folder)")
    parser.add_argument("--local", action="store_true", help="start the server with --local, so every call runs in its own process")
    parser.add_argument("--tool", action="append", default=[], help="one more tool to call; pair each with --args")
    parser.add_argument("--args", action="append", default=[], help="the JSON arguments of the matching --tool")
    args = parser.parse_args()
    root = find_root(args.root)
    if root is None:
        print("not a FormAnything checkout: no ./formanything at the git top folder", file=sys.stderr)
        return 2
    if len(args.args) not in (0, len(args.tool)):
        print("give one --args for each --tool, or none", file=sys.stderr)
        return 2
    cmd = ["bash", "formanything", "mcp"] + (["--local"] if args.local else [])
    client = Client(cmd, root)
    failed = []

    def check(ok: bool, label: str, detail: str = "") -> None:
        print(f"{'pass' if ok else 'FAIL'}  {label}{'  ' + detail if detail else ''}")
        if not ok:
            failed.append(label)

    try:
        hello = client.call("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "mcp-check", "version": "1"}})
        info = hello.get("result", {})
        check(bool(info.get("protocolVersion")), "initialize", f"{info.get('serverInfo', {}).get('name')} {info.get('serverInfo', {}).get('version')}, protocol {info.get('protocolVersion')}")
        client.send({"jsonrpc": "2.0", "method": "notifications/initialized"})
        tools = client.call("tools/list").get("result", {}).get("tools", [])
        names = [t.get("name", "") for t in tools]
        unmarked = [t.get("name") for t in tools if "readOnlyHint" not in (t.get("annotations") or {})]
        gated = [t.get("name") for t in tools if (t.get("_meta") or {}).get("formanything/approval")]
        check(bool(tools) and all(n.startswith("formanything_") for n in names), "tools/list", f"{len(tools)} tools, approval-gated: {', '.join(gated) or 'none'}")
        check(not unmarked, "every tool has readOnlyHint", ", ".join(unmarked))
        listed = client.call("tools/call", {"name": "formanything_projects_list", "arguments": {"limit": 1}}).get("result", {})
        check(not listed.get("isError") and "projects" in text_of(listed), "formanything_projects_list answers")
        refused = client.call("tools/call", {"name": "formanything_projects_show", "arguments": {"id": "nosuchproject"}}).get("result", {})
        try:
            code = json.loads(text_of(refused)).get("error", {}).get("code")
        except ValueError:
            code = None
        check(bool(refused.get("isError")) and code == "not_found", "an unknown project is refused with isError", f"code {code}")
        unknown = client.call("tools/call", {"name": "formanything_no_such_tool", "arguments": {}})
        check("error" in unknown, "an unknown tool is a protocol error", str(unknown.get("error", {}).get("code")))
        for i, name in enumerate(args.tool):
            arguments = json.loads(args.args[i]) if args.args else {}
            answer = client.call("tools/call", {"name": name, "arguments": arguments}).get("result", {})
            print(f"call  {name}  isError={bool(answer.get('isError'))}")
            print("      " + text_of(answer)[:600].replace("\n", "\n      "))
    except (RuntimeError, ValueError, OSError) as exc:
        check(False, "the server answered", str(exc))
    finally:
        client.close()
    print(f"{len(failed)} failed · {root}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
