#!/usr/bin/env python
"""v8 vocal bus: consonant bite, breath insertion, and used by the shout mix.

- Presence lift + light harmonic exciter on the whole vocal bus so consonant
  transients cut through (reverb was smearing them).
- Detects phrase gaps >= 350 ms in the vocal bus and inserts a filtered-noise
  inhale ~120 ms before the next onset. Takes breath character seed from
  position so repeats differ slightly.
Outputs /tmp/vocals-v8.wav (48k stereo).
"""
import wave, numpy as np, sys

def load(p):
    w = wave.open(p); sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)/32768.
    return x.reshape(-1, w.getnchannels()).mean(axis=1) if w.getnchannels()==2 else x, sr

src, out = sys.argv[1], sys.argv[2]
x, sr = load(src)
# presence shelf via simple first-order filters
def hp(x, fc):
    a = np.exp(-2*np.pi*fc/sr); y = np.empty_like(x); prev=0.; px=0.
    for i,v in enumerate(x):
        y[i]=a*(prev+v-px); prev=y[i]; px=v
    return y
excite = np.tanh(2.2*hp(x, 2800))*0.28       # HF harmonics -> consonant bite
x = x*1.05 + excite

rng = np.random.default_rng(7)
env_thr = 0.02
win = int(0.01*sr)
e = np.convolve(np.abs(x), np.ones(win)/win, 'same')
quiet = e < env_thr
gaps=[]; i=0
while i < len(x):
    if quiet[i]:
        j=i
        while j<len(x) and quiet[j]: j+=1
        if (j-i) >= 0.35*sr and j < len(x)-int(0.12*sr):
            gaps.append(j)
        i=j
    else: i+=1
for onset in gaps:
    pos = onset - int(0.12*sr)
    n = int(rng.uniform(0.10,0.17)*sr)
    t = np.linspace(0,1,n)
    br = rng.normal(0,1,n)
    # crude bandpass: difference of two one-pole lows
    def lp(z,fc):
        a=np.exp(-2*np.pi*fc/sr); y=np.empty_like(z); s=0.
        for k,v in enumerate(z): s=a*s+(1-a)*v; y[k]=s
        return y
    br = lp(br,2600)-lp(br,350)
    envl = np.sin(np.pi*np.minimum(t/0.6,1))**2 * (t<0.65) + \
           np.exp(-((t-0.75)**2)/0.004)*(t>=0.55)
    br *= envl * 0.11
    end=min(len(x),pos+n)
    x[pos:end]+=br[:end-pos]*np.linspace(1,0,end-pos)[:len(br[:end-pos])] if end-pos<n else br[:end-pos]
m = np.abs(x).max(); x *= 0.94/m
w = wave.open(out,'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((x*32767).astype(np.int16).tobytes())
print(f"breaths inserted at {len(gaps)} onsets -> {out}")
