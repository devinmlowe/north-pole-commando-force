#!/usr/bin/env python3
"""Turn build/npcf-vox.json into SoulX-Singer "score control" target metadata.

SoulX-Singer (Apache-2.0, https://github.com/Soul-AILab/SoulX-Singer) sings from a
JSON list of segments. Per note it wants the whole word, the word's phonemes
(en_ + ARPAbet joined by '-'), a MIDI pitch, a duration in seconds and a type:
1 = rest (<SP>), 2 = first note of a word, 3 = a further note of the same word.

Run with the Python of the SoulX-Singer checkout (needs its g2p_en):
  <soulx>/.venv/bin/python music/tools/soulx_meta.py [--transpose N]
Writes music/build/soulx/npcf-target.json.
"""
import argparse
import json
import re
from pathlib import Path

from g2p_en import G2p

MUSIC = Path(__file__).resolve().parent.parent
PHRASE_GAP = 0.4   # a silence this long (seconds) starts a new segment
PAD = 0.15         # rest added before and after each segment
# Pronunciations the dictionary gets wrong for this cast.
OVERRIDES = {"rudolph's": "en_R-UW1-D-AA0-L-F-S"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--transpose", type=int, default=0, help="semitones to shift the written melody")
    ap.add_argument("--out", default="build/soulx/npcf-target.json", help="output path, relative to music/")
    ap.add_argument("--top", type=int, default=77, help="highest MIDI note sung as written (default F5)")
    args = ap.parse_args()
    notes = json.loads((MUSIC / "build/npcf-vox.json").read_text())["notes"]
    g2p = G2p()
    phones = {}

    def phoneme(word):
        clean = re.sub(r"[^A-Za-z']", "", word).lower()
        if clean not in phones:
            phones[clean] = OVERRIDES.get(clean) or "en_" + "-".join(p for p in g2p(clean) if p.strip())
        return clean, phones[clean]

    phrases, current = [], []
    for n in notes:
        if current and n["start"] - (current[-1]["start"] + current[-1]["dur"]) >= PHRASE_GAP:
            phrases.append(current)
            current = []
        current.append(n)
    phrases.append(current)

    segments = []
    for ph in phrases:
        t0 = ph[0]["start"] - PAD
        text, phon, pitch, ntype, dur = ["<SP>"], ["<SP>"], [0], [1], [PAD]
        for i, n in enumerate(ph):
            end = n["start"] + n["dur"]
            nxt = ph[i + 1]["start"] if i + 1 < len(ph) else end
            gap = nxt - end
            word, p = phoneme(n["word"])
            text.append(word); phon.append(p)
            pitch.append(n["midi"] + args.transpose)
            ntype.append(2 if n["si"] == 0 else 3)
            if 0 < gap < 0.12:      # tiny gap: sing through it
                dur.append(n["dur"] + gap)
            else:
                dur.append(n["dur"])
                if gap > 0:
                    text.append("<SP>"); phon.append("<SP>"); pitch.append(0); ntype.append(1); dur.append(gap)
        text.append("<SP>"); phon.append("<SP>"); pitch.append(0); ntype.append(1); dur.append(PAD)
        # Phrases that climb past the singer's comfortable top are sung an octave
        # down: the model otherwise drops single high notes by itself, mid-phrase.
        if max(pitch) > args.top:
            pitch = [p - 12 if p else 0 for p in pitch]
        start_ms = round(t0 * 1000)
        end_ms = round((t0 + sum(dur)) * 1000)
        segments.append({
            "index": f"vocal_{start_ms}_{end_ms}",
            "language": "English",
            "time": [start_ms, end_ms],
            "duration": " ".join(f"{d:.3f}" for d in dur),
            "text": " ".join(text),
            "phoneme": " ".join(phon),
            "note_pitch": " ".join(str(p) for p in pitch),
            "note_type": " ".join(str(t) for t in ntype),
        })
    dest = MUSIC / args.out
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(segments, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {dest.relative_to(MUSIC.parent)}: {len(segments)} segments")
    for s in segments:
        print(f"  {s['time'][0] / 1000:6.2f}-{s['time'][1] / 1000:6.2f}s  {s['text']}")


if __name__ == "__main__":
    main()
