"""13: Girl, same (T0 25.33, 1.33 s). Typist and hero peck face to face in one rhythm; on 'same' both stop and look at each other"""
from kit_r2 import *
T0 = 25.33; SAME = .73; Y = 1.25
def draw(t):
    m = talk(T0 + t)['open']; go = 1 - snap(t, SAME - .10); a = peck(t) * go; s_ = snap(t, SAME); tilt = 19 * snap(t, .92); bl = .9 * blink(t, .84, 1.16)
    station(t, .50, Y, 180, go=go, paper=0, bob=20, st=.2, dw=80, dd=130, dx=.28, head=(-6 * s_, 6 + 19 * a - 8 * s_, tilt), lean=13 + 6 * a, lid=.30 + .3 * a - .24 * s_ + bl, gaze=(0, -.7 * go), brow=.7 * s_)
    for i in range(9): r = np.random.RandomState(i); put('cr%d' % i, lambda F: F.blob((0, 0, .8), (1.1, 1.3, .9), ('#e8b25a', '#d99a4a')[i % 2], 1, .15), -.16 + .10 * r.uniform(-1, 1), Y - .02 + .14 * r.uniform(-1, 1), .74)
    def h(F): o = hero(F, .56, pitch=4 + 20 * a - 6 * s_, head=(-10 * s_, 6 + 40 * a - 6 * s_ - 4 * m, -tilt), hx=(4 + 6 * a, -26 * a + 1.5 * m), lid=.36 - .14 * s_ + bl, st=.045, open=m); crumbs(F, o['body'])
    put('hero', h, -.42, Y - .03, .74, 0)
    court(y=4.3, witness=0, desk_=0); judge(t, y=4.3, st=.4, lid=.95, head=(6, 16, 10)); stander(t, 'bailiff', -.6, 3.2, -80, p=.4); stander(t, 'blue', .95, 3.4, -100, p=.9)
def cam(t): k = t / 1.33; aim((-.03, .02 + .10 * k, 1.20), (-.02, Y, 1.07), 52 + 2 * k, 1.2, 6)
if __name__ == '__main__': import world as W; W.run(13, draw, cam)
