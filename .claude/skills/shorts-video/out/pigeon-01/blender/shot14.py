"""14: He still look hungry (.8)"""
from kit_q4 import *
Y = 2.75; K = (.20, 1.42); PX = 9.35
A = dict(kim=(6, -14), dre=(9, 13)); H0 = {w: solve(K, h, f, *A[w], PX) for w, h, f in (('kim', 1.66, False), ('dre', 1.78, True))}; FEET = dict(kim=(-.03, -.19), dre=(.41, .63))
def draw(t):
    st = ease(t / .13); of = ease((t - .13) / .16); a, b = A['kim']; go = ease((t - .42) / .75); sm = wave(t, 3.2) * go * (1 - ease((t - 1.2) / .15)); hx, bob = H0['kim']
    kisser('kim', hx - .05 * of - .035 * go, Y - .03, 1.66, False, a - 11 * of - 8 * go, b + 14 * of + 5 * go, bob + 1.5 * go, PX + 1.1 * st * (1 - of) - 2.3 * of, FEET['kim'], fat=1.1, push=7, armF=66 - 34 * of + 26 * go, elbF=-52 - 6 * of + 30 * go, wrF=-10 - 50 * of, armB=80 - 40 * of, elbB=-45 - 40 * of, lid=1 - ease((t - .15) / .1), eye=1.12, gaze=(1.2, 0), brow=.9 + .5 * go, smile=.2 - 1.0 * go, blush=1)
    a, b = A['dre']; hx, bob = H0['dre']; back = pop(t, .13, .12, .06, .3)
    kisser('dre', hx + .03 * back - .055 * go, Y + .03, 1.78, True, a - 9 * back + 11 * go, b - 3 * back - 15 * go + 1.5 * sm, bob + 1.2 * go, PX + 1.1 * st * (1 - of) + 1.2 * go + .5 * sm, FEET['dre'], fat=1.3, push=13, armF=34 + 18 * go, elbF=-56 + 4 * go, wrF=0, armB=30 + 30 * go, elbB=-60, lid=1 - ease((t - .2) / .1), eye=1 + .5 * ease((t - .2) / .2), gaze=(1.3, 0), brow=1.2, smile=.2, blush=1)
    burst(K[0], Y - .25, K[1], .9, (t - .12) / .3)
    s = snap(t, .2); u = snap(t, .82); bird(-.385, 1.22, .80, yaw=-6, head=-26 + 12 * s + 18 * u, gaze=(1 - 1.0 * u, -.5 + .6 * u), lid=.32 - .2 * s * (1 - u) + .65 * blink(t, 1.18), puff=1 + .03 * pop(t, .13, .06, .05, .2))
def cam(t): aim((.0 + .02 * t, -.1 + .05 * t, 1.42), (-.01, Y, 1.10), 57, 2.75, 8)
if __name__ == '__main__': W.run(14, draw, cam, box=(-.37, 1.28))
