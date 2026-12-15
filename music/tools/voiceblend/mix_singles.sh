#!/bin/bash
# Mix each single-voice take over the band render (band -7dB under vocal, light verb).
set -euo pipefail
cd ~/git/npcf-v-soulx/music/build
NAME=${1:-singles}
OUT=mixout-$NAME
mkdir -p "$OUT"
for id in "$@"; do
  [ "$id" = "singles" ] && continue
  v=soulx/out-$id/generated.wav
  # vocal timeline starts 6.7 s into the song; pad start/end to band length
  sox $v -r 48000 -c 2 mixtmp/${id}-st.wav pad 6.7 11.5 reverb 12
  sox -m mixtmp/band.wav "|sox mixtmp/${id}-st.wav -p gain -3" "$OUT/npcf-theme-${id}-mix.wav" trim 0 70.36
  lame --quiet -V3 "$OUT/npcf-theme-${id}-mix.wav" "$OUT/npcf-theme-${id}-mix.mp3"
  echo "mixed $id: $(soxi -D $OUT/npcf-theme-${id}-mix.wav)s"
done