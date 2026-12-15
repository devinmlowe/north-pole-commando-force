#!/usr/bin/env python3
"""Cut a SoulX-Singer reference ("prompt") clip out of a sung render of the jingle.

The reference metadata SoulX-Singer needs (words, phonemes, pitches, durations) is
already known for any render of our own score, so no transcription step is needed:
this takes segment 1 of build/soulx/npcf-target.json, cuts the same span out of the
render, measures f0 at the model frame rate (24 kHz, hop 480) and writes both.

Run with the Python of the SoulX-Singer checkout (needs librosa, soundfile):
  <soulx>/.venv/bin/python music/tools/soulx_prompt.py <target.json> <sung.wav> <prompt.wav> <prompt.json>
"""
import json, sys, librosa, numpy as np, soundfile as sf
target, wav, outwav, outjson = sys.argv[1:5]
seg = json.load(open(target))[1]
a, b = seg['time'][0] / 1000, seg['time'][1] / 1000
y, sr = librosa.load(wav, sr=24000, offset=a, duration=b - a)
sf.write(outwav, y, sr)
f0, _, _ = librosa.pyin(y, fmin=120, fmax=900, sr=sr, hop_length=480, frame_length=2048)
f0 = np.nan_to_num(f0)
seg = dict(seg, index='prompt', time=[0, int((b - a) * 1000)], f0=' '.join(f'{x:.1f}' for x in f0))
json.dump([seg], open(outjson, 'w'))
print(len(f0), 'frames', round(b - a, 2), 's voiced', int((f0 > 0).sum()), seg['text'])
