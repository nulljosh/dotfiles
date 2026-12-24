"""Builds the logo files and the brand kit pages in Pixelmator Pro.

    python kit.py              everything
    python kit.py logo type    only the pages whose name contains a word
    python kit.py --open       leave the documents open in Pixelmator
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "brand")
sys.path[:0] = [HERE, os.path.expanduser("~/.claude/skills/logo")]
from bird import bird  # noqa: E402
from pxkit import box, contrast, make, oval, text  # noqa: E402

NAME, TAG = "scold", "A flock of jays. Also a game studio."
BLUE, INK, GOLD, WHITE = "#1B5CFF", "#0B1533", "#FFCA30", "#FFFFFF"
MIST, SLATE, GO, STOP, DEEP = "#EEF2FB", "#5B6785", "#12B76A", "#F0384F", "#123FB8"
STOP_INK, LAMP_DOWN, ROW, FAINT = "#C81E37", "#E0A800", "#1A2547", "#7886B5"
W, H, M = 2400, 1500, 120


def jay(cx, cy, high, body=BLUE, eye=WHITE, base=INK, beak=GOLD):
    """The bird, centred on a point and `high` pixels tall."""
    s = high / 800
    return bird(cx - 536 * s, cy - 562 * s, 1024 * s, body, eye, base, beak)


def lockup(x, cy, high, word=INK, **c):
    """Bird and name side by side. The letters stand on the bird's collar."""
    size = high * 0.80
    return jay(x + high * .5088, cy, high, **c) + [text(NAME, x + high * 1.16, cy + high * .02, size, word, "Heavy")]


# ---- pages
def p_cover():
    return BLUE, jay(1755, 750, 1060, WHITE, BLUE, INK) + [
        text(NAME, M, 700, 340, WHITE, "Heavy"), text(TAG, M + 6, 930, 48, WHITE, "Semibold")]


def p_logo():
    L = [text("Logo", M, 150, 72, INK, "Heavy")]
    high, pad = 320, 82                                 # pad: one D-pad, the clear space
    wide = high * 3.36
    L += [box(M, 240, wide + 2 * pad, high + 2 * pad, MIST), box(M + pad, 240 + pad, wide, high, WHITE)] + lockup(M + pad, 240 + pad + high / 2, high)
    L += [text("A jay whose head is a light bulb and whose eye is a D-pad.", M, 800, 40, INK, "Semibold"),
          text("Keep one D-pad of space on every side, shown in grey.", M, 860, 32, SLATE),
          text("Under 48 pixels, use the app icon.", M, 908, 32, SLATE)]
    x = M
    for px in (200, 112, 64, 48):
        L += jay(x + px * .51, 1264 - px / 2, px) + [text(str(px), x + px * .51, 1320, 24, SLATE, mid=True)]
        x += px * 1.02 + 48
    for i, (bg, c, word) in enumerate([(MIST, dict(body=GO, beak=STOP), "New colours"), (DEEP, dict(body=BLUE, eye=DEEP), "Blue on blue"),
                                       (MIST, dict(beak=MIST), "Missing parts")]):
        x = 736 + i * 208
        L += [box(x, 1064, 192, 200, bg, 24)] + jay(x + 96, 1164, 136, **c)
        L += [text("\u00d7", x + 12, 1320, 32, STOP_INK, "Bold", True), text(word, x + 32, 1320, 24, SLATE)]
    tiles = [(BLUE, WHITE, BLUE, INK, GOLD, WHITE), (INK, BLUE, WHITE, WHITE, GOLD, WHITE),
             (GOLD, INK, GOLD, INK, WHITE, INK), (MIST, INK, MIST, INK, INK, INK)]
    for i, (bg, body, eye, base, beak, word) in enumerate(tiles):
        x, y = 1440 + (i % 2) * 480, i // 2 * 750
        L += [box(x, y, 480, 750, bg)] + jay(x + 240, y + 320, 300, body, eye, base, beak)
        L += [text(NAME, x + 240, y + 570, 104, word, "Heavy", True)]
    return WHITE, L


def p_colour():
    L, x = [], 0
    for name, c, w, ink, use in [("Jay", BLUE, 900, WHITE, "Lead with this one."), ("Night", INK, 520, WHITE, "Words and dark screens."),
                                 ("Lamp", GOLD, 500, INK, "The one thing to look at."), ("Mist", MIST, 480, INK, "Quiet panels.")]:
        rgb = " ".join(str(int(c[i:i + 2], 16)) for i in (1, 3, 5))
        L += [box(x, 0, w, 1080, c, name=name), text(name, x + 60, 150, 92, ink, "Heavy"), text(use, x + 62, 250, 32, ink),
              text(c, x + 62, 930, 44, ink, "Bold"), text("RGB " + rgb, x + 62, 990, 28, ink)]
        x += w
    L += [oval(740, 860, 90, GOLD), oval(1310, 860, 60, BLUE), oval(1810, 860, 60, INK)]
    for i, (name, c, sign, use) in enumerate([("Go", GO, "\u2713", "health, saved, online"), ("Stop", STOP, "\u00d7", "damage, delete, errors"),
                                              ("Slate", SLATE, "", "second-level words"), ("Deep jay", DEEP, "", "pressed buttons")]):
        x = M + i * 550
        L += [box(x, 1168, 128, 128, c, 24), text(name, x + 152, 1190, 40, INK, "Bold"), text(use, x + 152, 1236, 24, SLATE), text(c, x + 152, 1274, 24, INK, "Semibold")]
        L += [text(sign, x + 64, 1232, 80, INK, "Bold", True)] if sign else []
    pairs = [("white on Jay", WHITE, BLUE), ("white on Night", WHITE, INK), ("Night on Lamp", INK, GOLD), ("Night on Mist", INK, MIST), ("Slate on white", SLATE, WHITE)]
    L += [text("Go and Stop always carry their sign, because some players see them as the same colour.", M, 1368, 32, INK),
          text("Small words: " + ", ".join("%s %.1f" % (n, contrast(a, b)) for n, a, b in pairs) + ". The floor is 4.5.", M, 1416, 32, SLATE)]
    return WHITE, L


def p_type():
    L = [box(0, 0, 900, H, INK), text("Aa", M - 10, 480, 520, WHITE, "Heavy"), text("Crest", M, 880, 152, GOLD, "Heavy"),
         text("Our own typeface, drawn from scratch.", M, 1024, 32, WHITE), text("Tall lowercase, squarish rounds.", M, 1072, 32, WHITE),
         text("Its dots are the centre of the D-pad.", M, 1120, 32, WHITE)]
    y = 170
    for w in ("Heavy", "Bold", "Semibold", "Regular"):
        L += [text("Press start", 1020, y, 152, INK, w), text(w, 2060, y, 32, SLATE)]
        y += 168
    for i, s in enumerate(["ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz", "0123456789 & @ ? ! $ % # * + = ( )"]):
        L += [text(s, 1020, 880 + i * 88, 64, BLUE if i == 2 else INK, "Semibold")]
    for i, (z, w, use) in enumerate([(72, "Heavy", "Titles"), (40, "Bold", "Buttons"), (32, "Regular", "Reading"), (24, "Regular", "Labels")]):
        x = 1020 + (0, 440, 730, 970)[i]
        L += [text(use, x, 1220, z, INK, w), text(w + " " + str(z), x, 1296, 24, SLATE)]
    L += [text("The raccoons have three minutes, one shopping cart and no plan.", 1020, 1380, 32, INK)]
    return WHITE, L


def button(x, y, w, s, bg, fg, stroke=None, ring=None, h=96, size=40):
    """A stroke sits inside the box. A ring is the focus mark: 6 thick with a 6 gap."""
    L = [box(x - 9, y - 9, w + 18, h + 18, None, 33, ring, 6)] if ring else []
    L += [box(x + 3, y + 3, w - 6, h - 6, bg, 21, stroke, 6)] if stroke else [box(x, y, w, h, bg, 24)]
    return L + [text(s, x + w / 2, y + h / 2, size, fg, "Bold", True)]


def pad(cx, cy, r, body, dot):
    a = r * .36
    return [box(cx - a, cy - r, 2 * a, 2 * r, body, r * .16), box(cx - r, cy - a, 2 * r, 2 * a, body, r * .16), oval(cx, cy, r * .2, dot)]


def heart(cx, cy, high, full=True):
    """Two circles over a point made by two bigger ones. An empty life is an outline, never only a darker colour."""
    s = high / 780
    e = lambda op, x, y, r: {"op": op, "shape": "ellipse", "x": x - r, "y": y - r, "width": 2 * r, "height": 2 * r}
    L = {"type": "cutout", "name": "Heart|%r,%r,%r" % (round(cx - 512 * s, 2), round(cy - 510 * s, 2), round(s, 5)), "ops": [
        e("add", 675, 340, 583), e("intersect", 349, 340, 583), {"op": "intersect", "shape": "rectangle", "x": 0, "y": 340, "width": 1024, "height": 684},
        e("add", 312, 340, 220), e("add", 712, 340, 220)]}
    L.update({"fill": STOP} if full else {"stroke": FAINT, "stroke_width": 4})
    return [L]


def p_system():
    L = [text("Game screens", M, 150, 72, INK, "Heavy")]
    lab = lambda s, x, y: [text(s, x, y, 32, SLATE, "Semibold")]
    L += lab("Buttons", M, 272) + button(M, 312, 328, "Play", BLUE, WHITE) + button(M + 352, 312, 328, "Continue", GOLD, INK)
    L += button(M, 432, 328, "Settings", WHITE, INK, INK) + button(M + 352, 432, 328, "Quit", MIST, STOP_INK)
    L += lab("Prompts", M, 616) + pad(M + 56, 712, 56, INK, WHITE)
    for i, (s, c, f) in enumerate([("A", GO, INK), ("B", STOP, INK), ("X", BLUE, WHITE), ("Y", GOLD, INK)]):
        L += [oval(M + 208 + i * 136, 712, 56, c), text(s, M + 208 + i * 136, 712, 56, f, "Heavy", True)]
    L += [text("Xbox shown. Always match the player's controller.", M, 808, 24, SLATE)]
    L += lab("Spacing", M, 912)
    x = M
    for v in (8, 16, 24, 32, 48, 64, 96):
        L += [box(x, 1048 - v, v, v, BLUE), text(str(v), x + v / 2, 1080, 24, SLATE, mid=True)]
        x += v + 48
    L += lab("Corners", M, 1184)
    for i, v in enumerate((8, 24, 48, 76)):
        L += [box(M + i * 176, 1224, 152, 152, MIST, v), text("Pill" if v == 76 else str(v), M + 76 + i * 176, 1300, 32, INK, "Bold", True)]
    # A 1920 by 1080 screen at 69 percent, using only the parts on this page.
    X, Y, w, h = 960, 240, 1320, 744
    L += [box(X, Y, w, h, INK, 24)]
    for i in range(4):
        L += heart(X + 72 + i * 56, Y + 64, 40, i < 3)
    L += [oval(X + w - 176, Y + 64, 20, GOLD), text("1,024", X + w - 144, Y + 64, 40, WHITE, "Bold")]
    L += jay(X + w / 2, Y + 184, 192, BLUE, WHITE, WHITE) + [text("Game paused", X + w / 2, Y + 344, 72, WHITE, "Heavy", True)]
    for i, s in enumerate(["Keep playing", "Controls", "Save and quit"]):
        L += button(X + 420, Y + 424 + i * 96, 480, s, GOLD if i == 0 else ROW, INK if i == 0 else WHITE, ring=WHITE if i == 0 else None, h=72, size=32)
    L += [oval(X + 72, Y + h - 56, 24, GO), text("A", X + 72, Y + h - 56, 32, INK, "Heavy", True), text("Choose", X + 112, Y + h - 56, 32, WHITE, "Semibold")]
    L += lab("States", X, 1072)
    for i, (name, a) in enumerate([("Normal", (BLUE, WHITE)), ("Chosen", (BLUE, WHITE, None, INK)), ("Pressed", (DEEP, WHITE)), ("Not yet", (MIST, SLATE))]):
        L += button(X + i * 336, 1112, 312, "Play" if i < 3 else "Locked", *a) + [text(name, X + i * 336, 1248, 24, SLATE)]
    L += [text("The chosen button gets a ring as well as a colour. Lives are hearts, coins are circles.", X, 1328, 32, INK),
          text("Nothing on screen is told by colour alone.", X, 1376, 32, SLATE)]
    return WHITE, L


def p_use():
    L = [text("Out in the world", M, 150, 72, INK, "Heavy")]
    L += [box(M, 260, 1240, 698, INK, 40)] + jay(M + 620, 545, 360, BLUE, WHITE, WHITE) + [text(NAME, M + 620, 825, 110, WHITE, "Heavy", True)]
    L += [text("Before every game", M, 1005, 32, SLATE, "Semibold")]
    L += [box(1440, 260, 330, 330, BLUE, 74)] + jay(1605, 425, 212, WHITE, BLUE, INK) + [text("App icon", 1440, 640, 32, SLATE, "Semibold")]
    L += [oval(2115, 425, 165, GOLD)] + jay(2115, 425, 200, INK, GOLD, INK, WHITE) + [text("Sticker", 1950, 640, 32, SLATE, "Semibold")]
    L += [box(1440, 720, 840, 238, BLUE, 40)] + lockup(1500, 839, 120, WHITE, body=WHITE, eye=BLUE, base=INK)
    L += [text("Three games in,", 1960, 816, 32, WHITE, "Semibold"), text("no regrets.", 1960, 860, 32, WHITE, "Semibold"), text("Banner", 1440, 1005, 32, SLATE, "Semibold")]
    for i, (s, bg, fg) in enumerate([("Ringtails", GOLD, INK), ("Lantern Jack", INK, WHITE), ("Vancouver Vice", BLUE, WHITE)]):
        x = M + i * 730
        L += [box(x, 1090, 700, 250, bg, 40), text(s, x + 50, 1190, 72, fg, "Heavy"), text("a " + NAME + " game", x + 52, 1270, 32, fg, "Semibold")]
    L += [text("The name goes under every title the same way.", M, 1390, 32, SLATE, "Semibold")]
    return WHITE, L


PAGES = {"1-cover": p_cover, "2-logo": p_logo, "3-colour": p_colour, "4-type": p_type, "5-screens": p_system, "6-in-use": p_use}


def logos():
    k = ("png", "svg", "pxd")
    yield "logo/mark", 1024, 1024, None, jay(512, 512, 880), k
    yield "logo/mark-on-dark", 1024, 1024, None, jay(512, 512, 880, BLUE, WHITE, WHITE), k
    yield "logo/mark-one-colour", 1024, 1024, None, jay(512, 512, 880, INK, WHITE, INK, INK), k
    yield "logo/icon", 1024, 1024, BLUE, jay(500, 512, 660, WHITE, BLUE, INK), k
    yield "logo/logo", 2850, 1024, None, lockup(80, 512, 800), k
    yield "logo/logo-on-dark", 2850, 1024, None, lockup(80, 512, 800, WHITE, body=BLUE, eye=WHITE, base=WHITE), k
    yield "logo/logo-stacked", 1400, 1500, None, jay(700, 520, 800) + [text(NAME, 700, 1210, 440, INK, "Heavy", True)], k


def main():
    words = [a for a in sys.argv[1:] if not a.startswith("-")]
    keep = "--open" in sys.argv
    want = lambda n: not words or any(w in n for w in words)
    for path, w, h, bg, layers, kinds in logos():
        if want(path):
            make(os.path.join(OUT, path), w, h, bg, layers, kinds, outline=True, keep=keep)
    for n, page in PAGES.items():
        if want("page/" + n):
            bg, layers = page()
            make(os.path.join(OUT, "kit", n), W, H, bg, layers, ("png", "pdf", "pxd"), keep=keep)
    pdfs = [os.path.join(OUT, "kit", n + ".pdf") for n in PAGES]
    if all(map(os.path.exists, pdfs)):
        from pypdf import PdfWriter
        out = PdfWriter()
        for p in pdfs:
            out.append(p)
        out.write(os.path.join(OUT, "kit", NAME + "-brand-kit.pdf"))
    icon = os.path.join(OUT, "logo/icon.png")
    if want("logo/icon"):
        for px in (512, 180, 32):
            subprocess.run(["sips", "-Z", str(px), icon, "--out", icon[:-4] + "-%d.png" % px], check=True, capture_output=True)


if __name__ == "__main__":
    main()
