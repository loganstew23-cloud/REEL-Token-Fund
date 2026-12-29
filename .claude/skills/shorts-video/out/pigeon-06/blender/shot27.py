"""27: So he checked his big-ass book. (T0 53.33, 1.75 s). He heaves the monster up, trembles, SLAM on 'book' (1.29): dust, everything jumps"""
from world import *; from kit_r5 import *
T0 = 53.33; HIT = 1.30; K = 1.22
def draw(t):
    up = ease(t / .85); dn = clamp((t - 1.17) / .13) ** 2; air = up * (1 - dn); a = max(0, t - HIT); j = math.exp(-7 * a) * abs(math.sin(13 * a)) * (t > HIT); tr = air * wave(t, 9) * (.3 + .7 * snap(t, .5, .3)); m = talk(T0 + t)['open']
    z = 60.4 + 14 * (1 - up) + 38 * air + 3 * j; roll = 5 * air * wave(t, 1.3) + .8 * tr; X = 45 + 1.0 * tr
    court(); put('blk', lambda F: (block(F, (0, 0, 0)), hammer(F, Tr(-6, 6, 5 + 6 * j) @ Rz(200) @ Rx(80))), -.62, BY + .13, 1.58 + .05 * j)
    BM = Tr(X, 0, z) @ Rx(roll) @ Sc(K) @ Tr(0, -23, 0); H = [tuple(ap(BM, (-2, 23 + 24.5 * s, 9))) for s in (1, -1)]
    def f(F, o):
        lawbook(F, BM, 1)
        for i in range(5): u = t * .8 + i * .3; F.blob(ap(BM, (18 - 9 * i, 6 + 9 * i, -3 - 30 * (u % 1))), (.9, .9, .9), '#d9c7a2', 1) if air > .3 else None
    judge(t, f=f, up=.25 + .35 * air, lean=5 - 7 * air + 12 * dn, hands=H, palm=((0, -1, -.25), (0, 1, -.25)), grip=(.25, .25), elbow=((-.2, 1, -.5), (-.2, -1, -.5)), head=(0 + 1.2 * tr, 2 - 8 * air + 12 * dn - 6 * j, 6 * air * wave(t, .8)), brow=.5 * air - .5 * dn, lid=.12 + .5 * j + .9 * blink(t, .3, 1.62), smile=-.5)
    def h(F):
        s = snap(t, HIT, .07); o = hero(F, .48, z=22 * j, pitch=-3 + 9 * math.exp(-5 * a) * s, head=(-46 * snap(t, .15) + 46 * snap(t, 1.0) - 30 * snap(t, 1.5), 20 * snap(t, .15) - 5 * m - 12 * snap(t, 1.5), 8 * snap(t, .72) * (1 - s)), hx=(-3 * air, 0), wings=(40 + 30 * j, 44 + 30 * j) if .02 < a < .28 else None, lid=.36 - .25 * air * snap(t, .8) + .5 * math.exp(-6 * a) * s + .9 * blink(t, .15, 1.0, 1.5), st=.05, open=m)
        if s: [F.blob(ap(o['body'], (18 * rnd(i, 5) + 4, 24 * rnd(i, 6) - 12, 20 + 2 * rnd(i, 7))), (3.2, 3, 1.5), '#d9c7a2', 1, seed=i) for i in range(7)]
    put('hero', h, .27, BY + .70, 2.215, -100)
    if t > HIT: puffs('dust', lambda F: (smoke(F, (0, 0, 0), (a + .03) / .85, 56, 80, 13), smoke(F, (-24, 0, 14), a / .7, 26, 46, 10, seed=9, up=1.3)), 0, BY - .02, 1.58)
def cam(t): k = t / 1.75; q = ease((t - 1.05) / .3); a = max(0, t - HIT); aim((.34 - .12 * k, .15 + .14 * k, 1.92), (.055, 3.1, 2.03 - .02 * q + .012 * math.exp(-9 * a) * math.sin(40 * a) * (t > HIT)), 89 + 4 * k, 2.95, 5)
if __name__ == '__main__': import world as W; W.run(27, draw, cam, fill=(1.8, -32, 26))
