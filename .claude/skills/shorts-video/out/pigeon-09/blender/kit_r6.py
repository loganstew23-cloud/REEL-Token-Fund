"""kit r6 (shots 42 to 49): bird() = hero | kevin | denise with wings that hold things, flat helmet hair, fry, loose helmet, moth, eagle feet, light that rides with the phone"""
from world import *; import bpy, world as W
def key(t, *ks):
    """ks = (time, value), eased between; value = number or tuple"""
    if t <= ks[0][0]: return ks[0][1]
    for (a, u), (b, v) in zip(ks, ks[1:]):
        if t < b: k = ease((t - a) / (b - a)); return u + (v - u) * k if np.isscalar(u) else tuple(np.array(u, float) * (1 - k) + np.array(v, float) * k)
    return ks[-1][1]
def bump(t, t0, up=.07, down=.25): return ease((t - t0) / up) * (1 - ease((t - t0 - up) / down))
def boing(t, t0, f=5, d=5): return 0 if t < t0 else math.exp(-d * (t - t0)) * math.sin(2 * math.pi * f * (t - t0))
def wm(x, y, z=0, yaw=0): return Tr(x, y, z) @ Rz(yaw) @ Sc(.01)
def inn(p, x, y, z=0, yaw=0): return ap(np.linalg.inv(wm(x, y, z, yaw)), p)
def lay(M, D): m = np.eye(4); m[:3, 3] = M[:3, 3] if np.ndim(M) == 2 else M; return m @ D
def paw(F, B, q, to, dirn=(1, 0, .15), el=None, l=(30, 36), n=5, grip=.5, pole=None, flat=0, long=1.0, pn=(0, 0, 1), pad=None, fan=.22):
    """a wing as an arm (q = 1 left, -1 right), long feathers hang from it, feather fingers at `to` (body units) pointing along dirn. grip = fingers bend inwards, flat = 1: fingers side by side like an open hand whose palm looks to pn"""
    d, d2 = '#5d6884', '#454e68'; a = A3((7, 15 * q, 9)); b = A3(to); e, w = ik(a, b, l[0], l[1], pole or (-.35, .75 * q, -.6)); e = A3(el) if el is not None else e; b = w; u = unit(dirn); wr = b - u * 6
    F.tube([a, a * .45 + e * .55 + [0, 1.5 * q, 1.5], e, e * .4 + wr * .6, wr], (7.4, 8.0, 7.2, 6.0, 4.8), d, 9, .70, B, seed=4, side=(0, 1, 0))
    dn = unit(A3((-.45, .25 * q, -1)))
    for j in range(7): v = j / 6; b_ = e + (wr - e) * (.02 + .86 * v); F.tube([b_, b_ + dn * 8 * long, b_ + dn * (17 + 3 * math.sin(j * 2.1)) * long - u * 2], (3.8, 4.4, 1.6), (d2, d, mix(d, '#ffffff', .15))[j % 3], 7, .36, B, seed=j, side=np.cross(wr - e, dn))
    s = unit(np.cross(u, pn) if flat else np.cross(u, np.cross((0, 0, 1), u)) * -1); s = s if np.linalg.norm(s) > .1 else A3((0, 0, 1)); g = A3((0, -q, 0)) if not flat else A3(pn)
    for j in range(n): v = (j - (n - 1) / 2); o = s * v * 3.1; F.tube([wr + o * .55, b + o + u * 2, b + o * (1.15 + fan * flat) + u * (9 - .9 * abs(v)) + g * 6 * grip], (3.2, 2.9, 1.1), (d2, d, mix(d, '#ffffff', .12))[j % 3], 7, .55, B, seed=j, side=np.cross(s, u))
    if pad: F.tube([wr + g * 1.2, b + g * 1.9, b + u * 4.5 + g * 1.6 - g * 2 * grip], (3.6, 5.2, 3.6), pad, 9, .30, B, seed=3, side=g, lump=.03)
def bird(F, who='hero', s=.5, arms=(None, None), hair=None, f=None, **k):
    """who = hero (with bow tie) | kevin (gold chain, brown) | denise (bonnet). arms[i] = dict for paw() (to=...), or a function of o that returns it, or None = folded or as wings= says. hair = 0..1 flat helmet hair (1 = the cowlick stands up). f(F, o) draws things before the tint"""
    i0 = len(F.P); base_ = dict(hero=dict(lid=.36), kevin=dict(chain=True, puff=1.12, lid=.55), denise=dict(lid=.2))[who]; k = base_ | k; o = pigeon(F, s, **k); n0 = i0 + (10 if k.get('legs', True) else 0) + 7
    if hair is not None: del F.P[-4:]; flathair(F, o['head'], hair)
    for i in (1, 0):
        if arms[i] is not None: del F.P[n0 + 4 * i:n0 + 4 * i + 4]
    for i, q in enumerate((1, -1)):
        if arms[i] is not None: a = arms[i]; paw(F, o['body'], q, **(a(o) if callable(a) else a))
    f and f(F, o)
    if who == 'kevin': dye(F, i0, KEVIN)
    if who == 'denise': dye(F, i0, DENISE); bonnet(F, o['head'])
    if who == 'hero': bowtie(F, o)
    return o
def flathair(F, HM, up=0):
    """matted locks pressed on the skull by the helmet, one cowlick that will not stay down"""
    c = ('#a9b6dc', '#93a2cc', '#b8c3e4')
    for i, (y, a0, ln) in enumerate(((-.34, 40, 74), (-.14, 52, 88), (.06, 46, 70), (.24, 56, 92), (.42, 38, 66))):
        P = []
        for j in range(5): a = math.radians(-a0 * .6 + (a0 * .6 + ln * .72) * j / 4); r = 1.02 + (.05 if j < 4 else .035); P.append((r * math.sin(a) * 1.0 - .04, y * (1 + .22 * j / 4) + .05 * math.sin(j * 2 + i), .96 * r * math.cos(a) + .02))
        F.tube(P, (.05, .10, .115, .10, .02), c[i % 3], 6, .38, HM, seed=i, lump=.03, side=(0, .2, 1))
    a = math.radians(-78 + 70 * up); b = A3((-.42, .05, .86)); d = A3((math.sin(a), 0, math.cos(a))); F.tube([b, b + d * .34 + [0, .02, 0], b + d * .66 + [.10 * up, .05, .02], b + d * .86 + [.26 * up, .07, -.04]], (.10, .12, .085, .015), c[2], 6, .42, HM, seed=3, lump=.02, side=(0, 1, 0))
def fry(F, M, l=1.0, r=.085, seed=1): bx(F, (l / 2, 0, 0), (l, 2 * r, 2 * r), '#ffc94a', M, seed=seed); bx(F, (l - .02, 0, 0), (.10, 2.1 * r, 2.1 * r), '#e2932e', M, seed=seed + 1)
def lamp_(name, col=(1, .5, .2), size=.10):
    """call in props(): a light that stays; move it with lit()"""
    ld = bpy.data.lights.new(name, 'POINT'); ld.color = col; ld.shadow_soft_size = size; l = bpy.data.objects.new(name, ld); bpy.context.scene.collection.objects.link(l); return l
def lit(name, p, w): l = bpy.data.objects[name]; l.location = p; l.data.energy = w
def moth(F, M, t, k=1.0):
    """little grey dusty moth, flaps by itself"""
    m = seg(M) @ Sc(k); a = 38 * math.sin(2 * math.pi * 11 * t) + 14; F.blob((0, 0, 0), (2.6, .85, .85), '#8d7a64', 2, .06, m, spike=.25); F.blob((2.5, 0, .2), (.9, .8, .8), '#6d5c4a', 2, .05, m); [F.blob((3.1, .5 * s, .4), (.32,) * 3, '#141014', 1, 0, m, mat='horn') for s in (1, -1)]
    for s in (1, -1):
        w = m @ Tr(.8, .4 * s, .5) @ Rx(a * s); V = [(1.4, 0, 0), (2.6, 4.2 * s, 0), (1.4, 5.9 * s, 0), (-1.2, 4.6 * s, 0), (-1.6, .3 * s, 0), (-1.4, 1.6 * s, .1), (-3.6, 3.2 * s, .0), (-3.2, .6 * s, 0)]; T_ = [(0, 1, 2), (0, 2, 3), (0, 3, 4), (4, 5, 6), (4, 6, 7)]; F.add(V, T_ + [x[::-1] for x in T_], '#cbb898', 'clay', w, seed=2, jit=.12); F.blob((.7, 3.9 * s, .15), (.8, .8, .12), '#6a4a38', 1, 0, w); F.tube([(3.2, .3 * s, .7), (4.4, 1.0 * s, 1.6), (5.2, 1.9 * s, 1.7)], (.16, .13, .08), '#5a4a3a', 5, M=m, lump=0)
def dust(F, p, u, n=12, seed=1, k=1.0, col='#d8ccb4', v=16):
    """soft little dust balls, u = seconds since it burst out of p"""
    if not 0 < u < .9: return
    q = np.random.RandomState(seed)
    for i in range(n): d = unit(q.normal(0, 1, 3) + [0, 0, .6]); r = k * q.uniform(.4, 1.1) * (1 - u / .9) ** .7; F.blob(A3(p) + d * v * k * q.uniform(.4, 1) * (1 - math.exp(-3 * u)) - [0, 0, 8 * u * u], (r, r, r * .8), col, 1, .06, seed=i)
def loosehelmet(F, M, k=7.75): helmet(F, seg(M) @ Sc(k) @ Tr(-.42, 0, 1.08))
def bell(F, M, sw=0, k=1.0, col='#fff3d8'):
    """fat bell that faces +x, flat enough for a phone screen, 9 k high; sw = swing in deg"""
    m = seg(M) @ Sc(k) @ Tr(0, 0, 4) @ Rx(sw) @ Tr(0, 0, -4); F.tube([(0, 0, 3.4), (0, 0, 2.6), (0, 0, .6), (0, 0, -1.8), (0, 0, -3.2)], (1.0, 2.2, 2.7, 3.2, 4.5), col, 16, .34, m, side=(1, 0, 0), lump=0, mat='horn', ends=False); F.tube([(0, 0, 3.3), (0, 0, 4.2)], (1.0, .8), col, 10, .5, m, side=(1, 0, 0), lump=0, mat='horn')
    F.blob((0, 0, 0), (.1, .1, .1), col, 1, 0, m); F.blob((.3, .9 * math.sin(math.radians(sw * 2.5)), -4.2), (.7, 1.25, 1.2), '#ffd24a', 2, 0, m, mat='horn')
def earM(HM, q, tilt=26, d=1.30, x=.22, z=-.42): return HM @ Tr(x, d * q, z) @ Rz(-90 * q) @ Rx(-tilt * q) @ Ry(-7)     # phone at his ear (q = side), screen to the head, lower end to the beak
def earfone(F, o, q, k=.9, **a): fone(F, earM(o['head'], q, **a), k / 7.75 if o.get('u') is None else k / o['u'])
def holdear(q, s=.5, **a):
    """arm for bird(): the wing on side q holds the phone at his ear"""
    def f(o): B = np.linalg.inv(o['body']); M = earM(o['head'], q, **a); p = ap(B, ap(M, (-.42, 0, -.30))); u = B[:3, :3] @ M[:3, :3] @ A3((.10, -.35 * q, 1)); return dict(to=tuple(p), dirn=tuple(unit(u)), l=(30, 34), n=4, grip=.35, pole=(-.35, 1.0 * q, -.7))
    return f
def efoot(F, k=1.0, lift=0, pitch=0, kind='eagle', leg=60):
    """one giant eagle foot, sole at z 0, toes +x, brown trousers up to leg cm. pitch = toes down"""
    m = Tr(0, 0, lift) @ Sc(k) @ Tr(0, 0, 4) @ Ry(pitch) @ Tr(0, 0, -4); a = A3((0, 0, 5)); C = KIND[kind]
    F.tube([(-2, 0, leg / k), (-1, 0, 30), (0, 0, 21), (0, 0, 15.5)], (14, 11.5, 9, 5.4), C[0], 11, M=m, seed=3, lump=.05); F.tube([(0, 0, 18), a], (4.2, 3.8), '#f0b428', 9, M=m, seed=1)
    for j in range(16): an = 2 * math.pi * j / 16; r = 8.6 if j % 2 else 7.2; p = A3((r * math.cos(an), r * math.sin(an), 23)); F.tube([p, p * (.95, .95, 1) - [0, 0, 6], p * (.78, .78, 1) - [0, 0, 11 + (j * 7 % 5) * .6]], (2.4, 2.4, .4), (C[0], C[1], C[3])[j % 3], 6, .45, m, seed=j, side=(math.cos(an), math.sin(an), 0))
    for an, l in ((-32, 14), (0, 16), (32, 14), (180, 8)):
        d = A3((math.cos(math.radians(an)), math.sin(math.radians(an)), 0)); F.tube([a - [0, 0, 1], d * l * .55 + [0, 0, 3.4], d * l + [0, 0, 1.9]], (3.6, 3.0, 2.2), '#f0b428', 8, M=m, seed=int(an) % 7, lump=.07); [F.tube([d * l * v + [0, 0, 3.4 - 1.2 * v + 1.9 * (1 - v)], d * (l * v + 1.6) + [0, 0, 3.4 - 1.2 * v + 1.9 * (1 - v)]], 2.5, '#d9981c', 8, .9, m, lump=.02, seed=2) for v in (.45, .68)]
        F.tube([d * l + [0, 0, 2.2], d * (l + 4.4) + [0, 0, 2.3], d * (l + 7) + [0, 0, .1]], (1.8, 1.25, .1), INK, 7, M=m, mat='horn', lump=0)
def clothring(F, rx, ry, z0, z1, n=150, folds=26, col='#ffffff', amp=2.6, blow=None):
    """tablecloth from the inside: oval, hem at z0, folds. blow(a) = cm the hem is pushed out at angle a"""
    V, T_ = [], []; a = np.linspace(0, 2 * math.pi, n + 1)[:-1]
    for g, (z, w) in enumerate(((z1, .15), (z1 - 9, .5), ((z0 + z1) / 2, .8), (z0, 1.15))): V += [((rx + w * amp * math.sin(folds * q + .7 * math.sin(3 * q)) + (blow(q) * (g / 3) ** 2 if blow else 0) + 3 * g / 3) * math.cos(q), (ry + w * amp * math.sin(folds * q + .7 * math.sin(3 * q)) + (blow(q) * (g / 3) ** 2 if blow else 0) + 3 * g / 3) * math.sin(q), z + (.7 * math.sin(folds * q * .5) if g == 3 else 0)) for q in a]
    for g in range(3): T_ += [t for i in range(n) for j in [(i + 1) % n] for t in ((g * n + i, (g + 1) * n + i, g * n + j), (g * n + j, (g + 1) * n + i, (g + 1) * n + j))]
    F.add(V, T_ + [t[::-1] for t in T_], col, 'clay', jit=.02)
