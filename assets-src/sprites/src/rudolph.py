# Rudolph, second Mega Drive pass, benchmarked on Contra: Hard Corps (Mega Drive) player sprites.
# Measured benchmark (from a 320x224 gameplay frame): player about 40px tall, head about 1/5 of height,
# legs about half the height, broad shoulders, 4-5 tones per material lit from the upper left,
# a near-white specular glint, dark outline on the silhouette only, shading (not lines) inside.
# All art below is original: drawn from simple shapes and the project's reference images.
# Palette slots (MD 'hero'): 1 outline 2 furD 3 fur 4 furL 5 cream 6 olive 7 leather 8 oliveL 9 redD a red b glow c gold d oliveD e blue f white
import math
W, H = 32, 48
RAMP = {  # dark, mid, light, highlight
    'fur': '2345', 'furfar': '1234', 'cream': '3455', 'vest': 'd686', 'vestfar': '1d68',
    'leather': '1727', 'boot': '1723', 'red': '19ab', 'nose': '9abf', 'gold': '7ccf', 'eye': '1111',
}
DITHER = {'fur', 'furfar'}
class C:
    def __init__(s):
        s.g = [['.'] * W for _ in range(H)]; s.pid = [[0] * W for _ in range(H)]; s.n = 0
        s.mat = [[None] * W for _ in range(H)]; s.lv = [[0] * W for _ in range(H)]
    def inb(s, x, y): return 0 <= x < W and 0 <= y < H
    def set(s, x, y, mat, lv, pid=None):
        if not s.inb(x, y): return
        lv = max(0, min(3, lv)); s.g[y][x] = RAMP[mat][lv]; s.mat[y][x] = mat; s.lv[y][x] = lv
        if pid is not None: s.pid[y][x] = pid
    def flat(s, pts, ch):
        for x, y in pts:
            if s.inb(x, y): s.g[y][x] = ch; s.mat[y][x] = None
    def form(s, pts, mat, kind='x', hi=True, shadow=True):
        """Paint a shaded form. kind: 'x' vertical cylinder, 'y' horizontal cylinder, 's' sphere."""
        pts = {p for p in pts if s.inb(*p)}
        if not pts: return
        s.n += 1; pid = s.n
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        cx, cy = (min(xs) + max(xs) + 1) / 2, (min(ys) + max(ys) + 1) / 2
        rx, ry = (max(xs) - min(xs) + 1) / 2, (max(ys) - min(ys) + 1) / 2
        rows, cols = {}, {}
        for x, y in pts:
            rows.setdefault(y, []).append(x); cols.setdefault(x, []).append(y)
        L = (-0.55, -0.55, 0.63)
        for x, y in pts:
            m = mat(x, y) if callable(mat) else mat
            if kind == 's':
                u = (x + .5 - cx) / rx; v = (y + .5 - cy) / ry; w = max(0, 1 - u * u - v * v) ** .5
                I = u * L[0] + v * L[1] + w * L[2]
                lv = 3 if I > .9 else 2 if I > .55 else 1 if I > .1 else 0
                if not hi and lv == 3: lv = 2
            else:
                span = rows[y] if kind == 'x' else cols[x]; a, b = min(span), max(span); n = b - a + 1
                p = ((x if kind == 'x' else y) - a + .5) / n
                if n <= 2: lv = 2 if p < .5 else 1
                elif n == 3: lv = [2, 1, 0][int(p * 3)]
                else:
                    lv = 1 if p < .14 else 2 if p < .5 else 1 if p < .74 else 0
                    if hi and n >= 4 and abs(p - .32) < .5 / n: lv = 3
                # the far end of the form falls into shade
                other = cols[x] if kind == 'x' else rows[y]
                if (y if kind == 'x' else x) == max(other) and lv > 0: lv -= 1
            s.set(x, y, m, lv, pid)
        # fur gets a checker dither where light turns to shade, as on the benchmark's wolf
        dith = []
        for x, y in pts:
            if s.mat[y][x] in DITHER and s.lv[y][x] == 1 and (x + y) % 2 == 0 and any(
                    (x + a, y + b) in pts and s.lv[y + b][x + a] == 0 and s.mat[y + b][x + a] == s.mat[y][x] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                dith.append((x, y))
        for x, y in dith: s.set(x, y, s.mat[y][x], 0)
        if shadow:  # cast a one-pixel shadow onto whatever is behind, below and to the right
            for x, y in pts:
                for dx, dy in ((1, 0), (0, 1), (1, 1)):
                    X, Y = x + dx, y + dy
                    if (X, Y) not in pts and s.inb(X, Y) and s.mat[Y][X] and s.pid[Y][X] != pid and s.lv[Y][X] > 0:
                        s.set(X, Y, s.mat[Y][X], s.lv[Y][X] - 1)
    def outline(s):
        src = [r[:] for r in s.g]
        for y in range(H):
            for x in range(W):
                if src[y][x] == '.' and any(0 <= x + a < W and 0 <= y + b < H and src[y + b][x + a] != '.' for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    s.g[y][x] = '1'
    def rows(s): return [''.join(r) for r in s.g]

def ell(cx, cy, rx, ry):
    return {(x, y) for y in range(H) for x in range(W) if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1}
def rect(x, y, w, h): return {(i, j) for i in range(x, x + w) for j in range(y, y + h)}
def sh(pts, dx, dy): return {(x + dx, y + dy) for x, y in pts}
def mirror(pts): return {(W - 1 - x, y) for x, y in pts}
def limb(x0, y0, x1, y1, w0, w1=None):
    """A tapered limb from (x0,y0) to (x1,y1), widths in pixels."""
    w1 = w0 if w1 is None else w1; out = set(); n = int(math.ceil(max(abs(x1 - x0), abs(y1 - y0), 1) * 2))
    for i in range(n + 1):
        t = i / n; x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t; r = (w0 + (w1 - w0) * t) / 2
        for X in range(math.floor(x - r), math.ceil(x + r) + 1):
            for Y in range(math.floor(y - r), math.ceil(y + r) + 1):
                if (X + .5 - x) ** 2 + (Y + .5 - y) ** 2 <= r * r + .25: out.add((X, Y))
    return out

# antler: a main beam with two tines, base at the bottom
ANT = {(12, 7), (12, 6), (11, 5), (11, 4), (10, 3), (10, 2), (9, 1), (9, 0), (8, 2), (7, 2), (6, 1),
       (11, 2), (12, 1), (12, 0), (13, 4), (14, 3)}
def antlers(c, dx, dy, near_only=False):
    for side in ((ANT,) if near_only else (ANT, mirror(ANT))):
        pts = sh(side, dx, dy)
        for x, y in pts:
            top = y - dy <= 1
            c.set(x, y, 'fur', 3 if top else 2 if y - dy <= 4 else 1)
def bow(c, x0, y0, flip=False, n=26):
    """Candy-cane bow: red and white stripes, plus a cream string."""
    k = -1 if flip else 1
    pts = [(0, 0), (1, 1), (2, 2), (2, 3)] + [(3, y) for y in range(4, n - 4)] + [(2, n - 4), (2, n - 3), (1, n - 2), (0, n - 1)]
    for i, (x, y) in enumerate(pts):
        c.flat({(x0 + k * x, y0 + y)}, 'a' if (i // 2) % 2 else 'f')
    return [(x0, y0 + y) for y in range(1, n - 1)]
def string(c, pts):
    for x, y in pts:
        if c.inb(x, y) and c.g[y][x] == '.': c.g[y][x] = '5'

BOB = [0, -1, 0, -1]
LIFT = [(2, 0), (0, 0), (0, 2), (0, 0)]
SWING = [1, 0, -1, 0]

def torso_front(dy, t=0):
    hw = {17: 5, 18: 7, 19: 7, 20: 7, 21: 6, 22: 6, 23: 5, 24: 5, 25: 5, 26: 5, 27: 5, 28: 5}
    return {(x, y + dy) for y, w in hw.items() for x in range(16 - w, 16 + w)}

def front(f, turn=0):
    c = C(); dy = BOB[f]; t = turn
    # legs: thigh, shin, boot
    for i, lx in enumerate((12, 19)):
        lift = LIFT[f][i]
        foot = 45 - lift
        c.form(limb(lx, 29 + dy, lx, foot - 3, 5, 4), 'fur')
        c.form(rect(lx - 3, foot - 3, 5, 3) | rect(lx - 3, foot, 6, 1) - {(lx - 3, foot - 3)}, 'boot')
    c.form(rect(12, 27 + dy, 8, 3), 'leather', hi=False)       # belt band
    # far-side arm first when turned
    sw = SWING[f]
    def vestmat(x, y):
        cw = 2 if y - dy > 20 else 3
        return 'cream' if 16 + t - cw <= x < 16 + t + cw - 1 + (1 if y - dy > 22 else 0) else 'vest'
    c.form(torso_front(dy, t), vestmat)
    # bandolier across the chest, top right to bottom left, with gold shells
    for i in range(10):
        x, y = 20 - i, 18 + dy + i
        c.set(x, y, 'leather', 2); c.set(x - 1, y, 'leather', 1)
        if i % 3 == 1: c.set(x - 1, y - 1, 'gold', 2); c.set(x, y - 1, 'gold', 3)
    c.form(rect(15 + t, 27 + dy, 3, 2), 'gold')                   # buckle
    # arms: left hangs and swings, right holds the bow
    c.form(ell(9.5, 19 + dy, 2.6, 2), 'vest')                     # shoulder pads
    c.form(ell(22.5, 19 + dy, 2.6, 2), 'vest')
    c.form(limb(8, 20 + dy, 7, 27 + dy + sw, 4, 3), 'fur')
    c.form(ell(7.5, 28.5 + dy + sw, 1.8, 1.6), 'boot')            # hoof-hand
    c.form(limb(24, 20 + dy, 25, 26 + dy, 4, 3), 'fur')
    c.form(ell(25.5, 27.5 + dy, 1.8, 1.6), 'boot')
    # head
    c.form(rect(14, 14 + dy, 4, 4), 'fur', hi=False)              # neck
    c.form(limb(12 - t, 9 + dy, 9 - t, 11 + dy, 2, 2), 'fur')    # ears droop out and down
    c.form(limb(20 + t, 9 + dy, 23, 11 + dy, 2, 2), 'fur')
    c.form(ell(16 + .5 * t, 10.5 + dy, 5.2, 5), 'fur', kind='s')
    c.form(ell(16 + 1.2 * t, 14.8 + dy, 3.8, 2.8), 'cream', kind='s')
    for ex in (13 + t, 18 + t):
        c.set(ex, 10 + dy, 'eye', 0); c.set(ex, 11 + dy, 'eye', 0); c.flat({(ex, 10 + dy)}, 'f')
    c.form(ell(16 + 1.4 * t, 13.4 + dy, 2.6, 2.1), 'nose', kind='s', shadow=False)
    c.flat({(15 + t, 16 + dy), (16 + t, 16 + dy), (17 + t, 16 + dy)}, '2')           # mouth
    # bandana across the brow, knot and tails on his right
    for x in range(11, 21):
        c.set(x, 7 + dy, 'red', 2); c.set(x, 8 + dy, 'red', 1 if x % 3 else 0)
    tail = [(21, 7), (22, 8), (23, 8), (24, 9), (25, 10), (22, 9), (23, 10), (24, 11)] if not t else [(10, 7), (9, 8), (8, 8), (7, 9), (9, 9), (8, 10)]
    for j, (x, y) in enumerate(tail):
        c.set(x, y + dy + (1 if f % 2 and j > 3 else 0), 'red', 2 if j < 4 else 1)
    antlers(c, t, dy)
    sp = bow(c, 27, 14 + dy)
    c.form(ell(25.5, 27.5 + dy, 1.8, 1.6), 'boot', shadow=False)  # hand over the bow
    c.outline(); string(c, sp)
    return c.rows()

def back(f, turn=0):
    c = C(); dy = BOB[f]; t = turn
    for i, lx in enumerate((12, 19)):
        lift = LIFT[f][i]; foot = 45 - lift
        c.form(limb(lx, 29 + dy, lx, foot - 3, 5, 4), 'fur')
        c.form(rect(lx - 3, foot - 3, 5, 3) | rect(lx - 3, foot, 6, 1) - {(lx - 3, foot - 3)}, 'boot')
    c.form(rect(12, 27 + dy, 8, 3), 'leather', hi=False)
    sw = SWING[f]
    sp = bow(c, 4, 14 + dy, flip=True)                            # bow in his left hand, on our left
    c.form(torso_front(dy), 'vest')
    for i in range(10):
        x, y = 11 + i, 18 + dy + i
        c.set(x, y, 'leather', 2); c.set(x + 1, y, 'leather', 1)
    c.form(ell(9.5, 19 + dy, 2.6, 2), 'vest'); c.form(ell(22.5, 19 + dy, 2.6, 2), 'vest')
    c.form(limb(24, 20 + dy, 25, 27 + dy + sw, 4, 3), 'fur')
    c.form(ell(25.5, 28.5 + dy + sw, 1.8, 1.6), 'boot')
    c.form(limb(8, 20 + dy, 7, 26 + dy, 4, 3), 'fur')
    c.form(ell(6.5, 27.5 + dy, 1.8, 1.6), 'boot', shadow=False)
    c.form(rect(14, 14 + dy, 4, 4), 'fur', hi=False)
    c.form(limb(12, 9 + dy, 9, 11 + dy, 2, 2), 'fur')
    c.form(limb(20 - t, 9 + dy, 23 - t, 11 + dy, 2, 2), 'fur')
    c.form(ell(16 - .5 * t, 10.5 + dy, 5.2, 5), 'fur', kind='s')
    for x in range(11, 21):
        c.set(x, 7 + dy, 'red', 2); c.set(x, 8 + dy, 'red', 1 if x % 3 else 0)
    kx = 15 - 2 * t; sway = 1 if f % 2 else 0
    c.set(kx, 8 + dy, 'red', 3); c.set(kx + 1, 8 + dy, 'red', 2)
    for i in range(5):
        d = i // 2 + (sway if i > 2 else 0)
        c.set(kx - d, 9 + dy + i, 'red', 2); c.set(kx - 1 - d, 9 + dy + i, 'red', 0)
        if i < 4: c.set(kx + 2 - d, 9 + dy + i, 'red', 1)
    antlers(c, -t, dy)
    c.outline(); string(c, sp)
    return c.rows()

SIDE_LEG = [(5, -4), (1, -1), (-4, 5), (-1, 1)]
SIDE_LIFT = [(0, 0), (2, 0), (0, 0), (0, 2)]
def side(f):
    c = C(); dy = BOB[f]
    nd, fd = SIDE_LEG[f]; nl, fl = SIDE_LIFT[f]
    def leg(dx, lift, mat, bmat):
        fx, fy = 16 + dx, 45 - lift
        knee = (16 + dx * .55 + (1 if dx < 0 else 0), 37 + dy - lift // 2)
        c.form(limb(16, 29 + dy, knee[0], knee[1], 5, 4), mat)
        c.form(limb(knee[0], knee[1], fx, fy - 2, 4, 3), mat)
        c.form(rect(fx - 2, fy - 2, 5, 2) | rect(fx - 2, fy, 6, 1), bmat)
    leg(fd, fl, 'furfar', 'boot')
    sp = bow(c, 19 + (1 if f == 2 else -1 if f == 0 else 0), 14 + dy)  # bow slung behind, in the far hand
    c.form(limb(17, 20 + dy, 18 - nd // 3, 27 + dy, 3, 3), 'furfar')  # far arm
    leg(nd, nl, 'fur', 'boot')
    tor = {(x, y + dy) for y, (a, b) in {17: (13, 19), 18: (12, 20), 19: (12, 21), 20: (12, 21), 21: (12, 21), 22: (12, 20),
                                         23: (12, 20), 24: (12, 20), 25: (12, 20), 26: (12, 20), 27: (12, 20), 28: (12, 20)}.items() for x in range(a, b + 1)}
    c.form(tor, lambda x, y: 'cream' if x >= 19 and 19 + dy <= y <= 26 + dy else 'vest')
    for i in range(9):
        c.set(13 + i * 7 // 8, 18 + dy + i, 'leather', 2); c.set(12 + i * 7 // 8, 18 + dy + i, 'leather', 1)
    c.form(rect(12, 27 + dy, 9, 2), 'leather', hi=False); c.set(20, 27 + dy, 'gold', 3)
    c.form(ell(15.5, 19.5 + dy, 2.6, 2), 'vest')                   # near shoulder pad
    ax = 15 - nd // 2
    c.form(limb(15, 21 + dy, ax, 27 + dy, 4, 3), 'fur')
    c.form(ell(ax + .5, 28.5 + dy, 1.8, 1.6), 'boot')
    # head in profile, muzzle to the right
    c.form(limb(15, 13 + dy, 16, 18 + dy, 4, 4), 'fur', hi=False)  # neck
    c.form(limb(13, 9 + dy, 10, 11 + dy, 2, 2), 'fur')            # ear
    c.form(ell(15, 10.5 + dy, 4.6, 4.6), 'fur', kind='s')
    c.form(limb(18, 12 + dy, 23, 13.5 + dy, 7, 5), lambda x, y: 'cream' if y - dy >= 13 else 'fur', kind='y')
    c.set(18, 10 + dy, 'eye', 0); c.set(18, 11 + dy, 'eye', 0); c.flat({(18, 10 + dy)}, 'f')
    c.form(ell(25, 12.6 + dy, 2.2, 1.9), 'nose', kind='s', shadow=False)
    c.flat({(21, 15 + dy), (22, 15 + dy)}, '2')
    for x in range(12, 20):
        c.set(x, 7 + dy, 'red', 2); c.set(x, 8 + dy, 'red', 1 if x % 3 else 0)
    sway = f % 2
    for j, (x, y) in enumerate([(11, 7), (10, 8), (9, 8), (8, 9), (7, 10 + sway), (10, 9), (9, 10), (8, 11 + sway)]):
        c.set(x, y + dy, 'red', 2 if j < 5 else 1)
    a = {(15, 6), (15, 5), (14, 4), (14, 3), (13, 2), (13, 1), (12, 0), (12, 2), (11, 2), (10, 1), (14, 1), (15, 0), (16, 3), (17, 2)}
    for x, y in sh({(p + 2, q) for p, q in a}, 0, dy): c.set(x, y, 'fur', 0)   # far antler
    for x, y in sh(a, 0, dy): c.set(x, y, 'fur', 3 if y - dy <= 1 else 2 if y - dy <= 4 else 1)
    c.outline(); string(c, sp)
    return c.rows()

FACE = {'s': lambda f: front(f), 'se': lambda f: front(f, 1), 'e': side, 'ne': lambda f: back(f, 1), 'n': lambda f: back(f)}
def sprites():
    return [{'name': 'rudolph_walk_' + d, 'pal': 'hero', 'w': W, 'h': H, 'fps': 8, 'frames': [FACE[d](f) for f in range(4)]} for d in FACE]
