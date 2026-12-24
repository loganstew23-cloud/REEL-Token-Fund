"""Shots 19-22: head turns, cousins, the empty coat, feathers, the bird leg in the trousers."""
import math, numpy as np, world as W, cast as CA, folk as FK
from world import *
CA.pigeon(type('X', (), {'draw': lambda s, *a, **k: None})(), 0, 0, 1)                            # fills the part cache
BODY = ('pleg', 'ptoe0', 'ptoe1', 'ptoe2', 'ptail', 'pbody', 'pneck', 'pwing')
class PFig(W.Fig):
    """pigeon Fig. turn 1..-1 = head turned to the other side; only='head' = just head and neck; far = second wing (degrees)"""
    def __init__(s, key, cast, turn=1, only=None, far=None, **p):
        super().__init__(key, cast); s.only, s.far = only, far; h = p.get('head', 0); U = chain(T(0, -26 + p.get('bob', 0)), Rot(p.get('rot', 0))); s.U = U
        s.HH = chain(U, T(24, -48), Rot(h * .35), T(5, -40), Rot(h * .65), T(-5, 40)); k = turn if abs(turn) > .55 else (.55 if turn >= 0 else -.55); s.eye = 0
        s.fix = chain(s.HH, T(2, 0), S(k, 1), T(-2, 0), np.linalg.inv(s.HH)); s.bm = {id(CA._c[n]): n for n in BODY}
    def draw(s, m, mat=None, tint=None, **k):
        n = s.bm.get(id(m))
        if s.only and n and n != 'pneck': return
        if n == 'ptail' and s.far is not None: super().draw(CA._c['pwing'], chain(s.U, T(26, -46), Rot(-s.far), T(-18, 36)), (.72,) * 3)
        if n is None and hasattr(s, 'fix') and not getattr(s, 'plain', 0): mat = s.fix @ mat
        if getattr(s, 'eye', 0) == 1: s.eye = 2; s.push += 2.5; super().draw(m, mat, tint, **k); s.push -= 2.5; return      # the lid comes right after the glint; without this lift it sinks behind the iris
        super().draw(m, mat, tint, **k)
        if m is CA._c['pspk']: s.eye = 1
def fowl(x, y, z, s=.42, yaw=0, key='pigeon', cast=(1, 1, 1), over=None, tilt=0, turn=1, only=None, far=None, lid=.32, flip=False, **p):
    """like world.bird, plus turn / only / far. The lid is always drawn, so depths stay put."""
    F = PFig(key, cast, turn, only, far, **p); CA.pigeon(F, 0, 0, 1, lid=max(.04, min(1, lid)), **p); F.head = F.fix @ F.HH; F.plain = 1; F.cast = np.ones(3)
    if over: over(F)
    if flip: F.t = [a * np.array([-1, 1, 1]) for a in F.t]
    return F.build(key, (x, y, z), s, yaw, tilt=tilt)
KC = (1.15, .85, .7)
COUS = [((.62, .62, .7), .45), ((1.2, 1.2, 1.2), .40), ((.95, .8, .72), .43), ((.8, .95, 1.1), .38), ((1.1, 1.0, .8), .44), ((.72, .6, .56), .40), ((1.15, 1.02, 1.08), .37), ((.7, .85, .8), .45), ((1.05, .78, .8), .41), ((.85, .85, .9), .39)]
def cous(n, x, y, z, key='', **k): c, s = COUS[n]; return fowl(x, y, z, k.pop('s', s), key=f'cz{n}{key}', cast=c, **k)
def kevin(x, y, z, hat=(0, 0, 0), key='kevin', hatoff=False, **k): return fowl(x, y, z, k.pop('s', .42), key=key, cast=KC, over=None if hatoff else (lambda F: W.hatted(F, *hat)), **k)
def hat(x, y, z, r=0, k=.42, key='hat'):
    F = W.Fig(key); F.head = T(0, 60); W.hatted(F, -3, 3); F.build(key, (x, y, z), k, tilt=r)
# ---- the coat (units: 100 = height of the tall man)
TALL = WHO['tall']; A, B2, ZIP = TALL['top'], TALL['top2'], TALL['tech']; LIN = '#ff9a3c'
def ccol(n, dk=0): c = mix(A, B2, min(1, max(0, (7.2 * n - 5.5) / 40))); return lambda x, y: mix(mix(mix(c, '#ffffff', .22), mix(c, '#1c1440', .36), min(1, max(0, y / 8.5))), '#1c1440', dk)
def roll(n, w, tag='', dk=0): return M(f'q6r{n}{w}{tag}', [(0, .6), (w * .5, -.7), (w, 0), (w + .5, 4), (w, 8.6), (w * .5, 9.6), (0, 8.8), (-.8, 4)], ccol(n, dk), puff=5, rings=3, seed=n + 2)
def coat_back(x, y, z, h=1.8, w=1.0, sway=0, key='cback', yaw=0):
    """the inside of the open coat: dark quilted lining, hangs behind the birds"""
    F = W.Fig(key)
    for n in range(8, -1, -1):
        hw = (14 + 1.15 * n - (3 if n == 0 else 0)) * w; F.draw(M(f'q6b{n}', [(-1, .4), (0, -.5), (1, .4), (1.03, 4), (1, 9), (0, 9.8), (-1, 9), (-1.03, 4)], lambda a, b, n=n: mix('#ffb648', '#e0701c', min(1, max(0, b / 9))), puff=.08, rings=1, seed=n), chain(T(sway * n * .12, -79.5 + 7.2 * n), S(hw, 1)))
    F.build(key, (x, y, z), h, yaw)
def coat_front(x, y, z, h=1.8, open=1.0, w=1.0, sway=0, arms=(24, 24), bend=(10, 10), sleeves=True, key='cfront', yaw=0, droop=(0, 0)):
    """two quilted halves with the orange zip, hanging from the shoulders; open 0 closed .. 1 wide. Returns the cuff matrices (left, right)."""
    F = W.Fig(key); cu = []
    for q, sd in enumerate((-1, 1)):
        for n in range(8, -1, -1):
            hw = (14.5 + 1.2 * n - (2.6 if n == 0 else 0)) * w; k = (1 - .66 * open) * hw / 10; m = chain(T(sd * (hw + 1.2 * open * n * .35) + sway * n * .12, -80 + 7.2 * n + droop[q]), S(-sd * k, 1))
            F.draw(roll(n, 10), m); F.draw(M('q6z', [(9.1, -.2), (10.5, -.2), (10.5, 8.6), (9.1, 8.6)], ZIP, puff=.25, rings=1), chain(T(sd * (hw + .42 * open * n) + sway * n * .12, -80 + 7.2 * n + droop[q]), S(-sd * k, 1), T(10 * (1 - 1 / max(.35, k)), 0), S(1 / max(.35, k), 1)), decal=True)
        if sleeves:
            Am = chain(T(sd * 13 * w, -76 + droop[q]), Rot(-sd * arms[q]))
            for n in range(5): Am2 = chain(Am, T(0, 6.4 * n) if n < 3 else chain(T(0, 19.2), Rot(-sd * bend[q]), T(0, 6.4 * (n - 3)))); F.draw(M(f'q6s{n}', [(-5.4, 0), (0, -1), (5.4, 0), (6, 3.6), (5.3, 7.6), (0, 8.2), (-5.3, 7.6), (-6, 3.6)], ccol(n * .8), puff=4, rings=3, seed=n), Am2)
            Cm = chain(Am2, T(0, 9)); F.draw(M('q6cu', [(-4.8, -2), (4.8, -2), (4.6, 2), (-4.6, 2)], mix(A, '#1d1830', .3), puff=2), Cm); cu.append(Cm)
    F.build(key, (x, y, z), h, yaw); return cu
def pt(m, x, y, h, a=0, b=0, z=0): p = m @ np.array([a, b, 1.0]); return x + p[0] * h / 100, z - p[1] * h / 100
# ---- loose things
FC = ['#c3cbe0', '#8b97b9', '#e9e4ee', '#a78b78', '#4d5675', '#d8c2b0']
def feather(F, n, m): c = FC[n % 6]; F.draw(M('q6fe%d' % (n % 6), [(-9, .3), (-5, -1.2), (0, -2.6), (6, -2.2), (9.5, 0), (6, 1.9), (0, 2.4), (-5, .9)], lambda a, b: mix(c, '#2b2140', .28 if b > 0 else 0), puff=.5, rings=1, seed=n % 6), m)
def feathers(t, n=26, c=(0, 3.3), r=(1.3, 1.9), v=.34, seed=5, key='fe', burst=None, size=1.0, floor=.015):
    """falling feathers. burst = time they start from the middle (t before that: none)"""
    rr = np.random.RandomState(seed)
    for i in range(n):
        a, b, d, ph, vv = rr.rand(5); x = c[0] + (a - .5) * r[0]; y = c[1] + (d - .5) * .9; F = W.Fig(f'{key}{i}'); spin = 360 * ph
        if burst is None: z = .15 + b * r[1] - v * (.7 + .6 * vv) * t
        else:
            u = t - burst
            if u < 0: continue
            e = 1 - math.exp(-4.5 * u); x = c[0] + (a - .5) * r[0] * e; z = .75 + (b - .3) * r[1] * e - v * u; spin += 500 * e * (a - .5)
        g = z > floor; x += .06 * math.sin(3 * max(t, 0) + 6.28 * ph) * g; rot = spin + (38 * math.sin(3 * t + 6.28 * ph) if g else 0)
        if not g: z = floor
        feather(F, i, chain(Rot(rot if g else 4), S(1, 1 if g else .45))); F.build(f'{key}{i}', (x, y, z), size * (.8 + .5 * vv), 0)
def bread(x, y, z, r=0, n=0, k=1.8, key='lf', yaw=0): F = W.Fig(f'{key}{n}'); W.loaf(F, Rot(r), n); F.build(f'{key}{n}', (x, y, z), k, yaw)
def peek(n, cx, y, cz, ang, side, out=1.0, key='', **k):
    """only head and neck of a cousin, coming out of a cuff at (cx, cz). ang = degrees the neck leans outwards from straight up, side -1 left"""
    s = k.pop('s', COUS[n][1]) / 100; a = math.radians(ang * side); lx, lz = side * 23 * s, (30 + 26 * out) * s
    return cous(n, cx - (lx * math.cos(a) + lz * math.sin(a)) + 0 * a, y, cz - (-lx * math.sin(a) + lz * math.cos(a)) + 0, key='p' + key, only='head', flip=side < 0, tilt=ang * side, s=s * 100, **k)
# ---- a man with a bird leg in his trousers
class LFig(W.Fig):
    """folk Fig: front shoe off, bird leg instead, trouser leg pushed up by lift 0..1; toes = spread / curl in degrees"""
    def __init__(s, key, lift=1, toes=0, big=1.0): super().__init__(key); s.lift, s.toes, s.big, s.leg = lift, toes, big, W.Fig(key + 'leg')
    def draw(s, m, mat=None, tint=None, **k):
        if tint is None or tuple(tint)[0] != 1: return super().draw(m, mat, tint, **k)
        if not hasattr(LFig, 'names') or id(m) not in LFig.names: LFig.names = {id(v): n for d in (CA._c, FK._pc) for n, v in d.items()}
        n = LFig.names.get(id(m), '').split(')]')[-1]
        if n == 'up':                                                                           # the foot, drawn where the shoe was (ankle at 0, 20)
            b = s.big; An = mat @ T(0, 21)
            toe = lambda l, w: [(-1.4, -w), (l * .3, -w * .82), (l * .36, -w * 1.05), (l * .62, -w * .8), (l * .68, -w * 1.0), (l, -w * .5), (l, w * .5), (l * .68, w * 1.0), (l * .62, w * .8), (l * .36, w * 1.05), (l * .3, w * .82), (-1.4, w)]
            for j, (l, w, a) in enumerate(((8, 1.3, 171 + s.toes * .4), (14, 1.45, -9 - 1.5 * s.toes), (15.5, 1.55, 13), (12.5, 1.45, 39 + 1.2 * s.toes))):
                Tm = An @ S(b) @ Rot(a); s.leg.draw(M('q6cl', [(-1, -.9), (1.6, -.6), (3.4, .7), (1.2, 1), (-1, .9)], '#4a3440', puff=.8, rings=1), Tm @ T(l + .4, 0)); s.leg.draw(M('q6bt%d' % j, toe(l, w), lambda x, y: '#f7a0ac' if int(x / 2.4) % 2 else '#ee7286', puff=1.7, rings=2, seed=j + 1), Tm)
            return
        if n in ('ac', 'hl', 'so', 's2'): return
        if n[:3] == 'bsh' or n[:2] == 'cr':
            if n == 'bsh':
                hem = 21 * (1 - .70 * s.lift); s.leg.draw(M('q6sk', [(-1.7, 0), (1.7, 0), (1.6, 10), (2.2, 22), (-2.0, 22), (-1.6, 10)], lambda x, y: '#f07a88' if int(y / 2.6) % 2 else '#e0607a', puff=1.8, rings=2), mat @ T(0, hem - 2) @ S(1, (24 - hem) / 22))
                for j in range(3): s.leg.draw(M('q6fl%d' % j, [(-5.6 + j * .5, 0), (5.8 - j * .5, 0), (5.2 - j, 4.6), (2.4, 3.4), (.4, 6), (-2, 3.4), (-4.6 + j * .6, 5)], mix('#c3cbe0', '#8b97b9', j / 3), puff=1.6, seed=j), mat @ T(0, 21 * (1 - .70 * s.lift) - 1.5 - 1.4 * j))      # fluff at the hem
            mat = mat @ S(1 + .2 * s.lift, 1 - .70 * s.lift)
        super().draw(m, mat, tint, **k)
def birdman(who, x, y, h, lift, toes=0, big=1.0, push=0, key='bm', **pose):
    F = LFig(key, lift, toes, big); r = folk(F, 0, 0, who, pose, 'real', False); F.push = push; r['hand'](); F.push = 0; F.build(key, (x, y, 0), h); F.leg.build(key + 'leg', (x, y - .22, 0), h)
def shoe(k, x, y, z, h, r=0, key='shoe', yaw=0):
    """one empty trainer of look k, sole at (x, y, z)"""
    i = 'f' + str(sorted((a, str(b)) for a, b in WHO[k].items())); F = W.Fig(key); m = chain(Rot(r), T(-3.5, -24))
    for n in ('up', 'ac', 'hl', 'so', 's2'): F.draw(CA._c[i + n], m, decal=n in ('ac', 'hl', 's2'))
    F.draw(M('q6in', [(-3.8, 14.2), (2.8, 14.2), (3.2, 15.4), (-4, 15.4)], '#3a3440', puff=.4), m); F.build(key, (x, y, z), h, yaw)
