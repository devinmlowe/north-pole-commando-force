"""Realistic rhythm guitar: DI samples, palm mutes, and an amp + cabinet chain.

Instead of samples that were distorted one note at a time, the guitar is
rendered clean (direct-input samples), and the whole performance then goes
through one amp chain. Two notes of a power chord distort together, which is
what gives a real power chord its growl (intermodulation), and palm mutes
choke the strings before the amp, as they do on a real guitar.
"""
from pathlib import Path

import mido
import numpy as np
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


def write_lead_sfz(direct_sfz: Path, out: Path):
    """DI instrument with the top sample zone stretched from D6 up to G6, so
    the harmony's highest notes play as true sixths (pitch-shifted by up to
    five semitones, which distortion hides well)."""
    text = direct_sfz.read_text().replace("hikey=86", "hikey=91")
    out.write_text(f"<control> default_path={direct_sfz.parent}/\n" + text)
    return out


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
    drive = (28, 26)[voice]
    return Pedalboard([
        NoiseGate(threshold_db=-60, ratio=6, attack_ms=1, release_ms=80),
        HighpassFilter(110),              # keep the low end tight before gain
        PeakFilter(mid, 6, 0.7),          # overdrive-pedal mid push
        Gain(16),
        Distortion(drive_db=drive),       # preamp stage 1
        LowpassFilter(7500),              # coupling-cap / interstage roll-off
        Gain(-8),
        Distortion(drive_db=15),          # preamp stage 2
        LowShelfFilter(140, 2.5),         # tone stack: bass up
        PeakFilter(480, -2, 1.0),         # mids only lightly scooped
        PeakFilter(1700, 3, 1.0),         # upper-mid crunch
        PeakFilter(2800, 3.5, 1.2),       # presence / pick attack
        Convolution(str(cab_ir), 1.0),    # speaker cabinet + microphone
        HighpassFilter(75),
        LowpassFilter(10500),
    ])


# ------------------------------------------------------------ lead guitar

LEAD_TRANSPOSE = -12   # the synth line sits an octave above the guitar's range


def lead_expression(events, tpb, seed=11, bend_range_cents=200):
    """Add what a lead player does with the fretting hand, as pitch-bend data.

    - Held notes (a quarter or longer) get finger vibrato that fades in after
      the attack, about 5.5 Hz and +/-30 cents, slightly irregular.
    - Long notes (a half note or longer) are bent up into pitch from a
      semitone below over ~90 ms, the classic rock "scoop".
    - The part moves down an octave, into the guitar's range.
    Expects a monophonic part, which the lead staff is.
    """
    import random
    rng = random.Random(seed)
    sec_per_tick = 60.0 / 144 / tpb
    per = lambda cents: int(max(-8192, min(8191, cents / bend_range_cents * 8192)))

    def bend(t, cents):
        return [t, mido.Message("pitchwheel", pitch=per(cents), channel=0)]

    notes = pair_notes(events)
    out = []
    for t, m in events:
        if m.type in ("note_on", "note_off"):
            out.append([t, m.copy(note=m.note + LEAD_TRANSPOSE, channel=0)])
        elif not m.is_meta and hasattr(m, "channel"):
            out.append([t, m.copy(channel=0)])
        else:
            out.append([t, m])
    for s, e, n, v in notes:
        length = e - s
        out.append(bend(max(0, s - 1), 0))
        t0 = s
        if length >= 2 * tpb:
            ticks = max(1, int(0.09 / sec_per_tick))
            for k in range(0, ticks + 1, 8):
                out.append(bend(s + k, -100 * (1 - k / ticks) ** 2))
            t0 = s + ticks
        if length >= tpb:
            start = t0 + int(0.15 / sec_per_tick)
            rate = 5.5 + rng.uniform(-0.4, 0.4)
            depth = 30 + rng.uniform(-8, 8)
            for k in range(start, e, 10):
                secs = (k - start) * sec_per_tick
                fade = min(1.0, secs / 0.35)
                out.append(bend(k, depth * fade * np.sin(2 * np.pi * rate * secs)))
        out.append(bend(e, 0))
    return out


def lead_board(cab_ir: Path):
    """Singing lead tone: more gain and mids than the rhythm amp, then the cab."""
    return Pedalboard([
        NoiseGate(threshold_db=-60, ratio=4, attack_ms=1, release_ms=150),
        HighpassFilter(160),
        PeakFilter(900, 8, 0.8),          # lead boost: fat mids, sustain
        Gain(20),
        Distortion(drive_db=28),
        LowpassFilter(7000),
        Gain(-8),
        Distortion(drive_db=14),
        PeakFilter(500, -2, 1.0),
        PeakFilter(2400, 3, 1.2),
        Convolution(str(cab_ir), 1.0),
        HighpassFilter(120),
        LowpassFilter(9500),
    ])


# ------------------------------------------------------------ harmony guitar

E_MINOR = {4, 6, 7, 9, 11, 0, 2}     # pitch classes of E natural minor
TOP_SAMPLE_KEY = 91                   # highest key: the DI tops out at 86 (D6);
                                      # write_lead_sfz stretches it to G6


def sixth_above(note, scale=E_MINOR):
    """Diatonic sixth above `note`: a minor or major sixth, whichever lands
    in the key (twin-guitar style). A note outside the key takes whichever
    sixth lands in the key, so the pair stays consonant."""
    if note % 12 in scale:
        steps = sorted(scale)
        i = steps.index(note % 12)
        target = steps[(i + 5) % 7]
        return note + (target - note % 12) % 12
    for interval in (8, 9):
        if (note + interval) % 12 in scale:
            return note + interval
    return note + 9


def harmony_part(events, tpb=384):
    """The lead line moved up a diatonic sixth. A harmony note that would land
    above the guitar samples' range drops an octave, so there it sits a third
    below the melody instead (a sixth inverted).

    Twin-lead convention: the parallel motion converges on sustained
    phrase-final notes (note held >= a quarter and followed by >= a beat of
    silence) — the harmony snaps to the melody an octave below, so cadences
    land together instead of drifting."""
    out = []
    notes = []  # (idx_on, idx_off, pitch)
    open_n = {}
    for i, (t, m) in enumerate(events):
        if m.type == "note_on" and getattr(m, "velocity", 0) > 0:
            open_n[m.note] = i
        elif m.type in ("note_off", "note_on") and m.note in open_n:
            if m.type == "note_off" or getattr(m, "velocity", 0) == 0:
                notes.append((open_n.pop(m.note), i, m.note))
    finals = set()
    for i_on, i_off, _ in notes:
        off_t = events[i_off][0]
        nxt = next((events[j][0] for j, (t, m) in enumerate(events)
                    if t > off_t and m.type == "note_on"
                    and getattr(m, "velocity", 0) > 0), None)
        dur = off_t - events[i_on][0]
        if (nxt is None or nxt - off_t >= tpb) and dur >= tpb // 4:
            finals.add(i_on)
    # Converged pairs: rewrite BOTH the on and its off, or the off never
    # matches the new pitch and sfizz sustains the string forever.
    conv = {}
    for i_on, i_off, note in notes:
        if i_on in finals:
            conv[i_on] = conv[i_off] = note - 12  # octave doubling of melody
    out = []
    for i, (t, m) in enumerate(events):
        if m.type in ("note_on", "note_off"):
            if i in conv:
                m = m.copy(note=conv[i])
            else:
                h = sixth_above(m.note)
                if h + LEAD_TRANSPOSE > TOP_SAMPLE_KEY:
                    h -= 12
                m = m.copy(note=h)
        out.append([t, m])
    return out
