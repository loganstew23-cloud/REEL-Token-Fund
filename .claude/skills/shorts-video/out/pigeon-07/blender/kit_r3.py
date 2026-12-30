"""kit r3: shots 14 to 19. chart board with a line that really climbs from left to right, crowd that jumps, confetti, golden report, small plop"""
from world import *
import props7
UPL = [(-.40, 86), (-.24, 100), (-.13, 93), (.06, 128), (.16, 120), (.38, 174)]          # y = part of the width (+ = right in the picture), z
DNL = [(-.38, 172), (-.22, 140), (-.10, 149), (.10, 104), (.17, 110), (.30, 66)]
def along(P, k):
    """points of the part 0..k of the way P (constant speed)"""
    P = [A3(p) for p in P]; l = [np.linalg.norm(b - a) for a, b in zip(P, P[1:])]; r = clamp(k) * sum(l); Q_ = [P[0]]
    for a, b, d in zip(P, P[1:], l):
        if r <= 1e-6: break
        Q_.append(a + (b - a) * min(1, r / d)); r -= d
    return Q_
def pts(L_, w, x=4): return [(x, y * w, z) for y, z in L_]
def cboard(F, w=120, h=120, legs=1, z=125):
    """white board (faces +x) with a frame, axes and a pen tray (top at z = 65)"""
    bx(F, (0, 0, z), (4, w, h), '#e6e9ee', seed=1); [bx(F, (0, 0, z + s * h / 2), (6, w + 6, 5), '#7d8496', seed=2) for s in (1, -1)]; [bx(F, (0, s * w / 2, z), (6, 5, h + 5), '#7d8496', seed=3) for s in (1, -1)]
    bx(F, (7, 0, z - h / 2 - 1), (13, w * .96, 3), '#7d8496', seed=4)
    for s in (1, -1) if legs else (): F.tube([(-4, s * w * .4, z - h / 2), (-10, s * w * .42, 0)], 2.4, '#7d8496', 7, lump=0)
    e = z - 125; F.tube([(2.6, -w * .44, 78 + e), (2.6, -w * .44, 178 + e)], .8, '#3a3f4e', 5, lump=0); F.tube([(2.6, -w * .44, 78 + e), (2.6, w * .44, 78 + e)], .8, '#3a3f4e', 5, lump=0)
    for i in range(1, 5): bx(F, (2.1, 0, 78 + e + 20 * i), (.3, w * .88, .6), '#b9c0cc', seed=5)
def fat(F, P, col, r=2.8, end=1):
    P = [A3(p) for p in P]
    if len(P) > 1 and np.linalg.norm(P[-1] - P[0]) > .5: F.tube(P, r, col, 9, lump=0, mat='horn'); end and F.blob(P[-1], (r * 1.4,) * 3, col, 2, .02, mat='horn')
def marker(F, p, d, col='#22b04a', k=1.0):
    """fat pen, tip at p, points along d"""
    p, d = A3(p), unit(A3(d)); F.tube([p - d * 15 * k, p - d * 3.5 * k], 2.0 * k, col, 9, lump=0, mat='horn'); F.tube([p - d * 3 * k, p], (1.2 * k, .7 * k), '#2a2730', 7, lump=0)
def confetti(t, x=(-1.1, 1.1), y=(1.2, 3.6), z=2.9, n=130, v=.95, seed=5):
    """t = seconds since the bang: scraps fly up a little and rain down, each tumbling"""
    if t <= 0: return
    q = np.random.RandomState(seed)
    def f(F):
        for i in range(n):
            px, py, pz, vv, a, w = q.uniform(*x), q.uniform(*y), q.uniform(-.2, 1.5), q.uniform(.7, 1.3), q.uniform(0, 360), q.uniform(200, 600); zz = z + pz - v * vv * t - .25 * (1 - math.exp(-6 * t))
            if zz > .02: bx(F, (100 * px + 5 * math.sin(4 * t + i), 100 * py, 100 * zz), (.5, 3.6, 5.2), ('#ff4f9a', '#ffc52e', '#2fc06a', '#2f8fe0', '#ff7a1e')[i % 5], rot=Rz(a) @ Rx(w * t + a) @ Ry(w * .6 * t), seed=i)
    put('confetti', f, 0, 0)
def fan(t, who, x, y, yaw, t0, kind='jump', p=0, st=.42, f=None, name=None, calm=None, look=0, z0=0):
    """listens (stander), at t0 bursts: jump = both arms up, bouncing; clap = claps in front of the chest; fist = one arm pumps"""
    u = ease((t - t0) / .16); a = max(0, t - t0); fr = 2.3 + .5 * ((p * 7) % 1); b = abs(math.sin(math.pi * fr * a + 2 * p)) * u; z = 0; cl = abs(math.sin(math.pi * 3.4 * a + 3 * p))
    base = ((24, 7, 78 + wave(t, .4, p)), (24, -7, 78 + wave(t, .4, p)))
    if kind == 'jump': tg = ((9, 30 + 6 * b, 158 + 9 * b), (9, -30 - 6 * b, 158 + 9 * b)); z = .11 * b; k = dict(palm=((1, 0, .2), (1, 0, .2)), grip=(.1, .1))
    elif kind == 'fist': tg = ((6, 34, 130 + 26 * b), (30, -14, 100)); z = .08 * b; k = dict(palm=((1, 0, 0), (0, .4, -1)), grip=(.95, .9))
    elif kind == 'over': tg = ((13, 1.5 + 13 * cl, 166), (13, -1.5 - 13 * cl, 166)); z = .05 * b; k = dict(palm=((0, -1, 0), (0, 1, 0)), grip=(.05, .05))
    else: tg = ((31, 1.5 + 11 * cl, 112), (31, -1.5 - 11 * cl, 112)); z = .035 * b; k = dict(palm=((0, -1, 0), (0, 1, 0)), grip=(.1, .1))
    q = dict(hip=(0, 1.2 * wave(t, .25, p) * (1 - u), 62.4 + .4 * wave(t, .5, p) - 3 * (1 - b) * u), hands=[tuple(A3(c) * (1 - u) + A3(d) * u) for c, d in zip(base, tg)], smile=.15 + .85 * u, brow=0, head=(look + 9 * wave(t, .19, p) * (1 - u), 1 - 5 * u, 5 * wave(a, 1.1, p) * u)) | (k if u > .5 else {}) | (calm or {} if u < .02 else {})
    stander(t, who, x, y, yaw, st=st, p=p, f=f, name=name, z=z0 + z, **q)
def boss_extra(F, o, gl=1):
    """the boss without her glasses on when gl = 0"""
    suit(F, o['torso'], fork=0, shirt='#fff4c8', tie='#ffd24a', lapel='#d62a70'); gl and glasses(F, o['head'], '#ffffff'); [F.blob(ap(o['head'], (.1, 7.9 * s, -3.7)), (1.6, 1.6, 1.6), GOLD, 2, .02, mat='horn') for s in (1, -1)]
def report(F, z=0, k=1.0):
    """THE BIG REPORT: gold cover, white pages, on a red velvet cushion with tassels. Cushion bottom at z, cover top at z + 21 k; long side = y"""
    cushion(F, (0, 0, z + 8 * k), '#b01848', 1.05 * k); M = Tr(0, 0, z + 15 * k) @ Sc(k); bx(F, (0, 0, 0), (38, 50, 1.4), GOLD, M, seed=1); bx(F, (.8, 0, 2.6), (35, 47, 4), '#fbf6e8', M, seed=2); bx(F, (0, 0, 5.2), (38, 50, 1.5), '#ffc23a', M, seed=3); bx(F, (-19, 0, 2.6), (1.4, 50, 6.4), GOLD, M, seed=4)
    for s in (1, -1): bx(F, (0, s * 21, 6.1), (34, 1.2, .6), '#fff0b0', M, seed=5); bx(F, (s * 15.5, 0, 6.1), (1.2, 43, .6), '#fff0b0', M, seed=5)
    F.tube([(-20, 10, 5.6), (20, 10, 5.6)], 1.0, '#e0342e', 6, .4, M, side=(0, 0, 1), lump=0)
def cabinet(F, h=104, w=44, d=42, col='#8a4fd0'):
    """drawer cabinet, faces +x, top at h"""
    bx(F, (0, 0, h / 2), (d, w, h), col, seed=1); bx(F, (0, 0, h - 1), (d + 3, w + 3, 3), mix(col, '#ffffff', .35), seed=2); n = 3
    for i in range(n): z = (i + .5) * (h - 6) / n + 1; bx(F, (d / 2 + .6, 0, z), (1.4, w - 5, (h - 6) / n - 3), mix(col, '#ffffff', .15), seed=i); bx(F, (d / 2 + 2.4, 0, z + 5), (2.2, 14, 2), GOLD, seed=5)
def aghast(t, who, x, y, yaw, t0, p=0, st=.42, look=(0, 0), **k):
    """listens happily, at t0 both hands fly to the head"""
    u = ease((t - t0) / .18); b = ((24, 7, 80), (24, -7, 80)); g = ((7, 19, 151), (7, -19, 151))
    stander(t, who, x, y, yaw, st=st, p=p, **(dict(hands=[tuple(A3(c) * (1 - u) + A3(d) * u) for c, d in zip(b, g)], grip=(.25, .25), smile=.8 * (1 - u) - .5 * u, brow=.9 * u, head=(look[0] + 3 * wave(t, .4, p), look[1] + 2 * wave(t, .5, p), 0), lid=.05 * (1 - u) + .9 * blink((t + p) % 2.7, 1.9)) | (dict(palm=((-.3, -1, 0), (-.3, 1, 0))) if u > .5 else {}) | k))
def drops(F, HM, t, n=7, k=1.0, fly=0, seed=2):
    """a few loose tears on human cheeks: each its own size, speed and path. fly = some jump off to the sides"""
    q = np.random.RandomState(seed)
    for i in range(n):
        s = 1 if i % 2 else -1; v, p0, a, r, w = q.uniform(.9, 1.7), q.uniform(), q.uniform(-.8, .9), q.uniform(.55, 1.15) * k, q.uniform(.7, 1.2); u = (t * v + p0) % 1; g = u ** 1.5
        p = (9.0 + .7 * u, s * (3.5 + a * .6 + 1.1 * u), -1.2 - 7.5 * g) if not (fly and i % 3 == 0) else (9 + 5 * u, s * (4.5 + 11 * u * w), .5 + 7 * u - 20 * u * u)
        r *= min(1, 5 * u + .2) * min(1, 6 * (1 - u) + .3); F.blob(ap(HM, p), (r * .9, r * .9, r * 1.35), '#9fdcff', 2, .02, mat='wet')
def look_to(x, y, yaw, at, hz=1.40):
    """(head yaw, pitch) of somebody at (x, y, yaw) with the head at height hz who looks at the point"""
    a = math.degrees(math.atan2(at[1] - y, at[0] - x)) - yaw; a = (a + 180) % 360 - 180; return a, math.degrees(math.atan2(hz - at[2], math.hypot(at[0] - x, at[1] - y)))
def leaner(t, who, x, y, yaw, at, p=0, st=.36, fr=0, nod=1, lean=20, f=None, name=None, hx=36, hw=17, tz=75.5, **k):
    """stands at the table, both palms on it, looks at the point `at`; fr 0..1 = frozen with huge eyes"""
    l = lean + (1.2 * wave(t, .4, p) + 2.5 * nod * abs(wave(t, 1.3, p))) * (1 - fr) - 6 * fr; yy, pp = look_to(x + .35 * math.cos(math.radians(yaw)), y + .35 * math.sin(math.radians(yaw)), yaw, at, 1.36)
    stander(t, who, x, y, yaw, st=st, p=p, f=f, name=name, **(dict(hip=(-4, .6 * wave(t, .25, p) * (1 - fr), 61.5), lean=l, twist=0, hands=((hx, hw, tz), (hx, -hw, tz)), palm=((0, 0, -1), (0, 0, -1)), grip=(.05, .05), head=(yy + 5 * wave(t, .5, p) * (1 - fr), pp - l * 0 + 5 * nod * wave(t, 1.3, p + .1) * (1 - fr), (4 * wave(t, .6, p)) * (1 - fr)), smile=.8 * (1 - fr) - .35 * fr, brow=1.0 * fr, lid=(.08 + .9 * blink((t + p) % 2.7, .35)) * (1 - fr)) | k))
