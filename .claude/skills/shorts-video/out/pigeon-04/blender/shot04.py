"""04: bro, you been in there the whole time?" (T0 6.92). Hero's face, huge, eye wide open; he looks and knocks between his own feet, then back at us on "whole time" """
from kit_r1 import *
T0 = 6.92
def dip(t): return snap(t, .92, .14) * (1 - snap(t, 1.36, .13))
def cam(t): k = t / 2.58; d = ease((t - .88) / .24) * (1 - ease((t - 1.32) / .24)); aim((.30 - .05 * k, .95 + .05 * k, 1.80), (.05 + .02 * d, 2.2, 2.41 - .17 * d), 148 + 10 * k - 12 * d, 1.42, 9)
def bg(t):
    for i in range(3): put('fly', lambda F: pigeon(F, .4, z=0, wings=(50 * wave(t, 4.2, i * .3),) * 2, legs=False, st=.12), -1.6 + 1.2 * t + .55 * i, 8.2 + .5 * i, 3.9 + .25 * i + .15 * t, 8)
def draw(t):
    bg(t); base(*MAN[:2], 0, MAN[3]); d = dip(t); kn = max(0, math.sin(2 * math.pi * (t - 1.04) / .16)) * (1.04 < t < 1.36); w = snap(t, .05, .08); big = snap(t, 1.40, .1); got = {}
    head = (0, -7 - 1.2 * kn, 0); hip = (0, 0, 62.5 + .25 * wave(t, .45))
    def f(F):
        o = statue(F, t, st=.22, hip=hip, head=head, lid=.08 + .9 * max(kn, blink(t, 2.0)), gaze=(0, .9), brow=.6, wipe=SKIN, hands=((3, 23, 72), (24, -19, 98)), palm=((0, -1, .2), (-1, 0, .001)), elbow=((-.3, 1, 0), (.25, -1, -.55)), grip=(.5, .2)); got['p'] = on_head(o, -.5, 12.9)
        crumbs(F, t, 1.08, ap(o['head'], (4, 0, 13)), 6, 3, 40, .8); crumbs(F, t, 1.24, ap(o['head'], (4, 0, 13)), 6, 5, 40, .8)
    put('man', f, *MAN); p = wpt(got['p'], *MAN); m = talk(T0 + t)['open']; tilt = -13 * snap(t, .42) * (1 - d) * (1 - big) + 15 * snap(t, 1.86) * big
    put('hero', lambda F: hero(F, .5, z=1.5 * big, pitch=-3 + 46 * d + 1.0 * wave(t, 1.0) - 3 * big, head=(-52 + 46 * d + 6 * snap(t, 2.2), 14 + 78 * d + 14 * kn - 5 * m, tilt), hx=(2 - 22 * d, -46 * d - 7 * kn + 3 * big + 1.5 * m), tail=16 * d, lid=.36 - .33 * w * (1 - .6 * d) - .06 * big + .95 * max(blink(t, .62), blink(t, 2.12)), gaze=(0, -.3 * (1 - big)), feet=((-2, 10, 0), (4, -10, 0)), st=.045, open=m), p[0], p[1], p[2] - .012, -24)
if __name__ == '__main__': import world as W; W.run(4, draw, cam)
