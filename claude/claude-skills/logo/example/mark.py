"""The Jaybulb Games bird: a blue jay whose head is a light bulb and whose eye is a D-pad.

bird(x, y, size) returns pxm.py layers. Everything is circles and boxes on a 1024 grid.
"""
import math

BLUE, INK, GOLD, WHITE = "#1B5CFF", "#0B1533", "#FFCA30", "#FFFFFF"


def bird(x=0, y=0, size=1024, body=BLUE, eye=WHITE, base=INK, beak=GOLD):
    s = size / 1024
    fit = "|%r,%r,%r" % (round(x, 2), round(y, 2), round(s, 5))   # kit.py scales the curves after drawing them full size

    def curve(op, shape, x0, y0, x1, y1):
        """Curves are always cut on the 1024 grid: selections snap to whole pixels, so small ones come out lumpy."""
        a, b, c, d = round(x0), round(y0), round(x1), round(y1)
        return {"op": op, "shape": shape, "x": a, "y": b, "width": c - a, "height": d - b}

    def box(op, shape, x0, y0, x1, y1):
        a, b, c, d = round(x + x0 * s), round(y + y0 * s), round(x + x1 * s), round(y + y1 * s)
        return {"op": op, "shape": shape, "x": a, "y": b, "width": max(1, c - a), "height": max(1, d - b)}

    def disc(op, cx, cy, r):
        return curve(op, "ellipse", cx - r, cy - r, cx + r, cy + r)

    def rect(op, x0, y0, x1, y1):
        return curve(op, "rectangle", x0, y0, x1, y1)

    def bar(name, x0, y0, x1, y1, r, fill):
        b = box("add", "rectangle", x0, y0, x1, y1)
        return {"type": "rounded_rectangle", "name": name, "x": b["x"], "y": b["y"], "width": b["width"],
                "height": b["height"], "corner_radius": round(min(r * s, b["height"] / 2, b["width"] / 2), 2),
                "fill": fill}

    hx, hy, r = 506, 452, 270            # head
    neck, f = 132, 120                   # half width of the neck, fillet radius
    dy = math.sqrt((r + f) ** 2 - (neck + f) ** 2)
    ty = hy + r / (r + f) * dy
    tx = r / (r + f) * (neck + f)
    layers = [
        {"type": "cutout", "name": "Beak" + fit, "fill": beak, "ops": [
            disc("add", 772, 462 + 92, 194), disc("intersect", 772, 462 - 92, 194)]},
        {"type": "cutout", "name": "Jay" + fit, "fill": body, "ops": [
            disc("add", hx - 75, hy + 130, 420),                 # crest: a big circle that kisses the forehead
            rect("intersect", 60, 60, hx + 135, hy + 46),
            disc("subtract", hx - 632, hy + 109, 371),           # sweeps the nape back in
            disc("add", hx, hy, r),
            rect("add", hx - tx, ty, hx + tx, hy + dy),
            disc("subtract", hx - neck - f, hy + dy, f),
            disc("subtract", hx + neck + f, hy + dy, f),
            rect("add", hx - neck, hy + dy - 2, hx + neck, hy + dy + 16)]},
        bar("D-pad up", 553, 309, 627, 515, 16, eye),
        bar("D-pad across", 487, 375, 693, 449, 16, eye),
    ]
    c = box("add", "ellipse", 569, 391, 611, 433)
    layers.append({"type": "ellipse", "name": "D-pad centre", "x": c["x"], "y": c["y"],
                   "width": c["width"], "height": c["height"], "fill": body})
    layers += [bar("Screw 1", 374, 784, 638, 834, 25, base), bar("Screw 2", 398, 852, 614, 902, 25, base),
               bar("Tip", 446, 920, 566, 962, 21, base)]
    return layers
