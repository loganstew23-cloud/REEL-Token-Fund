"""02: and everybody shut the fuck up (T0 3.0, 2.0 s). Judge's view: the whole room in the middle of its nonsense, freezes on 'shut' (.78), all faces to us"""
from kit_r1 import *
T0 = 3.0; Z = .78; C = (0, 0, 1.65)
def cam(t): k = t / 2; aim((.03 - .05 * k, -.10 + .08 * k, 1.74), (.0, 2.0, .96), 45 + 3 * k + 4 * snap(t, Z, .10), 1.7, 7)
def draw(t):
    q = snap(t, Z - .02, .12); f = min(t, Z) + .04 * max(0, t - Z); live = 1 - q; L = lambda a=1.45, d=.09: dict(lid=(.04 * live + .9 * blink(t, a)), brow=.55 * q)
    def h(x, y, yaw, w=0, p=4): return (w * live + to(C, x, y, yaw) * q, p * live, 0)
    # two lawyers: orange has the fist in blue's tie, pulls
    a, b = (-.33, 1.95, -30), (.33, 1.95, 212); pull = .5 + .5 * wave(f, 2.2); kn = (-.03 + .06 * pull, 1.66, 1.17)
    stander(f, 'orange', *b, st=.26, twist=8 * wave(f, 2.2), hands=(loc((.47, 1.62, 1.12 + .10 * wave(f, 2.2, .3)), *b), loc(kn, *b)), palm=((-.3, 0, -1), (0, 1, .1)), grip=(1, 1), head=h(*b, 8 * wave(f, 2.2)), lean=6 + 4 * wave(f, 2.2), **L(1.62), elbow=(None, (-.2, -1, -.5)))
    def bl(F, o): c = ap(o['torso'], (13, 0, 43)); k = A3(loc(kn, *a)); strap(F, [c, (c + k) / 2 + [0, 0, 1.5], k + [0, 0, 1], k + [3, 0, -9]], (2.6, 3.2, 2.6, 5.0), '#ffd21f')
    stander(f, 'blue', *a, st=.26, f=bl, twist=6 * wave(f, 2.2, .2), lean=9 - 6 * pull * live, hands=(loc((.10, 1.86, 1.30), *a), loc((-.47, 1.62, 1.0), *a)), palm=((1, 0, .3), None), grip=(.2, .9), head=h(*a, 8 * wave(f, 2.2, .4), -4), **L(1.50))
    # juror with a sandwich in his mouth, sits in front
    c = (.20, 1.12, -94); slip = ease((t - 1.2) / .45)
    def sw(F, o): M = o['head'] @ Tr(13.5, 0, -6.0) @ Sc(1 / 1.95); sandwich(F, M, 1.0); p = A3(ap(M, (5, 1.5, .5))); tomato(F, p + [3 * min(1, 3 * slip), 0, -30 * slip * slip], 70 * min(1, 2 * slip))
    chew = .5 + .5 * wave(f, 3); hd = (h(*c)[0] + 12 * wave(f, 1.2) * live, 2 + 5 * chew * live - 14 * q, 0)
    HM = Tr(*ap(Tr(0, 0, 47) @ Ry(5), (2.2, 0, 51.5))) @ Rz(hd[0]) @ Ry(hd[1]) @ Sc(1.95) @ Tr(2.4, 0, 11.2); hh = [tuple(ap(HM, (14.5, s * 4.6, -6.0))) for s in (1, -1)]
    sitter(f, 'cousin', c[0], c[1], c[2], st=.24, z=-.14, f=sw, head=hd, open=.42, gaze=(0, .45 * q), hands=hh, palm=((-.2, -1, .1), (-.2, 1, .1)), grip=(.35, .35), lean=5, twist=0, **L(1.40))
    # behind: everyone busy with something else
    row(3.05, 330)
    d = (-.92, 3.0, -90); arms = lambda p: 118 + 14 * wave(f, 2, p)
    sitter(f, 'gran', *d, st=.4, hands=((26, 14, arms(0)), (26, -14, arms(.5))), grip=(1, 1), head=h(*d, 20 * wave(f, 1)), **L(1.7))
    e = (-.02, 3.35, -90); stander(f, 'tony', *e, st=.4, hands=((30, 24, 150 + 6 * wave(f, 2)), (30, -24, 150 - 6 * wave(f, 2))), head=h(*e, 14 * wave(f, .9)), **L(1.35))
    g = (.72, 3.0, -90); sitter(f, 'teen', *g, st=.4, hands=((32, 9, 78), (32, -9, 78 + 3 * wave(f, 5))), head=h(*g, 30, 14), **L(1.55))
    i = (1.35, 3.7, 180); stander(f, 'auntie', *i, st=.45, hands=((30, 12, 128), (34, -8, 120)), head=h(*i, 0), **L(1.6))
if __name__ == '__main__': import world as W; W.run(2, draw, cam, place='room')
