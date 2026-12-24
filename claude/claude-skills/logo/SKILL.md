---
name: logo
description: Design a studio or app identity to A+ in Pixelmator Pro - research, name, logo mark, custom typeface, brand kit, design system, then a repo and landing page. Use for /logo, "make a logo", "design a brand", "brand kit", "design system", "custom font", "make our own typeface", or "do it in Pixelmator".
---

# /logo

Scold (`~/Documents/Josh/Code/scold`, scold.jaybulb.com) is the worked example. `example/` holds its mark, kit and font code: copy them into the new project's `tools/` and `type/` and change the shapes, never start from nothing.

## Order

1. **Look.** Search Dribbble for the field. What wins there: one bold silhouette with a second idea hidden in it, two or three colours, heavy type beside it.
2. **Idea.** Write five one-line ideas, each joining two things (Scold: jay + light bulb + D-pad). Pick one. No mythology, no letters in a box, no controllers.
3. **Mark.** Draw it on a 1024 grid from circles, boxes and cutouts. Look at it at 512, 64 and 32 pixels, in one colour, and on dark. Fix until it reads at 32. Show Joshua here, before anything else.
4. **Name.** Use the `name` skill. Check GitHub, Steam, the App Store and the web, and say what was not checked.
5. **Typeface**, if asked. `build_font.py` draws every glyph from a few numbers per weight. Proof it with `proof.py` and look closely at a e g s y w G R 4 5 &.
6. **Kit.** Six 2400 x 1500 pages: cover, logo, colour, type, screens, in use. `kit.py`, one function a page.
7. **Review.** One subagent, given the page images and the standards below, not your opinion of them.
8. **Home.** Its own repo (`git config http.postBuffer 157286400` before the first push, the files are big), a README with one picture and no website link, a landing page in the brand's style with a toy in it (Scold's bird does a gag each time you press its eye), the brand kit on its own `/brand` page, `site/tokens.css` with the same numbers as the kit. Quit Pixelmator when done, after checking no open document is his.

## Standards

- Small words need contrast of 4.5, large words and controls 3 (WCAG 2.2). `pxkit.contrast(a, b)` measures it
- Nothing told by colour alone: ticks, crosses, rings, shapes
- Buttons show normal, chosen, pressed and locked
- On a 1080p game screen, no words under 24. Button prompts match the player's controller
- Spacing in steps of 8. Clear space, smallest size and three wrong uses on the logo page
- No beige, no numbered step cards, no emojis, no em dashes

## Tools

Drawing goes through turing's `pixelmator/pxm.py`. Call it, don't edit it: other sessions work there. `pxkit.py` here wraps it (`text`, `box`, `oval`, `make`).

The font and PDF tools need their own Python:

    python3 -m venv .venv && .venv/bin/pip install fonttools skia-pathops brotli uharfbuzz pillow pypdf ruff playwright
    .venv/bin/python tools/kit.py page/5 logo/icon    # only the named parts

After changing the font, copy the ttf files to `~/Library/Fonts` and rebuild every page and logo.

## What bites

- Pixelmator can't open SVG files from a script. Draw natively. Exporting SVG works
- The two Pixelmator MCP servers (Briochee, teemukinos) can't draw shapes. AppleScript can
- It builds one document at a time, about 10 to 30 seconds a page. An empty log is not a hang
- Whole numbers only for width and height, or the size is ignored
- Cut curves at 1024, then scale the finished shape. Cutting small gives lumpy edges
- Set text colour through the layer's styles, or it shifts. Turn wordmarks into shapes before exporting
- Never use `words` as an AppleScript variable. No System Events clicks here
- Test the site on a free port and check the page title: another session may own the usual one
- `<img width height>` plus `aspect-ratio` needs `height:auto`
- Try the page's main button in every colour theme
- Wrap each site script in a function. Safari 16 loses `let` variables in a bare block. Test in an off-screen WKWebView, not only Chrome
- No giant wordmark in the footer. Use the mark, animated
