#!/usr/bin/env python
"""Build melody-control targets from the score target: a continuous f0 curve
(50 fps) with smooth portamento between notes and ghost glides through rests,
plus longer phrase-final notes (hang into the trailing rest).

Also emits per-segment targets so individual sections can be re-rendered or
layered without touching the rest of the song timeline."""
import json, math, os, random, sys

SR_FRAME = 50          # model hop: 480 samples @ 24 kHz
GLIDE_FRAMES = 1       # ~20 ms smoothing (single frame; 5 ms is sub-frame at 50 fps)
HANG_S = 0.45          # extra hold on phrase-final notes

def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)

def build(seg):
    durs = [float(x) for x in seg["duration"].split()]
    pitches = [int(x) for x in seg["note_pitch"].split()]
    # phrase-final hang: last voiced token borrows from the trailing rest(s)
    last_voiced = max(i for i, p in enumerate(pitches) if p > 0)
    borrow = HANG_S
    j = last_voiced + 1
    while j < len(durs) and borrow > 0:
        take = min(borrow, max(0.0, durs[j] - 0.06))
        durs[j] -= take; durs[last_voiced] += take; borrow -= take
        j += 1
    n = sum(int(round(d * SR_FRAME)) for d in durs)
    f0 = [0.0] * n
    # place events (frame ranges, hz)
    ev = []
    pos = 0
    for d, p in zip(durs, pitches):
        fr = int(round(d * SR_FRAME))
        if p > 0:
            ev.append([pos, pos + fr, p])
        else:
            ev.append([pos, pos + fr, None])
        pos += fr
    # hang shift already folded into durations -> recompute event spans above
    for k, e in enumerate(ev):
        if e[2] is None:
            continue
        c = 6.0 * (hash((k, e[2])) % 1000 - 500) / 500 / 100  # +-6 cents
        e[2] = hz(e[2]) * 2 ** (c / 12)
    # fill: rests get ghost-glide interpolation between neighbours
    for k, e in enumerate(ev):
        s, t, p = e
        if p is not None:
            for i in range(s, t):
                f0[i] = p
    def center(i, which):  # frame index -> nearest filled value side
        return i
    # interpolation over rest spans
    prev = None
    for k, (s, t, p) in enumerate(ev):
        if p is None:
            nxt = next((ev[m][2] for m in range(k + 1, len(ev)) if ev[m][2]), None)
            if prev and nxt:
                for i in range(s, t):
                    a = (i - s + 1) / (t - s + 1)
                    f0[i] = math.exp(math.log(prev) * (1 - a) + math.log(nxt) * a)
        else:
            prev = p
    # portamento: cosine glides across boundaries (skip SP boundaries)
    for k in range(len(ev) - 1):
        (s1, t1, p1), (s2, t2, p2) = ev[k], ev[k + 1]
        if p1 is None or p2 is None or abs(p2 - p1) < 1.0:
            continue
        bnd, g = s2, GLIDE_FRAMES
        lo, hi = max(s1, bnd - g // 2), min(t2, bnd + g - g // 2)
        for i in range(lo, hi):
            a = (i - (bnd - g // 2)) / g
            sm = 0.5 - 0.5 * math.cos(math.pi * a)  # smoothstep
            f0[i] = math.exp(math.log(p1) * (1 - sm) + math.log(p2) * sm)
    # vibrato on long notes (>= 0.5 s): slow ramp-in, drifting rate/depth,
    # random phase — machine-regular vibrato is what reads as "synthesized"
    for k, (s, t, p) in enumerate(ev):
        if not p or t - s < 25:
            continue
        rng = random.Random(hash((k, s)) & 0xffffffff)
        rate = rng.uniform(5.0, 6.3)          # Hz, varies per note
        depth = 0.008 * rng.uniform(0.7, 1.3) # and varies in size
        phase = rng.uniform(0, 2 * math.pi)
        delay = rng.randint(8, 18)            # starts between 160-360 ms
        ramp_n = max(20, int((t - s) * 0.5))  # full strength ~ halfway into the note
        for i in range(s + delay, t):
            n = i - s - delay
            ph = 2 * math.pi * rate * (n / SR_FRAME) + phase
            wob = 1 + 0.15 * math.sin(0.7 * ph)   # gentle wobble of the rate itself
            ramp = min(1.0, n / ramp_n) ** 1.5
            f0[i] *= 1 + depth * ramp * math.sin(ph) * wob
    # slow micro-drift across the whole take: +-8 cents random walk keeps long
    # sustained pitches from sounding locked to a grid
    drift = 0.0
    for i in range(len(f0)):
        if f0[i] > 30:
            drift = 0.995 * drift + random.uniform(-0.35, 0.35)
            f0[i] *= 2 ** (drift / 1200)
    seg["duration"] = " ".join(f"{d:.3f}" for d in durs)
    seg["f0"] = " ".join(f"{max(v, 30):.2f}" for v in f0)
    return seg

def main():
    src, outdir = sys.argv[1], sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    segs = json.load(open(src))
    full = []
    for i, seg in enumerate(segs):
        built = build(json.loads(json.dumps(seg)))
        full.append(built)
        name = f"seg{i:02d}-{built['index']}"
        json.dump([built], open(os.path.join(outdir, name + '.json'), 'w'))
        print(name, 'frames', len(built['f0'].split()))
    json.dump(full, open(os.path.join(outdir, 'target-melody-full.json'), 'w'))

main()
