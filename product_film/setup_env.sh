#!/usr/bin/env bash
# Creates the Python environment used for the whole pipeline (Blender as a module).
set -euo pipefail
VENV=${VENV:-/opt/bvenv}
if [ ! -x "$VENV/bin/python" ]; then
  uv venv --python 3.13 "$VENV"
fi
uv pip install --python "$VENV/bin/python" "bpy==5.3.1" numpy scipy pillow opencv-python-headless
"$VENV/bin/python" -c "import bpy; print('bpy', bpy.app.version_string)"
