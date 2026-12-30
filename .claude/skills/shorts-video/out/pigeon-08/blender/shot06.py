"""06: one rule: don't sit on the red button (T0 7.08, 2.58 s). God's face huge and kind, one finger up, HE says the quote (1.00 to 1.96+); the red button glows in front, the hero already looks at it"""
from kit_r1 import *
T0 = 7.0833
def cam(t): k = ease(t / 2.5); view(.92 - .10 * k, (.10 - .10 * k, .55, 1.17), (.0, 2.85, 1.24 + .015 * k), 2.30, 9)
def draw(t):
    heaven(hole=(0, 420, 260)); desk_(0, 2.15); m = talk(T0 + t)['open']; q = t > .97; gm = min(1, 1.3 * m) if q else 0; hm = 0 if q else m
    up = snap(t, .02, .22); tick = 4 * wave(t, 2.4) * snap(t, .95, .2) * (1 - snap(t, 2.35, .2)); nod = 5 * abs(wave(t, 1.25)) * snap(t, .95, .2); dn = snap(t, 1.62, .25)
    def g(F):
        o = person(F, 'god', lean=10 + 3 * snap(t, .9, .4) + wave(t, .4), hip=(0, 0, 63), hands=((30 + tick, 25, 104 + 22 * up), (28, -26, 86)), palm=((1, -.25, 0), (0, 0, -1)), grip=(1.5, .3), head=(4 * wave(t, .35) - 5 + 8 * dn, 0 + nod + 6 * dn, 4 * wave(t, .3)), smile=1.7 if q else 1.9, open=gm, round=float(W._m('round', T0 + t)) if q else 0, brow=.25 + .2 * wave(t, .5), lid=.24 + .75 * blink(t, .62, 1.9), gaze=(0, .05 - .5 * dn), st=.2); extra(F, 'god', o, 1)
    put('god', g, .0, 3.05, 0, -90, k=.0115)
    put('rb', lambda F: redbutton(F, on=1), .07, 1.98, DTOP, -90)
    gl = snap(t, .30) ; b = snap(t, 1.60)
    put('hero', lambda F: hero8(F, .5, head=(20 - 40 * gl + 62 * b - 8 * snap(t, 2.1), 2 + 16 * b, 0), hx=(0, 1 * wave(t, .6)), lid=.36 - .30 * b * (1 - snap(t, 2.2)) + .6 * blink(t, .9), open=hm, st=.05), -.325, 2.32, DTOP, -74)
if __name__ == '__main__': W.run(6, draw, cam)
