# HASHOUT_LOG · engine (backend/)

Living record of decisions and removed context for the engine, newest first. Read before editing.

## The engine package and its pins · 0.2.0 (app/__init__.py, requirements.txt)

The engine is FormCAD's skeleton with everything about drawings taken out. `app/__init__.py` holds the one Python version site, `0.1.0`, the template's own version; an app made from the template starts there. `requirements.txt` keeps FormCAD's four lines that a starter needs, with FormCAD's exact versions and its licence notes: FastAPI and uvicorn for the engine, ptyprocess and pywinpty for the dock's terminals. Everything else FormCAD pins (geometry, keyring, httpx) serves drawings or downloads and is left out; an author adds a line, with its licence note, when a feature needs it.
