# Checking zero flash headless, under throttling

Contract clause 4.13 and law 2 are checked by a hard reload with the CPU slowed four times and the network slowed, while a `PerformanceObserver` records every layout shift. A score above 0 on load, or on any interaction you built, is a defect. A fast machine hides every flash, which is why the throttling is not optional.

The check needs a Chromium-family browser and Playwright for Python, which are not part of any Form app: keep the script and its screenshots under `/tmp`, never in the app's repository, and add nothing to the app's dependencies for it.

## Run it

1. Boot the app on a throwaway data folder: `[ID]_DATA_DIR=/tmp/[id]-data ./[id]`, and wait for `python3 skills/[id]-harness/scripts/health_probe.py --wait 30`.
2. Save the script below as `/tmp/throttle_check.py`.
3. `python3 /tmp/throttle_check.py http://localhost:[window port]/ /tmp/[id]-window.png`
4. Read the JSON line: `{"score": 0, "shifts": []}` passes, exit 0. Anything else lists each shift with the class of the nodes that moved; fix those nodes and run again.
5. Look at the screenshot. A check you did not look at is not a check: say what the picture showed.

If the browser cannot start a graphics context, the flags in the script (`--use-angle=swiftshader --enable-unsafe-swiftshader`) give it software rendering. Set `BROWSER_BIN` to the browser program on your machine, or leave it unset to use the one Playwright installed.

## The script

```python
import json
import os
import sys
from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:6280/"
SHOT = sys.argv[2] if len(sys.argv) > 2 else "/tmp/window.png"

WATCH = """
window.__shift = 0;
window.__shifts = [];
new PerformanceObserver((list) => {
  for (const e of list.getEntries()) {
    if (e.hadRecentInput) continue;
    window.__shift += e.value;
    window.__shifts.push({value: e.value, sources: (e.sources || []).map((s) => s.node ? s.node.className || s.node.nodeName : '')});
  }
}).observe({type: 'layout-shift', buffered: true});
"""

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.environ.get("BROWSER_BIN") or None, args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
    page = browser.new_page(viewport={"width": 1280, "height": 800})
    cdp = page.context.new_cdp_session(page)
    cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
    cdp.send("Network.enable")
    cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": 150, "downloadThroughput": 200000, "uploadThroughput": 100000})
    page.add_init_script(WATCH)
    page.goto(URL, wait_until="load")
    page.reload(wait_until="load")
    page.wait_for_timeout(4000)
    page.screenshot(path=SHOT)
    result = page.evaluate("({score: window.__shift, shifts: window.__shifts})")
    print(json.dumps(result))
    browser.close()
    sys.exit(0 if result["score"] == 0 else 1)
```

## Interactions

For a part you built, measure what happens when it is used, not only on load. After the load above, reset the counter and drive the part through Playwright, then read the score again:

```python
page.evaluate("window.__shift = 0")
page.fill(".ui-notes-add input", "hello from the check")
page.keyboard.press("Enter")
page.wait_for_timeout(2500)
print(page.evaluate("window.__shift"))
page.screenshot(path="/tmp/after-add.png")
```

Replace the selector and the action with your part's: open its dialog, run its command, switch its tab. The observer skips shifts within half a second of input (`hadRecentInput`), so a shift it does report came from your script's own patching, not from the person's typing.

## What a non-zero score usually is

| Shift source | Cause | Fix |
| --- | --- | --- |
| a list or its empty line | the container was empty at first paint and grew when data came | write the empty line and its height into the container at mount; patch rows in place with `patchList` |
| a count or a status cell | the text changed width | give the cell a fixed width from a token, or `font-variant-numeric: tabular-nums` |
| the whole main area | a host was rebuilt with `innerHTML` after mount | write the structure once in `onShellMounted`, patch nodes afterwards |
| everything, once | fonts swapped after reveal | keep the font preloads in `index.html`; the shell reveals after `document.fonts.ready` |
| a panel or a dock | something appeared without its space reserved | reserve the space in the shell's grid from the first frame, or overlay it on a `--z-*` layer |
