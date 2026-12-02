#!/bin/sh
# Renders an SVG to a square PNG: render.sh <in.svg> <out.png> [size]
# Uses rsvg-convert, then a headless Chromium-based browser, then ImageMagick.
set -eu
in=$1
out=$2
size=${3:-512}
[ -f "$in" ] || { echo "No such file: $in" >&2; exit 1; }

if command -v rsvg-convert >/dev/null 2>&1; then
  rsvg-convert -w "$size" -h "$size" -o "$out" "$in"
  echo "Rendered with rsvg-convert: $out"
  exit 0
fi

browser=""
for candidate in google-chrome chromium chromium-browser microsoft-edge \
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge" \
  "/Applications/Chromium.app/Contents/MacOS/Chromium"; do
  if command -v "$candidate" >/dev/null 2>&1 || [ -x "$candidate" ]; then
    browser=$candidate
    break
  fi
done

if [ -n "$browser" ]; then
  profile=$(mktemp -d)
  abs=$(cd "$(dirname "$in")" && pwd)/$(basename "$in")
  # A wrapper page sizes the SVG exactly, whatever its width and height.
  page="$profile/page.html"
  printf '<html><body style="margin:0"><img src="file://%s" width="%s" height="%s"></body></html>' "$abs" "$size" "$size" > "$page"
  "$browser" --headless=new --user-data-dir="$profile" --hide-scrollbars \
    --default-background-color=00000000 --window-size="$size,$size" \
    --screenshot="$out" "file://$page" >/dev/null 2>&1
  rm -rf "$profile"
  [ -s "$out" ] || { echo "The browser didn't write $out" >&2; exit 1; }
  echo "Rendered with a headless browser: $out (install librsvg for rsvg-convert)"
  exit 0
fi

if command -v magick >/dev/null 2>&1; then
  magick -background none -density 384 "$in" -resize "${size}x${size}!" "$out"
  echo "Rendered with ImageMagick, which may draw SVG poorly: $out (install librsvg)"
  exit 0
fi

echo "No SVG renderer found: install librsvg (rsvg-convert), a Chromium-based browser, or ImageMagick." >&2
exit 1
