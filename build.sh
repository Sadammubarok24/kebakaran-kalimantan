#!/bin/sh
# One-command build: "Bara di Bawah Gambut" (Kebakaran Hutan Kalimantan, 15 s, Sketchnote)
# Usage: sh build.sh   (set LIB=/path/to/lemo-opuscar if not at ~/lemo-opuscar)
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
LIB=${LIB:-/home/sadam/lemo-opuscar}
export LIB
[ -f "$LIB/core/render/video.mjs" ] || { echo "set LIB to the lemo-opuscar library folder"; exit 1; }
PY="$LIB/.venv/bin/python"
NAME=kebakaran-kalimantan
WORKERS=${WORKERS:-3}
cd "$LIB"

# 1. Sample libraries for the wooden/plucked acoustic score (downloaded once if missing)
"$PY" core/audio/sampler.py --need "$HERE/mix.py"

# 2. OFL fonts & stroke-by-stroke glyph skeletons
if [ ! -f "$HERE/fonts/Kalam-Bold.ttf" ] || [ ! -f "$HERE/fonts/PatrickHand-Regular.ttf" ]; then
  sh "$HERE/tools/fonts.sh" "$HERE"
fi
[ -f "$HERE/glyphs.json" ] || "$PY" "$HERE/tools/skeleton.py"

# 3. Export stroke/cue events, render 24 fps picture, mix foley + acoustic score, master -14 LUFS
mkdir -p "$HERE/out" "$HERE/preview"
node core/render/events.mjs "$HERE"
node core/render/video.mjs "$HERE" --fps 24 --workers "$WORKERS" --out "$HERE/out/video.mp4"
"$PY" "$HERE/mix.py"
sh core/render/mux.sh "$HERE/out/video.mp4" "$HERE/out/mix.wav" "$HERE/$NAME.mp4" 24 1

# 4. Reading-time check on every on-screen text block
if node core/render/readcheck.mjs "$HERE" > "$HERE/out/readcheck.txt"; then
  echo "readcheck: ALL PASS"
else
  echo "readcheck: $(grep -c '^BAD' "$HERE/out/readcheck.txt") short holds (see out/readcheck.txt)"
fi
cat "$HERE/out/readcheck.txt"

# 5. Poster frame (full finished poster at 14.5 s) + contact sheet
ffmpeg -v error -y -ss 14.5 -i "$HERE/$NAME.mp4" -frames:v 1 "$HERE/out/poster_raw.png"
"$PY" -c 'import sys; from PIL import Image; Image.open(sys.argv[1]).convert("RGB").save(sys.argv[2], "JPEG", quality=90, optimize=True)' \
  "$HERE/out/poster_raw.png" "$HERE/poster.jpg"

node core/render/still.mjs "$HERE" --range 0.5:15:1.5 --out "$HERE/out/contact" > /dev/null
"$PY" core/render/sheet.py "$HERE/preview/contact_sheet.jpg" $(ls "$HERE/out/contact"/t_*.jpg | sort -V) --cols 5 --w 480

# 6. Final technical checks (loudness + blackdetect)
echo "--- blackdetect ---"
ffmpeg -hide_banner -i "$HERE/$NAME.mp4" -vf blackdetect=d=0.1:pix_th=0.10 -an -f null - 2>&1 | grep blackdetect || echo "blackdetect: 0 black frames"
echo "done: $HERE/$NAME.mp4"
