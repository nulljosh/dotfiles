#!/usr/bin/env python3
"""Grade the colour of a web page by measuring it, in dark, light and on a phone.

    uv run -q --with playwright --with pillow --with numpy python color.py URL_OR_FOLDER --out DIR [--ban purple,beige] [--css try.css] [--phone]
    python3 color.py --check          # the colour maths, no browser

Photographs the whole page twice per theme, with and without its pictures and videos, so a screenshot inside a card is never
blamed on the palette. Prints one line per test, then a grade. Writes DIR/THEME.jpg (contact sheet) and DIR/report.json.
A pass means no measurable fault. It does not mean beautiful: read the sheets as well (SKILL.md, "The eye").
"""
import argparse
import base64
import functools
import http.server
import json
import math
import os
import sys
import threading

# clrs.cc, a friendlier set of the web's named colours. Tone them down before a big field (references/clrs.md)
CLRS = {"navy": "#001f3f", "blue": "#0074d9", "aqua": "#7fdbff", "teal": "#39cccc", "purple": "#b10dc9", "fuchsia": "#f012be", "maroon": "#85144b", "red": "#ff4136",
        "orange": "#ff851b", "yellow": "#ffdc00", "olive": "#3d9970", "green": "#2ecc40", "lime": "#01ff70", "black": "#111111", "gray": "#aaaaaa", "silver": "#dddddd"}
FAMILIES = {"red": (5, 40), "orange": (40, 75), "yellow": (75, 115), "green": (115, 165), "teal": (165, 215), "blue": (215, 280), "purple": (280, 328), "pink": (328, 365)}
GLARE, VIVID, TINT = 0.18, 0.13, 0.045       # OKLCH chroma: glaring as a field, vivid beside another vivid colour, still a colour
WEIGHTS = {"contrast": 3, "glare": 3, "vibration": 2, "banned": 3, "presence": 2, "balance": 2, "blind": 2, "pair": 1, "media": 1}


def hex_rgb(h):
    """#rrggbb as three numbers from 0 to 255."""
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def oklch(r, g, b):
    """One sRGB colour as OKLCH (lightness 0 to 1, chroma, hue in degrees)."""
    f = [(v / 255 / 12.92 if v / 255 <= 0.04045 else ((v / 255 + 0.055) / 1.055) ** 2.4) for v in (r, g, b)]
    lms = [0.4122214708 * f[0] + 0.5363325363 * f[1] + 0.0514459929 * f[2], 0.2119034982 * f[0] + 0.6806995451 * f[1] + 0.1073969566 * f[2], 0.0883024619 * f[0] + 0.2817188376 * f[1] + 0.6299787005 * f[2]]
    x, y, z = (v ** (1 / 3) for v in lms)
    L, a, b = 0.2104542553 * x + 0.793617785 * y - 0.0040720468 * z, 1.9779984951 * x - 2.428592205 * y + 0.4505937099 * z, 0.0259040371 * x + 0.7827717662 * y - 0.808675766 * z
    return L, math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360


def family(L, C, h):
    """The plain name of a colour's hue, or neutral or beige."""
    if C < TINT:
        return "beige" if L > 0.8 and C > 0.008 and 45 <= h <= 110 else "neutral"
    h = h + 360 if h < 5 else h
    return next(n for n, (a, b) in FAMILIES.items() if a <= h < b)


def field(np, img):
    """An image as three arrays: OKLCH lightness, chroma, hue."""
    v = img.astype(np.float32) / 255
    f = np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)
    lms = np.cbrt(f @ np.array([[0.4122214708, 0.2119034982, 0.0883024619], [0.5363325363, 0.6806995451, 0.2817188376], [0.0514459929, 0.1073969566, 0.6299787005]], np.float32))
    lab = lms @ np.array([[0.2104542553, 1.9779984951, 0.0259040371], [0.793617785, -2.428592205, 0.7827717662], [-0.0040720468, 0.4505937099, -0.808675766]], np.float32)
    return lab[..., 0], np.hypot(lab[..., 1], lab[..., 2]), np.degrees(np.arctan2(lab[..., 2], lab[..., 1])) % 360


def shares(np, L, C, h):
    """How much of a picture each hue family covers, 0 to 1."""
    out = {n: float(((C >= TINT) & (((h >= a) & (h < b)) | ((h + 360 >= a) & (h + 360 < b)))).mean()) for n, (a, b) in FAMILIES.items()}
    out["beige"] = float(((C < TINT) & (C > 0.008) & (L > 0.8) & (h >= 45) & (h <= 110)).mean())
    out["neutral"] = max(0.0, 1 - sum(out.values()))
    return out


def vibrating(np, L, C, h, gap=6):
    """Pixels where two vivid colours of near lightness and different hue touch, the edge that seems to shimmer."""
    n = 0
    for a, b in ((np.s_[:, :-gap], np.s_[:, gap:]), (np.s_[:-gap, :], np.s_[gap:, :])):
        d = np.abs(h[a] - h[b])
        n += int(((C[a] > VIVID) & (C[b] > VIVID) & (np.abs(L[a] - L[b]) < 0.1) & (np.minimum(d, 360 - d) > 18)).sum())
    return n


def deutan(rgb):
    """A colour as the most common colour blindness sees it (Viénot 1999, on linear light)."""
    f = [(v / 255) ** 2.2 for v in rgb]
    a, b = 0.29275 * f[0] + 0.70725 * f[1], -0.02234 * f[0] + 0.02234 * f[1] + f[2]
    return [255 * max(0, min(1, v)) ** (1 / 2.2) for v in (a, a, b)]


def apart(a, b):
    """The distance between two colours in OKLab times 100: under 8 they are hard to tell apart."""
    (l1, c1, h1), (l2, c2, h2) = oklch(*a), oklch(*b)
    x = [c1 * math.cos(math.radians(h1)) - c2 * math.cos(math.radians(h2)), c1 * math.sin(math.radians(h1)) - c2 * math.sin(math.radians(h2))]
    return 100 * math.hypot(l1 - l2, *x)


# every text on the page against what is really behind it, and the filled things you press
DOM = r"""() => {
  const cv = document.createElement('canvas').getContext('2d', { willReadFrequently: true });
  const mix = (c, under) => { cv.clearRect(0, 0, 1, 1); if (under) { cv.fillStyle = `rgb(${under})`; cv.fillRect(0, 0, 1, 1); } cv.fillStyle = c; cv.fillRect(0, 0, 1, 1); return [...cv.getImageData(0, 0, 1, 1).data]; };
  const lum = c => { const f = c.slice(0, 3).map(v => (v /= 255) <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4); return .2126 * f[0] + .7152 * f[1] + .0722 * f[2]; };
  const behind = e => { const s = []; for (let p = e; p; p = p.parentElement) { const b = getComputedStyle(p).backgroundColor, q = mix(b); if (q[3]) s.push(b); if (q[3] === 255) break; } let u = getComputedStyle(document.documentElement).colorScheme.includes('dark') ? [0, 0, 0] : [255, 255, 255]; for (const b of s.reverse()) u = mix(b, u).slice(0, 3); return u; };
  const seen = e => { const r = e.getBoundingClientRect(), c = getComputedStyle(e); return r.width > 2 && r.height > 2 && c.visibility !== 'hidden' && +c.opacity > 0; };
  const text = [], press = [];
  for (const e of document.querySelectorAll('body *')) {
    if (!seen(e) || e.closest('svg, video, canvas, [aria-hidden=true]')) continue;
    const c = getComputedStyle(e), own = [...e.childNodes].filter(n => n.nodeType === 3).map(n => n.data.trim()).join(' ').trim();
    if (own) { const bg = behind(e), fg = mix(c.color, bg), a = lum(fg), b = lum(bg), size = parseFloat(c.fontSize);
      text.push({ ratio: (Math.max(a, b) + .05) / (Math.min(a, b) + .05), need: size >= 24 || (size >= 18.6 && +c.fontWeight >= 700) ? 3 : 4.5, fg: fg.slice(0, 3), bg, text: own.slice(0, 40) }); }
    if (e.matches('a, button, [role=button]')) { const q = mix(c.backgroundColor); if (q[3] > 200) press.push({ rgb: q.slice(0, 3), on: behind(e.parentElement), text: own.slice(0, 30) }); }
  }
  return { text, press, media: [...document.querySelectorAll('img, video, canvas')].filter(seen).map(e => { const r = e.getBoundingClientRect(); return { src: (e.currentSrc || e.src || e.id || e.tagName).split('/').pop(), x: r.x + scrollX, y: r.y + scrollY, w: r.width, h: r.height }; }) };
}"""


# a few frames of every video, small, as pictures (its poster can hide what it plays). Another site's video can't be read
FRAMES = r"""async () => {
  const out = [], wait = ms => new Promise(r => setTimeout(r, ms));
  await Promise.all([...document.querySelectorAll('video')].map(async v => {
    const src = (v.currentSrc || v.src).split('/').pop(), c = document.createElement('canvas'); c.width = 96; c.height = Math.round(96 * (v.videoHeight || v.height || 54) / (v.videoWidth || v.width || 96)) || 54;
    v.muted = true; v.playbackRate = 3;
    for (let i = 0; i < 10; i++) { try { await Promise.race([v.play(), wait(800)]); await wait(350); if (v.readyState > 1) { c.getContext('2d').drawImage(v, 0, 0, c.width, c.height); out.push([src, c.toDataURL('image/png').split(',')[1]]); } } catch (e) { break; } }
  }));
  return out;
}"""


def judge(np, bare, full, dom, ban, height):
    """Every test on one theme: {name: (passed, what was seen)}."""
    L, C, h = field(np, bare)
    share, screens = shares(np, L, C, h), [np.s_[y:y + height] for y in range(0, max(1, bare.shape[0] - height // 3), height)]
    out = {}
    low = sorted((t["ratio"], t["text"], t["fg"], t["bg"]) for t in dom["text"] if t["ratio"] < t["need"])
    out["contrast"] = (not low, f"{len(dom['text'])} texts, {len(low)} too faint" + "".join(f"; {r:.2f} {t!r} {fg} on {bg}" for r, t, fg, bg in low[:4]))
    hot = [float((C[s] > GLARE).mean()) for s in screens]
    out["glare"] = (max(hot) <= 0.06, f"the brightest screen is {max(hot):.0%} glaring colour (6% at most), screen {hot.index(max(hot)) + 1}")
    v = vibrating(np, L, C, h)
    out["vibration"] = (v < 400, f"{v} edge pixels where two vivid colours shimmer (under 400)")
    bad = {n: share[n] for n in ban if share.get(n, 0) > 0.0005}
    out["banned"] = (not bad, "none of " + ", ".join(ban) if not bad else "; ".join(f"{n} on {s:.1%} of the page" for n, s in bad.items()))
    _, seen, _ = field(np, full)   # pictures count here: a screen with a colourful one is not black and white
    colour = [float((seen[s] > TINT * 1.3).mean()) for s in screens]
    dull = [i + 1 for i, c in enumerate(colour) if c < 0.01]
    out["presence"] = (len(dull) <= len(screens) // 6, f"{len(dull)} of {len(screens)} screens have almost no colour" + (f": {dull}" if dull else ""))
    hues = sorted(((s, n) for n, s in share.items() if n not in ("neutral", "beige")), reverse=True)
    lead, others = hues[0], sum(s for s, _ in hues[1:])
    crowd = [n for s, n in hues if s > 0.03]
    out["balance"] = (len(crowd) <= 2 and lead[0] >= others, f"leads with {lead[1]} ({lead[0]:.0%}), then " + ", ".join(f"{n} {s:.1%}" for s, n in hues[1:4]) + f"; {len(crowd)} big hues (2 at most)")
    close = [(apart(deutan(p["rgb"]), deutan(p["on"])), p) for p in dom["press"]]
    lost = [p for d, p in close if d < 8 and apart(p["rgb"], p["on"]) >= 8]
    out["blind"] = (not lost, f"{len(close)} filled buttons, {len(lost)} vanish for a colour-blind reader" + "".join(f"; {p['text']!r}" for p in lost[:3]))
    m = []
    for e in dom["media"]:
        cut = full[int(max(0, e["y"])):int(e["y"] + e["h"]), int(max(0, e["x"])):int(e["x"] + e["w"])]
        if cut.size > 3000:
            m.append((e["src"], shares(np, *field(np, cut))))
    m += [(src, shares(np, *field(np, f))) for src, f in dom.get("frames", [])]
    worst = {(src, n): max(s[n] for q, s in m if q == src) for src, _ in m for n in ban if n in m[0][1]}
    worst = {k: v for k, v in worst.items() if v > (0.3 if k[1] == "beige" else 0.05)}
    out["media"] = (not worst, f"{len(set(q for q, _ in m))} pictures and videos agree with the palette" if not worst else "off palette: " + ", ".join(f"{src} ({n} {v:.0%})" for (src, n), v in worst.items()))
    return out, share


def grade(tests):
    """All the themes' tests as a letter: A+ only when nothing failed."""
    total = sum(WEIGHTS[n] for t in tests.values() for n in t)
    got = sum(WEIGHTS[n] for t in tests.values() for n, (ok, _) in t.items() if ok)
    pct = 100 * got / total
    return ("A+" if got == total else next(g for g, low in (("A", 93), ("B", 85), ("C", 75), ("D", 60), ("F", 0)) if pct >= low)), pct


def main():
    """Photograph, measure, print."""
    ap = argparse.ArgumentParser()
    ap.add_argument("page"); ap.add_argument("--out", required=True); ap.add_argument("--ban", default="purple,beige"); ap.add_argument("--css"); ap.add_argument("--phone", action="store_true")
    a = ap.parse_args()
    import numpy as np
    from PIL import Image
    from playwright.sync_api import sync_playwright
    import io
    url, extra = a.page, open(a.css).read() if a.css else ""
    if os.path.isdir(url):
        quiet = type("Quiet", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *_: None})
        s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(quiet, directory=url))
        threading.Thread(target=s.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{s.server_address[1]}/"
    os.makedirs(a.out, exist_ok=True)
    tests, all_shares = {}, {}
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", headless=True)
        for name, w, hgt, theme in [("dark", 1280, 900, "dark"), ("light", 1280, 900, "light")] + ([("phone", 390, 844, "dark")] if a.phone else []):
            g = b.new_page(viewport={"width": w, "height": hgt}, color_scheme=theme, reduced_motion="reduce")
            g.goto(url, wait_until="domcontentloaded")
            g.evaluate("t => { document.documentElement.dataset.theme = t; }", theme)
            if extra:
                g.add_style_tag(content=extra)
            g.wait_for_timeout(900)
            tall = g.evaluate("document.documentElement.scrollHeight")
            for y in range(0, tall, hgt):   # wake anything that waits to be scrolled to
                g.evaluate("y => scrollTo({ top: y, behavior: 'instant' })", y); g.wait_for_timeout(120)
            g.evaluate("scrollTo({ top: 0, behavior: 'instant' })"); g.wait_for_timeout(300)
            dom = g.evaluate(DOM)
            if name == "dark":
                dom["frames"] = [(src, np.asarray(Image.open(io.BytesIO(base64.b64decode(d))).convert("RGB"))) for src, d in g.evaluate(FRAMES)]
            shot = lambda: np.asarray(Image.open(io.BytesIO(g.screenshot(full_page=True))).convert("RGB"))
            full = shot()
            g.add_style_tag(content="img, video, canvas, picture { opacity: 0 !important; }"); g.wait_for_timeout(200)
            tests[name], all_shares[name] = judge(np, shot(), full, dom, [x for x in a.ban.split(",") if x], hgt)
            im, cols = Image.fromarray(full), 4
            parts = [im.crop((0, y, w, min(y + hgt, im.height))) for y in range(0, im.height, hgt)]
            tw, th = 480 if w > 600 else 240, int((480 if w > 600 else 240) * hgt / w)
            sheet = Image.new("RGB", (cols * (tw + 6), -(-len(parts) // cols) * (th + 6)), "#888")
            for i, c in enumerate(parts):
                sheet.paste(c.resize((tw, int(tw * c.height / c.width))), ((i % cols) * (tw + 6), (i // cols) * (th + 6)))
            sheet.save(os.path.join(a.out, name + ".jpg"), quality=86)
            g.close()
        b.close()
    if {"dark", "light"} <= set(all_shares):   # the two themes should read as one brand
        lead = {t: max((s, n) for n, s in all_shares[t].items() if n not in ("neutral", "beige"))[1] for t in ("dark", "light")}
        near = {("teal", "blue"), ("blue", "teal"), ("green", "teal"), ("teal", "green")}
        tests["light"]["pair"] = (lead["dark"] == lead["light"] or (lead["dark"], lead["light"]) in near, f"dark leads with {lead['dark']}, light with {lead['light']}")
    for t, res in tests.items():
        print(t)
        for n, (ok, why) in res.items():
            print(f"  {'ok  ' if ok else 'FIX '} {n:<10} {why}")
    letter, pct = grade(tests)
    print(f"grade {letter} ({pct:.0f} of 100 measured)")
    with open(os.path.join(a.out, "report.json"), "w") as f:
        json.dump({"grade": letter, "score": pct, "tests": tests, "shares": all_shares}, f, indent=1)


def check():
    """The colour maths against known values."""
    L, C, h = oklch(*hex_rgb("#7a3ff2"))
    assert abs(L - 0.55) < 0.02 and abs(C - 0.247) < 0.01 and family(L, C, h) == "purple"
    names = {n: family(*oklch(*hex_rgb(v))) for n, v in CLRS.items()}
    assert (names["navy"], names["teal"], names["yellow"], names["orange"], names["purple"], names["silver"], names["blue"]) == ("blue", "teal", "yellow", "orange", "purple", "neutral", "blue"), names
    assert family(*oklch(*hex_rgb("#f5eddc"))) == "beige" and family(*oklch(*hex_rgb("#f6fbfd"))) == "neutral"
    assert apart(hex_rgb("#ce325d"), hex_rgb("#007779")) > 20 and apart([9, 9, 9], [9, 9, 9]) == 0
    assert grade({"dark": {"glare": (True, "")}})[0] == "A+" and grade({"dark": {"glare": (False, ""), "contrast": (True, "")}})[0] == "F"
    print("color ok")


if __name__ == "__main__":
    check() if "--check" in sys.argv else main()
