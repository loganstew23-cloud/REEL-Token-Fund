"""14: so I took a quiet SHIT (1.11): squat on the coffin, strain, tiny plop on a flower, the preacher opens one eye"""
from kit_r3 import *
T0 = 29.25; H = (-9, -12, 101); YAW = 6; TP = 1.11
def bird(t, m):
    sq = ease((t - .10) / .28) * (1 - .75 * ease((t - 1.36) / .16)); st_ = ease((t - .55) / .15) * (1 - snap(t, TP, .1)); sh = st_ * wave(t, 13); rel = snap(t, TP + .05, .15)
    turn = 24 * snap(t, .06) - 52 * snap(t, .30) + 34 * snap(t, .52) - 22 * snap(t, 1.36)
    return dict(z=-8 * sq + .4 * sh, pitch=-10 * sq, puff=1 + .16 * st_ + .02 * wave(t, 1.2), tail=-6 - 44 * sq, head=(-34 + turn + 1.2 * sh, 4 + 8 * st_ - 6 * m - 5 * rel, 3 * sh), hx=(-5 * st_, -7 * st_ + 2 * rel), feet=((-2, 11, 0), (4, -11, 0)), tuft=st_ + .4 * rel, lid=.36 - .3 * snap(t, .06) * (1 - snap(t, .52)) + .50 * st_ + .28 * rel * (1 - snap(t, 1.42)) + .5 * blink(t, .32), st=.045, open=m)
def fl(t): return 2.6 * ring_out(t, TP + .13, -1, 5, 7)
def draw(t):
    box(); unc(t, st=.34, hip=(0, 0, 63 + .5 * wave(t, .3))); put('bl', lambda F: blanket(F, x0=7, x1=44, z=119, t=t), *BOX)
    o = put('hero', lambda F: hero(F, .56, **bird(t, talk(T0 + t)['open'])), *bp(*H), YAW)
    v = wpt((-22, -5, 18), *bp(*H), YAW); z1 = 1.065 + fl(t) * .01; u = t - TP; z = max(z1 + .012, v[2] - 4.9 * u * u - .6 * u) if u > 0 else 0
    def f(F):
        flower(F, (0, 0, 0), 6.5, '#c2126e', 1); F.tube([(0, 0, -1), (0, 0, -9)], .9, '#3f8f4a', 5)
    put('fl', f, v[0], v[1], z1 - .02, 20, roll=4 * fl(t))
    if u > 0:
        s = u and (z <= z1 + .0121); q = (2.6, 2.6, 1.1) if s else (1.2, 1.2, 1.9); put('plop', lambda F: F.blob((0, 0, 0), q, '#fffdf4', 2, .10, mat='wet'), v[0], v[1], z)
    pk = snap(t, 1.26, .14); stander(t, 'preacher', -.42, 3.35, -78, st=.26, z=.34, name='pre', head=(-14 * 0 + 4 * wave(t, .3), 20 - 9 * pk, -4 * pk), lid=1, peek=pk, brow=.15, hands=((23, 3, 66), (24, -3, 65)), palm=((0, -1, 0), (0, 1, 0)), grip=(.25, .25), twist=0)
    for i, (w, x, y) in enumerate((('deacon', .32, 4.5), ('niece', -1.0, 4.4))): stander(t, w, x, y, -90, z=.30, p=.4 * i + .2, head=(3 * wave(t, .4, i), 24, 0), lid=1, hands=((22, 4, 60), (22, -4, 60)), palm=((0, -1, 0), (0, 1, 0)))
def cam(t): k = t / 1.67; aim((-.26 + .10 * k, -.10 + .10 * k, 1.60), (-.17, 2.1, 1.20), 86 + 5 * k, 2.1, 5)
if __name__ == '__main__': import world as W; W.run(14, draw, cam, place='altar', yaw=122)
