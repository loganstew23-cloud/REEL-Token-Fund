"""08: Geese (.05) don't shut up (.6-1.0), bro (1.15)"""
import world as W; from world import *; from kit_p2 import *
PI = 34
L_ = (.0, .46, .80, 1.10, 1.42); R_ = (.22, .62, .92, 1.24, 1.58)                               # honks left, right
def hk(t, A): return max(pop(t, a, .05, .07, .10) for a in A)
def draw(t):
    pan(t, 6, PI); l, r = hk(t + .03, L_), hk(t + .03, R_); b = beat(t, 3.6); us = ease((t - 1.12) / .26)
    x, y, z = -.155 + .010 * wave(t, 1.8) + .010 * (l - r), 1.60, .975 - .012 * b
    lid = .34 + .10 * ease((t - .5) / .3) + .16 * ease((t - 1.05) / .45)
    hero2(x, y, z, up=.8 * b, upf=.8 * beat(t, 3.6, -.05), rot=6, head=2 + 7 * l - 8 * r - 6 * us, turn=1 - .28 * us, gaze=(1 - .75 * us, .1 - .15 * us), lid=max(lid, .8 * blink(t, .04, .25)), key='hero', puff=1 + .03 * (l + r), over=lambda F: tongue(F, 10 * wave(t, 3.6, .3) + 6 * l, .62))
    # one goose per ear; each jabs its neck forward when it honks
    bl, br = beat(t, 1.7), beat(t, 1.7, .4)
    goose2(-.625 + .04 * l, 1.50, 1.545 - .010 * bl, .68, up=.6 * bl, honk=1.25 * l, neck=16 - 5 * l + 2 * wave(t, 1.7), head=-9 - 5 * l, key='gl', lid=.4 - .3 * (l > .5))
    goose2(.662 - .04 * r, 1.72, 1.515 - .010 * br, .72, up=.6 * br, honk=1.25 * r, neck=-4 - 5 * r + 2 * wave(t, 1.7, .4), head=2 - 5 * r, key='gr', flip=True, lid=.4 - .3 * (r > .5))
    for q, A, d, X, Z in (('l', L_, 1, -.105, 1.55), ('r', R_, -1, .070, 1.625)):
        for a in A: honk_lines(X, 1.44 if d > 0 else 1.75, Z, (t + .05 - a) / .22, d, .12, key=f'hl{q}')
    bank('c0', .7 - .9 * t, 5.5, .75, .5, .75, 1); bank('c1', 2.4 - .9 * t, 6, 1.2, .5, .7, 5); bank('c2', .5 - 1.6 * t, 2.6, .88, .22, .7, 3); bank('c3', 2.3 - 1.6 * t, 2.7, .92, .24, .7, 8)
def cam(t): aim((0, -.35, 1.45), (0, 1.6, 1.475), 152 + 4 * t, 1.95, 9)
if __name__ == '__main__': W.run(8, draw, cam, 'sky', props=sky_props(PI))
