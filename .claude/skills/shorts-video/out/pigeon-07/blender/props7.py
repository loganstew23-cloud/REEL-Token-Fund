"""PIGEON 07 cast and props (open office). cm, floor z = 0. Furniture and walls face +x (towards the room) like pew(): put them with yaw -90 so they face the camera."""
from claybody import *; import clay, claybody
from props import church_hat, star, drop, pillow, mic, notebook, cushion, candle
from props5 import suit, pew, tears, bird_tears, hanky, doorwall
from props6 import desk, breadbag, loaf, crumbs, glasses
GOLD = '#f0b428'; CLOTH = ('#ff7a5c', '#18a08a', '#ffc52e', '#8a4fd0', '#2f8fe0')
clay.WHO.update(
 boss=dict(skin='#7a4a30', hair='#17110f', brow='#17110f', w=1.0, jaw=.98, nose=1.05, lips=1.35, iris='#3a2214', cut='bun', lash=1, fat=.4),
 hr=dict(skin='#e8b896', hair='#e0b050', brow='#b08a3a', nose=1.15, lips=.95, iris='#4a8fb0', cut='short', w=1.0, jaw=1.12),
 chart=dict(skin='#8a5636', hair='#120d0c', brow='#120d0c', beard='mous', nose=1.05, lips=1.15, iris='#3a2214', cut='short', w=.94),
 bigman=dict(skin='#d69a72', hair='#8a3a1c', brow='#7a3016', beard=1, fat=1.0, nose=1.3, lips=1.0, iris='#5a7a4a', cut='bald', w=1.1, jaw=1.15),
 water=dict(skin='#54331f', hair='#ff7a1e', brow='#17110f', w=.94, jaw=.9, nose=.95, lips=1.4, iris='#3a2214', cut='bun', lash=1),
 suit1=dict(skin='#c99a78', hair='#e6e4e6', brow='#c9c6c6', old=1, nose=1.2, lips=.8, iris='#4a5a6a', cut='short', w=.92, jaw=1.0),
 suit2=dict(skin='#6b432f', hair='#17110f', brow='#17110f', nose=1.1, lips=1.1, iris='#3a2214', cut='short', fat=.8, w=1.08, jaw=1.05))
claybody.WEAR.update(
 boss=dict(top='#ff3f8e', st='#ff3f8e', pant='#d62a70', shoe='#ffd24a', fat=4), hr=dict(top='#2fc06a', st='#c8ff3a', pant='#d8c49a', shoe='#ffffff', fat=1),
 chart=dict(top='#ffc52e', st='#2b2c36', pant='#2b2c36', shoe='#ff7a1e', fat=-2), bigman=dict(top='#5ab4ff', st='#4ea6f2', pant='#7a5a3c', shoe='#e0342e', fat=9),
 water=dict(top='#18a08a', st='#ffe14a', pant='#0f6a5c', shoe='#ff4f9a', fat=3), suit1=dict(top='#23242e', st='#23242e', pant='#17181f', shoe='#17181f', fat=-1),
 suit2=dict(top='#30323f', st='#30323f', pant='#1f212b', shoe='#17181f', fat=7))
def tie_human(F, T0, col, shirt=None):
    """plain tie on a pullover person (office crowd)"""
    F.tube([(18.2, 0, 44), (19.4, 0, 41), (21.5, 0, 34), (22.6, 0, 22), (23.0, 0, 16)], (2.4, 1.6, 2.2, 3.0, .7), col, 6, .4, T0, side=(1, 0, 0), lump=.02)
OFFICE = ('tourist', 'gran', 'teen', 'poopman', 'auntie', 'jogger', 'sculptor', 'lady', 'staff')          # office crowd (from pigeon2d), dressed with ties
TIES = dict(tourist='#2f63e0', gran='#e0342e', teen='#ff4f9a', poopman='#ffc52e', auntie='#c8ff3a', jogger='#ff7a1e', sculptor='#18a08a', lady='#2b2c36', staff='#ff4f9a')
def dress(who): return dict(hat=False) if who == 'oldman' else {}
def extra(F, who, o):
    if who == 'boss': suit(F, o['torso'], fork=0, shirt='#fff4c8', tie='#ffd24a', lapel='#d62a70'); glasses(F, o['head'], '#ffffff'); [F.blob(ap(o['head'], (.1, 7.9 * s, -3.7)), (1.6, 1.6, 1.6), GOLD, 2, .02, mat='horn') for s in (1, -1)]
    if who == 'suit1': suit(F, o['torso'], fork=0, tie='#6a7080', lapel='#17181f')
    if who == 'suit2': suit(F, o['torso'], fork=0, tie='#6a7080', lapel='#1f212b')
    if who == 'water': [ring(F, (.1, 7.5 * s, -6.2), 3.4, .5, GOLD, 'y', o['head']) for s in (1, -1)]
    if who == 'hr': tie_human(F, o['torso'], '#ff4f9a')
    if who == 'bigman': tie_human(F, o['torso'], '#e0342e')
    if who in TIES: tie_human(F, o['torso'], TIES[who])
# ------------------------------------------------------------------ things on the hero / Kevin. o = result of pigeon(), s = his size
def _chest(y, z): return 33.0 - .022 * (y * y + z * z)                     # x of his chest in body units
def bird_tie(F, o, col='#e0342e', k=1.0, flip=0):
    """tiny tie on a pigeon. flip 0..1 lifts it (surprise)"""
    B = o['body']; P = [(_chest(0, z) + 2.4 + 16 * flip * u, 0, z + 20 * flip * u) for u, z in ((0, 15), (.12, 11.5), (.5, 1), (1, -11), (1.1, -14))]
    F.tube(P, (4.2 * k, 2.4 * k, 4.0 * k, 5.4 * k, .8), col, 6, .42, B, side=(1, 0, 0), lump=.02, seed=2)
def lanyard(F, o, sw=0, up=0):
    """the string with a blank badge, far too big: hangs from the collar, badge on his belly. sw = swing in deg, up 0..1 = badge flipped up onto his head"""
    B = o['body']; b = A3((_chest(0, -13) + 5, 0, -13)); b = b * (1 - up) + A3((30, 0, 78)) * up; m = B @ Tr(24, 0, 20) @ Rx(sw) @ Tr(-24, 0, -20)
    for s in (1, -1): F.tube([(18, 13 * s, 22), (_chest(6, 8) + 3, 7.5 * s, 8), tuple(b + [0, 3 * s, 9])], .9, '#2f63e0', 6, M=m, lump=0, side=(0, 1, 0))
    bx(F, b + [1.2, 0, 0], (1.4, 17, 21), '#ffffff', m, seed=3); bx(F, b + [2.2, 0, 3], (.6, 9, 9), '#9fc4e8', m, seed=4); bx(F, b + [2.2, 0, -5.5], (.6, 11, 1.4), '#c9ccd6', m, seed=5); bx(F, b + [2.2, 0, -8], (.6, 8, 1.4), '#c9ccd6', m, seed=6)
def mug(F, p, yaw=0, col='#ffffff', bird=0, k=1.0):
    """coffee mug; bird = a drawing of a brown pigeon on its front (+x)"""
    M = Tr(*p) @ Rz(yaw) @ Sc(k); F.tube([(0, 0, 0), (0, 0, .8), (0, 0, 9), (0, 0, 9.6)], (3.9, 4.2, 4.3, 4.1), col, 14, M=M, lump=.01, mat='horn', ends=False); F.tube([(0, 0, 8.3), (0, 0, 8.6)], 3.7, '#4a2a18', 12, M=M, lump=0, mat='wet'); F.tube([(0, 4.0, 7.6), (0, 7.2, 6.8), (0, 7.2, 3.4), (0, 4.0, 2.4)], .8, col, 7, M=M, lump=0, mat='horn')
    if bird: F.blob((4.1, 0, 3.6), (.5, 1.9, 1.7), '#8a6a50', 1, .02, M); F.blob((4.2, 1.0, 6.1), (.5, 1.1, 1.1), '#6a4a34', 1, .02, M); F.blob((4.6, 1.3, 6.3), (.25, .3, .3), '#ff9a2e', 1, .02, M); F.tube([(4.3, 1.9, 6.0), (4.3, 3.0, 5.8)], .28, '#2a2730', 5, M=M, lump=0)
def wet(F, o, t, n=16, k=1.0, burst=0):
    """water dripping off a soaked pigeon; burst 0..1 = he shakes himself, drops fly out"""
    B = o['body']; q = np.random.RandomState(4)
    for i in range(n):
        a, z0, v, r = q.uniform(-2.2, 2.2), q.uniform(-14, 60), q.uniform(.7, 1.4), q.uniform(.9, 1.9); u = (t * v + q.uniform()) % 1; c = ap(B, (17 + 9 * math.cos(a), 19 * math.sin(a), z0)); F.blob(c + [0, 0, -45 * u * u], (r * k * .55, r * k * .55, r * k), '#bfe4ff', 1, .02, mat='wet')
    if 0 < burst < 1:
        for i in range(46): a, e, v, r = q.uniform(-math.pi, math.pi), q.uniform(-.2, 1.2), q.uniform(40, 110), q.uniform(.6, 1.7); c = ap(B, (6, 0, 24)); F.blob(c + v * burst * A3((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) + [0, 0, -60 * burst ** 2], (r * k, r * k, r * k), '#bfe4ff', 1, .02, mat='wet')
def puddle(F, r=22, x=0, y=0): F.blob((x, y, .2), (r, r * .8, .5), '#a9cfe6', 3, .10, mat='wet', seed=3)
# ------------------------------------------------------------------ office furniture (faces +x)
def screen(F, p, on='#2f8fe0', t=0, w=46, h=30, back=0):
    """monitor on the desk, its picture side towards +x (back=1: we see the back). coloured bars creep over it, no words"""
    M = Tr(*p) @ Rz(180 * back); bx(F, (0, 0, 16 + h / 2), (4, w, h), '#2b2e3a', M, seed=1); bx(F, (-1, 0, 9), (3, 6, 18), '#2b2e3a', M, seed=2); bx(F, (0, 0, .8), (14, 22, 1.6), '#2b2e3a', M, seed=3)
    F.add([ap(M, (2.4, s * (w / 2 - 2), 16 + z)) for s, z in ((-1, 2), (1, 2), (1, h - 2), (-1, h - 2))], [(0, 1, 2), (0, 2, 3)], mix(on, '#000000', .62), 'glow')
    for i in range(4): l = (w - 12) * (.35 + .6 * abs(math.sin(1.3 * i + .8 * t))); y0 = -w / 2 + 6; z = 16 + h - 7 - i * 6; F.add([ap(M, q) for q in ((2.7, y0, z), (2.7, y0 + l, z), (2.7, y0 + l, z + 2.6), (2.7, y0, z + 2.6))], [(0, 1, 2), (0, 2, 3)], mix('#ffffff', '#000000', .55), 'glow')
def keys(F, p, t=0, w=34, d=13, hole=()):
    """keyboard, the typist sits on its -x side; keys jump. hole = set of (row, col) that are gone"""
    p = A3(p); bx(F, p + [0, 0, 1], (d, w, 2), '#e9ebf0', seed=1)
    for r in range(3):
        for c in range(9):
            if (r, c) in hole: continue
            k = max(0, math.sin(2 * math.pi * (3 * t + .37 * c + .21 * r))) ** 6; bx(F, p + [(r - 1) * 3.8, (c - 4) * 3.6, 2.9 - .7 * k], (3.0, 2.9, 1.8), ('#ffffff', '#cfd4e0')[(r + c) % 2], seed=r + c)
def cubicle(F, col='#ff7a5c', t=0, w=130, d=95, h=112, kit=1):
    """one worker's box: back panel at x = 0 + two sides reaching to x = d, desk on the back panel, monitor facing +x. The worker sits at x = 78 facing -x: sitter with yaw + 180"""
    for (x, y, sx, sy) in ((0, 0, 5, w), (d / 2, w / 2, d, 5), (d / 2, -w / 2, d, 5)): bx(F, (x, y, h / 2), (sx, sy, h), col, seed=2); bx(F, (x, y, h + 1.5), (sx + 2, sy + 2, 3), '#e9ebf0', seed=3)
    bx(F, (27, 0, 71.5), (48, w - 6, 4), '#f3efe6', seed=4)
    if kit: screen(F, (15, 0, 73.5), t=t); keys(F, (38, 0, 73.5), t); mug(F, (30, 44, 73.5), 40, '#ffc52e'); bx(F, (22, -44, 78), (22, 16, 9), '#ffffff', seed=7); bx(F, (22, -43, 83.5), (21, 15, 2), '#c8ff3a', seed=8)
def swivel(F, spin=0, col='#e0342e', k=1.0, up=0):
    """chair that SPINS: seat top z 47 + up, faces +x at spin 0 (deg)"""
    for i in range(5): a = 2 * math.pi * i / 5; F.tube([(0, 0, 9), (24 * math.cos(a), 24 * math.sin(a), 5)], (2.6, 1.8), '#3a3f4e', 7, M=Sc(k), lump=0); F.blob((24 * math.cos(a), 24 * math.sin(a), 2.8), (2.8, 2.8, 2.8), '#23242e', 1, .02, Sc(k))
    F.tube([(0, 0, 7), (0, 0, 40 + up)], 2.4, '#9aa0b0', 9, M=Sc(k), lump=0, mat='horn'); M = Sc(k) @ Tr(0, 0, up) @ Rz(spin); F.blob((0, 0, 43), (24, 24, 5.5), col, 3, .015, M, seed=1); F.tube([(-19, 0, 42), (-25, 0, 52), (-25, 0, 62)], 2.2, '#3a3f4e', 7, M=M, lump=0); F.blob((-24, 0, 78), (5.5, 21, 22), col, 3, .015, M, seed=2)
    for s in (1, -1): F.tube([(-6, 24 * s, 42), (-4, 27 * s, 58), (10, 27 * s, 60)], 1.8, '#3a3f4e', 7, M=M, lump=0)
def longtable(F, L_=300, W_=110, col='#c98a4a'): F.blob((0, 0, 0), (1, 1, 1), col, 0, 0, Sc(.001)); bx(F, (0, 0, 71.5), (W_, L_, 5), col, seed=1); bx(F, (0, 0, 67), (W_ - 14, L_ - 14, 4), mix(col, '#000000', .25), seed=2); [bx(F, (0, s * L_ * .32, 33), (W_ * .5, 9, 66), '#3a3f4e', seed=3) for s in (1, -1)]
def board(F, up=0, down=0, w=190, h=120):
    """white board on legs, faces +x, middle at z 125. up 0..1 = fat green line climbs, down 0..1 = red line falls out of the board"""
    bx(F, (0, 0, 125), (4, w, h), '#ffffff', seed=1); [bx(F, (0, 0, 125 + s * h / 2), (6, w + 6, 5), '#9aa0b0', seed=2) for s in (1, -1)]; [bx(F, (0, s * w / 2, 125), (6, 5, h + 5), '#9aa0b0', seed=3) for s in (1, -1)]
    for s in (1, -1): F.tube([(-4, s * w * .4, 64), (-10, s * w * .42, 0)], 2.4, '#9aa0b0', 7, lump=0)
    F.tube([(2.6, w * .42, 80), (2.6, w * .42, 172)], .8, '#3a3f4e', 5, lump=0); F.tube([(2.6, w * .42, 80), (2.6, -w * .42, 80)], .8, '#3a3f4e', 5, lump=0)
    def line(P, k, col):
        if k <= .01: return
        P = [A3(p) for p in P]; n = (len(P) - 1) * k; i = int(n); Q = P[:i + 1] + ([P[i] + (P[i + 1] - P[i]) * (n - i)] if i < len(P) - 1 else []); len(Q) > 1 and F.tube(Q, 2.6, col, 8, lump=0, mat='horn'); F.blob(Q[-1], (4.2, 4.2, 4.2), col, 1, .02, mat='horn')
    line([(4, w * .38, 88), (4, w * .2, 104), (4, w * .08, 98), (4, -w * .12, 132), (4, -w * .22, 126), (4, -w * .38, 172)], up, '#22b04a'); line([(5, w * .38, 172), (5, w * .16, 140), (5, w * .04, 148), (5, -w * .16, 92), (5, -w * .30, 60), (6, -w * .34, 14)], down, '#e0342e')
def cooler(F, t=0, bub=1):
    """water cooler, faces +x, bottle top z 142"""
    bx(F, (0, 0, 48), (34, 34, 96), '#f3f5f8', seed=1); bx(F, (17.5, 0, 72), (2, 24, 20), '#c9d2de', seed=2); [F.blob((21, 5 * s, 78), (3, 1.8, 1.8), c, 1, .02, mat='horn') for s, c in ((1, '#e0342e'), (-1, '#2f63e0'))]; F.tube([(0, 0, 95), (0, 0, 100), (0, 0, 106), (0, 0, 136), (0, 0, 142)], (6, 8, 15, 15.5, 13), '#8fd0f4', 18, lump=0, mat='wet')
    for i in range(int(7 * bub)): u = (t * .9 + i * .37) % 1; F.blob((9 + 6.8 * math.cos(i), 13 * math.sin(2.1 * i), 106 + 28 * u), (1.6 + i % 3 * .5,) * 3, '#ffffff', 1, .02)
def cone(F, M): F.tube([(0, 0, 0), (0, 0, 8.5)], (.3, 3.3), '#ffffff', 10, M=M, lump=0)
def bossdesk(F, w=260, d=110): bx(F, (0, 0, 73), (d, w, 7), '#5a2f1a', seed=1); bx(F, (d / 2 - 6, 0, 35), (6, w - 20, 70), '#7a3f22', seed=2); [bx(F, (d / 2 - 2, y * w * .29, 36), (2, w * .24, 50), '#8f4f2c', seed=3) for y in (-1, 0, 1)]; [bx(F, (0, s * (w / 2 - 14), 35), (d - 14, 14, 70), '#7a3f22', seed=4) for s in (1, -1)]; F.tube([(d / 2 + 1, -w / 2, 73), (d / 2 + 1, w / 2, 73)], 1.8, GOLD, 8, lump=0, mat='horn')
def pencil_(F, M): F.tube([(-9, 0, 0), (7, 0, 0)], .9, '#ffc52e', 6, M=M, lump=0); F.tube([(7, 0, 0), (9.6, 0, 0)], (.9, .1), '#e8c79a', 6, M=M, lump=0); F.blob((-9.6, 0, 0), (1.1, 1, 1), '#ff7a9a', 1, .02, M)
def plant(F, k=1.0, seed=1):
    F.tube([(0, 0, 0), (0, 0, 24)], (11, 14), '#e9ebf0', 14, M=Sc(k), lump=0); F.blob((0, 0, 23), (12.5, 12.5, 2), '#4a3020', 2, .06, Sc(k)); q = np.random.RandomState(seed)
    for i in range(9): a = 2.4 * i; l = q.uniform(34, 62); F.tube([(0, 0, 22), (9 * math.cos(a), 9 * math.sin(a), 22 + l * .7), (24 * math.cos(a), 24 * math.sin(a), 22 + l)], (1.4, 6, .6), ('#2f9a4a', '#3fb55c')[i % 2], 6, .2, Sc(k), side=(0, 0, 1), seed=i)
def carton(F, M, stuff=1): bx(F, (0, 0, 12), (30, 40, 24), '#c99a5e', M, seed=1); stuff and (F.tube([(4, -8, 24), (4, -8, 38)], 5, '#2f9a4a', 8, M=M), mug(F, tuple(ap(M, (4, 9, 22))), 0, '#ff4f9a'), bx(F, (-6, 6, 30), (4, 20, 16), '#ffffff', M, seed=4))
# ------------------------------------------------------------------ walls and window (face +x)
RAINY, BLDG = '#66788a', ('#36424e', '#3f4c59', '#2e3944')
def winwall(F, w=700, h=430, n=4, sill=92, top=236, col='#f1ece0', open_=None, t=0, rain=1, frame='#ffffff'):
    """wall with n big windows, grey rainy city behind, rain runs down. open_ = index of the window that stands open (its wing swung in). Stone sill top at z = sill, 26 cm deep: a bird stands at x = 12, z = sill"""
    s = w / n; bx(F, (-6, 0, sill / 2 - 3), (12, w, sill - 6), col, seed=1); bx(F, (-6, 0, (h + top) / 2), (12, w, h - top), col, seed=2); bx(F, (6, 0, sill - 3), (36, w, 6), '#ffffff', seed=3)
    F.add([(-60, -w, -40), (-60, w, -40), (-60, w, h - 25), (-60, -w, h - 25)], [(0, 1, 2), (0, 2, 3)], mix(RAINY, '#000000', .30), 'glow'); q = np.random.RandomState(7)
    for i in range(18): y = -w * .75 + i * w * 1.5 / 17; bh = q.uniform(90, 215); bx(F, (-52, y, bh / 2), (5, q.uniform(40, 75), bh), BLDG[i % 3], seed=i); [F.add([(-49, y + a, z), (-49, y + a + 6, z), (-49, y + a + 6, z + 8), (-49, y + a, z + 8)], [(0, 1, 2), (0, 2, 3)], '#8a6a2a', 'glow') for a in (-14, 6) for z in range(100, int(bh) - 12, 22) if q.uniform() > .55]
    for i in range(n + 1): bx(F, (-5, -w / 2 + i * s, (sill + top) / 2), (12, 16, top - sill), col, seed=4)
    for i in range(n):
        y = -w / 2 + (i + .5) * s; b = s - 16; m = np.eye(4) if i != open_ else Tr(0, y + b / 2, 0) @ Rz(105) @ Tr(0, -y - b / 2, 0)
        for (yy, zz, sy, sz) in ((y - b / 2 + 3, (sill + top) / 2, 6, top - sill), (y + b / 2 - 3, (sill + top) / 2, 6, top - sill), (y, sill + 3, b, 6), (y, top - 3, b, 6), (y, (sill + top) / 2 + 24, b, 4)): bx(F, (0, yy, zz), (7, sy, sz), frame, m, seed=5)
        if i != open_ and rain:
            for j in range(16): yy = y + q.uniform(-.46, .46) * b; v = q.uniform(.35, .8); u = (t * v + q.uniform()) % 1; z = top - 8 - u * (top - sill - 14); F.tube([(1.5, yy, z), (1.5, yy + .6, z + q.uniform(4, 13))], (.9, .25), '#dff0fb', 5, lump=0, mat='wet')
    if rain:
        for i in range(70): y, x0, v, p0 = q.uniform(-w * .6, w * .6), q.uniform(-46, -12), q.uniform(2.2, 3.0), q.uniform(); z = 300 - ((t * v + p0) % 1) * 300; F.tube([(x0, y, z), (x0, y + 2.5, z + 17)], .35, '#d5e6f2', 4, lump=0)
def wall(F, w=700, h=430, col='#f1ece0', band='#18a08a'): bx(F, (-6, 0, h / 2), (12, w, h), col, seed=1); band and bx(F, (.8, 0, 105), (1.6, w, 26), band, seed=2); bx(F, (1, 0, 6), (3, w, 12), '#ffffff', seed=3)
def carpet(F, w=1500, col='#6f97ba'): bx(F, (0, 0, .2), (w, w, .9), col, seed=1)
def lamp(F): bx(F, (0, 0, 0), (30, 120, 6), '#ffffff', seed=1); F.add([(-13, -57, -3.2), (13, -57, -3.2), (13, 57, -3.2), (-13, 57, -3.2)], [(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)], '#8a8474', 'glow')
def calendar(F, ring_=1): bx(F, (1, 0, 0), (2, 60, 70), '#ffffff', seed=1); bx(F, (2, 0, 28), (2, 60, 14), '#e0342e', seed=2); [bx(F, (2.2, (c - 2) * 11, 12 - r * 11), (.6, 7, 7), '#dfe3ea', seed=3) for r in range(4) for c in range(5)]; ring_ and [ring(F, (3.4, 0, 1), r, .9, '#e0342e', 'x') for r in (6.5, 10.5)]
