"""Render a Basitech carousel (1080x1350 slides) to numbered PNGs plus one PDF for LinkedIn.

Usage:
    cd tools && npm ci >/dev/null      # fonts + playwright, versions pinned by package-lock.json
    python3 tools/carousel.py carousel.json social/YYYY-MM-DD

The spec is one carousel:

  {"name": "niob-dues-approval",          # file prefix: <name>-01.png ... and <name>.pdf
   "slides": [ {...}, {...} ]}            # 4 to 6 slides, in posting order

Slide kinds (every slide may also set "title"; keep titles short):

  hook     Slide 1. Navy grid, one big object, the swipe cue. Fields: title, text (optional),
           and the object, one of:
             "receipt": {"header": ["LINE", ...], "rows": [["LEFT", "RIGHT"], ...], "stamp": "WORD"}
             "art": "<svg viewBox='0 0 640 640'>...</svg>"   (an illustration drawn in code)
  steps    Light grid, 2 to 4 steps joined by a dashed path. Fields: title,
           steps: [{"icon": ICON, "label": "short line"}, ...]
           ICON is one of: upload, email, check, receipt, chart, bell, lock, globe, school, box
  screen   Split light/navy, a real screenshot from ../source cut off by the frame, with an
           optional hand-drawn circle. Fields: title, image, crop [x, y, w, h] in source pixels,
           highlight [x, y, w, h] in the same source pixels (optional), text
  points   Information slide, smaller type. Fields: title, items (3 to 5 lines, each under ~70 chars)
  cta      Last slide. The action is built into a browser window. Fields: title, text, button, url

Text that doesn't fit its box is shrunk until it does; the script prints a warning when that
happens, so look at every PNG before using it.
"""
import base64, io, json, os, re, sys
from playwright.sync_api import sync_playwright
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'source')
FS = os.path.join(HERE, 'node_modules/@fontsource')


def font(fam, pkg, w):
    d = base64.b64encode(open(f'{FS}/{pkg}/files/{pkg}-latin-{w}-normal.woff2', 'rb').read()).decode()
    return f"@font-face{{font-family:'{fam}';font-weight:{w};src:url(data:font/woff2;base64,{d})}}"


FONTS = ''.join([font('J', 'plus-jakarta-sans', w) for w in (500, 600, 700, 800)] +
                [font('M', 'space-mono', w) for w in (400, 700)])
LOGO = open(os.path.join(HERE, 'logo.svg')).read()
logo = lambda h: LOGO.replace('width="629" height="689"', f'width="{h * 629 / 689:.0f}" height="{h}"')
esc = lambda s: str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
lines = lambda s: '<br>'.join(esc(x) for x in str(s).split('\n'))

NAVY, BLUE, ICE, PALE, LINE, GREEN = '#0E1F45', '#43A5CB', '#F4F9FD', '#C7DEF9', '#DCEAF6', '#1F8A4C'
GRID_DARK = f"background-color:{NAVY};background-image:linear-gradient(#17295A 2px,transparent 2px),linear-gradient(90deg,#17295A 2px,transparent 2px);background-size:54px 54px"
GRID_LIGHT = f"background-color:{ICE};background-image:linear-gradient({LINE} 2px,transparent 2px),linear-gradient(90deg,{LINE} 2px,transparent 2px);background-size:54px 54px"
CSS = FONTS + "*{margin:0;box-sizing:border-box}body{width:1080px;height:1350px;overflow:hidden;position:relative;font-family:J}.fit{overflow:hidden}"

ICONS = {
    'upload': '<rect x="50" y="14" width="100" height="172" rx="20" fill="{a}"/><rect x="60" y="34" width="80" height="132" rx="8" fill="{b}"/><path d="M100 136V72M78 94l22-22 22 22" stroke="{a}" stroke-width="12" fill="none" stroke-linecap="round" stroke-linejoin="round"/>',
    'email': '<rect x="16" y="46" width="168" height="114" rx="16" fill="{a}"/><path d="M24 56l76 58 76-58" stroke="{b}" stroke-width="12" fill="none" stroke-linejoin="round"/>',
    'check': '<circle cx="100" cy="100" r="84" fill="{a}"/><path d="M62 102l26 26 52-56" stroke="{b}" stroke-width="16" fill="none" stroke-linecap="round" stroke-linejoin="round"/>',
    'receipt': '<path d="M44 14h112v172l-14-10-14 10-14-10-14 10-14-10-14 10-14-10-14 10z" fill="{a}"/><g stroke="{b}" stroke-width="10" stroke-linecap="round"><path d="M68 54h64M68 84h48M68 114h64M68 144h30"/></g>',
    'chart': '<rect x="20" y="20" width="160" height="160" rx="18" fill="{a}"/><g fill="{b}"><rect x="48" y="110" width="22" height="46" rx="4"/><rect x="89" y="78" width="22" height="78" rx="4"/><rect x="130" y="48" width="22" height="108" rx="4"/></g>',
    'bell': '<path d="M100 22c-36 0-58 28-58 62v42l-18 24h152l-18-24V84c0-34-22-62-58-62z" fill="{a}"/><circle cx="100" cy="166" r="18" fill="{a}"/>',
    'lock': '<path d="M62 92V66a38 38 0 0176 0v26" stroke="{a}" stroke-width="16" fill="none"/><rect x="36" y="88" width="128" height="96" rx="16" fill="{a}"/><circle cx="100" cy="132" r="14" fill="{b}"/>',
    'globe': '<circle cx="100" cy="100" r="82" fill="{a}"/><g stroke="{b}" stroke-width="8" fill="none"><ellipse cx="100" cy="100" rx="36" ry="82"/><path d="M18 100h164M30 62h140M30 138h140"/></g>',
    'school': '<path d="M100 30l90 44-90 44-90-44z" fill="{a}"/><path d="M50 96v44c0 16 24 30 50 30s50-14 50-30V96l-50 24z" fill="{a}"/><path d="M178 80v52" stroke="{a}" stroke-width="8"/>',
    'box': '<path d="M100 18l80 40v84l-80 40-80-40V58z" fill="{a}"/><path d="M20 58l80 40 80-40M100 98v84" stroke="{b}" stroke-width="8" fill="none"/>',
}
icon = lambda n, a, b: f'<svg viewBox="0 0 200 200" width="100%" height="100%">{ICONS[n].format(a=a, b=b)}</svg>'


def frame(i, n, dark, top_dark=None):
    c = '#fff' if dark else NAVY
    td = dark if top_dark is None else top_dark
    return (f'<div style="position:absolute;left:64px;bottom:60px;display:flex;align-items:center;gap:12px;font:600 22px J;color:{c}">{logo(36)}basitech.com.ng</div>'
            f'<div style="position:absolute;right:64px;top:64px;font:600 22px J;color:{PALE if td else "#2E4A8C"}">{i}/{n}</div>')


def swipe(c):  # tiny receipt sliding right, with speed lines; slide 1 only
    return (f'<div style="position:absolute;right:64px;bottom:58px;display:flex;align-items:center;gap:12px;font:600 24px J;color:{c}">Swipe'
            f'<div style="width:70px;height:40px"><svg viewBox="0 0 70 40" width="100%" height="100%"><g stroke="{c}" stroke-width="3" stroke-linecap="round"><line x1="2" y1="14" x2="18" y2="14"/><line x1="8" y1="24" x2="22" y2="24"/></g>'
            f'<g transform="rotate(8 44 20)"><path d="M30 6h28v26l-4-3-4 3-4-3-4 3-4-3-4 3-4-3z" fill="none" stroke="{c}" stroke-width="3" stroke-linejoin="round"/>'
            f'<g stroke="{c}" stroke-width="2.5"><line x1="36" y1="14" x2="52" y2="14"/><line x1="36" y1="21" x2="48" y2="21"/></g></g></svg></div></div>')


def receipt(r, top=520):
    head = ''.join(f'<div style="text-align:center;font-weight:700">{esc(h)}</div>' for h in r.get('header', []))
    rows = ''.join(f'<div style="display:flex;justify-content:space-between;gap:24px"><span>{esc(a)}</span><span>{esc(b)}</span></div>' for a, b in r.get('rows', []))
    stamp = (f'<div style="position:absolute;right:-34px;bottom:78px;transform:rotate(-10deg);border:7px solid {GREEN};color:{GREEN};font:700 60px M;'
             f'padding:4px 24px;border-radius:12px;background:#ffffffdd">{esc(r["stamp"])}</div>') if r.get('stamp') else ''
    teeth = f'<div style="height:28px;background:linear-gradient(-45deg,transparent 14px,#fff 0) 0 0/28px 28px,linear-gradient(45deg,transparent 14px,#fff 0) 0 0/28px 28px"></div>'
    return (f'<div style="position:absolute;left:250px;top:{top}px;width:620px;transform:rotate(-5deg)">'
            f'<div style="background:#fff;padding:52px 56px {180 if stamp else 52}px;font:400 31px/1.7 M;color:{NAVY};box-shadow:0 60px 70px -30px #0008">{head}'
            f'<div style="border-top:3px dashed {NAVY};margin:18px 0"></div>{rows}</div>{teeth}{stamp}</div>')


def hook(p, i, n):
    obj = receipt(p['receipt'], 520 if p.get('text') else 440) if p.get('receipt') else f'<div style="position:absolute;left:220px;top:400px;width:640px;height:640px">{p.get("art", "")}</div>'
    txt = (f'<div class="fit" style="position:absolute;left:64px;top:396px;width:900px;height:84px;font:500 30px/1.35 J;color:{PALE}">{lines(p["text"])}</div>' if p.get('text') else '')
    return (f'<div style="position:absolute;inset:0;{GRID_DARK}"></div>{obj}'
            f'<div class="fit" style="position:absolute;left:64px;top:84px;width:880px;height:300px;font:800 96px/1.02 J;color:#fff;letter-spacing:-.035em">{lines(p["title"])}</div>'
            f'{txt}{frame(i, n, True)}{swipe(PALE)}')


def steps(p, i, n):
    s = p['steps'][:4]
    gap = 720 // len(s)
    rows, path = '', ''
    for k, st in enumerate(s):
        y = 420 + k * gap
        x = 64 if k % 2 == 0 else 380
        rows += (f'<div style="position:absolute;left:{x}px;top:{y}px;width:{1016 - x}px;display:flex;align-items:center;gap:36px">'
                 f'<div style="flex:none;width:170px;height:170px;border-radius:40px;background:#fff;padding:28px;box-shadow:0 30px 40px -24px #0E1F4555">{icon(st["icon"], NAVY, BLUE)}</div>'
                 f'<div class="fit" style="height:130px;display:flex;align-items:center;font:700 40px/1.15 J;color:{NAVY};letter-spacing:-.02em">{lines(st["label"])}</div></div>')
        if k:
            px = 64 + 85 if (k - 1) % 2 == 0 else 380 + 85
            nx = 64 + 85 if k % 2 == 0 else 380 + 85
            path += f'<path d="M{px} {y - gap + 175} C {px} {y - 20}, {nx} {y - gap + 175}, {nx} {y - 6}" stroke="{BLUE}" stroke-width="6" stroke-dasharray="3 16" stroke-linecap="round" fill="none"/>'
    return (f'<div style="position:absolute;inset:0;{GRID_LIGHT}"></div>'
            f'<div style="position:absolute;inset:0"><svg width="1080" height="1350">{path}</svg></div>'
            f'<div class="fit" style="position:absolute;left:64px;top:110px;width:900px;height:250px;font:800 76px/1.04 J;color:{NAVY};letter-spacing:-.035em">{lines(p["title"])}</div>'
            f'{rows}{frame(i, n, False)}')


def screen(p, i, n):
    x, y, w, h = p['crop']
    im = Image.open(os.path.join(SRC, p['image'])).convert('RGB').crop((x, y, x + w, y + h))
    W = 1100
    s = W / w
    big = im.resize((W * 2, round(h * s) * 2), Image.LANCZOS)
    buf = io.BytesIO(); big.save(buf, 'JPEG', quality=90)
    url = 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()
    H, top = round(h * s), 470
    circ = ''
    if p.get('highlight'):
        hx, hy, hw, hh = p['highlight']
        cx, cy, cw, ch = 40 + (hx - x) * s - 26, top + (hy - y) * s - 24, hw * s + 52, hh * s + 48
        circ = (f'<div style="position:absolute;left:{cx:.0f}px;top:{cy:.0f}px;width:{cw:.0f}px;height:{ch:.0f}px">'
                f'<svg viewBox="0 0 330 190" preserveAspectRatio="none" width="100%" height="100%"><path d="M40 30 C 140 -6, 300 4, 312 70 C 324 140, 200 182, 100 172 C 20 164, -6 110, 22 64 C 34 44, 60 30, 96 24" fill="none" stroke="{BLUE}" stroke-width="8" stroke-linecap="round" vector-effect="non-scaling-stroke"/></svg></div>')
    return (f'<div style="position:absolute;inset:0 0 52% 0;background:{ICE}"></div><div style="position:absolute;inset:48% 0 0 0;background:{NAVY}"></div>'
            f'<div class="fit" style="position:absolute;left:64px;top:110px;width:900px;height:320px;font:800 76px/1.04 J;color:{NAVY};letter-spacing:-.035em">{lines(p["title"])}</div>'
            f'<div style="position:absolute;left:40px;top:{top}px;width:1100px;height:{H}px;border-radius:22px 0 0 22px;background:url({url}) left top/1100px {H}px no-repeat;box-shadow:0 60px 80px -40px #000a"></div>{circ}'
            f'<div class="fit" style="position:absolute;left:64px;top:{top + H + 60}px;width:880px;height:{1350 - (top + H + 60) - 150}px;font:500 34px/1.4 J;color:#fff">{lines(p.get("text", ""))}</div>'
            f'{frame(i, n, True, False)}')


def points(p, i, n):
    tick = f'<svg viewBox="0 0 40 40" width="100%" height="100%"><circle cx="20" cy="20" r="20" fill="{NAVY}"/><path d="M11 20.5l6 6 12-13" stroke="{BLUE}" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    items = ''.join(f'<div style="display:flex;gap:24px;align-items:flex-start;padding:34px 0;{"border-top:2px solid #EAF2FA" if k else ""}"><div style="flex:none;width:44px;height:44px;margin-top:2px">{tick}</div>'
                    f'<div style="font:600 36px/1.35 J;color:{NAVY}">{esc(t)}</div></div>' for k, t in enumerate(p['items']))
    return (f'<div style="position:absolute;inset:0;{GRID_LIGHT}"></div>'
            f'<div class="fit" style="position:absolute;left:64px;top:110px;width:900px;height:220px;font:800 72px/1.04 J;color:{NAVY};letter-spacing:-.035em">{lines(p["title"])}</div>'
            f'<div class="fit" style="position:absolute;left:64px;right:64px;top:370px;height:820px"><div style="background:#fff;border-radius:28px;padding:10px 44px">{items}</div></div>'
            f'{frame(i, n, False)}')


def cta(p, i, n):
    return (f'<div style="position:absolute;inset:0;{GRID_DARK}"></div>'
            f'<div style="position:absolute;left:64px;top:170px;width:952px;background:#fff;border-radius:30px;overflow:hidden;box-shadow:0 60px 90px -40px #000c">'
            f'<div style="height:96px;background:{LINE};display:flex;align-items:center;gap:14px;padding:0 32px">'
            + ''.join(f'<span style="width:20px;height:20px;border-radius:50%;background:{c}"></span>' for c in ('#9DB6D3', '#B9CCE2', '#D2E0EF')) +
            f'<div style="margin-left:24px;flex:1;height:54px;border-radius:27px;background:#fff;display:flex;align-items:center;padding:0 28px;gap:14px;font:600 28px M;color:{NAVY}">'
            f'<svg width="22" height="26" viewBox="0 0 22 26"><path d="M5 11V8a6 6 0 0112 0v3" stroke="{NAVY}" stroke-width="3" fill="none"/><rect x="1" y="11" width="20" height="14" rx="3" fill="{NAVY}"/></svg>{esc(p.get("url", "basitech.com.ng"))}</div></div>'
            f'<div style="padding:80px 72px 96px">{logo(84)}'
            f'<div style="margin-top:56px;font:800 84px/1.04 J;color:{NAVY};letter-spacing:-.035em">{lines(p["title"])}</div>'
            f'<div style="margin-top:36px;font:500 36px/1.45 J;color:#2E4A8C">{lines(p.get("text", ""))}</div>'
            f'<div style="display:inline-block;margin-top:56px;font:700 32px J;color:#fff;background:{NAVY};border-radius:999px;padding:24px 44px">{esc(p.get("button", "Send us a message"))}</div></div></div>'
            f'<div style="position:absolute;right:64px;top:64px;font:600 22px J;color:{PALE}">{i}/{n}</div>')


KINDS = {'hook': hook, 'steps': steps, 'screen': screen, 'points': points, 'cta': cta}
FIT = """() => { const out = [];
  for (const el of document.querySelectorAll('.fit')) {
    let fs = parseFloat(getComputedStyle(el).fontSize), shrunk = false;
    const kids = [el, ...el.querySelectorAll('*')];
    while ((el.scrollHeight > el.clientHeight + 1 || el.scrollWidth > el.clientWidth + 1) && fs > 20) {
      for (const k of kids) { const f = parseFloat(getComputedStyle(k).fontSize); k.style.fontSize = (f * 0.95) + 'px'; }
      fs *= 0.95; shrunk = true; }
    if (shrunk) out.push(el.textContent.trim().slice(0, 40));
  } return out; }"""

if __name__ == '__main__':
    spec, out = json.load(open(sys.argv[1])), sys.argv[2]
    os.makedirs(out, exist_ok=True)
    slides, n, pngs = spec['slides'], len(spec['slides']), []
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for i, p in enumerate(slides, 1):
            pg = b.new_page(viewport={'width': 1080, 'height': 1350}, device_scale_factor=2)
            pg.set_content(f'<html><head><style>{CSS}</style></head><body>{KINDS[p["kind"]](p, i, n)}</body></html>')
            pg.wait_for_timeout(300)
            for t in pg.evaluate(FIT):
                print(f'warning: slide {i}: shrank text to fit: "{t}..."')
            path = os.path.join(out, f'{spec["name"]}-{i:02d}.png')
            pg.screenshot(path=path)
            pg.close()
            Image.open(path).resize((1080, 1350), Image.LANCZOS).save(path, optimize=True)
            pngs.append(path)
            print(path)
        b.close()
    ims = [Image.open(x).convert('RGB') for x in pngs]
    pdf = os.path.join(out, f'{spec["name"]}.pdf')
    ims[0].save(pdf, save_all=True, append_images=ims[1:], resolution=144)
    print(pdf)
