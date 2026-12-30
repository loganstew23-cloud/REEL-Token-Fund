"""24: don't do shit (T0 45.08, 1.08 s) Hero on the edge of the giant desk: slow look at the pencil, foot pushes it off on 'shit' (.62), he watches it fall"""
from kit_r4 import *
T0 = 45.08; EY = DESK[1] - .56; K0 = .58; HX, HY, YAW = .06, 1.885, -74
def cam(t): k = ease(t / 1.08); f = ease((t - .72) / .3); aim((-1.12 + .04 * k, .78 + .04 * k, 1.10), (.05, 1.74, .90 - .05 * f), 60 + 2 * k, 1.5, 5)
def draw(t):
    office(t, pencil=0, lamp=0, spin=30 * t); m = talk(T0 + t)['open']; a = ease((t - .36) / .16); p = ease((t - K0) / .12); r = ease((t - .84) / .14); fx = 8 + 6 * a + 26 * p - 32 * r; fz = 12 * a - 4 * p + 1 * (p > 0) - 5 * r * (1 - r)
    put('hero', lambda F: hero7(F, .56, tie=1, sw=6 * p * (1 - r) * wave(t, 3), st=.045, open=m, feet=((-3, 7, 0), (fx * (1 - r) + 4 * r, -7, max(0, fz * (1 - r)))), roll=-6 * a * (1 - r), head=(-8 * snap(t, .12) + 26 * snap(t, .92) * 0, 8 + 14 * snap(t, .12) - 14 * snap(t, .40) + 26 * snap(t, .74), 14 * snap(t, .78)), hx=(7 * snap(t, .76), -4 * snap(t, .76)), lid=.42 + .9 * blink(t, .46) - .12 * snap(t, .76)), HX, HY, TOP, YAW)
    # pencil: lies along the edge, rolls out, tips over, falls (9.8 m/s2) and tumbles
    c, s = math.cos(math.radians(YAW)), math.sin(math.radians(YAW)); u = max(0, t - K0); d = .03 + .45 * u + .05 * ease(u / .06); z = TOP + .012; lx, ly = HX + .23 * c - .035 * s * -1, HY + .23 * s + 0
    x, y = lx + .15 * d * (u > 0), ly - (d if u else 0); f = max(0, t - K0 - .06); z = max(.03, z - 4.9 * f * f)
    put('pcl', lambda F: pencil_(F, Rz(-20 + 160 * f) @ Ry(520 * f * (z > .03)) @ Sc(1.25)), x, y, z, 0)
if __name__ == '__main__': import world as W; W.run(24, draw, cam)
