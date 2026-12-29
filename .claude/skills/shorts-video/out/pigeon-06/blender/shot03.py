"""03: I want that hammer (T0 5.0, 1.5 s). Hero huge, the hammer mirrored in his eye, pushes his face at us on 'want' (.38)"""
from kit_r1 import *
T0 = 5.0
EYE = [(0, .8, 1.65)]
def cam(t):
    k = t / 1.5; z = ease((t - .62) / .30); e = EYE[0]; at = mixp((.0, .80, 1.60), (e[0] + .012, e[1], e[2] - .022), z); aim((.035 - .02 * k, .22 + .03 * k, 1.70 - .02 * k), at, 62 * (1 - z) + (112 + 14 * k) * z, .47, 9)
def draw(t):
    m = talk(T0 + t)['open']; a = snap(t, .36); b = snap(t, .82); sill_(); w = .22 * wave(t, 1.1)
    # pupils stay on the hammer, eye pops open
    def h(F):
        o = hero(F, .54, st=.034, open=m, lid=.40 - .16 * a - .20 * b + .5 * blink(t, .22), head=(26 + 6 * a - 3 * b + w, -4 + 8 * a - 3 * b, -7 * a + 15 * b), hx=(10 * a + 5 * b, -3 * a + 1.5 * b), pitch=5 * a, wings=(-38 + 46 * b + 9 * wave(t, 5) * b, -38 + 46 * b + 9 * wave(t, 5, .5) * b) if b > .01 else None, puff=1 + .012 * wave(t, .8))
        crumbs(F, o['body']); EYE[0] = wld(ap(o['head'], (.62, -.87, .16)), -.055, 1.02, -80, 1.22); eye_hammer(F, o['head'], min(1, .62 + .2 * a + .2 * b), 10 * wave(t, 1.3))
    put('hero', h, -.055, 1.02, 1.22, -80); put('bag', lambda F: breadbag(F, (0, 0, 0), .78), .24, 1.12, 1.22, -60)
    jury(t, y=3.3, st=.5)
if __name__ == '__main__': import world as W; W.run(3, draw, cam, place='jury')
