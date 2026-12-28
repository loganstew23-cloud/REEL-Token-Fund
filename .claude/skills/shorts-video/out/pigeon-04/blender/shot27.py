"""27: 'Save your money, I'll stand there my damn self': he knocks the ugly statue off the column, the sculptor catches it, he takes its place (T0 52.92)"""
from kit_r5 import *
from p3_r5 import birdwalk
T0 = 52.92; S = (-.36, 3.10, 0, -80); HIT = .86; CAT = 1.36
A0 = A3((-.148, 2.33, COL_TOP)); POSE = dict(hip=(0, 0, 62.5), lean=4, head=(4, -6, 0)); A1 = wpt(on_head(person(Fig(), 'sculptor', st=.6, **POSE), 2.5, 12.2), *S)
def cam(t): k = ease(t / 2.9); aim((.10 - .12 * k, .10, 1.74), (-.05 - .01 * k, 2.35, 1.735 + .015 * k), 96 + 13 * k, 2.25, 7)
def draw(t):
    x = T0 + t; m = talk(x)['open']; monument()
    air = clamp((t - .0) / .36); hop = ease((t - 1.52) / .26); X = .10 * (1 - hop); land = math.exp(-max(0, t - .36) * 9) * (t > .36)
    p = A3((X + .34 * (1 - air) ** 1.4, 2.35 - .22 * (1 - air), COL_TOP + .16 * (1 - air) ** 1.2 + .035 * math.sin(math.pi * hop)))
    if t < .40: w = 62 * math.cos(2 * math.pi * t / .19) + 8; w = w * (1 - ease((t - .30) / .1)) - 74 * ease((t - .30) / .1)
    sw = ease((t - .74) / .13); wv = 13 * math.sin(2 * math.pi * (t - .98) / .24) * ease((t - .98) / .06) * (1 - ease((t - 1.40) / .08)); shut = ease((t - 1.42) / .14); wg = -78 + 92 * sw + wv - 92 * shut
    look = -62 * snap(t, .20) * (1 - snap(t, 1.04)) - 24 * snap(t, 1.24) * (1 - snap(t, 1.5)); proud = ease((t - 2.40) / .16); down = snap(t, 1.86) * (1 - snap(t, 2.14))
    K = dict(pitch=-3 * proud + 5 * land + .7 * wave(t, 1.1), z=-3.5 * land + 1.5 * proud, puff=1 + .07 * proud, head=(look - 4 * proud + 8 * down, 3 - 5 * m + 12 * snap(t, .20) * (1 - snap(t, 1.04)) + 24 * down - 4 * proud, -5 * snap(t, 1.5) + 5 * snap(t, 2.4)), hx=(0, 1.2 * m + 2.5 * proud), tip=3 * land, lid=.36 + .10 * snap(t, 2.5) + .9 * blink(t, 1.06, 2.2), open=m, st=.045, tail=-8 * land)
    if t < .40: g = lambda F: mayor(F, wings=(w, w), **K)
    elif .60 < t < 1.55: g = lambda F: onewing(F, 1, wg, **K)
    else: g = lambda F: mayor(F, **K)
    put('hero', g, *p, -84)
    u = clamp((t - HIT) / (CAT - HIT)); T = CAT - HIT; q = A0 + (A1 - A0) * u + A3((0, 0, .5 * 9.8 * T * T * u * (1 - u)))
    def sc(F):
        v = max(0, t - CAT); j = math.exp(-v * 9) * (v > 0); r = ease((t - .84) / .2); b = ease((t - 1.62) / .3); wob = math.exp(-v * 2.2) * math.sin(v * 17) * (v > 0); calm = 1 - ease((t - .7) / .15) * (1 - ease((t - 2.2) / .5))
        H = [A3((18, 20 * s, 84)) * (1 - r) + A3((16, 40 * s, 112 + 4 * wob * s)) * r * (1 - b) + A3((18, 22 * s, 82)) * r * b for s in (1, -1)]
        o = person(F, 'sculptor', hip=(0, 1.2 * wave(t, .4) * calm, 62.5 - 2.6 * j), lean=4, twist=3 * wave(t, .3) * calm, hands=H, palm=((0, -.4, .9), (0, .4, .9)), grip=(.3, .3), head=(4, -6 + 3 * j, 3 * wob), lid=.04 + .9 * blink(t, .5, 1.40, 2.3), brow=1.2 * r, smile=1.0 - .9 * r + 1.2 * r * ease((t - 2.2) / .2), gaze=(.4 - .4 * r - .25 * snap(t, 2.2), .1 + .8 * r - .6 * snap(t, 2.2)), st=.26)
        if u >= 1: sculpture(F, o['head'] @ Tr(2.5, 0, 12.2) @ Sc(1 / 1.95) @ Ry(6) @ Rx(7 * wob))
    put('sculptor', sc, *S)
    if u < 1: c = 14; put('ugly', lambda F: sculpture(F, Tr(0, 0, c) @ Rx(-360 * u) @ Tr(0, 0, -c)), *q, -62 - 18 * u)
    stroll(t, 'lady', 1.9, 6.4, 184, .8, p=.3); stander(t, 'tourist', .85, 5.4, 100, p=.2); stroll(t, 'jogger', -2.6, 8.2, 4, 1.7, p=.6); birds(t, .3, 7.5, 3, seed=6)
if __name__ == '__main__': import world as W; W.run(27, draw, cam)
