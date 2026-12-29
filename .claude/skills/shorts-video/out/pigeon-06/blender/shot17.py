"""17: He said, 'Somebody stole 40 loaves of bread.' (T0 33.42) Blue shows the empty tray, up over his head, his MOUTH talks from .70, SLAM on 'stole' (1.18); hero on the table hops, creeps up and eats the last crumbs off it (1.86, 2.26)"""
from world import *; from kit_r3 import *
T0 = 33.42; B = (-.16, 2.28); TB = .74; HIT = 1.18; H = (.40, 1.80, TB)
def draw(t):
    m = talk(T0 + t)['open']; his = t > .62; hm = m if his else 0; mine = 0 if his else m
    put('desk', lambda F: desk(F, 220, 62), 0, 1.85, 0, -90); row(3.7, 420); j = max(0, t - HIT); bo = 2.6 * abs(math.sin(17 * j)) * math.exp(-8 * j)
    for i, (x, who, c) in enumerate(((-.95, 'gran', .8), (-.42, 'oldman', 0), (.18, 'auntie', 0), (.72, 'jogger', 0), (1.15, 'cousin', 0))): sitter(t + 1.3 * i, who, x, 3.7, -90 + 5 * (i % 3) - 5, .45, .4 * i, name=f'm{i}', cry=c, **(dict(lid=.8 + .15 * wave(t, .3), head=(18, 24, 10)) if i == 1 else dict(brow=.8 * snap(t, HIT), head=(-20 + 30 * snap(t, HIT + .05), 4, 0)) if i == 3 else {}))
    # tray in Blue's frame: (ahead, 0, up), tip = its open side towards us
    x, z, tip = key(t, (0, (38, 91, 60)), (.30, (40, 93, 66)), (.60, (40, 94, 68)), (.80, (42, 91, 64)), (1.07, (38, 103, 40)), (HIT, (44, 75.6, 0)), (3, (44, 75.6, 0))); z += bo; M = Tr(x, 0, z) @ Ry(tip)
    hs = tuple(tuple(ap(M, (4 if t < HIT else -6, 33.5 * s, .5))) for s in (1, -1)); sl = snap(t, HIT - .10, .10); up = .45 * ease((t - .85) / .2) * (1 - sl)
    def f(F, o): tray(F, M, 62, 40); fly(F, t - HIT, (48, 6, 80), 16, 4, 55, 95, (.6, 1.4), 77.4)
    stander(t, 'blue', *B, -90, st=.22, f=f, hands=hs, palm=((0, -1, -.2), (0, 1, -.2)), grip=(.55, .55), elbow=((-.2, 1, -.5), (-.2, -1, -.5)), hip=(-4 + 7 * sl, 0, 62.5 - 2 * sl + 1.0 * hm), lean=2 + 12 * sl - 3 * up, twist=0, head=(key(t, (0, 0), (HIT, 0), (1.34, 20), (1.75, 20), (1.95, -14), (2.4, -10)), 2 - 7 * up + 4 * sl - 6 * hm, 4 * wave(t, .9)), open=hm, brow=-.75 * his, lid=.06 + .9 * blink(t, .45, 1.24, 2.05))
    hop = 5 * max(0, 1 - abs(t - HIT - .07) / .09); go = snap(t, 1.40) + snap(t, 1.60); p1, p2 = bump(t, 1.80, .06, .10), bump(t, 2.20, .06, .12); lo = snap(t, 1.72) - snap(t, 1.98) + snap(t, 2.12) - snap(t, 2.40)
    def h(F): o = hero(F, .5, z=hop, pitch=2 + 12 * lo + 6 * (p1 + p2), head=(key(t, (0, 62), (.55, 62), (.66, -20), (1.40, -20), (1.5, 40), (1.62, 40), (1.72, 0), (1.96, 0), (2.06, 58), (2.1, 58), (2.18, 0)), -10 * up + 30 * lo + 14 * (p1 + p2), 6 * up), hx=(5 * lo + 6 * (p1 + p2), -9 * lo - 11 * (p1 + p2)), wings=(10 + 40 * hop / 5, 10 + 40 * hop / 5) if hop > .1 else None, lid=.36 - .32 * bump(t, HIT, .04, .25) + .8 * blink(t, .60, 1.5, 2.06), st=.05, open=max(mine, .4 * (p1 + p2))); crumbs(F, o['body'])
    put('hero', h, H[0] - .035 * go, H[1], H[2], -148)
def cam(t): k = t / 2.58; aim((.06 - .06 * k, -.10 + .08 * k, 1.44), (.055, 1.95, 1.135 + .02 * (1 - ease((t - 1.0) / .3))), 71 + 5 * ease((t - 1.1) / .5) + 3 * k, 2.1, 5)
if __name__ == '__main__': import world as W; W.run(17, draw, cam, place='room')
