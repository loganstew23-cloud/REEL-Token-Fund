"""17: So I took a shit on the big report (T0 32.17, 1.83 s). The golden report on its velvet cushion; hero squats on it, plop on 'shit' (.61), the smiling faces round the table freeze. He shakes his tail and looks at us"""
from kit_r3 import *
T0 = 32.17; HX, HY, TZ = -.02, 1.70, .74; TOP = TZ + .180; PL = .61; HYAW = 198
def cam(t): d = t / 1.83; k = ease((t - .62) / .5); aim((.10 - .12 * d, -.15, 1.52), (.0, 1.9, 1.09 + .02 * k), 65 + 3 * d - 3 * k, 1.8, 6)
SEAT = (('hr', -.88, 2.68, -72, .1), ('boss', -.47, 2.86, -82, .45), ('water', .34, 2.95, -96, .7), ('bigman', .82, 2.78, -110, .25))
def draw(t):
    floor(); back('wall', 4.3, band='#8a4fd0'); side(1, 2.6); side(-1, 2.6); m = talk(T0 + t)['open']
    put('tb', lambda F: longtable(F, 320, 112), 0, 1.92, 0, 90); put('rep', lambda F: report(F, 0, .84), HX, HY, TZ, -90)
    c, s = math.cos(math.radians(HYAW)), math.sin(math.radians(HYAW)); pl = (HX - .165 * c, HY - .165 * s - .035, TOP)
    a = t - PL + .08
    if a > 0: z = max(0, .10 - 4.9 * a * a); q = 1 + .35 * math.exp(-16 * max(0, a - .14)) * math.sin(50 * max(0, a - .14)) * (a > .14); put('plop', lambda F: (setattr(F, 'M', np.diag([2 - q, 2 - q, q, 1.0])), poop(F, (0, 0, 0), .66)), pl[0], pl[1], pl[2] + z)
    sq = snap(t, .22, .16) * (1 - snap(t, .68, .14)); st_ = sq * (1 - snap(t, PL)) * wave(t, 13); wag = clamp((t - .82) / .05) * (1 - ease((t - 1.12) / .1)) * wave(t, 9); us = snap(t, .10); up = snap(t, 1.02)
    put('hero', lambda F: hero7(F, .5, st=.045, open=m, z=-10 * sq, pitch=-15 * sq - 3 * up + st_, puff=1 + .09 * sq, tail=-40 * sq - 14 * abs(wag), roll=3 * wag, head=(-28 + 84 * us + 1 * st_ + 14 * snap(t, 1.36), -3 * sq + 3, 9 * snap(t, 1.02) - 14 * snap(t, 1.36)), lid=.36 + .34 * sq * (1 - snap(t, .66)) + .9 * blink(t, .98, 1.55), sw=9 * wag), HX, HY, TOP, HYAW)
    for i, (w, x, y, yw, p) in enumerate(SEAT): fr = snap(t, PL + .08 + .03 * i, .10); leaner(t, w, x, y, yw, (pl[0], pl[1], TOP + .16 * (1 - fr)), p, fr=fr, st=.28, lean=20 - 9 * fr, hw=17, round=.75 * fr)
    fr = snap(t, .74); stander(t, 'chart', .02, 3.55, -90, z=.12, st=.4, hands=((26, 6 + 9 * abs(wave(t, 2.6)) * (1 - fr), 112), (26, -6 - 9 * abs(wave(t, 2.6)) * (1 - fr), 112)), palm=((0, -1, 0), (0, 1, 0)), grip=(.1, .1), head=(0, 12, 0), smile=1 - 1.3 * fr, brow=fr, lid=.05, round=.6 * fr)
    for i, (x, y, yw) in enumerate(((-.62, 1.60, -80), (.62, 1.72, -110))): put('mg%d' % i, lambda F: mug(F, (0, 0, 0), 0, ('#ff4f9a', '#ffc52e')[i]), x, y, TZ, yw); put('pp%d' % i, lambda F: bx(F, (0, 0, .4), (21, 15, .8), '#ffffff', seed=i), x * .86, y + .30, TZ, yw + 12)
if __name__ == '__main__': import world as W; W.run(17, draw, cam)
