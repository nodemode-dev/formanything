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
INPROCESS = "formanything.inprocess"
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


async def _asgi_call(app, method: str, path: str, query: str, body: bytes):
    import anyio

    done = anyio.Event()
    state = {"sent": False, "status": 0, "chunks": []}

    async def receive():
        if not state["sent"]:
            state["sent"] = True
            return {"type": "http.request", "body": body, "more_body": False}
        await done.wait()
        return {"type": "http.disconnect"}

    async def send(message):
        if message["type"] == "http.response.start":
            state["status"] = message["status"]
        elif message["type"] == "http.response.body":
            state["chunks"].append(message.get("body", b""))
            if not message.get("more_body"):
                done.set()

    headers = [(b"host", f"127.0.0.1:{DEFAULT_PORT}".encode()), (b"user-agent", f"{APP}-cli/{__version__}".encode())]
    if body:
        headers += [(b"content-type", b"application/json"), (b"content-length", str(len(body)).encode())]
    scope = {
        "type": "http",
        "asgi": {"version": "3.0", "spec_version": "2.3"},
        "http_version": "1.1",
        "method": method,
        "scheme": "http",
        "path": urllib.parse.unquote(path),
        "raw_path": path.encode(),
        "query_string": query.encode(),
        "root_path": "",
        "headers": headers,
        "client": ("127.0.0.1", 0),
        "server": ("127.0.0.1", int(DEFAULT_PORT)),
        "state": {},
        INPROCESS: True,
    }
    try:
        await app(scope, receive, send)
    finally:
        done.set()
    return state["status"], b"".join(state["chunks"])


class Engine:
    def __init__(self, local: bool = False) -> None:
        self.local = local
        self.url = ""
        self.app = None
        self.probed = False
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def _http(self, method: str, url: str, timeout: float) -> tuple[int, bytes]:
        req = urllib.request.Request(url, method=method, headers={"Accept": "application/json", "User-Agent": f"{APP}-cli/{__version__}"})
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

    def _inside(self, method: str, path: str, query: str, body: bytes) -> tuple[int, bytes]:
        import anyio

        if self.app is None:
            from app.main import app as engine_app

            self.app = engine_app
        return anyio.run(_asgi_call, self.app, method, path, query, body)

    def call(self, method: str, path: str, body: dict | None = None, query: dict | None = None) -> dict:
        qs = urllib.parse.urlencode({k: v for k, v in (query or {}).items() if v is not None})
        data = json.dumps(body).encode("utf-8") if body is not None else b""
        if method == "GET" and self.running():
            try:
                status, payload = self._http(method, f"{self.url}{path}{'?' + qs if qs else ''}", CALL_WAIT)
            except OSError as exc:
                raise CliError("engine_gone", f"the engine at {self.url} stopped answering ({exc})", exit_code=3) from exc
        else:
            status, payload = self._inside(method, path, qs, data)
            if method != "GET" and status < 400 and self.running():
                self.nudge()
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


def q(text: str) -> str:
    return urllib.parse.quote(str(text), safe="")


def projects_list(eng: Engine, args) -> dict:
    return eng.call("GET", "/api/projects", query={"limit": args.limit})


def projects_new(eng: Engine, args) -> dict:
    body = {"name": args.name, "id": args.id, "folder": absolute(args.folder) if args.folder else str(caller_dir())}
    for key in ("identifier", "kind", "summary", "licence", "window_port", "engine_port"):
        value = getattr(args, key)
        if value is not None:
            body[key] = value
    return eng.call("POST", "/api/projects/new", body)


def projects_open(eng: Engine, args) -> dict:
    return eng.call("POST", "/api/projects/open", {"path": absolute(args.path)})


def projects_forget(eng: Engine, args) -> dict:
    return eng.call("DELETE", f"/api/projects/{q(args.id)}")


def projects_show(eng: Engine, args) -> dict:
    return eng.call("GET", f"/api/projects/{q(args.id)}")


def projects_tree(eng: Engine, args) -> dict:
    return eng.call("GET", f"/api/projects/{q(args.id)}/tree")


def projects_file(eng: Engine, args) -> dict:
    return eng.call("GET", f"/api/projects/{q(args.id)}/file", query={"path": args.path})


def check(eng: Engine, args) -> dict:
    target = args.target
    listed = {p.get("id"): p for p in eng.call("GET", "/api/projects").get("projects") or []}
    if target in listed:
        return eng.call("POST", f"/api/projects/{q(target)}/check")
    folder = Path(absolute(target))
    if not folder.is_dir():
        raise CliError("not_found", f"{target} is neither a listed project's id nor a folder", "target")
    from app.services import projects
    from app.services.errors import OpError

    try:
        return projects.check_folder(folder.resolve())
    except OpError as err:
        raise CliError(err.code, err.message, err.field) from err


def _parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--local", action="store_true", default=argparse.SUPPRESS, help="run every call in this process, even when an engine is running")
    parser = argparse.ArgumentParser(prog=f"{APP} cli", description="The FormAnything command line. Every answer is JSON on standard output.", parents=[common])
    parser.add_argument("--version", action="version", version=f"{APP} {__version__}")
    subs = parser.add_subparsers(dest="command", metavar="command")
    proj = subs.add_parser("projects", help="list, make, open and forget projects; read their files", parents=[common])
    psubs = proj.add_subparsers(dest="action", metavar="action")
    listed = psubs.add_parser("list", help="the projects, newest opened first", parents=[common])
    listed.add_argument("--limit", type=int, help="only the newest N (the recent projects)")
    listed.set_defaults(fn=projects_list)
    new = psubs.add_parser("new", help="make a new app from the kit's template", parents=[common])
    new.add_argument("name", help="the app's display name, such as \"Demo App\"")
    new.add_argument("--id", required=True, help="the app's id, lower case, such as formdemo")
    new.add_argument("--folder", help="the folder to make <folder>/<id> in (default: the current folder)")
    new.add_argument("--identifier", help="reverse-domain identifier (default: the kit's)")
    new.add_argument("--kind", help="the catalogue kind")
    new.add_argument("--summary", help="one sentence on what the app does")
    new.add_argument("--licence", help="SPDX licence (default Apache-2.0)")
    new.add_argument("--window-port", dest="window_port", type=int, help="the window's development port")
    new.add_argument("--engine-port", dest="engine_port", type=int, help="the engine's port")
    new.set_defaults(fn=projects_new)
    opened = psubs.add_parser("open", help="add an existing app folder to the list", parents=[common])
    opened.add_argument("path", help="the app's folder")
    opened.set_defaults(fn=projects_open)
    forget = psubs.add_parser("forget", help="remove a project from the list; no file is deleted", parents=[common])
    forget.add_argument("id", help="the project's id")
    forget.set_defaults(fn=projects_forget)
    show = psubs.add_parser("show", help="one project's row", parents=[common])
    show.add_argument("id", help="the project's id")
    show.set_defaults(fn=projects_show)
    tree = psubs.add_parser("tree", help="a project's files, without installs and build output", parents=[common])
    tree.add_argument("id", help="the project's id")
    tree.set_defaults(fn=projects_tree)
    read = psubs.add_parser("file", help="one text file inside a project, read only", parents=[common])
    read.add_argument("id", help="the project's id")
    read.add_argument("path", help="the file's path inside the project, such as README.md")
    read.set_defaults(fn=projects_file)
    checked = subs.add_parser("check", help="check a project against the Form App Contract", parents=[common])
    checked.add_argument("target", help="a listed project's id, or an app folder")
    checked.set_defaults(fn=check)
    return parser


def _print(data) -> None:
    try:
        print(json.dumps(data, indent=2, ensure_ascii=False))
    except BrokenPipeError:
        sys.stderr.close()


def main(argv: list[str] | None = None) -> int:
    parser = _parser()
    args = parser.parse_args(sys.argv[1:] if argv is None else argv)
    if not getattr(args, "fn", None):
        parser.print_help(sys.stderr)
        return 2
    eng = Engine(local=getattr(args, "local", False))
    try:
        data = args.fn(eng, args)
    except CliError as err:
        _print(err.body)
        return err.exit_code
    _print(data)
    if args.fn is check and data.get("ok") is False:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
