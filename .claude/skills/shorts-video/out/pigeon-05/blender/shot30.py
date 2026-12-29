"""30: He said, 'hell YEAH' (T0 55.17). Unc pulls the fork out of the breast pocket and wipes it on his tie"""
from kit_r5 import *
T0 = 55.17
P0, P1, P2 = (7, -9, 122), (-10, 6, 136), (-5, 15, 109)                    # pocket, up in the light, at the tie
def fhand(t):
    p = track(t, (0., (-6, 4, 112)), (.12, P0), (.20, P0), (.46, P1), (.72, P1), (.84, P2)); w = ease((t - .80) / .1); s = 5 * w * wave(t, 3.2); return (p[0], p[1] - .6 * s, p[2] + .6 * s)
def draw(t):
    m = talk(T0 + t)['open'] * (t > .5); box(); h = fhand(t); got = t > .20; k = ease((t - .22) / .2); q = ease((t - .72) / .12)
    def f(F, o): got and hold_fork(F, o, vb(*mixp(mixp((-.2, -.2, -1), (.05, .05, 1), k), (.55, -.70, .42), q)))
    unc(t, up=1, fork=0 if got else 1, f=f, lid=.12 + .9 * blink(t, .15, 1.3), smile=.8, open=m, brow=.7 * snap(t, .6), head=(18 + 4 * wave(t, .6) - 8 * snap(t, .22) + 8 * snap(t, .6), 8 * (snap(t, .05) - snap(t, .5)) - 5 * m + 3 * snap(t, .9), 4 * wave(t, .5)), hands=(hb(2, -30, 95), hb(*h)), palm=(vb(0, 0, -1), vb(.5, -.6, 0)), grip=(.2, .85), elbow=(vb(.5, -1, .2), vb(.2, 1, -.8)), st=.2)
    put('hero', lambda F: hero(F, .5, head=(-4 - 10 * snap(t, .5), -8 - 6 * snap(t, .32), 7 * snap(t, .5) - 7 * snap(t, 1.0)), lid=.12 + .9 * blink(t, .7), pitch=wave(t, 1)), *bp(-42, -14, 101), 6)
def cam(t): aim((-.50, .62 + .06 * t, 1.62), (.075, 2.2, 1.40), 62, 1.68, 5)
if __name__ == '__main__': import world as W; W.run(30, draw, cam)
