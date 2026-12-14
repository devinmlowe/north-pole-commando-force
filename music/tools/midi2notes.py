#!/usr/bin/env python3
"""Convert the LilyPond game-cut MIDI files into the note-event JSON the game plays.

Stdlib only (no npm, no pip). Reads build/npcf-cut-*.midi, writes build/npcf-notes.json.

Each LilyPond staff becomes one or more chip channels (see npcf-cuts.ly):
  lead -> fm1, guitar dyads -> fm2 (low) + fm4 (high), bass -> fm3,
  arp -> psg1, kick/snare/toms -> fm6 (DAC sample mode), hats/bells/crash -> noise.
Every chip channel is monophonic, as on the hardware: when notes overlap, the
higher-priority one wins and the earlier one is cut short.

Event format: [tick, duration, note, volume]
  tick/duration in ticks (ticksPerBeat = 24, so a 16th note = 6)
  note = MIDI note number for pitched channels, a drum name for fm6/noise
  volume = 0-15 (4-bit, the SN76489's attenuation resolution)
"""
import json
import struct
import sys
from pathlib import Path

TPB = 24
HERE = Path(__file__).resolve().parent.parent
BUILD = HERE / "build"

CUTS = {
    # name: (loops?, cut to play next when it ends)
    "intro": (False, "loop"),
    "loop": (True, None),
    "start": (False, None),
    "clear": (False, None),
    "gameover": (False, None),
}

STAFF_ROLE = {
    "lead 2 (sawtooth)": "lead",
    "distorted guitar": "guitar",
    "electric bass (pick)": "bass",
    "lead 1 (square)": "arp",
    "drums": "drums",
}

# General MIDI percussion keys LilyPond emits -> (chip channel, drum name, priority)
DRUMS = {
    35: ("fm6", "kick", 1), 36: ("fm6", "kick", 1),
    38: ("fm6", "snare", 3), 40: ("fm6", "snare", 3),
    41: ("fm6", "tomlo", 2), 43: ("fm6", "tomlo", 2), 45: ("fm6", "tomlo", 2),
    47: ("fm6", "tomhi", 2), 48: ("fm6", "tomhi", 2), 50: ("fm6", "tomhi", 2),
    42: ("noise", "hat", 1), 44: ("noise", "hat", 1), 46: ("noise", "hatopen", 2),
    54: ("noise", "bells", 2),
    49: ("noise", "crash", 3), 57: ("noise", "crash", 3),
}


def read_varlen(data, i):
    value = 0
    while True:
        b = data[i]
        i += 1
        value = (value << 7) | (b & 0x7F)
        if not b & 0x80:
            return value, i


def parse_midi(path):
    """Return (division, tempo_us_per_beat, tracks); each track = {name, notes:[(start,end,key,vel,ch)]}."""
    data = path.read_bytes()
    if data[:4] != b"MThd":
        raise ValueError(f"{path}: not a MIDI file")
    _fmt, ntrk, division = struct.unpack(">HHH", data[8:14])
    i = 14
    tempo = 500000
    tracks = []
    for _ in range(ntrk):
        assert data[i:i + 4] == b"MTrk"
        length = struct.unpack(">I", data[i + 4:i + 8])[0]
        chunk = data[i + 8:i + 8 + length]
        i += 8 + length
        t = 0
        j = 0
        status = 0
        name = None
        open_notes = {}
        notes = []
        while j < len(chunk):
            delta, j = read_varlen(chunk, j)
            t += delta
            b = chunk[j]
            if b == 0xFF:
                mtype = chunk[j + 1]
                mlen, j = read_varlen(chunk, j + 2)
                payload = chunk[j:j + mlen]
                j += mlen
                if mtype == 0x51:
                    tempo = int.from_bytes(payload, "big")
                elif mtype == 0x04:
                    name = payload.decode("latin-1")
                continue
            if b in (0xF0, 0xF7):
                slen, j = read_varlen(chunk, j + 1)
                j += slen
                continue
            if b & 0x80:
                status = b
                j += 1
            kind, ch = status & 0xF0, status & 0x0F
            if kind in (0xC0, 0xD0):
                j += 1
                continue
            d1, d2 = chunk[j], chunk[j + 1]
            j += 2
            if kind == 0x90 and d2 > 0:
                open_notes[(ch, d1)] = (t, d2)
            elif kind in (0x80, 0x90):
                if (ch, d1) in open_notes:
                    start, vel = open_notes.pop((ch, d1))
                    notes.append((start, t, d1, vel, ch))
        tracks.append({"name": name, "notes": notes})
    return division, tempo, tracks


def to_ticks(t, division):
    return round(t * TPB / division)


def vol4(vel):
    return max(1, min(15, round(vel / 127 * 15)))


def monophonic(events, priority):
    """Sort and cut overlaps so only one note sounds at a time."""
    events.sort(key=lambda e: (e[0], -priority(e)))
    out = []
    for ev in events:
        if out and out[-1][0] == ev[0]:
            continue  # same start: the higher-priority event already won
        if out and out[-1][0] + out[-1][1] > ev[0]:
            out[-1][1] = ev[0] - out[-1][0]
        out.append(ev)
    return [e for e in out if e[1] > 0]


def convert_cut(path):
    division, tempo, tracks = parse_midi(path)
    channels = {}
    drum_prio = {}
    length = 0
    for tr in tracks:
        role = STAFF_ROLE.get(tr["name"])
        if not tr["notes"]:
            continue
        if role is None:
            raise ValueError(f"{path.name}: unmapped staff instrument {tr['name']!r}")
        by_start = {}
        for start, end, key, vel, _ch in tr["notes"]:
            s, e = to_ticks(start, division), to_ticks(end, division)
            length = max(length, e)
            by_start.setdefault(s, []).append((key, e - s, vel))
        for s, group in by_start.items():
            group.sort()
            if role == "drums":
                for key, dur, vel in group:
                    if key not in DRUMS:
                        raise ValueError(f"{path.name}: unmapped drum key {key}")
                    chan, dname, prio = DRUMS[key]
                    drum_prio[dname] = prio
                    channels.setdefault(chan, []).append([s, dur, dname, vol4(vel)])
            elif role == "guitar":
                for chan, (key, dur, vel) in zip(("fm2", "fm4"), group):
                    channels.setdefault(chan, []).append([s, dur, key, vol4(vel)])
                if len(group) > 2:
                    raise ValueError(f"{path.name}: guitar chord wider than two notes at {s}")
            else:
                chan = {"lead": "fm1", "bass": "fm3", "arp": "psg1"}[role]
                if len(group) > 1:
                    raise ValueError(f"{path.name}: {role} must be monophonic (tick {s})")
                key, dur, vel = group[0]
                channels.setdefault(chan, []).append([s, dur, key, vol4(vel)])
    for chan, evs in channels.items():
        if chan in ("fm6", "noise"):
            channels[chan] = monophonic(evs, lambda e: drum_prio[e[2]])
        else:
            channels[chan] = monophonic(evs, lambda e: e[2])
    # Round the cut length up to a whole bar so loops stay on the grid.
    bar = TPB * 4
    length = -(-length // bar) * bar
    order = ["fm1", "fm2", "fm3", "fm4", "fm6", "psg1", "noise"]
    return {
        "bpm": round(60_000_000 / tempo, 2),
        "lengthTicks": length,
        "tracks": {c: channels[c] for c in order if c in channels},
    }


def main():
    out = {
        "format": "npcf-notes/1",
        "source": "music/npcf-cuts.ly (generated by music/tools/midi2notes.py; do not hand-edit)",
        "ticksPerBeat": TPB,
        "event": ["tick", "duration", "note (MIDI number or drum name)", "volume 0-15"],
        "channels": {
            "fm1": "lead (FM)", "fm2": "guitar low (FM)", "fm3": "bass (FM)",
            "fm4": "guitar high (FM)", "fm6": "drums kick/snare/toms (DAC 8-bit PCM)",
            "psg1": "arpeggio (square)", "noise": "hats/sleigh bells/crash (PSG noise)",
        },
        "reservedForSfx": ["fm5", "psg2", "psg3"],
        "cuts": {},
    }
    for name, (loops, nxt) in CUTS.items():
        cut = convert_cut(BUILD / f"npcf-cut-{name}.midi")
        cut["loop"] = loops
        if nxt:
            cut["next"] = nxt
        out["cuts"][name] = cut
    # One cut/track per line keeps the file small and diffable.
    lines = ["{"]
    head = {k: v for k, v in out.items() if k != "cuts"}
    for k, v in head.items():
        lines.append(f"  {json.dumps(k)}: {json.dumps(v, separators=(',', ':'))},")
    lines.append('  "cuts": {')
    cut_items = list(out["cuts"].items())
    for ci, (name, cut) in enumerate(cut_items):
        meta = {k: v for k, v in cut.items() if k != "tracks"}
        lines.append(f"    {json.dumps(name)}: {json.dumps(meta, separators=(',', ':'))[:-1]},\"tracks\":{{")
        tr = list(cut["tracks"].items())
        for ti, (chan, evs) in enumerate(tr):
            comma = "," if ti < len(tr) - 1 else ""
            lines.append(f"      {json.dumps(chan)}:{json.dumps(evs, separators=(',', ':'))}{comma}")
        lines.append("    }}" + ("," if ci < len(cut_items) - 1 else ""))
    lines.append("  }")
    lines.append("}")
    text = "\n".join(lines) + "\n"
    json.loads(text)  # self-check: must parse
    dest = BUILD / "npcf-notes.json"
    dest.write_text(text)
    total = sum(len(e) for c in out["cuts"].values() for e in c["tracks"].values())
    print(f"wrote {dest.relative_to(HERE.parent)}: {len(text)} bytes, {total} events")


if __name__ == "__main__":
    sys.exit(main())
