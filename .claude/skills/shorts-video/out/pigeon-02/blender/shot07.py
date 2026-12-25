"""07: Three days flying (.0-.9) behind some geese (1.2-1.8)"""
import world as W; from world import *; from kit_p2 import *
PI = 30
def draw(t):
    pan(t, 6, PI)
    # three big ones, easy long beats; the last one looks back at him and honks
    lb = snap(t, 1.22, .16) - snap(t, 2.12, .16); hk = pop(t, 1.36, .07, .08, .08) + pop(t, 1.66, .07, .10, .1)
    G = ((.62, 4.1, 3.30, 0), (-.72, 3.7, 2.86, .16), (.50, 3.2, 2.50, .32))
    for n, (x, y, z, o) in enumerate(G):
        u = beat(t, 1.7, -o); l = n == 2
        goose2(x + .05 * wave(t, .4, o), y, z - .045 * u, .92, up=.95 * u, neck=2 * wave(t, 1.7, o + .3) - (10 * lb if l else 0), turn=1 - 2 * lb if l else 1, honk=hk if l else .0, key=f'g{n}', lid=.35)
    # him: flaps like mad, sinks back, then fights his way up again
    bk = ease((t - .15) / .75) - ease((t - 1.02) / .5) + .55 * ease((t - 1.75) / .7); f = 4.6 + 0 * t; u = beat(t, f); x, y, z = .02 - .22 * bk, .98, 1.34 - .10 * bk - .035 * u + .015 * wave(t, 1.1)
    us = snap(t, 1.92); drop = .98; look = snap(t, 1.40)
    def over(F):
        if t < drop: icicles(F)
        else: tongue(F, 14 * wave(t, f, .3) + 12)
    hero2(x, y, z, up=u, upf=beat(t, f, -.05), rot=26 - 14 * bk, turn=1 - .30 * us, head=-14 + 5 * wave(t, f, .2) - 12 * look + 14 * us, gaze=(1 - .7 * us, -.4 + .4 * us), lid=.30 + .14 * bk + .06 * us, key='hero' + ('A' if t < drop else 'B'), over=over)
    if t > drop: v = t - drop; icicle_loose(x + .19 - .5 * v, y - .06, z + .19 - .1 * v - 3.0 * v * v, -300 * v)
    drops(t, x + .06, y - .06, z + .29, rate=12, life=.45, r=.020)
    # clouds go past: slow far ones, quick near ones
    bank('c0', 1.6 - .55 * t, 8.5, .75, .85, .75, 1); bank('c1', -1.7 - .55 * t, 9.5, 1.15, .8, .7, 5)
    bank('c4', .9 - 2.6 * t, 1.9, .42, .30, .6, 11); bank('c5', 4.6 - 2.6 * t, 2.0, .36, .34, .6, 13)
def cam(t): aim((0, -.35, 1.62), (.02 + .02 * t, 5, 1.76), 46 + .8 * t, 1.6, 16)
if __name__ == '__main__': W.run(7, draw, cam, 'sky', props=sky_props(PI))
