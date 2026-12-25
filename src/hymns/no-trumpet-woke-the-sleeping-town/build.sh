#!/bin/sh
# Check the hymn, then rebuild its sheet music and audio into ../../../public/hymns/<slug>/.
# Needs python3, node, Google Chrome and macOS afconvert. Rendering the score loads abcjs from cdnjs.
set -e
cd "$(dirname "$0")"
SLUG=$(basename "$PWD")
OUT="../../../public/hymns/$SLUG"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

python3 voice_check.py
node page-check.mjs

"$CHROME" --headless=new --disable-gpu --no-pdf-header-footer --virtual-time-budget=10000 \
  --print-to-pdf="$OUT/sheet-music.pdf" "file://$PWD/score-print.html" 2>/dev/null

python3 make_audio.py
afconvert -f m4af -d aac -b 160000 hymn.wav "$OUT/hymn.m4a"
mv hymn.mid "$OUT/hymn.mid"
rm hymn.wav
echo "Built $OUT"
