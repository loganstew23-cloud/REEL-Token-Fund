"""11: Boss said, "See? He listens." (T0 19.42, 2.17 s). Boss bends over the sleeping hero, both hands towards him, HER mouth on the quoted words; everybody writes it down"""
from kit_r2 import *
T0 = 19.42; X, Y, Z, YAW = -.09, 1.30, .74, -52
def writer(t, who, x, y, yaw, i, st=.3):
    """sits, writes on a pad on the table; looks at the boss first, then down on his pad"""
    dn = ease((t - .78 - .09 * i) / .2); w = 2.0 * wave(t, 4.2, .2 * i) * dn; g = 1 if x > 0 else -1; sl = 6 * ((1.1 * t + .3 * i) % 1) - 3
    def f(F, o): h = A3(o['hold'][1]); F.tube([h + [3.5, 1, -4.5], h + [-2.5, -1, 7]], .75, CLOTH[(i + 1) % 5], 6, lump=0, mat='horn')
    sitter(t, who, x, y, yaw, st, .3 * i, f=f, name='w%d' % i, lean=8 + 7 * dn, hands=((36, 12, 78), (37 + w, -7 + sl * dn, 80 + .6 * abs(w) + 9 * (1 - dn))), head=(g * 30 * (1 - dn) + 3 * wave(t, .8, .3 * i), 4 + 24 * dn, 3 * g), lid=.10 + .9 * blink(t, .4 + .2 * i, 1.7), brow=.6, smile=.3)
    a = math.radians(yaw); put('pad%d' % i, lambda F: (bx(F, (0, 0, .8), (20, 16, 1.6), CLOTH[i % 5], seed=1), bx(F, (0, 0, 1.8), (18.5, 14.5, .6), '#ffffff', seed=2)), x + .37 * math.cos(a), y + .37 * math.sin(a), .74, yaw); put('wch%d' % i, lambda F: swivel(F, 0, CLOTH[(i + 2) % 5]), x, y, -.02, yaw)
def draw(t):
    m = talk(T0 + t)['open']; q = .74 < t < 2.0; bm = m if q else 0; go = ease((t - .10) / .30); hit = snap(t, .78, .12); hit2 = snap(t, 1.26, .12); meetroom(4.2, 2.2); put('table', lambda F: longtable(F, 220, 116), 0, 1.52, 0, 0)
    put('hero', lambda F: sleeper(F, t + 1.75, m=0 if q else .75 * m, yaw=10), X, Y, Z, YAW)
    def boss(F):
        e = 2.5 * (hit + hit2) - 2.5 * ease((t - 1.0) / .2); o = person(F, 'boss', hip=(-2 - 6 * go, 0, 64), lean=7 + 13 * go + e, twist=3 * wave(t, .4), feet=((-3, 10, 0, 0), (-8, -10, 0, 0)), hands=((22 + 24 * go + e, 22 - 1 * go, 90 + 8 * go - 1.5 * e), (22 + 24 * go + e, -22 + 1 * go, 90 + 8 * go - 1.5 * e)), palm=((0, -.75, .65), (0, .75, .65)), grip=(.08, .08), head=(4 * wave(t, .45) * (1 - .5 * hit), -8 + 9 * (snap(t, 1.24) - snap(t, 1.62, .2)) + 3 * hit - 2 * bm, 5 * hit - 9 * hit2), brow=.5 * hit, smile=1, open=bm, lid=.06 + .9 * blink(t, .55, 1.15, 1.95), gaze=(0, -.35 + .5 * hit2), st=.2); extra(F, 'boss', o)
    put('boss', boss, .03, 2.20, 0, -90)
    writer(t, 'hr', -.60, 2.30, -66, 0); writer(t, 'gran', .62, 2.30, -114, 1);
    for i, (who, x, y) in enumerate((('chart', -.45, 3.2), ('jogger', .50, 3.25))):
        n = ease((t - .9 - .1 * i) / .2)
        def f(F, o): h = (A3(o['hold'][0]) + A3(o['hold'][1])) / 2; bx(F, h + [0, 0, 1], (15, 20, 1.2), '#ffffff', seed=2)
        stander(t, who, x, y, -90, st=.4, p=.4 * i, f=f, hands=((25, 9, 96), (25 + 1.5 * n * wave(t, 4, .3 * i), -7, 99)), palm=((0, 0, 1), (0, 0, -1)), head=(3 * wave(t, .6, i), 6 + 20 * n, 0), name='b%d' % i)
def cam(t): k = t / 2.17; aim((.10 - .08 * k, -.02 + .08 * k, 1.42), (.02, 2.0, 1.075), 58 + 5 * k, 2.1, 6)
if __name__ == '__main__': import world as W; W.run(11, draw, cam)
