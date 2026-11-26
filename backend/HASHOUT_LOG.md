# HASHOUT_LOG · backend · FormAnything

Living log for the engine (Python, FastAPI). Source files stay comment-free; what they would have said lives here, newest entry first.

Current build version: v0.1.0

---

## The engine package · 0.1.0 (app/__init__.py, app/routers/__init__.py, app/services/__init__.py)

`app` is the engine package and `app.__version__` is its one version site, read by health, the live hello, `--version` and `--selfcheck`. `app.routers` holds one module per feature, each exposing `router`; `app.services` holds the state and work those routers call. Both package files are empty on purpose, so adding a feature never edits them.

---

## Pinned requirements · 0.1.0 (requirements.txt)

The engine imports only FastAPI and uvicorn at 0.1.0, so `requirements.txt` holds only those two, at the versions form.ext 0.11.0 and FormSubstrate 0.25.4 pin (`fastapi==0.141.1`, `uvicorn[standard]==0.53.0`), written FormCAD's way with the purpose and the licence after each pin. `uvicorn[standard]` brings the websocket support the live stream needs. `httpx`, `ptyprocess`, `pywinpty` and `keyring` come in with the Phase 3 and Phase 4 modules that import them, each with its row in `NOTICE.md` at that time.
