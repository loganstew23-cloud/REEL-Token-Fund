"""28: So I stood there, real still, for six years. Time lapse: days, passers-by, leaves, snow, a cobweb. Camera and bird stand still, only his eye moves (T0 56.00)"""
from kit_r5 import *
T0 = 56.0; DAYS = 3 / 3.5; SN = '#f2f6ff'
def cam(t): aim((-.14, -.30, 1.66), (.0, 2.35, 1.775), 127, 2.70, 6.5)
RUN = [('lady', -.25, 4.2, 1, 2.9, {}), ('teen', -.05, 5.2, -1, 3.2, dict(hat=beanie)), ('jogger', .28, 4.0, -1, 3.9, {}), ('oldman', .55, 5.6, 1, 2.8, {}), ('poopman', .85, 4.5, -1, 3.1, {}), ('auntie', 1.10, 5.0, 1, 2.9, dict(hat=church_hat)), ('tourist', 1.45, 4.1, 1, 3.3, {}), ('cop', 1.75, 5.4, -1, 3.0, dict(hat=police_cap)), ('lady', 2.05, 4.4, -1, 3.2, {}), ('gran', 2.30, 5.2, 1, 2.8, {}), ('teen', 2.60, 4.1, 1, 3.4, dict(hat=beanie)), ('jogger', 2.80, 5.6, -1, 3.8, {}), ('staff', 3.05, 4.4, 1, 3.0, {})]
q = np.random.RandomState(12); LEAF = [(.80 + 1.05 * q.rand(), q.uniform(-1.3, -.4), q.uniform(1.7, 3.6), q.uniform(2.1, 3.1), q.uniform(2.4, 4.4), q.uniform(0, 6), ('#e8842a', '#d9b02a', '#c8482a', '#b8662a')[i % 4]) for i in range(64)]; FLAKE = [(1.60 + 1.05 * q.rand(), q.uniform(-1.0, 1.0), q.uniform(1.2, 4.6), q.uniform(0, 6), q.uniform(.7, 1.35)) for i in range(320)]
def draw(t):
    cold = ease((t - 1.7) / .35) * (1 - ease((t - 2.75) / .4)); fall = ease((t - .75) / .3) * (1 - ease((t - 1.6) / .4)); daylight(t * DAYS, (1 + .06 * fall - .10 * cold, 1 - .02 * fall - .02 * cold, 1 - .12 * fall + .10 * cold)); monument(); got = {}
    snow = ease((t - 1.80) / .85) ** .8; melt = ease((t - 2.85) / .45); off = clamp((t - 2.72) / .30); s_ = snow * (1 - melt)
    look = -.9 * snap(t, .10) + 1.8 * ease((t - .40) / .3) - 1.7 * ease((t - .85) / .25) + 1.0 * ease((t - 1.35) / .25) - .7 * ease((t - 1.95) / .2) + 1.3 * ease((t - 2.86) / .16); lup = .8 * snap(t, 1.2) * (1 - snap(t, 1.62)) + .9 * snap(t, 2.2) * (1 - snap(t, 2.8)) - .9 * snap(t, 2.80)
    def f(F):
        o = mayor(F, painted=1, head=(0, 0, 0), gaze=(look, lup), lid=.36 - .10 * snap(t, 2.80) + .9 * blink(t, .72, 1.75, 2.62), st=.045); H, B = o['head'], o['body']; hat = H @ Tr(-.16, 0, .80) @ Ry(-7) @ Sc(.073); got['web'] = [ap(B, (6, 20.5, 12)), ap(hat, (3, 9.6, .4)), ap(H, (.1, .62, -.75))]; got['low'] = [ap(B, (2, 19.5, -7)), (6, 18.6, .3), (9, 4.5, .3)]; got['beak'] = ap(H, (1.95, 0, -.2))
        if s_ > .02:
            F.blob((-6, 0, 17), (19 * s_ ** .4, 13 * s_ ** .4, 5.5 * s_), SN, 3, .05, B, seed=4); R = 8.1; F.tube([(R * math.cos(a), R * math.sin(a), 1.0) for a in np.linspace(0, 2 * math.pi, 21)], 1.7 * s_, SN, 7, M=hat, lump=.10, side=(0, 0, 1), ends=False); F.blob((1, 0, .2), (18 * s_ ** .4, 18 * s_ ** .4, 3.0 * s_), SN, 3, .06, seed=6)
        if snow > .02 and off < 1:
            k = 1 - .15 * off; F.blob((0, 0, 0), (6.6 * snow ** .35 * k, 6.6 * snow ** .35 * k, 9.5 * snow * k), SN, 3, .06, Tr(*(ap(hat, (0, 0, 13.0)) + [17 * ease(off * 2.2), 0, 1.2 * math.sin(math.pi * min(1, off * 1.6)) - 60 * max(0, off - .22) ** 2])) @ Ry(100 * off) @ Sc(.55), seed=9)
    put('hero', f, *MAYOR_AT); G = lambda p: wpt(p, *MAYOR_AT) * 100
    def extra(F):
        g = clamp((t - 2.05) / 1.0)
        if g > .02: a, b, c = map(G, got['web']); web(F, a, b, c, clamp(1.4 * g - .4), 5, 6, .08); a, b, c = map(G, got['low']); web(F, a, b, c, clamp(1.35 * g), 8, 8, .09)
        sp = t - 2.98
        if sp > 0: a = G(got['beak']) + [0, -.4, -.6]; d = 13.0 * ease(sp / .30) - 4.5 * ease((sp - .32) / .18); e = a - [.8 * wave(t, 1.3) * d / 13, 0, d]; F.tube([a, e], .09, '#ffffff', 4, lump=0, mat='horn'); F.M = Tr(*e) @ Rz(-90); spider(F, (0, 0, 0), t, 1.25); F.M = np.eye(4)
        for t0, x, y, z, v, p, col in LEAF:
            u = t - t0
            if 0 < u < 1.0: P_ = A3((x + 1.7 * v * .55 * u + .10 * math.sin(7 * u + p), y, z - 1.35 * u + .09 * math.sin(9 * u + 2 * p))) * 100; k = min(1, u / .08, (1.0 - u) / .08); leaf(F, P_, 4.6 * k, 260 * u + 60 * p, 60 * math.sin(8 * u + p), col, 1)
        for t0, x, y, p, r in FLAKE:
            u = t - t0
            if 0 < u < .75: k = min(1, u / .06, (.75 - u) / .06); F.blob(A3((x + .25 * u + .05 * math.sin(8 * u + p), y, 2.75 - 2.3 * u)) * 100, (.62 * r * k, .62 * r * k, .66 * r * k), SN, 1, .05)
    F = Fig(); extra(F)
    if F.P: F.build('extra', (0, 0, 0), .01)
    for i, (who, t0, y, d, v, kw) in enumerate(RUN):
        u = t - t0; x0 = -(1.0 + .16 * (y - 4)) * d * 1.05
        if -.05 < u and abs(x0 + d * v * u) < 1.35: stroll(u, who, x0, y, 0 if d > 0 else 180, v, p=.17 * i, name=f'{who}{i}', st=.45, **kw)
if __name__ == '__main__': import world as W; W.run(28, draw, cam, props=tint_world)
