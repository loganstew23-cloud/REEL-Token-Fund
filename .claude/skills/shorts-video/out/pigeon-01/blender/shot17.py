"""17: "I said, ohhh. He the plug." The eye goes wide, then the lid sinks to a knowing squint, two nods. Far behind the fat coat waddles by."""
from kit_q5 import *
PX, PY, PZ = -.29, 1.18, .80
def draw(t):
    d = .31 * t; waddle('tall', .30 + d, 6.4, 2.0, d, 4, st=3.4)
    o = snap(t, .30, .10); sq = ease((t - .95) / .55); nod = pop(t, 1.86, .10, .09, .10) + .85 * pop(t, 2.20, .10, .09, .10); lid = .32 * (1 - o) + (.57 * sq) * o + .4 * blink(t, .16)
    hero(PX, PY, PZ, yaw=-8, head=10 - 10 * snap(t, .12, .08) - 13 * o + 10 * snap(t, .95) + 20 * nod, gaze=(1 - .75 * snap(t, 1.0, .08), -.35 + .35 * sq), lid=lid, puff=1 + .07 * o * (1 - sq) + .012 * wave(t, .5), tail=3 * wave(t, .5) + 5 * nod)
def cam(t): k = t / 2.58; aim((-.06 + .03 * k, .06 + .09 * k, 1.17), (-.15 + .01 * k, PY, 1.03), 62, 1.02, 5.6)
W.run(17, draw, cam, box=(-.23, 1.24))
