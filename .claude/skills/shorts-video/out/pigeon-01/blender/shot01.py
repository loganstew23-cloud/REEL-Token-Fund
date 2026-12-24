"""01: Bro been hugging that pole (1.04) for eleven minutes (2.1)"""
import world as W; from world import *; from kit_q1 import *
C, A, L = (-.57, -.35, 1.74), (1.40, 5.0, 1.05), 101
X = lambda f, y: on_screen(f, y, C, A, L)
def draw(t):
    sq = max(0, wave(t, .95, .06)) ** 1.5; ft = max(pop(t, -.12, .3, .75, .3), pop(t, 1.55, .22, .9, .3))
    hugger(t, sq=sq, pat=max(0, wave(t, 2.6)) * pop(t, 1.15, .1, .5, .1), foot_up=ft, yaw=-18)
    # far behind, each in an own slot of the picture: tall man | dog + lady | (hugger) | Unc
    tall(t, X(.05, 10.2), 10.2, deep=.2); lady(t, X(.395, 10.8), 10.8, stepx=.03, dog=.64); unc(t, X(.93, 10.6), 10.6, v=.05)
    # looks at the hugger, snaps round to us, back at the hugger, and to us again on "eleven minutes"
    tn = 1 - 2 * snap(t, .42) + 2 * snap(t, 1.0) - 2 * snap(t, 1.95)
    hero(yaw=2, turn=tn, head=-6 + 10 * snap(t, .42) - 16 * snap(t, 1.0) + 14 * snap(t, 1.95) + 9 * snap(t, 2.4), gaze=(1, -.2) if tn > 0 else (.4, .1), lid=min(.95, .32 + .6 * blink(t, .8, 2.62)), tail=5 * pop(t, .42, .1, .05, .2) + 5 * pop(t, 1.95, .1, .05, .2), puff=1 + .015 * wave(t, .5))
def cam(t): k = t / 2.83; aim((C[0] + .03 * k, C[1] + .14 * k, C[2]), (A[0] + .01 * k, A[1], A[2]), L, 5.6, 14)
W.run(1, draw, cam, lamp=(1.84, 5.0), box=(-.23, 1.24))
