"""PIGEON style cast: the hero pigeon (same in every video) and blocky low-poly humans.
  pigeon(C, x, y, s, head=deg, gaze=(x,y), lid=0..1, step=0..1, bob=px, flap=deg, flip=False)   feet at (x, y)
  human(C, x, y, s, look=LOOKS[i], pose={...}, flip=False)                                       feet at (x, y)
pose keys (degrees): lean, head, armF, elbF, armB, elbB, legF, kneeF, legB, kneeB; mouth 0..1, brow -1..1, gaze (x,y), lid 0..1"""
import math, numpy as np
from lp2d import mesh, T, R, S, chain, mix, rgb
_c = {}
def M(key, *a, **k):
    if key not in _c: _c[key] = mesh(*a, **k)
    return _c[key]
FLIP = S(-1, 1)

# ------------------------------------------------------------------ PIGEON (local units: 100 = body length)
def _neck(x, y):
    t = (y + 92) / 42                                         # green top, violet bottom, like the real bird
    return mix('#1fb08a', '#8a4fd0', min(1, max(0, t + .25 * math.sin(x * .55))))
def _body(x, y): return mix('#8d99b8', '#c3cbe0', min(1, max(0, (y + 58) / 45)))
def pigeon(C, x, y, s=1.0, head=0, gaze=(1, 0), lid=.32, step=0, bob=0, flap=0, tail=0, flip=False, beak=0, puff=1.0, rot=0):
    B = chain(T(x, y), FLIP if flip else np.eye(3), S(s)); U = chain(B, T(0, -26 + bob), R(rot))
    for k, (lx, ph) in enumerate(((-3, 0), (11, .5))):          # legs: back one first
        a = 26 * math.sin(2 * math.pi * (step + ph)) if step else 0
        L = chain(B, T(lx, -26 + bob), R(a)); d = .72 if k == 0 else 1
        C.draw(M('pleg', [(-2.2, -6), (3, -6), (2, 25), (-1.4, 25)], '#e8697a', puff=2), L, tint=(d,) * 3)
        F = chain(L, T(0, 24), R(-a))
        for q, pts in enumerate(([(-2, -2), (3, -2), (17, 1.4), (16, 3), (-2, 3)], [(-1, -2), (2, -1), (9, 4), (7, 5.4), (-2, 2)], [(1, -2), (-9, 2), (-9, 3.4), (1, 3)])):
            C.draw(M('ptoe%d' % q, pts, '#f07a88', puff=1.5, rings=1), F, tint=(d,) * 3)
    C.draw(M('ptail', [(-34, -24), (-30, -10), (-74, 7), (-83, 3), (-80, -6)], lambda a, b: '#3c4460' if a < -66 else '#7a86a8', puff=5, seed=4), chain(U, T(-30, -18), R(tail), T(30, 18)))
    P = chain(U, T(0, -10), S(1, puff), T(0, 10))
    C.draw(M('pbody', [(-46, -20), (-36, -34), (-12, -45), (12, -56), (32, -54), (43, -38), (44, -18), (34, 0), (14, 11), (-10, 11), (-34, 2)], _body, puff=26, rings=3, seed=7, jit=.045), P)
    Hh = chain(U, T(24, -48), R(head * .35)); HH = chain(Hh, T(5, -40), R(head * .65), T(-5, 40))
    C.draw(M('pneck', [(-20, 8), (-14, -14), (-9, -34), (-6, -46), (14, -46), (16, -30), (20, -12), (21, 6), (8, 17), (-10, 17)], lambda a, b: _neck(a, b - 58), puff=17, rings=3, seed=3, jit=.09), Hh)
    # the messy feathers on his head: his mark, in every video
    for q, (a, l) in enumerate(((-50, 13), (-22, 17), (6, 12))):
        C.draw(M('ptuft%d' % q, [(-3.6, 5), (3.6, 5), (4.2, -l * .6), (1.5, -l), (-2.6, -l * .6)], '#b9c4e6', puff=2, rings=1), chain(HH, T(1, -67), R(a)))
    C.draw(M('pbeakb', [(17, -53), (30, -47.5), (17, -47)], '#4a4350', puff=2, rings=1), chain(HH, T(17, -50), R(beak * 22), T(-17, 50)))
    C.draw(M('phead', [(-13, -44), (-15, -56), (-9, -67), (3, -71), (14, -67), (20, -58), (20, -49), (12, -42), (0, -39)], lambda a, b: mix('#7683aa', '#93a0c4', (b + 71) / 32), puff=13, rings=2, seed=9), HH)
    C.draw(M('pbeak', [(18, -58), (27, -55.5), (35, -47.5), (32.5, -46.5), (18, -50)], '#5d5563', puff=3, rings=1), HH)
    C.draw(M('pcere', [(16, -61), (24, -60), (27, -55.5), (18, -54.5)], '#f4efe6', puff=3, rings=1), HH)
    E = chain(HH, T(6.5, -57)); oc = [(8.2 * math.cos(i * math.pi / 5), 8.2 * math.sin(i * math.pi / 5)) for i in range(10)]
    C.draw(M('pring', oc, '#e9e4ee', puff=2, rings=1, emit=.25), E)
    C.draw(M('piris', [(a * .82, b * .82) for a, b in oc], '#ff8a1f', puff=2, rings=1, emit=.6), E)
    g = np.array(gaze, float); g = g / max(1, np.hypot(*g)) * 2.4
    C.draw(M('ppup', [(a * .42, b * .42) for a, b in oc], '#120d18', puff=0, rings=1, emit=1), chain(E, T(*g)))
    C.draw(M('pspk', [(-1.3, -1.3), (1.3, -1.3), (1.3, 1.3), (-1.3, 1.3)], '#ffffff', puff=0, rings=1, emit=1), chain(E, T(g[0] + 1.6, g[1] - 1.9)))
    if lid > .02:                                               # half-closed, unimpressed
        h = -8.8 + 17.6 * lid; top = [p for p in [(8.8 * math.cos(math.radians(a)), 8.8 * math.sin(math.radians(a))) for a in range(180, 361, 20)] if p[1] < h - .3]
        if h > 0: top = [(-8.8, 0)] + top + [(8.8, 0), (8.2, h), (-8.2, h)]
        else:
            w = math.sqrt(max(0, 8.8 ** 2 - h * h)); top = [(-w, h)] + top + [(w, h)]
        if len(top) > 2: C.draw(mesh(top, '#69759c', puff=2, rings=1), E)
    Wg = chain(P, T(18, -36), R(-flap), T(-18, 36))
    def wing(a, b):
        u = -a * .92 + b * .4
        return '#39415c' if (12 < u < 19 or 28 < u < 35) else ('#4d5675' if u > 47 else mix('#a9b4d0', '#8b97b9', (u + 20) / 60))
    C.draw(M('pwing', [(24, -40), (28, -26), (18, -12), (-6, -4), (-34, -4), (-66, 1), (-52, -14), (-34, -28), (-8, -41), (10, -45)], wing, puff=11, rings=3, seed=5, jit=.05), Wg)

# ------------------------------------------------------------------ HUMANS (local units: 100 = height)
LOOKS = [
 dict(skin='#e8b48c', top='#e2563f', leg='#35507e', shoe='#f2efe6', hair='#3a2620', style='short'),
 dict(skin='#8a5a3c', top='#f2b632', leg='#4a3a63', shoe='#e8e4da', hair='#1d1618', style='afro', wide=.95),
 dict(skin='#f0c7a4', top='#2fa58c', leg='#79583f', shoe='#3b2b2b', hair='#d9853b', style='long', wide=.9),
 dict(skin='#d79a72', top='#6b7fd6', leg='#2d3148', shoe='#c33d4a', hair='#cfd0d6', style='bald', wide=1.22, beard=1),
 dict(skin='#c98a62', top='#d65a94', leg='#2f6d74', shoe='#f3d9a6', hair='#241a2c', style='bun', wide=.92),
 dict(skin='#edbd98', top='#8bb04a', leg='#5b4638', shoe='#2c2c38', hair='#5a3a26', style='cap', cap='#c93f3f'),
]
HAIR = {
 'short': [(-13, -6), (-14, -20), (-8, -30), (5, -31), (13, -26), (12, -21), (2, -22), (-2, -15), (-6, -13), (-7, -6)],
 'afro': [(-15, -5), (-22, -16), (-20, -30), (-8, -39), (8, -38), (17, -29), (14, -20), (4, -22), (-1, -14), (-6, -11), (-7, -4)],
 'long': [(-13, 14), (-17, -4), (-15, -22), (-7, -31), (6, -31), (13, -25), (11, -20), (2, -21), (-2, -12), (-4, 2), (-4, 13)],
 'bun': [(-12, -5), (-14, -18), (-22, -23), (-21, -33), (-11, -34), (-7, -30), (5, -31), (13, -25), (11, -21), (1, -21), (-3, -13), (-7, -6)],
}
def human(C, x, y, s=3.3, look=None, pose=None, flip=False, coat=None):
    k = look or LOOKS[0]; p = dict(lean=0, head=0, armF=6, elbF=-10, armB=-4, elbB=-8, legF=2, kneeF=0, legB=-3, kneeB=0, mouth=0, brow=0, gaze=(1, 0), lid=0, bob=0)
    p.update(pose or {}); w = k.get('wide', 1.0); i = str(sorted((a, str(b)) for a, b in k.items()))
    B = chain(T(x, y), FLIP if flip else np.eye(3), S(s), T(0, -45 + p['bob'])); U = chain(B, R(p['lean']), S(w, 1)); Uo = chain(B, R(p['lean']))
    def leg(a, kn, dx, d):
        A = chain(B, T(dx * w, -2), R(-a))
        C.draw(M(i + 'th', [(-6.4, -3), (6.4, -3), (5.6, 23), (-5, 23)], k['leg'], puff=5), A, tint=(d,) * 3)
        Q = chain(A, T(0, 21), R(kn))
        C.draw(M(i + 'sh', [(-5.2, -2), (5.6, -2), (5, 20), (-4.8, 20)], k['leg'], puff=5, seed=2), Q, tint=(d,) * 3)
        C.draw(M(i + 'ft', [(-6, 18), (5, 18), (12, 22), (12.6, 26), (-6, 26)], k['shoe'], puff=4, seed=3), Q, tint=(d,) * 3)
    def arm(a, el, dx, d):
        A = chain(Uo, T(dx * w, -31), R(-a))
        Q = chain(A, T(0, 15), R(el))
        C.draw(M(i + 'fo', [(-3.8, -2), (3.8, -2), (3.2, 13), (-3.2, 13)], k['skin'], puff=3.5), Q, tint=(d,) * 3)
        C.draw(M(i + 'ha', [(-3.8, 12), (3.6, 12), (4.4, 17), (2, 21), (-3, 20)], k['skin'], puff=3.5, seed=2), Q, tint=(d,) * 3)
        C.draw(M(i + 'up', [(-4.6, -4), (3.6, -5), (5.4, 1), (4.8, 17), (-4.6, 17), (-5.8, 1)], k['top'], puff=4.5), A, tint=(d,) * 3)
        return Q
    arm(p['armB'], p['elbB'], 2, .62); leg(p['legB'], p['kneeB'], -2, .68); leg(p['legF'], p['kneeF'], 2, 1)
    C.draw(M(i + 'nk', [(-4, -38), (4, -38), (4.5, -30), (-4.5, -30)], k['skin'], puff=3), Uo, tint=(.8,) * 3)
    C.draw(M(i + 'to', [(-9.5, 2), (9.5, 2), (11.5, -14), (10, -30), (4.5, -36), (-6, -36), (-11, -28), (-10.4, -12)], k['top'], puff=9, seed=4), U)
    H = chain(Uo, T(0, -35), R(p['head']))
    C.draw(M(i + 'he', [(-5, 1), (5, 1), (10, -2), (12.4, -7), (12.4, -10), (16.4, -11.4), (12.6, -17), (12, -24), (5, -28.5), (-6, -28), (-12, -21), (-11, -7)], k['skin'], puff=9, seed=5, jit=.035), H)
    C.draw(M(i + 'ea', [(-5.6, -16.5), (-1.6, -17), (-1.6, -11.5), (-4.4, -10.5)], k['skin'], puff=2, rings=1), H, tint=(.86,) * 3)
    if k.get('beard'): C.draw(M(i + 'be', [(-6, -10), (0, -8.5), (12, -7.6), (12, -3), (7, 5), (-2, 3)], k['hair'], puff=4, seed=6), H)
    if k['style'] in HAIR: C.draw(M(i + 'hr', HAIR[k['style']], k['hair'], puff=8, seed=6, jit=.09), H)
    if k['style'] == 'cap':
        C.draw(M(i + 'h2', [(-12.6, -6), (-13.5, -20), (-3, -20), (-4, -13), (-7, -6)], k['hair'], puff=4), H)
        C.draw(M(i + 'cp', [(-14, -19), (-12, -29), (-3, -34), (8, -31), (13, -23), (24, -20.5), (23, -18), (12, -19)], k['cap'], puff=7, seed=6), H)
    # eye: big and simple, reads on a phone
    e = chain(H, T(7.2, -14.6)); g = p['gaze']; op = 1 - p['lid']
    if op > .1:
        C.draw(M('hew', [(-3.2, -3.9), (3.0, -3.9), (3.6, 0), (3.0, 3.9), (-3.2, 3.9), (-3.8, 0)], '#fffaf0', puff=1, rings=1, emit=.4), chain(e, S(1, op)))
        C.draw(M('hep', [(-1.7, -2.1), (1.7, -2.1), (1.7, 2.1), (-1.7, 2.1)], '#17121e', puff=0, rings=1, emit=1), chain(e, T(1.5 * g[0], 1.6 * g[1] * op), S(1, op)))
    if p['lid'] > .8: C.draw(M('hsl', [(-3.4, -1), (0, .6), (3.4, -1), (3.2, .3), (0, 2), (-3.2, .3)], '#2a1c22', puff=.4, rings=1), e)
    C.draw(M(i + 'br', [(-4, -1), (4, -1.4), (4, .6), (-4, .9)], k['hair'] if k['style'] != 'bald' else '#8d8d96', puff=1, rings=1), chain(H, T(7.4, -20.6 - 1.6 * p['brow']), R(-12 * p['brow'])))
    m = p['mouth']; C.draw(M('hmo', [(-3, -1), (3, -1), (2.6, 1), (-2.4, 1)], '#5b1f2b', puff=0, rings=1, emit=.35), chain(H, T(9.0, -5.6 + m), S(1, .55 + 2.6 * m)))
    return dict(hand=lambda: chain(arm(p['armF'], p['elbF'], -1, 1), T(0, 17)), head=H, body=Uo)

# ------------------------------------------------------------------ EXTRAS
def dog(C, x, y, s=3.3, t=0, look=('#d98b45', '#fff0dc'), flip=False):
    """Tiny bossy dog, feet at (x, y). Returns the collar point (world x, y)."""
    B = chain(T(x, y), FLIP if flip else np.eye(3), S(s)); a, b = look
    for lx, ph, d in ((-6, 0, .7), (6, .5, .7), (-9, .5, 1), (4, 0, 1)):
        C.draw(M('dleg' + a, [(-1.7, -1), (1.7, -1), (1.4, 8), (3, 9.6), (-1.4, 9.6)], a, puff=1.6), chain(B, T(lx, -9.6), R(24 * math.sin(2 * math.pi * (t + ph)))), tint=(d,) * 3)
    C.draw(M('dtail' + a, [(-1.8, 1), (1.8, 1), (2.6, -7), (.4, -13), (-1.6, -7)], a, puff=1.6), chain(B, T(-11, -15), R(-24)))
    C.draw(M('dbody' + a, [(-12, -9), (-13, -16), (-7, -19), (6, -19), (11, -16), (10, -9), (3, -7)], lambda p, q: b if q > -10.5 else a, puff=6, seed=3), B)
    H = chain(B, T(9, -17), R(-14))
    C.draw(M('dhead' + a, [(-6, 1), (-7, -8), (-2, -12), (5, -11), (7, -6), (13, -4), (13, 0), (5, 3)], lambda p, q: b if p > 6 else a, puff=5, seed=4), H)
    C.draw(M('dear' + a, [(-6, -8), (-9, -19), (-4, -18), (0, -11)], a, puff=2), H); C.draw(M('dear2' + a, [(-1, -10), (1, -19), (4, -16), (4, -10)], a, puff=2), H, tint=(.8,) * 3)
    C.draw(M('dnose', [(11.4, -5), (14, -4.6), (13.8, -2.2), (11.6, -2.4)], '#1c1520', puff=1, rings=1), H)
    C.draw(M('deye', [(-1.3, -1.6), (1.3, -1.6), (1.3, 1.6), (-1.3, 1.6)], '#17121e', puff=.3, rings=1), H @ T(3.4, -6))
    C.draw(M('dcol', [(-5, 0), (5, 1), (5, 3.4), (-5, 2.4)], '#e5383f', puff=1, rings=1), H)
    return (H @ np.array([-3, 1, 1.0]))[:2]
def coatman(C, x, y, s=3.75, sway=0, lump=0, nod=0):
    """The tall one. Birds in a coat: pink feet, orange eyes."""
    B = chain(T(x, y), S(s)); n = 'cm'
    for dx in (-8, 6):
        C.draw(M(n + 'l', [(-1.3, -8), (1.3, -8), (1.1, 1), (-1.1, 1)], '#e8697a', puff=1), B @ T(dx, -2)); C.draw(M(n + 'f', [(-3, 0), (1, -1.2), (8, 1), (8, 2.6), (-4, 2.4)], '#f07a88', puff=1), B @ T(dx, -2))
    B = B @ R(sway); c = '#3f5a63'
    C.draw(M(n + 'c', [(-15, -4), (-19, -28), (-14, -46), (-18, -62), (-13, -88), (-5, -98), (6, -98), (13, -90), (16, -72), (13, -56), (20, -38), (17, -20), (19, -4), (6, -6), (0, -3), (-7, -6)], c, puff=17, rings=3, seed=12, jit=.08), B)
    for i, (a, b, q) in enumerate(((9, -34, .8), (-4, -20, .7))): C.draw(M(n + 'b', [(-9, 0), (-5, -7), (4, -8), (9, -1), (5, 7), (-5, 7)], c, puff=9, seed=5), B @ T(a, b) @ S(q * (.8 + .3 * lump)))
    for k in range(4): C.draw(M(n + 'u', [(1.7 * math.cos(j * math.pi / 3), 1.7 * math.sin(j * math.pi / 3)) for j in range(6)], '#e8c25a', puff=1, rings=1), B @ T(5, -80 + 19 * k))
    A = B @ T(-9, -84) @ R(7); C.draw(M(n + 's', [(-6, -4), (5, -5), (6, 8), (5, 44), (-6, 44), (-8, 6)], '#4b6972', puff=5, seed=8), A); C.draw(M(n + 'g', [(-7, 40), (6, 40), (6, 47), (-7, 47)], '#2d434b', puff=6), A)
    H = B @ T(0, -98) @ R(nod) @ T(0, 98)
    C.draw(M(n + 'a', [(-8, -96), (9, -96), (12, -106), (9, -114), (-8, -114), (-11, -104)], '#2a2138', puff=6, seed=2), H)
    for dx in (0, 7):
        C.draw(M(n + 'e', [(2.6 * math.cos(k * math.pi / 4), 2.6 * math.sin(k * math.pi / 4)) for k in range(8)], '#ff8a1f', puff=.6, rings=1), H @ T(dx, -103)); C.draw(M(n + 'p', [(-1, -1), (1, -1), (1, 1), (-1, 1)], '#120d18', puff=.2, rings=1), H @ T(dx + .5, -103))
    C.draw(M(n + 'k', [(-14, -90), (-15, -104), (-7, -108), (-2, -95), (6, -94), (13, -103), (15, -90), (2, -86)], '#56757d', puff=6, seed=3), B)
    C.draw(M(n + 'h', [(-20, -111), (-12, -114), (-11, -127), (-4, -131), (2, -128), (9, -131), (13, -125), (13, -114), (23, -111), (12, -108), (-12, -108)], '#6a4f78', puff=8, seed=4), H)
