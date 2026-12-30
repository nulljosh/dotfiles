---
name: font
description: Draw a custom typeface for one app, proportionally spaced and kerned, as real TTF files with a proof sheet. Use for /font, "custom font", "make a typeface", "our own font", "fix the kerning", or when a brand kit needs type of its own.
---

# /font

A typeface from code: letters are strokes on a skeleton, spacing comes from measuring the white
around each glyph, and every pair is kerned from the same measure. No font editor, no AI images.

/brand and /ui use the system font. Reach for this only when custom type is asked for.

    uv run --no-project --with fonttools --with skia-pathops python make_font.py "Name Sans" <repo>/brand/fonts

| Knob | Default | Moves |
|---|---|---|
| `--width` | 1.0 | narrow (0.9) to wide (1.1) |
| `--xheight` | 500 | small and elegant (470) to large and legible (530), cap height is 700 |
| `--square` | 0.58 | 0.552 true circles, 0.66 squarish rounds |
| `--regular`, `--bold` | 82, 132 | stem weight |
| `--round` | off | round stroke ends |
| `--humanist` | off | two-story a, tailed l, sloped ascender tops, square dots; warmer than the geometric default |

Give each app its own knobs so two fonts never look alike.

To take after a brand's type: render a sample of theirs to look at, then draw toward its proportions
and habits with the knobs or a new glyph. Never trace or ship their font files.

## The loop
1. Run it, then **read `proof.png` yourself**, large and small. The script's own checks (glyphs present,
   tabular figures equal, i < n < m, AV To Ty LT kerned) only catch what is broken, not what is ugly.
2. Look for: a letter that reads as another, a dark or light spot in a word, `minimum` and `nnonoon`
   uneven, pairs that touch or gape, punctuation drifting.
3. Fix the glyph or the spacing rule in `make_font.py`, not the output. Rerun until a pass finds nothing.
4. Never call kerning perfect from the numbers. Say what you looked at.

## Wiring it
- SwiftUI: add the TTFs to the target, register with `CTFontManagerRegisterFontsForURL`, use
  `Font.custom("NameSans-Bold", size:, relativeTo:)` so Dynamic Type keeps working. `.monospacedDigit()`
  picks the tabular figures.
- Android: put them in assets, `Typeface.createFromAsset`, `fontFeatureSettings = "tnum"`.
- Web: `@font-face`, `font-variant-numeric: tabular-nums`.

Covers Latin letters, figures, common punctuation, `$ % &` and French accents. Add a glyph by adding one
function in `glyphs()`.
