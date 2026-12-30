"""05: I ain't on no fucking team (T0 7.75, 1.67 s). Hero close, deadpan to us, the badge sits on his head like a hat; slow blink on 'team' (1.05), it slides askew. Behind him the team claps on"""
from kit_r1 import *
T0 = 7.75; H = (-.03, 1.30, .78)
def cam(t): k = t / 1.67; aim((-.16 + .06 * k, .30 + .06 * k, 1.21), (-.005, 1.3, 1.175 + .005 * k), 83 + 6 * k, .90, 8)
def badgehat(F, o, sl=0, wob=0):
    """the badge lies flat on his head, string hangs down at both sides of the face"""
    M = o['head'] @ Tr(-.05, 0, .92) @ Rx(6 + 13 * sl + wob) @ Ry(30) @ Tr(.03, 0, .17) @ Sc(1 / 7.75); HM = o['head']
    bx(F, (1.5, 0, .5), (12.5, 10, .9), '#ffffff', M, seed=3); bx(F, (3.0, 0, 1.0), (5, 5.4, .4), '#9fc4e8', M, seed=4); bx(F, (-1.5, 0, 1.0), (.9, 6.4, .4), '#c9ccd6', M, seed=5); B = o['body']
    for s in (1, -1): a = ap(M, (-3.5, 4.4 * s, .3)); b = ap(HM, (-.30, 1.16 * s, .05)); c = ap(B, (20, 17.5 * s, 16)); d = ap(B, (31, 9 * s, 6)); F.tube([a, (a + b) / 2 + [0, .6 * s, .8], b, (b + c) / 2 + [0, .5 * s, 0], c, d, ap(B, (34, 0, 1))], .5, '#2f63e0', 6, lump=0)
def draw(t):
    floor(); back('wall', 4.2); m = talk(T0 + t)['open']; put('ds', lambda F: desk(F, 260, 50, 78), 0, 1.35, 0, -90)
    for i, (w, x, y, z) in enumerate((('hr', -.01, 2.75, 0), ('bigman', .56, 2.85, .0), ('water', .26, 3.45, .16))):
        c = abs(wave(t, 1.9, .3 * i)); b = abs(wave(t, 1.3, .27 * i))
        def f(F): o = person(F, w, hip=(0, 2 * wave(t, .65, .3 * i), 61 + 2.5 * b), lean=6, head=(8 * wave(t, .5, .3 * i), 3 * b, 8 * wave(t, .65, .3 * i)), hands=((30, 1.4 + 9 * c, 96), (30, -1.4 - 9 * c, 96)), palm=((0, -1, .1), (0, 1, .1)), grip=(.1, .1), smile=1, lid=.05 + .9 * blink((t + .5 * i) % 1.7, .8), st=.36); extra(F, w, o); grin(F, o['head'], w)
        put(w, f, x, y, z, -90)
    slow = ease((t - 1.02) / .16) * (1 - ease((t - 1.32) / .16)); n = snap(t, .40) - snap(t, .54); no = -16 * (snap(t, .66, .10) - snap(t, .80, .10)) + 16 * (snap(t, .80, .10) - snap(t, .94, .10))
    def h(F): o = hero(F, .56, open=m, st=.045, head=(7 + no - 8 * snap(t, .11), 1 - 5 * m + 9 * n, 5 * snap(t, .14) - 9 * snap(t, 1.05, .16)), hx=(0, 1.5 * m), lid=.40 + .58 * slow, puff=1.02 + .02 * wave(t, .7), feet=((-2, 7, 0), (6, -7, 0))); badgehat(F, o, snap(t, 1.05, .2), 5 * wave(t, 3) * math.exp(-3 * t) + .25 * no)
    put('hero', h, *H, -92)
if __name__ == '__main__': import world as W; W.run(5, draw, cam, fill=(1.7, -32, 26))
