"""41: Then the driver took his helmet off (T0 60.67, 1.83 s). At the door on his bag, seen from low down: he grabs the helmet, it is stuck, his neck gets longer and longer; on 'off' (1.45) it pops: the gold chain, the green neck, fries fall out; it stops just before the face (42 goes on from there)"""
from kit_r6 import *
T0 = 60.6667; X, Y, Z = 0, 2.45, .54; POP = 1.45
def cam(t): k = ease(t / 1.83); aim((-.50 + .16 * k, 1.02 + .10 * k, .70 + .06 * k), (.0, Y, .965 + .03 * k), 100 + 20 * k, 1.42 - .13 * k, 9)
def kev(F, t):
    g = key(t, (.02, 0), (.30, 1)); tug = key(t, (.42, 0), (.66, .62), (.80, .50), (.92, .08), (1.02, .0), (1.30, .92), (POP, 1.0), (POP + .10, .10)) - .10 * boing(t, POP + .06, 5, 6); shk = tug * wave(t, 11) * (t < POP)
    lift = 0 if t < POP else .44 * ease((t - POP) / .16) + .16 * ease((t - POP - .12) / .26) + .05 * boing(t, POP + .10, 5, 7); up = 27 * tug - 4 * (1 - g) - 3 * key(t, (.9, 0), (1.02, 1), (1.12, 0)); hz = 47 + up + (lift - 1.05) * 15.5; hx_ = .42 * 15.5
    def a(q): p0, p1 = A3((14, 24 * q, 2)), A3((24 + hx_ - 2, 22.5 * q, hz)); p = p0 * (1 - g) + p1 * g + A3((9, 7 * q, 0)) * math.sin(math.pi * g); return dict(to=tuple(p), dirn=(.12 + .8 * (1 - g), .12 * -q, .1 + .9 * g), l=(40, 44), grip=.35, pole=(-.2, q, -.25), n=4)
    o = bird(F, 'kevin', arms=(a(1), a(-1)) if t > .02 else (None, None), hair=0, z=1.6 * max(0, tug) + 1.2 * abs(wave(t, 4)) * tug, pitch=-4 * tug + 3 * boing(t, POP + .05, 4, 6), roll=2.2 * shk, head=(3 * shk + 10 * key(t, (.0, 1), (.2, 0)), -3 * tug, 5 * shk), hx=(0, up), lid=.97, open=0, st=.05, puff=1.12 + .05 * tug + .015 * wave(t, .8), tail=16 * tug)
    helmet(F, o['head'] @ Tr(0, 0, lift) @ Ry(-5 * ease((t - POP) / .3)))
def bits(F, t):
    """what he keeps in his helmet: fries and crumbs"""
    u0 = t - POP - .03
    for i in range(7):
        q = np.random.RandomState(40 + i); u = u0 - .028 * i; s_ = 1 if i % 2 else -1
        if u < 0: continue
        p = A3((16 + 14 * q.rand(), s_ * q.uniform(5, 12), 33)) + A3((q.uniform(10, 42), s_ * q.uniform(22, 62), q.uniform(18, 60))) * u - A3((0, 0, 490 * u * u))
        if p[2] < 1 and abs(p[1]) < 27 and p[0] < 27: p[2] = 1.0
        m = Tr(*p) @ Rz(q.uniform(0, 360) + 300 * u) @ Ry(500 * u * s_ + 40 * i); bx(F, (0, 0, 0), (9 - i % 3, 1.5, 1.5), '#ffc94a', m, seed=i); [bx(F, ((4.4 - (i % 3) / 2) * e, 0, 0), (.8, 1.6, 1.6), '#e2932e', m, seed=i + 1) for e in (1, -1)]
    for i in range(16): q = np.random.RandomState(90 + i); u = u0 - .1 * q.rand(); 0 < u < .5 and F.blob(A3((14 + 16 * q.rand(), q.uniform(-11, 11), 32)) + A3((q.uniform(-10, 40), q.uniform(-40, 40), q.uniform(0, 50))) * u - A3((0, 0, 490 * u * u)), (q.uniform(.25, .6),) * 3, '#ffd67a', 1, .1)
def draw(t):
    put('dbag', lambda F: dbag(F), X, Y + .02, 0, -90); put('door', gdoor, X + .36, 4.3, 0, 90); put('kev', lambda F: kev(F, t), X, Y, Z, -90 + 4); put('bits', lambda F: bits(F, t), X, Y, Z, -90 + 4); lit('rim', (.55, 3.35, 1.55), 26)
if __name__ == '__main__': W.run(41, draw, cam, fill=(1.7, -30, 22), props=lambda: lamp_('rim', (1, .72, .42), .22))
