#!/usr/bin/env python3
"""Export the vocal line as note+lyric data for singing synthesizers.

Reads build/npcf-vox.midi (notes, from npcf-theme.ly) and partials/lyrics.ily
(for word boundaries, which MIDI lyric events do not keep) and writes
build/npcf-vox.json: one entry per sung note, in order.

  start/dur  seconds from the top of the jingle at the score tempo
  beat/beats the same in quarter notes
  midi       MIDI note number
  syl        the syllable sung on this note
  word       the whole word, wi = word index, si = syllable index within it
Stdlib only.
"""
import json
import re
from pathlib import Path

from midi2notes import parse_midi

MUSIC = Path(__file__).resolve().parent.parent
ORDER = ["lyrVerseOne", "lyrChant", "lyrVerseTwo", "lyrChantTwo", "lyrTag"]


def lyric_words():
    src = (MUSIC / "partials/lyrics.ily").read_text()
    words = []
    for name in ORDER:
        body = re.search(name + r"\s*=\s*\\lyricmode\s*\{(.*?)\}", src, re.S).group(1)
        body = re.sub(r"%.*", "", body)
        current = []
        tokens = body.split()
        for i, tok in enumerate(tokens):
            if tok == "--":
                continue
            current.append(tok)
            if i + 1 < len(tokens) and tokens[i + 1] == "--":
                continue
            words.append(current)
            current = []
    return words


def main():
    division, tempo, tracks = parse_midi(MUSIC / "build/npcf-vox.midi")
    notes = sorted(n for tr in tracks for n in tr["notes"])
    words = lyric_words()
    syllables = [(wi, si, syl, "".join(w)) for wi, w in enumerate(words) for si, syl in enumerate(w)]
    if len(syllables) != len(notes):
        raise SystemExit(f"{len(syllables)} syllables but {len(notes)} notes: lyrics and melody are out of step")
    sec = tempo / 1e6 / division
    out = []
    for (start, end, key, _vel, _ch), (wi, si, syl, word) in zip(notes, syllables):
        out.append({
            "start": round(start * sec, 4), "dur": round((end - start) * sec, 4),
            "beat": round(start / division, 4), "beats": round((end - start) / division, 4),
            "midi": key, "syl": syl, "word": word, "wi": wi, "si": si,
        })
    data = {"format": "npcf-vox/1", "bpm": round(60e6 / tempo, 2), "notes": out}
    dest = MUSIC / "build/npcf-vox.json"
    dest.write_text(json.dumps(data, ensure_ascii=False, indent=0).replace("\n", "").replace("},{", "},\n{") + "\n")
    print(f"wrote {dest.name}: {len(out)} notes, {len(words)} words")


if __name__ == "__main__":
    main()
