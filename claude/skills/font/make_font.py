#!/usr/bin/env python3
"""Draw a typeface from strokes, then space and kern it by measuring white space.

  uv run --with fonttools --with skia-pathops make_font.py "Fare Sans" out/ [--width 1.0] [--xheight 500] [--square 0.58] [--round] [--humanist]

Writes <Name>-Regular.ttf, <Name>-Bold.ttf and proof.png (needs rsvg-convert).
"""
import argparse, subprocess
from pathlib import Path
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.basePen import BasePen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from glyphs import ACCENTS, CAP, DESC, Draw, accent, glyphs


class Flat(BasePen):
    """Outline as short segments, for measuring."""
    def __init__(s): super().__init__(None); s.seg = []
    def _moveTo(s, p): s.a = s.p = p
    def _lineTo(s, p): s.seg.append((s.p, p)); s.p = p
    def _qCurveToOne(s, c, e):
        a = s.p
        for i in range(1, 9):
            t = i / 8; s._lineTo(tuple((1 - t) ** 2 * a[j] + 2 * t * (1 - t) * c[j] + t * t * e[j] for j in (0, 1)))
    def _curveToOne(s, b, c, e):
        a = s.p
        for i in range(1, 9):
            t = i / 8; s._lineTo(tuple((1 - t) ** 3 * a[j] + 3 * t * (1 - t) ** 2 * b[j] + 3 * t * t * (1 - t) * c[j] + t ** 3 * e[j] for j in (0, 1)))
    def _closePath(s): s._lineTo(s.a)

STEP = 10
ROWS = [y + 5 for y in range(DESC, CAP, STEP)]
def profile(ink):
    """(left edge, right edge) of the ink at each height, None where there is none."""
    f = Flat(); ink.draw(f); out = []
    for y in ROWS:
        xs = [a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) for a, b in f.seg if (a[1] <= y < b[1]) or (b[1] <= y < a[1])]
        out.append((min(xs), max(xs)) if xs else None)
    return out


def solve(rooms, target, depth):
    """Shift s so the mean of min(room + s, depth) is the target. None rooms count as full depth."""
    lo, hi = -600.0, 900.0
    for _ in range(40):
        s = (lo + hi) / 2
        mean = sum(depth if r is None else min(r + s, depth) for r in rooms) / len(rooms)
        lo, hi = (s, hi) if mean < target else (lo, s)
    return (lo + hi) / 2


def build(name, style, w, o, out):
    draws = glyphs(o); xh = o.xheight
    white = (102 if style == 'Regular' else 88) * o.width      # white space on one side of a letter
    depth = white * 1.75                                       # how far into an open shape the eye counts
    ink, zone = {}, {}
    def ready(ch, f, base):
        d = Draw(w, o); f(d); ink[ch] = d.ink
        zone[ch] = (0, xh) if base.islower() and base not in 'bdfhklt' else (0, CAP)
    for ch, f in draws.items(): ready(ch, f, ch)
    import unicodedata as u
    for ch in 'àâäçéèêëîïôöùûüÀÂÇÉÈÊËÎÏÔÙÛÜ':
        base, mark = u.normalize('NFD', ch)
        def f(d, base=base, mark=mark):
            if base == 'i': d.line((0, 0), (0, xh)); cx = 0
            else: draws[base](d); x0, _, x1, _ = d.ink.bounds; cx = (x0 + x1) / 2
            accent(d, ACCENTS[mark], cx, (CAP if base.isupper() else xh) + 45)
        ready(ch, f, base)
    prof = {c: profile(p) for c, p in ink.items()}
    rows = lambda z: [i for i, y in enumerate(ROWS) if z[0] <= y < z[1]]
    left, adv = {}, {}
    for c, p in prof.items():
        z = rows(zone[c]); hit = [p[i] for i in z if p[i]] or [q for q in p if q]
        if c in "-\u2013\u2014.,:;'\"\u2018\u2019\u201c\u201d\u2022\u00b7!()/": l = r = white * 0.62; L = min(q[0] for q in p if q); R = max(q[1] for q in p if q)
        else:
            L = min(q[0] for q in hit); R = max(q[1] for q in hit)
            l = solve([None if p[i] is None else p[i][0] - L for i in z], white, depth)
            r = solve([None if p[i] is None else R - p[i][1] for i in z], white, depth)
            l, r = max(l, white * 0.2), max(r, white * 0.2)   # open sides (L, T) are kerned per pair, not crushed here
        left[c] = round(l - L); adv[c] = round(l + (R - L) + r)
    # Kerning: every pair gets the same white space as two straight stems, never closer than a set gap.
    kern = {}
    chars = [c for c in prof if c not in '+=%&\u2022\u00b7/']
    for a in chars:
        for b in chars:
            if a.isdigit() and b.isdigit(): continue
            za, zb = zone[a], zone[b]; z = rows((0, min(za[1], zb[1]) if (a.isalpha() and b.isalpha()) else CAP))
            A, B = prof[a], prof[b]
            ra = [None if A[i] is None else adv[a] - left[a] - A[i][1] for i in range(len(ROWS))]
            rb = [None if B[i] is None else left[b] + B[i][0] for i in range(len(ROWS))]
            near = [ra[i] + rb[i] for i in range(len(ROWS)) if ra[i] is not None and rb[i] is not None]
            if a.isalnum() and b.isalnum():
                gap = [min(2 * depth, (depth if ra[i] is None else ra[i]) + (depth if rb[i] is None else rb[i])) for i in z]
                k = solve(gap, 2 * white, 2 * depth) * 0.75
                # Two open sides facing each other (A V, L Y) read looser than the sum of their gaps.
                def openness(r):
                    low = min((x for x in r if x is not None), default=0)
                    return sum(depth if r[i] is None else min(depth, r[i] - low) for i in z) / len(z)
                k -= 0.6 * max(0, min(openness(ra), openness(rb)) - 55)
            else:   # punctuation tucks in by its nearest approach, looking a little above and below
                wide = [min((x[j] for j in range(max(0, i - 6), min(len(ROWS), i + 7)) if x[j] is not None), default=None) for x in (ra, rb) for i in range(len(ROWS))]
                n = len(ROWS); close = [wide[i] + wide[n + i] for i in range(n) if wide[i] is not None and wide[n + i] is not None]
                k = max(-150, (white * 1.15 - min(close)) if close else -150); k = min(k, 0) if k < 0 else min(k, 40)
            if near: k = max(k, white * 0.62 - min(near))
            k = round(max(-140, min(60, k)))
            if abs(k) >= 6: kern[a, b] = k

    fn = lambda c: 'uni%04X' % ord(c)
    order = ['.notdef', 'space', 'nbsp'] + [fn(c) for c in ink] + [fn(c) + '.tnum' for c in '0123456789']
    glyf, hmtx = {}, {}
    def put(gname, path, dx, width):
        pen = TTGlyphPen(None); path.draw(TransformPen(Cu2QuPen(pen, 1.0, reverse_direction=False), (1, 0, 0, 1, dx, 0))); glyf[gname] = pen.glyph(); hmtx[gname] = (width, 0)
    space = round(white * 2.15)
    for n_ in ('.notdef', 'space', 'nbsp'): glyf[n_] = TTGlyphPen(None).glyph(); hmtx[n_] = (space, 0)
    for c, p in ink.items(): put(fn(c), p, left[c], adv[c])
    tab = max(adv[c] for c in '0123456789')
    for c in '0123456789': put(fn(c) + '.tnum', ink[c], left[c] + round((tab - adv[c]) / 2), tab)
    fb = FontBuilder(1000, isTTF=True); fb.setupGlyphOrder(order)
    fb.setupCharacterMap({32: 'space', 160: 'nbsp', **{ord(c): fn(c) for c in ink}})
    fb.setupGlyf(glyf); fb.setupHorizontalMetrics({k: (a, fb.font['glyf'][k].xMin if hasattr(fb.font['glyf'][k], 'xMin') else 0) for k, (a, _) in hmtx.items()})
    fb.setupHorizontalHeader(ascent=950, descent=-250)
    ps = f"{name.replace(' ', '')}-{style}"
    fb.setupNameTable({'familyName': name, 'styleName': style, 'uniqueFontIdentifier': ps, 'fullName': f'{name} {style}', 'psName': ps, 'version': 'Version 1.000'})
    fb.setupOS2(version=4, sTypoAscender=950, sTypoDescender=-250, sTypoLineGap=0, usWinAscent=1000, usWinDescent=260, sxHeight=xh, sCapHeight=CAP, usWeightClass=700 if style == 'Bold' else 400, fsSelection=(0x20 if style == 'Bold' else 0x40) | 0x80)
    fb.font['head'].macStyle = 1 if style == 'Bold' else 0
    fb.setupPost()
    fea = 'languagesystem DFLT dflt; languagesystem latn dflt;\nfeature tnum {\n' + ''.join(f'sub {fn(c)} by {fn(c)}.tnum;\n' for c in '0123456789') + '} tnum;\nfeature kern {\n' + ''.join(f'pos {fn(a)} {fn(b)} {k};\n' for (a, b), k in sorted(kern.items())) + '} kern;'
    addOpenTypeFeaturesFromString(fb.font, fea)
    path = out / f'{ps}.ttf'; fb.save(path)
    return path, dict(ink=ink, left=left, adv=adv, kern=kern, space=space, tab=tab)


def check(path, m):
    f = TTFont(path); cmap = f.getBestCmap()
    need = set(map(ord, 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 .,:;!?$%&-()\u2019\u00e9'))
    assert not need - set(cmap), 'missing glyphs'
    assert len({f['hmtx'][f'uni{ord(c):04X}.tnum'][0] for c in '0123456789'}) == 1, 'tabular figures differ in width'
    assert m['adv']['i'] < m['adv']['n'] < m['adv']['m'], 'not proportional'
    for a, b in ('AV', 'To', 'Ty', 'LT', 'Av'): assert m['kern'].get((a, b), 0) < 0, f'{a}{b} not kerned'
    for (a, b), k in m['kern'].items(): assert -140 <= k <= 60
    print(f"{path.name}: {len(cmap)} characters, {len(m['kern'])} kerning pairs, {path.stat().st_size // 1024} KB")


def proof(fonts, out):
    lines = [('Bold', 150, '$12.40'), ('Bold', 74, 'Stored value'), ('Regular', 60, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'), ('Regular', 60, 'abcdefghijklmnopqrstuvwxyz'), ('Bold', 60, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'), ('Bold', 60, 'abcdefghijklmnopqrstuvwxyz'), ('Regular', 60, '0123456789 $%&?!.,:;-()+='), ('Bold', 60, '0123456789 $%&?!.,:;-()+='),
             ('Regular', 60, 'AVATAR Today Type LTA WAVE Yonge P.A. \u201cTo\u201d'), ('Regular', 40, 'Trips and payments, bike parkade, find a retailer, questions and answers'), ('Regular', 26, 'The quick brown fox jumps over the lazy dog. Payment methods. Lost, stolen or damaged. Café, forêt, naïve.'), ('Bold', 60, 'minimum nnonoon HHOHOOH')]
    y, body = 40, []
    for style, size, text in lines:
        m = fonts[style]; y += size * 1.0; x = 0; s = size / 1000
        for i, c in enumerate(text):
            if c in m['ink']:
                pen = SVGPathPen(None); m['ink'][c].draw(TransformPen(pen, (1, 0, 0, 1, m['left'][c], 0)))
                body.append(f'<path transform="translate({40 + x * s:.2f} {y:.2f}) scale({s} {-s})" d="{pen.getCommands()}"/>')
            x += m['adv'].get(c, m['space']) + m['kern'].get((c, text[i + 1:i + 2]), 0)
        y += size * 0.42
    svg = out / 'proof.svg'; svg.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="1500" height="{y:.0f}"><rect width="100%" height="100%" fill="#fff"/>{"".join(body)}</svg>')
    subprocess.run(['rsvg-convert', svg, '-o', out / 'proof.png'], check=True); svg.unlink()


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('name'); a.add_argument('out', type=Path)
    a.add_argument('--width', type=float, default=1.0); a.add_argument('--xheight', type=int, default=500)
    a.add_argument('--square', type=float, default=0.58, help='0.552 is a true ellipse, 0.65 is squarish')
    a.add_argument('--regular', type=int, default=82); a.add_argument('--bold', type=int, default=132)
    a.add_argument('--round', action='store_true', help='round stroke ends')
    a.add_argument('--humanist', action='store_true', help='two-story a, tailed l, sloped ascenders, square dots')
    o = a.parse_args(); o.out.mkdir(parents=True, exist_ok=True); fonts = {}
    for style, w in (('Regular', o.regular), ('Bold', o.bold)):
        path, fonts[style] = build(o.name, style, w, o, o.out); check(path, fonts[style])
    proof(fonts, o.out)
