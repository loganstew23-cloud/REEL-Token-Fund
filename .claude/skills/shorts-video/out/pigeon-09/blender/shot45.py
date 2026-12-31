"""45: Then, ding (T0 67.17). The hero is still telling KEVIN off, the moth sits on his crest; on 'ding' (.59) the phone on the table jumps up, lights orange, a bell on it: both snap their heads down to it, the light in their faces"""
from kit_r6 import *
T0 = 67.1667; HP, KP, PH = (-.205, 2.17, TOP, -62), (.215, 2.20, TOP, -119), (.0, 1.875); D = .585
def cam(t): k = ease(t / 1.1); aim((.0, .72 + .06 * k, 1.47 - .02 * k), (.0, 2.02, .965), 78 + 3 * k, 1.36, 10)
def hop(t):                                                                  # height cm, tilt towards us
    u = t - D
    if u <= 0: return 0, 0, 0
    if u < .36: h = 4 * 15 * (u / .36) * (1 - u / .36); return h + 1.5 * (u / .36) * (1 - u / .36), 62 * math.sin(math.pi * min(1, u / .36)) ** .8, 7 * math.sin(2 * math.pi * 8 * u)
    v = u - .36; b = 4 * 2.6 * (v / .16) * (1 - v / .16) if v < .16 else 0; return b, 14 * math.sin(math.pi * min(1, v / .16)), 3.5 * math.sin(2 * math.pi * 13 * u) * (1 if v < .16 else .8)
def draw(t):
    m = talk(T0 + t)['open']; dinner(t, plate=0, vase=0, men=0, seat=0); guests(t, ((1.0, 4.9, 2), (-1.05, 4.7, 1))); on = t >= D; a, b = snap(t, D + .05, .10), snap(t, D + .11, .10); f1 = .5 + .5 * math.sin(2 * math.pi * 6 * (t - D)) if on else 0
    H = hop(t); sc = 1.62; P = np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0], [0, 0, 0, 1]], float); z = .8 * sc + H[0] + 9.3 * sc * math.sin(math.radians(H[1])) * .55
    put('phone', lambda F: fone(F, Tr(0, 0, z) @ Rz(H[2]) @ Rx(H[1]) @ P, sc, on='#ff5208' if on else '#241c2a') or (on and bell(F, Tr(0, 0, z) @ Rz(H[2]) @ Rx(H[1]) @ P @ Tr(1.6, 0, .2), 24 * math.sin(2 * math.pi * 7 * (t - D)), 1.25)), *PH, TOP)
    lit('ph', (PH[0], PH[1] + .07, TOP + z * .01 + .24), (6 + 2.6 * f1) * on)
    if on:                                                                    # sound rings that fly off the phone
        for i, t1 in enumerate((D, D + .14, D + .40)):
            u = (t - t1) / .30
            if 0 < u < 1:
                for s in (1, -1): put(f'ring{i}{s}', lambda F: F.tube([((10.5 + 9 * u) * math.cos(q) * s, 0, (10.5 + 9 * u) * math.sin(q)) for q in np.linspace(-.45, .55, 9)], [.05] + [1.5 * (1 - u) + .15] * 7 + [.05], '#ffb02e', 7, mat='horn', side=(0, 1, 0), lump=0), PH[0], PH[1], TOP + z * .01 + .03, 12 * s)
    poke = .5 + .5 * math.sin(2 * math.pi * 3.4 * t)
    def he(F):
        arm = dict(to=(37 - 5 * poke - 15 * a, 16 - 6 * a, 11 + 7 * poke - 11 * a), dirn=(.95, -.35, .25 + .4 * poke - .5 * a), grip=.6, n=4, l=(32, 36)) if t > -1 else None
        o = bird(F, arms=(arm, None), head=(26 - 46 * a, -4 - 5 * m * (1 - a) + 24 * a, 3 * poke * (1 - a) - 6 * a), hx=(3 * m * (1 - a) + 5 * a, -2 * a), lid=.20 - .20 * a + .9 * blink(t, .33), open=m * (1 - .3 * a), tuft=1.0 * a, st=.045, pitch=2 + 5 * a, puff=1 + .05 * bump(t, D + .05, .06, .3)); return o
    o = put('hero', he, *HP)
    def ke(F): return bird(F, 'kevin', hair=.85 + .4 * boing(t, D + .11, 6, 5), head=(-22 + 40 * b + 3 * wave(t, .7), 2 + 23 * b, 5 - 3 * b), hx=(4 * b, -1 * b), lid=.60 - .22 * b + .37 * blink(t, .20), open=0, st=.045, pitch=4 * b, puff=1.12 + .02 * wave(t, .8))
    put('kev', ke, *KP)
    top = ap(wm(*HP) @ o['head'], (.02, 0, 1.22)); u = max(0, t - D - .02); p = top + A3((-.03 * u + .05 * math.sin(16 * u), -.12 * u, .02 + .75 * u)); put('moth', lambda F: moth(F, Rz(-120 + 90 * u) @ Ry(-12 - 30 * min(1, 5 * u)), t if u else t * .16, .9), *p, 0)
if __name__ == '__main__': W.run(45, draw, cam, fill=(.75, -25, 24), expo=.05, props=lambda: lamp_('ph', (1, .36, .07), .06))
