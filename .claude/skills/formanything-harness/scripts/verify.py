#!/usr/bin/env python3
"""Run FormAnything's own checks in ci.yml's order and print one line per step.

usage: python3 verify.py [--root DIR] [--only STEP,...] [--skip STEP,...] [--list]

Steps: doctor, compile, selfcheck, shell, typecheck, build, agents, kit-hashes, checker, contract, text.
Exit 0 when every step that ran passed, 1 otherwise, 2 when the checkout is not found.
"""

import argparse
import json
import os
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

TEXT_SUFFIXES = {".md", ".py", ".ts", ".css", ".html", ".json", ".toml", ".yml", ".yaml", ".txt", ".sh", ".bat", ".rs", ".svg"}
SCRIPT_SKIP = (".bat", ".py", ".md", ".yml", ".json", ".ts", ".css", ".html", ".rs", ".toml", ".txt", ".png", ".ico", ".icns", ".svg", ".woff2", ".lock")
DASHES = (chr(0x2013), chr(0x2014))
TAIL = 12


def find_root(given: str | None) -> Path | None:
    start = Path(given).resolve() if given else Path.cwd()
    try:
        top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=start, capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        top = str(start)
    root = Path(top)
    return root if (root / "formanything").is_file() and (root / "kit" / "tools" / "formapp.py").is_file() else None


def venv_python(root: Path) -> str | None:
    for rel in ("backend/venv/bin/python", "backend/venv/Scripts/python.exe"):
        if (root / rel).is_file():
            return str(root / rel)
    return None


def run(cmd: list[str], cwd: Path) -> tuple[bool, str]:
    try:
        done = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=900)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, str(exc)
    out = (done.stdout + done.stderr).strip().splitlines()
    return done.returncode == 0, "\n".join(out[-TAIL:])


def tracked(root: Path) -> list[str]:
    done = subprocess.run(["git", "ls-files", "-s"], cwd=root, capture_output=True, text=True)
    return done.stdout.splitlines()


def shell(root: Path) -> tuple[bool, str]:
    problems = []
    for line in tracked(root):
        meta, _, rel = line.partition("\t")
        if rel.endswith(SCRIPT_SKIP) or not (root / rel).is_file():
            continue
        try:
            first = (root / rel).open("rb").readline()
        except OSError:
            continue
        if not re.match(rb"^#!.*sh", first):
            continue
        ok, said = run(["bash", "-n", rel], root)
        if not ok:
            problems.append(f"{rel}: {said}")
        if not meta.startswith("100755"):
            problems.append(f"{rel}: not executable in git")
    return not problems, "\n".join(problems)


def changed(root: Path) -> list[str]:
    names = set()
    for args in (["diff", "--name-only", "HEAD"], ["ls-files", "--others", "--exclude-standard"]):
        done = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
        names.update(n for n in done.stdout.splitlines() if n)
    return sorted(names)


def text(root: Path) -> tuple[bool, str]:
    problems = []
    for rel in changed(root):
        path = root / rel
        if path.suffix.lower() not in TEXT_SUFFIXES or not path.is_file():
            continue
        try:
            body = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for number, line in enumerate(body.splitlines(), 1):
            if any(d in line for d in DASHES):
                problems.append(f"{rel}:{number}: an em or en dash")
            if any(unicodedata.category(c) == "So" and ord(c) >= 0x2190 for c in line):
                problems.append(f"{rel}:{number}: a pictograph")
    return not problems, "\n".join(problems[:40]) or "no changed text file holds a banned character"


def contract(root: Path) -> tuple[bool, str]:
    try:
        done = subprocess.run([sys.executable, "-I", "kit/tools/formapp.py", "validate", ".", "--json"], cwd=root, capture_output=True, text=True, timeout=300)
        report = json.loads(done.stdout)
    except (OSError, subprocess.TimeoutExpired, ValueError) as exc:
        return False, f"the checker did not give a report: {exc}"
    lines = [f"{p['clause']:6}{p['message']} · {p.get('file') or ''}{':' + str(p['line']) if p.get('line') else ''}" for p in report.get("problems", []) if p.get("level") == "MUST"]
    counts = report.get("counts", {})
    lines.append(f"{counts.get('must_failed')} MUST failed, {counts.get('should_failed')} SHOULD not held, {counts.get('review')} left to review")
    return bool(report.get("ok")), "\n".join(lines)


def steps(root: Path) -> dict:
    py = venv_python(root)
    need_venv = (False, "no backend/venv; run ./formanything install")
    front = root / "frontend"
    return {
        "doctor": lambda: run(["bash", "formanything", "doctor"], root),
        "compile": lambda: run([py, "-m", "compileall", "-q", "backend/app", "backend/formanything_engine.py"], root) if py else need_venv,
        "selfcheck": lambda: run([py, "backend/formanything_engine.py", "--selfcheck"], root) if py else need_venv,
        "shell": lambda: shell(root),
        "typecheck": lambda: run(["npm", "run", "typecheck"], front),
        "build": lambda: run(["npm", "run", "build"], front),
        "agents": lambda: run(["bash", "formanything", "agents", "check"], root),
        "kit-hashes": lambda: run([sys.executable, "-I", "kit/tools/kit_hashes.py", "--check"], root),
        "checker": lambda: run([sys.executable, "-I", "kit/tools/formapp.py", "--version"], root),
        "contract": lambda: contract(root),
        "text": lambda: text(root),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="FormAnything's own checks, in ci.yml's order.")
    parser.add_argument("--root", help="the FormAnything checkout (default: the git top folder of the current folder)")
    parser.add_argument("--only", help="comma-separated steps to run")
    parser.add_argument("--skip", help="comma-separated steps to leave out")
    parser.add_argument("--list", action="store_true", help="print the step names and stop")
    args = parser.parse_args()
    root = find_root(args.root)
    if root is None:
        print("not a FormAnything checkout: no ./formanything and kit/tools/formapp.py at the git top folder", file=sys.stderr)
        return 2
    table = steps(root)
    if args.list:
        print("\n".join(table))
        return 0
    chosen = [s.strip() for s in args.only.split(",")] if args.only else list(table)
    skipped = {s.strip() for s in args.skip.split(",")} if args.skip else set()
    unknown = [s for s in chosen + sorted(skipped) if s not in table]
    if unknown:
        print(f"unknown step: {', '.join(unknown)} (steps: {', '.join(table)})", file=sys.stderr)
        return 2
    failed = 0
    for name in chosen:
        if name in skipped:
            print(f"skip  {name}")
            continue
        ok, said = table[name]()
        print(f"{'pass' if ok else 'FAIL'}  {name}")
        if not ok:
            failed += 1
            for line in said.splitlines():
                print(f"      {line}")
    print(f"{len(chosen) - len(skipped & set(chosen)) - failed} passed, {failed} failed · {root}")
    return 1 if failed else 0


if __name__ == "__main__":
    os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
    sys.exit(main())
