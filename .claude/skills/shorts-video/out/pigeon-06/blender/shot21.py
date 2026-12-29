"""21: I looked left, I looked right. (T0 41.75, 1.92 s). Hero on the rail, crumbs fly on every snap; the whole jury looks with him"""
from kit_r4 import *
T0 = 41.75; A, B = .40, 1.36; H = (0, 1.25)
def turn(t, d=0): return snap(t, A + d) - 2 * snap(t, B + d, .14)          # 1 = his left (right in the picture), -1 = his right
def draw(t):
    m = talk(T0 + t)['open']; g = turn(t); kw = {}
    for i in range(12):
        d = .13 + .10 * ((i * 7) % 5) / 4; u = turn(t, d); j = max(0, 1 - abs(t - A - d) / .16) + max(0, 1 - abs(t - B - d) / .18); idle = 1 - snap(t, A + d)
        kw[i] = dict(head=(62 * u + idle * (42 * math.sin(2.1 * i) + 6 * wave(t, .8, .3 * i)), 4 - 6 * j + 10 * idle * (i % 3 == 0), 5 * u * (-1) ** i), twist=16 * u, lean=6 + 8 * abs(u) + 3 * wave(t, .5, .2 * i), brow=.7 * (1 - idle), lid=.05 + .3 * idle + .9 * blink(t, .75 + .04 * i))
    jury(t, y=3.05, kw=kw); put('stand', stand, H[0], H[1] + .27, 0, -90)
    def h(F):
        o = hero(F, .5, pitch=-2 - 2 * m, roll=-5 * g, head=(66 * g + 3 * wave(t, .7), 0 - 5 * m, 6 * g), hx=(0, 4 * abs(g) + m), lid=.36 - .12 * abs(g) + .9 * blink(t, 1.0, B + .03), st=.045, open=m); crumbs(F, o['body'], 9)
        shed(F, t, A + .03, 1, 16, 3); shed(F, t, B + .03, -1, 18, 5); shed(F, t, B + .10, -1, 6, 8)
    put('hero', h, *H, .935, -90)
def cam(t): k = t / 1.92; aim((.05 - .08 * k, -.08 + .07 * k, 1.44), (0, 1.25, 1.225), 84 + 4 * k, 1.27, 8)
if __name__ == '__main__': import world as W; W.run(21, draw, cam, place='jury', fill=(1.8, -32, 26))
