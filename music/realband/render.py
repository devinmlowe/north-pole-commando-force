#!/usr/bin/env python3
"""Render the NPCF theme MIDI as a realistic band with sampled instruments.

Pipeline (see music/realband/PLAYBOOK.md):
  1. Split build/npcf-theme.midi into one MIDI per part, humanize timing and
     velocity (seeded, so renders are repeatable), and remap the drum keys
     from General MIDI to the Big Rusty Drums keymap.
  2. Render every part through its SFZ instrument with sfizz_render.
  3. Mix the stems with pedalboard (EQ, compression, delay, reverb, panning)
     and write a WAV master plus an MP3 for review.

Run it through music/realband/render.sh, which provides the Python packages.
"""
import argparse
import os
import random
import shutil
import subprocess
import sys
from pathlib import Path

import mido
import numpy as np
from pedalboard import (Chorus, Compressor, Delay, Gain, HighpassFilter,
                        HighShelfFilter, Limiter, LowpassFilter, PeakFilter,
                        Pedalboard, Reverb)
from pedalboard.io import AudioFile

HERE = Path(__file__).resolve().parent
MUSIC = HERE.parent
SR = 48000
BPM = 144
BEAT = 60.0 / BPM

LIB = Path(os.environ.get("NPCF_INSTRUMENTS", Path.home() / "Music/npcf-instruments"))
SFIZZ = Path(os.environ.get("NPCF_SFIZZ_RENDER", LIB / "bin/sfizz_render"))
SURGE = Path(os.environ.get("NPCF_SURGE_VST3", LIB / "plugins/Surge XT.vst3"))

# Surge XT factory patches for the synth parts (folder/name under patches_factory).
SURGE_PATCHES = {"lead": "Leads/Classic Lead 1", "arp": "Plucks/The 1980s"}
# Patches differ a lot in level; Surge stems are scaled to these peaks before
# the mix so swapping a patch does not upset the balance.
SURGE_PEAK = {"lead": 0.53, "arp": 0.23}

# General MIDI drum key (as LilyPond writes it) -> Big Rusty Drums key.
# 54 (tambourine) is the sleigh bells and goes to its own stem instead.
DRUM_MAP = {36: 36, 38: 38, 42: 42, 45: 45, 50: 47, 49: 49}
SLEIGH_KEY = 54


def sfz_paths():
    return {
        "lead": HERE / "sfz/npcf-lead.sfz",
        "arp": HERE / "sfz/npcf-arp.sfz",
        "guitar_l": LIB / "electric-guitar-FSBS-dist1/EGuitarFSBS-dist1 bridge 20220911.sfz",
        "guitar_r": LIB / "electric-guitar-FSBS-dist2/EGuitarFSBS-dist2 bridge 20220911.sfz",
        "bass": LIB / "karoryfer.growlybass/growlybass_dirty.sfz",
        "drums": LIB / "karoryfer.big-rusty-drums/Programs/02-basic.sfz",
        "sleigh": None,  # generated from sfz/npcf-sleighbells.sfz.in
    }


# ---------------------------------------------------------------- MIDI prep

def to_abs(track):
    t, out = 0, []
    for msg in track:
        t += msg.time
        out.append([t, msg])
    return out


def write_part(conductor, events, tpb, path):
    """Write a type-1 MIDI: the tempo track plus one part track."""
    mf = mido.MidiFile(type=1, ticks_per_beat=tpb)
    mf.tracks.append(conductor.copy())
    events.sort(key=lambda e: (e[0], 0 if e[1].type == "note_off" or
                               (e[1].type == "note_on" and e[1].velocity == 0) else 1))
    tr, last = mido.MidiTrack(), 0
    for t, msg in events:
        if msg.is_meta and msg.type == "end_of_track":
            continue
        tr.append(msg.copy(time=max(0, t - last)))
        last = max(last, t)
    tr.append(mido.MetaMessage("end_of_track", time=tpb * 4))
    mf.tracks.append(tr)
    mf.save(path)


def humanize(abs_events, tpb, seed, jitter_ms, vel_spread, vel_fn=None, key_map=None,
             keep=None, channel=None):
    """Shift each note (on and off together) and vary its velocity."""
    rng = random.Random(seed)
    tick_ms = BEAT * 1000 / tpb
    open_notes, out = {}, []
    for t, msg in abs_events:
        if msg.type not in ("note_on", "note_off"):
            if not msg.is_meta and channel is not None and hasattr(msg, "channel"):
                msg = msg.copy(channel=channel)
            out.append([t, msg])
            continue
        note = msg.note
        if keep is not None and note not in keep:
            continue
        if key_map is not None:
            note = key_map[note]
        ch = channel if channel is not None else msg.channel
        is_on = msg.type == "note_on" and msg.velocity > 0
        if is_on:
            shift = round(rng.gauss(0, jitter_ms) / tick_ms)
            vel = vel_fn(t, msg.note, msg.velocity) if vel_fn else msg.velocity
            vel = int(min(127, max(1, vel + rng.gauss(0, vel_spread))))
            open_notes.setdefault(note, []).append(shift)
            out.append([max(0, t + shift), mido.Message("note_on", note=note, velocity=vel, channel=ch)])
        else:
            shift = open_notes.get(note, [0]).pop(0) if open_notes.get(note) else 0
            # end each note a hair early so repeated notes re-articulate
            out.append([max(0, t + shift - 2), mido.Message("note_off", note=note, velocity=0, channel=ch)])
    return out


def drum_velocity(tpb):
    """Accent pattern for the flat LilyPond drum velocities."""
    def fn(t, note, vel):
        pos = (t % (tpb * 4)) / tpb          # beat position in the bar, 0..4
        on_beat = abs(pos - round(pos)) < 0.05
        if note == 36:
            return 112 if pos < 0.05 else 100
        if note == 38:
            return 118 if on_beat and round(pos) in (1, 3) else 92
        if note == 49:
            return 120
        if note in (42, SLEIGH_KEY):
            return 100 if on_beat else 72
        return 100
    return fn


def prepare_midi(src, outdir):
    mf = mido.MidiFile(src)
    tpb = mf.ticks_per_beat
    conductor = mf.tracks[0]
    by_name = {}
    for tr in mf.tracks[1:]:
        names = [m.name for m in tr if m.type == "instrument_name"]
        if names:
            by_name[names[0]] = to_abs(tr)
    parts = {
        "lead": ("lead 2 (sawtooth)", dict(seed=1, jitter_ms=6, vel_spread=5)),
        "guitar_l": ("distorted guitar", dict(seed=2, jitter_ms=5, vel_spread=4)),
        "guitar_r": ("distorted guitar", dict(seed=3, jitter_ms=5, vel_spread=4)),
        "bass": ("electric bass (pick)", dict(seed=4, jitter_ms=4, vel_spread=6)),
        "arp": ("lead 1 (square)", dict(seed=5, jitter_ms=3, vel_spread=8)),
        "drums": ("drums", dict(seed=6, jitter_ms=3, vel_spread=6, vel_fn=drum_velocity(tpb),
                                key_map=DRUM_MAP, keep=set(DRUM_MAP), channel=9)),
        "sleigh": ("drums", dict(seed=7, jitter_ms=4, vel_spread=8, vel_fn=drum_velocity(tpb),
                                 keep={SLEIGH_KEY}, channel=0)),
    }
    paths = {}
    for part, (name, kw) in parts.items():
        events = humanize(by_name[name], tpb, **kw)
        if part not in ("drums",):
            events = [[t, m.copy(channel=0)] if (not m.is_meta and hasattr(m, "channel")) else [t, m]
                      for t, m in events]
        p = outdir / f"{part}.mid"
        write_part(conductor, events, tpb, p)
        paths[part] = p
    return paths


# ---------------------------------------------------------------- rendering

def render_surge_stem(part, mid, wav, patch):
    import surge
    audio, got = surge.render(SURGE, patch, mid, SR)
    audio *= SURGE_PEAK[part] / max(1e-9, float(np.abs(audio).max()))
    with AudioFile(str(wav), "w", SR, audio.shape[0]) as f:
        f.write(audio)
    print(f"  rendered {part} with Surge XT patch '{got}'")


def render_stems(midis, outdir, surge_patches):
    sfz = sfz_paths()
    sleigh = outdir / "npcf-sleighbells.sfz"
    sleigh.write_text((HERE / "sfz/npcf-sleighbells.sfz.in").read_text()
                      .replace("@VSCO@", str(LIB / "VSCO-2-CE")))
    sfz["sleigh"] = sleigh
    stems = {}
    for part, mid in midis.items():
        wav = outdir / f"{part}.wav"
        stems[part] = wav
        if part in surge_patches:
            render_surge_stem(part, mid, wav, surge_patches[part])
            continue
        flag = "--sfz"
        cmd = [str(SFIZZ), flag, str(sfz[part]), "--midi", str(mid), "--wav", str(wav),
               "-s", str(SR), "-q", "3", "-p", "128"]
        r = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
        if r.returncode:
            sys.exit(f"sfizz_render failed on {part}:\n{r.stderr[-2000:]}")
        print(f"  rendered {part}")
    return stems


def load(path):
    with AudioFile(str(path)) as f:
        a = f.read(f.frames)
    if a.shape[0] == 1:
        a = np.vstack([a, a])
    return a.astype(np.float32)


def pan(a, p):
    """Constant-power pan of a stereo stem, p in -1..1."""
    ang = (p + 1) * np.pi / 4
    mono = a.mean(axis=0)
    width = a - mono
    return np.vstack([mono * np.cos(ang) * np.sqrt(2) + width[0] * 0.5,
                      mono * np.sin(ang) * np.sqrt(2) + width[1] * 0.5]).astype(np.float32)


def shift(a, ms):
    n = int(SR * ms / 1000)
    return np.pad(a, ((0, 0), (n, 0)))[:, :a.shape[1]]


def mix(stems, out_wav):
    eighth = BEAT / 2
    chains = {
        "drums": (Pedalboard([HighpassFilter(30), PeakFilter(400, -3, 1.0),
                              Compressor(-16, 3, 8, 120), Gain(5),
                              Reverb(room_size=0.22, damping=0.6, wet_level=0.10, dry_level=0.95, width=1.0)]), 0.0),
        "sleigh": (Pedalboard([HighpassFilter(1500), Gain(12),
                               Reverb(room_size=0.3, wet_level=0.15, dry_level=0.9)]), 0.35),
        "bass": (Pedalboard([HighpassFilter(35), LowpassFilter(5000), Compressor(-20, 4, 5, 100),
                             Gain(4)]), 0.0),
        "guitar_l": (Pedalboard([HighpassFilter(90), PeakFilter(450, -3.5, 1.2),
                                 HighShelfFilter(6500, -4), LowpassFilter(9000), Gain(-3)]), -0.85),
        "guitar_r": (Pedalboard([HighpassFilter(90), PeakFilter(450, -3.5, 1.2),
                                 HighShelfFilter(5000, -6), LowpassFilter(8000), Gain(-4)]), 0.85),
        "lead": (Pedalboard([HighpassFilter(150), Chorus(rate_hz=0.6, depth=0.15, mix=0.25),
                             Delay(delay_seconds=eighth * 1.5, feedback=0.28, mix=0.18),
                             Reverb(room_size=0.55, damping=0.5, wet_level=0.2, dry_level=0.9),
                             Gain(-3)]), 0.0),
        "arp": (Pedalboard([HighpassFilter(220), Delay(delay_seconds=eighth, feedback=0.2, mix=0.15),
                            Reverb(room_size=0.4, wet_level=0.12, dry_level=0.9), Gain(-9)]), 0.3),
    }
    offsets = {"guitar_r": 11}  # double-track feel
    audio = {}
    for part, path in stems.items():
        board, p = chains[part]
        a = load(path)
        if part in offsets:
            a = shift(a, offsets[part])
        a = board(a, SR)
        audio[part] = pan(a, p) if p else a
        rms = np.sqrt(np.mean(audio[part] ** 2))
        print(f"  {part:9s} {20 * np.log10(max(rms, 1e-9)):6.1f} dBFS RMS after its chain")
    n = max(a.shape[1] for a in audio.values())
    bus = np.zeros((2, n), np.float32)
    for a in audio.values():
        bus[:, :a.shape[1]] += a
    master = Pedalboard([HighpassFilter(25), Compressor(-12, 2, 20, 200),
                         Limiter(-1.0, 120)])
    bus = master(bus, SR)
    bus *= 10 ** (-1 / 20) / max(1e-9, np.abs(bus).max())
    # trim trailing silence, keep a 1.5 s tail
    loud = np.where(np.abs(bus).max(axis=0) > 10 ** (-50 / 20))[0]
    end = min(n, (loud[-1] if len(loud) else n) + int(1.5 * SR))
    bus = bus[:, :end]
    with AudioFile(str(out_wav), "w", SR, 2, bit_depth=24) as f:
        f.write(bus)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--midi", default=str(MUSIC / "build/npcf-theme.midi"))
    ap.add_argument("--out", default=str(MUSIC / "build/npcf-theme-realband"))
    ap.add_argument("--lead-patch", default=SURGE_PATCHES["lead"],
                    help="Surge XT patch for the lead, e.g. 'Leads/Moogy Saw', or an .fxp path")
    ap.add_argument("--arp-patch", default=SURGE_PATCHES["arp"],
                    help="Surge XT patch for the arp, e.g. 'Plucks/Hasselhoff'")
    ap.add_argument("--no-surge", action="store_true",
                    help="use the built-in SFZ synths for lead and arp instead of Surge XT")
    args = ap.parse_args()
    surge_patches = {}
    if not args.no_surge:
        if SURGE.exists():
            surge_patches = {"lead": args.lead_patch, "arp": args.arp_patch}
        else:
            print(f"Surge XT not found at {SURGE}; using the SFZ synths", file=sys.stderr)
    for need in [SFIZZ] + [p for p in sfz_paths().values() if p]:
        if not Path(need).exists():
            sys.exit(f"missing: {need}\nrun music/realband/fetch-instruments.sh first")
    work = Path(args.out + ".work")
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    print("preparing MIDI")
    midis = prepare_midi(args.midi, work)
    print("rendering stems")
    stems = render_stems(midis, work, surge_patches)
    print("mixing")
    wav = Path(args.out + ".wav")
    mix(stems, wav)
    mp3 = Path(args.out + ".mp3")
    subprocess.run(["lame", "--quiet", "-V0", str(wav), str(mp3)], check=True)
    print(f"wrote {wav} and {mp3}")


if __name__ == "__main__":
    main()
