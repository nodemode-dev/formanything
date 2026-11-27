#!/usr/bin/env python3
"""Make a Form app from the kit's template in a temporary folder, check it against the contract and print the report.

usage: make_and_check.py [--kit DIR] [--id ID] [--name NAME] [--window-port N] [--engine-port N] [--keep] [--json]

The kit is found from --kit, else the FORM_APP_KIT environment variable, else the first folder named kit that holds
tools/formapp.py beside or above this script or the current folder (a FormAnything checkout has one at its root).
Runs formapp.py new into a fresh temporary folder, then formapp.py validate on the result. Installs, builds and runs
nothing of the app. Standard library only.
exit 0 the new app keeps every MUST clause, 1 the checker found a MUST failure, 2 the kit was not found or new refused.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def find_kit(given):
    if given:
        return Path(given).expanduser().resolve()
    env = os.environ.get("FORM_APP_KIT")
    if env:
        return Path(env).expanduser().resolve()
    for start in (Path(__file__).resolve().parent, Path.cwd().resolve()):
        for folder in (start, *start.parents):
            candidate = folder / "kit"
            if (candidate / "tools" / "formapp.py").is_file():
                return candidate
    return None


def run(args):
    return subprocess.run(args, capture_output=True, text=True, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="make a Form app in a temporary folder and check it")
    parser.add_argument("--kit", help="the kit folder (holds tools/formapp.py and template/)")
    parser.add_argument("--id", default="formtrial", help="the app id (default formtrial)")
    parser.add_argument("--name", default="FormTrial", help="the display name (default FormTrial)")
    parser.add_argument("--window-port", type=int, default=6390)
    parser.add_argument("--engine-port", type=int, default=8390)
    parser.add_argument("--keep", action="store_true", help="keep the temporary folder and print its path")
    parser.add_argument("--json", action="store_true", help="print the checker's JSON report")
    args = parser.parse_args()

    kit = find_kit(args.kit)
    tool = kit / "tools" / "formapp.py" if kit else None
    if tool is None or not tool.is_file():
        print("make_and_check: no kit found; pass --kit /path/to/formanything/kit or set FORM_APP_KIT", file=sys.stderr)
        return 2

    base = Path(tempfile.mkdtemp(prefix="form-app-"))
    dest = base / args.id
    try:
        made = run([sys.executable, "-I", str(tool), "new", str(dest), "--id", args.id, "--name", args.name,
                    "--window-port", str(args.window_port), "--engine-port", str(args.engine_port), "--json"])
        try:
            answer = json.loads(made.stdout or "{}")
        except ValueError:
            answer = {"error": (made.stdout + made.stderr).strip()}
        if made.returncode != 0 or "error" in answer:
            print("make_and_check: new refused: %s" % answer.get("error", made.stderr.strip()), file=sys.stderr)
            return 2
        print("made %s (%d files) with %s" % (answer.get("path", dest), len(answer.get("files", [])), tool), file=sys.stderr)
        checked = run([sys.executable, "-I", str(tool), "validate", str(dest)] + (["--json"] if args.json else []))
        sys.stdout.write(checked.stdout)
        if checked.stderr:
            sys.stderr.write(checked.stderr)
        return 0 if checked.returncode == 0 else 1
    finally:
        if args.keep:
            print("kept %s" % dest, file=sys.stderr)
        else:
            shutil.rmtree(base, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
