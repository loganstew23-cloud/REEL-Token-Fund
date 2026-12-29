"""19: Tony crying and shit. (T0 37.92) BIG Tony, hat off, dabs his face with it, wrings it out on 'crying' (.48): the water hits the hero, who stands in it like a bird bath, deadpan"""
from world import *; from kit_r3 import *
T0 = 37.92; TX, TY, K, TB = -.21, 2.30, 1.14, .74; H = (.13, 1.74, TB); WR = .46
def wet(F, a, b, w, t):
    """the baker's hat as a twisted wet rag from hand a to hand b, w 0 limp .. 1 wrung"""
    a, b = A3(a), A3(b); d = unit(b - a); n = 9; u_ = unit(np.cross(d, (0, 0, 1))); v_ = np.cross(d, u_)
    P = [a - d * 7 + (b - a + d * 14) * (i / (n - 1)) - A3((0, 0, 5 * (1 - w) * math.sin(math.pi * i / (n - 1)))) for i in range(n)]; R = [(6.2, 5.0, 3.6, 5.6, 6.6, 6.0, 4.0, 5.6, 8.0)[i] * (1 - .28 * w * (i % 8 > 0)) for i in range(n)]
    F.tube(P, R, '#a9cfe6', 12, .8, seed=3, lump=.10)
    for s in range(3):                                                     # folds run round it, tighter when wrung
        Q_ = [P[i] + (u_ * math.cos(s * 2.1 + i * (.35 + .75 * w)) + v_ * math.sin(s * 2.1 + i * (.35 + .75 * w))) * R[i] * .86 for i in range(n)]; F.tube(Q_, 1.5, '#7fb2d2', 6, seed=s, lump=.05)
    # his hat's fat puffy top bulges out behind the left fist, so it still reads as the baker's hat
    c = a - d * 12
    for i in range(6): e = i * math.pi / 3; F.blob(c - d * 3 + (u_ * math.cos(e) + v_ * math.sin(e)) * 5.2, (5.4, 5.4, 5.2), '#cfe6f4', 2, .05, seed=i)
    F.blob(c - d * 7, (6.5, 6.5, 6.5), '#cfe6f4', 2, .05, seed=9)
def draw(t):
    m = talk(T0 + t)['open']; row(3.75, 420); q = lambda f, p=0: wave(t, f, p); wr = snap(t, WR - .12, .16); sq = wr * (.75 + .25 * q(2.6)); sob = abs(q(2.3)); go = snap(t, WR - .34, .24)
    for i, (x, who, c) in enumerate(((-1.10, 'jogger', 0), (-.62, 'gran', 1), (.12, 'oldman', 0), (.62, 'auntie', .9), (1.12, 'cousin', 0))): sitter(t + 1.3 * i, who, x, 3.75, -90 + 5 * (i % 3) - 5, .45, .4 * i, name=f'm{i}', cry=c, **(dict(lid=.85 + .1 * q(.3), head=(16, 24, 10)) if i == 2 else {}))
    put('desk', lambda F: desk(F, 200, 62), 0, 1.62, 0, -90)
    # both hands: from the cheek (dabbing) out to over the hero, twist against each other
    A, Bb = mix3((30, 16, 104), (43, 40, 113 + 1.5 * q(2.6)), go), mix3((30, -12, 100), (46, 7, 110.5 - 1.5 * q(2.6)), go); tw = .55 * sq
    def tony(F):
        o = person(F, 'tony', hip=(0, 0, 62.5 + .8 * sob), lean=6 + 3 * sob + 3 * go, twist=20 * go, feet=((0, 11, 0, 0), (0, -11, 0, 0)), hands=(A, Bb), palm=((-.25, -.8, -.5 + tw), (-.1, .7, -.6 - tw)), grip=(.85, .85), elbow=((-.2, 1, -.8), (-.2, -1, -.9)), head=(key(t, (0, 0), (.3, 0), (.5, -8), (1.42, -14)), 3 + 7 * sob, -6 + 3 * q(1.1)), lid=.30 + .22 * sob, brow=1.0, smile=-.9, st=.21, hat=False); extra(F, 'tony', o); bawl(F, o['head'], t + .6, 1.8, 8)
        wet(F, o['hold'][0], o['hold'][1], wr, t)
    put('tony', tony, TX, TY, 0, -90, k=.01 * K); src = A3(world_(mix3(A, Bb, .32), TX, TY, 0, -90, .01 * K)) * 100
    top = (H[2] + .43) * 100
    def water(F):
        u0 = t - WR; F.blob((H[0] * 100, H[1] * 100, TB * 100 - 3), (.5, .5, .5), '#a8deff', 1)
        if u0 <= 0: return
        for i in range(80):                                                # loose stream out of the rag, splashes off his head
            R = lambda n: (math.sin(12.9 * i + 78.2 * n) * 43758.5) % 1
            T = u0 * 1.0 - R(1) * .32; T = T % .32 if T > 0 else -1
            if T < 0: continue
            x, y = src[0] + 9 * (R(2) - .5), src[1] + 5 * (R(3) - .5); z = src[2] - 6 - 60 * T - 490 * T * T; r = .8 + 1.4 * R(4)
            if z < top + 1 and i % 3: F.blob((x, y, max(z, top)), (r, r, r * 1.2), '#a8deff', 1, .02, mat='wet') if z > top - 3 else None
            elif z > top: F.blob((x, y, z), (r, r, r * 1.9), ('#8fd4ff', '#c4ebff')[i % 2], 1, .02, mat='wet')
        for i in range(26):
            R = lambda n: (math.sin(9.7 * i + 61.3 * n) * 43758.5) % 1
            T = u0 - .14 - .5 * R(1)
            if T < 0: continue
            T = T % .5; a = 6.283 * R(2); v = 25 + 55 * R(3); z = top + 3 + (30 + 90 * R(4)) * T - 490 * T * T; r = .4 + .8 * R(5)
            if z > TB * 100 + .5: F.blob((src[0] + math.cos(a) * (5 + v * T), src[1] + math.sin(a) * (5 + v * T) - 3, z), (r, r, r * 1.2), ('#8fd4ff', '#c4ebff')[i % 2], 1, .02, mat='wet')
        p = ease((u0 - .15) / .6); p > .02 and F.blob((H[0] * 100, H[1] * 100 - 3, TB * 100 + .1), (26 * p, 15 * p, .5), '#a8deff', 3, .05, mat='wet')
    put('water', water, 0, 0)
    hit = snap(t, WR + .14, .08); sh = bump(t, 1.12, .05, .2)
    def h(F): o = hero(F, .42, z=-3 * hit, pitch=2, head=(key(t, (0, 30), (.10, 30), (.22, 4), (.40, 4), (.50, 10), (1.10, 10)) + 26 * sh * wave(t, 9), 2 + 5 * hit - 4 * m, 4 * sh * wave(t, 9, .3)), hx=(0, -3 * hit), lid=clamp(.36 + .18 * hit + .6 * bump(t, WR + .13, .05, .10)), st=.05, open=m, wings=(-34 + 5 * wave(t, 7), -34 - 5 * wave(t, 7)) if hit > .4 else None); crumbs(F, o['body'])
    put('hero', h, *H, -96)
def cam(t): k = t / 1.42; aim((-.02 + .05 * k, -.08 + .08 * k, 1.46), (.02, 2.0, 1.215), 75 + 5 * k, 2.0, 5)
if __name__ == '__main__': import world as W; W.run(19, draw, cam, place='room')
