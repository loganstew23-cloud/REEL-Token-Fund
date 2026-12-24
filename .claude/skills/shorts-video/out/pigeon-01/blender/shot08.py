"""08: he snaps into the picture, eye wide, feathers up."""
from kit_q2 import *
def draw(t):
    e = ease((t + .08) / .15); over = math.exp(-max(0, t - .1) * 9) * math.sin(max(0, t - .1) * 26); hit = snap(t, .36, .1)
    x = .10 + .40 * (1 - e) - .035 * over; up = 1 + .13 * snap(t, .08) + .03 * wave(t, 9) * math.exp(-t * 3)
    bird3(x, 1.18 - .05 * hit, .80, yaw=180 - 8, turn=26 + 22 * hit, head=10 * (1 - e) + 5 * over - 2 * hit, lid=.03 + .85 * blink(t, .62), gaze=(.35 + .65 * (1 - hit), 0), puff=up, tuft=1 + 1.0 * snap(t, .06) + .25 * over, tail=10)
    for j in range(5):                                                                      # loose feathers
        a = max(0, t - .1); F = W.Fig('fe%d' % j); F.draw(M('q2fe', [(-4, 0), (-1, -1.3), (3, -1), (5, .2), (2, 1.2), (-2, 1)], '#aab5d6', puff=.6, rings=1), Rot(40 * j + 260 * a * (1 if j % 2 else -1)) @ S(.002 + 1.0 * snap(t, .1)))
        F.build('fe%d' % j, (.0 + (j - 1.8) * (.02 + .09 * ease(a / .5)), 1.12 + .03 * j, 1.27 + .05 * (j % 3) + .20 * ease(a / .3) - .16 * a * a), .42, 0)
def cam(t): aim((-.03, .46 + .04 * t, 1.34), (-.02, 1.18, 1.35), 84, .68, 6.3)
if __name__ == '__main__': W.run(8, draw, cam, box=(-.23, 1.24))
