"""The letter shapes: strokes on a skeleton. make_font.py spaces, kerns and writes them."""
import math
import pathops

CAP, DESC, OV = 700, -200, 10


class Draw:
    """Strokes on a skeleton. y runs up; 0 is the baseline."""
    def __init__(s, w, o):
        s.w, s.o, s.ink = w, o, pathops.Path()

    def stroke(s, moves, lo=None, hi=None, closed=False, w=None):
        p = pathops.Path(); pen = p.getPen()
        pen.moveTo(moves[0])
        for m in moves[1:]:
            pen.curveTo(*m) if isinstance(m[0], tuple) else pen.lineTo(m)
        pen.closePath() if closed else pen.endPath()
        cap = pathops.LineCap.ROUND_CAP if s.o.round and lo is None and hi is None else pathops.LineCap.BUTT_CAP
        p.stroke(w or s.w, cap, pathops.LineJoin.MITER_JOIN, 8)
        p.convertConicsToQuads(); p.simplify(fix_winding=True)
        if lo is not None or hi is not None:   # clip, so diagonals end flat on the line
            c = pathops.Path(); q = c.getPen()
            a, b = lo if lo is not None else -400, hi if hi is not None else 1200
            q.moveTo((-900, a)); q.lineTo((2400, a)); q.lineTo((2400, b)); q.lineTo((-900, b)); q.closePath()
            p = pathops.op(p, c, pathops.PathOp.INTERSECTION)
        s.ink = pathops.op(s.ink, p, pathops.PathOp.UNION)

    def line(s, *pts, **k): s.stroke(list(pts), **k)

    def arc(s, cx, cy, rx, ry, a0=0, a1=360, w=None):
        """Degrees, anticlockwise. `square` above 0.552 gives slightly squared rounds."""
        n = max(1, math.ceil(abs(a1 - a0) / 90 - 1e-6)); st = math.radians(a1 - a0) / n
        k = s.o.square / 0.5523 * 4 / 3 * math.tan(st / 4)
        pt = lambda t: (cx + rx * math.cos(t), cy + ry * math.sin(t))
        t = math.radians(a0); out = [pt(t)]
        for _ in range(n):
            u = t + st; (x0, y0), (x3, y3) = pt(t), pt(u)
            out.append(((x0 - k * rx * math.sin(t), y0 + k * ry * math.cos(t)),
                        (x3 + k * rx * math.sin(u), y3 - k * ry * math.cos(u)), (x3, y3)))
            t = u
        s.stroke(out, closed=abs(a1 - a0) == 360, w=w)

    def poly(s, *pts):
        p = pathops.Path(); q = p.getPen(); q.moveTo(pts[0])
        for pt in pts[1:]: q.lineTo(pt)
        q.closePath()
        s.ink = pathops.op(s.ink, p, pathops.PathOp.UNION)

    def stem(s, x, y0, y1):
        """A lowercase ascender; humanist ones have a sloped top."""
        if not s.o.humanist: return s.line((x, y0), (x, y1))
        h = s.w / 2; s.poly((x - h, y0), (x + h, y0), (x + h, y1 - 16), (x - h, y1 + 14))

    def dot(s, x, y, r=None):
        r = r or s.w * 0.62
        if s.o.humanist:
            a = r * 0.93; return s.poly((x - a, y - a), (x + a, y - a), (x + a, y + a), (x - a, y + a))
        p = pathops.Path(); q = p.getPen(); k = r * 0.5523
        q.moveTo((x + r, y)); q.curveTo((x + r, y + k), (x + k, y + r), (x, y + r)); q.curveTo((x - k, y + r), (x - r, y + k), (x - r, y))
        q.curveTo((x - r, y - k), (x - k, y - r), (x, y - r)); q.curveTo((x + k, y - r), (x + r, y - k), (x + r, y)); q.closePath()
        s.ink = pathops.op(s.ink, p, pathops.PathOp.UNION)


def far(a, b, y):
    """The point at height y on the line from a through b."""
    return (a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]), y)


def glyphs(o):
    """char -> function(Draw). W scales widths, h is half the stroke."""
    W = o.width; XH = o.xheight
    g = {}
    def add(ch):
        def keep(f): g[ch] = f; return f
        return keep
    def v(d, x, y0=0, y1=CAP): d.line((x, y0), (x, y1))
    def bar(d, x0, x1, y): d.line((x0, y), (x1, y))
    def zig(d, pts, lo, hi):
        a, b = far(pts[1], pts[0], pts[0][1] + (150 if pts[0][1] > pts[1][1] else -150)), far(pts[-2], pts[-1], pts[-1][1] + (150 if pts[-1][1] > pts[-2][1] else -150))
        d.stroke([a] + pts[1:-1] + [b], lo=lo, hi=hi)

    @add('A')
    def _(d):
        zig(d, [(0, 0), (290 * W, CAP), (580 * W, 0)], 0, CAP); y = 190; bar(d, 290 * W * y / CAP, 580 * W - 290 * W * y / CAP, y + d.w / 4)
    def bowl(d, x, y0, y1, r):
        m = (y1 - y0) / 2; d.stroke([(0, y1), (x - r, y1), ((x - r + r * o.square, y1), (x, y1 - m + m * o.square), (x, y0 + m)), ((x, y0 + m - m * o.square), (x - r + r * o.square, y0), (x - r, y0)), (0, y0)])
    @add('B')
    def _(d): h = d.w / 2; m = 368; v(d, 0); bowl(d, 385 * W, m, CAP - h, 170 * W); bowl(d, 425 * W, h, m, 185 * W)
    @add('C')
    def _(d): h = d.w / 2; d.arc(310 * W, CAP / 2, 310 * W, CAP / 2 - h + OV, 48, 312)
    @add('D')
    def _(d): h = d.w / 2; v(d, 0); bowl(d, 500 * W, h, CAP - h, 300 * W)
    @add('E')
    def _(d): h = d.w / 2; v(d, 0); bar(d, 0, 400 * W, CAP - h); bar(d, 0, 365 * W, 362); bar(d, 0, 400 * W, h)
    @add('F')
    def _(d): h = d.w / 2; v(d, 0); bar(d, 0, 390 * W, CAP - h); bar(d, 0, 350 * W, 345)
    @add('G')
    def _(d):
        h = d.w / 2; d.arc(320 * W, CAP / 2, 320 * W, CAP / 2 - h + OV, 48, 360); bar(d, 345 * W, 640 * W + h, 350 - h * 0.2)
    @add('H')
    def _(d): v(d, 0); v(d, 500 * W); bar(d, 0, 500 * W, 362)
    @add('I')
    def _(d): v(d, 0)
    def hook(d, x, top, r, base): d.stroke([(x, top), (x, base + r), ((x, base + r - r * o.square), (x - r + r * o.square, base), (x - r, base)), ((x - r - r * 0.45, base), (x - 1.75 * r, base + r * 0.25), (x - 1.9 * r, base + r * 0.75))])
    @add('J')
    def _(d): hook(d, 330 * W, CAP, 170 * W, d.w / 2 - OV)
    @add('K')
    def _(d): v(d, 0); d.stroke([(0, 235), far((0, 235), (450 * W, CAP), CAP + 150)], hi=CAP); a = (150 * W, 235 + 150 * W * 465 / (450 * W)); d.stroke([a, far(a, (490 * W, 0), -150)], lo=0)
    @add('L')
    def _(d): v(d, 0); bar(d, 0, 375 * W, d.w / 2)
    @add('M')
    def _(d): v(d, 0); v(d, 660 * W); d.stroke([(-20, CAP + 28), (330 * W, 150), (660 * W + 20, CAP + 28)], hi=CAP)
    @add('N')
    def _(d): v(d, 0); v(d, 520 * W); d.stroke([far((520 * W, 0), (0, CAP), CAP + 100), far((0, CAP), (520 * W, 0), -100)], lo=0, hi=CAP)
    @add('O')
    def _(d): d.arc(330 * W, CAP / 2, 330 * W, CAP / 2 - d.w / 2 + OV)
    @add('P')
    def _(d): v(d, 0); bowl(d, 420 * W, 305, CAP - d.w / 2, 195 * W)
    @add('Q')
    def _(d): g['O'](d); d.line((390 * W, 190), (640 * W, -45))
    @add('R')
    def _(d): v(d, 0); bowl(d, 410 * W, 325, CAP - d.w / 2, 187 * W); d.stroke([(225 * W, 325), far((225 * W, 325), (445 * W, 0), -120)], lo=0)
    def ess(d, x, lo, hi, cut):
        m = (lo + hi) / 2 + 8; q = o.square; r = x / 2; t = (hi - m) / 2; b = (m - lo) / 2
        d.stroke([(x * 0.96, hi - cut), ((x * 0.86, hi - cut * 0.35), (r + r * 0.45, hi), (r, hi)), ((r - r * q, hi), (x * 0.03, hi - t + t * q), (x * 0.03, hi - t)),
                  ((x * 0.03, m + t * 0.25), (r * 0.62, m + t * 0.1), (r, m)), ((r * 1.42, m - b * 0.1), (x, m - b * 0.25), (x, lo + b)),
                  ((x, lo + b - b * q), (r + r * q, lo), (r, lo)), ((r - r * 0.5, lo), (x * 0.1, lo + cut * 0.35), (0, lo + cut))])
    @add('S')
    def _(d): h = d.w / 2; ess(d, 420 * W, h - OV, CAP - h + OV, 125)
    @add('T')
    def _(d): v(d, 255 * W); bar(d, 0, 510 * W, CAP - d.w / 2)
    def cup(d, x, top, base, r): d.stroke([(0, top), (0, base + r), ((0, base + r - r * o.square), (x / 2 - x / 2 * o.square, base), (x / 2, base)), ((x / 2 + x / 2 * o.square, base), (x, base + r - r * o.square), (x, base + r)), (x, top)])
    @add('U')
    def _(d): cup(d, 490 * W, CAP, d.w / 2 - OV, 235)
    @add('V')
    def _(d): zig(d, [(0, CAP), (285 * W, 0), (570 * W, CAP)], 0, CAP)
    @add('W')
    def _(d): zig(d, [(0, CAP), (205 * W, 0), (425 * W, CAP), (645 * W, 0), (850 * W, CAP)], 0, CAP)
    @add('X')
    def _(d):
        for a, b in (((0, 0), (510 * W, CAP)), ((510 * W, 0), (0, CAP))): d.stroke([far(b, a, -120), far(a, b, CAP + 120)], lo=0, hi=CAP)
    @add('Y')
    def _(d): m = (270 * W, 300); d.line((m[0], 0), (m[0], 320)); d.stroke([far(m, (0, CAP), CAP + 120), m, far(m, (540 * W, CAP), CAP + 120)], hi=CAP)
    @add('Z')
    def _(d): h = d.w / 2; bar(d, 0, 470 * W, CAP - h); bar(d, 0, 480 * W, h); d.stroke([(h * 1.2, h), (470 * W - h * 1.2, CAP - h)], lo=0, hi=CAP)

    # lowercase: one bowl, one arch, used everywhere
    R = 222 * W
    def ring(d, cx=None): d.arc(R if cx is None else cx, XH / 2, R, XH / 2 - d.w / 2 + OV)
    def arch(d, x0, x1, top=None):
        t = (top or XH) - d.w / 2 + OV; r = (x1 - x0) / 2; k = o.square
        d.stroke([(x0, t - 210), ((x0, t - 210 + 210 * k), (x0 + r - r * k, t), (x0 + r, t)), ((x0 + r + r * k, t), (x1, t - 190 + 190 * k), (x1, t - 190)), (x1, 0)])
    @add('a')
    def _(d):
        if not o.humanist: ring(d); v(d, 2 * R, 0, XH); return
        h = d.w / 2; x = 1.84 * R; t = XH - h + OV; b = h - OV; m = XH * 0.56; k = o.square; ry = (m - b) / 2; rx = 0.95 * R
        d.stroke([(x, 0), (x, t - 150), ((x, t - 55), (x - 0.34 * R, t), (0.98 * R, t)), ((0.64 * R, t), (0.38 * R, t - 18), (0.18 * R, t - 55))])
        d.stroke([(x, m), (rx, m), ((rx - rx * k, m), (0, b + ry + ry * k), (0, b + ry)), ((0, b + ry - ry * k), (rx - rx * k, b), (rx, b)), ((rx + 0.45 * R, b), (x - 0.12 * R, b + 38), (x, b + 100))])
    @add('b')
    def _(d): ring(d); d.stem(0, 0, CAP)
    @add('c')
    def _(d): d.arc(R, XH / 2, R, XH / 2 - d.w / 2 + OV, 48, 312)
    @add('d')
    def _(d): ring(d); d.stem(2 * R, 0, CAP)
    @add('e')
    def _(d): y = XH / 2 + 4; d.arc(R, XH / 2, R, XH / 2 - d.w / 2 + OV, 0, 322 if o.humanist else 316); bar(d, 0, 2 * R + d.w / 2, y - d.w * 0.12)
    @add('f')
    def _(d): x = 95 * W; t = CAP + 20 - d.w / 2; d.stroke([(x, 0), (x, t - 140), ((x, t - 50), (x + 45, t), (x + 125 * W, t)), (x + 175 * W, t)]); bar(d, 0, 260 * W, XH - d.w / 2)
    @add('g')
    def _(d): ring(d); hook(d, 2 * R, XH, 0.94 * R, DESC + d.w / 2 - OV)
    @add('h')
    def _(d): d.stem(0, 0, CAP); arch(d, 0, 410 * W)
    @add('i')
    def _(d): d.stem(0, 0, XH); d.dot(0, 655)
    @add('j')
    def _(d): d.stroke([(100, XH), (100, -70), ((100, -150), (60, DESC + d.w / 2), (-30, DESC + d.w / 2)), (-60, DESC + d.w / 2)]); d.dot(100, 655)
    @add('k')
    def _(d): d.stem(0, 0, CAP); d.stroke([(0, 160), far((0, 160), (350 * W, XH), XH + 120)], hi=XH); a = (125 * W, 160 + 125 / 350 * (XH - 160)); d.stroke([a, far(a, (390 * W, 0), -120)], lo=0)
    @add('l')
    def _(d):
        if not o.humanist: v(d, 0); return
        h = d.w / 2
        d.stroke([(0, CAP - 70), (0, h + 100), ((0, h + 30), (34, h), (96, h)), (122, h)])
        d.stem(0, CAP - 140, CAP)
    @add('m')
    def _(d): d.stem(0, 0, XH); arch(d, 0, 350 * W); arch(d, 350 * W, 700 * W)
    @add('n')
    def _(d): d.stem(0, 0, XH); arch(d, 0, 410 * W)
    @add('o')
    def _(d): ring(d)
    @add('p')
    def _(d): ring(d); d.stem(0, DESC, XH)
    @add('q')
    def _(d): ring(d); v(d, 2 * R, DESC, XH)
    @add('r')
    def _(d): d.stem(0, 0, XH); t = XH - d.w / 2 + OV; d.stroke([(0, t - 210), ((0, t - 80), (90 * W, t), (190 * W, t)), (240 * W, t)])
    @add('s')
    def _(d): h = d.w / 2; ess(d, 330 * W, h - OV, XH - h + OV, 88)
    @add('t')
    def _(d): x = 95 * W; b = d.w / 2; d.stroke([(x, 640), (x, b + 130), ((x, b + 45), (x + 45, b), (x + 120 * W, b)), (x + 170 * W, b)]); bar(d, 0, 255 * W, XH - d.w / 2)
    @add('u')
    def _(d):
        x = 410 * W; b = d.w / 2 - OV; k = o.square; r = x / 2; v(d, x, 0, XH)
        d.stroke([(0, XH), (0, b + 190), ((0, b + 190 - 190 * k), (r - r * k, b), (r, b)), ((r + r * k, b), (x, b + 210 - 210 * k), (x, b + 210))])
    @add('v')
    def _(d): zig(d, [(0, XH), (215 * W, 0), (430 * W, XH)], 0, XH)
    @add('w')
    def _(d): zig(d, [(0, XH), (165 * W, 0), (335 * W, XH), (505 * W, 0), (670 * W, XH)], 0, XH)
    @add('x')
    def _(d):
        for a, b in (((0, 0), (400 * W, XH)), ((400 * W, 0), (0, XH))): d.stroke([far(b, a, -120), far(a, b, XH + 120)], lo=0, hi=XH)
    @add('y')
    def _(d): m = (215 * W, 0); e = (430 * W, XH); d.stroke([far(m, (0, XH), XH + 120), m], hi=XH); d.stroke([far(e, m, DESC - 100), far(m, e, XH + 120)], lo=DESC, hi=XH)
    @add('z')
    def _(d): h = d.w / 2; bar(d, 0, 370 * W, XH - h); bar(d, 0, 380 * W, h); d.stroke([(h * 1.3, h), (370 * W - h * 1.3, XH - h)], lo=0, hi=XH)

    # figures
    @add('0')
    def _(d): d.arc(230 * W, CAP / 2, 230 * W, CAP / 2 - d.w / 2 + OV)
    @add('1')
    def _(d): v(d, 190 * W); d.stroke([(190 * W, CAP - d.w * 0.35), (0, CAP - 165)], hi=CAP)
    @add('2')
    def _(d):
        h = d.w / 2; t = CAP - h + OV; x = 410 * W; r = x / 2; k = o.square
        d.stroke([(5, t - 165), ((20, t - 60), (r - r * 0.6, t), (r, t)), ((r + r * k, t), (x, t - 185 + 185 * k), (x, t - 185)), ((x, t - 330), (x * 0.72, t - 400), (h * 0.9, h))]); bar(d, 0, 440 * W, h)
    @add('3')
    def _(d):
        h = d.w / 2; t = CAP - h + OV; b = h - OV; m = 375; x = 420 * W; r = x * 0.48; k = o.square; u = (t - m) / 2; l = (m - b) / 2
        d.stroke([(10, t - 125), ((40, t - 45), (r * 0.6, t), (r, t)), ((r + r * k, t), (x * 0.95, m + u + u * k), (x * 0.95, m + u)), ((x * 0.95, m + u - u * k), (r + r * k, m), (r, m)), (r * 0.7, m)])
        d.stroke([(r * 0.7, m), (r, m), ((r + r * k * 1.1, m), (x, m - l + l * k), (x, m - l)), ((x, b + l - l * k), (r + r * k, b), (r, b)), ((r * 0.5, b), (25, b + 50), (0, b + 135))])
    @add('4')
    def _(d): x = 345 * W; v(d, x); bar(d, 0, 480 * W, 165); d.stroke([(d.w * 0.66, 165), far((d.w * 0.66, 165), (x - d.w * 0.12, CAP), CAP + 80)], lo=165 - d.w / 2, hi=CAP)
    @add('5')
    def _(d):
        h = d.w / 2; b = h - OV; x = 420 * W; m = 440; l = (m - b) / 2; r = x / 2; k = o.square
        bar(d, 45 * W, 390 * W, CAP - h); d.stroke([(50 * W, CAP), (28 * W, 345)])
        d.stroke([(28 * W, 370), ((90 * W, 420), (r * 0.8, m), (r, m)), ((r + r * k, m), (x, m - l + l * k), (x, m - l)), ((x, b + l - l * k), (r + r * k, b), (r, b)), ((r * 0.5, b), (25, b + 45), (0, b + 120))])
    def six(d, f):
        h = d.w / 2; ry = 215; q = lambda x, y: f((x, y)); k = o.square; c = h - OV + ry; r = 222 * W
        pts = [(2 * r, c), ((2 * r, c + ry * k), (r + r * k, c + ry), (r, c + ry)), ((r - r * k, c + ry), (0, c + ry * k), (0, c)), ((0, c - ry * k), (r - r * k, c - ry), (r, c - ry)), ((r + r * k, c - ry), (2 * r, c - ry * k), (2 * r, c))]
        mp = lambda m: tuple(q(*z) for z in m) if isinstance(m[0], tuple) else q(*m)
        d.stroke([mp(m) for m in pts], closed=True)
        d.stroke([mp(m) for m in [(0, c), ((0, c + 170), (90 * W, c + 330), (250 * W, CAP + 60))]], lo=0, hi=CAP)
    @add('6')
    def _(d): six(d, lambda p: p)
    @add('9')
    def _(d): six(d, lambda p: (444 * W - p[0], CAP - p[1]))
    @add('7')
    def _(d): h = d.w / 2; x = 430 * W; bar(d, 0, x, CAP - h); a = (x - h * 1.1, CAP - h); d.stroke([a, far(a, (125 * W, 0), -120)], lo=0, hi=CAP)
    @add('8')
    def _(d): h = d.w / 2; m = 375; d.arc(215 * W, (m + CAP - h + OV) / 2, 185 * W, (CAP - h + OV - m) / 2); d.arc(215 * W, (m + h - OV) / 2, 215 * W, (m - h + OV) / 2)

    # marks
    dr = lambda d: d.w * 0.62
    g['.'] = lambda d: d.dot(0, dr(d))
    def comma(d, x, y): d.dot(x, y); d.stroke([(x + d.w * 0.32, y), (x - d.w * 0.35, y - d.w * 1.7)], w=d.w * 0.6)
    g[','] = lambda d: comma(d, 0, dr(d))
    g[':'] = lambda d: (d.dot(0, dr(d)), d.dot(0, XH - dr(d)))
    g[';'] = lambda d: (comma(d, 0, dr(d)), d.dot(0, XH - dr(d)))
    g['!'] = lambda d: (v(d, 0, 210), d.dot(0, dr(d)))
    @add('?')
    def _(d): t = CAP - d.w / 2 + OV; x = 350 * W; d.stroke([(0, t - 135), ((25, t - 45), (90 * W, t), (175 * W, t)), ((290 * W, t), (x, t - 75), (x, t - 170)), ((x, t - 310), (175 * W, t - 290), (175 * W, 210))]); d.dot(175 * W, dr(d))
    g["'"] = lambda d: v(d, 0, 470)
    g['"'] = lambda d: (v(d, 0, 470), v(d, d.w * 1.9, 470))
    g['\u2019'] = lambda d: comma(d, 0, CAP - dr(d))
    g['\u201d'] = lambda d: (comma(d, 0, CAP - dr(d)), comma(d, d.w * 2, CAP - dr(d)))
    def turned(d, x): y = CAP - d.w * 1.7; d.dot(x, y); d.stroke([(x - d.w * 0.32, y), (x + d.w * 0.35, y + d.w * 1.7)], w=d.w * 0.6)
    g['\u2018'] = lambda d: turned(d, 0)
    g['\u201c'] = lambda d: (turned(d, 0), turned(d, d.w * 2))
    g['-'] = lambda d: bar(d, 0, 250 * W, 270)
    g['\u2013'] = lambda d: bar(d, 0, 420 * W, 270)
    g['\u2014'] = lambda d: bar(d, 0, 760 * W, 270)
    g['('] = lambda d: d.arc(330, 290, 330, 560, 135, 225)
    g[')'] = lambda d: d.arc(-330, 290, 330, 560, -45, 45)
    g['/'] = lambda d: d.stroke([(0, -150), (320 * W, 850)], lo=-60, hi=760)
    g['+'] = lambda d: (bar(d, 0, 430 * W, 330), v(d, 215 * W, 115, 545))
    g['='] = lambda d: (bar(d, 0, 430 * W, 235), bar(d, 0, 430 * W, 425))
    g['\u2022'] = lambda d: d.dot(0, 330, 115)
    g['\u00b7'] = lambda d: d.dot(0, 330)
    @add('$')
    def _(d): h = d.w / 2; ess(d, 410 * W, h + 15, CAP - h - 15, 115); d.line((205 * W, -75), (205 * W, 775), w=d.w * 0.72)
    @add('%')
    def _(d):
        q = d.w * 0.82
        d.arc(135 * W, 535, 135 * W, 165 - q / 2, w=q); d.arc(615 * W, 165, 135 * W, 165 - q / 2, w=q); d.stroke([far((165 * W, 0), (585 * W, CAP), -100), far((165 * W, 0), (585 * W, CAP), CAP + 100)], lo=0, hi=CAP, w=q)
    @add('&')
    def _(d):
        h = d.w / 2; t = CAP - h + OV; b = h - OV
        d.stroke([far((150 * W, 500), (560 * W, 0), -100), (190 * W, 451), ((120 * W, 535), (105 * W, 560), (105 * W, 600)), ((105 * W, 640), (150 * W, t), (220 * W, t)), ((290 * W, t), (335 * W, 645), (335 * W, 585)), ((335 * W, 440), (0, 430), (0, 200)), ((0, 80), (85 * W, b), (205 * W, b)), ((370 * W, b), (480 * W, 170), (500 * W, 350))], lo=-OV, hi=CAP + OV)
    return g


ACCENTS = {'\u0301': 'acute', '\u0300': 'grave', '\u0302': 'circ', '\u0308': 'dier', '\u0327': 'ced'}
def accent(d, kind, cx, y):
    q = d.w * 0.8
    if kind == 'acute': d.line((cx - 45, y), (cx + 70, y + 130), w=q)
    if kind == 'grave': d.line((cx + 45, y), (cx - 70, y + 130), w=q)
    if kind == 'circ': d.stroke([(cx - 110, y), (cx, y + 110), (cx + 110, y)], w=q)
    if kind == 'dier': d.dot(cx - 95, y + 60, d.w * .55); d.dot(cx + 95, y + 60, d.w * .55)
    if kind == 'ced': d.stroke([(cx, 20), (cx, -70), ((cx + 90, -70), (cx + 90, -185), (cx - 60, -175))], w=q * .8)
