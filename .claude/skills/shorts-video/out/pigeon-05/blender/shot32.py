"""32: Goddamn genius. (T0 58.75) hero nods, very moved, takes off a hat that is not there"""
from world import *; from kit_r6 import *
T0 = 58.75
def draw(t):
    box(); nod = 9 * max(0, wave(t, 2.3, -.02)) * (1 - snap(t, .6, .2)); bow = ease((t - .98) / .22)
    chew = .5 + .5 * wave(t, 2.2)
    unc(t, up=1, fork=0, st=.24, lid=.25 + .9 * blink(t, .4, 1.2), smile=.75 + .15 * chew, open=0, gaze=(-.5, .1), head=(-30 + 5 * wave(t, .5), 3 + 4 * max(0, wave(t, 1.1)), 4), hands=((34 + 2.5 * wave(t, 1.1), 13, 37), (24, -13, 38)), palm=((0, -.6, 1), (-.1, 0, 1)), grip=(.9, .15), f=lambda F, o: fork_(F, Tr(*o['hold'][0]) @ Rx(10 + 6 * wave(t, 1.1)) @ Ry(80) @ Tr(0, 0, 8) @ Rz(62), 1.7))
    tip = key(t, (.32, (-2, -28, -20)), (.44, (24, -34, 20)), (.60, (37, -13, 63)), (.72, (37, -13, 62)), (.88, (29, -25, 69)), (1.0, (27, -34, 52)), (1.17, (33, -9, 6)))
    g = snap(t, .30, .14)
    def f(F):
        o = hero_arm(F, .56, (None, tip if t > .30 else None), back=(-.6, -.5, -.6), pitch=1.0 * wave(t, 1.1) - 2 + 3 * bow, head=(-3 + 8 * snap(t, .5) * (1 - bow), nod + 15 * bow, 5 * snap(t, .6) - 5 * bow), hx=(0, -.12 * nod - 2.5 * bow), lid=.42 + .30 * bow + .5 * blink(t, .22, .78), gaze=(0, .2), st=.045, open=talk(T0 + t)['open'])
        u = clamp((t + .1) / 1.35); p = (.56 + .05 * u, -.70 - .10 * u, -.05 - .9 * u); F.blob(ap(o['head'], p), (1.1, 1.0, 1.7), '#9fdcff', 2, .02, mat='wet')
    put('hero', f, *bp(-17, -14, 101), -66)
def cam(t): k = t / 1.42; aim((-.16 + .05 * k, .62 + .10 * k, 1.60), (-.035, 2.09, 1.39), 90, 1.42, 4)
if __name__ == '__main__': import world as W; W.run(32, draw, cam)
