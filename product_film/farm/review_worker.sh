#!/usr/bin/env bash
# Renders a list of single frames at final quality (for the blind review round).
#   farm/review_worker.sh <tag> <comma separated frames> [samples]
set -euo pipefail
cd "$(dirname "$0")/.."
TAG=$1; LIST=$2; SPP=${3:-32}
PY=/opt/bvenv/bin/python
[ -x "$PY" ] || ./setup_env.sh
# textures are regenerated when their generator changed; the scene is always rebuilt (seconds)
H=$(md5sum src/textures.py | cut -d' ' -f1)
if [ ! -f assets/tex/trav_height.npy ] || [ "$(cat assets/tex/.stamp 2>/dev/null)" != "$H" ]; then
  $PY src/textures.py assets/tex; echo "$H" > assets/tex/.stamp
fi
$PY src/build_scene.py 2>&1 | grep -E "saved|Error|Traceback" || true
OUT=farm/out/review_$TAG
mkdir -p "$OUT"
$PY src/render.py blend/wellness_bracelet_film.blend "$OUT" --list "$LIST" --samples "$SPP" --fmt JPEG --skip-existing 2>&1 \
  | grep --line-buffered -E "FRAME|Error|Traceback" | tee -a "$OUT/render.log"
md5sum assets/tex/trav_height.npy assets/tex/trav_albedo.png | tee "$OUT/tex.md5"
ls -la "$OUT"
echo "DONE $TAG"
