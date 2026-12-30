"""26: I said, "Bitch, with what?" (T0 49.17, 1.92 s). Hero jumps up onto the boss desk (.25), wings out, looks round for a flamethrower; holds up a match box (.67), a candle (1.05), on 'what' (1.35) an empty lighter: one sad spark"""
from kit_r5 import *
T0 = 49.17; HY = 1.95
def cam(t): z = ease((t - .56) / .14); y = ease((t - 1.30) / .14); k = t / 1.92; aim((-.16 + .08 * k, .42 + .06 * z, 1.16), (-.022 * z, HY - .05, 1.075 + .015 * z), 72 + 4 * k + 21 * z + 10 * y, 1.4, 11)
def lighter(F, M, t, t0):
    """gold lighter, 9 cm, lid open, empty: two sparks, a puff, no flame"""
    bx(F, (0, 0, 3.5), (2.4, 4.8, 7), GOLD, M, seed=1, mat='horn'); bx(F, (0, 0, 7.8), (1.8, 2.8, 1.8), '#9aa0b0', M, seed=2, mat='horn'); bx(F, (0, 0, 1.8), (2.4, 4.8, 3.4), GOLD, M @ Tr(0, 2.5, 7) @ Rx(-112) @ Tr(0, -2.4, 0), seed=3, mat='horn'); F.tube([(-.7, 1.3, 9), (.7, 1.3, 9)], 1.0, '#5a5f6e', 10, M=M, lump=0, mat='horn')
    for a in (0, .26):
        u = (t - t0 - a) / .16
        if 0 < u < 1: q = np.random.RandomState(int(9 + 10 * a)); [F.blob(A3((0, 0, 9.5)) + (1.5 + 7 * u) * unit(A3((q.uniform(-.3, 1), q.uniform(-1, 1), q.uniform(.1, 1.2)))) - [0, 0, 3 * u * u], (.45 * (1.2 - u),) * 3, '#ffc040', 1, .02, M, mat='glow') for _ in range(9)]
def box(F, M):
    """match box, half open, a flame on it (picture), two matches out"""
    bx(F, (0, 0, 0), (3.2, 10, 6.4), '#e0342e', M, seed=1); bx(F, (0, 0, 0), (3.3, 8.6, 5.0), '#ffe14a', M, seed=2); F.tube([(1.8, 0, -1.8), (1.8, 0, -.4), (1.8, .3, 2.0)], (.8, 1.35, .1), '#ff7a1e', 8, .4, M, side=(1, 0, 0), lump=0); bx(F, (0, 4, 0), (2.5, 8, 5.4), '#f3efe6', M, seed=3)
    for i in range(3): F.tube([(.4, 5, 1.4 - 1.5 * i), (.4, 11 + i, 1.7 - 1.7 * i)], .38, '#e8c79a', 5, M=M, lump=0); F.blob((.4, 11.4 + i, 1.7 - 1.7 * i), (.7, .85, .7), '#2f63e0', 1, .03, M)
def draw(t):
    office(t, desk=(0, 2.2), chair=(0, 3.05), lamp=0, pencil=0); m = talk(T0 + t)['open']; j = clamp((t - .02) / .32); air = 4 * j * (1 - j); land = math.exp(-9 * max(0, t - .34)) * math.sin(22 * max(0, t - .34)) * (t > .34); y = HY + .62 * (1 - j); z = TOP + (0 if j >= 1 else .16 * air - .10 * (1 - j)); br = wave(t, .7)
    a, b, c = [ease((t - t0) / .11) * (1 - ease((t - t1) / .09)) for t0, t1 in ((.60, .94), (.98, 1.26), (1.28, 9))]; up = max(a, b, c); w = ease((t - .56) / .10); spread = 62 * (1 - .3 * j) + 22 * math.sin(26 * t) * (1 - w) * (.4 + .6 * air)
    look = -34 * snap(t, .36, .09) + 70 * snap(t, .50, .09) - 36 * snap(t, .64) + 14 * snap(t, .72) - 26 * snap(t, .92) + 26 * snap(t, 1.06) - 12 * snap(t, 1.30) + 8 * snap(t, 1.62)
    def h(F):
        o = hero(F, .5, open=m, st=.05, lid=.04 - .16 * snap(t, .02) + .34 * snap(t, 1.66) + 1.1 * blink(t, .94, 1.62), puff=1 + .02 * br - .05 * land, pitch=(10 * air + 3) * (1 - w) + 2 - 4 * m * w, z=-3 * land, roll=2 * wave(t, .6), tuft=.6, wings=(spread, spread) if w < .5 else None, head=(look, 2 - 5 * m + 6 * c * (1 - snap(t, 1.62)), 10 * snap(t, .72) - 20 * snap(t, 1.06) + 10 * snap(t, 1.30) - 9 * snap(t, 1.62)), hx=(2 * w, 2 * m))
        lanyard(F, o, 22 * air * (1 - w) + 12 * land); gtie(F, o, .5 * air)
        if w >= .5:
            p = A3((34, -29 - 3 * c, -16 + 38 * up)); arm(F, o, -1, p + [-6, -2, -7], (13, -45, -14 + 16 * up), grip=.8, dirn=(.45, .45, .75), n=4); M = Tr(*ap(o['body'], p + [1, 1, -2]))
            q = A3((22, 34, -4 + 8 * wave(t, 1.3) + 14 * snap(t, 1.34))); arm(F, o, 1, q, (6, 42, -10), grip=-.7, dirn=(.35, .8, .5), n=4)
            if a >= max(b, c): box(F, M @ Tr(0, 0, 3) @ Rz(8) @ Rx(-14 + 10 * wave(t, 6)))
            elif b >= c: candle(F, ap(M, (0, 0, -1)), t, 1, 12)
            else: lighter(F, M @ Rz(-6), t, 1.42)
    put('hero', h, 0, y, z, -88)
if __name__ == '__main__': import world as W; W.run(26, draw, cam, fill=(2.0, -32, 24))
