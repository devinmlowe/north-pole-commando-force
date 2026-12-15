# Realistic-band render: playbook

This pipeline turns the theme MIDI that LilyPond writes into a band recording
made from sampled instruments: a real distorted guitar, a real bass, a real
drum kit, and real sleigh bells, plus two analog-style synths. It replaces the
General MIDI sound of the FluidSynth render (`build/npcf-theme-band.m4a`) for
anything a person will listen to. The game itself still ships the 16-bit
arrangement (SPEC.md §6); this render is the "real version".

Everything runs headless from the command line on macOS (Apple silicon). No
GUI, no DAW, no paid software.

## Quick start

```sh
music/build.sh                       # LilyPond -> build/npcf-theme.midi (and the rest)
music/realband/fetch-instruments.sh  # one time: ~1.6 GB of samples + build sfizz_render
music/realband/render.sh             # -> build/npcf-theme-realband.wav and .mp3
```

`build.sh` runs `render.sh` by itself when the instruments are present, so after
the one-time fetch a normal build also refreshes the realistic render.

Needs: `git`, `cmake` and the Xcode command-line tools (to build sfizz once),
`uv` (Python environment), `lame` (MP3). All are Homebrew packages.

## How it works

```
npcf-theme.ly --lilypond--> build/npcf-theme.midi
   |
   | render.py step 1: split per part, humanize, remap drum keys
   v
 lead.mid  guitar_l.mid  guitar_r.mid  bass.mid  arp.mid  drums.mid  sleigh.mid
   |
   | step 2: sfizz_render, one SFZ instrument per part (48 kHz stereo stems)
   v
 stems (build/npcf-theme-realband.work/*.wav)
   |
   | step 3: pedalboard mix (EQ, compression, delay, reverb, pan) + master bus
   v
 build/npcf-theme-realband.wav (24-bit) -> lame -V0 -> .mp3
```

1. **MIDI prep.** LilyPond's MIDI is mechanically exact and the drums all play
   at one velocity, which is most of what makes it sound "MIDI". `render.py`
   moves every note by a few milliseconds (Gaussian, seeded, so every render is
   identical), varies velocities, and puts an accent pattern on the drums
   (strong backbeat, on-beat hats louder than off-beat ones). It ends each note
   2 ticks early so repeated notes re-articulate. The vocal staff is left out:
   vocals are a separate workstream.
2. **Drum key map.** LilyPond writes General MIDI drum keys. Big Rusty Drums
   uses its own keymap, so `DRUM_MAP` in `render.py` translates them. GM key 54
   (tambourine) is how the score writes the sleigh bells; it goes to its own
   stem instead of the kit, where 54 is a hi-hat articulation.
3. **Double-tracked guitar.** The guitar part renders twice, through two
   different FreePats distortion banks, panned hard left and right, with
   different humanize seeds and the right side 11 ms late. That is the standard
   rock double-track and makes power chords sound wide and heavy.
4. **Synths without samples.** The lead and arp are SFZ files in `sfz/` that use
   sfizz's built-in oscillators (`sample=*saw`, `*square`) with unison detune,
   filter envelopes and delayed vibrato. Nothing to download, nothing to
   license.
5. **Mix.** Each stem has a pedalboard chain in `mix()`. The script prints each
   stem's RMS level after its chain; use that to balance levels before you
   trust your ears. The master bus is a gentle compressor and a -1 dBFS limiter,
   then peak normalisation and trailing-silence trim.

## Tools and licenses

The rendered audio is ours to use in a commercial game: the sample libraries
are CC0, and the tools' licenses (GPL, BSD) cover the software, not the audio
it produces. Nothing from these projects is committed to this repo; the
libraries live in `$NPCF_INSTRUMENTS` (default `~/Music/npcf-instruments`).

| Component | Role | License | Source (pinned in `fetch-instruments.sh`) |
|---|---|---|---|
| sfizz `sfizz_render` | Offline SFZ sampler: MIDI + SFZ -> WAV | BSD-2-Clause | github.com/sfztools/sfizz |
| pedalboard 0.9.26 | Mixing effects (JUCE-based) from Python | GPL-3.0 (tool only) | github.com/spotify/pedalboard |
| mido 1.3.3 | MIDI file read/write | MIT | github.com/mido/mido |
| numpy | Audio arrays | BSD-3-Clause | numpy.org |
| FreePats Electric Guitar FSBS dist1 + dist2 | Distorted guitar, left + right | CC0-1.0 | github.com/freepats/electric-guitar-FSBS-dist1, -dist2 |
| Karoryfer Growlybass (dirty mapping) | Electric bass (Squier Jazz) | CC0-1.0 | github.com/sfzinstruments/karoryfer.growlybass |
| Karoryfer Big Rusty Drums (02-basic) | Rock drum kit | CC0-1.0 | github.com/sfzinstruments/karoryfer.big-rusty-drums |
| VSCO 2 Community Edition (sleigh bells only) | Sleigh bells | CC0-1.0 | github.com/sgossner/VSCO-2-CE |
| `sfz/npcf-lead.sfz`, `sfz/npcf-arp.sfz` | Synth lead and arp | ours | this repo |

CC0 needs no attribution. A courtesy credit for FreePats, Karoryfer Samples and
VSCO in the game credits would still be good manners.

### Options considered and not used

- **FluidSynth + General MIDI SoundFonts** (the old render): sounds like MIDI
  because GM banks have one or two samples per instrument and no round robins.
  It stays in `build.sh` as the fallback.
- **Plugin instruments (VST3/AU/CLAP) hosted from Python with pedalboard**, such
  as Surge XT (GPL-3.0, free). This works in principle and would give better
  synth patches, but it means loading a downloaded, prebuilt plugin binary
  into a script, and that needs Devin's say-so on this machine. sfizz's
  oscillators cover the two synth parts well enough for now. If we want Surge
  XT later: install it with `brew install --cask surge-xt`, load
  `Surge XT.vst3` with `pedalboard.load_plugin`, and render MIDI messages
  through it in `render.py` instead of `sfizz_render` for the lead and arp.
- **Kontakt libraries** (for example free Native Instruments packs): need
  the Kontakt player, which has no headless or command-line mode.
- **AVL Drumkits** (CC-BY-SA 3.0): free, but ShareAlike. The CC0 Karoryfer
  kits avoid the question.

## Common changes

- **Re-balance the mix:** edit the `Gain(...)` in a stem's chain in `mix()`,
  re-run `render.sh`, and compare the printed RMS levels.
- **Swap a sample library:** add it to `fetch-instruments.sh` with a pinned
  commit, point `sfz_paths()` at its `.sfz`, and record its license in the
  table above. Only CC0, CC-BY or similarly permissive licenses; never
  "non-commercial" ones.
- **Change a drum sound:** Big Rusty Drums keys are listed in
  `$NPCF_INSTRUMENTS/karoryfer.big-rusty-drums/Programs/keymap/keymap.sfz`.
  Change the right-hand side of `DRUM_MAP`.
- **New drum note in the score:** add its GM key to `DRUM_MAP`, or the note is
  dropped from the render.
- **Change how loose it feels:** `jitter_ms` and `vel_spread` per part in
  `prepare_midi()`. Change a `seed` to get a different but still repeatable
  performance.
- **Render another MIDI file:** `render.sh --midi path.mid --out build/name`
  (writes `build/name.wav` and `build/name.mp3`). The part names in
  `prepare_midi()` must match the MIDI instrument names that
  `partials/band.ily` sets.

## Troubleshooting

- `missing: .../sfizz_render` or a missing `.sfz`: run `fetch-instruments.sh`.
- `sfizz_render failed on <part>`: the error shows the last lines of sfizz's
  log; a bad sample path in an SFZ is the usual cause.
- A part is silent: check that its MIDI instrument name in `band.ily` still
  matches the name in `prepare_midi()`.
- Stems and per-part MIDI stay in `build/npcf-theme-realband.work/` (ignored by
  git) so you can solo a part by listening to its stem.
