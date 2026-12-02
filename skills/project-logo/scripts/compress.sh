#!/bin/sh
# Shrinks a flat-color PNG in place: compress.sh <file.png>
# Uses pngquant, then ImageMagick with dithering off.
set -eu
file=$1
[ -f "$file" ] || { echo "No such file: $file" >&2; exit 1; }
before=$(wc -c < "$file" | tr -d ' ')
if command -v pngquant >/dev/null 2>&1; then
  pngquant --quality=70-85 --strip --force --output "$file" -- "$file" || true
elif command -v magick >/dev/null 2>&1; then
  magick "$file" +dither -colors 24 -strip "PNG8:$file"
else
  echo "Install pngquant or ImageMagick to compress PNGs." >&2
  exit 1
fi
after=$(wc -c < "$file" | tr -d ' ')
echo "$file: $before bytes -> $after bytes"
