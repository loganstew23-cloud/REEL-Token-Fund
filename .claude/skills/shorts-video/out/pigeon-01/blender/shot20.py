"""It was Kevin! Kevin, and ten of my cousins! In one coat!"""
import world as W; from world import *; from kit_q6 import *
X, Y = 0, 3.3
# n, x, y offset, z, flip, time it pops out (None = there from the start), where it hides
STACK = [(0, .02, .00, .00, 0, None, 0), (1, .23, .05, .00, 0, 1.45, .02), (2, -.24, .05, .00, 1, 1.75, -.02),
         (3, -.10, -.01, .33, 1, None, 0), (4, .11, .06, .31, 0, 2.05, -.12), (5, .06, .03, .63, 0, None, 0), (6, -.05, .0, .66, 1, 2.3, .1), (7, -.04, .09, .95, 1, None, 0)]
def draw(t):
    lo = pop(t, .32, .1, .25, .3); jolt = pop(t, 3.05, .08, .1, .35); wob = 1 + .7 * jolt
    sw = lambda z: wob * (.045 * wave(t, .62) * z + .012 * wave(t, 1.7, z)) * 1.0
    coat_back(X + sw(.7), Y + .20, 0, w=1.2, sway=3 * wave(t, .62))
    for n, x, y, z, fl, a, hx in STACK:
        k = 1 if a is None else snap(t, a, .14); over = 0 if a is None else pop(t, a, .12, .04, .16); s = COUS[n][1]
        look = snap(t, (a or .5 + .22 * n) + .28, .1); px = (hx + (x - hx) * (k + .12 * over)); hd = (10 - 22 * look + 8 * wave(t, .8, n * .3) * (1 - look)) + 12 * snap(t, 2.95 + .03 * n, .1)
        cous(n, X + px + sw(z), Y + y + (.10 * (1 - k)), z - .28 * (1 - k) * (z > .3), flip=bool(fl), head=hd, gaze=(1 - look, .2 * (1 - look)), lid=.05 + .3 * blink(t, .8 + n * .27) * 3 if look > .5 else .32, flap=(26 + 24 * wave(t, 7, n * .2)) * max(over, jolt * .8), turn=1 - .32 * look, tail=6 * wave(t, 1.3, n * .4), puff=1 + .03 * wave(t, 1.1, n * .3), tilt=3 * wave(t, .9, n * .27) * (z > 0))
    cu = coat_front(X + sw(.8), Y - .16, 0, open=.80 + .16 * snap(t, 1.3, .3) + .04 * jolt, w=1.24, sway=3.5 * wave(t, .62), arms=(9 + 4 * wave(t, .62) + 3 * snap(t, 2.5, .15) + 8 * jolt, 9 - 4 * wave(t, .62) + 3 * snap(t, 2.72, .15) + 8 * jolt), bend=(4 + 4 * snap(t, 2.5, .15), 4 + 4 * snap(t, 2.72, .15)))
    for q, (n, a) in enumerate(((8, 2.5), (9, 2.72))):                                       # one out of each sleeve
        k = snap(t, a, .14) + .15 * pop(t, a, .1, .03, .15); sd = -1 if q == 0 else 1; x, z = pt(cu[q], X + sw(.8), Y, 1.8, 0, -4); lk = snap(t, a + .28, .1)
        peek(n, x, Y - .10, z, 146 - 8 * wave(t, 1.1, q * .3), sd, out=2.8 - 1.7 * k, head=20 - 74 * k + 14 * lk, lid=.05 + .9 * blink(t, a + .6), gaze=(1 - lk, 0), turn=1 - .4 * lk)
    kl = snap(t, .46, .1); kt = 1 - 1.0 * 0
    kevin(X + .0 + sw(1.2), Y - .02, 1.19 + .03 * pop(t, .4, .1, .1, .2), head=20 - 34 * snap(t, .12, .1) + 8 * snap(t, 1.0, .1) + 10 * snap(t, 2.0, .1) - 12 * snap(t, 3.1, .1), gaze=(1 - kl, .3 * (1 - kl)), lid=.05 + .9 * blink(t, 1.55, 2.75) + .25 * snap(t, 3.25, .15), turn=1 - .3 * kl, hat=(0, -5 - 5 * pop(t, .42, .08, .06, .15), -8 * wave(t, .62)), flap=(20 + 20 * wave(t, 6)) * max(lo, jolt), beak=.0)
    feathers(t, 22, (X, Y - .1), (1.5, 2.1))
    for n, (x, y, r, w) in enumerate(((-.50, -.35, 4, 25), (.50, -.30, -5, -20), (.08, -.42, 2, 8))): bread(X + x, Y + y, .055, r, n, yaw=w)
def cam(t): aim((.10 - .03 * t, -.35 + .03 * t, 1.0), (X, Y, .69), 76, 3.55, 6)
if __name__ == '__main__': W.run(20, draw, cam, place='alley')
