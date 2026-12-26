#!/usr/bin/env python3
"""Fails when a package that reports about people or their use would ship with FormAnything, with an app it makes, or build either.

  python3 setup/no_telemetry.py              every requirements file with all it pulls in (asks pip, needs the network)
                                             and every npm and Cargo lock file, the kit's included
  python3 setup/no_telemetry.py --installed  the packages of the Python that runs this
"""

import importlib.metadata
import json
import re
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAMED = re.compile(r"telemetry|(^|[-/@])(sentry|posthog|amplitude|mixpanel|datadog|ddtrace|newrelic|new-relic|bugsnag|rollbar|honeybadger|raygun4py|raygun|"
                   r"matomo|piwik|plausible|logrocket|fullstory|hotjar|scarf|applicationinsights|google-analytics|react-ga|statsig|"
                   r"launchdarkly|crashlytics|firebase-analytics|segment-analytics|analytics-python)([-/]|$)|^@segment/|azure-monitor")
LISTED = re.compile(r"\s*([A-Za-z0-9][A-Za-z0-9._-]*)")
UNRESOLVED = ("requirements_android.txt",)
SKIPPED = {"node_modules", "target", "venv", "staged", ".git"}


def plain(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def reporting(names) -> list[str]:
    return sorted({name for name in names if NAMED.search(plain(name))})


def installed() -> list[str]:
    return [dist.metadata["Name"] for dist in importlib.metadata.distributions()]


def listed(path: Path) -> list[str]:
    lines = (line.split("#", 1)[0] for line in path.read_text(encoding="utf-8").splitlines())
    return [found.group(1) for line in lines if (found := LISTED.match(line))]


def resolved(path: Path) -> list[str]:
    with tempfile.TemporaryDirectory() as scratch:
        report = Path(scratch) / "report.json"
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--disable-pip-version-check", "--dry-run", "--ignore-installed",
                        "--report", str(report), "-r", str(path)], check=True)
        return [item["metadata"]["name"] for item in json.loads(report.read_text(encoding="utf-8"))["install"]]


def found(pattern: str) -> list[Path]:
    return sorted(path for path in ROOT.rglob(pattern) if not SKIPPED & set(path.relative_to(ROOT).parts))


def main() -> int:
    sources = {}
    if sys.argv[1:] == ["--installed"]:
        sources["this Python"] = installed()
    else:
        for path in found("requirements*.txt"):
            sources[path.relative_to(ROOT).as_posix()] = listed(path) + ([] if path.name in UNRESOLVED else resolved(path))
        for path in found("package-lock.json"):
            packages = json.loads(path.read_text(encoding="utf-8"))["packages"]
            sources[path.relative_to(ROOT).as_posix()] = [name.rsplit("node_modules/", 1)[-1] for name in packages if name]
        for path in found("Cargo.lock"):
            crates = tomllib.loads(path.read_text(encoding="utf-8"))["package"]
            sources[path.relative_to(ROOT).as_posix()] = [crate["name"] for crate in crates]
    bad = [f"{where} brings {name}" for where, names in sources.items() for name in reporting(names)]
    if bad:
        print("A Form app carries nothing that reports about people or their use.", *bad, sep="\n", file=sys.stderr)
        return 1
    print(f"no telemetry package among {sum(len(set(names)) for names in sources.values())} packages in {', '.join(sources)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
