"""32: "at the bus stop, in March" (T0 48.58). Flashback, grey March day (no colour in the photo, no halo): Gary runs after his bus, never looks down, his shoe meets the hero on 'bus' (.42); he sails up in a high slow arc, turning like a clock hand, straight at us, with the same dull face. The bus leaves"""
from kit_r5 import *
T0 = 48.5833; TK = .42; Y = 2.7; BX = .02
def runner(t):
    """Gary: (root x in m, person words). Run, kick on TK, leg swings up, comes down, he stares after the bird"""
    if t < TK - .14: ph = .62 + (t - TK) * 2.15; w = walk(ph, 34, 16, 8, 60); return BX - .46 - 2.0 * (TK - t) * 1.0, pose(w) | dict(lean=17), 0
    u = (t - TK) / .16; a = clamp((t - TK + .14) / .14); s_ = ease(clamp(u)); d = ease((t - .74) / .30)
    kick = (-30 + 60 * a, -9, 22 - 14 * math.sin(math.pi * a) - 6 * a, 30 - 45 * a) if u < 0 else (30 + 22 * s_, -9, 16 + 46 * s_, -15 - 50 * s_); rest = (14, -11, 0, 0); f = tuple(kick[i] + (rest[i] - kick[i]) * d for i in range(4))
    return BX - .46 - .28 * (1 - a), dict(hip=(-2 + 4 * a - 6 * s_ * (1 - d), 0, 60 + 5 * s_ * (1 - d)), feet=((-2, 9, 0, 0), f), lean=17 - 30 * s_ * (1 - d) - 13 * d, twist=12 * s_ * (1 - d)), d
def bird(t):
    """(x, y, z in m, turn in deg)"""
    u = clamp((t - TK) / (1.92 - TK), 0, 1.05); return BX - .02 + .42 * math.sin(2.7 * u) - .05 * u, Y - 2.62 * u ** .95, .10 + 2.22 * u - .98 * u * u, -372 * u ** .92
def draw(t):
    put('bs', busstop, -1.15, 5.6, 0, -90); put('bus', lambda F: bus(F, t), 1.7 + 1.5 * t + .9 * t * t, 7.6, 0, 0); leaves(t)
    x, p, d = runner(t); m = talk(T0 + t)['open']; oh = snap(t, .62, .14)
    def g(F):
        o = person(F, 'gary', **(dict(hands=((32 - 8 * d, 32, 140 - 46 * d + 5 * wave(t, 3.1) * (1 - d)), (4 - 10 * wave(t, 1.6) * (1 - oh) - 24 * ease((t - .26) / .16) * (1 - .6 * d), -31, 60)), palm=((1, -.2, 0), (0, 1, 0)), grip=(.05, .9), head=(-14 - 34 * oh, -4 - 14 * oh, 0), lid=0 if oh else .1, brow=1, smile=-.5, gaze=(-.4 * oh, .4 * oh), st=.3) | dress('gary') | p)); extra(F, 'gary', o); briefcase(F, Tr(*o['hold'][1]) @ Ry(12 * wave(t, 1.6)))
    put('gary', g, x, Y + .09, 0, 0)
    X, YY, Z, turn = bird(t); fl = snap(t, TK, .06); sq = math.exp(-10 * max(0, t - TK)) * fl
    def h(F): F.M = Tr(0, 0, 21) @ Rx(turn) @ Sc((1, 1 - .25 * sq, 1 + .22 * sq)) @ Tr(0, 0, -21); hero(F, .5, open=.85 * m, st=.05, head=((14 * snap(t, .12) - 14 * snap(t, .30)) * (1 - fl), 7 * fl, 0), feet=((-2, 7 + 2 * fl, -3 * fl), (6, -7 - 2 * fl, -3 * fl)), wings=None, puff=1 + .05 * sq)
    put('hero', h, X, YY, Z if fl else 0, -92, tilt=14 * ss(.9, 1.7, t))
    u = (t - TK) / .42
    if 0 < u < 1:                                                          # cartoon puff where the shoe met him
        def pf(F):
            for i in range(9): a = 2 * math.pi * i / 9 + .3; r = 8 + 34 * u ** .5; F.blob((r * math.cos(a), 0, r * math.sin(a) * .8), ((11 + 3 * (i % 3)) * (1 - u) ** .6,) * 3, '#ffffff', 2, .05, seed=i)
        put('puff', pf, BX + .02, Y - .05, .22)
    for i in range(12):
        q = np.random.RandomState(i + 40); a, v, w = q.uniform(.3, 2.9), q.uniform(.5, 1.2), q.uniform(-1, 1); s = t - TK
        if s > 0: put('fe%d' % i, lambda F: pfeather(F, Rz(160 * w * s + 40 * i) @ Ry(60 * math.sin(3 * s + i)) @ Rx(50 + 40 * math.sin(4 * s + 2 * i)), .7), BX + .7 * v * math.cos(a) * (1 - math.exp(-3 * s)), Y - .15 - .3 * w * w * s, max(.04, .25 + 1.05 * v * math.sin(a) * (1 - math.exp(-3 * s)) - .22 * s * s))
def cam(t):
    k = ease((t - TK) / 1.05); X, YY, Z, _ = bird(max(t, TK)); at = A3((-.13, Y, .80)); dr = A3((X * .75 - .05, YY, Z + .20 + .02 * k)); c = A3((.08, -.62, .72 + .84 * k)); a, b = unit(at - c), unit(dr - c); v = a + (b - a) * .72 * k; aim(tuple(c), tuple(c + v * 2), 66 - 24 * k, None)
if __name__ == '__main__': import world as W; W.run(32, draw, cam, place='street', yaw=90, props=grey, fill=(1.5, -32, 26), sun=(1.0, 58, -30), strength=.75, expo=.15)
