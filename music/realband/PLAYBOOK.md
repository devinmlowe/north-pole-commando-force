# Realistic-band render: playbook

This pipeline turns the theme MIDI that LilyPond writes into a band recording
made from sampled instruments: a real guitar through an amp and cabinet
model, a real bass, a real
drum kit, and real sleigh bells. The lead line is a lead guitar; the arp is
played by the Surge XT synthesizer. It replaces the
General MIDI sound of the FluidSynth render (`build/npcf-theme-band.m4a`) for
anything a person will listen to. The game itself still ships the 16-bit
arrangement (SPEC.md §6); this render is the "real version".

Everything runs headless from the command line on macOS (Apple silicon). No
GUI, no DAW, no paid software.

## Quick start

```sh
music/build.sh                       # LilyPond -> build/npcf-theme.midi (and the rest)
music/realband/fetch-instruments.sh  # one time: ~1.2 GB of samples, sfizz_render, Surge XT
music/realband/render.sh             # -> build/npcf-theme-realband.wav and .mp3
```

`build.sh` runs `render.sh` by itself when the instruments are present, so after
the one-time fetch a normal build also refreshes the realistic render.

Needs: `git`, `cmake` and the Xcode command-line tools (to build sfizz once),
`uv` (Python environment), `lame` (MP3). All are Homebrew packages.

## Approved take (2026-12-14)

Devin approved this sound as the current "real version" of the theme. It is
what `render.sh` produces with no options:

| Part | Sound |
|---|---|
| Rhythm guitar | FreePats DI, rule-based palm mutes, double-tracked L/R through the crunch amp (`amp_board`) and the `Axhom` / `Bestplugins2` cabinets |
| Lead guitar | Same DI an octave below the written line, vibrato and scoop bends, lead amp (`lead_board`), `Bestplugins` cabinet, slightly left |
| Harmony guitar | The lead a diatonic sixth up, own performance, `Bestplugins2` cabinet, slightly right, 2 dB under the lead |
| Bass | Karoryfer Growlybass (dirty) |
| Drums | Karoryfer Big Rusty Drums (basic kit), accented and humanized |
| Sleigh bells | VSCO 2 CE |
| Arp | Surge XT `Plucks/The 1980s` |

The approved render is committed as `build/npcf-theme-realband.mp3`. If you
change the pipeline, render a new take for review instead of overwriting the
approved one silently, and note what changed in the commit message.

## How it works

```
npcf-theme.ly --lilypond--> build/npcf-theme.midi
   |
   | render.py step 1: split per part, humanize, remap drum keys
   v
 lead_gtr.mid  lead_harm.mid  guitar_{l,r}_{open,mute}.mid  bass.mid  arp.mid  drums.mid  sleigh.mid
   |
   | step 2: sfizz_render, one SFZ instrument per part; the arp through
   |         Surge XT (VST3) hosted by pedalboard (48 kHz stereo stems)
   v
 stems (build/npcf-theme-realband.work/*.wav)
   |
   | step 3: guitar DIs -> amp + cabinet IR (guitar.py): rhythm L/R, lead, harmony
   | step 4: pedalboard mix (EQ, compression, delay, reverb, pan) + master bus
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
3. **Guitar: DI samples, palm mutes, amp and cabinet** (`guitar.py`).
   Samples that were distorted one note at a time sound fake on power chords,
   because on a real amp the two notes distort *together* and growl
   (intermodulation). So the guitar is rendered clean from FreePats' direct-input
   (DI) samples and the whole performance then goes through one amp chain:
   noise gate, tight high-pass, overdrive-style mid boost, two gain stages, a
   tone stack, and a convolution with a real miked 4x12-style cabinet impulse
   response. `split_articulations()` decides what a rock rhythm player would
   palm-mute: eighth-note power-chord chugs are muted except the downbeat of each
   bar and accented chords; in single-note riffs the pedal note (lowest note of
   the bar) is muted and the melody notes ring; anything longer than an eighth
   rings. Muted notes play through a variant of the DI instrument with a
   low-pass filter, short decay and lower velocity, before the amp, so the amp
   reacts to them as it would to a real mute.
   The part is double-tracked: two takes (different humanize seeds), each
   through a slightly different amp voicing and a different cabinet IR, panned
   hard left and right, the right side 11 ms late. That is the standard rock
   double-track and makes power chords sound wide and heavy. The amped stems are
   kept as `guitar_l-amp.wav` / `guitar_r-amp.wav` in the work folder.
4. **Lead guitar** (`guitar.py`: `lead_expression`, `lead_board`). The lead
   line plays on the same DI guitar, an octave below the written synth line so
   it sits in the guitar's range. Expression goes in as pitch-bend data: held
   notes (a quarter or longer) get finger vibrato that fades in after the
   attack (about 5.5 Hz, +/-30 cents, varied per note), and notes a half or
   longer are bent up into pitch from a semitone below. The lead amp has more
   gain and a mid boost for sustain, then its own cabinet IR
   (`Bestplugins.wav`), dotted-eighth delay and reverb, centred.
   `--lead synth` puts the Surge XT synth lead back.
   **Twin-guitar harmony:** a second lead guitar plays the line a diatonic
   sixth higher (`harmony_part`, `sixth_above` in `guitar.py`): a minor or major
   sixth, whichever stays in E minor, the way twin-lead bands harmonise. The
   tag's chromatic G# takes the sixth that lands in key (E). It has its own
   timing, vibrato, amp pass and cabinet IR, sits slightly right of the main
   lead (which moves slightly left) and 2 dB under it. The DI samples stop at
   D6, so the harmony uses a copy of the instrument whose top zone stretches to
   G6 (`write_lead_sfz`). `--no-harmony` turns it off.
5. **Synths.** The arp (and the lead with `--lead synth`) play through Surge XT factory patches
   (defaults: `Leads/Classic Lead 1` and `Plucks/The 1980s`, set in
   `SURGE_PATCHES`). `surge.py` hosts the VST3 with pedalboard and loads a patch
   by writing the plugin state: a Surge `.fxp` is a 60-byte VST2 header plus
   the same `sub3` patch blob Surge keeps as its VST3 state, which JUCE wraps
   in XML with its own base64 variant. Surge swaps patches in on the audio
   thread, so `load_patch` runs half a second of silence first and then reads
   the patch name back; the render log prints it, so a patch that failed to
   load shows up as `Init Saw`. Patches vary a lot in level, so Surge stems are
   scaled to a fixed peak before the mix. If Surge XT is missing, or with
   `--no-surge`, the parts fall back to the sample-free SFZ synths in `sfz/`
   (sfizz oscillators with unison detune, filter envelopes and vibrato).
6. **Mix.** Each stem has a pedalboard chain in `mix()`. The script prints each
   stem's RMS level after its chain; use that to balance levels before you
   trust your ears. The master bus is a gentle compressor and a -1 dBFS limiter,
   then peak normalisation and trailing-silence trim.

## Tools and licenses

The rendered audio is ours to use in a commercial game: the sample libraries
are CC0, the cabinet IRs are CC BY 3.0 (credit required, below), and the
tools' licenses (GPL, BSD) cover the software, not the audio it produces. Nothing from these projects is committed to this repo; the
libraries live in `$NPCF_INSTRUMENTS` (default `~/Music/npcf-instruments`).

| Component | Role | License | Source (pinned in `fetch-instruments.sh`) |
|---|---|---|---|
| sfizz `sfizz_render` | Offline SFZ sampler: MIDI + SFZ -> WAV | BSD-2-Clause | github.com/sfztools/sfizz |
| pedalboard 0.9.26 | Mixing effects (JUCE-based) from Python | GPL-3.0 (tool only) | github.com/spotify/pedalboard |
| Surge XT 1.3.4 | Synth for lead and arp (VST3) | GPL-3.0 (tool only; factory patches ship with it) | github.com/surge-synthesizer/surge |
| mido 1.3.3 | MIDI file read/write | MIT | github.com/mido/mido |
| numpy | Audio arrays | BSD-3-Clause | numpy.org |
| FreePats Electric Guitar FSBS direct | Clean DI guitar (Fender), into the amp model | CC0-1.0 | github.com/freepats/electric-guitar-FSBS-direct |
| David Fau Casquel, "Impulse Responses" (`Axhom.wav` rhythm left, `Bestplugins2.wav` rhythm right, `Bestplugins.wav` lead) | Guitar cabinet IRs | **CC BY 3.0, credit required** | archive.org/details/ImpulseResponses (musical-artifacts.com/artifacts/156) |
| Karoryfer Growlybass (dirty mapping) | Electric bass (Squier Jazz) | CC0-1.0 | github.com/sfzinstruments/karoryfer.growlybass |
| Karoryfer Big Rusty Drums (02-basic) | Rock drum kit | CC0-1.0 | github.com/sfzinstruments/karoryfer.big-rusty-drums |
| VSCO 2 Community Edition (sleigh bells only) | Sleigh bells | CC0-1.0 | github.com/sgossner/VSCO-2-CE |
| `sfz/npcf-lead.sfz`, `sfz/npcf-arp.sfz` | Fallback synth lead and arp | ours | this repo |

CC0 needs no attribution. A courtesy credit for FreePats, Karoryfer Samples and
VSCO in the game credits would still be good manners.

**Required credit** (CC BY 3.0) wherever the realistic render ships, such as
the game credits or a video description:

> Guitar cabinet impulse responses by David Fau Casquel, licensed under
> CC BY 3.0 (creativecommons.org/licenses/by/3.0/).

### Options considered and not used

- **FreePats pre-distorted guitar banks (dist1, dist2)**: used in the first
  version. Each note was distorted on its own, so power chords lacked the
  growl of two strings through one amp, and there were no palm mutes.
- **Bestplugins IR packs** (same author, CC BY / BY-ND / BY-SA): the IRs are
  tone-matched to named commercial records. Skipped to keep the clean-room
  rule; the author's own personal IR pack is used instead.
- **"650 Assorted Cabinet Impulses"**: tagged public domain but compiled from
  unknown sources. Provenance unclear, so not used.
- **Neural Amp Modeler and other amp plugins**: would need another prebuilt
  plugin binary and captures whose licenses vary per author. The pedalboard
  chain plus a real cabinet IR does the job with no extra binaries.

- **FluidSynth + General MIDI SoundFonts** (the old render): sounds like MIDI
  because GM banks have one or two samples per instrument and no round robins.
  It stays in `build.sh` as the fallback.
- **Surge XT through `brew install --cask surge-xt`**: the cask runs a
  system-wide pkg installer that needs sudo. `fetch-instruments.sh` unpacks
  the same pinned, checksummed installer instead: the VST3 goes into
  `$NPCF_INSTRUMENTS/plugins/` and the factory data into
  `~/Library/Application Support/Surge XT/`. Devin approved using the
  prebuilt plugin on 2026-12-14.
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
- **Try another synth patch:** `render.sh --arp-patch "Plucks/Hasselhoff"
  --out build/try` (writes `build/try.mp3`). For a synth lead instead of the
  lead guitar add `--lead synth --lead-patch "Leads/Moogy Saw"`.
  Patch names are the folder and file name under
  `~/Library/Application Support/Surge XT/patches_factory/`, or a path to any
  `.fxp`. Make a winner the default in `SURGE_PATCHES`. To design your own,
  open the Surge XT app or plugin, save the patch as `.fxp` into
  `music/realband/patches/`, and pass its path.
- **Change the guitar tone:** rhythm gain, mids and voicing are in
  `amp_board()` in `guitar.py`, the lead tone in `lead_board()`, and the lead's
  vibrato and bends in `lead_expression()`; try another cabinet by pointing `CAB_IRS` in `render.py` at a
  different IR (record its license here). Palm-mute feel is `MUTE_OPCODES`
  (lower `cutoff` = darker, shorter `ampeg_decay` = tighter chug); which notes
  are muted is `split_articulations()`.
- **Render another MIDI file:** `render.sh --midi path.mid --out build/name`
  (writes `build/name.wav` and `build/name.mp3`). The part names in
  `prepare_midi()` must match the MIDI instrument names that
  `partials/band.ily` sets.

## Troubleshooting

- `missing: .../sfizz_render` or a missing `.sfz`: run `fetch-instruments.sh`.
- `sfizz_render failed on <part>`: the error shows the last lines of sfizz's
  log; a bad sample path in an SFZ is the usual cause.
- The log says a Surge part rendered with patch `Init Saw`: the patch did not
  load. Check the name against the `patches_factory` folder.
- `Surge XT not found ... using the SFZ synths`: run `fetch-instruments.sh`.
- A part is silent: check that its MIDI instrument name in `band.ily` still
  matches the name in `prepare_midi()`.
- Stems and per-part MIDI stay in `build/npcf-theme-realband.work/` (ignored by
  git) so you can solo a part by listening to its stem.
