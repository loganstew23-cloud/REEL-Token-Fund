"""36: He lay down, I do the crying. (T0 65.42) unc drops into the box on 'down' (.42), hero turns round and fountains on 'crying' (1.36)"""
from world import *; from kit_r6 import *
T0 = 65.42
def draw(t):
    fall = ease((t - .16) / .30) ** 1.4; hit = max(0, t - .46); b = math.exp(-hit * 7) * math.sin(hit * 24) * (t > .46); up = 1 - fall
    box(t, dip=5 * max(0, b) + 3 * fall)
    hx = fall; hands = tuple(tuple((1 - hx) * A3(a) + hx * A3(c)) for a, c in (((26, 13, 36), (28.5, -8, 85)), ((26, -13, 36), (31, 5, 80))))
    unc(t, up=max(0, up + .05 * b), st=.22, lie=30, lid=clamp(.1 + 1.1 * snap(t, .48, .1)), smile=.8 * (1 - snap(t, .6, .15)), hands=hands, palm=((-fall - .05, -.4 * fall, up), (-fall - .05, .4 * fall, up)), grip=(.12, .12), head=(0, 0, 2 * b), hip=(0, 0, 63 + .5 * wave(t, .3)), elbow=((-.1, 1, -.4), (-.1, -1, -.4)))
    cry = snap(t, 1.34, .08); sob = cry * abs(wave(t, 3.1)); inh = ease((t - 1.12) / .2) * (1 - cry)
    m = talk(T0 + t)['open']
    def f(F):
        yaw = 52 * snap(t, .20) * (1 - snap(t, .98)) + 14 * cry * wave(t, 1.5)
        o = hero(F, .56, pitch=-3 - 8 * inh - 7 * cry + 4 * sob, z=-1.0 * b, head=(yaw, 10 * snap(t, .42) * (1 - snap(t, .98)) - 12 * inh - 9 * cry + 8 * sob, 0), hx=(0, 2 * inh + 2.5 * sob), wings=(24 + 16 * sob, 24 + 16 * sob) if cry > .3 else None, lid=.36 + .5 * blink(t, .3, .9) + cry * (.20 + .14 * sob), st=.045, open=max(m, cry * (.55 + .35 * sob) * clamp((1.88 - t) / .1)))
        cry > .3 and jets(F, o['head'], t - 1.36)
    put('hero', f, *bp(-20, -10, 101), -66)
    for i, (x, y, who, c) in enumerate(((-1.35, 4.4, 'sister', 1), (-.62, 4.45, 'cousin', 0), (.10, 4.4, 'niece', 1), (.78, 4.42, 'mother', .8), (1.4, 4.45, 'deacon', 0))): sitter(t + 1.58, who, x, y, -90 + 4 * (i % 3) - 4, .45, .43 * i, name=f'm{i}', cry=c)
    row(4.42, 400)
def jets(F, H, t):
    """two fountains out of the eyes: thick arcs of drops, first drop leaves at t = 0"""
    for s in (1, -1):
        for i in range(34):                                                 # loose drops in three streams, no bead string
            u = (t + .05 - i / 36) / .40
            if not 0 < u < 1.5: continue
            R = lambda n: (math.sin(12.9 * i + 78.2 * n + 5 * s) * 43758.5) % 1 - .5
            p = (.74 + (.8 + .7 * R(1)) * u, s * (.70 + (1.7 + 1.5 * R(2)) * u), .20 + (2.7 + 1.3 * R(3)) * u - 2.7 * u * u); r = (.75 + .9 * (R(4) + .5)) * min(1, .5 + 2 * u); F.blob(ap(H, p), (r, r, r * 1.4), ('#4fb0ff', '#7cc8ff')[i % 2], 1, .02, mat='wet')
def cam(t): k = t / 1.92; q = ease((t - .80) / .72); aim((-.02 + .04 * k, .30 + .12 * k, 1.78 - .05 * k), (.155 - .235 * q, 2.2, 1.215 + .045 * q), 63 + 4 * k + 17 * q, 1.95, 4.5)
if __name__ == '__main__': import world as W; W.run(36, draw, cam, place='church3', fill=(1.1, -32, 26), sun=(1.6, 45, -40), strength=.6)
