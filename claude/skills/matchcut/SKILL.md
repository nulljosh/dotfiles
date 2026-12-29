---
name: matchcut
description: Make a 31-second match-cut trailer for an app, wide and tall. The icon's hero shape stays still on black while real museum pieces swap inside it on the beat, then it opens onto the real app and ends on the icon. Use for /matchcut, "match cut trailer", "trailer like Tocks", "do the Tocks trailer for <app>", or trailers across all the apps.
---

# /matchcut

One thing never moves and everything else changes. In Tocks it was the clock's hands. In the rest it is the icon's hero (the bulb, the bugle, the mountain) and, when it has a face, the face. Joshua called the Tocks one "pretty fucking good" on 2026-12-28; that film is the reference (`tocks/launch/film`, hand-cut, its own engine).

The beats, 120 to the minute: the dark shape, 17 pictures faster and faster (0 to 8 s), the shape fills with the app and opens until the app is the whole frame (8 to 11), three cards (11 to 14), the app (14 to 20), pictures and app by turns (20 to 23.5), a breath, then the icon pulls back and the name comes in (24 to 31).

Everything lives in `~/Documents/Code/launch/promo/<app>/` (gitignored in labs, stays on this Mac). Engine: this folder. One app at a time, never in parallel.

## 1. The icon's parts
Write `film.json` with name, url, master (the icon SVG), empty hero, art and shots. `node film.mjs DIR --parts` draws `parts.jpg`, every piece of the icon numbered.
- `hero`: the pieces that make the shape. One solid silhouette you could name with no colour. Leave out shadows and glows.
- `face`: pieces that stay on top of every picture. `eyes` (the ones that blink) and `blink` (their middle, in icon units). No face, no problem.

## 2. The pictures
One shared pool, `~/Documents/Code/launch/promo/_art`, of public domain (CC0) glass, textiles, prints and paintings. Run with `uv run -q --with pillow --with numpy python art.py`:
- `pick POOL DIR "#accent" SEED` copies 20 to the app, some near its colour, never one another app already has, the darkest just before the app opens. It prints the `art` list for `film.json`.
- `add POOL 7 "query" ...` grows it, slowly and one at a time. Look at `sheet-*.jpg` and `skip` anything with a studio wall, a portrait or half a person (two faces fight), no colour, or anything sacred: scripture, a prayer niche, a god, a crucifixion. A cartoon face goes on top of it.

## 3. The app
Real screens, 4 or 5, strongest first; the first is what the shape opens onto, so make it answer the pictures if you can (Nimble's says who painted the Mona Lisa).
- A web app: `node shot.mjs DIR name URL [--dark] [--zoom 1.6] [--js "..."]` photographs the live one, sharp, in both shapes (`shots/name.png`, `shots/name-tall.png` for the `tall` list). Best by far. Signed out, so nothing personal shows.
- A native app: its newest App Store screenshots at full size, taken after the last rename. They sit as cards on the icon's sky. `{"img": "...", "pan": 0.5}` stops the camera part of the way down.
Whole answers in frame, no focus ring, no model or vendor names if a screen can avoid them.
Three cards, 2 to 3 words each, all the same shape ("No ads." "No account." "No internet."). Each must be true today: check the README. No price, no rating.

## 4. The music
`uv run -q --with numpy python score.py DIR/music.m4a APPNAME` (add `--tick` for a clock app). The name picks the key, mode, chords, lead voice, drums and melody. Read the line it prints: if another app got the same voice and drums, pass a variant name such as `name2`. Never reuse another app's music or pictures.

## 5. Look, then render
`node film.mjs DIR --sheet` and `--sheet --tall`, read them, fix, repeat. Then without `--sheet`: `explore.mp4` and `ad.mp4`, about a minute each.
A+ means: the shape reads in the first second; no picture shows its frame or wall; the app opens from inside the shape with nothing jumping; every screen is readable and shows the right name; the cards are true; the last frame is the icon, the name and the link, centred. Claude cannot hear it, so say so and let Joshua listen.

## 6. Ship
Send the wide one. Credit the museum in any description (`credits.md`). Posting anywhere is Joshua's yes.

## Before showing anyone
`uv run -q --with numpy python flash.py f.mp4` on both cuts. The limit is 3 flashes a second. Then look at the sheets again.
