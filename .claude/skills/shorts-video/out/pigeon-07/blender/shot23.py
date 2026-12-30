"""23: Big desk, corner window (T0 43.42, 1.67 s) Wide: huge corner office, tiny hero marches along the giant desk; on 'corner' (.84) wing out at the windows, where a man on a rope wipes the glass"""
from kit_r4 import *
T0 = 43.42
def cam(t): k = ease(t / 1.67); aim((-1.15 + .18 * k, .05 + .10 * k, 1.62), (.14, 2.7, .92), 33, 2.4, 8)
def draw(t):
    office(t, spin=-25 + 10 * t); m = talk(T0 + t)['open']; q = snap(t, .84)
    w = clamp(t / .78); x = -.62 + .62 * w; ph = 4 * w; st = lambda p: (9 * math.cos(2 * math.pi * p), 5 * max(0, math.sin(2 * math.pi * p)))
    f1, f2 = (st(ph), st(ph + .5)) if w < 1 else ((-2, 0), (6, 0)); yaw = -30 - 75 * snap(t, .80)
    put('hero', lambda F: hero7(F, .56, tie=1, sw=8 * wave(t, 1.6) * (w < 1), st=.06, open=m, feet=((f1[0], 7, f1[1]), (f2[0], -7, f2[1])), head=(50 * q - 40 * snap(t, 1.25), -3 - 5 * m, 0), hx=(4 * math.sin(4 * math.pi * ph) * (w < 1), 0), wings=(-60 + 95 * q + 10 * q * wave(t, 2), -65) if q > .02 else None, lid=.36 + .9 * blink(t, .5, 1.45)), x, DESK[1] - .15, TOP, yaw)
    c = 2 * math.pi * 1.1 * t; hy, hz = -22 + 11 * math.cos(c), 100 + 14 * math.sin(c)
    def g(F): o = person(F, 'staff', hip=(0, 0, 62), hands=((26, hy, hz), (20, -24, 62)), palm=((1, 0, 0), None), grip=(.1, .8), head=(8 * wave(t, .4), 4, 0), smile=.6, lid=.08 + .9 * blink(t, .7), st=.45, **dress('staff')); bx(F, (31, hy, hz), (5, 16, 12), '#ffc52e', seed=1)
    put('wash', g, -.88, 4.33, .45, -90)
if __name__ == '__main__': import world as W; W.run(23, draw, cam)
