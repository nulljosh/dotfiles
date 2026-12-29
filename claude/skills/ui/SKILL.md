---
name: ui
description: The one UI skill, for SwiftUI apps, web apps and landing pages. Polishes screens until they look native and Apple-made (8 point grid, spacing, type, controls, Liquid Glass on iOS/macOS 26 and materials on older systems), builds apple.com-style landing and product pages, and compares an app with the best similar apps from their real App Store screens, listing the gaps and looping until it is A+. No Mobbin login needed. Replaces the old /apple, /mobbin and /liquid-glass. Use for /ui, "UI pass", "glass pass", "make it look native", "make it look like an Apple app", "polish the UI", "fix the spacing", "build a landing page", "scan mobbin", "compare with similar apps", "what are competitors doing", or a UI gap pass.
---

# /ui

Make it look like it shipped from Cupertino. Reductive: take things away until what is left is obviously right. Every value comes from a constraint, never from the eye.

## Pick the job
| Job | Say | Read |
|---|---|---|
| Polish an app or web app | `/ui` | this file |
| Glass or materials | `/ui glass` | `references/liquid-glass.md` |
| Landing, marketing or product page | `/ui landing` | `references/apple-com.md`, whose sizes replace the web app ones below |
| Compare with rival apps, then close the gaps | `/ui compare` | `references/compare.md` |

No word given: work it out from the request and the repo. Read only the file the job needs.

## The loop
1. Screenshot the real thing in light and dark: iPhone, iPad and Mac for apps, desktop and 390 wide for the web (how: end of this file). Read every shot yourself before showing it.
2. List what is off: misaligned controls, mixed radii, unequal gaps, crowded text, glass on content, anything decorative.
3. Fix it with the rules below, rebuild, screenshot again. Show Joshua shots as you go (`~/.local/bin/peek`), not only at the end.
4. One pass per release. Stop when a pass finds nothing.

## Rules for every screen
- **8 point grid.** Gaps are 4, 8, 12, 16, 24, 32, 48 and nothing else, defined once as tokens. Respect safe areas.
- **Type:** the system font, one scale, tabular figures for numbers that change. An app that already has its own brand type keeps it; never draw or ship a new one.
- **One control height per row.** One set of radii, never mixed.
- **Colour:** one accent for actions and links. White and cool greys, never beige, sand, brown or purple. Colour comes from the content, the artwork and the icon.
- **Motion:** 0.2 second eases on state, nothing decorative, honour Reduce Motion.
- **Icon:** a full-colour scene that shares the app's palette, no text on it. The flat one-ink glyph stays as `brand/mark.svg`. Use the newest icon in the repo, not a leftover `icon.svg`.
- **Never:** emoji in UI, borders to separate what spacing can, shadows to fake depth, two sizes where one will do.

## Apps (SwiftUI)
- **Know the OS first:** `sw_vers -productVersion` on the QA Mac and the deployment targets in `project.yml`. iOS/macOS 26 gets Liquid Glass, anything older gets materials. Both are in `references/liquid-glass.md`.
- QA on the oldest supported OS too. On Dad's Mac (macOS 13, Xcode 15.2) see memory `reference-xcode15-dads-mac`.
- Side margins 16 (iPhone) to 20+ (Mac, iPad). Reading column at most about 680 to 832 pt.
- Hit targets 44 pt on iOS, 28+ pt on macOS.
- Dynamic Type: nothing clips at the largest size. Use `@ScaledMetric`, and cap where the layout would break.
- Windows have a sensible `defaultSize` and minimum size. Nothing jumps when content changes. Check landscape and iPad split view.
- Every screen follows the window, not just one view: measure with a background GeometryReader, scale type and columns.
- Check light, dark, Increase Contrast and Reduce Transparency.
- macOS 13 gotchas: no `.newPassword` content type (14+), `SignInWithAppleButton` won't stretch (draw your own capsule, same request), a Picker inside a Menu shows an empty submenu, and a grouped `Form` looks generic, so draw settings in the app's own palette.
- Accessibility beyond this (VoiceOver, contrast, first run) is `/ux`.

## Web apps
- Side margin 20, reading column about 680, padding for `env(safe-area-inset-*)`. Spacing lives in CSS variables.
- Font stack: `-apple-system, BlinkMacSystemFont, "SF Pro Text", "Helvetica Neue", Helvetica, Arial, sans-serif`.
- Scale: 34/41 large title bold, 22/28 title, 17/24 body, 15/20 subhead, 13/18 footnote. Line heights are steps of 4. Tighten large type, -0.022em at 34.
- Controls are 48 points tall (44 minimum), capsules. Leading magnifier in search fields, a drawn chevron on pickers (`appearance: none`). Focus is a 4 point ring of the accent at 30 percent, not a thin border.
- Radii: cards 28, grouped lists 20, controls fully round, icons 22 percent.
- Inset grouped lists: rounded container, rows padded 12 by 16, a 1 point hairline between rows inset 16 from the start edge, no borders on rows.
- Text is #1d1d1f on white and #f5f5f7 on black, secondary at 60 percent. Dark mode is true black with #1c1c1e grouped surfaces.
- Reference implementation: wordroot (`brand/BRAND.md`, `brand/tokens.css`, `web/index.html`).

## Landing pages
- Show an app with real screenshots (GitHub artifact `shots`), never a drawn phone or window standing in for a screenshot.
- "Like jmux" or "build the app into the site" means the working app window is the whole page: no headline above it, no art behind it, with the pitch, download and FAQ inside the window. Copy jmux's structure.
- Otherwise follow `references/apple-com.md`. Copy the system, not Apple's assets.

## Screenshots
- **Web:** `shot.swift` here is an offscreen WKWebView with no cache, so CSS edits show. `swiftc -O ~/.claude/skills/ui/shot.swift -o <scratch>/shot` (first compile can take 10 minutes, later about 25 seconds), then `<scratch>/shot <url> <prefix> <w> <h> <dark 0|1> <maxShots> [mobileUA 1]` writes `<prefix>-N.png` per viewport.
- Serve the repo with `python3 -m http.server 8765` (masks don't load over file://) and curl the page for a 200 first: a server started in the wrong folder screenshots a 404. Tile shots with Pillow in a scratch venv.
- **Apps:** simulators are broken on Dad's Mac, so photograph them on GitHub's Macs. Copy turing's `.github/workflows/apps.yml`, `scripts/mac-shots.sh` and `ios/UITests/Shots.swift` (scripted answers, light and dark), then `gh run download <run> -n mac-shots`. Packages that need Swift 6.3 (mlx-swift) need `macos-26`. Start the "before" run first, it queues 5 to 15 minutes, and don't push the branch again until it ends: a push cancels it.
- Keep QA silent: simulator audio plays on the Mac.

## Before saying done
Pages with moving canvases: count frames at 4x CPU slowdown (CDP `Emulation.setCPUThrottlingRate`). Draw dithered canvases with one `putImageData`, not a `fillRect` per dot, and pause what is off screen (Chudflare's home page ran at 16 fps after passing every other check).

Controls in a row share a height. Every gap is on the grid. Dark mode and a phone width both look intentional. Text stays readable over a light photo and a dark photo. No console errors. Then commit, push and deploy.
