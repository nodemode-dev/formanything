#!/usr/bin/env python3
"""Print clauses of the Form App Contract by number, from the kit's own CONTRACT.md.

usage: clause.py NUMBER [NUMBER ...] [--kit DIR]
       clause.py --section N [--kit DIR]

A NUMBER is a clause such as 6.11; --section prints the whole numbered section, such as 6. The kit is found from
--kit, else the FORM_APP_KIT environment variable, else the first folder named kit that holds CONTRACT.md beside or
above this script or the current folder. Reads one file. Standard library only.
exit 0 every clause asked for was found, 1 one was not, 2 no kit or no CONTRACT.md.
"""
import argparse
import os
import re
import sys
from pathlib import Path


def find_contract(given):
    if given:
        path = Path(given).expanduser() / "CONTRACT.md"
        return path if path.is_file() else None
    env = os.environ.get("FORM_APP_KIT")
    if env:
        path = Path(env).expanduser() / "CONTRACT.md"
        return path if path.is_file() else None
    for start in (Path(__file__).resolve().parent, Path.cwd().resolve()):
        for folder in (start, *start.parents):
            path = folder / "kit" / "CONTRACT.md"
            if path.is_file():
                return path
    return None


def main():
    parser = argparse.ArgumentParser(description="print Form App Contract clauses by number")
    parser.add_argument("numbers", nargs="*", help="clause numbers such as 4.7 or 6.11")
    parser.add_argument("--section", help="print a whole section, such as 6")
    parser.add_argument("--kit", help="the kit folder (holds CONTRACT.md)")
    args = parser.parse_args()
    if not args.numbers and not args.section:
        parser.print_usage(sys.stderr)
        return 2

    path = find_contract(args.kit)
    if path is None:
        print("clause: no CONTRACT.md found; pass --kit /path/to/formanything/kit or set FORM_APP_KIT", file=sys.stderr)
        return 2
    lines = path.read_text(encoding="utf-8").splitlines()

    if args.section:
        head = re.compile(r"^## %s\. " % re.escape(args.section))
        start = next((i for i, line in enumerate(lines) if head.match(line)), None)
        if start is None:
            print("clause: no section %s in %s" % (args.section, path), file=sys.stderr)
            return 1
        end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
        print("\n".join(lines[start:end]).rstrip())
        return 0

    missing = 0
    for number in args.numbers:
        mark = "- **%s** " % number
        found = next((line for line in lines if line.startswith(mark)), None)
        if found is None:
            print("clause: no clause %s in %s" % (number, path), file=sys.stderr)
            missing += 1
            continue
        print(found[2:])
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
