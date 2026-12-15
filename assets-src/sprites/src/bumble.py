# Bumble, the abominable snow monster, redrawn on the build Devin picked from Contra: Hard Corps
# (the Maximum Jumbo boss): head sunk below huge shoulder domes, inverted-trapezoid torso, long arms
# with fists at knee height, thick bowed legs, one glowing look. Measured proportions only; the art is
# original, drawn here from shapes, in the project's own snow-white fur colours.
import cast
from cast import ell, rect, poly, RAMPS
from rudolph import limb

W, H = 64, 96
BOB = [0, -1, 0, -1]; LIFT = [(3, 0), (0, 0), (0, 3), (0, 0)]; SWING = [3, 0, -3, 0]
SIDE_STEP = [(7, -6), (2, -2), (-6, 7), (-2, 2)]; SIDE_LIFT = [(0, 0), (3, 0), (0, 0), (0, 3)]

def canvas():
    r = dict(RAMPS['foes']); r['fur'] = 'ceff'; r['furfar'] = 'bcee'; r['wood'] = '1785'
    return cast.C(W, H, r)

def tuft(c, x, y, dx, dy, mat='fur'):
    """A small fur spike pointing (dx, dy), like the boss's armour spikes."""
    c.form(poly([(x - dy * 1.5, y + dx * 1.5), (x + dx * 3, y + dy * 3), (x + dy * 1.5, y - dx * 1.5)]), mat, shadow=False)

def chevrons(c, pts, cx, ys, w=7):
    """Darker fur clumps across the chest and belly, the way the boss has plates."""
    for y0 in ys:
        for i in range(-w, w + 1):
            x, y = round(cx + i), round(y0 + abs(i) * .45)
            if (x, y) in pts and c.lv[y][x] > 0: c.set(x, y, c.mat[y][x], c.lv[y][x] - 1)
            if (x, y + 1) in pts and c.lv[y + 1][x] < 3 and abs(i) % 3 == 1: c.set(x, y + 1, c.mat[y + 1][x], c.lv[y + 1][x] + 1)

def fist(c, x, y, mat='fur'):
    c.form(ell(x, y, 6, 5), mat, kind='s')
    for i in (-3, 0, 3): c.form({(round(x + i), round(y + 5)), (round(x + i), round(y + 6))}, 'claw', kind='x', shadow=False)

def front(f, turn=0, back=False):
    c = canvas(); cx = W / 2; dy = BOB[f]; t = turn
    # legs: thick and bowed, wide stance
    for i, side in enumerate((-1, 1)):
        lift = LIFT[f][i]; fy = 90 - lift
        hip, knee, foot = (cx + side * 7, 62 + dy), (cx + side * 12, 76 - lift / 2), (cx + side * 10, fy - 2)
        mat = 'fur' if not back else 'fur'
        c.form(limb(*hip, *knee, 13, 12), mat); c.form(limb(*knee, *foot, 12, 11), mat)
        c.form(ell(foot[0] + side, fy, 7, 3.2), mat, kind='y')
        for j in (-4, -1, 2): c.form({(round(foot[0] + side + j * side), round(fy + 3))}, 'claw', shadow=False)
        tuft(c, knee[0] + side * 6, knee[1] + 2, side * .7, .3)
    # club held up behind the right fist
    sw = SWING[f]
    rh, lh = (cx + 22, 70 + dy - sw), (cx - 22, 70 + dy + sw)
    if not back: c.form(limb(rh[0] + 2, rh[1] + 2, rh[0] + 4, 28 + dy, 7, 5), 'wood')
    # torso
    tor = poly([(cx - 18, 22 + dy), (cx + 18, 22 + dy), (cx + 10, 65 + dy), (cx - 10, 65 + dy)])
    c.form(tor, 'fur')
    chevrons(c, tor, cx + t * 2, [36 + dy, 45 + dy, 54 + dy], 8)
    # arms: long, fists at knee height
    for side, hand in ((-1, lh), (1, rh)):
        sh, el = (cx + side * 20, 32 + dy), (cx + side * 24, 50 + dy)
        c.form(limb(*sh, *el, 12, 11), 'fur'); c.form(limb(*el, hand[0], hand[1] - 4, 11, 12), 'fur')
        tuft(c, el[0] + side * 4, el[1] - 1, side * .6, -.3)
        fist(c, *hand)
    if back: c.form(limb(lh[0] - 2, lh[1], lh[0] - 6, 34 + dy, 6, 4), 'wood'); fist(c, *lh)
    # shoulder domes, then the head sunk between them
    if back: c.form(ell(cx - t * 2, 25 + dy, 8.5, 8), 'fur', kind='s')
    for side in (-1, 1):
        c.form(ell(cx + side * 18, 27 + dy, 10, 9.5), 'fur', kind='s')
        tuft(c, cx + side * 22, 18 + dy, side * .5, -1)
    if back:
        chevrons(c, tor, cx - t * 2, [40 + dy, 50 + dy], 8)
    else:
        hx = cx + t * 2
        c.form(ell(hx, 25 + dy, 8.5, 8), 'fur', kind='s')
        tuft(c, hx - 3, 17 + dy, -.3, -1); tuft(c, hx + 3, 17 + dy, .3, -1)
        c.form(ell(hx + t, 27 + dy, 6, 5), 'face', kind='s', hi=False)
        for ex in (hx + t - 4, hx + t + 2):
            c.form(rect(ex, 24 + dy, 3, 2), 'glow', kind='y', shadow=False)
            c.set(round(ex), 24 + dy, 'glow', 3)
        c.form(rect(hx + t - 4, 29 + dy, 9, 3), 'mouth', kind='y', hi=False, shadow=False)
        for i in range(0, 9, 2): c.set(round(hx + t - 4 + i), 29 + dy, 'white', 3)
        for i in (1, 7): c.set(round(hx + t - 4 + i), 30 + dy, 'white', 2)
    c.outline(); return c.rows()

def side(f):
    c = canvas(); cx = W / 2 - 2; dy = BOB[f]
    nd, fd = SIDE_STEP[f]; nl, fl = SIDE_LIFT[f]
    def leg(dx, lift, mat):
        fy = 90 - lift; hip = (cx - 2, 62 + dy); knee = (cx - 2 + dx * .5 + 3, 76 - lift / 2); foot = (cx - 2 + dx, fy - 2)
        c.form(limb(*hip, *knee, 13, 12), mat); c.form(limb(*knee, *foot, 12, 11), mat)
        c.form(ell(foot[0] + 3, fy, 7, 3.2), mat, kind='y')
        for j in (4, 7, 10): c.form({(round(foot[0] + j), round(fy + 2))}, 'claw', shadow=False)
    sw = SWING[f]
    # far arm and far leg in shade
    c.form(limb(cx + 6, 32 + dy, cx + 10, 50 + dy, 11, 10), 'furfar'); c.form(limb(cx + 10, 50 + dy, cx + 8 - sw, 66 + dy, 10, 11), 'furfar')
    leg(fd, fl, 'furfar')
    leg(nd, nl, 'fur')
    tor = poly([(cx - 15, 24 + dy), (cx + 14, 20 + dy), (cx + 9, 64 + dy), (cx - 10, 65 + dy)])
    c.form(tor, 'fur'); chevrons(c, tor, cx + 6, [38 + dy, 48 + dy], 6)
    tuft(c, cx - 15, 30 + dy, -1, .2); tuft(c, cx - 13, 44 + dy, -1, .4)
    # hunched: head low and forward of the shoulders
    hx, hy = cx + 12, 30 + dy
    c.form(ell(hx, hy, 8, 7.5), 'fur', kind='s')
    c.form(ell(hx + 5, hy + 2, 4, 5), 'face', kind='s', hi=False)
    c.form(rect(hx + 5, hy - 1, 3, 2), 'glow', kind='y', shadow=False); c.set(round(hx + 6), hy - 1, 'glow', 3)
    c.form(rect(hx + 4, hy + 3, 6, 3), 'mouth', kind='y', hi=False, shadow=False)
    for i in range(0, 6, 2): c.set(round(hx + 4 + i), hy + 3, 'white', 3)
    tuft(c, hx - 2, hy - 7, -.4, -1)
    # club in the near fist, swung forward, then the near arm and dome
    hand = (cx + 4 + sw, 70 + dy)
    c.form(limb(hand[0] + 2, hand[1], hand[0] + 14, 50 + dy, 6, 4), 'wood')
    c.form(limb(cx - 3, 32 + dy, cx - 1, 50 + dy, 12, 11), 'fur'); c.form(limb(cx - 1, 50 + dy, hand[0], hand[1] - 4, 11, 12), 'fur')
    fist(c, *hand)
    c.form(ell(cx - 2, 28 + dy, 11, 10), 'fur', kind='s'); tuft(c, cx - 6, 19 + dy, -.5, -1)
    c.outline(); return c.rows()

FACE = {'s': lambda f: front(f), 'se': lambda f: front(f, 1), 'e': side, 'ne': lambda f: front(f, 1, True), 'n': lambda f: front(f, 0, True)}

def sprites():
    return [{'name': f'bumble_walk_{d}', 'pal': 'foes', 'w': W, 'h': H, 'fps': 6, 'frames': [FACE[d](f) for f in range(4)]} for d in FACE]
