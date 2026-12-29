"""08: That don't mean shit. That's just his call (T0 15.17, 2.42 s). Orange struts behind the hero like a cock, a button pops on 'call'"""
from kit_r2 import *
T0 = 15.17; CALL = 1.86
def draw(t):
    m = talk(T0 + t)['open']; put('table', lambda F: desk(F, 190, 62), .1, 1.12, 0, -90)
    v = .25; stop = 1.62; tt = min(t, stop); e = ease((t - stop) / .15); x = -.03 + v * tt; ph = tt * v / (stride(9) / 100); w = walk(ph, 9); puff = ease((t - 1.66) / .14); pop = t - CALL
    flap = wave(t, 2.6); bobx = 5 * wave(ph, 2)
    def g(F):
        d = pose(w) | dict(lean=-5 - 6 * puff + bobx * .4 * (1 - e), twist=6 * wave(ph, 1) * (1 - e)); T = Tr(*d['hip']) @ Rz(d['twist']) @ Ry(d['lean'])
        o = person(F, 'orange', **d, hands=[tuple(ap(T, (19 + 2 * puff, s * 13, 27))) for s in (1, -1)], palm=((-1, -.3, 0), (-1, .3, 0)), grip=(.9, .9), elbow=((-.1, 1, .35 + .75 * flap), (-.1, -1, .35 + .75 * flap)), head=(-24 + 16 * puff, -13 - 6 * puff + 5 * wave(ph, 2) * (1 - e), 0), lid=.62, brow=-.5, smile=.5, st=.27, hat=hat_askew(0, 1.0, .3, 62, -9))
        suit(F, o['torso'], fork=0, tie='#18a08a', lapel='#d95f0c')
    put('orange', g, x, 2.02, 0, -90 + 26 * (1 - e))
    stander(t, 'blue', -.62, 3.0, -72, p=.4, hands=((20, -8, 90), (22, 8, 95)), head=(-10, -14, 6 * wave(t, .4)), lid=.55, brow=-.9, smile=-.6)
    row(4.1); sitter(t, 'gran', .15, 4.1, p=.3, head=(35, 5, 0)); sitter(t, 'tony', .85, 4.1, p=.7, cry=1); sitter(t, 'teen', -.5, 4.1, p=1.2, head=(0, 30, 0)); sitter(t, 'oldman', -1.1, 4.1, p=.2, head=(-10, 22, 14), lid=1)
    back = snap(t, 1.02) - snap(t, 1.50); hit = snap(t, 2.10, .06) * (1 - ease((t - 2.2) / .15))
    def h(F):
        o = hero(F, .56, pitch=-4 - 4 * m, head=(20 - 34 * snap(t, .42) + 78 * back + 22 * snap(t, 2.10, .06), 2 - 5 * m + 9 * hit, -7 * snap(t, .42) + 7 * snap(t, 1.0) + 9 * snap(t, 1.80)), hx=(0, 1.5 * m - 3 * hit), lid=.36 + .16 * snap(t, .77) - .16 * snap(t, 1.0) + .5 * hit + .9 * blink(t, .40, 1.50), st=.045, open=m); crumbs(F, o['body'])
    put('hero', h, -.105, 1.00, .74, -84)
    if pop > 0:
        # the button: from his belly to the hero's head, then up and away
        a, b = A3((x, 1.78, 1.02)), A3((-.05, 1.03, 1.33)); u = pop / .24
        p = a + (b - a) * u + A3((0, 0, .10 * math.sin(math.pi * u))) if u < 1 else b + A3((.42, -.25, .75)) * (pop - .24) - A3((0, 0, 2.9)) * (pop - .24) ** 2
        put('btn', lambda F: F.tube([(0, 0, -.35), (0, 0, .35)], 2.3, "#fff3c8", 14, mat='horn', lump=0), *p, 0, tilt=900 * pop)
def cam(t): k = t / 2.42; aim((.10 - .05 * k, -.02 + .05 * k, 1.28), (.04, 1.1, 1.185), 62 + 3 * k, 1.05, 7)
if __name__ == '__main__': import world as W; W.run(8, draw, cam, place='room')
