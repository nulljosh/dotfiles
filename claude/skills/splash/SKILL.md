---
name: splash
description: Build, change or check an app's splash screen - the short opening animation where the app's own mark draws itself, then gives way to the first screen - in SwiftUI or its web twin. Use for /splash, "splash screen", "launch screen", "opening animation", or when an app opens on a blank or white flash. For the welcome sheet a new user sees after it, use /onboarding.
---

# /splash

The app's mark draws itself in about a second, grows and fades, and the first screen is already there behind it. Working examples: `Splash` in `eponym/ios/Sources/EponymApp.swift` and `#splash` in `eponym/web/index.html`.

## Order
1. **System launch screen.** One flat colour, the same as the first frame of the splash, so there is no flash. In `project.yml`: `UILaunchScreen: { UIColorName: LaunchBackground }`, with a light and a dark value.
2. **Splash.** The mark strokes in, fills, waits for the first screen to be ready, then scales up and fades out.
3. **Welcome**, only for someone new (`/onboarding`). It never shows while the splash is still up.

## Rules
- Use the real mark from `brand/mark.svg`, copied into a SwiftUI `Shape`. Say in a comment that the two match. Never a stock symbol.
- The mark only. No app name, no slogan, no spinner, no progress bar.
- About one second. Waiting for data has a cap (two seconds at most), then the app opens anyway. The splash covers real loading and never adds a delay of its own.
- Reduce Motion: no drawing and no scaling. Show the finished mark and fade.
- Skip it in screenshot and UI test launches, or the recording films the splash.
- Hide it from VoiceOver (`.accessibilityHidden(true)`).
- Load the first screen underneath from the start. Do not hold back its `.task` until the splash ends.

## SwiftUI skeleton
```swift
struct Splash: View {
    @Binding var shown: Bool
    let ready: Bool                       // the first screen has something to show
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @State private var trim: CGFloat = 0
    @State private var fill = 0.0
    @State private var out = false
    @State private var isReady = false    // read live in the task; `ready` there would be the launch-time copy

    var body: some View {
        ZStack {
            Color("LaunchBackground").ignoresSafeArea()
            ZStack {
                AppMark().fill(.tint).opacity(fill)
                AppMark().trim(from: 0, to: trim).stroke(.tint, style: StrokeStyle(lineWidth: 4, lineCap: .round, lineJoin: .round))
            }
            .frame(width: 140, height: 140)
            .scaleEffect(out && !reduceMotion ? 3 : 1)
        }
        .opacity(out ? 0 : 1)
        .accessibilityHidden(true)
        .onChange(of: ready, initial: true) { _, now in isReady = now }
        .task {
            if reduceMotion { trim = 1; fill = 1 } else {
                withAnimation(.easeInOut(duration: 0.5)) { trim = 1 }
                try? await Task.sleep(for: .milliseconds(450))
                withAnimation(.easeIn(duration: 0.25)) { fill = 1 }
                try? await Task.sleep(for: .milliseconds(300))
            }
            for _ in 0..<40 where !isReady { try? await Task.sleep(for: .milliseconds(50)) }   // two seconds, then open anyway
            withAnimation(.easeIn(duration: 0.35)) { out = true }
            try? await Task.sleep(for: .milliseconds(380))
            shown = false
        }
    }
}
```
Root: `ContentView().overlay { if splash { Splash(shown: $splash, ready: loaded) } }`.

## Web twin
- An inline script in `<head>` adds `opening` to `<html>` before the first paint. It does so only when all of these hold: first load of this visit (`sessionStorage`), no Reduce Motion, not embedded, and not a link straight to something (`?q=`). Wrap it in try/catch.
- `#splash` is `display: none` until `.opening` shows it. Draw the SVG with `pathLength="1"` and a `stroke-dasharray` animation.
- It leaves after a fixed delay or a tap, then is removed from the page. Without JavaScript it never appears.

## Done means
Watch it, do not assume: record a cold launch in light and in dark and step through the frames. There is no white flash, the mark matches the icon, and the first screen is already filled in as the splash fades. Then check a relaunch, Reduce Motion, and airplane mode (it must still open within about three seconds).
