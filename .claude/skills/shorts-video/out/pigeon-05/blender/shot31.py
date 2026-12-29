"""31: 'You know how GOOD people cook when you DEAD?' (T0 56.75). Unc points the fork at a pan of mac on the shut half; hero looks fork, food, unc"""
from kit_r5 import *
T0 = 56.75
def draw(t):
    m = talk(T0 + t)['open']; a = track(t, (.0, 0.), (.30, 1.), (.90, 1.), (1.12, .0), (1.36, .0), (1.5, .55)); b = .6 * wave(t, 2.4) * a
    box(flowers=0); put('mac', lambda F: (mac(F, (-34, -6, 97.5), yaw=0), spray(F, (-76, 16, 99), .6)), *BOX)
    h = mixp((-6, 12, 126), (-10, 5, 119), a)
    unc(t, up=1, fork=0, f=lambda F, o: hold_fork(F, o, vb(*mixp((-.1, .05, 1), (-.9, -.25, -.55 + .1 * b), a))), lid=.1 + .9 * blink(t, .55, 1.62), smile=.7, open=min(1, 1.25 * m), brow=.8 * snap(t, .6) - .4 * snap(t, 1.2), head=(16 - 20 * snap(t, .28, .2) + 24 * snap(t, .95, .2) + 3 * wave(t, .7), 10 * snap(t, .28, .2) - 12 * snap(t, .95, .2) - 4 * m, 7 * snap(t, 1.4)), hands=(hb(-2, -31, 95), hb(h[0], h[1], h[2] + b)), palm=(vb(0, 0, -1), vb(.1, -.8, -.3)), grip=(.2, .85), elbow=(vb(.5, -1, .2), vb(.2, 1, -.8)), st=.2)
    f1, f2, f3 = snap(t, .35), snap(t, .80), snap(t, 1.30)
    put('hero', lambda F: hero(F, .5, pitch=2 + 5 * (f2 - f3) + wave(t, 1), head=(4 - 18 * f1 + 4 * f2 + 14 * f3, -10 + 6 * f1 + 34 * (f2 - f3), 9 * f3), hx=(5 * (f2 - f3), -4 * (f2 - f3)), lid=.36 - .26 * f1 + .9 * blink(t, .62, 1.72)), *bp(-70, -13, 101), 4)
def cam(t): aim((-.72 + .05 * t, .30, 1.68), (-.13, 2.2, 1.285), 59, 1.95, 6)
if __name__ == '__main__': import world as W; W.run(31, draw, cam)
