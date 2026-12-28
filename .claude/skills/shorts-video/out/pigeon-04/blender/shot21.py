"""21: Meanwhile, the whole block outside with candles singing my name. (T0 39.42, 3.5)"""
from kit_r4 import *
T0 = 39.42; N = 7
def lamps():
    for i in range(N): glow(f'g{i}', (0, 0, -5), 0, .05)
    glow('au', (.05, .62, 1.30), 2.6, .10)
    glow('fill', (-.6, -.6, 2.3), 26, .5, (1, .74, .45))
def cam(t): k = ease(t / 1.9); d = t / 3.5; aim((-.16 + .10 * d, -.12 - .82 * k, 1.10 + .36 * k), (0, 1.3 + .3 * k, 1.05 + .12 * k), 48 + 14 * k, 1.05 + .95 * k, 5)
def draw(t):
    out = ramp(t, (2.42, 1), (2.52, 0)); big = snap(t, 2.0, .3) * (1 - snap(t, 2.56, .15)); sad = snap(t, 2.66, .16); g = []
    s = sway(t, 0); w_ = s['roll_'] / 3
    def au(F):
        p = A3((33, 3 * w_, 86)); M = Tr(*p) @ Rx(4 * w_) @ Ry(-6); o = person(F, 'auntie', hip=s['hip'], lean=2, twist=5 * w_, hands=(ap(M, (0, 25, 2)), ap(M, (0, -25, 2))), palm=((-.2, -1, 0), (-.2, 1, 0)), grip=(.55, .55), head=(6 * wave(t, .3), -5 - 4 * wave(t, .55), 8 * w_), lid=.10 + .85 * snap(t, 2.45, .2) + .8 * blink(t, .5, 1.6), hat=church_hat, st=.27, **aah(t, 0)); portrait(F, M)
    put('auntie', au, 0, 1.25, 0, -90)
    g.append(singer(t, 'stoneman', -.56, 1.82, -80, 1, .32, statue_=True, side=-1))
    tb = dict(open=.12 + .42 * (.5 + .5 * wave(t, 1.35, 2)) * (1 - big) + .5 * big) ; tb['open'] *= 1 - sad; tb['round'] = big * 1.0; tb['smile'] = -.5 * sad; tb['brow'] = 1.2 * big + 1.0 * sad
    g.append(singer(t, 'tourist', .53, 1.70, -98, 2, .30, lit=out, face=tb, side=1, hz=100, head=(6 * wave(t, .3) + 10 * big + 14 * sad, -6 * big + 20 * sad, 5 * w_)))
    for who, x, y, a, p, hat in (('teen', -1.0, 2.75, -70, 3, beanie), ('gran', .98, 2.65, -108, 4, None), ('poopman', .30, 2.75, -92, 5, None), ('lady', -.36, 2.95, -86, 6, None), ('oldman', -.80, 3.9, -78, 7, None), ('sculptor', .72, 3.8, -100, 8, None), ('staff', .02, 4.3, -90, 9, None)): g.append(singer(t, who, x, y, a, p, .42, side=1 if p % 2 else -1, **({'hat': hat} if hat else {})))
    for i, q in enumerate(g[:N]): glow(f'g{i}', (q[0], q[1] - .05, q[2] + .02), (5.5 if i != 1 else 5.5 * out) * (1 + .10 * math.sin(t * 17 + i * 5) + .06 * math.sin(t * 29 + i)))
    if t > 2.5:                                                            # his own big note blew it out
        u = t - 2.5; q = g[1]; put('smoke', lambda F: [F.blob((2.5 * math.sin(3 * u + i), 0, 5 + 34 * u * (1 - .18 * i)), (1.5 + 3.2 * u,) * 3, '#e8e8f0', 2, .1, seed=i) for i in range(4)], q[0], q[1], q[2] - .04)
if __name__ == '__main__': W.run(21, draw, cam, 'dusk', props=lamps, strength=.42)
