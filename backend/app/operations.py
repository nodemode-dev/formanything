import importlib
import json
import logging
import pkgutil
import threading
import traceback
from dataclasses import dataclass, field
from typing import Any, Callable

from app.services.errors import OpError

TYPES = ("string", "integer", "boolean", "object", "array")
TEXT_MAX = 8192
log = logging.getLogger("formanything")


@dataclass
class Param:
    name: str
    type: str = "string"
    help: str = ""
    required: bool = False
    positional: bool = False
    enum: list[str] | None = None
    default: Any = None
    minimum: int | None = None
    maximum: int | None = None
    flag: str | None = None
    local_path: bool = False
    cli_default: Any = None
    items: dict | None = None
    shown_max: int | None = None


@dataclass
class Op:
    name: str
    title: str
    summary: str
    run: Callable[..., Any]
    params: list[Param] = field(default_factory=list)
    read_only: bool = True
    approval: bool = False
    open_world: bool = False
    route: tuple[str, str] | None = None
    cli: tuple[str, ...] | None = ()
    mcp: bool = True
    checks: bool = True
    resolve: Callable[..., tuple[str, dict]] | None = None
    precheck: Callable[..., Any] | None = None
    asks: Callable[..., bool] | None = None
    destructive: bool = False
    idempotent: bool | None = None
    target: Callable[..., str] | None = None
    feature: str = ""

    def words(self) -> tuple[str, ...]:
        if self.cli is None:
            return ()
        return self.cli or tuple(self.name.split("_", 1))

    def where(self, param: Param) -> str:
        if not self.route:
            return "body"
        method, path = self.route
        if "{" + param.name + "}" in path:
            return "path"
        return "query" if method in ("GET", "DELETE") else "body"


_table: dict[str, Op] = {}
_loaded = {"done": False, "errors": {}}
_lock = threading.Lock()


def register(feature: str, *ops: Op) -> None:
    for op in ops:
        if op.name in _table and _table[op.name].feature != feature:
            raise ValueError(f"the operation {op.name} is declared twice ({_table[op.name].feature} and {feature})")
        for p in op.params:
            if p.type not in TYPES:
                raise ValueError(f"{op.name}.{p.name} has the unknown type {p.type}")
        if op.read_only and (op.destructive or (op.approval and op.asks is None) or (op.route and op.route[0] == "DELETE")):
            raise ValueError(f"the operation {op.name} is marked read only but looks like a change (destructive, always asks, or a DELETE route): declare read_only=False")
        op.feature = feature
        _table[op.name] = op


def load() -> dict[str, str]:
    with _lock:
        if _loaded["done"]:
            return _loaded["errors"]
        from app import features

        errors: dict[str, str] = {}
        for module in sorted(pkgutil.iter_modules(features.__path__), key=lambda m: m.name):
            if module.name.startswith("_"):
                continue
            try:
                importlib.import_module(f"app.features.{module.name}")
            except Exception as exc:
                errors[module.name] = f"{type(exc).__name__}: {exc}"
                log.error("the feature %s failed to import\n%s", module.name, traceback.format_exc())
        _loaded["done"] = True
        _loaded["errors"] = errors
        return errors


def table() -> list[Op]:
    load()
    return list(_table.values())


def of(feature: str) -> list[Op]:
    return [op for op in table() if op.feature == feature]


def find(name: str) -> Op:
    load()
    op = _table.get(name)
    if op is None:
        raise OpError("not_found", f"there is no operation {name}", "name")
    return op


def _range(p: Param) -> str:
    if p.minimum is not None and p.maximum is not None:
        return f"{p.name} is a whole number from {p.minimum} to {p.maximum}: give one in that range"
    if p.minimum is not None:
        return f"{p.name} is a whole number of at least {p.minimum}: give one that large or larger"
    return f"{p.name} is a whole number: give it in digits"


def _value(p: Param, value, text: bool):
    if p.type == "integer":
        if text and isinstance(value, str):
            if not value.isdigit():
                raise OpError("bad_request", _range(p), p.name)
            value = int(value)
        if not isinstance(value, int) or isinstance(value, bool):
            raise OpError("bad_request", _range(p), p.name)
        if (p.minimum is not None and value < p.minimum) or (p.maximum is not None and value > p.maximum):
            raise OpError("bad_request", _range(p), p.name)
        return value
    if p.type == "boolean":
        if text and isinstance(value, str):
            lowered = value.lower()
            if lowered not in ("true", "false", "1", "0"):
                raise OpError("bad_request", f"{p.name} is true or false", p.name)
            return lowered in ("true", "1")
        if not isinstance(value, bool):
            raise OpError("bad_request", f"{p.name} is true or false", p.name)
        return value
    if p.type == "object":
        if not isinstance(value, dict):
            raise OpError("bad_request", f"{p.name} is a JSON object", p.name)
        return value
    if p.type == "array":
        if isinstance(value, str) and len(value) <= TEXT_MAX:
            try:
                value = json.loads(value)
            except ValueError:
                pass
        if not isinstance(value, list):
            raise OpError("bad_request", f"{p.name} is a JSON list, such as [{{\"title\": \"...\"}}]", p.name)
        return value
    if not isinstance(value, str):
        raise OpError("bad_request", f"{p.name} is text", p.name)
    if len(value) > TEXT_MAX or "\x00" in value:
        raise OpError("bad_request", f"{p.name} is text of at most {TEXT_MAX} characters, without NUL", p.name)
    if p.enum and value not in p.enum:
        raise OpError("bad_request", f"{p.name} is one of {', '.join(p.enum)}: give one of these, written as here", p.name)
    return value


def arguments(op: Op, raw: dict, text: bool = False) -> dict:
    if not isinstance(raw, dict):
        raise OpError("bad_request", "the arguments must be one JSON object")
    out: dict = {}
    for p in op.params:
        value = raw.get(p.name)
        if value is None or (text and value == ""):
            if p.required and op.checks:
                raise OpError("bad_request", f"{p.name} is required", p.name)
            continue
        out[p.name] = _value(p, value, text) if op.checks else value
    return out


def call(name: str, raw: dict, agent: str | None = None, text: bool = False) -> Any:
    op = find(name)
    args = arguments(op, raw, text)
    if agent is not None and getattr(op, "person_only", None):
        raise OpError("declined", op.person_only)
    if agent is not None and op.approval:
        from app.services import consent

        if op.precheck is not None:
            op.precheck(**args)
        if op.asks is None or op.asks(**args):
            consent.ask(op, args, agent)
        data = op.run(**args)
        consent.ran(op, args, data)
        return data
    return op.run(**args)
