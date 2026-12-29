"""PIGEON 06 cast and props (courtroom). cm, floor z = 0. Furniture faces +x (towards the room) like pew(): put it with yaw -90 so it faces the camera."""
from claybody import *; import clay, claybody
from props import church_hat, star, drop, pillow, mic, podium, notebook, cushion, cat
from props5 import suit, pew, tears, bird_tears, hanky, table, doorwall, sack
WOOD, WOOD2, GOLD, BRASS = '#7a3f22', '#4f2715', '#f0b428', '#c8922a'
clay.WHO.update(
 judge=dict(skin='#7a4a30', hair='#f1eee6', brow='#e9e6de', old=1, fat=.6, nose=1.25, lips=1.1, iris='#4a2c18', cut='short', w=1.04, jaw=1.08),
 blue=dict(skin='#e8b896', hair='#8a4a22', brow='#7a3f1c', nose=1.2, lips=.85, iris='#4a7f9a', cut='short', w=.96, jaw=1.05),
 orange=dict(skin='#8a5636', hair='#8a5636', brow='#17110f', beard='mous', nose=1.1, lips=1.1, iris='#3a2214', cut='bald', w=.98),
 bailiff=dict(skin='#c08a66', hair='#17110f', brow='#17110f', beard='mous', fat=.5, nose=1.15, lips=1.0, iris='#3a2a1a', cut='short', w=1.02, jaw=1.1),
 typist=dict(skin='#6b432f', hair='#c22a6a', brow='#17110f', w=.95, jaw=.92, nose=.98, lips=1.35, iris='#3a2214', cut='bun', lash=1),
 tony=dict(skin='#d69a72', hair='#2a1a16', brow='#2a1a16', beard='mous', fat=1.0, nose=1.3, lips=1.05, iris='#5b3a1e', cut='short', w=1.1, jaw=1.1))
claybody.WEAR.update(
 judge=dict(top='#23222c', st='#23222c', pant='#23222c', shoe='#c8ff3a', fat=5), blue=dict(top='#2f63e0', st='#2f63e0', pant='#234bb0', shoe='#ffffff', fat=-1),
 orange=dict(top='#ff7a1e', st='#ff7a1e', pant='#d95f0c', shoe='#2b2c36', fat=2), bailiff=dict(top='#1f9a5c', st='#ffd24a', pant='#22242e', shoe='#17171c', fat=5),
 typist=dict(top='#8a4fd0', st='#ffd24a', pant='#4a2a90', shoe='#ffd24a', fat=2), tony=dict(top='#f7f4ee', st='#e0342e', pant='#5a7fb8', shoe='#e0342e', fat=14))
def baker_hat(F, M):
    F.tube([(-1.4, 0, 6.6), (-1.6, 0, 12)], 10.3, '#ffffff', 16, .96, M, seed=2, lump=.01)
    for i in range(7): a = i * 2 * math.pi / 7; F.blob((-1.8 + 5.6 * math.cos(a), 5.6 * math.sin(a), 15.5), (6.2, 6.2, 5.6), '#ffffff', 2, .04, M, seed=i)
    F.blob((-1.8, 0, 18), (8, 8, 5), '#ffffff', 2, .04, M, seed=9)
def toupee(F, M): F.blob((-1.2, 0, 9.6), (9.6, 8.8, 4.8), '#3a1f12', 3, .10, M, seed=4); F.blob((6.2, 1.5, 8.6), (3.4, 6.0, 2.6), '#3a1f12', 2, .12, M, seed=5)
def curls(F, M):
    """judge: white curls down both sides, over his own hair"""
    for s in (1, -1):
        for r in range(4):
            for c in range(3): F.blob((3.2 - 4.4 * c, s * (8.8 + .5 * math.sin(r)), 6.5 - 4.3 * r), (2.6, 2.0, 2.5), '#f4f1e8', 2, .06, M, seed=r * 3 + c)
    for i in range(5): F.blob((4.0 - 1.1 * abs(i - 2), (i - 2) * 3.5, 10.6 - .5 * abs(i - 2)), (2.8, 2.5, 2.5), '#f4f1e8', 2, .06, M, seed=20 + i)
def glasses(F, M, col='#f0b428', dz=0):
    """tiny round glasses, low on the nose"""
    for s in (1, -1): ring(F, (11.4, 3.3 * s, -1.0 + dz), 2.35, .26, col, 'x', M); F.tube([(11.2, 5.6 * s, -.8 + dz), (4, 8.6 * s, .4 + dz), (0, 9.2 * s, .6)], .22, col, 5, M=M, lump=0, mat='horn')
    F.tube([(11.6, 1.0, -.9 + dz), (12.4, 0, -.5 + dz), (11.6, -1.0, -.9 + dz)], .26, col, 5, M=M, lump=0, mat='horn')
def jrobe(F, T0, c='#23222c', trim='#c8ff3a'):
    """judge's robe with a loud lime lining and a white collar"""
    F.tube([(-2, 0, -56), (-1, 0, -20), (.5, 0, 3), (2.5, 0, 20), (1.2, 0, 36), (-.6, 0, 47)], (29, 25, 23.5, 23, 19.6, 11.5), c, 18, 1.27, T0, seed=4, lump=.04, ends=False)
    for s in (1, -1): F.tube([(6, 6.0 * s, 47.5), (22.5, 4 * s, 35), (27.5, 2.6 * s, 19), (27.5, 2.4 * s, 0), (30.5, 2.4 * s, -20)], (2.0, 2.0, 2.0, 2.0, 2.0), trim, 6, .4, T0, side=(1, 0, 0), lump=.02, seed=5)
    for s in (1, -1): F.tube([(10.5, 1.5 * s, 47), (18.6, 3.4 * s, 36)], (1.8, 3.4), '#ffffff', 6, .3, T0, side=(1, 0, 0), lump=.02, seed=6)
def apron(F, T0, col='#ffffff'): F.tube([(24, 0, 33), (31.5, 0, 18), (31, 0, 4), (28, 0, -16)], (13, 17, 19, 19), col, 10, .16, T0, side=(1, 0, 0), lump=.02, seed=3)
HAT = dict(orange=toupee, tony=baker_hat)
def dress(who): return dict(hat=HAT[who]) if who in HAT else {}
def extra(F, who, o):
    if who == 'judge': jrobe(F, o['torso']); curls(F, o['head']); glasses(F, o['head'])
    if who == 'blue': suit(F, o['torso'], fork=0, tie='#ffd21f', lapel='#234bb0')
    if who == 'orange': suit(F, o['torso'], fork=0, tie='#18a08a', lapel='#d95f0c')
    if who == 'bailiff': star(F, o['torso'] @ Tr(20.5, 9, 33), 3.4)
    if who == 'tony': apron(F, o['torso'])
    if who == 'typist': [F.blob(ap(o['head'], (0, 9.6 * s, -5.5)), (1.5, 1.5, 3.2), GOLD, 2, .02, mat='horn') for s in (1, -1)]
def nails(F, o, col='#ff3f8e', l=5.5):
    """typist's very long nails: call after person(), o = its result"""
    for i, s in enumerate((1, -1)):
        h, w = A3(o['hold'][i]), A3(o['wrist'][i]); d = unit(h - w)
        for j in range(4): b = h + d * 5 + A3((0, (j - 1.5) * 2.2, .4)); F.tube([b, b + d * l * .6 + [0, 0, -.6], b + d * l + [0, 0, -2.2]], (.75, .65, .2), col, 6, seed=j, lump=0, mat='horn')
# ------------------------------------------------------------------ the hammer
def hammer(F, M, k=1.0):
    """gavel. M: origin = grip at the end of the handle, +x = along the handle to the head; the head hits with its -z face"""
    M = M @ Sc(k); F.tube([(-2, 0, 0), (0, 0, 0), (12, 0, 0), (24, 0, 0)], (1.5, 1.3, 1.0, 1.3), WOOD, 9, M=M, lump=0, mat='horn'); F.tube([(27, 0, -8), (27, 0, -5.5), (27, 0, 5.5), (27, 0, 8)], (5.4, 5.8, 5.8, 5.4), '#8f4a26', 14, M=M, lump=0, mat='horn')
    for z in (-5.2, 5.2): F.tube([(27, 0, z - .8), (27, 0, z + .8)], 6.1, GOLD, 14, M=M, lump=0, mat='horn')
def block(F, p): F.tube([A3(p), A3(p) + [0, 0, 3.2]], (8.6, 7.6), '#8f4a26', 18, lump=0, mat='horn')
# ------------------------------------------------------------------ furniture (faces +x)
def panel_front(F, x, w, z0, z1, n, col=WOOD):
    """wood front with raised panels at x, width w along y"""
    bx(F, (x, 0, (z0 + z1) / 2), (6, w, z1 - z0), col, seed=2); s = w / n
    for i in range(n): y = -w / 2 + s * (i + .5); bx(F, (x + 3.4, y, (z0 + z1) / 2), (2, s * .78, (z1 - z0) * .72), mix(col, '#ffffff', .10), seed=i); bx(F, (x + 4.6, y, (z0 + z1) / 2), (1.6, s * .56, (z1 - z0) * .52), mix(col, '#000000', .12), seed=i + 9)
BENCH_TOP, BENCH_UP = 158, 98                                              # height of the desk top / of the platform the judge stands on
def bench_(F, w=230):
    """THE JUDGE'S BENCH, high: front at x = 0, top z 158, judge stands or sits behind it at x = -48 on the platform z 98 (put him with z=.98)"""
    bx(F, (-50, 0, 36), (100, w + 40, BENCH_UP), WOOD2, seed=1); panel_front(F, 0, w, 0, BENCH_TOP - 5, 4); bx(F, (-14, 0, BENCH_TOP - 2.5), (42, w + 14, 5), mix(WOOD, '#000000', .2), seed=5); F.tube([(8, -w / 2 - 7, BENCH_TOP - 2), (8, w / 2 + 7, BENCH_TOP - 2)], 2.0, GOLD, 8, lump=0, mat='horn')
    for s in (1, -1): bx(F, (-26, s * (w / 2 - 2), BENCH_TOP / 2), (50, 6, BENCH_TOP - 6), WOOD, seed=6); bx(F, (3, s * (w / 2 + 4), BENCH_TOP / 2), (12, 12, BENCH_TOP), mix(WOOD, '#000000', .1), seed=7); F.blob((3, s * (w / 2 + 4), BENCH_TOP + 7), (7, 7, 7), GOLD, 2, .02, mat='horn')
    bx(F, (6, 0, 6), (16, w + 6, 12), WOOD2, seed=8)
def throne(F):
    """big red chair behind the bench: origin on the platform"""
    bx(F, (-16, 0, 62), (10, 74, 124), WOOD, seed=1); [F.blob((-9, y * 15, 34 + 17 * z), (5, 8.6, 9.4), '#c8264a', 2, .03, seed=int(4 + 2 * y) + 9 * z) for y in (-1.6, -.55, .55, 1.6) for z in range(5)]
    for s in (1, -1): F.blob((-16, s * 34, 128), (6, 6, 7), GOLD, 2, .02, mat='horn')
def stand(F):
    """witness stand: box open at the back, rail top z 92, mic. The hero stands on the rail (z 94) or on a stack of books inside"""
    panel_front(F, 26, 84, 0, 90, 2)
    for s in (1, -1): bx(F, (0, s * 40, 45), (54, 5, 90), WOOD, seed=3); bx(F, (0, s * 40, 91.5), (60, 9, 4), mix(WOOD, '#000000', .2), seed=4)
    bx(F, (27, 0, 91.5), (12, 88, 4), mix(WOOD, '#000000', .2), seed=5)
def jurybox(F, w=330):
    """front of the jury box at x = 60 (rail z 82) + first bench at x = 0 (floor) + second bench at x = -78 on a step of 26 cm: seat people with sitter(z=0) and sitter(z=.26)"""
    panel_front(F, 60, w, 0, 80, 5); bx(F, (60, 0, 82), (12, w + 8, 5), mix(WOOD, '#000000', .2), seed=5); bx(F, (-84, 0, 13), (96, w, 26), WOOD2, seed=6); pew(F, w); m = F.M; F.M = m @ Tr(-78, 0, 26); pew(F, w); F.M = m
    for s in (1, -1): bx(F, (-32, s * (w / 2 + 3), 45), (188, 6, 90), WOOD, seed=7)
def desk(F, w=120, d=60, h=74): bx(F, (0, 0, h - 2.5), (d, w, 5), WOOD, seed=1); [bx(F, (x * (d / 2 - 5), y * (w / 2 - 5), (h - 5) / 2), (7, 7, h - 5), WOOD2, seed=2) for x in (1, -1) for y in (1, -1)]; bx(F, (d / 2 - 4, 0, h - 20), (3, w - 12, 30), WOOD, seed=3)
def typer(F, p, t=0, paper=0):
    """little typing machine for the desk; keys jump in turn, paper 0..1 = length of the strip that crawls out of it. It faces +x, the typist sits on its -x side"""
    p = A3(p); bx(F, p + [2, 0, 5], (22, 32, 10), '#3a3f4e', seed=1); bx(F, p + [8, 0, 13], (10, 30, 8), '#4a5064', seed=2)
    for r in range(3):
        for c in range(8): k = max(0, math.sin(2 * math.pi * (3.5 * t + .37 * c + .21 * r))) ** 6; F.blob(p + [-2 - 3.6 * r, (c - 3.5) * 3.7, 11.2 - 1.6 * k - .5 * r], (1.4, 1.5, 1.0), ('#ffffff', '#ff4f9a', '#c8ff3a')[(r + c) % 3], 1, .02, mat='horn')
    n = 14; L_ = 6 + 60 * paper; P = [p + [9 + 10 * math.sin(1.5 * u) + 3 * u, 0, 17 + 14 * math.sin(2.4 * u) * min(1, paper * 3 + .3) - 26 * u * u * paper] for u in [i / n for i in range(n + 1)]]; F.tube(P, 10, '#ffffff', 6, .04, side=(0, 0, 1), lump=.01, seed=4)
def bigbook(F, M, op=0, k=1.0, col='#8c1f2c', flip=None):
    """huge law book lying flat (z up). op 0 shut .. 1 open, flip = list of 0..1 = pages in the air"""
    M = M @ Sc(k); a = 90 - 90 * op
    for s in (1, -1): m = M @ Rx(-s * a) @ Tr(0, s * 20, 0); bx(F, (0, 0, 0), (54, 40, 2), col, m, seed=1); bx(F, (0, -s * .5, 5.4), (50, 37, 9), '#f6efdc', m, seed=2); [bx(F, (x, s * 18, -1.2), (6, 6, .8), GOLD, m, seed=3) for x in (22, -22)]
    for i, q in enumerate(flip or []): m = M @ Tr(0, 0, 8) @ Rx(-88 + 176 * q); F.tube([(0, 0, 0), (0, 0, 14), (0, 2.5 * math.sin(3 * q), 26), (0, 6 * math.sin(3.1 * q), 36)], 25, '#fffaf0', 6, .02, m, side=(1, 0, 0), lump=.01, seed=i)
def loaf(F, M, k=1.0): bread(F, M @ Sc(k))
def breadbag(F, p, k=1.0, yaw=0):
    """fat paper bag, three loaves stick out"""
    M = Tr(*p) @ Rz(yaw) @ Sc(k); F.tube([(0, 0, 0), (0, 0, 2), (0, 0, 16), (0, 0, 27)], (9.5, 11, 12, 10.5), '#d9b27a', 9, 1.2, M, seed=3, lump=.06, ends=False)
    for i, (x, y, a) in enumerate(((-3, -5, -12), (2, 1, 4), (-1, 7, 15))): loaf(F, M @ Tr(x, y, 28 + 2 * i) @ Rx(-a) @ Ry(-82), .95)
def crumbs(F, M, n=9, r=11, seed=1):
    """bread crumbs stuck on his chest: M = body frame (pigeon()['body']), body units"""
    q = np.random.RandomState(seed)
    for i in range(n): y = q.uniform(-1, 1) * r; z = q.uniform(-.6, 1) * r; F.blob((33.5 - .022 * (y * y + z * z), y, z + 4), tuple(q.uniform(1.2, 2.3, 3)), ('#e8b25a', '#d99a4a', '#f3d08a')[i % 3], 1, .15, M, seed=i)
def sill(F, w=200):
    """stone window sill he stands on, front edge towards -x (the room is on +x)"""
    bx(F, (0, 0, -5), (46, w, 10), '#e9e2d2', seed=1); bx(F, (21, 0, -13), (8, w - 8, 8), '#cfc6b2', seed=2)
def bird_robe(F, o, c='#23222c', trim='#c8ff3a', s=.5, k=1.0):
    """the judge's robe on the pigeon: much too big, pooled round him. o = out of pigeon(); s = his size"""
    H = 46 * k * s / .5; m = Tr(4 * s / .5, 0, 0); F.tube([(0, 0, 0), (0, 0, 2), (0, 0, H * .35), (1, 0, H * .7), (3.5, 0, H * .93)], (25, 21, 15.5, 12.2, 7.6), c, 18, 1.05, m, seed=4, lump=.07, ends=False)
    for q in (1, -1): F.tube([(8.6, 2.4 * q, H * .95), (13.6, 1.8 * q, H * .68), (17, 1.4 * q, H * .34), (22, 1.4 * q, 3)], 1.3, trim, 6, .5, m, side=(1, 0, 0), lump=.02, seed=5)
def bow(F, M, col='#ff4f9a'): [F.blob((-.2, .55 * s, 1.05), (.42, .5, .34), col, 2, .05, M, seed=3) for s in (1, -1)]; F.blob((-.1, 0, 1.05), (.24, .2, .24), mix(col, '#000000', .15), 2, .02, M)
