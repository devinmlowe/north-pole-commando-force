# Playbook: using a reference voice with OpenUtau / DiffSinger

How to make the jingle vocal sound like a chosen singer in this pipeline. Read
`build/openutau/README.md` first for the install and the baseline commands.

Each step is marked **verified** (run in this repo's trials) or **untested**.
Section 4 comes from general knowledge of the DiffSinger tooling, not from a run
here; check the current upstream docs before starting it.

## 1. What "reference voice" means here

DiffSinger does not copy a voice from a short clip. A voice is a trained model
(a "voicebank"). So there are three ways a chosen voice can enter this pipeline,
from cheapest to most expensive:

| Route | Voice data needed | Effort |
|---|---|---|
| A. Pick or blend existing voicebanks | none | minutes |
| B. Render here as a guide, convert the tone with SoulX-Singer | 10–30 s of singing | minutes |
| C. Train a voicebank of the singer | 30 min to several hours of singing | days, GPU |

Whatever the route, OpenUtau's job stays the same: it is the only stage in either
pipeline where phrasing can be edited note by note (section 5).

## 2. Clearing a voice before using it

- An existing voicebank: read its terms file. Look for commercial use, use in
  games, the credit line, and whether its output may be fed to other AI voice
  tools (many forbid that, which rules out route B for that bank). CHiAKi allows
  released works with the credit "Vocal: CHiAKi (DiffSinger)". Aurelian, used for
  the male takes, ships with **no** terms and is not cleared.
- A real singer (routes B and C): written permission that names AI voice
  synthesis, model training if route C, and release in a commercial game. Record
  the material for us; never take it from released records. Keep the release
  outside the repo.

## 3. Route A — existing voicebanks

**Install and render — verified.** Unzip the bank into
`~/Library/OpenUtau/Singers/<Folder>` and pass the folder name as the singer id:

```sh
dotnet NpcfHost/bin/Release/net10.0/OpenUtau.Test.dll \
  <repo>/music/build/npcf-vox.json out.ustx out.wav <Folder> [semitones]
```

Check the log line `singer found: True ... renderer: DIFFSINGER` and a phoneme
count above zero; a missing singer silently renders test tones. Banks made for
older OpenUtau may lack the `subbanks` entry in `character.yaml` (see the README).

**What to look for in a bank.** Open its folder:

- `dspitch/` — a pitch model. Without it (Aurelian) the pitch is ruler-flat
  between notes, the main cause of the robotic sound. Prefer banks that have it.
- `dsvariance/` and `use_tension_embed`, `use_breathiness_embed`,
  `use_voicing_embed`, `use_energy_embed` in `dsconfig.yaml` — which expression
  curves the bank responds to. Tension is the one that gives a pushed, rock tone.
- more than one entry under `subbanks` / `speakers` — voice colors that can be mixed.

**Blending voices inside one bank — untested.** A multi-speaker bank lists each
voice as a subbank "color". The renderer builds a per-frame speaker mix from
curves, so colors can be blended by percentage and changed over a phrase; per
note, the `clr` expression picks a color outright. Both of our banks have a
single speaker, so this needs another bank (for example one with soft, hard and
power colors).

Blending across two different banks is not possible in the engine; layer the two
renders in the mix instead.

## 4. Route C — train a voicebank of the singer — untested

Only worth it if this pipeline is chosen and one voice will be reused a lot.

1. Record 30 minutes to a few hours of dry solo singing across the range and
   intensities needed, including loud, gritty phrases if those are wanted.
2. Segment and label it: lyrics per phrase, then forced alignment to phonemes
   (the community uses SOFA or Montreal Forced Aligner), then hand correction.
3. Train with the openvpi DiffSinger repository: an acoustic model, and a variance
   model for duration, pitch and the tension/breathiness curves. Needs a GPU; the
   mini's CPU is not practical. A rented GPU for a day or two is typical.
4. Export to ONNX and assemble the OpenUtau folder (`character.yaml`,
   `dsconfig.yaml`, `dsdur/`, `dspitch/`, `dsvariance/`, `dsvocoder/`).
   Vocoders carry their own licence; check it allows the release.
5. Render with the host as in section 3.

## 5. Route B — OpenUtau as the guide, tone from a reference — verified in part

This is what the male SoulX-Singer takes on `vocals/soulx-singer` already do: a
DiffSinger render supplies a sung clip, SoulX-Singer supplies the final voice.
The verified part used the render only as a 10-second *reference*. The stronger
version, untested, uses the whole OpenUtau render as a *guide* and a real
singer's clip as the reference, through SoulX-Singer's voice-conversion command;
see `music/reference-voice-playbook-soulx.md` on that branch, section 5.

That combination gives hand-editable phrasing (here) plus a real human tone
(there), with only 10–30 seconds of recording.

## 6. Making the performance less mechanical — untested unless noted

Open `build/openutau/npcf-vox*.ustx` in the OpenUtau desktop app, or extend the
host to write these when it builds the project:

- **Timing**: nudge note starts off the grid, shorten phrase-final notes, leave
  gaps for breaths; add `AP` (breath) notes between lines.
- **Pitch**: per-note vibrato, and pitch-bend points for scoops into high notes
  and falls at phrase ends; `pitd` for a freehand pitch curve.
- **Tone curves** (only if the bank supports them): `tenc` tension, `brec`
  breathiness, `voic` voicing, `genc` gender/formant, `dyn` loudness.
- **Register**: the host's transpose argument — verified. A shift that is not a
  multiple of 12 needs the band moved by the same amount
  (`music/tools/midi_transpose.py` for a trial).
- **Post**: the overdrive grit in the README is a stand-in for real rasp —
  verified. Double-tracking, compression and slap delay help more than more
  distortion.
