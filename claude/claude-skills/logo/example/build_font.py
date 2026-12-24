"""Crest: a proportional sans drawn in code. San Francisco in spirit, no borrowed outlines.

    python build_font.py [out_dir]      needs fonttools, skia-pathops

Every letter is stems, squarish rounds and strokes with a flat cut. A weight is two numbers:
S, how thick the uprights are, and T, how thick the horizontals are.
"""
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import pathops
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from pathops import LineCap, LineJoin, Path, PathOp

FAMILY = "Crest"
WEIGHTS = {"Regular": (400, 84, 74), "Semibold": (600, 116, 98), "Bold": (700, 142, 116), "Heavy": (800, 180, 142)}
CAP, ASC, DESC, OV, K, BIG = 705, 745, -200, 10, 0.60, 4000


def poly(*pts):
    p = Path(); n = p.getPen(); n.moveTo(pts[0])
    for q in pts[1:]:
        n.lineTo(q)
    n.closePath()
    return p


def rect(x0, y0, x1, y1):
    return poly((x0, y0), (x1, y0), (x1, y1), (x0, y1))


def sup(x0, y0, x1, y1, k=K):
    """A squarish oval filling the box."""
    cx, cy, a, b = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 * k, (y1 - y0) / 2 * k
    p = Path(); n = p.getPen(); n.moveTo((x1, cy))
    n.curveTo((x1, cy + b), (cx + a, y1), (cx, y1)); n.curveTo((cx - a, y1), (x0, cy + b), (x0, cy))
    n.curveTo((x0, cy - b), (cx - a, y0), (cx, y0)); n.curveTo((cx + a, y0), (x1, cy - b), (x1, cy))
    n.closePath()
    return p


def op(kind, a, b):
    return pathops.op(a, b, kind, fix_winding=True)


def add(*ps):
    out = ps[0]
    for p in ps[1:]:
        out = op(PathOp.UNION, out, p)
    return out


def cut(a, *bs):
    for b in bs:
        a = op(PathOp.DIFFERENCE, a, b)
    return a


def keep(a, b):
    return op(PathOp.INTERSECTION, a, b)


def move(p, dx=0, dy=0, sx=1, sy=1):
    return p.transform(sx, 0, 0, sy, dx, dy)


def ring(x0, y0, x1, y1, s, t):
    return cut(sup(x0, y0, x1, y1), sup(x0 + s, y0 + t, x1 - s, y1 - t))


class Pen:
    """A centre line. Corners are quarter ovals: h() leaves flat and lands upright, v() the reverse."""

    def __init__(self, x, y):
        self.c, self.p = [("m", (x, y))], (x, y)

    def l(self, x, y):
        self.c.append(("l", (x, y))); self.p = (x, y); return self

    def h(self, x, y, k=K):
        a, b = self.p
        self.c.append(("c", (a + (x - a) * k, b), (x, y - (y - b) * k), (x, y))); self.p = (x, y); return self

    def v(self, x, y, k=K):
        a, b = self.p
        self.c.append(("c", (a, b + (y - b) * k), (x - (x - a) * k, y), (x, y))); self.p = (x, y); return self

    def b(self, c1, c2, e):
        self.c.append(("c", c1, c2, e)); self.p = e; return self

    def stroke(self, s, t):
        """Uprights come out s thick and horizontals t thick: stroke a squeezed line, then stretch it back."""
        f = t / s
        p = Path(); n = p.getPen()
        for kind, *pts in self.c:
            pts = [(x * f, y) for x, y in pts]
            {"m": n.moveTo, "l": n.lineTo, "c": n.curveTo}[kind](*pts)
        n.endPath()
        p.stroke(t, LineCap.BUTT_CAP, LineJoin.MITER_JOIN, 8)
        p.convertConicsToQuads()
        p.simplify(fix_winding=True)
        return move(p, sx=1 / f)


def diag(x0, y0, x1, y1, w):
    """A slanted stem whose flat ends are w wide, x given at its left edge."""
    return poly((x0, y0), (x0 + w, y0), (x1 + w, y1), (x1, y1))


def glyphs(S, T):
    g, e = {}, S - 84                                  # e: how far past Regular
    X = 526 + e * 0.22
    s, t, u = S, T, S * 1.07                           # u: capital stem
    tc = T * 1.06
    ls, lr, lv = 72 - e * 0.24, 42 - e * 0.13, 14 - e * 0.02   # side space: straight, round, slanted
    cs, cr = ls + 10, lr + 6
    J = 0.45 * s                                       # how far a counter tucks under a stem: thin joins

    def put(name, path, left, right, x0=0, x1=None):
        b = path.bounds
        x1 = b[2] if x1 is None else x1
        g[name] = (move(path, dx=left - x0), round(left + (x1 - x0) + right))

    # ---- lowercase
    wn, wo, wb = 462 + e * 0.80, 524 + e * 0.70, 520 + e * 0.70

    def arch(x0, x1, top, ss=s):
        r_o, r_i = min(300, X * 0.52), min(280, X * 0.52) - t * 0.55
        lo, hi = x0 + ss - J - ss * 0.55, top + OV
        outer = add(keep(sup(lo, hi - 2 * r_o, x1, hi), rect(-BIG, hi - r_o, BIG, BIG)), rect(lo, 0, x1, hi - r_o + 1))
        il, ih = x0 + ss - J, hi - t
        inner = add(keep(sup(il, ih - 2 * r_i, x1 - ss, ih), rect(-BIG, ih - r_i, BIG, BIG)),
                    rect(il, -9, x1 - ss, ih - r_i + 1))
        return keep(cut(outer, inner), rect(x0 + ss * 0.5, 0, BIG, BIG))

    n = add(rect(0, 0, s, X), arch(0, wn, X))
    put("n", n, ls, ls - 4)
    put("h", add(rect(0, 0, s, ASC), arch(0, wn, X)), ls, ls - 4)
    put("u", move(n, dx=wn, dy=X, sx=-1, sy=-1), ls - 4, ls)
    sm = s * 0.96
    a1 = wn * 0.93 + sm * 0.06
    put("m", add(rect(0, 0, sm, X), arch(0, a1, X, sm), arch(a1 - sm, 2 * a1 - sm, X, sm)), ls, ls - 4)
    wr = 268 + e * 0.62
    put("r", add(rect(0, 0, s, X), keep(arch(0, wn * 1.12, X), rect(0, X - t * 1.42, wr, BIG))), ls, lv + 4)
    put("o", ring(0, -OV, wo, X + OV, s, t), lr, lr)

    def bowl():
        o = sup(s * 0.12, -OV, wb, X + OV)
        return keep(cut(o, sup(s - J * 0.8, t - OV, wb - s, X + OV - t)), rect(s * 0.4, -BIG, BIG, BIG))

    put("b", add(rect(0, 0, s, ASC), bowl()), ls, lr)
    put("p", add(rect(0, DESC, s, X), bowl()), ls, lr)
    d = lambda q: move(q, dx=wb, sx=-1)
    put("d", d(add(rect(0, 0, s, ASC), bowl())), lr, ls)
    put("q", d(add(rect(0, DESC, s, X), bowl())), lr, ls)
    gl = wb - s / 2
    hook = Pen(gl, X).l(gl, DESC + 175).v(wb * 0.5, DESC + t / 2).h(s * 0.62, DESC + 175).stroke(s, t)
    hook = cut(hook, rect(-BIG, DESC + t + 26, wb * 0.45, 0))
    put("g", add(hook, d(bowl())), lr, ls)

    wc = 484 + e * 0.70
    put("c", cut(ring(0, -OV, wo, X + OV, s, t), rect(wo * 0.55, X * 0.335, BIG, X * 0.665),
                 rect(wc, -BIG, BIG, BIG)), lr, lr - 14)
    tb = t * 0.90
    yb = X * 0.52 - tb / 2
    put("e", add(cut(ring(0, -OV, wo, X + OV, s, t), rect(wo * 0.55, X * 0.30, BIG, yb + 2)),
                 rect(s * 0.6, yb, wo - s * 0.55, yb + tb)), lr, lr - 4)

    wa = 474 + e * 0.72
    ar, at = wa - s / 2, X + OV - t / 2
    top = Pen(ar, 0).l(ar, X * 0.66).v(wa * 0.50, at).h(s * 0.60, X * 0.58).stroke(s, t)
    top = cut(top, rect(-BIG, 0, wa * 0.42, X + OV - t - 34))
    ta, bm = t * 0.92, X * 0.575
    by0, by1 = -OV + ta / 2, bm - ta / 2
    ab = Pen(ar, by1).l(wa * 0.50, by1).h(s / 2, (by0 + by1) / 2).v(wa * 0.42, by0).h(ar + s * 0.12, by0 + X * 0.30)
    put("a", add(top, keep(ab.stroke(s, ta), rect(-BIG, -BIG, ar, BIG))), lr - 4, ls - 2)

    def ess(w, h, ss, tt, waist=0.52, open_=0.0):
        """S for any height."""
        lo, hi, m = -OV + tt / 2, h + OV - tt / 2, h * waist
        l1, r1, l0, r0 = ss * 0.5 + w * 0.025, w - ss * 0.56, ss * 0.56, w - ss * 0.5
        qt, qb = (hi + m) / 2 + tt * 0.10, (lo + m) / 2 - tt * 0.06
        c = w / 2
        sw = (qt - qb) * 0.62                          # one curve through the waist, so it cannot kink
        spine = Pen(c, hi).h(l1, qt).b((l1, qt - sw), (r0, qb + sw), (r0, qb)).v(c, lo)
        ta_ = keep(Pen(c - 1, hi).h(r1, qt).stroke(ss, tt), rect(-BIG, hi - tt / 2 - 34 + e * .16 - open_, BIG, BIG))
        tb_ = keep(Pen(c + 1, lo).h(l0, qb).stroke(ss, tt), rect(-BIG, -BIG, BIG, lo + tt / 2 + 34 - e * .16 + open_))
        return add(spine.stroke(ss, tt), ta_, tb_)

    put("s", ess(446 + e * 0.70, X, s * 0.98, t * 0.96), lr - 6, lr - 8)

    wf, fx = 300 + e * 0.62, 78 + s / 2
    put("f", add(Pen(fx, 0).l(fx, ASC - 150).v(fx + 150 + e * .2, ASC + 4 - t / 2).l(wf + 20, ASC + 4 - t / 2).stroke(s, t),
                 rect(0, X - t, wf, X)), lv, lv, 0, wf)
    wt = 312 + e * 0.60
    put("t", add(Pen(fx, X + 142).l(fx, 140).v(fx + 138 + e * .2, t / 2 - 4).l(wt, t / 2 - 4).stroke(s, t),
                 rect(0, X - t, wt, X)), lv, lv + 6, 0, wt)
    dr = s * 0.55 + 9                                   # round dots: the D-pad centre again
    dot = lambda cx, cy, r=dr: sup(cx - r, cy - r, cx + r, cy + r, 0.5523)
    dy = max(X + dr + 58, ASC - dr + 6)
    put("i", add(rect(0, 0, s, X), dot(s / 2, dy)), ls, ls, 0, s)
    put("l", rect(0, 0, s, ASC), ls, ls)
    put("j", add(Pen(s / 2, X).l(s / 2, DESC + 130).v(s / 2 - 118 - e * .2, DESC + t / 2)
                 .l(-60 - e * .35, DESC + t / 2).stroke(s, t), dot(s / 2, dy)), ls, ls, 0, s)

    def kay(h, stem, top, w):
        d1 = stem * 1.16
        yj = top * 0.34
        arm = diag(stem * 0.55, yj, w - d1 - 6, top, d1)
        leg = diag(w - d1 * 1.02, 0, w * 0.30 + stem * 0.10, top * 0.62, d1 * 1.02)
        cx = lambda y: stem * 0.55 + (w - d1 - 6 - stem * 0.55) * (y - yj) / (top - yj)
        leg = keep(leg, poly((cx(0) + d1 * .5, 0), (BIG, 0), (BIG, top), (cx(top) + d1 * .5, top)))
        return add(rect(0, 0, stem, h), keep(arm, rect(stem * 0.5, 0, BIG, BIG)), leg)

    put("k", kay(ASC, s, X, 460 + e * 0.95), ls, lv)

    def vee(w, h, d1):
        b = w / 2 - d1 / 2
        return add(diag(b, 0, 0, h, d1), diag(b, 0, w - d1, h, d1))

    dv = s * 1.10
    wv = 478 + e * 0.92
    put("v", vee(wv, X, dv), lv, lv)

    def dub(w, h, d1):
        a, c = w * 0.285 - d1 / 2, w / 2 - d1 / 2
        return add(diag(a, 0, 0, h, d1), diag(a, 0, c, h, d1), diag(w - a - d1, 0, c, h, d1), diag(w - a - d1, 0, w - d1, h, d1))

    put("w", dub(716 + e * 1.55, X, s * (1.04 - e * .0008)), lv, lv)
    dx = s * 1.18

    def ex(w, h, d1):
        return add(diag(0, 0, w - d1 - w * .02, h, d1), diag(w - d1, 0, w * .02, h, d1))

    put("x", ex(470 + e * 0.95, X, dx), lv, lv)

    def why(w, d1):
        c, dd = w / 2, DESC
        k = (w - d1 - (c - d1 / 2)) / X                 # slope of the long arm
        at_y = lambda y: c + k * y
        y0, end = dd * .42, dd + t / 2
        tail = Pen(at_y(X + 60), X + 60).l(at_y(y0), y0) \
            .b((at_y(y0 * 1.75), y0 * 1.75), (at_y(y0) - 62 - e * .2, end), (at_y(y0) - 140 - e * .35, end)) \
            .l(at_y(y0) - 186 - e * .55, end).stroke(d1 / 1.07, t)
        return add(keep(tail, rect(-BIG, -BIG, BIG, X)), diag(c - d1 / 2, 0, 0, X, d1))

    put("y", why(wv, dv), lv, lv, 0, wv)

    def zed(w, h, tt, d1):
        return add(rect(0, h - tt, w, h), rect(0, 0, w, tt), diag(0, tt * .9, w - d1, h - tt * .9, d1))

    put("z", zed(430 + e * 0.70, X, t, s * 1.26), lr - 8, lr - 8)

    # ---- capitals
    H = CAP
    wH = 560 + e * 0.72
    mid = H / 2 - tc / 2 + 6
    put("H", add(rect(0, 0, u, H), rect(wH - u, 0, wH, H), rect(0, mid, wH, mid + tc)), cs, cs)
    put("I", rect(0, 0, u, H), cs, cs)
    wE = 448 + e * 0.66
    put("E", add(rect(0, 0, u, H), rect(0, 0, wE, tc), rect(0, H - tc, wE, H), rect(0, mid, wE * .95, mid + tc)), cs, cr)
    put("F", add(rect(0, 0, u, H), rect(0, H - tc, wE - 8, H), rect(0, mid - 22, wE * .92, mid - 22 + tc)), cs, lv + 8)
    put("L", add(rect(0, 0, u, H), rect(0, 0, wE - 16, tc)), cs, lv + 10)
    wT = 540 + e * 0.78
    put("T", add(rect(wT / 2 - u / 2, 0, wT / 2 + u / 2, H), rect(0, H - tc, wT, H)), lv + 6, lv + 6)
    wO = 700 + e * 0.60
    O = ring(0, -OV, wO, H + OV, u, tc)
    put("O", O, cr, cr)
    put("Q", add(O, diag(wO * .86 - u * .30, -30, wO * .56, H * .26, u * 1.12)), cr, cr, 0, wO)
    C = cut(O, rect(wO * .55, H * .345, BIG, H * .655))
    put("C", keep(C, rect(-BIG, -BIG, wO - 14, BIG)), cr, cr - 10)
    yG = H * .52
    put("G", add(cut(O, rect(wO * .55, yG - 20, BIG, H * .655), rect(wO - 8, -BIG, BIG, BIG)), rect(wO - u - 8, H * .36, wO - 8, yG),
                 rect(wO * .52, yG - tc, wO - 8, yG)), cr, cs - 14, 0, wO - 8)

    def lobe(x1, y0, y1, r, ss=u, tt=tc):
        a, b = y0 + tt / 2, y1 - tt / 2
        xr = x1 - ss / 2
        return Pen(ss * .5, b).l(xr - r, b).h(xr, (a + b) / 2).v(xr - r, a).l(ss * .5, a).stroke(ss, tt)

    st = rect(0, 0, u, H)
    put("D", add(st, lobe(642 + e * .66, 0, H, 262)), cs, cr)
    wP = 540 + e * .70
    put("P", add(st, lobe(wP, H * .385, H, 158)), cs, cr - 16)
    put("R", add(st, lobe(wP + 6, H * .400, H, 155), diag(wP + 18 - u * 1.14, 0, wP * .46, H * .46, u * 1.14)), cs, lv + 8)
    yB = H * .525
    put("B", add(st, lobe(wP - 8, yB - tc / 2, H, 150, u * .97), lobe(wP + 24, 0, yB + tc / 2, 160)), cs, cr - 6)
    wU = 556 + e * .72
    a, b = u / 2, wU - u / 2
    put("U", Pen(a, H).l(a, 262).v(wU / 2, tc / 2 - OV).h(b, 262).l(b, H).stroke(u, tc), cs - 2, cs - 2)
    wJ = 468 + e * .74
    b = wJ - u / 2
    jay = Pen(b, H).l(b, 235).v(wJ / 2 - 6, tc / 2 - OV).h(u / 2, 235).stroke(u, tc)
    put("J", cut(jay, rect(-BIG, tc + 62, wJ * .45, BIG)), lr - 14, cs - 4)
    put("S", ess(572 + e * .74, H, u, tc, .515, 22), cr - 10, cr - 10)
    dA = u * 1.12
    wA = 648 + e * .86
    ap = dA * .60
    ybar = H * .215
    A = poly((0, 0), (dA, 0), (wA / 2, H - tc * .55 - dA * .55), (wA - dA, 0), (wA, 0), (wA / 2 + ap, H), (wA / 2 - ap, H))
    outer = poly((0, 0), (wA, 0), (wA / 2 + ap, H), (wA / 2 - ap, H))
    put("A", add(A, keep(outer, rect(0, ybar, BIG, ybar + tc * .92))), lv, lv)
    put("V", vee(wA - 6, H, dA), lv, lv)
    put("W", dub(950 + e * 1.75, H, u * (1.04 - e * .0008)), lv, lv)
    put("X", ex(628 + e * .95, H, u * 1.20), lv, lv)
    wY = 620 + e * .95
    c = wY / 2
    dY = u * 1.16
    put("Y", add(rect(c - u / 2, 0, c + u / 2, H * .42),
                 poly((0, H), (dY, H), (c, H * .42 + u * .72), (wY - dY, H), (wY, H), (c + u / 2, H * .34), (c - u / 2, H * .34))), lv, lv)
    put("Z", zed(560 + e * .76, H, tc, u * 1.30), cr - 14, cr - 14)
    put("K", kay(H, u, H, 600 + e * 1.0), cs, lv)
    dN = u * 1.10
    wN = 580 + e * .80
    put("N", add(rect(0, 0, u, H), rect(wN - u, 0, wN, H), diag(wN - dN, 0, 0, H, dN)), cs, cs)
    wM = 706 + e * 1.15
    dM = u * 1.02
    put("M", add(rect(0, 0, u, H), rect(wM - u, 0, wM, H),
                 poly((0, H), (dM * 1.12, H), (wM / 2, H * .24 + dM * .5), (wM - dM * 1.12, H), (wM, H),
                      (wM / 2 + dM * .46, H * .08), (wM / 2 - dM * .46, H * .08))), cs, cs)

    # ---- figures
    q, tq = s * 1.02, t * 1.02
    w0 = 560 + e * .62
    put("zero", ring(0, -OV, w0, H + OV, q, tq), lr, lr)
    w1 = 236 + e * .62
    put("one", add(rect(w1 - q, 0, w1, H), poly((0, H * .765 - tq * .25), (w1 - q * .5, H), (w1 - q * .5, H - tq * 1.38), (0, H * .765 - tq * 1.22))), lr, ls)
    w2 = 510 + e * .66
    two = Pen(q * .54, H * .66).v(w2 * .49, H + OV - tq / 2).h(w2 - q * .56, H * .715) \
        .b((w2 - q * .56, H * .52), (w2 * .62, H * .42), (q * .72, tq * .55)).stroke(q, tq)
    put("two", add(cut(two, rect(-BIG, -BIG, w2 * .40, H * .69), rect(-BIG, -BIG, BIG, 0)),
                   keep(two, poly((q * .3, 0), (BIG, 0), (BIG, H * .62), (w2 * .34, H * .5), (0, tq * .5), (0, 0))),
                   rect(0, 0, w2, tq)), lr - 4, lr - 4)

    def three(w):
        ym = H * .53
        r = w - q * .5
        hi, lo = H + OV - tq / 2, tq / 2 - OV
        up = Pen(q * .60, H * .72).v(w * .48, hi).h(r - 14, (hi + ym) / 2 + 4).v(w * .50, ym).l(w * .28, ym).stroke(q, tq)
        dn = Pen(w * .28, ym).l(w * .50, ym).h(r, (lo + ym) / 2 - 2).v(w * .49, lo).h(q * .5, H * .25).stroke(q, tq)
        return add(cut(up, rect(-BIG, ym + tq * .6, w * .42, H * .735)), cut(dn, rect(-BIG, H * .235, w * .42, ym - tq * .6)))

    put("three", three(528 + e * .64), lr - 4, lr - 2)
    w4, d4 = 560 + e * 1.02, q * (1.25 - e * .0016)
    y4 = H * .185
    sx = w4 * .80
    put("four", add(rect(sx - q, 0, sx, H), rect(0, y4, w4, y4 + tq),
                    keep(diag(0, y4 + tq * .3, sx - d4, H, d4), rect(0, y4, sx, H))), lv + 10, lv + 10)
    w5 = 522 + e * .64
    f5, t5 = w5 * .12, H * .640 - tq / 2
    r5 = Pen(w5 * .48, t5).h(w5 - q * .5, (t5 + tq / 2 - OV) / 2).v(w5 * .48, tq / 2 - OV).h(q * .5, H * .25).stroke(q, tq)
    n5 = keep(Pen(w5 * .48 + 1, t5).h(f5 + q * .30, H * .36).stroke(q, tq), rect(f5 - 4, H * .425, BIG, BIG))
    put("five", add(cut(r5, rect(-BIG, H * .225, w5 * .40, H * .45)), n5, rect(f5, H - tq, w5 * .93, H),
                    poly((f5, H), (f5 + q * .90, H), (f5 + q * .82, H * .425), (f5 - q * .06, H * .425))), lr - 4, lr - 2)
    w6 = 544 + e * .62
    h6 = H * .635
    six = add(ring(0, -OV, w6, h6, q, tq),
              cut(Pen(q / 2, h6 * .48).l(q / 2, H * .50).v(w6 * .52, H + OV - tq / 2).h(w6 - q * .62, H * .70).stroke(q, tq),
                  rect(w6 * .55, 0, BIG, H * .765)))
    put("six", six, lr, lr - 2)
    put("nine", move(six, dx=w6, dy=H, sx=-1, sy=-1), lr - 2, lr)
    w7 = 500 + e * .70
    put("seven", add(rect(0, H - tq, w7, H), diag(w7 * .20, 0, w7 - q * 1.14, H - tq * .9, q * 1.14)), lv + 8, lv + 2)
    w8 = 540 + e * .62
    ym = H * .53
    put("eight", add(ring(w8 * .035, ym - tq / 2, w8 * .965, H + OV, q * .97, tq * .96),
                     ring(0, -OV, w8, ym + tq / 2, q, tq * .98)), lr - 2, lr - 2)

    # ---- marks
    put("period", dot(dr, dr), lr, lr)
    comma = add(dot(dr, dr), poly((dr * .9, dr * .2), (dr * 2, dr * 1.0), (dr * 1.25, -dr * 1.45), (dr * .25, -dr * 1.45)))
    put("comma", comma, lr, lr, 0, 2 * dr)
    put("colon", add(dot(dr, dr), dot(dr, X - dr)), lr, lr)
    put("semicolon", add(comma, dot(dr, X - dr)), lr, lr, 0, 2 * dr)
    q1 = move(comma, dy=H - 2 * dr + 6)
    q0 = move(comma, dx=2 * dr, dy=H - dr * 1.45, sx=-1, sy=-1)
    gap = 2 * dr + 34
    put("quoteright", q1, lr - 6, lr - 6, 0, 2 * dr)
    put("quoteleft", q0, lr - 6, lr - 6, 0, 2 * dr)
    put("quotedblright", add(q1, move(q1, dx=gap)), lr - 6, lr - 6, 0, gap + 2 * dr)
    put("quotedblleft", add(q0, move(q0, dx=gap)), lr - 6, lr - 6, 0, gap + 2 * dr)
    tick = poly((0, H), (s, H), (s * .86, H - 250), (s * .14, H - 250))
    put("quotesingle", tick, lr, lr)
    put("quotedbl", add(tick, move(tick, dx=s + 62)), lr, lr)
    put("exclam", add(dot(dr, dr), poly((dr - s * .56, H), (dr + s * .56, H), (dr + s * .40, dr * 2 + 58), (dr - s * .40, dr * 2 + 58))), ls, ls)
    wq = 470 + e * .66
    qu = Pen(q * .54, H * .68).v(wq * .48, H + OV - tq / 2).h(wq - q * .54, H * .735) \
        .b((wq - q * .54, H * .52), (wq * .5, H * .54), (wq * .5, dr * 2 + 58)).stroke(q, tq)
    put("question", add(cut(qu, rect(-BIG, 0, wq * .36, H * .71)), dot(wq * .5, dr)), lr - 10, lr - 10)
    hy = X * .48
    put("hyphen", rect(0, hy - t / 2, 262 + e * .4, hy + t / 2), lr, lr)
    put("endash", rect(0, hy - t / 2, 500, hy + t / 2), lr, lr)
    put("emdash", rect(0, hy - t / 2, 900, hy + t / 2), lr, lr)
    put("underscore", rect(0, -110 - t * .4, 520, -110 + t * .4), 0, 0)
    put("periodcentered", dot(dr, H * .5), lr, lr)
    sl = diag(0, -70, 300, H + 50, s * .98)
    put("slash", sl, lv, lv)
    put("backslash", move(sl, dx=300 + s, sx=-1), lv, lv)
    put("bar", rect(0, -150, s * .9, 780), ls, ls)
    par = Pen(250 + e * .3, 800).b((s * .5 - 20, 620), (s * .5 - 20, 0), (250 + e * .3, -170)).stroke(s, t)
    par = keep(par, rect(-BIG, -150, BIG, 780))
    put("parenleft", par, lr + 6, lv + 8)
    put("parenright", move(par, sx=-1), lv + 8, lr + 6, par.bounds[2] * -1, -par.bounds[0])
    bk = add(rect(0, -150, s, 780), rect(0, -150, 215 + e * .5, -150 + t), rect(0, 780 - t, 215 + e * .5, 780))
    put("bracketleft", bk, ls, lv + 12)
    put("bracketright", move(bk, dx=bk.bounds[2], sx=-1), lv + 12, ls)
    m_ = 315
    br = Pen(270 + e * .5, 780 - t / 2).l(230 + e * .3, 780 - t / 2).h(118 + e * .2, 660).l(118 + e * .2, 430).v(20, m_) \
        .h(118 + e * .2, 200).l(118 + e * .2, -30).v(230 + e * .3, -150 + t / 2).l(270 + e * .5, -150 + t / 2).stroke(s, t)
    br = keep(br, rect(0, -150, BIG, 780))
    put("braceleft", br, lv + 6, lv + 12)
    put("braceright", move(br, dx=br.bounds[2], sx=-1), lv + 12, lv + 6)
    pw, py = 500 + e * .4, H * .49
    ho = rect(0, py - t / 2, pw, py + t / 2)
    put("plus", add(ho, rect(pw / 2 - s * .48, py - pw / 2, pw / 2 + s * .48, py + pw / 2)), lr, lr)
    gp = 62 + e * .5
    put("equal", add(rect(0, py + gp - t * .1, pw, py + gp + t * .85), rect(0, py - gp - t * .85, pw, py - gp + t * .1)), lr, lr)
    r2 = math.sqrt(.5)
    z = pw * .42
    k_ = s * .5
    mult = add(poly((k_ * r2 * 2, 0), (2 * z, 2 * z - k_ * r2 * 2), (2 * z - k_ * r2 * 2, 2 * z), (0, k_ * r2 * 2)),
               poly((2 * z - k_ * r2 * 2, 0), (2 * z, k_ * r2 * 2), (k_ * r2 * 2, 2 * z), (0, 2 * z - k_ * r2 * 2)))
    put("multiply", move(mult, dy=py - z), lr, lr)
    th = t * 1.12
    lt = poly((pw, py + pw * .44), (pw, py + pw * .44 - th), (pw * .24, py), (pw, py - pw * .44 + th), (pw, py - pw * .44),
              (0, py - th * .48), (0, py + th * .48))
    put("less", lt, lr, lr)
    put("greater", move(lt, dx=pw, sx=-1), lr, lr)
    star = None
    for i in range(3):
        an = math.pi / 6 + i * math.pi / 3
        vx, vy, hw, ln = math.cos(an), math.sin(an), t * .46, 160 + e * .25
        arm = poly(*[(180 + vx * a_ * ln - vy * b_ * hw, 540 + vy * a_ * ln + vx * b_ * hw) for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        star = arm if star is None else add(star, arm)
    put("asterisk", star, lr - 10, lr - 10, star.bounds[0])
    hs = s * .74
    wh = 590 + e * .7
    put("numbersign", add(rect(0, H * .60, wh, H * .60 + t * .8), rect(0, H * .29, wh, H * .29 + t * .8),
                          diag(wh * .14, 0, wh * .27, H, hs), diag(wh * .73 - hs * .9, 0, wh * .86 - hs * .9, H, hs)), lr - 8, lr - 8)
    ws, hs2 = 352 + e * .45, H * .48
    o1 = ring(0, 0, ws, hs2, s * .84, t * .84)
    put("percent", add(move(o1, dy=H - hs2 + 6), move(o1, dx=ws + 130 + e * .5, dy=-6),
                       diag(ws * .62, 0, ws * .62 + 280 - e * .2, H, s * .74)), lr, lr)
    S_ = ess(572 + e * .74, H, u, tc * .96, .515, 22)
    c = (572 + e * .74) / 2
    put("dollar", add(S_, rect(c - s * .36, H - tc * .5, c + s * .36, H + 92), rect(c - s * .36, -92, c + s * .36, tc * .5)), lr, lr)
    wm = 640 + e * .86
    amp = Pen(wm - q * .2, H * .44).b((wm * .90, H * .20), (wm * .68, tq / 2 - OV), (wm * .40, tq / 2 - OV)).h(q * .5, H * .235) \
        .b((q * .5, H * .40), (wm * .34, H * .47), (wm * .46, H * .56)).b((wm * .60, H * .66), (wm * .62, H * .74), (wm * .62, H * .79)) \
        .v(wm * .40, H + OV - tq / 2).h(wm * .185, H * .79).b((wm * .185, H * .68), (wm * .27, H * .60), (wm * .36, H * .49)) \
        .l(wm * .95, -120).stroke(q * .94, tq * .94)
    put("ampersand", keep(amp, rect(-BIG, -OV, BIG, BIG)), lr - 8, lv)
    wz = 880 + e * .7
    qa = s * .72
    at_ = cut(ring(0, -150, wz, 730, qa, t * .8), rect(wz * .62, -BIG, BIG, 120))
    ib = ring(wz * .27, 90, wz * .66, 490, qa * 1.05, t * .84)
    tl = Pen(wz * .66, 490).l(wz * .66, 210).v(wz * .79, 90 + t * .4).h(wz - qa / 2, 290).stroke(qa, t * .8)
    put("at", add(at_, ib, tl), lr, lr)
    put("asciicircum", poly((0, 420), (s * 1.1, 420), (210, 640 - t * .4), (420 - s * 1.1, 420), (420, 420), (210 + s * .5, H), (210 - s * .5, H)), lr, lr)
    put("asciitilde", Pen(20, py - 45).b((70, py + 95), (180, py + 80), (260, py)).b((340, py - 80), (450, py - 95), (500, py + 45)).stroke(t, t), lr, lr)
    put("grave", poly((0, H + 20), (s * 1.3, H + 20), (s * 1.3 + 70, H - 120), (s * .55 + 70, H - 120)), lr, lr)
    put("check", Pen(0, H * .40).l(H * .24, H * .16).l(H * .72, H * .80).stroke(s, s * .96), lr, lr)
    cc = keep(C, rect(-BIG, -BIG, wO - 14, BIG))
    put("copyright", add(ring(0, -OV, 760, H + OV + 30, s * .62, t * .62), move(cc, 380 - wO * .24, H * .27, .48, .48)), lr, lr)
    g["space"] = (Path(), round(232 - e * .25))
    nd = cut(rect(0, 0, 440, H), rect(60, 60, 380, H - 60))
    g[".notdef"] = (nd, 500)
    return g


UNI = {**{c: ord(c) for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"},
       **{n: 48 + i for i, n in enumerate("zero one two three four five six seven eight nine".split())},
       **dict(space=32, exclam=33, quotedbl=34, numbersign=35, dollar=36, percent=37, ampersand=38, quotesingle=39, parenleft=40,
              parenright=41, asterisk=42, plus=43, comma=44, hyphen=45, period=46, slash=47, colon=58, semicolon=59, less=60, equal=61,
              greater=62, question=63, at=64, bracketleft=91, backslash=92, bracketright=93, asciicircum=94, underscore=95, grave=96,
              braceleft=123, bar=124, braceright=125, asciitilde=126, copyright=169, periodcentered=183, multiply=215, check=0x2713, endash=0x2013,
              emdash=0x2014, quoteleft=0x2018, quoteright=0x2019, quotedblleft=0x201C, quotedblright=0x201D)}

KERN = """
@AA=[A]; @VV=[V W Y]; @TT=[T]; @lo=[a c d e g o q s]; @vy=[v w y]; @rf=[r f]; @LL=[L]; @PF=[P F]; @dot=[period comma];
@rd=[b e o p]; @qt=[quoteright quotedblright quotesingle quotedbl];
feature kern {
 pos @AA @VV -%(a)d; pos @VV @AA -%(a)d; pos @AA @TT -%(a)d; pos @TT @AA -%(a)d;
 pos @TT @lo -%(b)d; pos @TT @vy -%(c)d; pos @TT [m n p r u] -%(c)d; pos @VV @lo -%(c)d; pos @TT @dot -%(b)d; pos @VV @dot -%(b)d;
 pos @PF @dot -%(b)d; pos @PF @AA -%(c)d; pos @LL @VV -%(b)d; pos @LL @TT -%(b)d; pos @LL @vy -%(c)d; pos @LL @qt -%(b)d; pos @AA @qt -%(c)d;
 pos @rf @dot -%(c)d; pos @vy @dot -%(c)d; pos @rf @lo -%(d)d; pos @vy @lo -%(d)d; pos @rd @vy -%(d)d; pos @lo @vy -%(d)d; pos a @vy -%(d)d;
 pos i j 26; pos k @lo -%(d)d; pos K [O C G Q o e c] -%(c)d; pos [O D] @AA -%(d)d; pos [O D] @VV -%(d)d; pos @AA @vy -%(c)d; pos @AA [O C G Q] -%(d)d;
} kern;
"""


def build(style, out):
    wt, S, T = WEIGHTS[style]
    gs = glyphs(S, T)
    order = [".notdef", "space"] + sorted(n for n in gs if n not in (".notdef", "space"))
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap({UNI[n]: n for n in order if n in UNI} | {0xA0: "space"})
    gl, mt = {}, {}
    for n in order:
        p, adv = gs[n]
        pen = TTGlyphPen(None)
        p = Path(p)
        p.convertConicsToQuads()
        p.simplify(fix_winding=True)
        p.draw(Cu2QuPen(pen, 0.6, reverse_direction=False))
        gl[n] = pen.glyph()
        mt[n] = adv
    fb.setupGlyf(gl)
    fb.setupHorizontalMetrics({n: (mt[n], getattr(gl[n], "xMin", 0) or 0) for n in order})
    fb.setupHorizontalHeader(ascent=950, descent=-250)
    ps = f"{FAMILY}-{style}"
    rib = style in ("Regular", "Bold")
    fb.setupNameTable({"familyName": FAMILY if rib else f"{FAMILY} {style}", "styleName": style if rib else "Regular",
                       "uniqueFontIdentifier": f"1.000;{ps}", "fullName": f"{FAMILY} {style}", "psName": ps, "version": "Version 1.000",
                       "typographicFamily": FAMILY, "typographicSubfamily": style, "copyright": "Copyright 2026 Joshua Trommel"})
    fb.setupOS2(version=4, sTypoAscender=950, sTypoDescender=-250, sTypoLineGap=0, usWinAscent=950, usWinDescent=260, sxHeight=round(526 + (S - 84) * .22),
                sCapHeight=CAP, usWeightClass=wt, fsSelection=(0x20 if style == "Bold" else 0x40) | 0x80, achVendID="JAYB", fsType=0)
    fb.setupPost(underlinePosition=-110, underlineThickness=T)
    fb.font["head"].macStyle = 1 if style == "Bold" else 0
    k = 1 + (S - 84) / 300
    addOpenTypeFeaturesFromString(fb.font, KERN % dict(a=58 * k, b=70 * k, c=38 * k, d=12 * k))
    path = os.path.join(out, f"{ps}.ttf")
    fb.save(path)
    fb.font.flavor = "woff2"
    fb.font.save(path[:-3] + "woff2")
    return path


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "fonts"
    os.makedirs(out, exist_ok=True)
    with ProcessPoolExecutor(4) as pool:                # one weight per core
        for path in pool.map(build, WEIGHTS, [out] * len(WEIGHTS)):
            print(path)
