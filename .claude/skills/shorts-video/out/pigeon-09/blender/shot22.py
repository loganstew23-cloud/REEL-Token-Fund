"""22: It was a bag (T0 31.75). The delivery bag stands open like a mouth; hero on its rim peers in, the driver on the suitcase kicks him in head first on 'bag' (.53): only feet and tail stick out and kick; the driver jumps on the lid, it slams (.93), one feather stays stuck"""
from kit_r3 import *
T0 = 31.75; BX, BY, KB = .02, 1.65, .80; TK, TL = .53, .95
def cam(t): u = ease(t / 1.17); b = .012 * math.exp(-12 * max(0, t - TL)) * math.sin(60 * (t - TL)) if t > TL else 0; aim((-.06 - .10 * u, .06, .86 - .04 * u), (-.185 + .11 * u, 1.65, .47 - .02 * u + b), 61 + 7 * u, None)
def draw(t):
    s = t - TL; sq = 1 - (.13 * math.exp(-9 * s) * math.cos(26 * s) if s > 0 else 0); fl = 104 * (1 - ease((t - .78) / (TL - .78)) ** 1.6) if s < 0 else 9 * math.exp(-10 * s) * abs(math.sin(20 * s)); hit = snap(t, TK - .03, .05); wob = 4 * math.exp(-9 * (t - TK)) * math.sin(40 * (t - TK)) if t > TK else 0
    def bag_(F): F.M = np.diag([1 + (1 - sq) * .5, 1 + (1 - sq) * .5, sq, 1]) @ Rx(wob); dbag(F, None, fl, KB)
    put('bag', bag_, BX, BY, 0, -90); put('case', lambda F: suitcase(F, Tr(0, 0, 33) @ Sc(.80), '#c8643a'), -.53, BY, 0, 4)
    put('moped', lambda F: moped(F, box=0, light=0), .62, 3.1, 0, -128)
    # the hero: on the rim, then head first in the bag
    if t < TL:
        u = clamp((t - TK) / .13); w = snap(t, .30, .12) * (1 - hit); m = talk(T0 + t)['open']; sink = ease((t - .84) / .10); kick = 2 * math.pi * 5.2 * t
        c = A3((-15, 0, 59)) * (1 - u) + A3((1, 0, 40 - 32 * sink + 1.2 * math.sin(30 * t) * (u >= 1))) * u + (0, 0, 9 * math.sin(math.pi * u)); pt = -26 - 5 * w + 124 * u ** .8; yw = -38 + 122 * u
        def he(F):
            F.M = Tr(*c) @ Rz(yw + 9 * math.sin(26 * t) * (u >= 1)) @ Ry(pt) @ Tr(0, 0, -20); H = (0, 1)
            if u < .05: ft = [ap(np.linalg.inv(F.M), (-19 + 1.5 * q, 5.0 * q - 2, 41.2)) * 2 for q in H]
            else: ft = [(-26 + 7 * math.sin(kick + 2.6 * q), 9 - 18 * q, -30 + 9 * math.cos(kick + 2.6 * q)) for q in H]
            o = armhero(F, folded=(1, 1), feet=ft, pitch=0, head=(16 * (1 - u) - 30 * w * (1 - u), (34 - 26 * w) * (1 - u) + 20 * u, 0), hx=(4 + 10 * u, -2 - 28 * u), lid=max(.34 - .3 * hit, .97 * blink(t, .27)), open=max(.7 * m, .9 * hit), st=.045, tuft=2.4 * (1 - u), tail=6 * math.sin(30 * t) * u + 40 * sink); u < .3 and rosebeak(F, o['head'])
        put('hero', he, BX, BY)
    # the driver: wind-up, kick, jump on the lid
    j = clamp((t - .72) / (TL - .72)); cock = snap(t, .30, .14) * (1 - snap(t, TK - .07, .06)); out = snap(t, TK - .07, .06) * (1 - snap(t, .64, .10)); ld = math.exp(-9 * s) * math.cos(24 * s) if s > 0 else 0; top = 51.2 * KB * sq + 2.9
    px = -53 * (1 - ease(j)) + 1 * ease(j) + 3 * out - 2 * cock; pz = 26.6 * (1 - j) + top * j + 60 * j * (1 - j) + 0; cr = 3.2 * snap(t, .60, .08) * (1 - snap(t, .72, .06)) + 5 * max(0, ld)
    def dr(F):
        F.M = Tr(px, 0, pz - cr) @ Rz(-24 - 30 * ease(j)); f0 = A3((-1, 7, 2 * cr)); fk = A3((0, -7, 2 * cr)); fk = fk + cock * A3((-16, 0, 14)) + out * A3((52, 13, 46)); tk = 9 * math.sin(math.pi * j); hp = lambda q: (0, 8 * q, 24)
        o = armkev(F, folded=(1, 1) if j <= 0 and out < .1 else (0, 0), tips=((10, 50, 26 + 22 * math.sin(math.pi * j)), (10, -50, 26 + 22 * math.sin(math.pi * j))), poles=((0, 1, .3),) * 2, legs=False, pitch=4 * cock - 30 * out + 8 * max(0, ld), head=(8, 14 - 16 * out + 16 * snap(t, 1.02, .1) * 0, 0), st=.06)
        leg_to(F, hp(1), f0 + (0, 0, tk), 15, seed=0); leg_to(F, hp(-1), fk + (0, 0, tk * .4), 15 + 16 * out, toes=70 * out, seed=1)
    put('driver', dr, BX, BY - .05 * (1 - ease(j)))
    def bits(F):
        for i in range(9):
            r = np.random.RandomState(40 + i); a = t - TK
            if a > 0: feather(F, (-10 + 30 * r.uniform(-1, 1) * (1 - math.exp(-4 * a)), -14 * r.rand(), 56 + 42 * r.uniform(.2, 1) * (1 - math.exp(-5 * a)) - 22 * a * a), (360 * r.rand() + 120 * a, 50 * r.uniform(-1, 1) + 60 * a, 90 * a), r.uniform(.4, .75), ('#8f9bb8', '#5d6884', '#c9d2e6')[i % 3])
        if t > TL: feather(F, (8, -22.5, 40.2 * sq), (-82, 24 + 14 * math.exp(-5 * s) * math.sin(22 * s), 10), 1.0, '#5d6884')
        for i in range(10):
            r = np.random.RandomState(90 + i); f = s / r.uniform(.25, .45)
            if 0 < f < 1: d = 1 if i % 2 else -1; R_ = (1.5 + 4.5 * f) * (1 - f ** 3) * r.uniform(.7, 1.2); F.blob((d * (23 + 20 * f * r.rand()), -20 + 14 * r.uniform(-1, .3), 1 + R_ * .7 + 5 * f), (R_,) * 3, '#e9dccb', 2, .04, seed=i, mat='hair')
    put('bits', bits, BX, BY)
if __name__ == '__main__': import world as W; W.run(22, draw, cam, place='night')
