---
name: color
description: A colourist for web pages, landing pages and app palettes. Measures how the colours blend (glare, vibrating pairs, contrast, balance, dull stretches, colour blindness, banned hues such as purple and beige), tones them or designs a new palette from clrs.cc, and loops until the page grades A+ and looks right by eye. Use for /color, "colour pass", "color palette", "too bright", "the colors clash", "check how the colors blend", "don't use purple", "more colour", "new palette", or after any redesign that touches colours. For layout, type and spacing use /ui; for a logo or brand kit use /logo.
---

# /color <page or repo>

Colourful and calm at once. Never black and white, never glaring, never beige, never purple.

## The loop
1. **Find every colour.** Tokens first, then what hides outside them: inline styles, colours in JS, SVG files, `theme-color`, the manifest, canvases, and old values inside screenshots and videos.
2. **Measure before touching anything**, so there is a before:
   `uv run -q --with playwright --with pillow --with numpy python ~/.claude/skills/color/color.py <url or folder> --out <scratch>/before --phone`
   About a minute. It serves a folder itself. `--css try.css` tests a stylesheet without editing the repo. `--ban` is `purple,beige` unless the brand says otherwise.
3. **Choose the job.** Tone the palette when the hues are right but loud. Design a new one when a hue itself is wrong. For a new one, or when he asks for agents, run two colourists with different briefs (tone it, start fresh), each writing one override stylesheet and never touching the repo. Pick one and say why. **Before a new hue ships, put four very different palettes on the real page, dark and light, and look at them side by side** (send the sheet too). A good grade says nothing about whether he likes it: teal graded A and was turned down on sight; navy and orange came from four side by side.
4. **Change the tokens**, not a pile of overrides. Bump the CSS version and the service worker cache.
5. **Measure again, then look** (The eye, below). Fix the worst thing first. Repeat until A+ on both.
6. Ship through a pull request with its checks, then look at the live page.

## Building a palette
- **One field, one press colour, small cells, tinted neutrals.** The field covers the hero and one or two bands. The press colour is on buttons and what the person said, nothing else. Cells stay icon-sized.
- **Think in OKLCH.** Fields: chroma .08 to .12. Press colour: up to .20, because it is small. Backgrounds and text: tinted with the field's hue, chroma .01 to .06.
- **Loudness is chroma times area.** The same colour is fine on a button and too much on a wall.
- **Colours shimmer when they are both strong, equally light and close in hue** (cobalt on violet). Move the lightness apart by .15 or drop one's chroma under .13.
- **Press colour far from the field in hue**, so buttons are found without being brighter: orange on navy.
- **Spread it.** If all the colour is in the hero the rest reads black and white. Give long plain stretches one tinted band or coloured cells.
- **Dark and light are one brand:** same hues, the field's lightness flips and so does its text.
- Start from `references/clrs.md`: clrs.cc, which ones are safe as they come, and how to tone the rest.

## The eye
The grade finds faults, it can't see beauty. Read `dark.jpg`, `light.jpg` and `phone.jpg`, and answer yes to all five or fix it:
1. Squint: is there one clear colour, with the buttons the next thing you see?
2. Does it look like this product, and not like every other AI page?
3. Do the logo, screenshots and videos look at home on it?
4. Is any screen black and white, or shouting?
5. Would you know dark and light were the same brand?

For A+, have one fresh agent answer them from the pictures alone, without telling it what changed or what you think.

## What to tell Joshua
One line: the old and new grade, the colours by name, and anything still off (a picture that needs a new take). Never say A+ from the measured grade alone.

## Traps
- A page's own videos and screenshots keep the old palette. The `media` test names them. They need a new recording, not a CSS filter.
- Logo and app icon are the brand: don't recolour them without asking.
- Other sessions may own the page or match its colours in an app. Check `ListAgents`, say what you are changing, and send the final hex values.
- A style you inject needs an id no page would use, or it overwrites the page's own element. Wait for the new picture before judging it.
- `color.py --check` tests the maths. After changing a limit, run it on a page known to be bad: it has to fail.
