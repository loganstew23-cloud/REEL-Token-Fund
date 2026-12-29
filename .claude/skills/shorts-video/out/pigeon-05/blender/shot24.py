"""24: Robber dropped his bag (.82), his shoe (1.48). Down at the floor: knees shake, the sack thumps, the shoe slips off the lifted foot"""
from kit_r4 import *
T0 = 46.58; B = .84; S = 1.50
def draw(t):
    rel = B - .27; sh = 1.0 * snap(t, .02, .2); kn = 1.6 * wave(t, 9) * sh; g = snap(t, rel - .04, .08)
    up = ease((t - .98) / .20); zf = 34 * up + 1.5 * wave(t, 8) * up; xf = 9 * up; off = S - .24; fo = (12 + xf, -12, zf, 34 * up - 20 * snap(t, off, .1))
    def rob(F):
        i0 = len(F.P); robber(F, st=.5, hip=(0, 2.6 * kn * .5 + 3 * up, 59 + .4 * kn), lean=9, twist=4 * wave(t, 8), feet=((3 + .3 * kn, 11, 0, 0), fo), knees=(1, 1), hands=((14, 31, 67 + 12 * g + .5 * kn), (16, -34, 86 + 1.2 * wave(t, 9.5))), palm=((0, -1, -.1), (0, .4, -1)), grip=(.85 - .8 * g, .1), open=.4, lid=0, brow=1)
        if t >= off: sock_foot(F, i0, 1)
        if t < rel: sack(F, (14, 31, 67 + .5 * kn), .5, 1.0)
    put('rob', rob, -.07, 2.25, 0, -90)
    if t >= rel:
        u = (t - rel) / .27; z = 28 * (1 - u * u) if u < 1 else 0; q = t - B; sq = 0 if q < 0 else 1 - .75 * math.exp(-7 * q) * math.cos(22 * q)
        put('sack', lambda F: floor_sack(F, clamp(sq, 0, 1.25), .6), .235, 2.08, z * .01, -90 + 20)
        if q > 0:
            for i in range(9): a = i * .7 + .2; r = 16 + 26 * (1 - math.exp(-5 * q)); s = 3.6 * math.exp(-4.0 * q) * (.6 + .4 * math.sin(i * 5)); s > .3 and put('d%d' % i, lambda F: F.blob((0, 0, 0), (s, s, s * .8), '#e9dcc6', 2, .06, seed=i), .235 + .01 * r * math.cos(a), 2.05 + .006 * r * math.sin(a) - .05, .02 + .05 * q)
    if t >= off:                                                           # the shoe: falls, bounces once, tips over
        q = t - S; fx, fy = -.18, 2.12
        if q < 0: u = (t - off) / .24; z = 30 * (1 - u * u); M = Tr(0, 0, z + 3 * math.sin(math.pi * u)) @ Ry(34 - 60 * u) @ Rx(-14 * u)
        else: b = max(0, math.sin(math.pi * min(1, q / .16))) * 7 * (q < .16); r = ease(q / .20); M = Tr(0, 0, b + 6.2 * r) @ Rz(38 * r) @ Rx(-14 - 70 * r - 9 * math.exp(-9 * q) * math.sin(26 * q)) @ Ry(-26 * (1 - r))
        put('shoe', lambda F: shoe(F, M), fx, fy - .07 * ease(max(0, q) / .2), 0, -90 - 12)
def cam(t): k = t / 1.83; j = .012 * math.exp(-14 * (t - B)) * math.sin(60 * (t - B)) if t > B else 0; aim((.12 - .10 * k, .55 + .10 * k, .36), (.09 - .07 * k, 2.2, .24 + j), 76, 1.6, 4)
if __name__ == '__main__': import world as W; W.run(24, draw, cam, place='church', fill=(1.8, -32, 26))
