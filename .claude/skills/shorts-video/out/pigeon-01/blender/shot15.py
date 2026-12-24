"""15: But big man in the long coat (1.1)? Nah (1.9)."""
from kit_q4 import *
X, Y = .05, 2.6; short_legs()
def draw(t):
    tap = [max(0, math.sin(math.pi * (t - a) / .16)) if 0 < t - a < .16 else 0 for a in (.08, .30, .52)]; hs = -7 * snap(t, .95) + 14 * snap(t, 1.3) - 45 * snap(t, 1.88) + 7 * snap(t, 2.12); w = .8 + .9 * pop(t, 1.9, .1, .1, .3)
    person('tall', X, Y, 2.0, -4, lean=2 + 1.2 * wave(t, .5) - 1.5 * pop(t, 1.88, .1, .1, .3), head=3 + hs, bob=1.6, wob=w, ph=t * 6, armF=3 + 3 * wave(t, 1.1), elbF=-14, armB=-5, elbB=-14, **foot('F', 2.5, 3.2 * max(tap), 1.6, -20 * max(tap)), **foot('B', -6, 0, 1.6))
def cam(t):
    k = ease((t - .28) / 1.2); aim((-.30 + .03 * t, .15, .50 + .38 * k), (X + .03 * k, Y, .36 + 1.34 * k + .02 * t), 80 + 26 * k, 2.5, 5.6)
if __name__ == '__main__': W.run(15, draw, cam)
