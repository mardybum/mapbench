"""Minimum-scope browser test for the Tiled wasm build.

Checks: app boots, New Map, New Tileset from an uploaded image (embedded), paint tiles,
save as TMX and as JSON; both files reach the browser and contain the painted tiles.

Usage: python test_minimum.py <site-dir | https://live-url> [--firefox] [--shots DIR]
Exit code 0 = PASS. Coordinates assume a 1280x800 viewport and Tiled's default layout.
"""
import base64
import json
import os
import sys
import time
import xml.etree.ElementTree as ET

import functools
import http.server
import threading

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
FAKE_PICKER = open(os.path.join(HERE, "fakepicker.js")).read()


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".wasm": "application/wasm"}

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, *a):
        pass


def serve(root):
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=root))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd
TILESET = os.path.join(HERE, "fixtures", "tiles8.png")


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def main():
    root = sys.argv[1]
    shots = sys.argv[sys.argv.index("--shots") + 1] if "--shots" in sys.argv else None
    if shots:
        os.makedirs(shots, exist_ok=True)

    def shot(page, name):
        if shots:
            page.screenshot(path=f"{shots}/{name}.png")

    live = root.startswith("http://") or root.startswith("https://")
    httpd = None if live else serve(root)
    base = root.rstrip("/") if live else f"http://127.0.0.1:{httpd.server_address[1]}"
    ok = True
    console = []
    with sync_playwright() as p:
        firefox = "--firefox" in sys.argv
        browser = (p.firefox if firefox else p.chromium).launch()
        page = browser.new_page(viewport={"width": 1280, "height": 800}, accept_downloads=True)
        # Headless Chromium cannot show File System Access pickers; the fake picker captures saves
        # and serves queued uploads through the same API Qt uses in Chrome.
        if not firefox:
            page.add_init_script(FAKE_PICKER)
        downloads = []
        page.on("pageerror", lambda e: console.append(f"pageerror: {e}"))

        t0 = time.time()
        page.goto(f"{base}/index.html")
        page.wait_for_function("() => !!document.querySelector('#qt-shadow-container')", timeout=120_000)
        page.wait_for_timeout(4000)
        log(f"booted in {int((time.time() - t0) * 1000)} ms")
        shot(page, "01-boot")

        # New Map with defaults (30x20, 32px tiles)
        page.mouse.click(310, 184)
        page.wait_for_timeout(1500)
        page.mouse.click(719, 532)
        page.wait_for_timeout(2000)
        shot(page, "02-map")

        # New Tileset: embed in map, upload the image, OK
        page.mouse.click(1130, 590)
        page.wait_for_timeout(1500)
        page.mouse.click(739, 282)
        if firefox:
            # Firefox has no File System Access API: Qt opens a regular file input.
            with page.expect_file_chooser(timeout=15_000) as fc:
                page.mouse.click(829, 361)
            fc.value.set_files(TILESET)
        else:
            page.evaluate("u => { window.__nextUpload = u; }",
                          {"name": "tiles8.png", "type": "image/png",
                           "b64": base64.b64encode(open(TILESET, "rb").read()).decode()})
            page.mouse.click(829, 361)
        page.wait_for_timeout(1500)
        page.mouse.click(752, 505)
        page.wait_for_timeout(2000)
        shot(page, "03-tileset")

        # Paint: red tile at two cells, blue tile dragged along a row
        page.mouse.click(999, 523)
        page.wait_for_timeout(300)
        # Points inside the map at both 50 % and 41 % initial zoom
        for x in (520, 545):
            page.mouse.move(x, 350)
            page.mouse.down()
            page.mouse.up()
            page.wait_for_timeout(200)
        page.mouse.click(1065, 523)
        page.wait_for_timeout(300)
        page.mouse.move(520, 400)
        page.mouse.down()
        page.mouse.move(640, 400, steps=10)
        page.mouse.up()
        page.wait_for_timeout(500)
        shot(page, "04-painted")

        # Save as TMX (Ctrl+S on an untitled map opens Save As inside the tab)
        page.keyboard.press("Control+s")
        page.wait_for_timeout(2500)
        def save_click():
            if firefox:
                with page.expect_download(timeout=60_000) as dl:
                    page.mouse.click(904, 513)
                d = dl.value
                downloads.append({"name": d.suggested_filename, "b64": base64.b64encode(open(d.path(), "rb").read()).decode()})
            else:
                n = page.evaluate("() => window.__saved.length")
                page.mouse.click(904, 513)
                page.wait_for_function(f"() => window.__saved.length > {n}", timeout=60_000)

        save_click()

        # Save as JSON: Save As, pick the JSON type, Save
        page.keyboard.press("Control+Shift+s")
        page.wait_for_timeout(2000)
        page.mouse.click(640, 546)
        page.wait_for_timeout(800)
        page.mouse.click(540, 574)
        page.wait_for_timeout(800)
        shot(page, "05-saveas-json")
        save_click()
        saved = downloads if firefox else page.evaluate("() => window.__saved")
        browser.close()
    if httpd:
        httpd.shutdown()

    files = {s["name"]: base64.b64decode(s["b64"]) for s in saved}
    log(f"saved: {[(n, len(b)) for n, b in files.items()]}")
    if shots:
        for n, b in files.items():
            open(f"{shots}/{n}", "wb").write(b)

    tmx = next((b for n, b in files.items() if n.endswith(".tmx")), None)
    js = next((b for n, b in files.items() if n.endswith(".tmj") or n.endswith(".json")), None)

    def count_csv(data_text):
        vals = [int(v) for v in data_text.replace("\n", "").split(",") if v.strip()]
        return vals

    if tmx is None:
        log("FAIL: no TMX saved")
        ok = False
    else:
        m = ET.fromstring(tmx)
        ts = m.find("tileset")
        data = m.find("layer/data")
        vals = count_csv(data.text)
        painted = [v for v in vals if v]
        log(f"TMX: {m.get('width')}x{m.get('height')}, tileset {ts.get('name')} tilecount {ts.get('tilecount')}, painted {len(painted)} gids {sorted(set(painted))}")
        if ts.get("tilecount") != "8" or len(painted) < 4 or len(set(painted)) < 2:
            log("FAIL: TMX content")
            ok = False

    if js is None:
        log("FAIL: no JSON saved")
        ok = False
    else:
        j = json.loads(js)
        layer = j["layers"][0]
        painted = [v for v in layer["data"] if v]
        log(f"JSON: {j['width']}x{j['height']}, tilesets {[t.get('name') for t in j['tilesets']]}, painted {len(painted)}")
        if len(painted) < 4 or j["tilesets"][0].get("tilecount") != 8:
            log("FAIL: JSON content")
            ok = False

    if console:
        log("page errors:\n  " + "\n  ".join(console[:10]))
    log("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
