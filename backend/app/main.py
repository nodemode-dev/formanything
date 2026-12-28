import asyncio
import importlib
import logging
import pkgutil
import traceback
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, Response

from app import __version__, routers
from app.services import paths
from app.services.bus import bus
from app.services.origin import ORIGINS, OriginGuard, window_policy
from app.services.window_key import WindowKeyGuard

log = logging.getLogger("formanything")
CORE = ("health", "window", "settings", "live")


def keep_keys() -> None:
    from app.services import form_secrets, provider_keys

    try:
        provider_keys.start()
    except form_secrets.SecretsError as exc:
        log.error("the provider keys cannot be reached: %s", exc)


@asynccontextmanager
async def lifespan(app: FastAPI):
    bus.attach(asyncio.get_running_loop())
    keep_keys()
    if paths.android():
        from app.services import outbox

        outbox.clear()
    bus.emit("engine.started", {"version": __version__})
    yield
    from app.services import runtime, terminal

    await asyncio.to_thread(runtime.stop_work)
    terminal.close_all()


app = FastAPI(title="FormAnything engine", version=__version__, lifespan=lifespan)
app.add_middleware(WindowKeyGuard)
app.add_middleware(OriginGuard)
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(ORIGINS),
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(ValueError)
async def value_error(_request: Request, exc: ValueError):
    return JSONResponse({"detail": str(exc)}, status_code=400)


def include_routers(target: FastAPI) -> None:
    names = [m.name for m in pkgutil.iter_modules(routers.__path__) if not m.name.startswith("_")]
    ordered = [n for n in CORE if n in names] + sorted(n for n in names if n not in CORE)
    loaded: list[str] = []
    errors: dict[str, str] = {}
    for name in ordered:
        try:
            module = importlib.import_module(f"app.routers.{name}")
        except Exception as exc:
            errors[name] = f"{type(exc).__name__}: {exc}"
            log.error("router %s failed to import\n%s", name, traceback.format_exc())
            continue
        router = getattr(module, "router", None)
        if router is None:
            continue
        target.include_router(router)
        loaded.append(name)
    target.state.routers = loaded
    target.state.router_errors = errors


include_routers(app)

DIST = paths.frontend_dist()

if DIST is not None:
    dist_root = DIST.resolve()
    page_headers = {"Cache-Control": "no-cache", "Content-Security-Policy": window_policy(dist_root)}

    @app.get("/{rel:path}", include_in_schema=False)
    def frontend(rel: str, request: Request):
        if rel == "api" or rel.startswith("api/"):
            return JSONResponse({"detail": "Not Found"}, status_code=404)
        target = (dist_root / rel).resolve() if rel else dist_root / "index.html"
        if rel and (dist_root in target.parents) and target.is_file():
            headers = {"Cache-Control": "public, max-age=31536000, immutable"} if rel.startswith("assets/") else page_headers if target.suffix == ".html" else {"Cache-Control": "no-cache"}
            sent = FileResponse(target, headers=headers, stat_result=target.stat())
            if target.suffix != ".html" and request.headers.get("if-none-match") == sent.headers.get("etag"):
                return Response(status_code=304, headers={**headers, "ETag": sent.headers["etag"]})
            return sent
        index = dist_root / "index.html"
        if index.is_file():
            return FileResponse(index, headers=page_headers)
        return Response(status_code=404)
