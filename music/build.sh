#!/bin/bash
# Build every music deliverable from the LilyPond source of truth.
#   build/npcf-theme.pdf|.midi      full vocal jingle (engraved + expressive MIDI)
#   build/npcf-cuts.pdf             engraved in-game cuts
#   build/npcf-cut-*.midi           one MIDI per in-game cut
#   build/npcf-notes.json           16-bit note events the game plays
#   build/npcf-theme-band.m4a       FluidSynth "real band" render (WAV kept local)
#   build/npcf-theme-realband.mp3   sampled-instrument band render (realband/PLAYBOOK.md)
# Needs: lilypond, fluidsynth, sox, afconvert (macOS), python3.
# SoundFont: $NPCF_SF2, else MuseScore_General.sf3 (MIT) in ~/Library/Audio/Sounds/Banks.
set -euo pipefail
cd "$(dirname "$0")"
SF2="${NPCF_SF2:-$HOME/Library/Audio/Sounds/Banks/MuseScore_General.sf3}"
mkdir -p build
(
  cd build
  lilypond -s -I .. ../npcf-theme.ly
  lilypond -s -I .. ../npcf-cuts.ly
)
python3 tools/midi2notes.py
python3 tools/vox_export.py
if [ -f "$SF2" ]; then
  fluidsynth -ni -q -g 0.5 -r 48000 -F build/npcf-theme-band.raw.wav "$SF2" build/npcf-theme.midi
  # Normalise, add a short tail, then encode the shareable AAC copy.
  sox -q build/npcf-theme-band.raw.wav build/npcf-theme-band.wav norm -1 pad 0 1.5
  rm build/npcf-theme-band.raw.wav
  afconvert -f m4af -d aac -b 256000 build/npcf-theme-band.wav build/npcf-theme-band.m4a
else
  echo "SoundFont not found at $SF2; skipping the band render" >&2
fi
# Sampled-instrument render, when the libraries have been fetched.
LIB="${NPCF_INSTRUMENTS:-$HOME/Music/npcf-instruments}"
if [ -x "$LIB/bin/sfizz_render" ]; then
  realband/render.sh
else
  echo "Instrument libraries not found; skipping the realistic band render" >&2
  echo "(run music/realband/fetch-instruments.sh once to enable it)" >&2
fi
ls -la build
