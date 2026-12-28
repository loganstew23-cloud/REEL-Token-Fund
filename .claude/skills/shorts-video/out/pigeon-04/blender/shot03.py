"""03: looked at me, and said, "Bro (T0 4.83). He tilts his head up, the bird hangs his head down over the brow: eye to eye. The stone mouth says BRO"""
from kit_r1 import *
T0 = 4.83
def cam(t): k = ease(t / 2.08); aim((-.92 + .06 * k, .92, 1.72 + .03 * k), (-.005, 2.18, 1.915 + .01 * k), 98 + 9 * k, 1.56, 8)
def bg(t):
    stroll(t, 'lady', .1, 6.6, 12, .9, p=.3); stander(t, 'teen', 2.6, 6.4, 215, hat=beanie); stroll(t, 'gran', 3.6, 8.0, 190, .6, p=.6); birds(t, 1.9, 5.6, 5, seed=4)
def draw(t):
    bg(t); base(*MAN[:2], 0, MAN[3]); u = snap(t, .24, .26); br = ease((t - 1.30) / .07) * (1 - .0 * t); o_ = ease((t - 1.36) / .10) * (1 - ease((t - 1.62) / .28)); puck = ease((t - 1.33) / .10) * (1 - ease((t - 1.80) / .2)); nod = math.sin(math.pi * clamp((t - 1.32) / .34))
    head = (6 * snap(t, .8, .2) - 6 * snap(t, 1.3, .1), -21 * u - 5 * nod, 5 * snap(t, .8, .2) - 7 * snap(t, 1.32, .14)); hip = (0, 0, 62.5 + .25 * wave(t, .45)); got = {}
    def f(F):
        o = statue(F, t, st=.2, hip=hip, head=head, lid=.10 + .85 * max(blink(t, .62), blink(t, 1.98)), brow=.5 * u + .5 * br, gaze=(-.1, .55 * u + .2), open=.75 * o_, round=.9 * puck, hands=((3, 23, 72), (31 - 7 * snap(t, .3, .5), -19, 104 - 6 * snap(t, .3, .5))), palm=((0, -1, .2), (-1, 0, .001)), elbow=((-.3, 1, 0), (.25, -1, -.55)), grip=(.5, .2), wipe=SKIN)
        crumbs(F, t, .30, ap(o['head'], (-1, -6, -10)), 10, 4, r=1.1); crumbs(F, t, 1.36, ap(o['head'], (9, -2, -7)), 7, 8, r=.9); got['p'] = on_head(o, -1.5, 12.9)
    put('man', f, *MAN); p = wpt(got['p'], *MAN); d = .5 + .5 * snap(t, .10); back = snap(t, 1.40, .10); x = T0 + t; m = talk(x)['open'] * (t < 1.24)
    put('hero', lambda F: hero(F, .5, pitch=24 * d - 10 * back + 1.0 * wave(t, 1.1), head=(-14 * snap(t, .62) + 14 * snap(t, 1.0), 20 + 42 * d - 16 * back, 16 * snap(t, .62) - 16 * snap(t, 1.0)), hx=(8 * d - 9 * back, -31 * d + 19 * back), tail=18 * d - 8 * back, lid=.36 - .36 * back + .8 * max(blink(t, .5), blink(t, 1.16)), feet=((-3, 7, 0), (5, -7, 0)), st=.05, open=m + .22 * back), p[0], p[1], p[2] - .012, -84)
if __name__ == '__main__': import world as W; W.run(3, draw, cam)
