---
name: paint-job
description: Give an app the new paint job - phone-first landing page in the Joshua Tree layout, an interactive footer, and a match-cut trailer. Use for /paint-job, "new paint job", "do what we did to Nimble and Tocks", or rolling the look across apps.
---

# /paint-job

References: `nimble/docs/index.html` + `footer-scene.js`, `tocks`, and `epiphany/public/footer-band.js`. One app at a time, never in parallel. Check ListAgents first: skip an app another session is editing. Look before building: many pages already have the layout or a scene, and then only need what is missing. A page with no footer scene gets the shared kit, `jf.css` + `jf.js` from `scrounger/docs`.

1. **Landing.** Joshua Tree layout: name, big line, two buttons, the real app in a wide window.
2. **Phone first.** `node phone.mjs <url or built dir> out.png [390|320] [--load 9000]` (beside this file), then look. No sideways scroll, header spans the width, no half-empty demo box, nothing touches the edges, footer links in two columns.
3. **Footer you can play with.** It does the app's one job right there (Nimble: ask a question), and the drawn scene answers the pointer and a tap. Respect reduced motion.
4. **Cut.** No "$0" or "free" price claims on apps that are going paid (no price named either), no gradient colour bands.
5. **Trailer.** `/matchcut`, own pictures and own music. Read the picture sheet for saints, gods, angels, nudes and studio walls before rendering. On the page: `ffmpeg -crf 25 -movflags +faststart` copy (about half the size), poster from a picture-in-the-shape frame (`-ss 4.7`), cut only after the render has finished.
6. **Ship.** Tests, commit, push, deploy, then check the live page.
