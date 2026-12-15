"""Realistic rhythm guitar: DI samples, palm mutes, and an amp + cabinet chain.

Instead of samples that were distorted one note at a time, the guitar is
rendered clean (direct-input samples), and the whole performance then goes
through one amp chain. Two notes of a power chord distort together, which is
what gives a real power chord its growl (intermodulation), and palm mutes
choke the strings before the amp, as they do on a real guitar.
"""
from pathlib import Path

import mido
from pedalboard import (Convolution, Distortion, Gain, HighpassFilter,
                        LowpassFilter, LowShelfFilter, NoiseGate, Pedalboard,
                        PeakFilter)

# Palm mute: the side of the picking hand rests on the strings at the bridge.
# The note is darker, thumpier and dies fast. Done in the sampler, on the
# clean signal, so the amp reacts to it the way it would to a real mute.
MUTE_OPCODES = """
 fil_type=lpf_2p cutoff=1000 resonance=1.5 fil_veltrack=900
 ampeg_attack=0.001 ampeg_hold=0.02 ampeg_decay=0.22 ampeg_sustain=12 ampeg_release=0.05
 volume=-1
"""
MUTE_VELOCITY_DROP = 14     # players dig in less on muted chugs


def write_mute_sfz(direct_sfz: Path, out: Path):
    """Copy the DI instrument with palm-mute opcodes added to its <global>."""
    text = direct_sfz.read_text()
    text = text.replace("<global>", "<global>" + MUTE_OPCODES, 1)
    out.write_text(f"<control> default_path={direct_sfz.parent}/\n" + text)
    return out


def pair_notes(abs_events):
    """[(start, end, note, velocity)] from absolute-time note events."""
    open_, notes = {}, []
    for t, m in abs_events:
        if m.type == "note_on" and m.velocity > 0:
            open_.setdefault(m.note, []).append((t, m.velocity))
        elif m.type in ("note_on", "note_off") and open_.get(m.note):
            s, v = open_[m.note].pop(0)
            notes.append((s, t, m.note, v))
    return sorted(notes)


def split_articulations(abs_events, tpb):
    """Split the guitar part into (open, muted) event lists.

    Rules, written the way a rock rhythm player would play this part:
    - Eighth-note power-chord chugs are palm-muted, except the downbeat of
      each bar and accented chords, which ring open.
    - In single-note riffs the pedal note (lowest note of the bar) is
      palm-muted; the melody notes over it ring open.
    - Anything longer than an eighth note rings open.
    """
    notes = pair_notes(abs_events)
    bar = 4 * tpb
    starts = {}
    for s, e, n, v in notes:
        starts.setdefault(s, []).append(n)
    lowest_single = {}
    for s, e, n, v in notes:
        if len(starts[s]) == 1:
            b = s // bar
            lowest_single[b] = min(lowest_single.get(b, 999), n)
    open_ev, mute_ev = [], []
    for s, e, n, v in notes:
        short = (e - s) <= tpb // 2 + tpb // 16
        dyad = len(starts[s]) > 1
        accent = v >= 115
        if not short or accent:
            muted = False
        elif dyad:
            muted = s % bar != 0
        else:
            muted = n == lowest_single[s // bar]
        if muted:
            v = max(1, v - MUTE_VELOCITY_DROP)
        target = mute_ev if muted else open_ev
        target.append([s, mido.Message("note_on", note=n, velocity=v, channel=0)])
        target.append([e, mido.Message("note_off", note=n, velocity=0, channel=0)])
    return open_ev, mute_ev


def amp_board(cab_ir: Path, sr: int, voice: int = 0):
    """High-gain amp: tight boost, two gain stages, tone stack, cabinet IR.

    voice 0/1 gives the two double-tracked sides slightly different amps, as a
    producer would use two amps or two mics for the left and right takes.
    """
    mid = (800, 650)[voice]
    drive = (22, 20)[voice]
    return Pedalboard([
        NoiseGate(threshold_db=-60, ratio=6, attack_ms=1, release_ms=80),
        HighpassFilter(110),              # keep the low end tight before gain
        PeakFilter(mid, 6, 0.7),          # overdrive-pedal mid push
        Gain(16),
        Distortion(drive_db=drive),       # preamp stage 1
        LowpassFilter(7500),              # coupling-cap / interstage roll-off
        Gain(-8),
        Distortion(drive_db=10),          # preamp stage 2
        LowShelfFilter(140, 2.5),         # tone stack: bass up
        PeakFilter(480, -4.5, 1.0),       # mids scooped a little
        PeakFilter(2600, 2.5, 1.2),       # presence
        Convolution(str(cab_ir), 1.0),    # speaker cabinet + microphone
        HighpassFilter(75),
        LowpassFilter(10500),
    ])
