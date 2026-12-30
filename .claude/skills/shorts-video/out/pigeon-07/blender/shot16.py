"""16: It's a line, bitch (T0 30.67, 1.50 s). Hero hops onto the cabinet by the board, eye 1 cm from the red line, pecks a chip out of it on 'line' (.49), looks at us on 'bitch' (.97)"""
from kit_r3 import *
T0 = 30.67; P = A3((.13, 1.80, 1.475)); BA, HA = -145, 8; PK = (.50, .70)
def u2(a): return A3((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
def cam(t): d = t / 1.5; k = ease((t - .90) / .16); aim((-.02 + .03 * d, .10, 1.50), (-.03 - .02 * k + .02 * d, 1.75, 1.405 + .01 * k), 84 + 5 * d + 7 * k, 1.63, 9)
def draw(t):
    floor(); back('wall', 4.6, band='#ffc52e'); side(1, 2.6); side(-1, 2.6); m = talk(T0 + t)['open']; L0 = pts(DNL, 120); hit = t >= PK[0]; two = t >= PK[1]
    i = 2; pk = L0[i]; c, s = math.cos(math.radians(BA)), math.sin(math.radians(BA)); org = P - A3((c * pk[0] - s * pk[1], s * pk[0] + c * pk[1], 0)) / 100
    j = .8 * math.exp(-9 * (t - PK[0])) * wave(t - PK[0], 11) if hit else 0
    def bd(F):
        cboard(F, 120); up = along(L0[:3], 1); dn = L0[2:]; g = (3.2 if hit else 0) + (3.0 if two else 0)
        if not hit: fat(F, L0, '#e0201c', 2.6); return
        a, b = A3(L0[1]), A3(L0[2]); e = A3(L0[3]); d1, d2 = unit(b - a), unit(e - b)
        fat(F, [A3(L0[0]), a], '#e0201c', 2.6, 0); fat(F, [a, b - d1 * g * .6], '#e0201c', 2.6, 0); F.blob(a, (2.7,) * 3, '#e0201c', 2, .02, mat='horn'); fat(F, [b + d2 * g] + [A3(q) for q in L0[3:]], '#e0201c', 2.6)
        for n, (x, y, z) in enumerate(((3, .4, 1), (3.6, -2, 0), (3.4, 1.5, -1))): F.blob(b + A3((-.6, y * .6, z)), (.5, 1, .8), '#7a1210', 1, .2, seed=n)
    put('bd', bd, org[0], org[1], j * .004, BA, roll=j * .5)
    def chips(F):
        q = np.random.RandomState(3)
        for t0 in PK:
            a = t - t0
            if a <= 0: continue
            for n in range(5): v = A3((q.uniform(20, 70), q.uniform(-35, 50), q.uniform(20, 110))); r = q.uniform(.7, 1.9) if n else 2.6; F.blob(A3(pk) * [1, 1, 0] + A3((2, 0, 0)) + v * a + A3((0, 0, -490 * a * a)), (r, r, r * .8), '#e0201c', 1, .15, Rx(0) if 0 else None, seed=n, mat='horn')
    put('chips', chips, org[0], org[1], P[2], BA)
    # hero: lands, leans in, eye on the line, two pecks, then us
    h = clamp(t / .16); hop = .10 * (1 - h * h); nr = snap(t, .20); pc = max([max(0, 1 - abs(t - a) / .07) for a in PK]); bk = max([ease((t - a + .17) / .08) * (1 - ease((t - a + .06) / .05)) for a in PK]); us = snap(t, .94)
    r = P - (.120 * u2(HA) + .168 * u2(HA + 27)); dx = (-7 + 6.0 * nr - 6 * bk + 2.6 * pc) * (1 - us) - 3 * us
    put('hero', lambda F: hero7(F, .5, st=.042, open=m if not (pc > .2 or .1 < bk) else 0, head=((27 - 14 * nr * (1 - snap(t, .36)) * 1) * (1 - us) - 92 * us, (6 * nr + 4 * pc) * (1 - us) + 2 * us, 14 * snap(t, .32) * (1 - snap(t, .44)) - 7 * snap(t, 1.12)), hx=(dx, -1.0 * nr * (1 - us)), pitch=2 + 6 * pc - 3 * us, lid=.36 - .22 * nr * (1 - us) + .12 * snap(t, 1.12) + .9 * blink(t, .94, 1.36), sw=12 * wave(t, 1.6) * math.exp(-2.2 * t)), r[0] - .10 * (1 - h), r[1], 1.04 + hop, HA)
    put('cab', cabinet, r[0] - .02, r[1], 0, -90)
    # the back: still not over it
    stander(t, 'bigman', -.62, 3.35, -70, st=.4, lean=14 + 4 * abs(wave(t, 2.1)), hands=((27, 5, 122), (27, -5, 122)), palm=((-1, 0, 0), (-1, 0, 0)), head=(0, 26, 0), brow=1, lid=.6)
    aghast(t, 'gran', -.12, 3.9, -85, -1, .3); aghast(t, 'hr', -1.0, 4.1, -75, -1, .8)
if __name__ == '__main__': import world as W; W.run(16, draw, cam)
