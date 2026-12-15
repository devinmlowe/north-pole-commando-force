# Playbook: using a reference voice with SoulX-Singer

How to make the jingle vocal sound like a chosen singer in this pipeline. Read
`build/soulx/README.md` first for the install and the baseline commands.

Each step is marked **verified** (run in this repo's trials) or **untested**
(documented by the tool, not yet run here).

## 1. What a reference does here

SoulX-Singer is zero-shot: it copies the tone of a short reference recording (the
"prompt") at render time. Nothing is trained. A reference therefore controls the
*timbre* of every line. It does not control phrasing; that comes from the score
(section 4) or from a guide vocal (section 5).

The tool reads **one** reference clip, and only the first segment of its metadata.

## 2. Clearing a voice before using it

Only use a voice we have the right to use. In practice:

- the singer gave written permission that names AI voice synthesis and release in
  a commercial game, and
- the recording was made for us (not lifted from a released record), and
- the result is not meant to pass for a recognisable real performer.

Do not use clips from commercial recordings, and do not use the output of a
voicebank whose terms do not allow it. Both existing takes are in that position
and are not cleared: the first uses the tool's bundled demo clip, the male takes
use renders of the Aurelian voicebank, which ships with no terms.

Keep the signed release next to the recording, outside the repo.

## 3. Recording the reference

- 10 to 30 seconds of **singing**, one voice, no backing track, no reverb.
- Sing in the register and intensity the jingle needs: if the take should be
  gritty and loud, the reference must be gritty and loud. The model copies what it
  hears, including strain, breathiness and room sound.
- Phone voice memo in a quiet, soft room is enough. Export WAV if possible.
- Easiest material: have the singer sing a phrase of the jingle itself against a
  click at 144 bpm (see section 3a). Otherwise any song they know.

### 3a. Reference that sings our own score — verified

If the reference is a performance of the jingle in time with the click, its
metadata is already known and no transcription is needed:

```sh
<soulx>/.venv/bin/python music/tools/soulx_prompt.py \
  music/build/soulx/npcf-target.json <reference.wav> prompt.wav prompt.json
```

This cuts segment 1 of the target (10.06 s to 19.73 s on the song timeline: "There's
a hero on patrol..." through "...taking names") and measures f0. The recording
must start at bar 1 of the song for the cut to line up. This is how the male takes
were built, from a synthetic render.

### 3b. Reference that sings anything else — untested

Run the tool's own annotation pipeline, which transcribes words, notes and f0:

```sh
hf download Soul-AILab/SoulX-Singer-Preprocess --local-dir pretrained_models/SoulX-Singer-Preprocess
pip install -r preprocess/requirements.txt
python -m preprocess.pipeline --audio_path <reference.wav> --save_dir <dir> \
  --language English --device cpu --vocal_sep False \
  --max_merge_duration 30000 --midi_transcribe True
```

The tool's README warns that the automatic alignment is imperfect and recommends
correcting it by hand in its MIDI editor. Check the JSON before trusting it.

## 4. Rendering from the score with the reference — verified

```sh
PYTHONPATH=. .venv/bin/python -m cli.inference --device cpu --control score --pitch_shift 0 \
  --model_path pretrained_models/SoulX-Singer/model.pt --config soulxsinger/config/soulxsinger.yaml \
  --prompt_wav_path prompt.wav --prompt_metadata_path prompt.json \
  --target_metadata_path <repo>/music/build/soulx/npcf-target.json \
  --phoneset_path soulxsinger/utils/phoneme/phone_set.json --save_dir out
```

About 3 minutes on an Apple Silicon CPU. Then check and mix:

- pitch: `pitchcheck.py out/generated.wav npcf-target.json` (per-note median f0
  against the score; this trial's copy lives outside the repo and should be moved
  into `music/tools/` when this branch is chosen);
- register: `soulx_meta.py --transpose N --out build/soulx/npcf-target-<name>.json`.
  A shift that is not a multiple of 12 needs the band transposed by the same
  amount. Match the reference's register to the target's;
- never pass `--auto_shift` (it transposes phrase by phrase, out of key).

## 5. Human phrasing: guide vocal — untested

The largest gain in realism. Two routes, both using a sung guide of the whole
jingle (it may be rough, and it may be a different person from the reference):

**Melody control.** Annotate the guide with the pipeline in 3b, then run
`cli.inference` with `--control melody` and the guide's metadata as the target.
The model follows the guide's pitch curve (scoops, vibrato, drift) and its timing.

**Voice conversion.** Converts the guide recording itself into the reference
timbre, keeping everything else about the performance:

```sh
hf download Soul-AILab/SoulX-Singer model-svc.pt --local-dir pretrained_models/SoulX-Singer
python -m preprocess.pipeline ... --midi_transcribe False     # for prompt and guide: writes the f0 .npy files
python -m cli.inference_svc --device cpu --model_path pretrained_models/SoulX-Singer/model-svc.pt \
  --config soulxsinger/config/soulxsinger.yaml \
  --prompt_wav_path prompt.wav --prompt_f0_path prompt_f0.npy \
  --target_wav_path guide.wav --target_f0_path guide_f0.npy \
  --pitch_shift 0 --n_steps 32 --cfg 3.0 --save_dir out
```

`--n_steps` and `--cfg` (sampling steps and guidance strength) exist only on the
conversion command; their effect on quality has not been measured here.

## 6. Combining several reference voices — untested

There is no blend control. Options, most promising first:

1. **Spliced reference.** Join clips from two or three cleared singers into one
   reference of at most about 30 seconds with matching metadata. Expect a tone
   between them that may drift from phrase to phrase.
2. **Chain.** Singer A performs the guide (section 5); singer B is the reference.
   A supplies phrasing, B supplies tone.
3. **Layer.** Render the jingle once per reference and double-track in the mix.

Every singer in a blend needs their own release.

## 7. Without any new recording

Knobs that remain if no human recording is available:

- humanise the score in `soulx_meta.py`: move note starts off the grid, shorten
  notes, add rests for breaths, split long notes into a scoop plus the target pitch;
- mix: double-track, compress, slap delay, group shouts on the chant.

## 8. Kid-shout chant layer — verified workflow + open caveats (2026-12)

What the shout pipeline actually settled on after the eval loops. The chant
("NORTH POLE! COMMANDO FORCE!") is a *layer*, never part of the lead singer's
score control; the lead may sing the line as written OR leave it to this layer.

**Pipeline that works end-to-end (human takes):**

1. Record raw takes with `music/tools/recorder.py` (stdlib, one file:
   serves one page on a free LAN port, PUT `/save/<name>.webm`). Serve and open
   over **http://localhost:<port>** — `getUserMedia` needs a secure context, so
   the LAN IP alone throws "undefined is not an object" in Safari. Each tap
   saves server-side immediately even when the client-side list looks empty.
2. Decode webm→48k mono wav (`ffmpeg -ac 1 -ar 48000`), then large-v3 Whisper
   with `word_timestamps=True`. Keep its per-word spans — they drive step 4.
3. Mix balance that survived listening tests: band −2.5 dB, lead vocal as-is,
   chant bus +4 dB, all through one `sox -m`, `-V2` lame for transient headroom.
   Chant bus FX: highpass 200 + short bright plate (`reverb 18 12`).
4. Grid placement. The chant grid lives in
   `/tmp/mel-targets/target-melody-full.json` segments `vocal_19850_22233` /
   `vocal_39850_42233` (sections start at song t=19.85 s / 39.85 s).

**Two placement modes, ranked by intelligibility:**

- *Per-word quantize* (best alignment): slice each take at its Whisper word
  stamps, tempo-fit each chunk (`sox tempo -s`) onto its slot, sum takes.
  All layers hit sample-identical onsets. Working slots, relative to section
  onset: north +0.00 s, pole +0.40 s, commando +0.82 s, force +1.65 s.
  Reference implementation: `/tmp/npfc-eval/v11e_perword.py` — copy into
  `music/tools/voiceblend/` before it ages out of /tmp.
- *Whole-phrase warp*: stretch one full take across the whole phrase span.
  Natural internal rhythm but layers drift against each other (see caveat).

**Verified pitfalls (do not relearn these):**

- The grid JSON interleaves `<SP>` tokens in text/duration/pitch — parse them
  or every word lands one token late ("commando force!" sounds off-grid).
  This bit three consecutive mixes.
- Layered whole-phrase takes always offset from each other: each take sings
  words at different internal speeds, so envelope cross-correlation shift
  (measured ±20 ms) cannot fix it. Only per-word slicing quantizes properly.
- Stacking ≥3 takes costs literal intelligibility (ASR reads gang stacks as
  barks). 2 stacked takes = width with diction.
- Zero-shot TTS clones (Chatterbox/SoulX CUDA) reproduce prompt-word content
  bleed ("Peek-a-doodle-doo") when prompted with real kid bursts: timbre
  transfers, words don't. Score-control shouts plateaued at "adult choir".
  Conclusion: synthetic shouting from adult references is a dead end; mine or
  record real kids only.

**Open caveats (unresolved, next session):**

- Source-sample quality is the remaining bottleneck — not the pipeline.
  Promising next steps: cleaner isolated-kid source recordings, or mining more
  single-word bursts from long reference videos (the spectral-distance miner,
  `/tmp/npfc-eval/mine_shouts.py`, works: found true kid bursts at t≈183/1539/
  3078 s of the reference video).
- FORCE wants ~0.45 s hang after it per the score (`<SP>` 67 @ +1.816 s);
  current chant clips trim there. Decide whether the hang is sung or shouted.
- Narrator (action-trailer voiceover): Chatterbox clone over `ref-narrator`
  prompt, placed in the intro before verse 1 starts at 6.7 s — usable speech is
  only the first ~6.6 s of the clip (tail is model silence). Not yet
  A/B'd against the final lead render.

**GPU droplet economics:** H100 box ($4.41/h) renders SoulX segments in
13–14 s vs 31–60 s CPU — worth it for batch runs, tear down between sessions.
Chatterbox CUDA install is 10 min (`pip install .` from a fresh clone).

## 9. v12 regression notes — lead control mode + announcer slot (2026-12)

Two regressions found after the v11 "final" mix; both are documented here so
they don't recur:

- **The approved lead sound is SCORE control** (`--control score`), not
  melody control. The v11 mix re-rendered the lead from the old melody guide
  (`target-melody-full.json`), which reverted quality to a pre-v8 state.
  Approved-state recipe: melody JSON `lead-noShout-hang.json` converted to
  score control via grid targets — chants blanked in the lead (kids-only),
  Yukon tokens duration-widened (`yk-C.json` recipe). Any new lead take MUST
  use `--control score`; keep the saved render `lead-dio-v10/generated.wav`
  as the reference state to compare against before mixing.
- **Announcer placement comes from the score**, not judgement:
  `music/partials/vox.ily` writes an Announcer section ("Fast-talking toy
  announcer…Rudolph, Yukon, Hermey…" pitch script) placed at bars 28–32
  (≈45.6 s) over the fading riff BEFORE the tag — never in the intro.
  Confirmed toy-announcer clone renders 14 s and fits the 4-bar slot;
  band ducked −4 dB under it with 1.2 s fade-in / 1.5 s fade-out.

Chant-line-as-written (when wanted): render `grid-target-{0,1}.json`
(`--control score`) and paste each output at its segment onset (19.85 s /
39.85 s). Verified Whisper timing N+0.0/P+0.6/C+1.0/F+1.9 relative — within
~100 ms of written slots. An earlier regression placed the narrator in the
intro instead of the announcer slot — fixed in v12.
