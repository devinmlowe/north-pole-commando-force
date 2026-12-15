# The other six NPCF characters, redrawn to the Rudolph v2 / Contra: Hard Corps standard:
# taller bodies (about 40px for a grown-up), small heads, long legs, 4 tones plus a glint per material
# lit from the upper left, dark outline on the silhouette only, cast shadows between parts.
# Original art from simple shapes, based on the project's own reference roles and colours.
import math, rudolph
from rudolph import limb

# palette slots per palette: (dark, mid, light, highlight)
RAMPS = {
 'hero': {  # 1 out 2 brnD 3 brn 4 brnL/skinD 5 cream/skin 6 olive 7 leather 8 oliveL 9 redD a red b orange c gold d oliveD e blue f white
    'skin': '3455', 'beard': '5fff', 'red': '19ab', 'white': '5fff', 'olive': 'd686', 'leather': '1727', 'boot': '1124',
    'gold': '7ccf', 'metal': '1745', 'eye': '1111', 'wood': '1234', 'black': '1112', 'pants': '1d6d', 'trim': 'e5ff'},
 'foes': {  # 1 out 2 grnD 3 grn 4 grnL 5 skinD 6 skin 7 brnD 8 brn 9 redD a red b blueD c blue d gold e lav f white
    'skin': '5566', 'green': '2345', 'brown': '1785', 'red': '19a6', 'blue': '1bce', 'gold': '8ddf', 'white': 'eeff',
    'black': '11bf', 'boot': '178f', 'metal': '1bef', 'wood': '1787', 'eye': '1111', 'hair': '1785', 'beard': '78dd',
    'fur': 'bcef', 'face': '1bbc', 'mouth': '119a', 'pants': '1bcf', 'claw': '1bef', 'glow': '9aaf'},
}

class C(rudolph.C):
    def __init__(s, W, H, ramps):
        s.W, s.H = W, H; s.R = ramps
        s.g = [['.'] * W for _ in range(H)]; s.pid = [[0] * W for _ in range(H)]; s.n = 0
        s.mat = [[None] * W for _ in range(H)]; s.lv = [[0] * W for _ in range(H)]
    def inb(s, x, y): return 0 <= x < s.W and 0 <= y < s.H
    def set(s, x, y, mat, lv, pid=None):
        if not s.inb(x, y): return
        lv = max(0, min(3, lv)); s.g[y][x] = s.R[mat][lv]; s.mat[y][x] = mat; s.lv[y][x] = lv
        if pid is not None: s.pid[y][x] = pid
    def outline(s):
        src = [r[:] for r in s.g]
        for y in range(s.H):
            for x in range(s.W):
                if src[y][x] == '.' and any(0 <= x + a < s.W and 0 <= y + b < s.H and src[y + b][x + a] != '.' for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    s.g[y][x] = '1'

def ell(cx, cy, rx, ry, W=64, H=96):
    return {(x, y) for y in range(int(cy - ry - 1), int(cy + ry + 2)) for x in range(int(cx - rx - 1), int(cx + rx + 2))
            if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1}
def rect(x, y, w, h): return {(i, j) for i in range(int(x), int(x + w)) for j in range(int(y), int(y + h))}
def poly(pts):
    """Filled polygon (even-odd), sampled at pixel centres."""
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; out = set()
    for y in range(math.floor(min(ys)), math.ceil(max(ys)) + 1):
        for x in range(math.floor(min(xs)), math.ceil(max(xs)) + 1):
            px, py = x + .5, y + .5; inside = False
            for i in range(len(pts)):
                (x1, y1), (x2, y2) = pts[i], pts[i - 1]
                if (y1 > py) != (y2 > py) and px < x1 + (py - y1) * (x2 - x1) / (y2 - y1): inside = not inside
            if inside: out.add((x, y))
    return out

BOB = [0, -1, 0, -1]; LIFT = [(2, 0), (0, 0), (0, 2), (0, 0)]; SWING = [1, 0, -1, 0]
SIDE_LEG = [(5, -4), (1, -1), (-4, 5), (-1, 1)]; SIDE_LIFT = [(0, 0), (2, 0), (0, 0), (0, 2)]

class Body:
    """Measurements in pixels at scale 1 (32x48 frame); S scales everything for big characters."""
    def __init__(s, k):
        s.k = k; S = s.S = k.get('S', 1); s.W, s.H = 32 * S, 48 * S
        s.cx = s.W / 2; s.foot = s.H - 3 * S
        s.leg = k['leg'] * S; s.hip = s.foot - s.leg; s.th = k['torso'] * S
        s.sh = s.hip - s.th; s.hr = k['head'] * S; s.hy = s.sh - k.get('neck', 1.5) * S - s.hr * .85
        s.sw = k['sw'] * S; s.ww = k['ww'] * S; s.lw = k.get('legw', 5) * S; s.aw = k.get('armw', 4) * S

def torso_pts(b, dy, narrow=1.0):
    out = set()
    top, bot = round(b.sh + dy), round(b.hip + dy)
    for y in range(top, bot + 1):
        t = (y - top) / max(1, bot - top)
        hw = (b.sw + (b.ww - b.sw) * min(1, t * 1.4)) * narrow
        if y == top: hw -= 1.5 * b.S
        for x in range(math.floor(b.cx - hw), math.ceil(b.cx + hw)): out.add((x, y))
    return out

# ---------- parts shared by all facings ----------
def legs_front(c, b, f, dy, back=False):
    k = b.k; S = b.S
    for i, side in enumerate((-1, 1)):
        lx = b.cx + side * (b.lw * .6) - .5; fx = lx + side * 1.5 * S
        lift = LIFT[f][i] * S; foot = b.foot - lift; ky = (b.hip + dy + foot) / 2
        c.form(limb(lx, b.hip + dy, fx + side * .5 * S, ky, b.lw, b.lw - .5 * S), k['pants'])
        c.form(limb(fx + side * .5 * S, ky, fx, foot - 3 * S, b.lw - .5 * S, b.lw - 1.5 * S), k['pants'])
        c.form(rect(fx - b.lw / 2, foot - 3 * S, b.lw, 3 * S) | rect(fx - b.lw / 2 - (S if side < 0 else 0), foot, b.lw + S, S), k['boot'])

def arm(c, b, x0, y0, x1, y1, mat, hand, far=False):
    S = b.S
    c.form(limb(x0, y0, x1, y1, b.aw, b.aw - S), mat if not far else mat)
    c.form(ell(x1 + .5, y1 + 1.5 * S, 1.8 * S, 1.6 * S), hand, kind='s')

def pads(c, b, dy, k):
    if not k.get('pad'): return
    for side in (-1, 1):
        c.form(ell(b.cx + side * (b.sw - .5 * b.S), b.sh + dy + 1.2 * b.S, 2.6 * b.S, 2 * b.S), k['pad'], kind='s')

def coat_tails(c, b, dy, k, back=False):
    """Long coat skirt that flares out below the belt, like the benchmark colonel's cape."""
    if not k.get('tails'): return
    S = b.S; y0 = b.hip + dy - S; y1 = b.foot - 6 * S
    for side in (-1, 1):
        if back: pts = poly([(b.cx, y0), (b.cx + side * b.ww, y0), (b.cx + side * (b.ww + 4 * S), y1), (b.cx, y1 + 1.5 * S)])
        else: pts = poly([(b.cx + side * .5 * S, y0), (b.cx + side * b.ww, y0), (b.cx + side * (b.ww + 4 * S), y1), (b.cx + side * (b.ww - .5 * S), y1 + S)])
        c.form(pts, k['coat'])
        c.form({(x, y) for (x, y) in pts if y >= y1 - S}, k.get('trimmat', k['coat']), kind='y')

def face_front(c, b, dy, t, k):
    S = b.S; hx = b.cx + .6 * t * S; hy = b.hy + dy
    ex = [round(hx - 2.2 * S), round(hx + 1.6 * S)]
    for x in ex:
        for j in range(max(1, S)):
            for i in range(max(1, S)):
                c.set(x + i, round(hy + .3 * S) + j, 'eye', 0)
    if k.get('beard'):
        bx = hx + .3 * t * S
        c.form(ell(bx, hy + 2.6 * S, b.hr * .95, b.hr * .85) | ell(bx - 1.8 * S, hy + 1.6 * S, 1.6 * S, 1.3 * S) | ell(bx + 1.8 * S, hy + 1.6 * S, 1.6 * S, 1.3 * S), 'beard', kind='s')
        c.flat({(round(bx) - S + i, round(hy + 2.6 * S)) for i in range(2 * S)}, '1')     # mouth in the beard
    else:
        c.flat({(round(hx) - 1 + i, round(hy + 2.4 * S)) for i in range(2 * S)}, k['mouth'])
    c.set(round(hx), round(hy + 1.2 * S), 'skin', 1)                                     # nose shade

def ears(c, b, dy, t, k, back=False):
    S = b.S; hy = b.hy + dy
    if k.get('elf'):
        for side in (-1, 1):
            x0 = b.cx + side * (b.hr - .5 * S) + (.6 * t * S if not back else -.6 * t * S)
            c.form(poly([(x0, hy - .5 * S), (x0 + side * 3.5 * S, hy - 2.5 * S), (x0, hy + 1.5 * S)]), 'skin')

def hat(c, b, dy, t, k, view):
    S = b.S; hx = b.cx + (.6 * t * S if view == 'f' else -.6 * t * S if view == 'b' else .5 * S); hy = b.hy + dy; r = b.hr
    h = k.get('hat')
    if h == 'cap':        # wool watch cap with a folded cuff
        c.form(ell(hx, hy - .8 * S, r + .5 * S, r * .9) - rect(0, hy - .2 * S, 99, 99), k['hatc'], kind='s')
        c.form(rect(hx - r - .5 * S, hy - 1.5 * S, 2 * r + 1.5 * S, 2 * S), k['hatc'], kind='y')
    elif h in ('elf', 'santa'):   # cone that flops to one side, cuff and pompom
        lean = 1 if view != 'b' else -1
        tip = (hx + lean * (r + 3 * S), hy - r - 2.5 * S) if h == 'santa' else (hx + lean * (r + .5 * S), hy - r - 6 * S)
        c.form(poly([(hx - r - .3 * S, hy - .5 * S), (hx + r + .3 * S, hy - .5 * S), tip]) | ell(hx, hy - r * .55, r, r * .6), k['hatc'], kind='s')
        c.form(rect(hx - r - .5 * S, hy - 1.5 * S, 2 * r + 1.5 * S, 2 * S), k.get('cuff', k['hatc']), kind='y')
        c.form(ell(tip[0], tip[1], 1.6 * S, 1.6 * S), k.get('pom', 'white'), kind='s')
    elif h == 'shako':    # tall drum hat, gold plate, visor
        c.form(rect(hx - r + .5 * S, hy - r - 5 * S, 2 * r - S, r + 5 * S), 'black')
        c.form(rect(hx - r, hy - 1.5 * S, 2 * r, 1.5 * S), 'black', kind='y', hi=False)
        if view != 'b':
            c.form(ell(hx, hy - r - 1 * S, 1.5 * S, 1.8 * S), 'gold', kind='s', shadow=False)
            c.form(rect(hx - r, hy - r - 5 * S, 2 * r, S), 'red', kind='y', shadow=False)
    if k.get('hair') and view != 'b':
        c.form(rect(hx - r, hy - 1 * S, 2 * S, 3 * S) | rect(hx + r - 2 * S, hy - 1 * S, 2 * S, 3 * S), 'hair')

def gear(c, b, dy, k, view, hand):
    S = b.S; g = k.get('gear')
    hx, hy = hand
    if g == 'pick':       # pickaxe over the shoulder
        c.form(limb(hx, hy + S, hx - 6 * S, b.hy + dy - 2 * S, 2 * S, 2 * S), 'wood', shadow=False)
        x2, y2 = hx - 6 * S, b.hy + dy - 2 * S
        c.form(poly([(x2 - 5 * S, y2 + 3 * S), (x2 - 1 * S, y2 - 1 * S), (x2 + 4 * S, y2 - 1 * S), (x2 + 6 * S, y2 + 2 * S), (x2 + 1 * S, y2 + .8 * S)]), 'metal', shadow=False)
    elif g == 'rifle':    # carried upright at the side, stock at the hand
        x = hx + .5
        c.form(rect(x - S, hy - 15 * S, 2 * S, 15 * S), 'metal', shadow=False)
        c.form(rect(x - 1.5 * S, hy - 2 * S, 3 * S, 6 * S), 'wood', shadow=False)
        c.form(rect(x - .5 * S, hy - 17 * S, S, 2 * S), 'metal', shadow=False)
    elif g == 'club':     # Bumble's uprooted tree branch
        c.form(limb(hx, hy + 2 * S, hx + 4 * S, hy - 18 * S, 3 * S, 2 * S), 'wood', shadow=False)

def front(k, f, turn=0):
    b = Body(k); c = C(b.W, b.H, RAMPS[k['pal']]); dy = BOB[f] * b.S; t = turn; S = b.S
    legs_front(c, b, f, dy)
    coat_tails(c, b, dy, k)
    c.form(torso_pts(b, dy), k['torso_mat'](b, dy, t, 'f') if callable(k.get('torso_mat')) else k['coat'])
    if k.get('belt'):
        c.form(rect(b.cx - b.ww, b.hip + dy - 2 * S, 2 * b.ww, 2 * S), k['belt'], kind='y', hi=False)
        c.form(rect(b.cx - S + t * S, b.hip + dy - 2 * S, 2 * S, 2 * S), 'gold', kind='s', shadow=False)
    for fn in k.get('front_extras', []): fn(c, b, dy, t)
    sw = SWING[f] * S
    lh = (b.cx - b.sw - S, b.hip + dy - S + sw); rh = (b.cx + b.sw + S, b.hip + dy - 2 * S)
    arm(c, b, b.cx - b.sw + .5 * S, b.sh + dy + 1.5 * S, *lh, k['sleeve'], k['hand'])
    arm(c, b, b.cx + b.sw - .5 * S, b.sh + dy + 1.5 * S, *rh, k['sleeve'], k['hand'])
    pads(c, b, dy, k)
    c.form(rect(b.cx - 1.5 * S, b.sh + dy - 2 * S, 3 * S, 3 * S), 'skin', hi=False)        # neck
    ears(c, b, dy, t, k)
    c.form(ell(b.cx + .3 * t * S, b.hy + dy, b.hr, b.hr * 1.05), k.get('headmat', 'skin'), kind='s')
    if k.get('hairtop'): c.form(ell(b.cx + .3 * t * S, b.hy + dy - b.hr * .55, b.hr * 1.02, b.hr * .6), 'hair', kind='s')
    face_front(c, b, dy, t, k)
    hat(c, b, dy, t, k, 'f')
    gear(c, b, dy, k, 'f', rh)
    if k.get('gear') == 'rifle': arm_hand = ell(rh[0] + .5, rh[1] + 1.5 * S, 1.8 * S, 1.6 * S); c.form(arm_hand, k['hand'], kind='s', shadow=False)
    c.outline(); return c.rows()

def back(k, f, turn=0):
    b = Body(k); c = C(b.W, b.H, RAMPS[k['pal']]); dy = BOB[f] * b.S; t = turn; S = b.S
    legs_front(c, b, f, dy, back=True)
    coat_tails(c, b, dy, k, back=True)
    sw = SWING[f] * S
    lh = (b.cx - b.sw - S, b.hip + dy - 2 * S); rh = (b.cx + b.sw + S, b.hip + dy - S + sw)
    gear(c, b, dy, k, 'b', lh) if k.get('gear') == 'rifle' else None
    c.form(torso_pts(b, dy), k['back_mat'] if k.get('back_mat') else k['coat'])
    if k.get('belt'): c.form(rect(b.cx - b.ww, b.hip + dy - 2 * S, 2 * b.ww, 2 * S), k['belt'], kind='y', hi=False)
    if k.get('pack'):
        c.form(rect(b.cx - 4 * S, b.sh + dy + 1 * S, 8 * S, 8 * S), k['pack'], kind='s')
        c.form(rect(b.cx - 4 * S, b.sh + dy + 1 * S, 8 * S, 2 * S), k['pack'], kind='y')
    arm(c, b, b.cx - b.sw + .5 * S, b.sh + dy + 1.5 * S, *lh, k['sleeve'], k['hand'])
    arm(c, b, b.cx + b.sw - .5 * S, b.sh + dy + 1.5 * S, *rh, k['sleeve'], k['hand'])
    pads(c, b, dy, k)
    c.form(rect(b.cx - 1.5 * S, b.sh + dy - 2 * S, 3 * S, 3 * S), 'skin', hi=False)
    ears(c, b, dy, t, k, back=True)
    c.form(ell(b.cx - .3 * t * S, b.hy + dy, b.hr, b.hr * 1.05), k.get('backhead', 'hair'), kind='s')
    if k.get('beard'):  # beard shows at the sides from behind
        for side in (-1, 1): c.form(ell(b.cx + side * (b.hr - .3 * S), b.hy + dy + 2 * S, 1.2 * S, 2 * S), 'beard', kind='s', shadow=False)
    hat(c, b, dy, t, k, 'b')
    if k.get('gear') == 'pick': gear(c, b, dy, k, 'b', (b.cx + b.sw + 6 * S, b.hip + dy + 2 * S))
    if k.get('gear') == 'club': gear(c, b, dy, k, 'b', lh)
    c.outline(); return c.rows()

def side(k, f):
    b = Body(k); c = C(b.W, b.H, RAMPS[k['pal']]); dy = BOB[f] * b.S; S = b.S
    nd, fd = SIDE_LEG[f]; nl, fl = SIDE_LIFT[f]
    def leg(dx, lift, dark):
        dx *= S; lift *= S; fx, fy = b.cx + dx, b.foot - lift
        kx, ky = b.cx + dx * .55 + (S if dx < 0 else 0), (b.hip + b.foot) / 2 + dy - lift / 2
        m = k['pants']
        c.form(limb(b.cx, b.hip + dy, kx, ky, b.lw, b.lw - S), m)
        c.form(limb(kx, ky, fx, fy - 2 * S, b.lw - S, b.lw - 2 * S), m)
        c.form(rect(fx - 2 * S, fy - 2 * S, 5 * S, 2 * S) | rect(fx - 2 * S, fy, 6 * S, S), k['boot'])
        if dark:
            for (x, y) in limb(b.cx, b.hip + dy, kx, ky, b.lw, b.lw - S) | limb(kx, ky, fx, fy - 2 * S, b.lw - S, b.lw - 2 * S):
                if c.inb(x, y) and c.mat[y][x]: c.set(x, y, c.mat[y][x], c.lv[y][x] - 1)
    leg(fd, fl, True)
    c.form(limb(b.cx + S, b.sh + dy + 2 * S, b.cx + S - nd * S // 3, b.hip + dy - S, b.aw, b.aw - S), k['sleeve'])   # far arm
    leg(nd, nl, False)
    hw = (b.sw + b.ww) / 2 * .7
    tor = {(x, y) for (x, y) in torso_pts(b, dy) if b.cx - hw - S <= x < b.cx + hw}
    if k.get('pack'):
        c.form(rect(b.cx - hw - 4 * S, b.sh + dy + S, 4 * S, 8 * S), k['pack'], kind='s')
    if k.get('tails'):
        y0, y1 = b.hip + dy - S, b.foot - 6 * S
        tp = poly([(b.cx - hw - S, y0), (b.cx + hw, y0), (b.cx + hw + S, y1), (b.cx - hw - 5 * S, y1 + S)])
        c.form(tp, k['coat']); c.form({(x, y) for (x, y) in tp if y >= y1 - S}, k.get('trimmat', k['coat']), kind='y')
    c.form(tor, k['side_mat'] if k.get('side_mat') else k['coat'])
    if k.get('belt'):
        c.form(rect(b.cx - hw - S, b.hip + dy - 2 * S, 2 * hw + S, 2 * S), k['belt'], kind='y', hi=False)
    ax = b.cx - nd * S // 2; hand = (ax, b.hip + dy - S)
    c.form(limb(b.cx, b.sh + dy + 1.5 * S, *hand, b.aw, b.aw - S), k['sleeve'])
    c.form(ell(hand[0] + .5, hand[1] + 1.5 * S, 1.8 * S, 1.6 * S), k['hand'], kind='s')
    c.form(rect(b.cx - 1.5 * S, b.sh + dy - 2 * S, 3 * S, 3 * S), 'skin', hi=False)
    hx, hy = b.cx + .5 * S, b.hy + dy
    if k.get('headmat') == 'face':   # Bumble: fur hood, face to the right
        c.form(ell(hx, hy, b.hr, b.hr * 1.05), 'fur', kind='s')
        c.form(ell(hx + b.hr * .45, hy + S, b.hr * .55, b.hr * .7), 'face', kind='s')
        c.set(round(hx + b.hr * .55), round(hy - S), 'eye', 0)
        c.form(rect(hx + b.hr * .3, hy + 3 * S, b.hr * .7, 2 * S), 'mouth', kind='y', shadow=False)
        c.flat({(round(hx + b.hr * .3) + i, round(hy + 3 * S)) for i in range(0, round(b.hr * .7), 2)}, 'f')
    else:
        c.form(ell(hx, hy, b.hr, b.hr * 1.05), 'skin', kind='s')
        c.form(ell(hx + b.hr, hy + .8 * S, 1.2 * S, 1.2 * S), 'skin', kind='s')               # nose
        if k.get('hairtop') or k.get('backhead') == 'hair':
            c.form(ell(hx - b.hr * .35, hy - b.hr * .3, b.hr * .75, b.hr * .8), 'hair', kind='s')
        if k.get('elf'):
            c.form(poly([(hx - 1 * S, hy - .5 * S), (hx - 4.5 * S, hy - 3 * S), (hx - .5 * S, hy + 1.5 * S)]), 'skin')
        c.set(round(hx + b.hr * .45), round(hy), 'eye', 0)
        if k.get('beard'):
            c.form(ell(hx + b.hr * .3, hy + 2.5 * S, b.hr * .8, b.hr * .7) | ell(hx - b.hr * .3, hy + 1.5 * S, b.hr * .6, b.hr * .6), 'beard', kind='s')
    hat(c, b, dy, 0, k, 's')
    gear(c, b, dy, k, 's', hand)
    c.outline(); return c.rows()

FACE = {'s': lambda k, f: front(k, f), 'se': lambda k, f: front(k, f, 1), 'e': side, 'ne': lambda k, f: back(k, f, 1), 'n': lambda k, f: back(k, f)}

# ---------- the cast ----------
def stripe_mat(main, center, cw=1.5):
    def m(b, dy, t, view):
        return lambda x, y: center if abs(x + .5 - (b.cx + .6 * t * b.S)) <= cw * b.S else main
    return m
def bandolier(mat='leather', shell='gold'):
    def fn(c, b, dy, t):
        S = b.S; n = int(b.th)
        for i in range(n):
            x = round(b.cx + b.sw - 1 - i * (2 * b.sw - 2) / n); y = round(b.sh + dy + i)
            c.set(x, y, mat, 2); c.set(x - 1, y, mat, 1)
            if i % 3 == 1: c.set(x - 1, y - 1, shell, 2)
    return fn
def crossbelts(c, b, dy, t):
    S = b.S; n = int(b.th) - 2
    for i in range(n):
        for sgn in (-1, 1):
            x = round(b.cx + sgn * (b.sw - 1 - i * (b.sw - 1) / n)); c.set(x, round(b.sh + dy + i), 'white', 2)
    for j in range(3): c.set(round(b.cx + .6 * t * S), round(b.sh + dy + 5 + 2 * j), 'gold', 3)
def santa_trim(c, b, dy, t):
    S = b.S
    for y in range(round(b.sh + dy + 1), round(b.hip + dy + 1)): c.set(round(b.cx + .6 * t * S), y, 'white', 2); c.set(round(b.cx + .6 * t * S) - 1, y, 'white', 1)

CAST = {
 'yukon': dict(pal='foes', leg=16, torso=12, head=4.5, sw=7.5, ww=4.5, pad='blue', coat='blue', sleeve='blue', hand='brown', pants='brown',
               boot='black', belt='brown', beard=True, glint='f', mouth='1', hat='cap', hatc='red', gear='pick',
               backhead='hair', front_extras=[bandolier('brown', 'gold')]),
 'hermey': dict(pal='foes', leg=14, torso=10, head=4.3, sw=5.5, ww=4, coat='blue', sleeve='blue', hand='skin', pants='red',
                boot='brown', belt='brown', elf=True, glint='f', mouth='9', hat='elf', hatc='green', cuff='green', pom='gold',
                hair=True, hairtop=True, backhead='hair', pack='brown', torso_mat=stripe_mat('blue', 'white', .5)),
 'santa': dict(pal='hero', leg=16, torso=12, head=4.6, sw=8, ww=5, pad='red', tails=True, trimmat='white', coat='red', sleeve='red', hand='black', pants='olive',
               boot='black', belt='black', beard=True, glint='f', mouth='1', hat='santa', hatc='red', cuff='white', pom='white',
               gear='rifle', backhead='white', front_extras=[santa_trim, bandolier('leather', 'gold')]),
 'rogue_elf': dict(pal='foes', leg=13, torso=9, head=4.2, sw=5.5, ww=4, coat='green', sleeve='green', hand='skin', pants='brown',
                   boot='black', belt='brown', elf=True, glint='f', mouth='9', hat='elf', hatc='red', cuff='white', pom='white',
                   hair=True, hairtop=True, backhead='hair', front_extras=[bandolier('brown', 'gold')]),
 'toy_soldier': dict(pal='foes', leg=17, torso=12, head=4, sw=6.5, ww=4.5, pad='gold', coat='red', sleeve='red', hand='white', pants='blue',
                     boot='black', belt='white', glint='f', mouth='9', hat='shako', gear='rifle', backhead='hair',
                     front_extras=[crossbelts]),
 'bumble': dict(pal='foes', S=2, leg=11, torso=15, head=6.5, neck=.5, sw=11, ww=12, legw=7, armw=6, coat='fur', sleeve='fur', hand='fur',
                pants='fur', boot='fur', glint='f', mouth='1', headmat='face', backhead='fur', gear='club'),
}

def bumble_face(c, b, dy, t):
    pass

def build():
    out = []
    import bumble
    for name, k in CAST.items():
        if name == 'bumble':
            out += bumble.sprites(); continue
        for d in FACE:
            frames = [FACE[d](k, f) for f in range(4)]
            out.append({'name': f'{name}_walk_{d}', 'pal': k['pal'], 'w': len(frames[0][0]), 'h': len(frames[0]), 'fps': 8, 'frames': frames})
    return out

def belly(c, b, dy, t):
    S = b.S
    c.form(ell(b.cx + .6 * t * S, b.sh + dy + b.th * .55, b.sw * .55, b.th * .4), 'white', kind='s')

# Bumble's face replaces the plain head in front view
_face_front = face_front
def face_front(c, b, dy, t, k):
    if k.get('headmat') != 'face': return _face_front(c, b, dy, t, k)
    S = b.S; hx = b.cx + .6 * t * S; hy = b.hy + dy
    c.form(ell(hx, hy + S, b.hr * .7, b.hr * .7), 'face', kind='s')
    for x in (hx - 3 * S, hx + 2 * S):
        c.form(ell(x + .5 * S, hy - S, 1.2 * S, 1.2 * S), 'white', kind='s', shadow=False); c.set(round(x + .5 * S), round(hy - S), 'eye', 0)
    c.form(rect(hx - 3.5 * S, hy + 2 * S, 7 * S, 2.5 * S), 'mouth', kind='y', shadow=False)
    c.flat({(round(hx - 3.5 * S) + i, round(hy + 2 * S)) for i in range(0, 7 * S, 2)}, 'f')
