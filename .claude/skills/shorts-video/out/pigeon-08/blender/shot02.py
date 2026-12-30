"""02: and left me in charge (T0 1.25, 1.58 s). His face close; God's halo drops on his head on 'charge' (.89), far too big, spins, hangs crooked over one eye"""
from kit_r1 import *
T0 = 1.25; HIT = .89
def cam(t): k = ease(t / 1.4); view(.34 + .10 * k, (-.36 + .05 * k, .95, 1.27), (.0 + .01 * k, 1.96, 1.265 + .025 * k), 1.02, 7)
def draw(t):
    heaven(hole=(0, 300, 230)); desk_(0, 2.1); tvs(t, .62, 4.4, .75, cols=2, rows=3, who=('lady', 'gran', 'teen', 'poopman', 'gary', 'staff'), dx=.43, st=.6)
    m = talk(T0 + t)['open']; v = clamp((t - .42) / (HIT - .42)); up = 6.6 - 5.6 * v ** 1.8 + abs(bounce(t, HIT, .55, 2.2, 7)); on = snap(t, HIT, .10); hit = on * (1 - snap(t, HIT + .13, .16))
    spin = 700 * (t - .42) * (1 - .0 * on) if t < HIT else 700 * (HIT - .42) + 391 * (1 - math.exp(-4 * (t - HIT))); set_ = ease((t - HIT) / .5); wob = bounce(t, HIT, 20, 2.4, 3.6)
    lid = .10 - .10 * snap(t, .28) + .95 * hit * .9; lid = lid if t < HIT + .3 else .36 * ease((t - HIT - .3) / .15)
    hd = (6 - 22 * snap(t, .20) + 26 * snap(t, .50) + 4 * wave(t, .5), -4 - 16 * snap(t, .60) * (1 - on) + 14 * hit, 5 * snap(t, .20) - 5 * snap(t, .5) + 9 * snap(t, HIT + .32))
    g = (0, .9 * snap(t, .60) * (1 - on) + .9 * snap(t, HIT + .34) * (1 - snap(t, HIT + .56)))
    def h(F):
        o = hero(F, .5, head=hd, hx=(0, -7 * hit + 2 * m), lid=lid, gaze=g, open=max(m, .75 * hit), puff=1 + .05 * hit + .02 * wave(t, .8), st=.045, wings=(18 * hit - 30, 18 * hit - 30) if hit > .03 else None)
        halo(F, o['head'], spin, 2 + 20 * set_ + wob, -4 + 8 * set_ + .5 * wob, up, r=2.0)
    put('hero', h, .0, 2.0, DTOP, -86)
    put('ft', lambda F: feathers(F, t, HIT, (0, -8, 44), 7, 60), 0, 2.0, DTOP)
if __name__ == '__main__': W.run(2, draw, cam)
