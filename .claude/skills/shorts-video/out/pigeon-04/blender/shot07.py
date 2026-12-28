"""07: I thought it was more. (T0 14.33). Hero, a bit hurt: a small shrug with both wings, then he looks away"""
from kit_r1 import *
T0 = 14.33
def cam(t): k = t / 1.33; aim((-.62 + .05 * k, .86, 1.80), (.0, 2.2, 2.37 + .008 * k), 136 + 8 * k, 1.60, 7)
def bg(t):
    for i in range(3): put('fly', lambda F: pigeon(F, .4, wings=(50 * wave(t, 4.2, i * .3),) * 2, legs=False, st=.12), 5.2 - 1.6 * t + .6 * i, 7.2 + .5 * i, 4.0 + .25 * i, 176)
def draw(t):
    bg(t); base(*MAN[:2], 0, MAN[3]); s = ease((t - .30) / .16) * (1 - ease((t - .98) / .16)); hip = (0, 0, 62.5 + .25 * wave(t, .45)); got = {}; m = talk(T0 + t)['open']; sad = snap(t, .06)
    def f(F): o = statue(F, t, st=.24, hip=hip, head=(0, -8, 3 * wave(t, .5)), lid=.1 + .85 * blink(t, .8), brow=.9, gaze=(0, 1.0), wipe=SKIN, hands=((3, 23, 72), (24, -19, 98)), palm=((0, -1, .2), (-1, 0, .001)), elbow=((-.3, 1, 0), (.25, -1, -.55)), grip=(.5, .2)); got['p'] = on_head(o, 0, 12.9)
    put('man', f, *MAN); p = wpt(got['p'], *MAN); a = -72 + 52 * s
    put('hero', lambda F: hero(F, .5, z=2.5 * s, pitch=-2 + 1.0 * wave(t, 1.0), wings=(a, a - 4) if .28 < t < 1.16 else None, puff=1 + .05 * s, head=(-20 + 40 * snap(t, 1.10), 14 - 5 * m + 6 * sad * (1 - s) + 10 * snap(t, 1.10), 15 * snap(t, .24) - 24 * snap(t, .62)), hx=(-3 * s, -7 * s + 1.5 * m - 4 * snap(t, 1.1)), lid=.36 + .12 * sad - .12 * s + .8 * blink(t, .52), gaze=(0, -.2 * sad), feet=((-3, 7, 0), (5, -7, 0)), st=.045, open=m), p[0], p[1], p[2] - .012, -92)
if __name__ == '__main__': import world as W; W.run(7, draw, cam)
