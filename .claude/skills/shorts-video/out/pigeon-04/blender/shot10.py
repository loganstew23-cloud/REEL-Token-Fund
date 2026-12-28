"""10: And they all looked at me (T0 20.08) Over the hero's shoulder: everybody stares at the stone man, on "me" every head snaps round"""
from kit_r2 import *
T0 = 20.08
def draw(t):
    x = T0 + t; m = talk(x)['open']
    put('hero', lambda F: hero(F, .5, head=(26 - 50 * snap(t, .22) + 40 * snap(t, .60) - 16 * snap(t, 1.0), 3 - 5 * m, 0), hx=(-7 * snap(t, 1.20), -3 * snap(t, 1.20)), pitch=1.2 * wave(t, .8), tail=6 * wave(t, .7) - 12 * snap(t, 1.2), puff=1 - .07 * snap(t, 1.2), open=m, st=.05, feet=((-2, 7, 0), (4, -7, 0))), -.02, .72, .52, 84)
    # who, x, y, z, yaw at us, head yaw before, moment of the snap, hands
    def who(w, X, Y, yaw, h0, d, hat=None, st=.27, f=None, lean0=0, z=0, sc=.01, **k):
        s = snap(t, 1.05 + d, .11); b = wave(t, .5, X * 2 + Y); br = k.pop('brow0', 0)
        def g(F):
            q = dict(hip=(0, 1.1 * b, 62.6), lean=4 + lean0 + .8 * b - 3 * s, twist=(h0 * .28 + 3 * b) * (1 - s), head=((h0 * .72 + 9 * wave(t, 1.5, X * 2)) * (1 - s), 3 * s + 1.5 * b + 6 * wave(t, 2.3, X * 3) * (1 - s), 5 * b * (1 - s) + (7 * math.sin(X * 9)) * s), gaze=(-.25 * (1 - s), -.05 * s), lid=.10 - .09 * s + .95 * blink(t, .35 + (X * 1.7) % .5, 1.36 if d > .05 else 9), brow=br * (1 - s) + 1.1 * s, st=st) | k
            o = person(F, w, hat=hat, **q) if w != 'stoneman' else statue(F, t, wipe=WIPE, **q); f and f(F, o)
        put(w, g, X, Y, z, yaw, sc)
    who('gran', -.27, 1.98, -80, 66, 0, sc=.0088, hands=((17, 6, 100), (17, -6, 100)), palm=((-1, .2, 0), (-1, -.2, 0)), grip=(.35, .35))
    who('teen', .30, 2.06, -98, -64, .05, beanie, sc=.0090, hands=((12, 30, 88 + 2 * wave(t, 1.6)), None), palm=((-.4, -.3, 1), None), grip=(.2, .4))
    p = ease((t - 1.08) / .2); who('auntie', -.55, 2.85, -78, 52, .03, church_hat, sc=.0109, hands=((22, 16, 104 + 3 * wave(t, 2.2)), (18, -8, 98)), palm=((-1, -.2, 0), (-1, .1, 0)), grip=(.3, .3))
    who('stoneman', .03, 2.95, -90, 34, .09, sc=.0113, hands=((26, 34, 98 + 3 * wave(t, 2.4)), None), palm=((1, 0, .3), None), grip=(.1, .4), smile=.4)
    who('tourist', .64, 2.90, -102, -58, .07, sc=.0109, hands=(None, mixp((38, -26, 104), (16, -12, 94), p)), palm=(None, mixp((0, 0, -1), (-1, .2, 0), p)), grip=(.4, .3))
    who('sculptor', -.20, 4.5, -86, 60, .10, st=.36, z=.12); who('oldman', .36, 4.7, -95, -75, .02, st=.36, z=.1)
def cam(t): k = ease(t / 1.5); aim((.10 - .05 * k, -.62, 1.62), (.02, 2.0, 1.17), 62 + 2 * k + 3 * ease((t - 1.05) / .2), 2.85, 5)
if __name__ == '__main__': import world as W; W.run(10, draw, cam)
