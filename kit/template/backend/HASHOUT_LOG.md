# HASHOUT_LOG · engine (backend/)

Living record of decisions and removed context for the engine, newest first. Read before editing.

## Configuration: the names, the ports and the data folder · 0.2.0 (app/core/config.py)

FormCAD's `config.py` with its names replaced and its project, output and autosave folders dropped. Every spelling the rename tool substitutes appears here in its plain form: `formstarter`, `FormStarter`, `FORMSTARTER_`, 6280 for the window and 8280 for the engine, so a new app gets its own names by text substitution alone. The preview port is written `FRONTEND_PORT + 1` as FormCAD writes it. The data folder is `FORMSTARTER_DATA_DIR`, else `FormStarterData` beside a portable build, else the system's application data folder named after the app. The allowed origins are the window and preview on both loopback names, the engine itself and the two Tauri origins.

## The engine package and its pins · 0.2.0 (app/__init__.py, requirements.txt)

The engine is FormCAD's skeleton with everything about drawings taken out. `app/__init__.py` holds the one Python version site, `0.1.0`, the template's own version; an app made from the template starts there. `requirements.txt` keeps FormCAD's four lines that a starter needs, with FormCAD's exact versions and its licence notes: FastAPI and uvicorn for the engine, ptyprocess and pywinpty for the dock's terminals. Everything else FormCAD pins (geometry, keyring, httpx) serves drawings or downloads and is left out; an author adds a line, with its licence note, when a feature needs it.
