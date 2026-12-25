"""03: I'm THINKING this, bro (.3-.95). I can't even say it (1.56-2.4)"""
import world as W; from world import *; from kit_p1 import *
C, A, L = (.42, -.38, 1.27), (-.98, 2.6, 1.235), 112; YAW = 18; Lc = (-.165, 1.18, BZ)
X = lambda f, y: on_screen(f, y, C, A, L)
def draw(t):
    p = ease((t - 1.5) / .5) * (1 - ease((t - 2.12) / .16)); tr = p * shiv(t, 11.5); us = 1 - pop(t, .95, .1, .25, .1)       # one look back at the noise
    nod = 7 * pop(t, .34, .08, .06, .12) + 5 * pop(t, .72, .08, .06, .12)
    H = icebird(t, x=Lc[0], y=Lc[1], flip=True, yaw=YAW, us=.95 * us, k=.7 + .5 * p, h=nod - 10 * p + 2.4 * tr + 8 * pop(t, 2.14, .06, .05, .2), lid=.32 - .25 * p + .32 * snap(t, 2.42, .16) + .6 * blink(t, .2), puff=1.13 + .10 * p, over=lambda F, q: (cheek(F, 1.0 * p + .05 * tr), heap(F, 1, .5 * q)))
    beakice(H, .8, Lc, YAW)
    n = hpt(H, (25, -59), Lc, d=.06, yaw=YAW); breath('pf', t, *n, 2.14, -1, .026, .85)
    x = X(.64 - .46 * t, 4.7); slider(t, x, 4.7, yaw=YAW, dx=.66)
    snowcap('cap', -.23, 1.24, .795, .44, .34, .045); flakes(t)
def cam(t): aim((C[0] - .015 * t, C[1] + .03 * t, C[2]), A, L, 1.68, 14)
if __name__ == '__main__': W.run(3, draw, cam, box=(-.23, 1.24))
