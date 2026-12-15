#!/bin/bash
# Render build/npcf-theme-realband.{wav,mp3} from build/npcf-theme.midi.
# Run music/build.sh first so the MIDI is current. Needs uv and lame.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
LIB="${NPCF_INSTRUMENTS:-$HOME/Music/npcf-instruments}"
VENV="$LIB/.venv"
if [ ! -x "$VENV/bin/python" ]; then
  uv venv --quiet -p 3.12 "$VENV"
fi
uv pip install --quiet -p "$VENV/bin/python" -r "$HERE/requirements.txt"
exec "$VENV/bin/python" "$HERE/render.py" "$@"
