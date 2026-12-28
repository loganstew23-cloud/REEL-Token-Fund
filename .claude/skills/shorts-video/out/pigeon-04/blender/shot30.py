"""30: I wiped my face. I looked up (T0 61.58). The wing comes up, rubs twice, blue feathers under the stone; then he looks up"""
from kit_r6 import *
from p3_r3 import path
T0 = 61.58; HI = dict(r1=(17, -40, 20), r2=(37, -30, 47), nrm=(1, -.55, .1)); LO = dict(r1=(16, -39, 11), r2=(39, -27, 31), nrm=(1, -.55, .1))
def cam(t): k = t / 2.17; aim((-.52 + .04 * k, 1.52, 1.90 - .05 * k), (-.012 + .02 * ease((t - 1.4) / .5), 2.25, 1.915 + .02 * ease((t - 1.4) / .5)), 100 + 4 * k, .83, 9)
def wing(t):
    if not .06 < t < 1.02: return None
    k = ramp(t, (.06, 0), (.24, 1), (.80, 1), (1.02, 0)); s = ramp(t, (.24, 0), (.42, 1), (.52, .05), (.68, 1)); return mixwing(FOLD, mixwing(HI, LO, s), k)
def draw(t):
    m = talk(T0 + t)['open']; monument(); rub = clamp(ramp(t, (.24, 0), (.32, 1), (.66, 1), (.74, 0))); w = wing(t); up = .45 * snap(t, 1.36) + .55 * snap(t, 1.72); up_ = snap(t, 1.0) * (1 - snap(t, 1.36))
    def f(F):
        boss(F, wipe=ramp(t, (.27, 0), (.42, .62), (.54, .62), (.68, 1)), wing=w, sp=dict(k=1 - ease((t - .30) / .12), drip=1.3) if t < .42 else None, pitch=.6 * wave(t, .6) - 2 * up, hx=(0, 1.0 * rub * wave(t, 5)), head=(-6 + 12 * rub - 8 * up_, 4 * rub * wave(t, 2.6, .3) + 3 * up_ - 30 * up, -7 * rub + 5 * up_), gaze=(-.5 * up_, -.4 * up_ + 1.3 * up), lid=clamp(.38 + .55 * rub - .10 * up_ - .22 * up + .9 * blink(t, .92, 1.55)), open=m)
    put('hero', f, *MAYOR_AT)
    stroll(t, 'lady', 2.0, 7.9, 150, .7); stander(t, 'tourist', 4.75, 7.2, 215); birds(t, 1.9, 6.6, 3, 4)
    for i in range(2): put('fly', lambda F: pigeon(F, .4, wings=(50 * wave(t, 4.2, i * .3),) * 2, legs=False, st=.12), 2.6 + 1.3 * t + .55 * i, 7.6 - .3 * i, 2.75 + .22 * i + .15 * t, 6)
if __name__ == '__main__': import world as W; W.run(30, draw, cam)
