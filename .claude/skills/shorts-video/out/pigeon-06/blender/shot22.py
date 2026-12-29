"""22: I said, "Nah, ain't no mirror in this bitch." (T0 43.67, 2.67 s). Hero leans to the microphone, dead sure; the judge behind leans in and can not believe it"""
from kit_r4 import *
T0 = 43.67; X, Y = .19, 1.10
def draw(t):
    m = talk(T0 + t)['open']; ln = ease((t - .30) / .28); nah = snap(t, .73, .1) - 2 * snap(t, .92, .1) + 2 * snap(t, 1.10, .1) - snap(t, 1.27, .1); hit = snap(t, 1.63) - snap(t, 2.0); end = snap(t, 2.17, .1)
    b = max(0, t - 2.24); wob = end * 9 * math.exp(-5 * b) * math.sin(26 * b)                                   # last word: beak bumps the microphone, it swings
    put('stand', stand, X, Y + .27, 0, -90); put('mic', lambda F: (F.tube([(0, 0, 0), (0, 0, 2)], 4.2, '#2a2c34', 12, lump=0, mat='horn'), mic(F, (0, 0, 1), (9 - .5 * wob, 4 + .4 * wob, 34 - .1 * wob))), X - .27, Y + .005, .935, -100)
    with slide(.10, .55):
        put('bench', bench_, 0, BY, 0, -90); put('throne', throne, 0, BY + .55, .98, -90); jd = ease((t - 1.35) / .5)
        judge(t, up=.12 + .28 * jd, st=.3, lean=6 + 17 * jd, hands=((36, 19, 63), (36, -19, 63)), head=(8 + 6 * wave(t, .6) * (1 - jd), 2 + 9 * jd, 9 * ease((t - 1.8) / .3)), lid=.35 * (1 - jd) + .9 * blink(t, .5, 2.05, 2.3), brow=.9 * jd, smile=-.7 * jd)
        stander(t, 'bailiff', .62, BY - .5, -110, st=.35, p=1.2, head=(-10 + 26 * snap(t, 1.75, .25), 2, 0))
    def h(F):
        o = hero(F, .5, pitch=9 * ln + 3 * end, head=(26 - 22 * ln + 24 * nah + 46 * hit * (1 - end), 6 - 8 * m + 8 * end, 5 * ln + 9 * hit), hx=(13 * ln + 3.5 * end, -3 * ln + 1.5 * m), lid=.36 + .14 * end + .9 * blink(t, .3, 1.3, 2.05), st=.045, open=m); crumbs(F, o['body'], 7)
    put('hero', h, X, Y, .935, -143)
def cam(t): k = t / 2.67; aim((-.12 + .06 * k, -.10 + .06 * k, 1.38), (.02, 1.10, 1.283), 82 + 7 * k, 1.12, 8)
if __name__ == '__main__': import world as W; W.run(22, draw, cam, fill=(1.8, -32, 26))
