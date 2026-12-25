"""06: So I'm out (.1-.4). Straight up; the snow heap stays in the air for a moment, thinks about it, and drops on the empty box."""
import world as W; from world import *; from kit_p2 import *; from kit_p1 import frozen_man
PX, PY, PZ = -.29, 1.18, .845; GO = .13; DR = .46; HIT = DR + math.sqrt(2 * (.52 - .02) / 9.8) * .72
def draw(t):
    snow(t, box=((-3.5, 3.5), (1.7, 9), (0, 5))); u = t - GO
    snowcap('cap', -.23, 1.24, .795, .44, .34, .045); snowcap('lampcap', 1.84, 5.0, 4.36, .5, .5, .1)
    up_ = ease((t - .17) / .3); frozen_man(t, (-1, .3 - 1.3 * up_), x=.50, y=3.5)
    hx = PX + .115
    if u < 0:                                                                               # shivers, one look at us, ducks
        d = ease(t / GO); sh = .004 * math.sin(2 * math.pi * 13 * t)
        hero2(PX + sh, PY, PZ, bob=9 * d, puff=1.05 - .10 * d, head=-10 + 8 * d, turn=.55, gaze=(.3, .1), lid=.42, key='h0', over=icicles); heap('heap', hx - .02 + sh, PY - .02, 1.450 - .038 * d)
    else:
        z = PZ + 1.2 * u + 15 * u * u
        if z < 2.6: hero2(PX, PY, z, up=1 - 2 * ease(u / .09) + 2 * ease((u - .13) / .1), rot=-34 * ease(u / .08), head=-22, turn=1, gaze=(.4, -1), lid=.12, key='h1', legs=True, over=icicles)
        w = min(u, DR - GO)
        if t < HIT:                                                                         # his snow did not get the news
            v = max(0, t - DR); k = 1 + .5 * v; heap('heap', hx - .02, PY - .02, 1.450 + .05 * ease(u / .10) - .03 * ease((t - .36) / .12) - 7.5 * v * v, 1.0, 1 + 1.0 * v)
        else: h = t - HIT; j = 1 + .5 * math.exp(-16 * h); heap('heap', hx - .03, PY - .02, PZ - .012, 1.05 * j, 1 / j)
        rr = np.random.RandomState(4)                                                       # lumps burst off him
        for n in range(15):
            a, b, c, e = rr.rand(4); X = PX + .05 + (a - .5) * 2.6 * u * (1 - .5 * u); Z = PZ + .05 + .5 * b + (1.7 * c + .7) * u - 4.9 * u * u; lump(f'lp{n}', X, PY - .12 - .5 * e * u, max(-.05, Z), .009 + .018 * e * e, n)
        for n in range(6): s_ = 1 - math.exp(-5 * u); cloud(f'pf{n}', PX + (-.34 + .13 * n) * s_ * 1.2, PY - .05 - .02 * (n % 2), PZ + .03 + (.16 * (n % 3)) * s_, .05 + .16 * s_, .55 * ease(u / .05) * (1 - ease(u / .5)), (.95, .97, 1), n)
        if t > HIT:
            h = t - HIT
            for n in range(9): a = rr.rand(); X = hx + (n - 4) * .16 * (.5 + a) * h * 3; lump(f'ld{n}', X, PY - .15, PZ + (.9 + 1.0 * a) * h - 4.9 * h * h, .012 + .008 * a, n)
        f = max(0, u - .05); fz = 1.93 - .30 * f - .30 * f * f; feather2(PX - .13 + .13 * math.sin(5.2 * f), PY - .10, fz, 38 * math.cos(5.2 * f) + 10, key='fe') if u > .1 else None
def cam(t): aim((-.06, -.32, 1.32 + .02 * t), (-.20, 1.18, 1.215 + .02 * t), 60 - 1.0 * t, 1.55, 7)
if __name__ == '__main__': W.run(6, draw, cam, 'snow', lamp=(1.84, 5.0), box=(-.23, 1.24))
