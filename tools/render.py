"""Render Basitech social post images (1200x1200 PNG) from a JSON spec.

Usage:
    cd tools && npm i @fontsource/plus-jakarta-sans playwright >/dev/null
    python3 render.py spec.json OUTPUT_DIR

spec.json is a list of posts. Each post has "file" (output name) and "layout":

  statement  navy grid. Fields: kicker, title, bullets (list, optional), letter (true = big logo "b" on the right)
  list       light grid, numbered list in a white card. Fields: kicker, title, items (3-5 short lines)
  spotlight  light grid, framed screenshot. Fields: kicker, title, image (file in ../source), chips (list)
  showcase   navy grid, one large and two small screenshots. Fields: kicker, title,
             cards: [{image, name, kind}, ...] exactly 3
  teaser     navy grid with logo outline. Fields: kicker, title, text, button

Keep titles under ~60 characters and list items under ~60 characters.
"""
import base64, json, os, re, sys
from playwright.sync_api import sync_playwright
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'source')
F = os.path.join(HERE, 'node_modules/@fontsource/plus-jakarta-sans/files/plus-jakarta-sans-latin-%s-normal.woff2')
font = ''.join(
    f"@font-face{{font-family:J;font-weight:{w};src:url(data:font/woff2;base64,{base64.b64encode(open(F % w, 'rb').read()).decode()})}}"
    for w in (500, 600, 700))
svg = open(os.path.join(HERE, 'logo.svg')).read()
outline, thin, solid = re.findall(r'<path d="([^"]*)"', svg)
letter = ''.join(f'<path d="{d}" fill="#43A5CB" fill-rule="evenodd"/>' for d in (thin, solid) if d)
esc = lambda s: str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def img(name):
    p = os.path.join(SRC, name)
    return 'data:image/jpeg;base64,' + base64.b64encode(open(p, 'rb').read()).decode()


logo = lambda n: svg.replace('width="629" height="689"', f'width="{n * 629 / 689:.0f}" height="{n}"')
GRID = ("background-color:#0E1F45;background-image:linear-gradient(#17295A 1px,transparent 1px),"
        "linear-gradient(90deg,#17295A 1px,transparent 1px);background-size:48px 48px")
ICE = ("background-color:#F4F9FD;background-image:linear-gradient(#DCEAF6 1px,transparent 1px),"
       "linear-gradient(90deg,#DCEAF6 1px,transparent 1px);background-size:48px 48px")
CSS = f"{font}*{{margin:0;box-sizing:border-box}}body{{width:1200px;height:1200px;font-family:J,sans-serif;overflow:hidden;position:relative}}"


def bar(dark):
    c = '#fff' if dark else '#0E1F45'
    return (f'<div style="position:absolute;left:80px;right:80px;bottom:64px;display:flex;align-items:center;justify-content:space-between">'
            f'<div style="display:flex;align-items:center;gap:16px">{logo(64)}<span style="font-weight:700;font-size:26px;color:{c}">Basitech Solutions Limited</span></div>'
            f'<span style="font-weight:600;font-size:24px;color:#43A5CB">basitech.com.ng</span></div>')


def head(p, dark, size=62):
    k = f'<div style="font-weight:600;font-size:24px;color:{"#43A5CB" if dark else "#2B87AE"};margin-bottom:16px">{esc(p.get("kicker", ""))}</div>' if p.get('kicker') else ''
    return k + f'<div style="font-weight:700;font-size:{size}px;line-height:1.05;letter-spacing:-.03em;color:{"#fff" if dark else "#0E1F45"}">{esc(p["title"])}</div>'


def statement(p):
    b = ''.join(f'<div>— {esc(x)}</div>' for x in p.get('bullets', []))
    l = (f'<svg style="position:absolute;right:-70px;top:330px;width:430px;height:505px" viewBox="150 40 400 470">{letter}</svg>'
         if p.get('letter', True) else '')
    k = (f'<div style="display:inline-block;font-weight:600;font-size:24px;color:#43A5CB;border:2px solid #2E4A8C;border-radius:999px;padding:10px 22px;margin-bottom:40px">{esc(p["kicker"])}</div>'
         if p.get('kicker') else '')
    return (f'<div style="position:absolute;inset:0;{GRID}"></div>{l}<div style="position:absolute;left:80px;top:96px;width:{740 if l else 1040}px">{k}'
            f'<div style="font-weight:700;font-size:80px;line-height:1.04;letter-spacing:-.03em;color:#fff">{esc(p["title"])}</div>'
            f'<div style="margin-top:44px;display:grid;gap:18px;font-size:30px;font-weight:500;color:#C7DEF9">{b}</div></div>{bar(True)}')


def listing(p):
    rows = ''.join(
        f'<div style="display:flex;gap:26px;align-items:flex-start;padding:24px 0;{"border-top:2px solid #EAF2FA" if i else ""}">'
        f'<span style="flex:none;width:54px;height:54px;border-radius:16px;background:#0E1F45;color:#43A5CB;font-weight:700;font-size:28px;display:grid;place-items:center">{i + 1}</span>'
        f'<span style="font-size:34px;line-height:1.3;font-weight:600;color:#0E1F45;padding-top:6px">{esc(t)}</span></div>'
        for i, t in enumerate(p['items']))
    return (f'<div style="position:absolute;inset:0;{ICE}"></div><div style="position:absolute;left:80px;right:80px;top:84px">{head(p, False)}'
            f'<div style="background:#fff;border-radius:28px;padding:10px 40px;margin-top:34px">{rows}</div></div>{bar(False)}')


def spotlight(p):
    chips = ''.join(f'<span style="font-size:24px;font-weight:600;color:#2E4A8C;background:#fff;border-radius:999px;padding:12px 22px">{esc(t)}</span>' for t in p.get('chips', []))
    w, h = 1010, 520
    fr = (f'<div style="position:relative;width:{w + 30}px;height:{h + 30}px"><div style="position:absolute;left:30px;top:30px;width:{w}px;height:{h}px;border:3px solid #43A5CB;border-radius:28px"></div>'
          f'<img src="{img(p["image"])}" style="position:absolute;left:0;top:0;width:{w}px;height:{h}px;object-fit:cover;object-position:left top;border-radius:26px;box-shadow:0 40px 70px -30px #0E1F4588"></div>')
    return (f'<div style="position:absolute;inset:0;{ICE}"></div><div style="position:absolute;left:80px;top:88px;right:80px">{head(p, False, 64)}</div>'
            f'<div style="position:absolute;left:80px;top:330px">{fr}</div>'
            f'<div style="position:absolute;left:80px;right:80px;top:930px;display:flex;gap:14px;flex-wrap:wrap">{chips}</div>{bar(False)}')


def showcase(p):
    def card(c, x, y, w, h):
        return (f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px"><div style="border-radius:20px;overflow:hidden;border:2px solid #2E4A8C;background:#fff">'
                f'<img src="{img(c["image"])}" style="display:block;width:{w}px;height:{h}px;object-fit:cover;object-position:top"></div>'
                f'<div style="margin-top:14px;font-size:26px;font-weight:700;color:#fff">{esc(c["name"])}</div><div style="font-size:21px;color:#C7DEF9;font-weight:500">{esc(c.get("kind", ""))}</div></div>')
    a, b, c = p['cards']
    return (f'<div style="position:absolute;inset:0;{GRID}"></div><div style="position:absolute;left:80px;right:80px;top:84px">{head(p, True)}</div>'
            f'{card(a, 80, 340, 1040, 330)}{card(b, 80, 790, 505, 175)}{card(c, 615, 790, 505, 175)}{bar(True)}')


def teaser(p):
    btn = f'<div style="display:inline-block;margin-top:48px;font-weight:600;font-size:28px;color:#fff;background:#43A5CB;border-radius:999px;padding:18px 34px">{esc(p["button"])}</div>' if p.get('button') else ''
    k = f'<div style="display:inline-block;font-weight:600;font-size:24px;color:#43A5CB;background:#2E4A8C66;border-radius:999px;padding:10px 22px;margin-bottom:40px">{esc(p["kicker"])}</div>' if p.get('kicker') else ''
    return (f'<div style="position:absolute;inset:0;{GRID}"></div>'
            f'<svg style="position:absolute;left:-120px;bottom:-160px;width:620px;height:680px;transform:rotate(-12deg)" viewBox="-4 -4 629 689"><path d="{outline}" fill="none" stroke="#2E4A8C" stroke-width="4"/></svg>'
            f'<div style="position:absolute;left:80px;top:96px;right:80px">{k}<div style="font-weight:700;font-size:80px;line-height:1.04;letter-spacing:-.03em;color:#fff">{esc(p["title"])}</div>'
            f'<div style="margin-top:32px;font-size:32px;line-height:1.45;font-weight:500;color:#C7DEF9;max-width:900px">{esc(p.get("text", ""))}</div>{btn}</div>{bar(True)}')


LAYOUTS = {'statement': statement, 'list': listing, 'spotlight': spotlight, 'showcase': showcase, 'teaser': teaser}

if __name__ == '__main__':
    spec, out = json.load(open(sys.argv[1])), sys.argv[2]
    os.makedirs(out, exist_ok=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for p in spec:
            pg = b.new_page(viewport={'width': 1200, 'height': 1200}, device_scale_factor=1.5)
            pg.set_content(f'<html><head><style>{CSS}</style></head><body>{LAYOUTS[p["layout"]](p)}</body></html>')
            pg.wait_for_timeout(300)
            path = os.path.join(out, p['file'])
            pg.screenshot(path=path)
            pg.close()
            Image.open(path).resize((1200, 1200), Image.LANCZOS).save(path, optimize=True)
            print(path)
        b.close()
