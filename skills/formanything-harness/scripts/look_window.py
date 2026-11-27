#!/usr/bin/env python3
"""Open FormAnything's window headless under 4x CPU and slow network, hard-reload it, and report layout shift.

usage: python3 look_window.py [--url URL] [--shot FILE] [--chrome PATH] [--click SELECTOR ...] [--light]

Prints one JSON object: the layout shift score on load (and after each click), the console errors, the title and the
screenshot's path. Exit 0 when every shift is 0 and no console error was seen, 1 otherwise, 2 when Playwright is missing.
Needs the Python package playwright and a Chromium or Chrome; screenshots belong under /tmp, never in the repository.
"""

import argparse
import json
import sys

OBSERVE = """
window.__shift = 0;
new PerformanceObserver((list) => {
  for (const e of list.getEntries()) { if (!e.hadRecentInput) window.__shift += e.value; }
}).observe({type: 'layout-shift', buffered: true});
"""
SETTLE_MS = 4000


def main() -> int:
    parser = argparse.ArgumentParser(description="Look at FormAnything's window headless, throttled, and measure layout shift.")
    parser.add_argument("--url", default="http://localhost:6269/", help="the window (default the dev server; an engine serving the built window works too)")
    parser.add_argument("--shot", default="/tmp/formanything-window.png", help="where to write the screenshot")
    parser.add_argument("--chrome", help="a Chrome or Chromium executable (default: Playwright's own)")
    parser.add_argument("--click", action="append", default=[], help="a selector to click after load; repeat for several")
    parser.add_argument("--light", action="store_true", help="look with the light colour scheme")
    args = parser.parse_args()
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("the Python package playwright is not installed", file=sys.stderr)
        return 2
    result = {"url": args.url, "shifts": {}, "console_errors": [], "screenshot": args.shot}
    with sync_playwright() as p:
        launch = {"headless": True, "args": ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"]}
        if args.chrome:
            launch["executable_path"] = args.chrome
        browser = p.chromium.launch(**launch)
        page = browser.new_page(viewport={"width": 1440, "height": 900}, color_scheme="light" if args.light else "dark")
        page.on("console", lambda m: result["console_errors"].append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: result["console_errors"].append(str(e)))
        cdp = page.context.new_cdp_session(page)
        cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
        cdp.send("Network.enable")
        cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": 150, "downloadThroughput": 200 * 1024, "uploadThroughput": 100 * 1024})
        page.add_init_script(OBSERVE)
        page.goto(args.url, wait_until="load")
        page.reload(wait_until="load")
        page.wait_for_timeout(SETTLE_MS)
        result["shifts"]["load"] = page.evaluate("window.__shift")
        for selector in args.click:
            page.evaluate("window.__shift = 0")
            page.click(selector)
            page.wait_for_timeout(SETTLE_MS)
            result["shifts"][selector] = page.evaluate("window.__shift")
        result["title"] = page.title()
        page.screenshot(path=args.shot)
        browser.close()
    print(json.dumps(result, indent=2))
    clean = all(v == 0 for v in result["shifts"].values()) and not result["console_errors"]
    return 0 if clean else 1


if __name__ == "__main__":
    sys.exit(main())
