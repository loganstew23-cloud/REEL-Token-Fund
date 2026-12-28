"""14: Turns out that's a CRIME. (T0 26.08) mugshot: front, flash, a snap to profile on 'crime', flash"""
from kit_r3 import *
from props import tally
T0 = 26.08
def draw(t):
    m = talk(T0 + t)['open']; fl = max(0, 1 - abs(t - .30) / .07) + max(0, 1 - abs(t - 1.52) / .07); sun = bpy.data.objects['sun']; sun.data.energy = 2.4 + 7 * fl; k = snap(t, 1.16, .13); hop = math.sin(math.pi * clamp((t - 1.14) / .17)); yaw = -90 + 84 * k
    def w(F):
        wall(F, 340, 260, '#eef1f0')
        for i in range(9): z = 22 + 12 * i; bx(F, (4.3, 0, z), (.8, 340, 1.5 if i % 2 else .7), '#3c4650', seed=i)
    put('wall', w, 0, 2.0, 0, -90)
    put('stool', lambda F: (F.tube([(0, 0, 0), (0, 0, 44)], (7, 5), '#4a505c', 10, lump=0, mat='horn', side=(1, 0, 0)), F.tube([(0, 0, 44), (0, 0, 50)], 19, '#8a5a34', 20, lump=.005, side=(1, 0, 0), ends=False)), 0, 1.5, 0, 0)
    def f(F):
        sq = blink(t, .34) + blink(t, 1.58); o = hero(F, .5, z=-3 * snap(t, .02) + 9 * hop + .8 * wave(t, .9), pitch=-3, head=((-14 + 14 * snap(t, .12)) * (1 - k), 3 - 4 * m + 7 * snap(t, .62) * (1 - k), 9 * snap(t, .78) * (1 - k)), hx=(0, 2 * snap(t, .12)), feet=((-2, 7, 14 * hop), (4, -7, 14 * hop)), lid=clamp(.36 + .6 * sq - .2 * snap(t, .12), 0, 1), gaze=(-.75 * k, 0), st=.045, open=m)
        B = o['body']; p = ap(B, (36.5, 0, 7)); M = Tr(*p) @ Ry(-10); bx(F, (0, 0, -4), (1.4, 23, 14), '#1c2026', M, mat='horn'); tally(F, M @ Tr(1.0, 7.2, -.3), 10, '#eef1f0', h=7.4, gap=1.55, th=.55)
        for s in (1, -1): F.tube([ap(M, (0, 11 * s, 3.4)), ap(B, (30, 15 * s, 20)), ap(B, (13, 14 * s, 34)), ap(B, (2, 5 * s, 34))], .55, '#c9a24a', 6, lump=0)
    put('hero', f, -.045 * k, 1.5, .50, yaw)
def cam(t): aim((0, -.25 + .04 * t, .84), (.03 * snap(t, 1.16, .2), 1.5, .785), 122, 1.72, 5)
if __name__ == '__main__': import world as W; W.run(14, draw, cam, place='jail', sun=(2.4, 34, -22))
