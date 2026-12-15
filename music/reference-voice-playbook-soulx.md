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
