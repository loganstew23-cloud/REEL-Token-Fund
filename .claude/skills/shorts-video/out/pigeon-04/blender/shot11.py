"""11: like I did that shit. (T0 21.58) The hero looks behind himself; the two birds on the plinth look behind themselves too; he turns back to us, slowly narrows his eye on "shit" """
from kit_r2 import *
T0 = 21.58
def draw(t):
    x = T0 + t; m = talk(x)['open']; YH = -66
    b = snap(t, .74); a = snap(t, .10, .10) * .55 + snap(t, .26, .11) * .45; hy = -20 + (178 * a) * (1 - b); sh = snap(t, .90)
    put('hero', lambda F: hero(F, .5, head=(hy, -3 - 5 * m + 6 * snap(t, 1.10), 9 * snap(t, 1.02) - 4 * snap(t, .42) * (1 - b)), hx=(-3 * a * (1 - b) + 3 * sh, 3.0 * a * (1 - b)), pitch=-3 * a * (1 - b) + .8 * wave(t, 1), puff=1 + .05 * snap(t, .92) - .05 * snap(t, 1.2), tail=9 * snap(t, .12) - 9 * b, lid=.36 - .22 * a * (1 - b) + .20 * ease((t - .95) / .2) + .7 * blink(t, .80), gaze=(.0, 0), open=m, st=.045, feet=((-2, 7, 0), (5, -7, 0))), -.045, 1.20, 0, YH)
    base(*MAN[:2], 0, MAN[3])
    # the two on the empty plinth: at his look the first turns round, then the second, both find nobody
    for i, (px, py, yw, t1, t2, c) in enumerate(((.17, 2.18, -112, .46, 1.12, (.98, .9, .92)), (.365, 2.42, -128, .60, 1.22, (1.18, .92, .78)))):
        s1 = snap(t, t1) * (1 - snap(t, t2)); d = 1 if i else -1; put('pg', lambda F: pigeon(F, .44, head=(12 * d - 22 * d * snap(t, .2 + .1 * i) + 165 * d * s1, -4 * s1, 6 * d * snap(t, t2)), hx=(0, 2.5 * s1), pitch=1.2 * wave(t, .7, i * .4), lid=.30 - .2 * s1 + .9 * blink(t, .34 + .1 * i, 1.34), st=.075), px, py, .45, yw, cast=c)
    stroll(t, 'tourist', -.95, 5.0, 8, .7, p=.3); stroll(t, 'gran', 1.5, 6.4, 176, .6, p=.6)
def cam(t): k = ease(t / 1.42); z = ease((t - .74) / .14); aim((.0, -.42, .50), (.035, 1.20, .355 + .012 * z), 99 + 2 * k + 6 * z, 1.60, 3.4)
if __name__ == '__main__': import world as W; W.run(11, draw, cam)
