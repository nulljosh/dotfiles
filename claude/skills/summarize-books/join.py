#!/usr/bin/env python3
"""Join OCR pages into one text file per chapter folder and show the page numbers found.

Usage: join.py <ocr dir from ocr.sh> <outdir>
Prints photos, words and page numbers per chapter, so a skipped page shows up before summarizing."""
import pathlib, re, sys

ocr, out = map(pathlib.Path, sys.argv[1:3])
out.mkdir(parents=True, exist_ok=True)


def order(p):
    return [int(n) for n in re.findall(r"\d+", p.stem)] or [0], p.name


def numbers(text):
    """Printed page numbers sit at the edge of a line near the top or bottom of the page."""
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    hits = (re.match(r"(\d{1,3})(?=\s|$)", l) or re.search(r"(?:^|\s)(\d{1,3})$", l) for l in lines[:4] + lines[4:][-4:])
    return "/".join(m[1] for m in hits if m) or "?"


assert numbers("78\nChapter 7 Types\nbody") == "78" and numbers("body\nSummary 219") == "219" and numbers("body") == "?"

for d in sorted({p.parent for p in ocr.rglob("*.txt")}):
    pages = [(f.stem, f.read_text()) for f in sorted(d.glob("*.txt"), key=order)]
    seen, kept = set(), []
    for stem, text in pages:
        if text.strip() and text in seen:
            print(f"  duplicate photo: {d.relative_to(ocr)}/{stem}")
            continue
        seen.add(text)
        kept.append((stem, text))
    name = re.sub(r"[^a-z0-9]+", "-", str(d.relative_to(ocr)).lower()).strip("-") or "pages"
    (out / f"{name}.txt").write_text("\n".join(f"[[{s}]]\n{t}" for s, t in kept))
    print(f"{name}: {len(kept)} photos, {sum(len(t.split()) for _, t in kept)} words")
    print("   ", " ".join(f"{s}:{numbers(t)}" for s, t in kept))
