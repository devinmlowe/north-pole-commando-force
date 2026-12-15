#!/usr/bin/env python3
"""v11e: per-word quantization. Each take sliced at its Whisper word stamps,
each chunk tempo-fitted to its grid slot -> all layers' onsets identical."""
import numpy as np, wave, subprocess, io

SR = 48000
T = '/tmp/npfc-eval'

# corrected grid word slots (seconds relative to section onset)
SLOTS = [('n', 0.000, 0.40),   # north pickup, given a little room to breathe
         ('p', 0.400, 0.42),
         ('c', 0.820, 0.83),   # com-man-do region ends where force starts
         ('f', 1.650, 0.45)]   # force + short hang

# (file, {word: (start,end)} from large-v3 word timestamps)
TAKES = [
    ('take-02-1797366432912.wav', {'n':(0.76,1.50),'p':(1.44,1.90),'c':(2.78,3.58),'f':(3.48,3.95)}),
    ('take-08-1797366465242.wav',  {'n':(-0.04,0.85),'p':(0.79,1.71),'c':(1.65,3.73),'f':(3.67,4.55)}),
    ('take-21-1797366514320.wav',  {'n':(-0.05,0.72),'p':(0.66,1.05),'c':(0.99,1.89),'f':(1.83,2.35)}),
]

def load(path):
    out = subprocess.run(['sox', path, '-r', str(SR), '-c', '1', '-b', '16', '-t', 'wav', '-'],
                         capture_output=True)
    w = wave.open(io.BytesIO(out.stdout))
    return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)/32768

def stretch(x, factor):
    if abs(factor-1) < 1e-4 or len(x) < SR//20: return x
    p = subprocess.run(['sox','-t','f32','-r',str(SR),'-c','1','-','-t','f32','-',
                        'tempo','-s',f'{factor:.5f}'], input=x.astype(np.float32).tobytes(),
                       capture_output=True)
    return np.frombuffer(p.stdout, dtype=np.float32)

def voiced(x, thr=0.01):
    e = np.abs(x); nz = np.where(e > thr)[0]
    return x[nz[0]:nz[-1]+1] if len(nz) else x

# slice + fit each word chunk
wordclips = []   # list over takes of list over slots of np arrays
for fn, words in TAKES:
    src = load(f'{T}/human-takes/{fn}')
    per = []
    for wi,(w,(a,b)) in enumerate(zip([w for w,_,_ in SLOTS], [wd for _,wd in sorted(words.items())])):
        pass
    for w,_,_ in SLOTS:
        a,b = words[w]
        seg = src[max(0,int(a*SR)):int(b*SR)]
        seg = voiced(seg)
        need = dict((k,d) for k,_,d in SLOTS)[w]*SR*0.97
        f = len(seg)/max(need,1)
        y = stretch(seg, f)[:int(need)]
        if len(y) < need: y = np.concatenate([y, np.zeros(int(need)-len(y))])
        per.append(y)
    wordclips.append(per)

def place(buf, clip, t_abs, gain, pan):
    s0 = int(t_abs*SR); s1 = min(len(buf[0]), s0+len(clip))
    gl, gr = np.cos((pan+1)*np.pi/4)*1.414, np.sin((pan+1)*np.pi/4)*1.414
    c = clip[:s1-s0]*gain
    buf[0][s0:s1] += c*gl; buf[1][s0:s1] += c*gr

SONGLEN = int(65.75*SR)
chans = [np.zeros(SONGLEN, np.float32), np.zeros(SONGLEN, np.float32)]
for sec_t in (19.85, 39.85):
    for vi, per in enumerate(wordclips):
        for (w,t0,dur), clip in zip(SLOTS, per):
            place(chans, clip, sec_t+t0, gain=[1.0,.85,.78][vi], pan=[-0.5,0.5,0.0][vi])
y = np.stack(chans)
pcm = (np.clip(y.T,-1,1)*32767).astype('<i2')
w = wave.open(f'{T}/chant-A4.wav','w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes(pcm.tobytes()); w.close()
print('A4_DONE')
