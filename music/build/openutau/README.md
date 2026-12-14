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
