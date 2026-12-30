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
