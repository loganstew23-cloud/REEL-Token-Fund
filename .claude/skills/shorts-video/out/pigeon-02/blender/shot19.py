"""19: I said (.17), ohhh (.7). He pushing (1.85) hairlines (2.25)"""
import kit_p5 as K, world as W; from kit_p5 import *
def draw(t):
    hairnest(.10, 1.60, 1.545, .50, 0); hairnest(.10, 1.54, 1.545, .50, 1)
    a = snap(t, .14); b = snap(t, .40); up = snap(t, .66, .12); sq = ease((t - 1.15) / .30); nod = pop(t, 1.84, .1, .07, .18) + pop(t, 2.28, .1, .07, .2); us = snap(t, 2.74, .1)
    wide = up * (1 - sq); star(-.085, 1.36, 1.36, s=.30, flip=True, key='him19', eye=1 + .45 * wide, lid=.40 - .10 * a - .25 * up + .46 * sq + .5 * blink(t, .36) + .08 * nod, gaze=(1 - .8 * us, .8 - .8 * us), head=8 + 14 * a - 8 * b - 24 * up + 22 * sq + 19 * nod - 14 * us, rot=3 + 5 * a - 2 * b - 10 * up + 8 * sq + 3 * nod, turn=1 - .38 * us, jaw=False, puff=1 + .02 * wave(t, .5) + .06 * wide, tail=6 * nod)
def props(): roost(); no_sign(284); lamp('k19', (-.9, .2, 2.1), (-.15, 1.4, 1.7), 13, .5, (1, .86, .66)); lamp('r19', (.9, 2.3, 2.3), (-.1, 1.4, 1.7), 16, .4, (.55, .7, 1))
def cam(t): k = t / 3.08; aim((.12, .02, 1.80), (-.130, 1.40, 1.665 + .012 * k), 108 + 14 * k, 1.36, 5)
if __name__ == '__main__': W.run(19, draw, cam, place='roofnight', yaw=284, props=props)
