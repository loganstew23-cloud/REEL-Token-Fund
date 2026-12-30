"""PIGEON 08 cast and props (God's office on a cloud). cm, z up. Things that stand face +x: put them with yaw -90 so they face the camera."""
from claybody import *; import clay, claybody
from props import cushion, pillow, candle, notebook, cat, star, drop, lamp_post
from props5 import tears, bird_tears, hanky, flower, suit
from props6 import glasses, loaf, crumbs, desk, sill
from props7 import swivel, plant, carton, screen, keys, mug, winwall, wall, carpet, bird_tie, lamp, _chest
GOLD, CLOUD, RED, SOUP, SEA = '#f0b428', '#f7f8fc', '#ff2a22', '#f08a24', '#2f8fe0'
clay.WHO.update(
 god=dict(skin='#a86e4c', hair='#f6f4ef', brow='#f6f4ef', beard=1, old=1, nose=1.25, lips=1.1, iris='#5a8fd0', cut='short', w=1.08, jaw=1.08),
 gary=dict(skin='#dca98a', hair='#5a3a24', brow='#4a2e1c', beard='mous', nose=1.35, lips=.85, iris='#5a6a4a', cut='short', w=.96, jaw=1.05),
 flyer=dict(skin='#7a4a30', hair='#17110f', brow='#17110f', nose=1.05, lips=1.25, iris='#3a2214', cut='short', w=.95),
 girl=dict(skin='#e8b896', hair='#e0641e', brow='#b04a14', nose=.75, lips=1.0, iris='#3f8f5a', cut='bun', lash=1, w=.98, jaw=.86),
 signlady=dict(skin='#8a5636', hair='#2a1c18', brow='#17110f', nose=1.0, lips=1.35, iris='#3a2214', cut='bun', lash=1, fat=.5),
 hauler=dict(skin='#d69a72', hair='#2a1c14', brow='#2a1c14', stub=1, nose=1.2, lips=1.0, iris='#5a7a4a', cut='short', w=1.05, jaw=1.12),
 brain=dict(skin='#e8c4a4', hair='#f2f2f4', brow='#d9d9de', old=1, nose=1.3, lips=.9, iris='#4a8fb0', cut='bald', w=.94))
claybody.WEAR.update(
 god=dict(top='#18a0b8', st='#1592a8', pant='#f3e6c8', shoe='#ff7a3c', fat=7), gary=dict(top='#8a8f9c', st='#7a7f8c', pant='#6a6f7c', shoe='#3a2a20', fat=2),
 flyer=dict(top='#7a4a30', st='#7a4a30', pant='#ff3f8e', shoe='#7a4a30', fat=0), girl=dict(top='#ffd24a', st='#ff7ab0', pant='#ff7ab0', shoe='#ffffff', fat=-2),
 signlady=dict(top='#c85ae0', st='#ffd24a', pant='#7a2fb8', shoe='#ff9cc4', fat=4), hauler=dict(top='#ff7a1e', st='#ffffff', pant='#2a4fb0', shoe='#f4f4f2', fat=5), brain=dict(top='#ffffff', st='#e6ebf2', pant='#4a5a72', shoe='#23242e', fat=-1))
CROWD = ('tourist', 'gran', 'teen', 'poopman', 'auntie', 'jogger', 'sculptor', 'lady', 'staff', 'cop')            # people of the world (dress(): cop needs nothing)
# ------------------------------------------------------------------ hats and clothes
def beard(F, M, k=1.0):
    """God's long white beard, on top of the short one"""
    for i, (y, l, r) in enumerate(((0, 11, 4.2), (3.4, 8.5, 3.4), (-3.4, 8.5, 3.4), (5.9, 5.5, 2.4), (-5.9, 5.5, 2.4))): F.tube([(7.2 - abs(y) * .5, y, -10.6), (9.0 - abs(y) * .5, y * .95, -12 - l * .45 * k), (8.2 - abs(y) * .4, y * .6, -11.5 - l * k)], (r, r * .95, .5), '#f6f4ef', 9, .7, M, seed=i, side=(1, 0, 0), lump=.10)
def godhair(F, M): [F.tube([(-3.5, 6.6 * s, 7), (-4.5, 9.0 * s, 0), (-4.0, 9.4 * s, -8), (-3.0, 10.4 * s, -13)], (4.6, 4.4, 3.6, 1.2), '#f6f4ef', 9, .8, M, seed=2, lump=.10) for s in (1, -1)]; F.tube([(-6, 0, 6), (-9.6, 0, -2), (-9.8, 0, -13)], (8, 7.4, 4), '#f6f4ef', 11, .8, M, side=(1, 0, 0), lump=.10)
def strawhat(F, M): F.blob((-1.0, 0, 8.6), (17, 17, 1.2), '#f0d080', 3, .04, M); F.tube([(-1, 0, 8.6), (-1, 0, 15), (-1, 0, 16.5)], (10.4, 9.0, 6), '#f0d080', 16, M=M, lump=.02); F.tube([(-1, 0, 9.4), (-1, 0, 11.6)], 10.7, '#ff4f9a', 16, M=M, lump=0, ends=False)
def sunglasses(F, M, up=0):
    """up 0..1 = pushed onto the forehead"""
    m = M @ Tr(.6, 0, 5.6 * up) @ Ry(-24 * up)
    for s in (1, -1): F.blob((9.2, 3.35 * s, .1), (.7, 2.75, 2.2), '#15161c', 3, .01, m, mat='horn'); F.tube([(9.0, 5.6 * s, .8), (4.0, 9.0 * s, .8), (-1.5, 9.6 * s, .6)], .42, GOLD, 6, M=m, lump=0, mat='horn')
    F.tube([(9.8, -1.2, .9), (10.4, 0, 1.2), (9.8, 1.2, .9)], .42, GOLD, 6, M=m, lump=0, mat='horn')
def fedora(F, M): F.blob((-.6, 0, 8.2), (14.2, 12.8, 1.1), '#6b4a34', 3, .03, M); F.tube([(-1, 0, 8.2), (-1, 0, 14.6), (-1.2, 0, 15.6)], (10.2, 9.0, 7.6), '#6b4a34', 14, .92, M, lump=.03, ends=False); F.blob((-1.2, 0, 15.4), (7.8, 7.2, 1.4), '#5d3f2c', 2, .04, M); F.tube([(-1, 0, 9), (-1, 0, 11.2)], 10.5, '#2f2420', 14, .92, M, lump=0, ends=False)
def wildhair(F, M):
    q = np.random.RandomState(4)
    for i in range(26): a = q.uniform(.9, 2 * math.pi - .9); e = q.uniform(-.2, .9); d = A3((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); p = d * [9, 8.6, 8] + [-1, 0, 4.5]; F.tube([p, p + d * 5 + [0, 0, 1], p + d * q.uniform(7, 12) + [0, 0, q.uniform(-1, 4)]], (2.2, 1.6, .3), '#f2f2f4', 6, M=M, seed=i, lump=.08)
def curlers(F, M): [F.tube([(x, -3.2 + y, z), (x, 3.2 + y, z)], 2.5, c, 10, M=M, seed=i, lump=.04) for i, (x, y, z, c) in enumerate(((6.4, 0, 9.6, '#ff7ab0'), (1.6, 0, 12.4, '#8fd0f4'), (-3.6, 0, 12.2, '#ff7ab0'), (3.4, 6.6, 9.4, '#8fd0f4'), (3.4, -6.6, 9.4, '#8fd0f4')))]
def bathrobe(F, T0, c='#fbf8f2', trim='#ffd24a'):
    """God's white bathrobe, open in front: the flower shirt shows"""
    F.tube([(-1, 0, -52), (0, 0, -20), (1.6, 0, 3), (3.4, 0, 20), (1.6, 0, 34), (-.6, 0, 46)], (32, 28.5, 27.6, 27, 22.6, 12.6), c, 18, 1.24, T0, seed=4, lump=.03, ends=False); F.tube([(16, 0, 46), (26.6, 0, 34), (30.6, 0, 22)], (7, 8.5, .8), '#18a0b8', 9, .16, T0, side=(1, 0, 0), lump=.02); [flower(F, ap(T0, p), 3.4, k, i) for i, (p, k) in enumerate((((24.4, 3.6, 39), '#ff4f9a'), ((29.2, -3.0, 31), '#ffd24a')))]
    for s in (1, -1): F.tube([(9, 9.0 * s, 47), (25.6, 9.4 * s, 35), (31.6, 1.2 * s, 19), (31, 1.6 * s, 0), (31, 1.8 * s, -22), (32.5, 1.8 * s, -48)], (2.8, 3.4, 3.4, 3.2, 3.2, 3.2), trim, 6, .4, T0, side=(1, 0, 0), lump=.02, seed=5)
    F.tube([(1.6, 0, 7), (1.6, 0, 11.5)], 28.8, trim, 18, 1.24, T0, lump=0, ends=False)
def flowershirt(F, T0): [flower(F, ap(T0, p), r, c, i) for i, (p, r, c) in enumerate((((22.5, 7, 30), 3.6, '#ff4f9a'), ((25.4, -7, 21), 4.2, '#ffd24a'), ((25.6, 6, 11), 4.0, '#ffffff'), ((21.8, -8, 34), 3.2, '#ff7a3c'), ((25.0, -4, 5), 3.4, '#ff4f9a')))]
def cape(F, T0, t=0, col='#e0342e'): F.tube([(-9, 0, 45), (-17, 0, 30), (-24, 0, 6), (-32 - 6 * math.sin(5 * t), 0, -22), (-42 - 9 * math.sin(5 * t + .8), 0, -46)], (9, 15, 19, 22, 24), col, 14, .14, T0, side=(1, 0, 0), lump=.05, ends=False)
HAT = dict(gary=fedora, signlady=curlers)
def dress(who): return dict(hat=HAT[who]) if who in HAT else dict(hat=False) if who == 'oldman' else {}
def extra(F, who, o, robe_=0):
    if who == 'god': beard(F, o['head']); godhair(F, o['head']); robe_ or flowershirt(F, o['torso']); robe_ and bathrobe(F, o['torso'])                       # robe_=1: white bathrobe (01 to 07, end of 43)
    if who == 'gary': suit(F, o['torso'], fork=0, shirt='#e8ecf2', tie='#5a7a5a', lapel='#7a7f8c')
    if who == 'brain': wildhair(F, o['head']); glasses(F, o['head'], '#23242e')
    if who == 'signlady': [ring(F, (.1, 7.5 * s, -6.2), 2.8, .45, GOLD, 'y', o['head']) for s in (1, -1)]
# ------------------------------------------------------------------ on the hero
def halo(F, HM, y=0, roll=14, pitch=-8, up=1.6, r=1.95, glow=1):
    """God's halo on the pigeon (HM = o['head'], head units): far too big, crooked on his crest. y, roll, pitch deg; up = height over the middle of the head. 0 roll / pitch = straight"""
    m = HM @ Tr(-.15, 0, up) @ Rz(y) @ Rx(roll) @ Ry(pitch); P = [(r * math.cos(a), r * math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, 29)]; F.tube(P, .2, '#ffd24a', 8, M=m, lump=.01, mat='horn', ends=False, side=(0, 0, 1)); glow and F.tube([A3(p) * .93 for p in P], .06, '#ffcf5a', 6, M=m, lump=0, mat='glow', ends=False, side=(0, 0, 1))
def godhalo(F, HM): ring(F, (0, 0, 0), 11.5, 1.3, '#ffd24a', 'z', HM @ Tr(-2, 0, 21) @ Ry(-8), n=26)                # God's own (only 01 before the drop, 43)
# ------------------------------------------------------------------ wings on people: T0 = o['torso']
def wings(F, T0, k=1.0, flap=0, open_=1.0, col='#ffffff'):
    """angel wings out of the back. k = size (1 = 60 cm a side, Gary 4), flap -1..1, open_ 0 folded .. 1"""
    for s in (1, -1):
        a = math.radians(78 - 52 * open_ + 30 * flap); d = A3((-.30, s * math.cos(a), math.sin(a))); d /= np.linalg.norm(d); r0 = A3((-13, 6 * s, 34)); r1 = r0 + d * 28 * k; d2 = unit(d + A3((0, .35 * s, -.55))); r2 = r1 + d2 * 34 * k
        F.tube([r0, (r0 + r1) / 2 + [0, 0, 2 * k], r1, r2], (3.0 * k ** .8, 4.2 * k ** .9, 4.4 * k ** .9, 1.8 * k ** .9), col, 9, .8, T0, seed=3, lump=.04)
        for row, (n, l0, w) in enumerate(((11, 34, 4.6), (9, 20, 4.4))):
            for j in range(n):
                u = j / (n - 1); b = r0 + (r1 - r0) * min(1, 2 * u) if u < .5 else r1 + (r2 - r1) * (2 * u - 1); dn = unit(A3((-.25, s * (.10 + 1.1 * u ** 2), -1.0 + .55 * u ** 2))); e = b + dn * (l0 * (.75 + .5 * u)) * k; F.tube([b + [1.2 * row, 0, 0], (b + e) / 2 + [1.2 * row - 1.5, 0, 0], e], (w * k * .8, w * k, w * k * .42), mix(col, '#c9d8ee', .12 * (j % 3) + .10 * row), 7, .26, T0, side=(1, 0, 0), seed=j, lump=.04)
# ------------------------------------------------------------------ God's office
def cloudfloor(F, seed=1, n=46, r0=170, r1=900, hole=None):
    """white cloud all round, flat enough to stand on in the middle (z 0). hole = (x, y, r): no puffs there"""
    F.add([(-9e3, -9e3, .8), (9e3, -9e3, .8), (9e3, 9e3, .8), (-9e3, 9e3, .8)], [(0, 1, 2), (0, 2, 3)], CLOUD, 'hair'); q = np.random.RandomState(seed)
    for i in range(n):
        a, r = q.uniform(0, 2 * math.pi), r0 + (r1 - r0) * q.uniform() ** 1.3; x, y = r * math.cos(a), r * math.sin(a)
        if hole and math.hypot(x - hole[0], y - hole[1]) < hole[2]: continue
        k = q.uniform(.7, 1.3) * (.5 + r / 700); puff(F, (x, y, 0), 62 * k, i)
def puff(F, p, r=40, seed=0, col=CLOUD):
    """one round cloud heap, p = middle of its foot"""
    q = np.random.RandomState(seed); p = A3(p)
    for j in range(5): a = 2 * math.pi * j / 5 + q.uniform(-.4, .4); F.blob(p + [r * .8 * math.cos(a), r * .8 * math.sin(a), r * .10], (r * q.uniform(.55, .8),) * 2 + (r * q.uniform(.4, .62),), col, 3, .03, seed=seed + j)
    F.blob(p + [0, 0, r * .25], (r * .85, r * .8, r * .75), col, 3, .03, seed=seed)
def goddesk(F, w=230, d=95, h=86):
    """giant white and gold desk, front +x, top z = h"""
    bx(F, (0, 0, h - 4), (d, w, 8), '#fffaf0', seed=1); bx(F, (d / 2 - 5, 0, (h - 8) / 2), (6, w - 16, h - 8), '#f3ead6', seed=2); [bx(F, (0, s * (w / 2 - 12), (h - 8) / 2), (d - 12, 14, h - 8), '#f3ead6', seed=3) for s in (1, -1)]
    F.tube([(d / 2 + 1, -w / 2, h - 4), (d / 2 + 1, w / 2, h - 4)], 2.4, GOLD, 9, lump=0, mat='horn'); [F.tube([(-d / 2, s * (w / 2 + 1), h - 4), (d / 2, s * (w / 2 + 1), h - 4)], 2.4, GOLD, 9, lump=0, mat='horn') for s in (1, -1)]
    for y in (-1, 0, 1): bx(F, (d / 2 - 1.4, y * w * .29, h * .46), (2, w * .24, h * .56), '#fffaf0', seed=4); star(F, Tr(d / 2 + .4, y * w * .29, h * .46), 7, GOLD)
def redbutton(F, p=(0, 0, 0), k=1.0, press=0, on=0):
    """the big red button in a gold and black box; top of the dome z = 15 k. press 0..1, on = it glows"""
    M = Tr(*p) @ Sc(k); bx(F, (0, 0, 3), (36, 36, 6), '#23242e', M, seed=1); [bx(F, (17.6 * a, 17.6 * b, 3.2), (3, 3, 7), GOLD, M, seed=2) for a in (1, -1) for b in (1, -1)]; F.tube([(0, 0, 6), (0, 0, 8.4)], (14.6, 14.2), GOLD, 26, M=M, lump=0, mat='horn', ends=False); z = 8 - 3 * press; F.blob((0, 0, z), (12.4, 12.4, 7.2), RED, 4, .0, M, mat='horn'); on and ring(F, (0, 0, 8.7), 13.3, .8, '#ff5a3a', 'z', M, n=26)
def armchair(F, k=1.0, col='#ffffff', trim=GOLD):
    """God's giant armchair, faces +x, seat top z 62 k, seat 80 wide"""
    M = Sc(k); F.blob((4, 0, 48), (46, 48, 15), col, 3, .02, M, seed=1); F.blob((-42, 0, 96), (15, 54, 62), col, 3, .02, M, seed=2); [F.tube([(-36, 54 * s, 58), (6, 55 * s, 66), (42, 55 * s, 62)], (15, 16, 15), col, 12, M=M, seed=3, lump=.03) for s in (1, -1)]; bx(F, (0, 0, 24), (84, 104, 32), '#f3ead6', M, seed=4); [F.blob((38 * a, 46 * b, 5), (6, 6, 6), trim, 2, .02, M, mat='horn') for a in (1, -1) for b in (1, -1)]
    F.tube([(-44, 40 * math.sin(a) * 1.35, 96 + 62 * math.cos(a)) for a in np.linspace(-1.9, 1.9, 15)], 2.6, trim, 8, M=M, lump=0, mat='horn'); [F.blob((-28, y, z), (2, 3, 3), trim, 2, .02, M, mat='horn') for y, z in ((-20, 110), (0, 118), (20, 110), (-10, 92), (10, 92))]
def tv(F, M, who=None, col='#ff7ab0', st=.4, back='#8fd0f4', bird=None, **face):
    """little old TV, 38 wide 34 high, screen +x, foot at z 0. who = a real head inside (head=(yaw, pitch, roll) and all of human_head's words), bird = dict for a pigeon head"""
    m = M; [bx(F, c, s, col, m, seed=1) for c, s in (((-12.4, 0, 17.2), (3, 37.6, 34)), ((0, 18, 17.25), (28, 3, 28.5)), ((0, -18, 17.25), (28, 3, 28.5)), ((0, 0, 1.5), (28, 38, 3)), ((0, 0, 33), (28, 38, 3)))]; bx(F, (-10.6, 0, 17.25), (1, 32.9, 28.4), back, m, seed=2); [F.tube([(-2, 0, 34), (-3, 9 * s, 48)], .5, '#3a3f4e', 5, M=m, lump=0) for s in (1, -1)]; [F.blob((-3, 9 * s, 48), (1.3, 1.3, 1.3), RED, 1, .02, m) for s in (1, -1)]
    bx(F, (14.2, 0, 1.6), (1.2, 38.3, 4.2), '#fffaf0', m, seed=3); [F.blob((15, y, 1.8), (.8, 1.2, 1.2), GOLD, 1, .02, m) for y in (12, 8)]
    if who: h = face.pop('head', (0, 0, 0)); hat = face.pop('hat', dress(who).get('hat', False)); H = m @ Tr(-2, 0, 15.6) @ Rz(h[0]) @ Ry(h[1]) @ Rx(h[2]) @ Sc(1.12 if not callable(hat) else .98); F.tube([(-2, 0, 3.2), (-2, 0, 5.4), (-2, 0, 8)], (11, 9.5, 5), claybody.WEAR[who]['top'], 10, M=m, lump=.03, sq=1.25, ends=False); human_head(F, H, who, st=st, hat=hat, **face); who == 'god' and beard(F, H, .5); return H
def phone(F, p, col=RED, k=1.0, yaw=0, off=0, jump=0, seed=0):
    """old dial phone, front +x, 24 wide. off = receiver is off, jump = cm it hops while it rings"""
    M = Tr(p[0], p[1], p[2] + jump) @ Rz(yaw) @ Rx(6 * math.sin(40 * jump) if jump else 0) @ Sc(k); F.tube([(0, 0, 0), (0, 0, 3), (-2.4, 0, 9), (-3, 0, 11)], (13, 12.6, 8.4, 6.4), col, 4, 1.15, M @ Rz(45), seed=seed, lump=0, side=(0, 1, 0), mat='horn', ends=False); bx(F, (-2.6, 0, 10.6), (8.5, 11, 1.6), col, M, seed=2, mat='horn'); bx(F, (0, 0, 1.2), (21, 23, 2.4), col, M, seed=3, mat='horn'); m = M @ Tr(5.2, 0, 6.6) @ Ry(52); F.blob((0, 0, .6), (5.8, 5.8, 1.0), '#ffffff', 3, 0, m, mat='horn'); [F.blob((3.7 * math.cos(a), 3.7 * math.sin(a), 1.9), (.85, .85, .3), '#23242e', 1, 0, m) for a in np.linspace(.6, 5.6, 9)]; [F.tube([(-3, 6.4 * s, 10), (-3, 7.0 * s, 13.4)], 1.2, col, 7, M=M, lump=0, mat='horn') for s in (1, -1)]
    if not off: receiver(F, M @ Tr(-3, 0, 16.2) @ Sc(1.12), col)
def receiver(F, M, col=RED):
    """lies along y, 26 long, ear and mouth cup look down (-z)"""
    F.tube([(0, -11, -1), (0, -6, 1.4), (0, 0, 2.0), (0, 6, 1.4), (0, 11, -1)], (2.0, 1.8, 1.9, 1.8, 2.0), col, 9, M=M, lump=.01, mat='horn', side=(1, 0, 0)); [F.tube([(0, 11 * s, .6), (0, 11.4 * s, -3.4)], (3.2, 4.2), col, 14, M=M, lump=0, mat='horn') for s in (1, -1)]
def cord(F, a, b, turns=16, r=1.6, col='#23242e'):
    """curly phone cord from a to b"""
    a, b = A3(a), A3(b); d = b - a; u = unit(np.cross(d, (0, 0, 1)) + [1e-6, 0, 0]); w = unit(np.cross(d, u)); n = turns * 8; F.tube([a + d * i / n - [0, 0, 9 * math.sin(math.pi * i / n)] + r * (u * math.cos(2 * math.pi * i / 8) + w * math.sin(2 * math.pi * i / 8)) for i in range(n + 1)], .45, col, 5, lump=0, mat='horn')
def suitcase(F, M, col='#c8643a'):
    """handle top at the origin of M, hangs down: 52 long (x), 16 thick (y), 36 high"""
    bx(F, (0, 0, -24), (52, 16, 34), col, M, seed=1); [bx(F, (17 * s, 0, -24), (5, 17, 35), '#7a3a20', M, seed=2) for s in (1, -1)]; F.tube([(-8, 0, -7), (-7, 0, -1), (7, 0, -1), (8, 0, -7)], 1.5, '#7a3a20', 8, M=M, lump=0); [F.blob((x, 8.4 * s, z), (4.4, .5, 4.4), c, 2, .02, M) for s in (1, -1) for x, z, c in ((-6, -20, '#ffd24a'), (5, -29, '#8fd0f4'), (7, -16, '#ff7ab0'))]
def briefcase(F, M, col='#4a3020'): bx(F, (0, 0, -15), (38, 9, 26), col, M, seed=1); F.tube([(-6, 0, -2), (-5, 0, 1), (5, 0, 1), (6, 0, -2)], 1.2, '#2a1c14', 7, M=M, lump=0); [bx(F, (9 * s, 0, -5), (4, 10, 4), GOLD, M, seed=2) for s in (1, -1)]
# ------------------------------------------------------------------ the world
def _on(la, lo): la, lo = math.radians(la), math.radians(lo); return A3((math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)))
LANDS = ((38, -20, .52, .40), (10, 25, .46, .56), (-30, 40, .30, .34), (52, 60, .5, .34), (-20, -48, .34, .5), (20, -95, .55, .5), (-35, 130, .4, .4), (30, 150, .6, .5), (-5, 95, .36, .46), (75, 0, .4, .4), (-70, 0, .5, .5))
def earth(F, p=(0, 0, 0), R=60, spin=0, soup=0, st=4, stuff=1, M=None):
    """small round world, middle at p. soup 0..1 = the sea turns to orange soup with noodles, carrots and peas. Little houses and trees stand on the land"""
    m = (np.eye(4) if M is None else M) @ Tr(*p) @ Rz(spin); F.blob((0, 0, 0), (R, R, R), mix(SEA, SOUP, min(1, soup)), st, .006, m, seed=2, mat='horn'); q = np.random.RandomState(5)
    for i, (la, lo, a, b) in enumerate(LANDS):
        n = _on(la, lo); u = unit(np.cross((0, 0, 1), n) + [1e-6, 0, 0]); w = np.cross(n, u); L_ = np.eye(4); L_[:3, 0], L_[:3, 1], L_[:3, 2], L_[:3, 3] = u, w, n, n * R * .93
        for dx, dy, k in ((0, 0, 1), (.35, .22, .7), (-.38, -.15, .75), (.1, -.42, .6)): F.blob((dx * a * R, dy * b * R, 0), (a * R * k * .72, b * R * k * .72, R * .105), ('#5cc04a', '#7ccf4a', '#4aae52')[i % 3], 3, .05, m @ L_, seed=i)
        if stuff:
            for j in range(5):
                x, y = q.uniform(-.4, .4) * a * R, q.uniform(-.4, .4) * b * R; h = R * .03; B = m @ L_ @ Tr(x, y, R * .10)
                if j % 2: F.tube([(0, 0, 0), (0, 0, h)], h * .22, '#7a4a2a', 5, M=B, lump=0); F.tube([(0, 0, h * .8), (0, 0, h * 2.8)], (h * .9, h * .08), '#2f8f3f', 7, M=B, seed=j)
                else: bx(F, (0, 0, h * .7), (h * 1.5, h * 1.5, h * 1.4), ('#ffffff', '#ffd24a', '#ff9cc4')[(i + j) % 3], B, seed=j); F.tube([(0, 0, h * 1.4), (0, 0, h * 2.5)], (h * 1.35, h * .1), '#e0342e', 4, M=B, lump=0)
    if soup > .3:
        for i in range(90):
            n = _on(q.uniform(-60, 75), q.uniform(0, 360)); u = unit(np.cross(n, (.3, .2, 1))); w = np.cross(n, u); k = min(1, (soup - .3) / .5)
            if i % 4: F.tube([n * R * 1.005 + (u * (s_ * .15) + w * .04 * math.sin(5 * s_ + i)) * R * k for s_ in np.linspace(-1, 1, 15)], R * .019, '#ffe08a', 6, M=m, lump=.02)
            else: F.blob(n * R * 1.01, (R * .036 * k,) * 3, ('#ff5a1e', '#5cc04a')[i % 2], 2, .05, m)
def moon(F, p, R=60, face=0, col='#f2ecd8'):
    """moon with craters, looks to +x"""
    m = Tr(*p); F.blob((0, 0, 0), (R, R, R), col, 4, .01, m, seed=3); [F.blob(_on(la, lo) * R * .985, (R * k,) * 3, mix(col, '#8a8474', .35), 3, .03, m @ np.eye(4), seed=i) for i, (la, lo, k) in enumerate(((35, 20, .10), (-10, -35, .14), (12, 42, .08), (-38, 12, .11), (50, -30, .07), (5, 5, .06)))]
def cow(F, M=None, t=0, chew=1, lid=.35, turn=0, nod=0, legs=0, col='#ffffff', spot='#23242e', st=1):
    """white cow with black spots, 150 long, faces +x, hooves at z 0. head turn / nod in deg; legs = swing of the legs (deg), floating: slow sine"""
    M = np.eye(4) if M is None else M; F.tube([(-52, 0, 92), (-30, 0, 90), (10, 0, 88), (40, 0, 92), (54, 0, 96)], (17, 28, 30, 25, 15), col, 16, 1.0, M, seed=2, lump=.03)
    for i, (x, y, z, a, b, c) in enumerate(((-24, 21, 98, 17, 9, 14), (18, 24, 92, 12, 9, 15), (-8, -22, 100, 18, 9, 13), (28, -17, 104, 12, 9, 10), (-44, -8, 106, 13, 13, 7), (4, 4, 115, 15, 14, 5))): F.blob((x, y, z), (a, b, c), spot, 3, .06, M, seed=i)
    for i, (x, y) in enumerate(((36, 13), (36, -13), (-38, 14), (-38, -14))): m = M @ Tr(x, y, 74) @ Ry(legs * math.sin(2.2 * t + 1.6 * i)); F.tube([(0, 0, 6), (1, 0, -28), (0, 0, -64)], (9.5, 6.4, 5.4), col, 9, M=m, seed=i); F.tube([(0, 0, -64), (1, 0, -73)], (6.2, 6.8), '#3a2f2a', 9, M=m, lump=.02)
    F.blob((-24, 0, 62), (13, 12, 10), '#ffb0b8', 3, .03, M); [F.tube([(-24 + 5 * a, 5 * b, 55), (-24 + 5 * a, 5 * b, 48)], 1.9, '#ff9aa6', 7, M=M) for a in (1, -1) for b in (1, -1)]; F.tube([(-60, 0, 100), (-72, 4 * math.sin(3 * t), 84), (-70, 9 * math.sin(3 * t), 54)], (3.4, 2, 1.6), col, 7, M=M); F.blob((-70, 9 * math.sin(3 * t), 48), (4.5, 4.5, 8), spot, 2, .1, M)
    H = M @ Tr(64, 0, 116) @ Rz(turn) @ Ry(nod); F.tube([ap(M, (44, 0, 98)), ap(M, (56, 0, 108)), ap(H, (0, 0, 0))], (18, 15.5, 14), col, 12, seed=3); F.tube([(-4, 0, 4), (8, 0, 2), (22, 0, -7), (32, 0, -13)], (14.5, 14.5, 11.5, 11), col, 14, 1.0, H, seed=4, lump=.02); F.blob((6, 0, 12), (12, 9, 7), spot, 2, .05, H, seed=5); c = 1.6 * math.sin(7 * t) * chew; F.blob((33, 0, -14), (9.5, 11.5, 8.5), '#ffb0b8', 3, .02, H); F.tube([(18, c, -18), (27, c * 1.6, -23 - abs(c)), (35, c * 1.8, -22 - abs(c))], (6, 6.6, 5), '#ffb0b8', 10, M=H, seed=6)
    for s in (1, -1): F.blob((41.4, 4.6 * s, -11), (1.6, 2, 1.7), '#8a4a52', 2, .02, H); F.eyeball((13, 11.6 * s, 5), 5.0, (.55, .9 * s, -.05), '#5a3a22', H); F.blob((12.6, 11.2 * s, 5 + 3.4 * (1 - lid) + .4), (5.9, 5.6, 5.4 * (.35 + .65 * lid)), col, 3, .01, H); F.tube([(-3, 12 * s, 9), (-6, 22 * s, 10), (-6, 32 * s, 4)], (3, 6.4, 2), spot if s > 0 else col, 8, .45, H, side=(1, 0, 0)); F.tube([(0, 8 * s, 16), (0, 13 * s, 23), (2, 12 * s, 30)], (3.2, 2.4, .7), '#efe2c0', 8, M=H, lump=0, mat='horn')
    return H
def stopsign(F, M, k=1.0):
    """red eight-corner plate with a white edge and NO letters, middle at the origin of M, faces +x, pole down to z -190"""
    for r, x, c in ((33, 0, '#ffffff'), (29.5, .7, '#e0242a')): V = [(x + d, r * math.cos(a), r * math.sin(a)) for d in (-.6, .6) for a in np.radians(22.5 + 45 * np.arange(8))]; F.add(A3(V) * k, [(8, 8 + i, 9 + i) for i in range(1, 7)] + [(0, i + 1, i) for i in range(1, 7)] + [t for i in range(8) for t in ((i, (i + 1) % 8, 8 + (i + 1) % 8), (i, 8 + (i + 1) % 8, 8 + i))], c, 'clay', M)
    F.tube([(-2.4 * k, 0, 26 * k), (-2.4 * k, 0, -190 * k)], 2.0 * k, '#b8bec8', 8, M=M, lump=0, mat='horn')
def feather(F, p, a=(0, 0, 0), k=1.0, col='#ffffff'): M = Tr(*p) @ Rz(a[0]) @ Ry(a[1]) @ Rx(a[2]) @ Sc(k); F.tube([(-7, 0, 0), (0, 0, .8), (7, 0, 0)], (1.0, 2.4, .4), col, 7, .16, M, side=(0, 0, 1), lump=.04); F.tube([(-10, 0, 0), (6, 0, .2)], .25, '#d9dce6', 5, M=M, lump=0)
def busstop(F):
    """glass bus shelter, open side +x, 260 wide, bench inside, blank round sign on a pole at y 160"""
    [F.tube([(x, y, 0), (x, y, 232)], 3, '#3a4250', 8, lump=0, mat='horn') for x in (-45, 45) for y in (-126, 126)]; bx(F, (0, 0, 236), (120, 280, 8), '#2f63e0', seed=1); bx(F, (-46, 0, 128), (1.5, 246, 170), '#bcdcee', seed=2, mat='horn'); bx(F, (-22, 0, 46), (34, 190, 5), '#c98a4a', seed=3); [bx(F, (-22, 80 * s, 22), (28, 6, 44), '#3a4250', seed=4) for s in (1, -1)]; F.tube([(20, 165, 0), (20, 165, 250)], 2.6, '#8a909c', 8, lump=0, mat='horn'); F.blob((20, 165, 262), (1.6, 19, 19), '#ffd24a', 4, 0, mat='horn')
