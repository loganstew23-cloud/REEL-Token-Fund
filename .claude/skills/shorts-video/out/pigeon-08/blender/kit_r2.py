"""Pigeon 08, builder r2: helpers of shots 09 to 15"""
from world import *
def lp(a, b, u): return tuple(lp(x, y, u) for x, y in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * u
def lift(t, t0, h, k=4.2, drift=.35):
    """height (m) of somebody shot into the air at t0: fast, then slower, never stops"""
    u = t - t0; return 0 if u <= 0 else h * (1 - math.exp(-k * u)) + drift * u
def rocket(t, who, x, y, yaw, h, t0=.62, p=0, st=.42, v=.5, k=1.0, wk=.8, name=None, f=None, up=((16, 44, 128), (16, -44, 128)), hold=None, dx=0, st0=None, face=None, roll=0, **kw):
    """walks slowly, little wings pop out (t0 - .38), ducks, shoots h metres up. up = hands in the air, hold(u) -> hands of the walk (None = swinging). dx = m sideways while flying"""
    w = walk(t * v / (stride(22) / 100) + p, 22); q = pose(w); a = snap(t, t0 - .20, .16); u = snap(t, t0 - .02, .16); fl = wave(t, 2.6, p); b = wave(t, .9, p); tw = min(t, t0 - .2)
    w = walk(tw * v / (stride(22) / 100) + p, 22); q = pose(w); pop = snap(t, t0 - .40, .13); over = 1 + .35 * math.sin(math.pi * clamp((t - t0 + .40) / .26)); c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    hip = lp(tuple(q['hip']), (0, 0, 49), a); hip = lp(hip, (0, 0, 64), u); feet = tuple(lp(lp(tuple(q['feet'][i]), (2, 9 - 18 * i, 0, 0), a), ((-16 + 10 * wave(t, 1.3, p + .5 * i), 9 - 18 * i, 6 + 5 * wave(t, 1.3, p + .3 + .5 * i), 38)), u) for i in (0, 1)); h0 = hold or (swing(w, 0), swing(w, 1)); duck = ((-14, 34, 52), (-14, -34, 52)); shake = tuple((m[0], m[1] + 3 * wave(t, 2.1, p + .4 * i), m[2] + 5 * wave(t, 2.1, p + .5 * i)) for i, m in enumerate(up))
    H = tuple(None if h0[i] is None else lp(lp(tuple(h0[i]), duck[i] if not hold else tuple(h0[i]), a), shake[i], u) for i in (0, 1))
    base = dict(hip=hip, lean=lp(lp(3, 20, a), 8 + 4 * b, u), twist=lp(0, 5 * b, u), feet=feet, hands=H, head=(10 * wave(t, .5, p) * u, lp(lp(3, 8, a), -10, u), 5 * wave(t, .7, p) * u), smile=lp(.2, 1, u), open=max(.32 * pop * (1 - u), (.75 + .22 * wave(t, 3.1, p)) * u), brow=lp(.1 + .9 * pop, 1, u), lid=.08 * (1 - pop) + .9 * blink(t + p, .2), st=st)
    def g(F):
        o = person(F, who, **(base | dress(who) | (face or {}) | kw)); extra(F, who, o); pop > .02 and wings(F, o['torso'], wk * pop * over, fl * (.4 + .6 * u) - .3 * a * (1 - u), open_=pop); f and f(F, o); return o
    z = lift(t, t0, h); return put(name or 'rk' + who, g, x + c * v * tw + dx * (z / h), y + s * v * tw, z, yaw, k=.01 * k, roll=roll * u)
def feathers(t, src, n=7, name='ft', seed=3):
    """white feathers burst off (x, y, z, t0) when somebody takes off, then sail down"""
    def g(F):
        for j, (x, y, z, t0) in enumerate(src):
            q = np.random.RandomState(seed + j)
            for i in range(n):
                a, r, vz, sp, k = q.uniform(0, 6.28), q.uniform(25, 70), q.uniform(40, 150), q.uniform(-1, 1), q.uniform(.5, 1.0); u = t - t0 - q.uniform(0, .12)
                if u > 0: e = 1 - math.exp(-4 * u); feather(F, (100 * x + r * e * math.cos(a) + 6 * math.sin(5 * u + i), 100 * y + r * e * math.sin(a), max(2, 100 * z + vz * e - 70 * u * u - 25 * u)), (90 * sp + 160 * u * sp, 40 * math.sin(6 * u + i), 50 * math.cos(5 * u + 2 * i)), k)
    put(name, g, 0, 0)
def begging(F, M, t, p=0, skin='#c98a62', cuff='#ff7ab0', arm=16, k=1.0):
    """two folded hands with sleeves come up out of M (z = out of the hole), beg: rock to and fro"""
    M0 = F.M; F.M = M0 @ M @ Ry(10 * wave(t, 2.3, p)) @ Rx(5 * wave(t, 1.7, p)) @ Sc(k)
    for s in (1, -1): F.tube([(0, 2.6 * s, -6), (0, 3.4 * s, arm * .5), (0, 3.0 * s, arm - 2)], (3.0, 3.4, 3.3), cuff, 9, seed=3); F.tube([(0, 3.0 * s, arm - 3), (0, 2.6 * s, arm + 3)], 2.6, skin, 8, seed=4); R = np.stack([A3((0, -.10 * s, 1.)), A3((1., 0, 0)), A3((0, s * 1., .10 * s))], 1); hand(F, A3((0, 2.6 * s, arm + 1)), R, skin, 1 if s > 0 else 1, .12)
    F.M = M0
def sparks(t, t0, x, y, z, n=26, seed=2, name='sparks', v=1.6, col='#ffd24a', life=.55, up=1.0):
    """loose sparks fly off a point"""
    def g(F):
        q = np.random.RandomState(seed)
        for i in range(n):
            a, e, sp, l, d = q.uniform(0, 6.28), q.uniform(-.1, 1.2), v * q.uniform(.5, 1.4) * 100, life * q.uniform(.5, 1.3), q.uniform(0, .10); u = t - t0 - d
            if 0 < u < l: w = A3((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e) * up)) * sp; pos = w * u - A3((0, 0, 330 * u * u)); vel = unit(w - A3((0, 0, 660 * u))); r = q.uniform(.7, 1.7) * (1 - u / l) + .15; F.tube([pos - vel * q.uniform(5, 15), pos], (.1, r), col, 5, lump=0, mat='glow')
    put(name, g, x, y, z)
def phone_(F, col, off=1, dot='#23242e', turn=0):
    """props8.phone with a big dial that can be seen from the front"""
    phone(F, (0, 0, 0), col, off=off); m = Tr(8.0, 0, 6.8) @ Ry(58) @ Rz(turn); F.tube([(0, 0, -1.5), (0, 0, 1.0)], (7.0, 6.8), '#fffaf0', 18, M=m, lump=0, mat='horn', ends=False); F.blob((0, 0, 1.0), (6.8, 6.8, .5), '#fffaf0', 3, 0, m, mat='horn'); F.blob((0, 0, 1.4), (2.3, 2.3, .6), col, 2, 0, m, mat='horn'); [F.blob((4.7 * math.cos(a), 4.7 * math.sin(a), 1.35), (1.05, 1.05, .35), dot, 2, 0, m) for a in np.linspace(.5, 5.4, 9)]
def receiver(F, M, col=RED):
    """props8.receiver with a clean handle (its tube has side = its own axis: frayed ends)"""
    F.tube([(0, -11, -1), (0, -6, 1.4), (0, 0, 2.0), (0, 6, 1.4), (0, 11, -1)], (2.0, 1.8, 1.9, 1.8, 2.0), col, 9, M=M, lump=.01, mat='horn', side=(1, 0, 0)); [F.tube([(0, 11 * s, 1.2), (0, 11.4 * s, -3.4)], (3.4, 4.2), col, 14, M=M, lump=0, mat='horn') for s in (1, -1)]
