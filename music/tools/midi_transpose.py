#!/usr/bin/env python3
"""Transpose every pitched note of a MIDI file by N semitones (drum channel 10 untouched)."""
import struct, sys
src, dst, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
d = bytearray(open(src, 'rb').read())
ntrk = struct.unpack('>H', d[10:12])[0]
i = 14; moved = 0
def varlen(j):
    v = 0
    while True:
        b = d[j]; j += 1; v = (v << 7) | (b & 0x7F)
        if not b & 0x80: return v, j
for _ in range(ntrk):
    assert d[i:i+4] == b'MTrk'
    length = struct.unpack('>I', d[i+4:i+8])[0]
    j, end, status = i + 8, i + 8 + length, 0
    while j < end:
        _, j = varlen(j)
        b = d[j]
        if b == 0xFF:
            ln, j = varlen(j + 2); j += ln; continue
        if b in (0xF0, 0xF7):
            ln, j = varlen(j + 1); j += ln; continue
        if b & 0x80: status = b; j += 1
        kind, ch = status & 0xF0, status & 0x0F
        if kind in (0xC0, 0xD0): j += 1; continue
        if kind in (0x80, 0x90) and ch != 9:
            d[j] = max(0, min(127, d[j] + n)); moved += 1
        j += 2
    i = end
open(dst, 'wb').write(d)
print('transposed', moved, 'note events by', n)
