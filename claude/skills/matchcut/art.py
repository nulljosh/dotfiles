#!/usr/bin/env python3
"""Public domain pictures for the films. Cleveland Museum of Art, Open Access: only works marked CC0, asked for one at a time, as curl.
art.py add POOL N "query" ...   adds N flat, patterned works per query to the shared pool (POOL/<id>.jpg 900 px, POOL/pool.json), and redraws POOL/sheet-*.jpg
art.py skip POOL id ...   never use these again (a wall, half a face, dull)
art.py pick POOL DIR "#accent" [seed]   copies the 20 that suit a colour to DIR/art, dark to light for the opening, writes DIR/credits.md and prints their ids"""
import colorsys, io, json, os, random, shutil, subprocess, sys, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
cmd, P = sys.argv[1], sys.argv[2]; os.makedirs(P, exist_ok=True); J = P + "/pool.json"
pool = json.load(open(J)) if os.path.exists(J) else {}
M = P + "/marks.json"; marks = json.load(open(M)) if os.path.exists(M) else {"skip": [], "by": {}}   # apart from the pool, so a pick can run while an add does
save = lambda: json.dump(marks, open(M, "w"), indent=1)
def curl(*a): time.sleep(.15); return subprocess.run(["curl", "-sSf", "--retry", "2", *a], capture_output=True, check=True).stdout
def wall(c):   # a corner of plain grey is a studio wall, not the work
    v = np.asarray(c.resize((90, 90)), float) / 255
    return any(k.std((0, 1)).max() < .035 and (k.max(2) - k.min(2)).mean() < .09 for k in (v[:16, :16], v[:16, -16:], v[-16:, :16], v[-16:, -16:]))
def square(im, f, at=None):
    s = min(im.size) * f
    if at is None:
        g = np.asarray(im.convert("L").resize((im.width * 64 // min(im.size), im.height * 64 // min(im.size))), float); e = sum(np.abs(x) for x in np.gradient(g)); w = int(64 * f)
        b = max((e[y:y + w, x:x + w].mean(), x / g.shape[1], y / g.shape[0]) for y in range(4, max(5, g.shape[0] - w - 3), 3) for x in range(4, max(5, g.shape[1] - w - 3), 3)); at = b[1:]; square.busy = b[0]
    x, y = at[0] * im.width, at[1] * im.height; return im.crop((int(x), int(y), int(x + s), int(y + s))).resize((900, 900), Image.LANCZOS), at
if cmd == "add":
    n = int(sys.argv[3])
    for q in sys.argv[4:]:
        got = 0
        for x in json.loads(curl("-G", "https://openaccess-api.clevelandart.org/api/artworks/", "--data-urlencode", "q=" + q, "-d", "cc0=1&has_image=1&limit=40"))["data"]:
            i = str(x["id"]); im = x.get("images") or {}
            if got >= n: break
            if i in pool or x.get("share_license_status") != "CC0" or not im.get("web") or not im.get("print") or x["type"] in ("Photograph", "Sculpture", "Furniture and woodwork", "Metalwork", "Jewelry", "Manuscript"): continue
            try:
                c, at = square(Image.open(io.BytesIO(curl(im["web"]["url"]))).convert("RGB"), .6)
                v = np.asarray(c.resize((90, 90)), float) / 255; sat = float((v.max(2) - v.min(2)).mean())
                if square.busy < 6 or sat < .10 or not .12 < v.mean() < .85 or wall(c): continue
                c, _ = square(Image.open(io.BytesIO(curl(im["print"]["url"]))).convert("RGB"), .6, at)
            except (subprocess.CalledProcessError, OSError, ValueError): continue
            c.save("%s/%s.jpg" % (P, i), quality=88); got += 1; m = v.reshape(-1, 3); w = (m.max(1) - m.min(1)); mean = (m * w[:, None]).sum(0) / w.sum()
            pool[i] = {"title": x["title"].strip(), "date": x["creation_date"], "url": x["url"], "query": q, "light": round(float(v.mean()), 3), "sat": round(sat, 3), "hue": round(colorsys.rgb_to_hsv(*mean)[0], 3)}
        json.dump(pool, open(J, "w"), indent=1); print(q, got, flush=True)
    ids = list(pool); F = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 13)
    for k in range(0, len(ids), 96):
        S = Image.new("RGB", (16 * 122, 6 * 136), "white"); D = ImageDraw.Draw(S)
        for j, i in enumerate(ids[k:k + 96]): S.paste(Image.open("%s/%s.jpg" % (P, i)).resize((118, 118)), (j % 16 * 122, j // 16 * 136)); D.text((j % 16 * 122 + 2, j // 16 * 136 + 119), i, fill="black", font=F)
        S.save("%s/sheet-%d.jpg" % (P, k // 96))
    print(len(pool), "in the pool")
elif cmd == "skip":
    marks["skip"] = sorted({*marks["skip"], *sys.argv[3:]}); save(); print(len(set(pool) - set(marks["skip"])), "left to pick from")
else:
    app = os.path.basename(os.path.normpath(sys.argv[3])); marks["by"] = {i: a for i, a in marks.get("by", {}).items() if a != app}
    d, acc = sys.argv[3], sys.argv[4].lstrip("#"); rnd = random.Random(sys.argv[5] if len(sys.argv) > 5 else d)
    h = colorsys.rgb_to_hsv(*(int(acc[k:k + 2], 16) / 255 for k in (0, 2, 4)))[0]; off = lambda a, b: min(abs(a - b), 1 - abs(a - b))
    ids = [i for i in pool if i not in marks["skip"] and marks.setdefault("by", {}).get(i, app) == app]; score = lambda i: pool[i]["sat"] * 1.8 + rnd.random() * .35
    near = sorted((i for i in ids if off(pool[i]["hue"], h) < .09), key=score, reverse=True)[:6]; rest = sorted((i for i in ids if i not in near), key=score, reverse=True)[:20 - len(near)]
    L = sorted(near + rest, key=lambda i: pool[i]["light"]); rnd.shuffle(slow := L[4:]); art = slow[:13] + L[:4][::-1] + slow[13:]        # the last four before the app are the darkest, so eight cuts a second never flash
    shutil.rmtree(d + "/art", ignore_errors=True); os.makedirs(d + "/art")
    for i in art: shutil.copy("%s/%s.jpg" % (P, i), d + "/art"); marks["by"][i] = app
    save(); open(d + "/credits.md", "w").write("Pictures: Cleveland Museum of Art, Open Access (CC0)\n\n" + "".join("- [%(title)s](%(url)s), %(date)s\n" % pool[i] for i in art)); print(json.dumps(art))
