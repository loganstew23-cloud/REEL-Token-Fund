"""06: Two dudes in suits been fighting all damn morning (T0 9.83, 2.92 s). Two lawyers nose to nose like cocks, slap each other with papers in turn; the hero between them watches it like tennis"""
from kit_r1 import *
T0 = 9.83; X = .36; Y = 2.0; HB = (.37, 1.31, 2.05); HO = (.83, 1.75, 2.40)                                # hits of blue / of orange
def cam(t): k = t / 2.92; aim((.07 - .14 * k, -.12 + .10 * k, 1.36), (.0, 2.0, 1.21), 49 + 5 * k, 2.02, 7)
def swat(t, hits):
    """0 = arm up behind .. 1 = papers on the other's head"""
    q = 0
    for h in hits: q = max(q, ease((t - h + .10) / .10) * (1 - ease((t - h - .10) / .22)))
    return q
def jerk(t, hits): return max([0] + [math.exp(-7 * (t - h)) * math.cos(14 * (t - h)) for h in hits if t >= h])
def draw(t):
    m = talk(T0 + t)['open']; qb, qo = swat(t, HB), swat(t, HO); jb, jo = jerk(t, HO), jerk(t, HB)
    row(3.5, 420); sitter(t, 'tony', -.02, 3.45, -90, st=.45, cry=1); sitter(t, 'gran', -.78, 3.45, -90, st=.45, hands=((30, 5, 78 + 3 * wave(t, 1.5)), (30, -5, 78 - 3 * wave(t, 1.5))), head=(8, 14, 0)); sitter(t, 'oldman', .80, 3.45, -90, st=.45, lid=.98, head=(4, 22 + 5 * wave(t, .5), 16), p=.5)
    stroll(t, 'bailiff', 1.5, 4.3, 180, v=.75, st=.45)
    def law(who, x, yaw, q, j, p, far):
        bob = 5 * wave(t, 1.9, p); s = 1 if far == 0 else -1; hf = mixp((-2, 33 * s, 172), (30, 20 * s, 160), q); hn = (12, -27 * s, 92 + 2 * wave(t, 1.3, p))
        def f(F, o): papers(F, Tr(*o['hold'][far]) @ Rz(-20 * s * q) @ Ry(-105 + 77 * q) @ Rx(s * (70 - 35 * q)) @ Sc(1.35), t, bend=-9 * q); papers(F, Tr(*o['hold'][1 - far]) @ Rz(-20 * s) @ Ry(-35), t, n=3)
        H = [None, None]; H[far] = hf; H[1 - far] = hn; P = [None, None]; P[far] = (.6, -.6 * s, -.2); P[1 - far] = (0, s, .2)
        stander(t, who, x, Y, yaw, st=.24, f=f, hands=H, palm=P, grip=(.75, .75), hip=(1.5 * wave(t, 1.9, p), 1.0 * wave(t, .6, p), 62.6 + .8 * abs(wave(t, .95, p))), lean=1 + .7 * bob + 5 * q - 5 * j, twist=6 * wave(t, .7, p) * 0, head=(0, -3 + 1.2 * bob + 15 * j, 7 * j * s), brow=-.9, smile=-.7, lid=.12 + .85 * max(0, j), open=0)
    law('blue', -X, -30, qb, jb, 0, 0); law('orange', X, 210, qo, jo, .5, 1)
    # loose sheets: some leave at every hit and sail down
    r = np.random.RandomState(5)
    def fly(F):
        for i, h in enumerate(sorted(HB + HO)):
            for k in range(3):
                a, b, c, d, e = r.uniform(-1, 1, 5); u = t - h
                if u < 0: continue
                sheet(F, (100 * X * (.6 if h in HB else -.6) + (40 * a + (12 if h in HB else -12)) * (1 - math.exp(-2 * u)), 26 + 22 * abs(b), 168 + 40 * (1 - math.exp(-5 * u)) * (.6 + .4 * c) - 62 * u - 0 * u), 180 * d + 90 * u * e, 30 * math.sin(5 * u + 3 * c), .8)
    if t >= .37: put('fly', fly, 0, Y, 0)
    # hero between them on the desk
    put('dk', lambda F: desk(F, 150, 50), 0, 1.38, 0, -90); L = sorted([(h, 1) for h in HB] + [(h, -1) for h in HO]); y = 0; last = 0
    for h, s in L: y += (52 * s - last) * snap(t, h + .03); last = 52 * s
    u = clamp((t - 2.42) / .28); face = snap(t, 2.62); on = t >= 2.42
    y = y * (1 - face)
    def hr(F):
        o = hero(F, .5, st=.045, open=m, head=(y, 4 + 7 * max(0, 1 - abs(t - 2.72) / .07), 0), lid=.36 + .2 * face); crumbs(F, o['body'])
        if on: p = ap(o['head'], (0, 0, 1.05)); sheet(F, A3(p) + [0, 20 * (1 - u), 32 * (1 - u) ** 1.2], 70 + 40 * (1 - u), 22 * (1 - u) * math.cos(9 * u), .62)
    put('hero', hr, 0, 1.34, .74, -90)
if __name__ == '__main__': import world as W; W.run(6, draw, cam, place='room')
