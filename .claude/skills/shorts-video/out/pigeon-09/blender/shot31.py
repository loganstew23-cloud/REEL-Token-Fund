"""31: I said, "Girl, what the fuck kind of app is this?" (T0 44.83). From above: he sits in the middle of the big plate, lettuce ring, lemon slice on his head; looks left, right, between his feet, wings out; on 'app' his head snaps up to us, eyes wide; her knife and fork slide in from both sides over him"""
from kit_r4 import *
T0 = 44.83; P0 = (.0, 2.12)
def cam(t): k = ease(t / 2.42); aim((-.10 + .14 * k, 1.42 + .05 * k, 1.93 - .06 * k), (.0, 2.17 - .01 * k, .955), 66 + 8 * k, 1.15, 6)
def draw(t):
    dinner(t, vase=0, men=0, plate=0); m = talk(T0 + t)['open']; platter(t, *P0)
    up = snap(t, 1.53, .12); L_, R_, D_ = snap(t, .12) - snap(t, .60), snap(t, .60) - snap(t, .98), snap(t, .98) - snap(t, 1.53); w = snap(t, .80, .16) * (1 - .55 * snap(t, 1.60, .2)) + .10 * wave(t, 1.4) * (t > .9); w = max(0, w)
    yw = 48 * L_ - 50 * R_ + 6 * D_ - 3 * up + 7 * (snap(t, 1.98) - snap(t, 2.2)); pt = -16 * (1 - up) + 30 * D_ - 46 * up - 6 * m
    def bird(F):
        tip = lambda s: tuple(A3((14 - 2 * w, (24 + 32 * w) * s, -10 + 26 * w))); i0 = len(F.P)
        o = hero2(F, (tip(1), tip(-1)), z=-17 + .3 * wave(t, .8), pitch=-16 - 3 * m, feet=((17, 9, 7), (18, -9, 7 + 3 * max(0, wave(t, 1.7)))), head=(yw, pt, 8 * L_ - 8 * R_ + 8 * (snap(t, 1.98) - snap(t, 2.2))), hx=(1 + 3 * D_, 0), lid=.36 - .30 * up + .7 * blink(t, .60, .98), gaze=(0, -.3 + .5 * up), st=.04, open=m, tuft=.9 * up * math.exp(-3 * max(0, t - 1.6)), akw=(dict(pole=(-.3, 1, -.1), fd=(-.8, .1, -.5)),) * 2)
        glaze(F, i0, len(F.P) - 3, tint=(1.10, 1.06, .86), k=.75); coat(F, o['body'], 1.0, '#b3a878'); s = .7 * math.exp(-5 * max(0, t - 1.6)) * wave(t, 6) * (t > 1.6)
        lemon(F, o['head'] @ Tr(.22, .12, 1.07) @ Rx(-10 + 12 * s) @ Ry(24) @ Sc(1 / 7.75), 5.4); sprig(F, o['head'] @ Tr(-.25, -.45, .80) @ Rz(-120) @ Ry(-30) @ Sc(1 / 7.75), 8, 9)
        return o
    put('hero', bird, *P0, TOP + .025, -90); c = ease((t - 1.05) / .55); d = 3 * wave(t, 1.3)
    h = ((50 + 10 * c, 66 - 30 * c + .4 * d, 116 - 3 * c), (50 + 10 * c, -66 + 30 * c - .4 * d, 116 - 3 * c + .5 * d))
    lady(t, bib_=1, fork=1, y=2.96, lean=9, hands=h, tool=((.32, -.95, -.30), (.32, .95, -.30)), head=(0, 24, 3 * wave(t, .5)), pup=.62, gaze=(0, -.5), lid=.2)
if __name__ == '__main__': import world as W; W.run(31, draw, cam)
