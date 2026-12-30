"""09: Then they had a meeting about the next meeting (T0 15.17, 2.50 s). Long table, everybody nods in one beat, hero too; boss draws a circle inside a circle on the wall calendar on 'next'; Kevin small at the back"""
from kit_r2 import *
T0 = 15.17; Y = 2.6
SEAT = [('gran', -.98, 1.98, 0), ('teen', -1.0, 2.62, 0), ('bigman', -1.06, 3.28, 0), ('water', .98, 1.98, 180), ('hr', 1.0, 2.62, 180), ('jogger', 1.05, 3.28, 180)]
def nod(t, p=0): return max(0, math.sin(2 * math.pi * (1.9 * t - .06 - p))) ** 1.5
def draw(t):
    m = talk(T0 + t)['open']; n = nod(t); meetroom(4.75, 2.2); put('table', lambda F: longtable(F, 210, 116), 0, Y, 0, 0); crew(t, SEAT, n)
    put('stuff', lambda F: ([mug(F, (s * 38, y, 0), 60 * y, CLOTH[int(i) % 5]) for i, (s, y) in enumerate(((-1, -40), (-1, 26), (-1, 84), (1, -46), (1, 22), (1, 88)))], [bx(F, (s * 40, y, .5), (15, 21, 1), '#ffffff', seed=4) for s in (1, -1) for y in (-64, 4, 62)], plate(F, (4, 46, 0))), 0, Y, .74)
    r = ease((t - 1.52) / .30); a = 2 * math.pi * r - math.pi / 2; cy, cz = 13 * .9 * math.cos(a), 13 * .9 * math.sin(a); up = ease((t - 1.05) / .35); wx, wz = .03, 1.66      # her red pen runs round the small circle
    def cal(F):
        calendar(F, 0); ring(F, (3.6, 0, 0), 24, 1.5, '#e0342e', 'x', n=26)
        if r > .02: F.tube([(3.6, 12 * math.cos(q), 12 * math.sin(q)) for q in np.linspace(-math.pi / 2, a, 20)], 1.5, '#e0342e', 6, lump=0)
    put('cal', cal, wx, 4.68, wz, -90, k=.0135)
    def boss(F):
        o = person(F, 'boss', hip=(0, 0, 62.6), lean=4, twist=14 * up, head=(4 + 10 * up, 2 + 15 * n, 0), hands=((20 - 10 * up, 12 + 24 * up + cy * 1.2 * up, 92 + 46 * up + cz * 1.2 * up), (18, -9, 88)), palm=((-1, 0, .2) if up > .5 else (0, -.3, -1), None), smile=.7, lid=.08 + .9 * blink(t, .7, 2.2), st=.34); extra(F, 'boss', o); h = A3(o['hold'][0]); F.tube([h + [2, -1, -3], h + [-3, 5, 5]], 1.1, '#e0342e', 7, lump=0)
    put('boss', boss, -.52, 4.42, 0, -90); stander(t, 'chart', .80, 4.3, -98, st=.36, lean=4 + 3 * n, head=(0, 2 + 15 * n, 0), hands=((20, 5, 86), (20, -5, 86)), smile=.6)
    kevindesk(t, .27, 3.98, -92, h=106, s=.72)
    put('hero', lambda F: hero7(F, .60, st=.05, head=(4 * wave(t, .5) + 14 * snap(t, 1.0) - 14 * snap(t, 1.5), 13 * n - 5 * m * (1 - n), 0), hx=(3 * n, -4 * n), lid=.36 + .9 * blink(t, .55, 1.9), open=m), -.10, 1.90, .74, -90)
def cam(t): k = t / 2.5; aim((.06 - .06 * k, .10 + .14 * k, 1.68 - .02 * k), (.0, 2.8, 1.13), 48 + 3 * k, 2.0, 6)
if __name__ == '__main__': import world as W; W.run(9, draw, cam)
