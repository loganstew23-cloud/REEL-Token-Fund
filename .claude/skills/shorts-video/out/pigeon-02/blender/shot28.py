"""28: Then I flew home (.05-.6). Alone, slow, crooked; a goose overtakes him and stares."""
import world as W; from world import *; from kit_p2 import *
PI = 31
def draw(t):
    pan(t, 4, PI); u = beat(t, 2.1, .1); uf = beat(t, 2.9, .55)
    x, y, z = -.20 + .20 * t, 1.12, 1.18 + .05 * wave(t, .9) - .035 * u; g = t / 1.17; gx = -1.75 + 1.72 * ease((t + .12) / .60) + .16 * t + 1.1 * max(0, t - .92) ** 1.2 * 3; st = snap(t, .44, .14) - snap(t, .98, .12)
    see = snap(t, .74)
    hero2(x, y, z, up=u, upf=uf, rot=16 + 15 * wave(t, .85, .1), head=-10 + 8 * wave(t, .85, .4) - 9 * see, turn=1, gaze=(1 - .4 * see, -.1 - .7 * see), lid=.50 + .07 * wave(t, .7), key='hero', over=lambda F: headband(F, t))
    b = beat(t, 1.8, .2); goose2(gx, 2.2, 2.32 - .05 * b, 1.0, up=.95 * b, neck=2 + 17 * st, head=4 * st, turn=1 - 2 * st, gaze=(1, .4), key='g', lid=.05 if st > .5 else .35)
    bank('c0', 1.2 - .5 * t, 8.5, .95, .85, .75, 1); bank('c1', -1.4 - .5 * t, 9.5, 2.9, .7, .7, 5); bank('c4', .2 - 2.0 * t, 2.2, .42, .34, .6, 11); bank('c5', 2.6 - 2.0 * t, 2.0, .50, .32, .6, 13)
def cam(t): aim((0, -.35, 1.55), (.03 * t, 5, 1.72), 49, 1.7, 16)
if __name__ == '__main__': W.run(28, draw, cam, 'sky', props=sky_props(PI))
