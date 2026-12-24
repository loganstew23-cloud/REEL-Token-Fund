"""04: I'm a pigeon (.4). Six years on this block (1.9), born and raised, second gutter on the left (3.5-4)"""
import world as W; from world import *; from kit_q1 import *
def draw(t):
    g = snap(t, 3.42) * (1 - snap(t, 4.12)); pf = ease((t - .15) / .35); th = pop(t, 2.25, .1, .02, .12) + pop(t, 2.55, .1, .02, .12)
    sal = pop(t, .32, .12, .22, .2)
    hero(yaw=6, jaw=False, turn=1 - .34 * pop(t, 1.0, .12, .55, .12) - 2 * g, head=-4 - 8 * pf + 6 * snap(t, 1.0) - 6 * snap(t, 1.8) - 5 * snap(t, 2.8) - 8 * g, gaze=(1, -.3), lid=min(.95, .32 + .6 * blink(t, .75, 2.05, 3.2)), puff=1 + .10 * pf + .05 * th, rot=-7 * pf, flap=26 * th - 62 * g - 34 * sal, tail=-6 * pf)
    u = max(0, t - 2.3); f = ease(u / .12)                                                  # one feather comes loose from all that pride and sails down
    feather(-.20 + .10 * f + .10 * math.sin(2.6 * u), 1.02, (.97 if u else -3) + .05 * f - .17 * u, 30 * math.sin(2.6 * u + 1), .30)
def cam(t): k = t / 4.42; aim((.10 - .03 * k, .20 + .16 * k, .62), (-.28, 1.18, .99), 60, 1.05, 4)
W.run(4, draw, cam, box=(-.23, 1.24))
