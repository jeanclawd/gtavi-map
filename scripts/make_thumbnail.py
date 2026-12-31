#!/usr/bin/env python3
"""Render the link-preview image (icons/thumbnail.jpg, 1200 x 630) from the app itself: the real map with the
quest pins, and the title over the sea on the left. Run it again when many pins have been added.

Needs Playwright for Python and Chrome (set CHROME to use another browser binary).
Usage: python3 scripts/make_thumbnail.py
"""
import functools, http.server, os, threading
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "icons", "thumbnail.jpg")
ZOOM, CENTER = 0.5, (1670, 3420)          # map zoom, and the full-size map pixel at the middle of the image
PREFS = """
localStorage.setItem('leonida.questsSeen', 'true');
localStorage.setItem('leonida.layers', JSON.stringify(Object.fromEntries(
  ['mission','money','easter_egg','trivia','collectible','shop','other','gun_shop','pay_n_spray','mod_shop','garage',
   'clothing','tattoo','hair'].map(c => [c, false]).concat(['quest_gun','quest_ride','quest_loot'].map(c => [c, true])))));
"""
CSS = """
#ui { display: none !important; }
#thumb { position: absolute; inset: 0; z-index: 2000; pointer-events: none; color: #fff;
  background: linear-gradient(90deg, #0c2530 0, rgba(12,37,48,.96) 33%, rgba(12,37,48,.55) 45%, rgba(12,37,48,0) 56%); }
#thumb div { position: absolute; left: 60px; top: 50%; transform: translateY(-50%); font-family: "Barlow Condensed"; }
#thumb b { display: block; font-weight: 700; font-size: 44px; line-height: 1; letter-spacing: .04em; color: #ff6b93; }
#thumb h1 { margin: 14px 0 20px; font-weight: 700; font-size: 140px; line-height: .88; text-transform: uppercase; }
#thumb p { margin: 0; font-weight: 600; font-size: 36px; line-height: 1.15; color: #fff3c4; }
"""
HTML = "<div><b>GTA VI FAN MAP</b><h1>Leonida<br>Side<br>Quests</h1><p>Guns, vehicles and loot, pinned</p></div>"


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=ROOT))
threading.Thread(target=server.serve_forever, daemon=True).start()
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.environ.get("CHROME", "/usr/bin/google-chrome"), args=["--no-sandbox"])
    context = browser.new_context(viewport={"width": 1200, "height": 630}, service_workers="block", color_scheme="light")
    context.add_init_script(PREFS)
    page = context.new_page()
    # The app keeps its map to itself, so catch it as Leaflet creates it.
    leaflet = open(os.path.join(ROOT, "vendor/leaflet/leaflet.js"), encoding="utf-8").read()
    page.route("**/leaflet.js", lambda r: r.fulfill(content_type="text/javascript", body=leaflet
               + "\n;L.Map.addInitHook(function () { window.thumbMap = this; });"))
    page.goto(f"http://127.0.0.1:{server.server_port}/", wait_until="networkidle")
    page.wait_for_selector(".pt.quest")
    page.add_style_tag(content=CSS)
    page.evaluate("""([html, zoom, x, y]) => {
      const d = document.createElement('div'); d.id = 'thumb'; d.innerHTML = html; document.getElementById('app').append(d);
      thumbMap.setMaxBounds(null); thumbMap.setView([-y / 8, x / 8], zoom, { animate: false });
    }""", [HTML, ZOOM, *CENTER])
    page.wait_for_load_state("networkidle")
    page.evaluate("document.fonts.ready")
    if not page.evaluate("document.fonts.check('700 20px \"Barlow Condensed\"') && [...document.fonts].some(f => f.status === 'loaded')"):
        raise SystemExit("Barlow Condensed did not load (needs internet)")
    page.wait_for_timeout(1500)
    page.screenshot(path=OUT, type="jpeg", quality=84)
    browser.close()
server.shutdown()
print(OUT, os.path.getsize(OUT), "bytes")
