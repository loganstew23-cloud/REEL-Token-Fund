"""Shot 09: Shorty tied herself to a wolf (1.3). A little one (2.1)."""
import world as W; from world import *; from kit_q3 import *
CUT = 1.92; Y = 3.1
def pull(t):
    """position of the pull, jerk 0..1, hop 0..1"""
    f = 1.55; u = t * f + .12; n = math.floor(u); p = u - n; e = ease(p / .42); return n + e, math.exp(-p * 4) * ease(p / .08), math.sin(math.pi * min(1, p / .42))
def lx(t): return .52 - .27 * pull(t)[0] - .10 * t
def draw(t):
    n, j, hop = pull(t); x = lx(t); b = t >= CUT; bb = 6 - 2 * hop; z = .012 * hop
    P = dict(lean=-27 + 25 * j, head=20 - 30 * j + 3 * wave(t, 3), bob=bb, **foot('F', 21 - 2 * hop, 0, bb, -20 - 6 * hop), **foot('B', 6 + 3 * hop, 0, bb, -14), brow=1.5, eye=1.1 + .25 * j, mouth=.35 + .65 * j, smile=-.7, blush=.6, gaze=(1.2, .7), breath=.6 * j)
    P.update(armF=74 + 10 * j, elbF=-24 + 20 * j, armB=70 + 10 * j, elbB=-30 + 20 * j); hold = {}
    def ex(F, H): hold['p'] = wpt(F, (H @ [0, 0, 1])[:2], (x, Y, z), LH)
    person('lady', x, Y, LH, flip=True, z=z, extra=ex, **P)
    dx = x - (1.34 if not b else .84) - .05 * j; run = t * 5.2; pr = ease((t - CUT) / .3)
    c = dog(dx, Y - .06, tilt=4 + 3 * j, z=.02 * abs(wave(t, 5.2)), run=run, amp=6.5, head=8 + 14 * pr, lid=.42 * pr, brow=.4, mouth=.75 + .25 * wave(t, 5.2), tail=22 * wave(t, 3.1), breath=.8 * wave(t, 5.2), gaze=(.6, 0))
    leash(hold['p'], c)
    for i in range(15):                                                   # dust off the heels and the paws
        a = (t * 3.2 + (i // 3) / 5 + (i % 3) * .07) % 1; k = i % 3; t0 = t - a / 3.2; q = lx(t0) + (-.33, -.05, -(.84 if b else 1.34) + .12)[k]; s = (.05, .04, .03)[k] * .62 * math.sin(math.pi * min(1, a * 1.15 + .06)) * (.8 + .4 * ((i * 7) % 3) / 2)
        puff('d%d' % i, q + a * (.16 + .05 * k), Y - (.16 if i % 2 else .10), .01 + .07 * a, s)
    wx = -1.9 + .55 * t; q = step(wx / (4 * 9 * .0174), 9, 4); q['head'] = -4
    person('walker', wx, 8.6, 1.74, 0, mouth=.3 + .3 * snap(t, .7), smile=.2, brow=1.2, eye=1.2, **q)
def cam(t):
    x = lx(0) - .10 - .515 * t                                           # her mean speed: she jerks, the camera glides
    if t < CUT: aim((.05 - .03 * t, 0, 1.15), (x - .03, Y, .82), 75 + 2 * t, Y, 3.2)
    else: aim((-.35, .1, .60), (x - .73, Y, .31), 122 + 8 * (t - CUT), Y - .1, 3.2)
if __name__ == '__main__': W.run(9, draw, cam)
