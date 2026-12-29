"""29: Not one damn law about birds. (T0 56.50, 2.17 s). He looks slowly up at us, hollow, a page stuck in the wig; slams the book shut on 'birds' (1.60)"""
from world import *; from kit_r5 import *
T0 = 56.50; HIT = 1.62; K = .88
def draw(t):
    court(); m = talk(T0 + t)['open']; f = clamp((t - 1.44) / .18) ** 1.7; a = max(0, t - HIT); s = t > HIT; j = math.exp(-7 * a) * abs(math.sin(14 * a)) * s; lift = ease((t - .42) / .72); BM = Tr(40, 6, 60.4 + 2 * j) @ Sc(K)
    an = math.pi * f; R = 34 * K; g = ease((t - 1.2) / .2); hr = A3((38, 6 - R * math.cos(an), 60.4 + 12 * K + R * math.sin(an) + 2 * f)); rest = A3((30, -30, 63)); hr = rest + (hr - rest) * g if f < .001 else hr; hr = hr * (1 - 0) - A3((0, 13 * f ** 4, 0)); tr = .4 * wave(t, 3.1) * (1 - lift)
    of = snap(t, 1.36, .16); hop = clamp((t - 1.42) / .36); hz = 1.58 + (.115 + .10 * ease(hop)) * K; hop = 27 * 4 * hop * (1 - hop)
    def fx(F, o):
        lawbook(F, BM, f); H = o['head']
        sheet(F, ap(H, (3.5, -7.0, 9.5 + .5 * j)), -62, -34 + 3 * wave(t, .9) + 16 * j, 12, .74, seed=5)
        for i in range(9): F.blob(ap(H, (10 * rnd(i, 1) - 3, 14 * rnd(i, 2) - 7, 12.2 - 1.2 * rnd(i, 3))), (1.5, 1.4, .8), '#c9b185', 1, seed=i)
    judge(t, f=fx, st=.2, up=.20, lean=9 - 4 * lift + 3 * f, twist=10 * f, hands=(tuple(A3((25, 15, 62 + 11.5 * K)) * (1 - of) + A3((27, 33, 92)) * of), tuple(hr)), palm=((.6 * of, -.2, -1), (0, .5 - .5 * f + .1, -1 if f > .6 or f < .001 else -.4)), grip=(.15, .15), head=(-9 + 9 * lift + 2.5 * tr - 6 * f, 36 - 35 * lift + 8 * j, 5 * (1 - lift) - 4 * lift), brow=1 - .1 * lift, lid=.52 - .24 * lift + .5 * math.exp(-9 * a) * s + .9 * blink(t, 1.28), gaze=(0, -.5 + .5 * lift), smile=-.9)
    def h(F):
        yaw = -46 * snap(t, .10) + 34 * snap(t, .50) - 50 * snap(t, .98) + 62 * snap(t, 1.24); o = hero(F, .5, z=hop / .5 + 6 * j * (t > 1.8), wings=(34 + 18 * wave(t, 9), 66 + 10 * wave(t, 9)) if hop > 3 else None, feet=((-2, 7, hop / .5 * .9), (6, -7, hop / .5 * .9)), pitch=-3 + 2 * wave(t, .5), head=(yaw, 16 * snap(t, .10) * (1 - snap(t, .5)) - 8 * snap(t, .98) * (1 - snap(t, 1.24)) - 5 * m, 13 * snap(t, .98) * (1 - snap(t, 1.6))), hx=(0, 2 * m - 5 * math.exp(-6 * a) * s), lid=.36 + .55 * math.exp(-7 * a) * s + .9 * blink(t, .5, 1.24), st=.045, open=m)
    put('hero', h, .345, BY + .10, hz, -98)
    puffs('dust', lambda F: smoke(F, (0, 6, 12), (a + .02) / .9 if s else 0, 44, 62, 10, up=.35), 0, BY + .08, 1.58)
def cam(t): k = t / 2.17; a = max(0, t - HIT); aim((-.10 + .06 * k, .35 + .22 * k, 2.0), (.10, 3.35, 2.03 + .010 * math.exp(-9 * a) * math.sin(40 * a) * (t > HIT)), 105 + 11 * k, 3.0, 4)
if __name__ == '__main__': import world as W; W.run(29, draw, cam, fill=(1.8, -32, 26))
