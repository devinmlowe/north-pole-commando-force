# music/

The theme for NORTH POLE! COMMANDO FORCE. LilyPond is the single source of truth;
everything in `build/` is generated from it. Decisions are recorded in SPEC.md §6;
the toolchain rationale is in `npcf-lilypond-toolchain-brief.md`.

## Files

| Path | What it is |
|---|---|
| `npcf-theme.ly` | Full vocal jingle (TV-spot cut, ~60 s) — engraved score + expressive MIDI |
| `npcf-cuts.ly` | In-game 16-bit cuts: title intro, 16-bar loop, start/clear/game-over stingers |
| `partials/*.ily` | One file per part (vox, lyrics, lead, guitar, bass, arp, drums, harmony) plus score templates (`band.ily`) |
| `realband/` | Sampled-instrument band render: `render.sh`, SFZ synths, and the [playbook](realband/PLAYBOOK.md) |
| `tools/midi2notes.py` | Converts the cut MIDI files to `build/npcf-notes.json` for the game |
| `build.sh` | Builds everything below |

## Outputs (`build/`)

| File | Use |
|---|---|
| `npcf-theme.pdf`, `npcf-theme.midi` | Engraved jingle with lyrics; MIDI kept for the future live-band session |
| `npcf-theme-band.m4a` | FluidSynth General MIDI render, kept as a fallback (WAV master is git-ignored) |
| `npcf-theme-realband.mp3` | Realistic band render from sampled instruments (WAV master is git-ignored); see `realband/PLAYBOOK.md` |
| `npcf-cuts.pdf`, `npcf-cut-*.midi` | Engraved and MIDI versions of each in-game cut |
| `npcf-notes.json` | The note events the game's Web Audio sequencer plays |

## Build

```sh
music/build.sh            # needs lilypond, fluidsynth, sox, afconvert, python3
NPCF_SF2=/path/to/bank.sf2 music/build.sh   # use a different SoundFont
music/realband/fetch-instruments.sh         # once: sample libraries for the realistic render
```

## Editing rules

- Keep every pitched staff in the cuts monophonic except Guitar, which may hold
  two-note power chords. The converter fails loudly if a part breaks this,
  because each staff maps to one chip channel (see the header of `npcf-cuts.ly`).
- Never quote an existing melody. The parody is in the idiom, not the notes.
