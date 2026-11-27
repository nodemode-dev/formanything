import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from app import __version__
from app.services import paths

APP = "formanything"
DEFAULT_PORT = "8269"
PORT_ENV = "FORMANYTHING_PORT"
CALLER_ENV = "FORMANYTHING_CALLER_DIR"
AGENT = "the formanything command line"
ASKS = "The command line counts as an agent: when this command needs the person's approval it waits for them in the FormAnything window, and with no engine running or no window open it is refused."
PROBE_WAIT = 1.5
CALL_WAIT = 600


class CliError(Exception):
    def __init__(self, code: str, message: str, field: str | None = None, exit_code: int = 1) -> None:
        super().__init__(message)
        self.body = {"error": {"code": code, "message": message, "field": field}}
        self.exit_code = exit_code


def caller_dir() -> Path:
    return Path(os.environ.get(CALLER_ENV) or os.getcwd())


def absolute(raw: str) -> str:
    path = Path(raw).expanduser()
    return str(path if path.is_absolute() else (caller_dir() / path).absolute())


def _quoted(text) -> str:
    return urllib.parse.quote(str(text), safe="")


class Engine:
    def __init__(self, local: bool = False) -> None:
        self.local = local
        self.url = ""
        self.probed = False
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def _http(self, method: str, url: str, timeout: float, data: bytes | None = None, headers: dict | None = None) -> tuple[int, bytes]:
        sent = {"Accept": "application/json", "User-Agent": f"{APP}-cli/{__version__}", **(headers or {})}
        if data is not None:
            sent["Content-Type"] = "application/json"
        req = urllib.request.Request(url, data=data, method=method, headers=sent)
        try:
            with self.opener.open(req, timeout=timeout) as res:
                return res.status, res.read()
        except urllib.error.HTTPError as err:
            return err.code, err.read()

    def _candidates(self) -> list[str]:
        out = []
        try:
            info = json.loads((paths.home() / "engine.port").read_text(encoding="utf-8"))
            out.append(f"http://127.0.0.1:{int(info['port'])}")
        except (OSError, ValueError, KeyError, TypeError):
            pass
        port = os.environ.get(PORT_ENV) or DEFAULT_PORT
        if port != "0":
            out.append(f"http://127.0.0.1:{port}")
        return list(dict.fromkeys(out))

    def _same_home(self, info: dict) -> bool:
        try:
            return Path(str(info.get("home", ""))).resolve() == paths.home().resolve()
        except OSError:
            return False

    def running(self) -> str:
        if self.local or self.probed:
            return self.url
        self.probed = True
        for base in self._candidates():
            try:
                status, payload = self._http("GET", f"{base}/api/health", PROBE_WAIT)
                info = json.loads(payload) if status == 200 else None
            except (OSError, ValueError):
                continue
            if isinstance(info, dict) and info.get("app") == APP and self._same_home(info):
                self.url = base
                break
        return self.url

    def nudge(self) -> None:
        try:
            self._http("GET", f"{self.url}/api/projects", PROBE_WAIT)
        except OSError:
            pass

    def answer(self, status: int, payload: bytes) -> dict:
        try:
            answer = json.loads(payload) if payload else {}
        except ValueError as exc:
            raise CliError("engine_failed", f"the engine answered {status} with something that is not JSON", exit_code=3) from exc
        if status >= 400:
            if isinstance(answer, dict) and isinstance(answer.get("error"), dict):
                err = answer["error"]
                raise CliError(str(err.get("code")), str(err.get("message")), err.get("field"))
            detail = answer.get("detail") if isinstance(answer, dict) else None
            raise CliError("engine_refused", str(detail or f"the engine answered {status}"), exit_code=3 if status >= 500 else 1)
        return answer

    def route(self, op, args: dict) -> dict:
        path = op.route[1]
        query = {}
        for p in op.params:
            if p.name not in args:
                continue
            if op.where(p) == "path":
                path = path.replace("{" + p.name + "}", _quoted(args[p.name]))
            else:
                value = args[p.name]
                query[p.name] = str(value).lower() if isinstance(value, bool) else value
        qs = urllib.parse.urlencode(query)
        try:
            status, payload = self._http("GET", f"{self.url}{path}{'?' + qs if qs else ''}", CALL_WAIT)
        except OSError as exc:
            raise CliError("engine_gone", f"the engine at {self.url} stopped answering ({exc})", exit_code=3) from exc
        return self.answer(status, payload)

    def inside(self, name: str, args: dict) -> dict:
        from app import operations
        from app.services.errors import OpError

        try:
            return operations.call(name, args, agent=AGENT)
        except OpError as err:
            raise CliError(err.code, err.message, err.field) from err

    def tool(self, name: str, args: dict) -> dict:
        from app.services import agent_token

        rpc = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": f"{APP}_{name}", "arguments": args}}
        headers = {"X-Formanything-Agent": urllib.parse.quote(AGENT)}
        token = agent_token.for_client()
        if token:
            headers["Authorization"] = f"Bearer {token}"
        try:
            status, payload = self._http("POST", f"{self.url}/mcp", CALL_WAIT, json.dumps(rpc).encode("utf-8"), headers)
        except OSError as exc:
            raise CliError("engine_gone", f"the engine at {self.url} stopped answering ({exc})", exit_code=3) from exc
        if status >= 400:
            return self.answer(status, payload)
        try:
            answer = json.loads(payload)
        except ValueError as exc:
            raise CliError("engine_failed", f"the engine's /mcp answered {status} with something that is not JSON", exit_code=3) from exc
        if not isinstance(answer, dict) or "error" in answer:
            message = (answer.get("error") or {}).get("message") if isinstance(answer, dict) else None
            raise CliError("engine_refused", str(message or "the engine refused the call"))
        result = answer.get("result") or {}
        data = result.get("structuredContent")
        if data is None:
            text = "".join(c.get("text", "") for c in result.get("content") or [] if isinstance(c, dict))
            try:
                data = json.loads(text)
            except ValueError:
                data = {"text": text}
        if result.get("isError"):
            err = data.get("error") if isinstance(data, dict) and isinstance(data.get("error"), dict) else {}
            raise CliError(str(err.get("code") or "engine_refused"), str(err.get("message") or "the engine refused the call"), err.get("field"))
        return data

    def run(self, op, args: dict) -> dict:
        if self.running():
            if op.read_only and op.route and op.route[0] == "GET":
                return self.route(op, args)
            if op.mcp:
                return self.tool(op.name, args)
        data = self.inside(op.name, args)
        if not op.read_only and self.running():
            self.nudge()
        return data


def _argument(sp: argparse.ArgumentParser, p) -> None:
    default = p.cli_default if p.cli_default is not None else p.default
    if p.type == "boolean":
        sp.add_argument(p.flag or f"--{p.name.replace('_', '-')}", dest=p.name, action=argparse.BooleanOptionalAction, default=None, help=p.help)
        return
    kind = int if p.type == "integer" else json.loads if p.type == "object" else str
    needed = p.required and p.cli_default is None
    if p.positional:
        sp.add_argument(p.name, nargs=None if needed else "?", default=default, type=kind, choices=p.enum, help=p.help)
    else:
        sp.add_argument(p.flag or f"--{p.name.replace('_', '-')}", dest=p.name, default=default, type=kind, choices=p.enum, required=needed, help=p.help)


def _parser() -> argparse.ArgumentParser:
    from app import operations

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--local", action="store_true", default=argparse.SUPPRESS, help="run every call in this process, even when an engine is running")
    parser = argparse.ArgumentParser(prog=f"{APP} cli", description="The FormAnything command line, made from the engine's operations table. Every answer is JSON on standard output.", parents=[common])
    parser.add_argument("--version", action="version", version=f"{APP} {__version__}")
    subs = parser.add_subparsers(dest="command", metavar="command")
    groups: dict[str, argparse._SubParsersAction] = {}
    actions: dict[str, list[str]] = {}
    for op in operations.table():
        if len(op.words()) == 2:
            actions.setdefault(op.words()[0], []).append(op.words()[1])
    for op in operations.table():
        words = op.words()
        if not words:
            continue
        about = op.summary + (f" {ASKS}" if op.approval else "")
        if len(words) == 1:
            sp = subs.add_parser(words[0], help=op.title, description=about, parents=[common])
        else:
            if words[0] not in groups:
                listed = ", ".join(actions[words[0]])
                group = subs.add_parser(words[0], help=listed, description=f"{APP} cli {words[0]} <action>: {listed}", parents=[common])
                groups[words[0]] = group.add_subparsers(dest="action", metavar="action")
            sp = groups[words[0]].add_parser(words[1], help=op.title, description=about, parents=[common])
        sp.set_defaults(op=op.name)
        for p in op.params:
            _argument(sp, p)
    return parser


def _print(data) -> None:
    try:
        print(json.dumps(data, indent=2, ensure_ascii=False))
    except BrokenPipeError:
        sys.stderr.close()


def main(argv: list[str] | None = None) -> int:
    from app import operations

    parser = _parser()
    args = parser.parse_args(sys.argv[1:] if argv is None else argv)
    name = getattr(args, "op", None)
    if not name:
        parser.print_help(sys.stderr)
        return 2
    eng = Engine(local=getattr(args, "local", False))
    op = operations.find(name)
    values = {p.name: getattr(args, p.name) for p in op.params if getattr(args, p.name, None) is not None}
    try:
        if op.resolve is not None:
            rows = eng.run(operations.find("projects_list"), {}).get("projects") or []
            name, values = op.resolve({str(r.get("id")) for r in rows}, values)
            op = operations.find(name)
        for p in op.params:
            if p.local_path and isinstance(values.get(p.name), str):
                values[p.name] = absolute(values[p.name])
        data = eng.run(op, values)
    except CliError as err:
        _print(err.body)
        return err.exit_code
    _print(data)
    return 1 if isinstance(data, dict) and data.get("ok") is False else 0


if __name__ == "__main__":
    sys.exit(main())
