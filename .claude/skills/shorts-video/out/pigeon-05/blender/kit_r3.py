"""agent r3's helpers (shots 14-19)"""
from world import *
def put(name, f, x, y, z=0, yaw=0, k=.01, tilt=0, roll=0, cast=(1, 1, 1)):
    """world.put that skips empty figures"""
    F = Fig(cast); out = f(F); F.P and F.build(name, (x, y, z), k, yaw, tilt, roll); return out
def lp(a, b, u): return tuple(float(p + (q - p) * u) for p, q in zip(a, b))
def bump(t, t0, up=.08, down=.25): return ease((t - t0) / up) * (1 - ease((t - t0 - up) / down))
def ring_out(t, t0, amp=1, f=5, d=5): u = t - t0; return 0 if u < 0 else amp * math.exp(-d * u) * math.cos(2 * math.pi * f * u)
def burst(F, t, c=(0, 0, 0), n=70, r=(170, 70, 90), seed=0):
    """splinters, dust specks and flower petals blown in from the door at t = 0. +x = into the church"""
    if t <= 0: return
    q = np.random.RandomState(seed); e = 1 - math.exp(-4 * t)
    for i in range(n):
        v = q.uniform(0, 1, 3); w = q.uniform(-1, 1, 3); k = i % 5; p = A3(c) + [r[0] * (.15 + .85 * v[0]) * e, r[1] * w[1] * (.4 + .6 * e), 100 * v[2] + r[2] * v[1] * e - 120 * t * t * (.35 + .5 * v[0])]; a = 500 * t * w
        if p[2] < 1: continue
        M = Tr(*p) @ Rz(a[0] + 90 * w[0]) @ Rx(a[1]) @ Ry(a[2])
        if k == 0: bx(F, (0, 0, 0), (9 + 5 * v[0], 1.6, 1.2), ('#9a5a30', '#c98a50')[i % 2], M, seed=i)
        elif k == 1: F.blob((0, 0, 0), (3.2, 2.1, .5), ('#ff5aa8', '#ffd24a', '#ffffff')[i % 3], 1, .08, M, seed=i)
        else: x = .5 + 1.1 * v[1]; F.blob((0, 0, 0), (x, x, x), '#fff1cf', 1, .1, M, seed=i)
def motes(F, t, n=26, seed=4, box_=(200, 160, 200), col='#fff6d8'):
    q = np.random.RandomState(seed)
    for i in range(n): p = q.uniform(-.5, .5, 3) * box_; r = q.uniform(.5, 1.2); F.blob(p + [6 * wave(t, .4, i * .3), 6 * wave(t, .3, i * .7), 8 * wave(t, .2, i * .1)], (r, r, r), col, 1)
LEAN_KICK = dict(hip=(-3, 0, 64), lean=-14, feet=((0, 8, 0, 0), (47, -9, 78, -80)), twist=6)
def outside(F):
    """bright day behind the open door (local x = away from the church), own floor so the photo church never shows"""
    F.add([(150, -260, -20), (150, 260, -20), (150, 260, 420), (150, -260, 420)], [(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)], '#ffe9bd', 'glow')
    for s in (1, -1): bx(F, (80, s * 150, 200), (140, 8, 420), '#ffe9c4')
def door(a, t=0): put('dw', lambda F: (doorwall(F, a, glow=0), outside(F)), 0, 4.0, 0, 90)
def guy(t, y, yaw=-90, st=.4, x=0, full=.15, arm=None, name='rob', **kw):
    """the robber with his sack in the right hand"""
    def g(F):
        o = robber(F, **(dict(st=st, lid=0, brow=-.8, hands=((14, 34, 72), (20, -32, 84)), grip=(.9, .9)) | kw)); sack(F, o['hold'][1], full); return o
    return put(name, g, x, y, 0, yaw)
def flock(t, boom, rows, st=.42, look=None, seats=((-1.22, 'deacon'), (-.66, 'sister'), (.66, 'mother'), (1.22, 'cousin')), seats2=((-1.24, 'niece'), (-.70, 'cousin'), (.70, 'deacon'), (1.24, 'niece'))):
    """seated people left and right of the aisle: heads bowed, at `boom` all jump and whip round to the door (each at another moment). look = y of the man they follow afterwards"""
    for r, y in enumerate(rows):
        for s in (1, -1): put('pw', lambda F: pew(F, 150), s * 1.17, y, 0, -90)
        for i, (x, w) in enumerate(seats if r == 0 else seats2):
            d = boom + .06 + .05 * ((i * 2 + r) % 4); g = snap(t, d, .13); s = 1 if x < 0 else -1; j = bump(t, boom + .02 + .02 * i, .06, .2)
            ang = 112 if look is None else clamp(math.degrees(math.atan2(abs(x), y - look)), 12, 112)
            sitter(t, w, x, y + .02 * (i % 2), -90, st, .4 * i + r, name=f'm{r}{i}', hip=(0, 0, 47 + 5 * j), twist=s * .32 * ang * g, head=(s * .68 * ang * g + 2 * wave(t, .5, i), 26 * (1 - g) - 3 * g, 0), lid=1 - g, brow=.6 * g, lean=5 - 7 * j - 4 * g + wave(t, .4, i), hands=lp((25, 4, 58), (20, 9, 80), g) and (lp((25, 4, 58), (20, 7, 82), g), lp((25, -4, 58), (20, -7, 80), g)), palm=((0, -1, 0), (0, 1, 0)) if g < .5 else ((-1, -.2, 0), (-1, .2, 0)))
def spook(F, arms=(None, None), pink=1, **k):
    """ghost() + pink inside of the beak + a wing pushed out under the cloth: arms = angle in degrees above level of his left / right one"""
    ghost(F, **k); g = lambda n, d: k.get(n, d); H = 54 * g('tall', 1.0); hx = 11 + g('lean', 0) + g('x', 0); o = g('open', 0); hem = g('hem', 0); t = g('t', 0); M = Tr(hx, 0, .752 * H + hem) @ Rz(g('turn', 0))
    if o > .04: F.blob((0, 0, 0), (5.4, 2.7, .5 + 2.1 * o), '#c2566a', 2, .03, M @ Tr(14.6, 0, -.7 - 1.2 * o) @ Ry(11 * o), mat='wet')
    for s in (1, -1): F.blob((0, 0, 0), (1.5, 2.5, 1.7), '#6d6678', 3, .02, M @ Rz(s * 35.5) @ Tr(7.6, 0, .092 * H))      # eye dents a bit darker
    for i, s in enumerate((1, -1)):
        if arms[i] is None: continue
        a = math.radians(arms[i]); sh = A3((3.5, s * 6, .56 * H + hem)); d = A3((.25, s * math.cos(a), math.sin(a))); L_ = 31; nu, nv = 16, 8; V = []; F.tube([sh, sh + d * L_ * .5 + [0, 0, 1.2], sh + d * L_], (5.2, 4.2, 2.6), '#fbf8f2', 10, .8, seed=5 + i, lump=.02)
        for iu in range(nu + 1):
            u = iu / nu; top = sh + d * L_ * u * 1.05 + [0, 0, 1.2 * math.sin(3.1 * u)]; h = (.42 * (1 - u) ** .8 + .13) * H
            for iv in range(nv + 1): v = iv / nv; V.append(top + [(1.6 + 2.2 * v) * math.sin(5.2 * u * 3 + 2 * v + t * 3) * v - 4.5 * v * (1 - u) + 1.0, -s * 5 * v * u * u, -h * v + 1.5 * (1 - v)])
        n = nv + 1; T_ = [q for x in range(nu) for y in range(nv) for b in [x * n + y] for q in ((b, b + n, b + 1), (b + 1, b + n, b + n + 1))]; F.add(V, T_, '#fbf8f2', 'clay', seed=8, jit=.02)
def feathers(F, t, p, n=5, seed=0, v=60):
    """his feathers puff out at t = 0 and sink slowly"""
    if t <= 0: return
    q = np.random.RandomState(seed)
    for i in range(n):
        w = q.uniform(-1, 1, 3); e = 1 - math.exp(-5 * t); c = A3(p) + v * e * A3((.3 + .3 * w[0], w[1], .35 + .45 * w[2])) + [0, 5 * math.sin(4 * t + i), -22 * t * t]; M = Tr(*c) @ Rz(200 * w[0]) @ Rx(60 * w[1] + 60 * math.sin(4 * t + i)) @ Ry(50 * w[2])
        F.tube([(-5, 0, 0), (-1, 0, .6), (3, 0, .4), (6, 0, 0)], (.8, 1.9, 2.0, .6), ('#8f9bb8', '#5d6884', '#c8d0e4')[i % 3], 6, .25, M, side=(0, 0, 1), seed=i)
