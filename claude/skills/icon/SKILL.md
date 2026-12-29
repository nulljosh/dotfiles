---
name: icon
description: Make or fix one app's icon with Icon Composer: a full-tile picture with light and depth, as a .icon bundle plus flat icon.svg, 1024 PNG with no alpha, and favicons. Use for /icon, "make an icon", "new logo", "icon is blank on App Store Connect", or "redo the icon".
---

# /icon

Icons are always built with Icon Composer bundles (`<Name>.icon`: `icon.json` plus `Assets/glyph.png`), never a hand-flattened PNG alone.

## Make or redo an icon
The bar (2026-12-28, replaces the flat white glyph in the central 640 px, which made every app look alike):

1. Pick one concrete object or character that says what the app does. **The tile is that thing** (a page, a board, a garage door, a face), not a small mark on a background.
2. Give it life where it fits: eyes, an expression, a moment happening.
3. Fill the tile. The subject may run off an edge.
4. Give it light and material: shaded bodies, a soft drop shadow, a highlight. No words.

Draw it as SVG on a 1024 grid and render with `rsvg-convert`. Keep the Icon Composer bundle: the background gradient is its fill, the subject a full-colour layer. `make_brand.py` in the `brand` skill only makes glyph icons, so use it for tokens and never to overwrite a picture icon.

Then read the 1024 PNG. Judge it at small size too (`magick brand/icon-1024.png -resize 29x29 /tmp/s.png` and look). Redraw until it is clean.

## Wire it so App Store Connect shows it
- Add the `.icon` bundle to the Xcode target (xcodegen `sources`), `ASSETCATALOG_COMPILER_APPICON_NAME: AppIcon` or the bundle name per the target.
- Check alpha: `sips -g hasAlpha brand/icon-1024.png` must say `no`. Repair an existing set with `app-design/references/icon/slice-icon.sh <project-dir> --check` then without `--check`.
- The ASC Apps list only updates from a freshly processed build: ship a new build number.

## Check
Recognisable at 29 px, seen on one contact sheet beside the other apps, distinct from the neighbours in `~/Documents/Code/*/icon.svg`, same glyph in every file, no text.
