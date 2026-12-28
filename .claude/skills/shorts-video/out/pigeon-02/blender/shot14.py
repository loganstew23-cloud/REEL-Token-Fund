"""14: Damn (.2). He was young (.8-1.2)"""
import world as W; from world import *; from kit_p3 import *
SZ = .44
@primed(0, 1)
def draw(t):
    after(t)
    b = snap(t, .22, .16); pk = pop(t, .92, .10, .30, .12)                 # he peeks at her
    winged(hero, -.35, 1.18, SZ, wing=HEART(-16 + 16 * snap(t, .05, .2) + 1.5 * wave(t, .6)), turn=.95, head=4 + 24 * b - 12 * pk, gaze=(.7, .8 - .9 * pk), lid=.34 + .3 * b - .3 * pk + .3 * blink(t, .75), bob=1.5 * b, puff=1 + .02 * wave(t, .6))
    d = abs(wave(t, 1.5, .1)); winged(denise, .23, 1.28, SZ, .39, wing=EYE(1, -5 * d), cloth='#ff4f9a', fy=False, flip=True, turn=.95, head=10 + 5 * d + 3 * wave(t, 3), gaze=(.3, .9), lid=.45 + .3 * d, bob=1.2 * d)
C, A, L = (-.04, -.7, 1.50), (-.05, 3.3, .62), 110
def cam(t): k = t / 1.75; aim(C, (A[0], A[1], A[2]), L + 5 * k, 1.95, 7)
if __name__ == '__main__': W.run(14, draw, cam, props=lambda: flat_shop(z=SZ))
