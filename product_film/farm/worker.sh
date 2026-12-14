#!/usr/bin/env bash
# Render-farm worker: renders frames A..B of the film at final quality in chunks
# of 12 frames, packs every chunk into a visually lossless 10-bit 4:4:4
# intermediate (farm/out/seg_AAAA_BBBB.mkv) and, if a branch is given, commits
# and pushes each finished chunk so that no work is lost.
#   farm/worker.sh <first> <last> [samples] [push-branch]
# Safe to re-run: chunks whose segment already exists are skipped.
set -euo pipefail
cd "$(dirname "$0")/.."
A=$1; B=$2; SPP=${3:-32}; BRANCH=${4:-}
CHUNK=12
PY=/opt/bvenv/bin/python
[ -x "$PY" ] || ./setup_env.sh
# textures are regenerated when their generator changed; the scene is always rebuilt (seconds)
H=$(md5sum src/textures.py | cut -d' ' -f1)
if [ ! -f assets/tex/trav_height.npy ] || [ "$(cat assets/tex/.stamp 2>/dev/null)" != "$H" ]; then
  $PY src/textures.py assets/tex; echo "$H" > assets/tex/.stamp
fi
$PY src/build_scene.py 2>&1 | grep -E "saved|Error|Traceback" || true
OUT=farm/frames
mkdir -p "$OUT" farm/out
LOG=farm/out/render_$(printf %04d "$A")_$(printf %04d "$B").log
md5sum assets/tex/trav_height.npy assets/tex/trav_albedo.png | tee -a "$LOG"
a=$A
while [ "$a" -le "$B" ]; do
  b=$((a + CHUNK - 1)); [ "$b" -gt "$B" ] && b=$B
  SEG=farm/out/seg_$(printf %04d "$a")_$(printf %04d "$b").mkv
  if [ ! -s "$SEG" ]; then
    $PY src/render.py blend/wellness_bracelet_film.blend "$OUT" --frames "$a-$b" --samples "$SPP" --skip-existing 2>&1 \
      | grep --line-buffered -E "FRAME|Error|Traceback" | tee -a "$LOG"
    N=$(ls "$OUT" | awk -v a="$a" -v b="$b" '{n=substr($0,2,4)+0; if(n>=a&&n<=b)c++} END{print c+0}')
    if [ "$N" -ne $((b - a + 1)) ]; then echo "INCOMPLETE chunk $a-$b: $N frames" | tee -a "$LOG"; exit 3; fi
    ffmpeg -v error -y -framerate 24 -start_number "$a" -i "$OUT/f%04d.png" -frames:v $((b - a + 1)) \
      -c:v libx264 -preset slow -crf 10 -pix_fmt yuv444p10le -color_range pc -colorspace bt709 -color_primaries bt709 -color_trc iec61966-2-1 \
      "$SEG.tmp.mkv" && mv "$SEG.tmp.mkv" "$SEG"
    for f in $(seq "$a" "$b"); do rm -f "$OUT/f$(printf %04d "$f").png"; done
    if [ -n "$BRANCH" ]; then
      git add -f "$SEG" "$LOG"
      git commit -q -m "render segment $a-$b" || true
      for i in 1 2 3 4; do git push -q origin "HEAD:$BRANCH" && break || sleep $((i * 5)); done
    fi
    echo "SEGMENT $a-$b done" | tee -a "$LOG"
  fi
  a=$((b + 1))
done
ls -la farm/out
echo "DONE $A-$B"
