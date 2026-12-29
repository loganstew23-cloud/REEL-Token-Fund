"""08: nobody touching it. Shit, I'd cry too. (T0 14.92). Hero rises behind the table, looks left and right at nine untouched pans, one fat tear"""
from kit_r2 import *
T0 = 14.9167; HX, HY = .04, 2.93
def cam(t): k = t / 2.9; z = ease((t - 1.35) / .8); aim((.16 - .16 * k, 1.52, 1.17 - .02 * k), (.03 + .02 * z, 2.8, .945 + .035 * z), 84 + 6 * k + 34 * z, 1.36, 5.6)
def draw(t):
    m = talk(T0 + t)['open']; put('tab', lambda F: (table(F), nine(F), [vapour(F, (-34 + 34 * (i // 3), -70 + 70 * (i % 3) + dy, 87), t + .4 * i + dy, i + dy) for i in range(9) for dy in (-13, 9)]), 0, 2.3, 0, 90)
    up = ease((t + .1) / .3); dn = snap(t, 1.36); cry = snap(t, 1.96)
    yaw = 30 * snap(t, .5) - 62 * snap(t, .82) + 32 * snap(t, 1.3) - 8 * cry; z = 47 + 24 * up + 1.0 * math.sin(math.pi * clamp((t - .2) / .3)) + .4 * wave(t, .8)
    def g(F):
        o = hero(F, .56, pitch=-2, head=(yaw, 7 + 5 * dn - 4 * m - 5 * cry, 7 * snap(t, .82) - 7 * snap(t, 1.3) + 9 * snap(t, 2.3)), hx=(2 * dn, 0), gaze=(0, -.5 + .5 * dn), lid=.36 - .1 * snap(t, .5) + .1 * snap(t, 1.3) + .14 * cry + .9 * blink(t, .7, 1.45), st=.045, legs=False, wings=None, open=m)
        if cry > .2:                                                       # one fat tear: swells at the eye, runs down, falls into the pan
            for u0, s, k in ((1.90, 1, 1.0),):
                u = clamp((t - u0) / .16); d = clamp((t - u0 - .16) / .46); f = max(0, t - u0 - .62); p = ap(o['head'], (.62 + .10 * d, s * (.62 + .10 * d), -.02 - .75 * d)); p = p + A3((2.2 * d, 0, -490 * f * f)); r = 2.3 * u * k
                F.tube([p + [0, 0, r * 1.7], p + [0, 0, r * .8], p], (.25 * r, .75 * r, r), '#8fd6ff', 12, lump=0, mat='wet')
    put('hero', g, HX, HY, z / 100, -96)
if __name__ == '__main__': import world as W; W.run(8, draw, cam, place='food', fill=(1.6, -32, 26), strength=.75)
