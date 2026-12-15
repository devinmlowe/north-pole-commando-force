"""Build the Mega Drive cast sprites from the shape-based sources in this folder.

    python3 build.py              # writes ../megadrive-sprites.json and the PNG sheets in ../sheets/
    python3 build.py --json OUT   # writes only the sprite JSON, to OUT (the test uses this)

Standard library only. The palettes are Mega Drive 9-bit colours: three digits 0-7 (red, green, blue)
per entry, 15 entries per palette plus transparent ('.'). Each frame row is a string of palette
indices in hex, 1 to f.
"""
import json, os, struct, sys, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rudolph, cast

PALETTES = {
    # Rudolph and Santa. Slots 7 (brown) and 13 (green) stay as they are for the engine's pines and trunks.
    'hero': "100 310 420 631 753 342 210 564 400 710 742 760 121 125 777",
    # Yukon, Hermey, the rogue elves, the toy soldiers and Bumble.
    'foes': "100 131 252 373 643 754 210 431 500 711 113 236 750 556 777",
}
CHARACTERS = ['rudolph', 'yukon', 'hermey', 'santa', 'rogue_elf', 'toy_soldier', 'bumble']

def build():
    return {'palettes': PALETTES, 'sprites': rudolph.sprites() + cast.build()}

def rgb(entry): return tuple(round(int(v) * 255 / 7) for v in entry)

def write_png(path, w, h, px):
    """px: list of rows of (r, g, b, a)."""
    raw = b''.join(b'\0' + bytes(c for p in row for c in p) for row in px)
    chunk = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    with open(path, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0))
                + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))

# Rows of each sheet: the five drawn facings, then the three that the engine gets by mirroring.
ORDER = [('s', 0), ('se', 0), ('e', 0), ('ne', 0), ('n', 0), ('se', 1), ('e', 1), ('ne', 1)]

def sheets(data, out):
    by = {s['name']: s for s in data['sprites']}
    for ch in CHARACTERS:
        s0 = by[ch + '_walk_s']; w, h = s0['w'], s0['h']
        pal = [None] + [rgb(e) for e in data['palettes'][s0['pal']].split()]
        W, H = 4 * (w + 2), len(ORDER) * (h + 2)
        img = [[(0, 0, 0, 0)] * W for _ in range(H)]
        for r, (d, flip) in enumerate(ORDER):
            for f, rows in enumerate(by[f'{ch}_walk_{d}']['frames']):
                for y, row in enumerate(rows):
                    for x, c in enumerate(row[::-1] if flip else row):
                        if c != '.': img[r * (h + 2) + 1 + y][f * (w + 2) + 1 + x] = pal[int(c, 16)] + (255,)
        write_png(os.path.join(out, f'{ch}-sheet-1x.png'), W, H, img)
        z = 4 if h <= 48 else 2; bg = (40, 60, 110, 255)
        big = [[p if p[3] else bg for p in row for _ in range(z)] for row in img for _ in range(z)]
        write_png(os.path.join(out, f'{ch}-sheet.png'), W * z, H * z, big)

if __name__ == '__main__':
    data = build()
    if sys.argv[1:2] == ['--json']:
        json.dump(data, open(sys.argv[2], 'w')); sys.exit()
    root = os.path.dirname(HERE)
    json.dump(data, open(os.path.join(root, 'megadrive-sprites.json'), 'w'))
    os.makedirs(os.path.join(root, 'sheets'), exist_ok=True)
    sheets(data, os.path.join(root, 'sheets'))
    print(len(data['sprites']), 'sprites')
