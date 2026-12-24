"""02: Pole ain't hugged him back ONE time (1.3)"""
import world as W; from world import *; from kit_q1 import *
def draw(t):
    w = snap(t, 1.24, .12); sad = ease((t - 1.62) / .25)
    hugger(t, sq=.5 * pop(t, .1, .2, .2, .25), pat=max(0, wave(t, 2.6)) * (1 - w), rub=1 - w, yaw=-13, head=-15 * w + 6 * sad + 7 * pop(t, 1.72, .1, .02, .12), lid=max(1 - w, .95 * blink(t, 1.6), .22 * sad), gaze=(.5, -1.5) , smile=1 - 1 * w - .9 * sad, brow=.9 + .7 * w + .5 * sad, eye=1 + .2 * w * (1 - sad), blush=.35, mouth=.1)
def cam(t): k = t / 2.09; aim((.75 + .05 * k, .55 + .15 * k, 1.60), (1.76, 5.0, 1.47 + .01 * k), 235, 4.5, 4)
W.run(2, draw, cam, lamp=(1.84, 5.0))
