#!/usr/bin/env python3
"""Blank-slate kid-shout miner: scan the full commercial for every burst that
sounds like the Kool-Aid 'HEY!' reference, ranked by spectral+pitch distance.
Runs on the GPU box (numpy only — no GPU needed for the scan itself; GPU is
reserved for the regeneration pass)."""
import numpy as np, soundfile as sf, json, sys

SR = 24000
x, sr = sf.read('/root/npcf/npfc-eval/ref-commercial-24k.flac')
if x.ndim > 1: x = x.mean(axis=1)
ref, _ = sf.read('/root/npcf/npfc-eval/koolaid-hey-24k.wav')
if ref.ndim > 1: ref = ref.mean(axis=1)

def feat(seg):
    if len(seg) < SR // 4: return None
    # loudness
    rms = float(np.sqrt((seg**2).mean()))
    if rms < 0.02: return None
    sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg))))
    fr = np.fft.rfftfreq(len(seg), 1/sr)
    cen = float((sp * fr).sum() / max(sp.sum(), 1e-12))
    b26 = float(sp[(fr>=2000)&(fr<=6000)].sum() / max(sp.sum(), 1e-12))
    crest = 20*np.log10(max(np.abs(seg).max(),1e-9)/max(rms,1e-9))
    # f0 via autocorr on middle frame
    fr_len = 1024
    m = seg[len(seg)//2 : len(seg)//2 + fr_len]
    c = np.correlate(m, m, 'full')[fr_len-1:]
    lo, hi = int(sr/500), int(sr/120)
    pk = lo + np.argmax(c[lo:min(hi,len(c))]) if hi < len(c) else 0
    f0 = sr/pk if pk and c[pk] > 0.3*c[0] else 0.0
    return dict(rms=rms, cen=cen, b26=b26, crest=crest, f0=f0)

def spec_mag(seg, n=64):
    sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg))))
    bands = np.logspace(np.log10(80), np.log10(8000), n+1)
    idx = np.searchsorted(np.fft.rfftfreq(len(seg), 1/sr), bands)
    e = np.add.reduceat(sp**2, idx[:-1])
    e = e[:n]
    return 10*np.log10(e / max(e.max(), 1e-12))

rf = feat(ref)
rmat = spec_mag(ref)

hop = int(0.05 * sr)
win_ref = len(ref)
results = []
for i in range(int(180*sr), len(x) - win_ref, hop):   # start at 3min mark (music intro done)
    seg = x[i:i+win_ref]
    # quick gate: energy spike like a shout onset
    a = np.sqrt((seg[:win_ref//3]**2).mean())
    b = np.sqrt((seg[-win_ref//3:]**2).mean())
    if max(a, b) < 0.05: continue
    f = feat(seg)
    if not f or abs(f['f0'] - rf['f0']) > rf['f0'] * 0.6: continue
    d_spec = float(np.linalg.norm(spec_mag(seg) - rmat))
    results.append((d_spec, i/sr, {k: round(v,2) for k,v in f.items()}))

results.sort()
top = results[:40]
out = [{'dist': round(d,1), 't': round(t,2), **f} for d, t, f in top]
json.dump(out, open('/root/npcf/npfc-eval/shout-mine.json', 'w'), indent=1)
print('MINED', len(results), 'bursts; top dists:', [round(d,1) for d,_,_ in top[:10]])
for r in out[:15]:
    print(f"t={r['t']:7.2f}s dist={r['dist']:6.1f} f0={r['f0']:5.0f} cen={r['cen']:6.0f}")
print('MINE_DONE')
