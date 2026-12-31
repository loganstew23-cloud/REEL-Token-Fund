"""29: Damn, on the first date? (T0 41.58). Face close, he still lies there: head pops up, eyes wide open to us on 'damn', her hand rubs on behind him; a slice of butter slides from his crown down onto his beak; on 'date' lids down and a slow dirty smile"""
from kit_r4 import *
T0 = 41.58; BIRD = (.0, 1.90, TOP + .035); YAW = -92
def cam(t): k = ease(t / 1.75); aim((.05 - .05 * k, .86 + .03 * k, 1.10), (.0, 1.68, 1.005), 96 + 14 * k, .80, 6)
PATH = ((-.25, .10, 1.0), (.10, .12, 1.0), (.50, .13, .90), (.85, .11, .62), (1.12, .05, .56), (1.45, .02, .34))
def butter_at(u):
    """slice on his head: u 0 crown .. 1 on the beak"""
    x = np.clip(u, 0, 1) * (len(PATH) - 1); i = min(int(x), len(PATH) - 2); g = lambda a: A3(PATH[i]) * (1 - a) + A3(PATH[i + 1]) * a; p, n = on_head(g(x - i), .13)
    if u > .72: w = ease((u - .72) / .28); p = p * (1 - w) + A3((1.40, .02, .62)) * w; n = unit(n * (1 - w) + A3((.35, .05, 1)) * w)
    return basis(p, n, A3(PATH[i + 1]) - A3(PATH[i])) @ Sc(1 / 7.75)
def draw(t):
    dinner(t, vase=0, men=0, plate=0, seat=0); m = talk(T0 + t)['open']; v = math.cos(2 * math.pi * 1.3 * t); x = -14 + 10 * math.sin(2 * math.pi * 1.3 * t); P = Tr(*BIRD) @ Rz(YAW) @ Sc(.01)
    j = snap(t, .06, .10); dn = ease((t - 1.12) / .30); wide = j * (1 - ease((t - .98) / .34)); lid = .36 - .36 * wide + .13 * dn + (.8 * blink(t, .72)); sm_ = ease((t - 1.24) / .28); sl = .10 + .30 * ease((t - .16) / .45) + .34 * ease((t - .62) / .5) + .26 * ease((t - 1.22) / .16) ** 2
    yw = -4 + 9 * snap(t, .58) - 15 * snap(t, 1.10)
    def bird(F):
        o = pigeon(F, .5, z=-21, legs=False, puff=1.06, pitch=.8 * v, head=(yw, -6 - 7 * m + 6 * dn, 3 - 9 * snap(t, .58) + 15 * snap(t, 1.10)), hx=(13 + 2.0 * v, -31 + 8 * j - 4 * dn), st=.038, open=m, lid=lid, gaze=(0, .1 * wide), tuft=1.1 * wide)
        del F.P[7:15]; B, HM = o['body'], o['head']; glaze(F, 0, tint=(1.10, 1.06, .86), k=.75); n_ = len(F.P); coat(F, B, 1.06, '#b3a878')
        arm(F, B, 1, (48, -12, -15), (.2, 1, 0), (-1, .5, 0), fl=20); arm(F, B, -1, (50, 10, -13), (.2, 1, 0), (-1, .5, 0), fl=20); a, b = ap(HM, (-.25, 0, -1.2)), ap(B, (20, 0, 2)); F.tube([a, (a + b) / 2, b], (7.4, 7.6, 8.0), '#22a07f', 14, lump=.03, seed=6, mat='wet'); bow_at(F, HM @ Tr(.62, 0, -1.52) @ Ry(-12) @ Sc(1 / 15.5)); smirk(F, HM, sm_)
        slab(F, HM @ butter_at(sl), 6.6, 6.6, 2.2); q = np.random.RandomState(8)
        for i in range(9):                                                     # wet run behind the slice + drops
            u = i / 8 * sl; p, n = on_head(tuple(A3([np.interp(u * 5, range(6), [a[k] for a in PATH]) for k in range(3)])), -.015); p[0] < 1.0 and F.blob((0, 0, 0), (.20, .13 + .05 * q.rand(), .035), '#ffd83c', 2, .05, HM @ basis(p, n), mat='wet', seed=i)
        for i in range(8): u = clamp((t * .25 + q.rand()) % 1); a = q.uniform(-1, 1); p, n = on_head((.55 + .3 * q.rand(), .85 * a, .75 - 1.3 * u), .0); (abs(p[1]) < .34 or p[0] < .35) and F.blob((0, 0, 0), (.05, .035, .025), '#ffd83c', 2, .02, HM @ basis(p, n, (0, 0, 1)), mat='wet', seed=i)
        return o
    B = P @ put('hero', bird, *BIRD, YAW)['body']
    put('nap', lambda F: [F.tube([(-26 + i, 0, .6 + 1.15 * i), (26 - i, 0, .6 + 1.15 * i)], (22 - i, 22 - i), ('#ffffff', '#ffe3e3')[i % 2], 4, .06, side=(0, 0, 1), lump=.01, seed=i, ends=False) for i in range(3)], BIRD[0], BIRD[1], TOP, YAW)
    L_ = (.16, 2.80); top = ap(B, (x, 0, 22.5 * math.sqrt(1 - (x / 36) ** 2) + 5)); h = ((L_[1] - top[1]) * 100 - 7, (top[0] - L_[0]) * 100, top[2] * 100 + 2.5)
    def f(F, o): H = o['hold'][0]; palm(F, H, 1.0, .6); F.blob((8, -4.4, 0), (5, 3, 6), '#ffe04a', 2, .10, H, seed=4, mat='wet')
    lady(t, x=L_[0], y=L_[1], st=.09, lean=13, hands=(h, (44, -34, 86)), tool=((0, -1, .0), (0, 1, 0)), head=(-8, 26, 7), lid=.34, pup=.66, brow=.5, gaze=(-.2, -.7), f=f)
if __name__ == '__main__': import world as W; W.run(29, draw, cam)
