"""Draws a spec in Pixelmator Pro with exact colours, outlined logos and smooth small curves.

Shared by every brand made with the /logo skill. A project's kit.py imports it and only describes its pages.
Sits on top of turing/pixelmator/pxm.py, which validates specs, writes the AppleScript and locks the app.
"""
import os
import re
import sys

sys.path.insert(0, os.path.expanduser("~/Documents/Josh/Code/turing/pixelmator"))
import pxm  # noqa: E402
import pxm_spec  # noqa: E402

FONT = "Crest-%s"            # a project can set pxkit.FONT to another family


# ---- pieces
def text(s, x, y, size, color="#000000", w="Regular", mid=False):
    """Left edge at x. y is the middle of the capitals, which Crest puts at the middle of its box."""
    t = {"type": "text", "text": s, "font": FONT % w, "size": size, "color": color, "cy": y}
    t.update({"cx": x} if mid else {"x": x - 3.5})
    return t


def box(x, y, w, h, fill=None, r=0, stroke=None, sw=0, name=None):
    b = {"type": "rounded_rectangle" if r else "rectangle", "x": round(x), "y": round(y), "width": round(w), "height": round(h)}   # fractions are ignored by the app
    if r:
        b["corner_radius"] = min(r, w / 2, h / 2)
    if fill:
        b["fill"] = fill
    if stroke:
        b.update(stroke=stroke, stroke_width=sw)
    if name:
        b["name"] = name
    return b


def oval(cx, cy, r, fill):
    return {"type": "ellipse", "x": round(cx - r), "y": round(cy - r), "width": round(2 * r), "height": round(2 * r), "fill": fill}


# ---- running Pixelmator
SCALE = r"""set name of L to "\1"
			set {px, py} to position of L
			set {pw, ph} to {width of L, height of L}
			set constrain proportions of L to false
			set width of L to pw * \4
			set height of L to ph * \4
			set position of L to {round (\2 + px * \4), round (\3 + py * \4)}"""


def finish_text(script, outline):
    """Pixelmator shifts colours set on text. Setting them as a style is exact. Logos get outlined letters."""
    def fix(m):
        rgb = re.search(r"set its color to (\{.*?\})", m[0])[1]
        extra = "\t\t\tset fill color of styles of L to %s\n" % rgb
        if outline:
            extra = "\t\t\tset keepName to name of L\n\t\t\tconvert into shape L\n\t\t\tset L to current layer\n" + extra \
                + "\t\t\tset name of L to keepName\n"
        return m[0] + extra
    script = re.sub(r'set name of L to "(\w+)\|([-\d.]+),([-\d.]+),([-\d.]+)"', SCALE, script)
    return re.sub(r"set L to make new text layer.*?(?=\t*on error m number n)", fix, script, flags=re.S)


def make(path, w, h, bg, layers, kinds=("png", "pxd"), outline=False, keep=False):
    """Build one document and export it. path has no extension. outline turns the letters into shapes."""
    out = [os.path.abspath(path + "." + k) for k in kinds]
    for p in out:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        if p.endswith("pxd") and os.path.exists(p):
            os.remove(p)
    spec = {"width": w, "height": h, "layers": layers, "export": out, "keep_open": keep}
    if bg:
        spec["background"] = bg
    spec = pxm_spec.validate_spec(spec)
    script = finish_text(pxm.build_script(spec, timeout=170, headless=not keep), outline)
    with pxm.build_lock("brand kit", wait=True):
        pxm.check_result(spec, pxm.run_applescript(script, timeout=170))
    pxm.check_exports(spec)
    print("ok", os.path.basename(path), len(layers), "layers", flush=True)


# ---- colour
def lum(h):
    v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    v = [c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4 for c in v]
    return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]


def contrast(a, b):
    a, b = sorted((lum(a), lum(b)))
    return (b + .05) / (a + .05)
