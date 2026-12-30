"""21: That's my best friend now. (T0 39.67, 1.42 s) Side by side at the cooler: she holds one paper cone for herself and one for him, same sip on 'best' (.45), then the same slow side eye (1.0)"""
from shot20 import *
T0 = 39.67; LX, LY, LYAW = -.17, 2.33, -86; HP, HYAW = (CO[0] - .02, CO[1], 1.108), -94
def cam(t): k = ease(t / 1.42); aim((.24 - .05 * k, .52 - .08 * k, 1.46), (.055, 2.35, 1.42), 74, 1.8, 5)
def draw(t):
    crowd(t + 4); water(t + 2.6, 1, .5 * (t < .5), .77); m = talk(T0 + t)['open']; a = ease((t - .22) / .20) * (1 - ease((t - .80) / .18)); e = snap(t, .98, .16); gulp = a * abs(wave(t, 3)); out = {}
    def h(F):
        o = hero7(F, .60, st=.045, open=m * (1 - .75 * a), head=(-6 + 4 * wave(t, .5) * (1 - a) + 16 * e, -2 - 5 * m * (1 - a) + 16 * a, 0), hx=(2 * a, 1.2 * gulp), lid=.36 + .34 * a * (t < .85) + .9 * blink(t, .10) + .12 * e, gaze=(-.9 * e, 0), feet=((-4, 7, 0), (4, -7, 0))); return o
    put('hero', h, *HP, HYAW)
    hw = A3((.13, 2.00, 1.44)) + A3((.088, .015, .105)) * a; lw = A3((-.29, 2.00, 1.17)) + A3((.115, .035, .15)) * a                       # rims of his and her cone (m)
    def l(F):
        L_ = lambda p: loc(LX, LY, LYAW, p, .11)
        CM = [Tr(*L_(p)) @ Ry(-50 * a) for p in (hw, lw)]; gr = [tuple(ap(C, (0, 0, -7))) for C in CM]
        o = person(F, 'water', **(dict(hip=(0, 0, 63), lean=4, twist=2 * wave(t, .4), hands=gr, palm=((.5, .9, 0), (.4, 1, 0)), grip=(.62, .62), elbow=((-.4, .8, -.9), (-.4, -.8, -.9)), head=(4 * wave(t, .5) * (1 - a) + 16 * e, 1 - 9 * a, -3 * e), gaze=(-.9 * e, 0), smile=.7 * (1 - a), round=.7 * a, lid=.08 + .5 * a * (t < .85) + .9 * blink(t, .10) + .22 * e, st=.2) | dress('water'))); extra(F, 'water', o)
        for C in CM: cone(F, C @ Tr(0, 0, -11) @ Sc(1.3))
    put('lady', l, LX, LY, .11, LYAW)
if __name__ == '__main__': import world as W; W.run(21, draw, cam)
