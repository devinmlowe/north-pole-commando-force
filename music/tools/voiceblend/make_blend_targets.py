#!/usr/bin/env python
"""Blend take: rotate one reference singer per segment of the target score.

Writes per-segment target JSONs into blend_targets/ and prints the rotation.
Audio concat happens in bash after the per-segment renders.
"""
import json, os, sys

target_path = sys.argv[1]
outdir = sys.argv[2]
rotation = sys.argv[3].split(',')  # e.g. ref01,ref02,...

os.makedirs(outdir, exist_ok=True)
segs = json.load(open(target_path))
for i, seg in enumerate(segs):
    name = f"seg{i:02d}-{rotation[i % len(rotation)]}"
    json.dump([seg], open(os.path.join(outdir, name + '.json'), 'w'))
    print(name, seg['index'])
