"""14: I said "Hell yeah" (T0 20.33, 1.42 s). Hero jumps with both feet on the lever of a giant golden switch, slams it down on 'hell' (.47): sparks, eyes wild, wings out"""
from kit_r2 import *
T0 = 20.33; HIT = .50
def switch(F, a):
    """black box with a golden rim, lever turns round y at (0, 0, 20); a = deg above level. Lever 46 long towards +x with a fat red-less golden grip across"""
    bx(F, (6, 0, 7), (92, 46, 14), '#23242e', seed=1); [F.tube([(-40, 23.5 * s, 13), (52, 23.5 * s, 13)], 1.8, GOLD, 8, lump=0, mat='horn') for s in (1, -1)]; [bx(F, (-22, 9 * s, 20), (16, 5, 18), GOLD, seed=2, mat='horn') for s in (1, -1)]; [bx(F, (30, 9 * s, 17), (12, 4, 10), GOLD, seed=3, mat='horn') for s in (1, -1)]
    L_ = Tr(-22, 0, 24) @ Ry(-a); bx(F, (27, 0, 0), (58, 9, 4), GOLD, L_, seed=4, mat='horn'); F.tube([(56, -17, 1), (56, 17, 1)], (4.6, 4.6), '#ffcf3a', 14, M=L_, lump=0, mat='horn'); [F.blob((56, 17 * s, 1), (5.6, 5.6, 5.6), GOLD, 3, 0, L_, mat='horn') for s in (1, -1)]; F.tube([(-22, -13, 24), (-22, 13, 24)], 3.4, '#c98a1a', 12, lump=0, mat='horn'); return L_
def cam(t): b = math.exp(-7 * max(0, t - HIT)) * (t > HIT); aim((.42 - .10 * t, .60, 1.18), (.02, 2.12, 1.52 - .22 * snap(t, .34, .16) - .015 * b), 59 + 4 * t + 3 * b, None)
def draw(t):
    heaven(hole=(0, 420, 240)); desk_(0, 2.25, d=110); m = talk(T0 + t)['open']; u = clamp((t - .30) / (HIT - .30)); f = snap(t, HIT - .01, .06); q = t - HIT; bn = math.exp(-6 * q) * math.sin(26 * q) if q > 0 else 0
    a = 52 - 46 * u ** 2.2 if t < HIT else 6 + 7 * bn; put('sw', lambda F: switch(F, a), 0, 2.16, DTOP, -72, k=.008)
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); lx, lz = -22 + 56 * c - s, 28.8 + 56 * s + c                                 # top of the grip
    hop = 0 if t < .06 else 15 * math.sin(math.pi * clamp((t - .06) / .26)) if t < .32 else 0; cr = snap(t, -.02, .08) * (1 - snap(t, .08, .08)) + (1.0 * math.exp(-5 * q) if q > 0 else 0)
    w = 20 + 48 * math.sin(math.pi * clamp((t - .06) / .30)) + 34 * snap(t, HIT, .10) + (9 * math.sin(30 * q) if q > 0 else 0)
    put('hero', lambda F: hero8(F, .52, st=.045, open=m, lid=.36 * (1 - snap(t, .22, .1)), puff=1 + .16 * f, z=-7 * cr, pitch=-8 + 6 * cr, feet=((1, 8, 0), (3, -8, 0)), wings=(w, w), head=(22 - 40 * snap(t, .10) + 6 * snap(t, .62), 22 - 6 * f - 9 * m, 6 * f * wave(t, 6) * math.exp(-3 * max(0, q))), hx=(0, 4 * f), up=1.6 + .5 * (hop / 15) + (.5 * math.sin(math.pi * clamp(q / .25)) if q > 0 else 0), y=60 * f * t, roll=14 + 6 * bn), .008 * (lx * math.cos(math.radians(-72))) , 2.16 + .008 * lx * math.sin(math.radians(-72)), DTOP + (lz * .8 + hop) / 100, -68)
    for i, (x, y, z) in enumerate(((30, 12, 22), (30, -12, 22), (-20, 0, 32))): cc, ss_ = math.cos(math.radians(-72)), math.sin(math.radians(-72)); [sparks(t, HIT + d, .008 * (x * cc - y * ss_), 2.16 + .008 * (x * ss_ + y * cc), DTOP + z / 125, 22, 3 + i + int(100 * d), 'sp%d_%d' % (i, int(100 * d))) for d in (0, .28, .55)]
if __name__ == '__main__': import world as W; W.run(14, draw, cam)
