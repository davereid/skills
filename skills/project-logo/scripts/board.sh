#!/bin/sh
# Builds a comparison board: board.sh <out.png> "<label>=<image.png>" ...
# Each idea at 300 px with its label, then 64 px and 32 px thumbnails on light and dark.
set -eu
out=$1
shift
[ $# -gt 0 ] || { echo "Usage: board.sh <out.png> \"<label>=<image.png>\" ..." >&2; exit 1; }
command -v montage >/dev/null 2>&1 || { echo "ImageMagick's montage is required." >&2; exit 1; }

# ImageMagick fails to draw labels when it has no default font, so pick one.
font=""
for f in /System/Library/Fonts/Supplemental/Arial.ttf /System/Library/Fonts/Helvetica.ttc \
  /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf /usr/share/fonts/dejavu/DejaVuSans.ttf; do
  [ -f "$f" ] && { font=$f; break; }
done
if [ -z "$font" ] && command -v fc-match >/dev/null 2>&1; then
  font=$(fc-match -f '%{file}' sans 2>/dev/null || true)
fi

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
i=0
for arg in "$@"; do
  label=${arg%%=*}
  img=${arg#*=}
  [ -f "$img" ] || { echo "No such file: $img" >&2; exit 1; }
  i=$((i + 1))
  # Zero-padded, so the thumbnail globs below keep the order past nine ideas.
  k=$(printf '%03d' "$i")
  cp "$img" "$work/full-$i.png"
  printf '%s' "$label" > "$work/label-$i.txt"
  magick "$img" -resize 64x64 "$work/t.png"
  magick -size 96x96 xc:white "$work/t.png" -gravity center -composite "$work/thumb-$k-a.png"
  magick -size 96x96 xc:'#1e1e1e' "$work/t.png" -gravity center -composite "$work/thumb-$k-b.png"
  magick "$img" -resize 32x32 "$work/s.png"
  magick -size 48x48 xc:white "$work/s.png" -gravity center -composite "$work/small-$k-a.png"
  magick -size 48x48 xc:"#1e1e1e" "$work/s.png" -gravity center -composite "$work/small-$k-b.png"
done

set --
n=1
while [ "$n" -le "$i" ]; do
  set -- "$@" -label "$(cat "$work/label-$n.txt")" "$work/full-$n.png"
  n=$((n + 1))
done
if [ -n "$font" ]; then
  montage -font "$font" "$@" -tile "${i}x1" -geometry 300x300+16+16 -pointsize 20 "$work/full.png"
else
  echo "No font found: labels are left out." >&2
  montage "$@" -tile "${i}x1" -geometry 300x300+16+16 "$work/full.png"
fi
montage "$work"/thumb-*.png -tile "$((i * 2))x1" -geometry +24+8 "$work/thumbs.png"
montage "$work"/small-*.png -tile "$((i * 2))x1" -geometry +48+8 "$work/smalls.png"
magick "$work/full.png" "$work/thumbs.png" "$work/smalls.png" -background white -gravity center -append "$out"
echo "Board: $out"
