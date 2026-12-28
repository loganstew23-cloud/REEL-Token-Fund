"""32: It was Kevin (T0 65.33). From below: Kevin on the hat, he leans over the edge and looks down, not sorry"""
from kit_r6 import *
T0 = 65.33
def cam(t): k = t / 1.17; aim((.30 - .03 * k, 1.36 + .03 * k, 1.74), (.045, 2.22, 2.275 + .01 * k), 66 + 4 * k, .93, 8)
def draw(t):
    m = talk(T0 + t)['open']; monument(); g = {}; a = snap(t, .13); b = snap(t, .43, .1)
    def f(F): g['o'] = boss(F, wipe=1, pitch=-2, head=(-4, -20 + 1.5 * wave(t, .8), -4), gaze=(.1, 1.3), lid=.2 + .9 * blink(t, .85), open=m)
    put('hero', f, *MAYOR_AT)
    kev(t, g["o"], feet=((-3, 4.5, 0), (0, -4.5, 0)), pitch=-6 + 16 * b, puff=1 + .07 * b, tail=-10 * b, head=(-62 + 40 * a - 4 * b, 4 + 8 * a + 26 * b, 0 + 14 * b), hx=(3 * b, -5 * b), lid=.44 - .10 * b + .9 * blink(t, .30) + .55 * ease((t - .72) / .1) * (1 - ease((t - .92) / .1)))
    for i in range(2): put('fly', lambda F: pigeon(F, .4, wings=(50 * wave(t, 4.2, i * .3),) * 2, legs=False, st=.12), -1.6 + 1.4 * t + .5 * i, 7.5 + .5 * i, 5.2 + .25 * i, 8)
if __name__ == '__main__': import world as W; W.run(32, draw, cam)
