"""12: That, I respect (.1-.7). | That's how I got big (1.4-1.9)       cut inside at 1.33: his memory"""
import world as W; from world import *; from kit_p3 import *
CUT = 1.33; MX, MY, MZ = 20.0, 3.0, 1.0; GULP, BIG = 1.70, 1.80
def now(t):
    n = pop(t, .22, .22, .10, .26) + .8 * pop(t, .82, .2, .08, .25)       # solemn nods
    winged(hero, -.10, 1.18, .86, wing=HEART(-12 + 12 * snap(t, .12, .2) + 3 * n), turn=.95, head=-7 + 25 * n, bob=1.6 * n, lid=.36 + .5 * n, gaze=(.8, -.1 + .5 * n), puff=1.04 + .02 * wave(t, .6))
    sucking(t); x = KX + .67; a, e = hand(x - .2, 1.24, x, 1.9, -2, 2, wide=1.2, flip=True)
    barber(x, KY + .12, flip=True, tool=False, lean=-2, bob=2, head=6, lid=.3, smile=.6, armF=a, elbF=e, armB=10, elbB=-30, **foot('F', 6, 0, 2), **foot('B', -8, 0, 2))
def memory(t):
    u = t - CUT; e = t - BIG; j = 0 if e < 0 else 1 + .45 * math.exp(-6 * e) * math.cos(20 * e); pf = 1.28 + .34 * j; g = wave(t, 6); eat = snap(t, GULP - .02, .07) - snap(t, 2.14, .1); tr = (1 - eat) * g
    K = 1.42 * (1 + .10 * j); z0 = MZ + .13; tip = (MX - .17 + .012 * tr, z0 + (.09 + .15 * pf + .27) * K + .015 * tr)
    f_ = max(0, e); bx, bz, sp = MX + .36 + .85 * f_, MZ + .22 + 2.9 * f_ - 5.2 * f_ * f_, 200 * f_           # his thin brother has no room left: hop, out he goes
    P4_nest(MX, MY + .14, MZ, 1.5, False)
    P4c(bx, MY + .04, bz, .72, (bx - .10, bz + .36), 38 + 5 * wave(t, 4), gape=.55 + .25 * wave(t, 3) + .2 * (e > 0), lid=.08, flap=30 * wave(t, 7) * (e > 0), puff=.8, gaze=(1, 0))
    P4c(MX - .02, MY - .02, z0, K, tip, 50 + 3 * tr - 14 * eat, gape=(1.0 + .1 * g) * (1 - eat) - .14 * eat, lid=.10 + .75 * eat, flap=(16 + 12 * g) * (1 - eat) + 20 * math.exp(-5 * f_) * (e > 0), gulp=min(1, max(0, (t - GULP) / .16)), puff=pf, gaze=(.4, -1))
    P4_nest(MX, MY - .30, MZ, 1.5, True)
    noodle(tip[0] + .035, MY - .34, tip[1] - .10, tip[1] + .45 - 3.4 * max(0, u - .05), .50, t)
@primed(0, 2.5)
def draw(t): now(t) if t < CUT else memory(t)
def props():
    soft_chick(); kid_shop(); W.sill(); backdrop(MX, MY + 1.6, MZ + .4)
def cam(t):
    if t < CUT: aim((.02, -.62, 1.62), (.04, 3.3, 1.13), 122 + 7 * t, 1.85, 7)
    else: u = t - CUT; aim((MX - .02, MY - 3.0, MZ + .55), (MX - .02, MY, MZ + .40), 88 + 5 * u, 2.95, 7)
if __name__ == '__main__': W.run(12, draw, cam, props=props)
