"""03: That's a one-sided relationship, bro (1.6)"""
import world as W; from world import *; from kit_q1 import *
def draw(t):
    hugger(t, sq=max(0, wave(t, .8)), foot_up=pop(t, .9, .25, .8, .3))
    # slow no-no-no: the head flicks from side to side, then faces us; slow blink on "bro"
    tn = 1 - 1.7 * snap(t, .12) + 1.7 * snap(t, .5) - 1.7 * snap(t, .88) + .0 * t
    bl = ease((t - 1.5) / .18) * (1 - ease((t - 1.82) / .16))
    hero(yaw=-10, flip=True, turn=tn, head=8 * snap(t, .12) - 12 * snap(t, .5) + 9 * snap(t, .88) + 5 * snap(t, 1.3), gaze=(.3, .1), lid=min(.96, .36 + .62 * bl), puff=1 + .02 * wave(t, .5) + .03 * pop(t, 1.25, .2, .1, .4))
def cam(t): k = t / 2.16; aim((-.60 + .05 * k, .02 + .06 * k, 1.14), (-.275, 1.18, 1.075), 74, 1.2, 4)
W.run(3, draw, cam, lamp=(1.84, 5.0), box=(-.23, 1.24))
