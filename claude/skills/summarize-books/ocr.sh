#!/bin/sh
# OCR every page photo under a folder with Apple's Vision (about 4 pages a second, no installs).
# Usage: ocr.sh <folder> <outdir>   Mirrors the folder as .txt files, skips pages already done,
# then lists the weak pages to open by eye. Needs swiftc (Xcode) the first time.
set -e
here=$(cd "$(dirname "$0")" && pwd); bin="${TMPDIR:-/tmp}/book-ocr"
mkdir -p "$2"; out=$(cd "$2" && pwd)
[ "$bin" -nt "$here/ocr.swift" ] || swiftc -O "$here/ocr.swift" -o "$bin"
rm -rf "$HOME/Library/Caches/book-ocr"   # stale compiled models fail with e5rt error 13 on macOS 27.4
cd "$1"
find . -type f \( -iname '*.heic' -o -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.png' \) -print0 | sort -z |
  xargs -0 -n 2000 "$bin" "$out" >> "$out/ocr.log"
echo "pages: $(find . -type f \( -iname '*.heic' -o -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.png' \) | wc -l)  text files: $(find "$out" -name '*.txt' | wc -l)"
echo "weak pages (few words or low confidence):"
awk -F'\t' '/^FAIL/ || $1 < 40 || $2 < 0.7' "$out/ocr.log"
