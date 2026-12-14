#!/usr/bin/env bash
# Render-farm worker: renders frames A..B of the film at final quality and packs
# them into a visually lossless 10-bit 4:4:4 intermediate for the finishing pass.
#   farm/worker.sh <first> <last> [samples]
# Safe to re-run: frames that already exist are skipped.
set -euo pipefail
cd "$(dirname "$0")/.."
A=$1; B=$2; SPP=${3:-0}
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
ARGS=(--frames "$A-$B" --skip-existing)
[ "$SPP" != "0" ] && ARGS+=(--samples "$SPP")
$PY src/render.py blend/wellness_bracelet_film.blend "$OUT" "${ARGS[@]}" 2>&1 | grep --line-buffered -E "FRAME|Error|Traceback" | tee -a farm/out/render_${A}_${B}.log
N=$(ls "$OUT" | awk -v a="$A" -v b="$B" '{n=substr($0,2,4)+0; if(n>=a&&n<=b)c++} END{print c+0}')
if [ "$N" -ne $((B-A+1)) ]; then echo "INCOMPLETE: $N of $((B-A+1)) frames"; exit 3; fi
ffmpeg -v error -y -framerate 24 -start_number "$A" -i "$OUT/f%04d.png" -frames:v $((B-A+1)) \
  -c:v libx264 -preset slow -crf 5 -pix_fmt yuv444p10le -color_range pc -colorspace bt709 -color_primaries bt709 -color_trc iec61966-2-1 \
  "farm/out/seg_$(printf %04d "$A")_$(printf %04d "$B").mkv"
ls -la farm/out
echo "DONE $A-$B"
