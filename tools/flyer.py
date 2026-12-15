"""Render one Basitech flyer (1080x1350 PNG): one striking picture and a short headline.

Usage:
    cd tools && npm ci >/dev/null
    python3 tools/flyer.py flyer.json social/YYYY-MM-DD

flyer.json:
  {"name": "wed-niob-dues-flyer",                 # output file: <name>.png
   "layout": "object" | "screen",
   "title": "Uploaded.\nApproved.\nNotified.",     # short; \n for line breaks
   "text": "One line under the headline",          # optional
   ...the picture...}

  object  Navy grid with one big object. Give one of:
            "receipt": {"header": [...], "rows": [["LEFT", "RIGHT"], ...], "stamp": "WORD"}
            "art": "<svg viewBox='0 0 640 640'>...</svg>"   (an illustration drawn in code)
  screen  A real screenshot from ../source, cut off by the frame, with an optional circle.
            "image", "crop": [x, y, w, h], "highlight": [x, y, w, h] (source pixels)

Text that doesn't fit is shrunk and a warning is printed: cut words instead. Look at the PNG.
"""
import json, os, sys
from playwright.sync_api import sync_playwright
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import carousel as c  # shared fonts, colours, objects and the text-fitting check


def footer(dark):
    col = '#fff' if dark else c.NAVY
    return (f'<div style="position:absolute;left:64px;right:64px;bottom:60px;display:flex;align-items:center;justify-content:space-between;font:600 22px J;color:{col}">'
            f'<span style="display:flex;align-items:center;gap:12px">{c.logo(36)}Basitech Solutions Limited</span><span>basitech.com.ng</span></div>')


def body(p):
    if p.get('layout', 'object') == 'screen':
        html = c.screen(p, 1, 1)
        html = html[:html.rfind('<div style="position:absolute;left:64px;bottom:60px')]  # drop the carousel frame
        return html + footer(True)
    html = c.hook(p, 1, 1)
    html = html[:html.rfind('<div style="position:absolute;left:64px;bottom:60px')]  # drop frame and swipe cue
    return html + footer(True)


if __name__ == '__main__':
    p, out = json.load(open(sys.argv[1])), sys.argv[2]
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, f'{p["name"]}.png')
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={'width': 1080, 'height': 1350}, device_scale_factor=2)
        pg.set_content(f'<html><head><style>{c.CSS}</style></head><body>{body(p)}</body></html>')
        pg.wait_for_timeout(300)
        for t in pg.evaluate(c.FIT):
            print(f'warning: shrank text to fit: "{t}..."')
        pg.screenshot(path=path)
        b.close()
    Image.open(path).resize((1080, 1350), Image.LANCZOS).save(path, optimize=True)
    print(path)
