# OpenUtau / DiffSinger trial

Vocal for the jingle sung at written pitch by the DiffSinger engine inside
[OpenUtau](https://github.com/stakira/OpenUtau) (MIT), with the free CHiAKi voicebank.

**Credit (required by the voicebank terms): Vocal: CHiAKi (DiffSinger).**
CHiAKi v1.8.1, <https://chiaki.ch/en/character/chiaki>. Songs and games made with
the voice may be released, including commercially, with that credit. The voicebank
itself is not in this repo and must not be redistributed on its own.

- `npcf-theme-openutau-mix.mp3` — vocal over the FluidSynth band render
- `npcf-theme-openutau-vocal-only.mp3` — the vocal stem (light reverb)
- `npcf-vox.ustx` — the OpenUtau project (opens in the desktop app for hand-tuning)

Measured against the score: 120 of 120 notes within half a semitone.

## Male rock retry (Aurelian)

Second take with a male voice, after the request for a male rock tenor:

- `npcf-theme-openutau-male-mix.mp3` — male vocal over the band render
- `npcf-theme-openutau-male-vocal-only.mp3` — the male vocal stem
- `npcf-vox-male.ustx` — the OpenUtau project for this take

Voice: Aurelian Silva for DiffSinger v108 by AlexFloareaVT
(<https://github.com/AlexFloareaVT/Aurelian_DS>), sung at written pitch (E4 to G#5).
No free DiffSinger voice with a rock or growl mode was found, and this bank has no
tension control, so the rasp is added afterwards: a high-passed overdriven copy is
mixed under the clean vocal (`sox ... highpass 900 overdrive 22 25 lowpass 7000`,
45% under the clean signal, then a light compressor). 120 of 120 notes within half
a semitone.

**Not cleared for release.** The voicebank ships with no terms of use at all, so
commercial or game use needs the author's written permission first. Its
`character.yaml` also lacks the `subbanks` entry current OpenUtau requires; add

```yaml
subbanks:
- {color: '01: Aurelian', prefix: '', suffix: Aurelian, tone_ranges: [C1-B7]}
```

to the local copy and pass `Aurelian_DS_v108` as the singer id.

### Lower-register versions

The written line (E4 to G#5) sits high for a male voice, so two lower takes:

- `npcf-theme-openutau-male-oct-*.mp3` — vocal an octave down (E3 to G#4), band
  unchanged in E minor. 119 of 120 notes within half a semitone.
- `npcf-theme-openutau-male-low4-*.mp3` — whole song down a fourth to B minor,
  vocal B3 to D#5. 120 of 120 notes within half a semitone.

The host takes the shift as a fifth argument (`... Aurelian_DS_v108 -5`). For the
trial the band was lowered with `music/tools/midi_transpose.py` on the built MIDI
(drums untouched) and re-rendered; if this key is chosen, the LilyPond source and
the in-game cuts get transposed properly instead.

## Reproduce (no desktop app needed)

OpenUtau has no command-line mode, so `music/tools/openutau-host/` is a small
console program that drives OpenUtau's own core library: it builds the project
from `build/npcf-vox.json`, saves the `.ustx`, runs the English DiffSinger
phonemizer and renders the WAV. The whole jingle takes a few seconds on Apple Silicon.

```sh
git clone https://github.com/stakira/OpenUtau && cd OpenUtau    # needs the .NET 10 SDK
cp -r <repo>/music/tools/openutau-host NpcfHost
# unzip Chiaki.zip (huggingface.co/chiakic/chiaki-diffsinger) into ~/Library/OpenUtau/Singers/Chiaki
dotnet build NpcfHost/NpcfHost.csproj -c Release
dotnet NpcfHost/bin/Release/net10.0/OpenUtau.Test.dll <repo>/music/build/npcf-vox.json out.ustx out.wav Chiaki
```

The host's assembly is named `OpenUtau.Test` on purpose: OpenUtau grants that name
access to the internals the host needs. It was written against OpenUtau commit
`2654b58`; a later commit may need small changes.

Lyrics: the first note of a word carries the whole word, later notes of the same
word carry `+`, which tells the phonemizer to move to the next syllable.
