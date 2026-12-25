import copy
import errno
import json
import logging
import os
import threading
import time
from pathlib import Path

from app.cmd.registry import CommandError
from app.core import config
from app.doc import events

FILE_NAME = "notes.json"
HISTORY_NAME = "history.json"
FORMAT = "formstarter-notes"
VERSION = 1
HISTORY = 200
log = logging.getLogger("formstarter")


class Document:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.lock = threading.RLock()
        self.notes: list[dict] = []
        self.revision = 0
        self.next_id = 1
        self.undo_stack: list[tuple[str, list[dict], list[dict]]] = []
        self.redo_stack: list[tuple[str, list[dict], list[dict]]] = []
        self.refusal = ""
        self.load()

    def load(self) -> None:
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(data, dict) or data.get("format") != FORMAT:
                raise ValueError(f"it is no {FORMAT} file")
            if int(data.get("version") or 1) > VERSION:
                self._refuse(f"{FILE_NAME} was written by a newer FormStarter, so this one saves nothing over it. Update FormStarter, then start it again.")
                return
            notes = [{"id": str(n["id"]), "text": str(n["text"])} for n in data["notes"]]
            revision, next_id = int(data.get("revision") or 0), max(int(data.get("next") or 1), 1)
        except FileNotFoundError:
            return
        except OSError as err:
            self._refuse(f"{FILE_NAME} could not be read ({err.strerror or err}), so FormStarter saves nothing over it. Make the file readable or move it away, then start FormStarter again.")
            return
        except (ValueError, KeyError, TypeError) as err:
            self._set_aside(err)
            return
        self.notes, self.revision, self.next_id = notes, revision, next_id
        try:
            steps = json.loads(self.history_path().read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return
        if isinstance(steps, dict) and steps.get("revision") == self.revision:
            self.undo_stack = [tuple(s) for s in steps.get("undo", []) if isinstance(s, list) and len(s) == 3]
            self.redo_stack = [tuple(s) for s in steps.get("redo", []) if isinstance(s, list) and len(s) == 3]

    def _refuse(self, why: str) -> None:
        self.refusal = why
        log.warning("%s", why)

    def _set_aside(self, err: Exception) -> None:
        aside = self.path.with_name(f"{FILE_NAME}.unreadable-{time.strftime('%Y%m%d-%H%M%S')}")
        try:
            if aside.exists():
                raise FileExistsError(errno.EEXIST, f"{aside.name} is there already")
            os.rename(self.path, aside)
        except OSError as stuck:
            self._refuse(f"{FILE_NAME} is damaged and could not be moved aside ({stuck.strerror or stuck}), so FormStarter saves nothing over it. Move the file away, then start FormStarter again.")
            return
        log.warning("%s is damaged (%s): it is kept as %s, and FormStarter starts with no notes", FILE_NAME, err, aside)

    def _writable(self) -> None:
        if self.refusal:
            raise CommandError(self.refusal)

    def history_path(self) -> Path:
        return self.path.with_name(HISTORY_NAME)

    def _write(self, path: Path, body: dict) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        part = path.with_name(path.name + f".part-{os.getpid()}")
        part.write_text(json.dumps(body, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        os.replace(part, path)

    def save(self) -> None:
        self._writable()
        self._write(self.path, {"format": FORMAT, "version": VERSION, "revision": self.revision, "next": self.next_id, "notes": self.notes})
        self._write(self.history_path(), {"revision": self.revision, "undo": self.undo_stack, "redo": self.redo_stack})

    def snapshot(self) -> dict:
        with self.lock:
            return {"notes": copy.deepcopy(self.notes), "revision": self.revision}

    def new_id(self) -> str:
        value = f"n{self.next_id}"
        self.next_id += 1
        return value

    def _changed(self) -> None:
        self.revision += 1
        self.save()
        events.publish({"type": "doc", "revision": self.revision})

    def change(self, label: str, work):
        with self.lock:
            before = copy.deepcopy(self.notes)
            try:
                result = work(self)
                if self.notes != before:
                    self._writable()
            except BaseException:
                self.notes = before
                raise
            if self.notes != before:
                self.undo_stack.append((label, before, copy.deepcopy(self.notes)))
                del self.undo_stack[:-HISTORY]
                self.redo_stack.clear()
                self._changed()
            return result

    def history(self) -> dict:
        with self.lock:
            return {"undo": [s[0] for s in reversed(self.undo_stack)], "redo": [s[0] for s in reversed(self.redo_stack)]}

    def _step(self, source: list, target: list, index: int, steps: int) -> dict:
        labels: list[str] = []
        with self.lock:
            for _ in range(max(1, steps)):
                if not source:
                    break
                step = source.pop()
                self.notes = copy.deepcopy(step[index])
                target.append(step)
                labels.append(step[0])
            if labels:
                self._changed()
            return {"revision": self.revision, "labels": labels, "label": labels[-1] if labels else ""}

    def undo(self, steps: int = 1) -> dict:
        return self._step(self.undo_stack, self.redo_stack, 1, steps)

    def redo(self, steps: int = 1) -> dict:
        return self._step(self.redo_stack, self.undo_stack, 2, steps)


_doc: dict = {"value": None}
_doc_lock = threading.Lock()


def document() -> Document:
    with _doc_lock:
        if _doc["value"] is None:
            _doc["value"] = Document(config.data_dir() / FILE_NAME)
        return _doc["value"]
