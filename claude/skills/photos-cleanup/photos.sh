#!/bin/sh
# Build a tiny .app (Photos access needs a bundle), run it, print its output.
set -e
src=$(cd "$(dirname "$0")" && pwd -P)/photos.swift
out="$HOME/Library/Caches/photos-cleanup"; app="$out/PhotosCleanup.app"; bin="$app/Contents/MacOS/photos"
mkdir -p "$app/Contents/MacOS"
if [ ! -x "$bin" ] || [ "$src" -nt "$bin" ]; then
  cat > "$app/Contents/Info.plist" <<P
<?xml version="1.0" encoding="UTF-8"?>
<plist version="1.0"><dict>
<key>CFBundleIdentifier</key><string>local.photos-cleanup</string>
<key>CFBundleExecutable</key><string>photos</string>
<key>LSUIElement</key><true/>
<key>NSPhotoLibraryUsageDescription</key><string>Find duplicates and sort photos into albums.</string>
</dict></plist>
P
  swiftc -O "$src" -o "$bin"
  codesign -f -s - "$app" 2>/dev/null
fi
: > "$out/log"
open -W -n --stdout "$out/log" --stderr "$out/log" "$app" --args "$out" "$@"
cat "$out/log"
tail -n 1 "$out/log" | grep -q '^OK'
