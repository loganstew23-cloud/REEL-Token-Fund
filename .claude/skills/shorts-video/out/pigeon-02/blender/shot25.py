"""25: I been sleeping (.2) on unc's hairline (.8-1.2). One white hair out of the nest; down on the street unc feels for it"""
import world as W; from world import *; from kit_p6 import *
C, A, L = (.03, -.30, 1.93), (-.045, 1.4, 1.67), 92
def props():
    roost(); nest3d(.24, 1.42, 1.435, ry=.10, n=1300)
def draw(t):
    up, back, us = snap(t, .10), snap(t, .78), snap(t, 1.34); dip = 1 - up
    hero(-.06, 1.40, 1.36, .30, turn=1 - 1.8 * back + 1.5 * us, rot=30 * dip, head=48 * dip - 8 * up + 6 * us, gaze=(1 - .75 * us, .5 - .8 * up + .5 * us), lid=.34 - .22 * back + .24 * us + .6 * blink(t, .55), puff=1 + .015 * wave(t, .6), key='pg25', over=lambda F: hair_in_beak(F, 52))
    # unc, down on the street: hand on the bare head, looks up
    x = on_screen(.26, 3.3, C, A, L) - .30 * (1 - ease(t / .9)); hd = -14 * snap(t, .8, .3); a, e = hand(x + .015 + .02 * wave(t, 1.8), 1.715, x, 1.74, 0, 1, wide=1.04, up=True); r = ease((t - .72) / .2); a2, e2 = hand(x + .06, 1.73, x, 1.74, 0, 1, wide=1.04, back=True)
    person('unc', x, 3.3, 1.74, push=6, over=unc_hair((7, 8, 9, 10), t), lean=0, bob=1, head=hd, armF=a, elbF=e, wrF=70, armB=-8 * (1 - r) + a2 * r, elbB=-14 * (1 - r) + e2 * r, gaze=(.6, -1), brow=.9, mouth=.12 + .3 * snap(t, .9), smile=-.6, eye=1.1, **foot('F', 5, 0, 1), **foot('B', -6, 0, 1))
def cam(t): k = t / 1.83; aim((C[0], C[1] + .10 * k, C[2]), A, L, 1.72 - .1 * k, 11)
if __name__ == '__main__': W.run(25, draw, cam, place='roofnight', yaw=258, props=props)
