# HASHOUT_LOG · backend · FormAnything

Living log for the engine (Python, FastAPI). Source files stay comment-free; what they would have said lives here, newest entry first.

Current build version: v0.1.0

---

## Pinned requirements · 0.1.0 (requirements.txt)

The engine imports only FastAPI and uvicorn at 0.1.0, so `requirements.txt` holds only those two, at the versions form.ext 0.11.0 and FormSubstrate 0.25.4 pin (`fastapi==0.141.1`, `uvicorn[standard]==0.53.0`), written FormCAD's way with the purpose and the licence after each pin. `uvicorn[standard]` brings the websocket support the live stream needs. `httpx`, `ptyprocess`, `pywinpty` and `keyring` come in with the Phase 3 and Phase 4 modules that import them, each with its row in `NOTICE.md` at that time.
