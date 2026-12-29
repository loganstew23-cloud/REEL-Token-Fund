"""09: 12 people stuck in a box since breakfast (T0 17.58, 2.75 s). Slow slide past the packed jury box, the hero walks the ledge in front like an inspector"""
from kit_r2 import *
T0 = 17.58; DX = .455; UP = 13; LEDGE = .40; STOP = 2.0
def zz(t, r): return 3 * wave(t, r)
def acts(t):
    """what each of the twelve does. 0-5 front (left to right), 6-11 behind"""
    fan = 24 * wave(t, 3.1); jig = abs(wave(t, 2.7)); kn = wave(t, 2.3); gum = .3 + .7 * ((t * .42 + .25) % 1); nap = 1 - abs(wave(t, .27)); push = wave(t, .9)
    def paper_fan(F, o): suit(F, o['torso'], fork=0, tie='#ffd24a', lapel='#d84434'); h = A3(o['hold'][1]); M = Tr(*h) @ Rz(fan) @ Ry(-12); [bx(F, (0, (i - 2) * 4.2, 13), (.8, 4.4, 17), ('#ffffff', '#c8ff3a')[i % 2], M @ Rx((i - 2) * -9), seed=i) for i in range(5)]
    def knit(F, o):
        a, b = A3(o['hold'][0]), A3(o['hold'][1]); F.tube([a + [-3, 2, -2], b + [4, 6, 8]], .7, GOLD, 6, lump=0, mat='horn'); F.tube([b + [-3, -2, -2], a + [4, -6, 8]], .7, GOLD, 6, lump=0, mat='horn'); m = (a + b) / 2
        for i in range(12): u, v = i / 12, (i + 1) / 12; P = lambda q: m + A3((6 + 7 * min(1, q * 5), 34 * q * (q > .25) + 0, -3 - 21 * min(1, q * 3))); F.tube([P(u), P(v)], 7.5, ('#ff4f9a', '#ffe14a')[i % 2], 7, .22, side=(0, 1, 0) if u < .3 else (1, 0, 0), lump=.05, seed=i)
    def bubble(F, o): F.blob(ap(o['head'], (11.2 + 3.4 * gum, 0, -5.2)), (6.6 * gum,) * 3, '#ff7ab8', 3, .01, mat='wet')
    def sweat(F, o): tears(F, o['head'] @ Tr(-1.0, 0, 8), t * .7, .9, 3)
    def box(F, o):
        h = (A3(o['hold'][0]) + A3(o['hold'][1])) / 2; M = Tr(*h) @ Ry(58 + 6 * wave(t, 4.2)); bx(F, (0, 0, 0), (17, 20, 1.6), '#22b4d8', M); [bx(F, (s * 8, 0, 4), (1.4, 20, 8), '#22b4d8', M) for s in (1, -1)]; [bx(F, (0, s * 9.6, 4), (17, 1.4, 8), '#1b93b2', M) for s in (1, -1)]
        for i in range(3): u = (t * 1.3 + i * .37) % 1; F.blob(h + [9 + 2 * i, (i - 1) * 4, -4 - 30 * u * u], (.9, .9, .9), '#e8b25a', 1, .1)
    def watch(F, o): w = A3(o['wrist'][0]); F.blob(w + [2, -1, 3], (3, 3, 2), GOLD, 2, .02, mat='horn'); F.blob(w + [2, -1, 4.6], (2, 2, .9), '#ffffff', 1, .02)
    wv = wave(t, 2.0)
    return {0: dict(f=paper_fan, hands=((26, 12, 58), (27, -8, 86)), palm=((0, 0, -1), (0, 1, 0)), grip=(.4, .8), head=(8 * wave(t, .3), -8, 4), brow=.7, lid=.5, smile=-.5),
     1: dict(f=knit, hands=((25, 9 + kn, 68), (25, -9 - kn, 68)), palm=((0, -1, 0), (0, 1, 0)), grip=(.8, .8), head=(5 * wave(t, .4), 24, 0), lid=.4),
     2: dict(f=bubble, twist=4, lean=0, head=(-6, -4 + 6 * nap, 26 + 4 * nap), lid=1, hands=((22, 12, 56), (22, -12, 56)), smile=-.2),
     3: dict(f=sweat, hip=(0, 2.0 * wave(t, 2.7), 47 + 4 * jig), hands=((20, 5, 60), (20, -4, 62)), feet=((32, 3, 5 * jig, 0), (32, -3, 5 * (1 - jig), 0)), head=(20 * wave(t, .8), -6, 5 * wave(t, 2.7)), brow=1, lid=0, smile=-.9),
     4: dict(f=box, hands=((26, 11, 86), (26, -11, 86)), palm=((0, -1, 0), (0, 1, 0)), grip=(.6, .6), head=(0, 16, 6), lid=.25, brow=.8, smile=-.8, lean=2),
     5: dict(f=watch, hands=((24, 5, 76), (24, 4 + 1.5 * jig, 83)), palm=((0, 0, -1), (0, 0, -1)), head=(8, 26, 0), brow=-.8, smile=-.7),
     6: dict(lean=-6, head=(8, -26 - 5 * nap, 12), lid=1),
     7: dict(hands=((14, 24 + 7 * wv, 130 + 2 * wv), (24, -10, 58)), palm=((1, 0, .1), (0, 0, -1)), grip=(.05, .4), hip=(0, 0, 50 + 3 * abs(wv)), head=(-6, -4, -8 * wv), brow=.8, lid=0),
     8: dict(twist=-10 + 14 * push, hip=(0, 2.5 * push, 47), lean=8, head=(-46, 3, 0), brow=-1, lid=.25, smile=-.8), 9: dict(twist=10 + 14 * push, hip=(0, 2.5 * push, 47), lean=8, head=(44, 3, 0), brow=-1, lid=.25, smile=-.8),
     10: dict(hip=(0, -2, 47), lean=6, head=(-12, 18 + 5 * nap, -30), lid=1), 11: dict(lean=22, hands=((30, 8, 84), (30, -8, 84)), palm=((-.3, 0, 1), (-.3, 0, 1)), head=(6 * wave(t, .3), -4, 7 * wave(t, .2)), lid=.6, smile=-.7)}
def draw(t):
    m = talk(T0 + t)['open']; k = acts(t)
    for i in range(6): a = k[i]; h_ = a.get('hip', (0, 0, 47)); a['hip'] = (h_[0], h_[1], h_[2] + UP); a['hands'] = tuple((p[0], p[1], p[2] + UP) for p in a['hands'])       # front row sits higher: their hands show over the rail
    for i in range(6, 12): a = k[i]; h_ = a.get('hip', (0, 0, 47)); a['hip'] = (h_[0], h_[1], h_[2] + 15); a['hands'] = tuple((p[0], p[1], p[2] + 15) for p in a.get('hands', ((24, 11, 58), (24, -10, 58))))
    put('ledge', lambda F: [bx(F, (0, 0, 0), (26, 338, 5), mix(WOOD, '#000000', .25)), bx(F, (-3, 0, -24), (16, 330, 44), WOOD2)], 0, 2.16, LEDGE - .025, -90)
    jury(t, kw=k, dx=DX, st=.34)
    v = .50; s = .52; d = v * min(t, STOP); ph = d / bstride(s) + .12; e = ease((t - STOP) / .12); q = birdstep(ph); q['hx'] = (q['hx'][0] * (1 - e), 2 * m); x = -.68 + d
    def h(F): o = hero(F, s, **q, head=(-52 - 30 * snap(t, .30) + 30 * snap(t, .60) + 104 * snap(t, 1.10) - 104 * snap(t, 1.62) + 14 * snap(t, 2.1), 4 - 5 * m - 20 * snap(t, 1.10) + 20 * snap(t, 1.62), 5 * snap(t, 1.62)), lid=.36 + .12 * snap(t, 2.04) + .9 * blink(t, .60, 1.62, 2.4), st=.045, open=m); crumbs(F, o['body'])
    put('hero', h, x, 2.13, LEDGE, -28 * e)
def cam(t): k = t / 2.75; x = -.72 + 1.20 * k; aim((x, .25, 1.42), (x + .06 - .12 * k, 2.6, 1.07), 73, 2.4, 6)
if __name__ == '__main__': import world as W; W.run(9, draw, cam, place='jury')
