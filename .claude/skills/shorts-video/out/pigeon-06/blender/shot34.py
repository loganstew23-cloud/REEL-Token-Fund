"""34: Second law, fuck cats (T0 65.42): the feathered judge points his hammer at the sweetest kitten alive; it blinks; on 'cats' the bailiff lifts it off the pew and carries it out, very politely"""
from kit_r6 import *
T0 = 65.42; PT, GR, UP = .98, 1.08, 1.24; KP = A3((.24, 1.50, .42))
def lowpew(F, w=330, col='#7a4526'):
    """pew with a low back (top z 58), so his arms reach over it"""
    bx(F, (0, 0, 39), (44, w, 5), col, seed=1); bx(F, (-23, 0, 48), (4.5, w, 16), mix(col, '#ffffff', .05), seed=2); bx(F, (-23.5, 0, 57), (7, w + 4, 4), mix(col, '#000000', .15), seed=3); bx(F, (18, 0, 20), (3, w, 36), mix(col, '#000000', .08), seed=5)
def draw(t):
    m = talk(T0 + t)['open']; put('pew', lowpew, 0, 1.5, 0, -90); row(2.75)
    sitter(t, 'gran', -.62, 2.75, st=.4, p=.2, head=(-20, 0, 12), smile=.9, brow=.7, hands=((22, 5, 84), (22, -5, 84)), palm=((0, -1, 0), (0, 1, 0))); sitter(t, 'oldman', .78, 2.75, st=.45, p=1.2, head=(25 * wave(t, .4), 18, 0)); sitter(t, 'lady', -.10, 2.8, st=.45, p=.7, head=(14, 4, -10), smile=.8)
    g = ease((t - GR + .16) / .16); l = ease((t - UP + .06) / .24); out = max(0, t - UP - .12); ox = 1.15 * out * out + .25 * out; bx_ = KP[0] + .02 + ox; carry = A3((KP[0] + ox, KP[1] + .06 * l, KP[2] + .33 + .17 * l + .008 * wave(t, 3.2) * l))
    # kitten
    def kf(F):
        fc = dict(open=.0, tongue=0, st=.26, lid=.02 + 1.0 * max(blink(t, .30), (1 - abs(t - 1.02) / .15) * (abs(t - 1.02) < .15)), ear=.4)
        if t < GR + .02: kitten(F, head=(-8 + 26 * snap(t, .12) - 30 * snap(t, .55) - 14 * snap(t, .92), 2 - 6 * snap(t, .55), 16 * snap(t, .55, .2)), wag=wave(t, 1.2), **fc)
        else: kitten(F, dangle(t), head=(4 * wave(t, 1.6), 4, 5 * wave(t, 1.8)), wag=wave(t, 2), **fc)
    if t < GR + .02: put('kitten', kf, *KP, -98)
    else: put('kitten', kf, *(carry - [0, 0, .08]), -96, k=.0112)
    # bailiff behind the pew: polite, leans over, both hands under its arms
    lx, lz = (2.10 - carry[1]) * 100, (carry[2]) * 100; rest = ((9, 23, 62), (9, -23, 62)); gr = ((lx, 8.5, lz), (lx, -8.5, lz)); H = [tuple(A3(rest[i]) * (1 - g) + A3(gr[i]) * g) for i in (0, 1)]
    ph = out * 1.4; stander(t, 'bailiff', bx_, 2.10, -90 + 8 * ease(out * 4), st=.3, lean=4 + 26 * g - 16 * l, hands=H, palm=((0, -1, .1 * g), (0, 1, .1 * g)), grip=(.35, .35), head=(-4 - 14 * snap(t, .5), 8 + 18 * g - 14 * l, 0), hip=(0, 0, 62.6 + 1.5 * abs(math.sin(7 * out))), smile=.35, brow=.4)
    # the judge on the same pew
    p = snap(t, PT - .06, .14); rr = snap(t, .14); ang = -40 + 88 * rr - 46 * p + 3 * wave(t, 5) * p * (t < 1.3); tl = 30 + 60 * rr - 92 * p; w = (ang, -62)
    def h(F): o = hero(F, .5, wings=w, head=(38 - 26 * snap(t, .46) + 62 * snap(t, PT - .10) - 40 * snap(t, 1.50), 3 + 6 * p - 4 * m, -6 * snap(t, 1.5)), lid=.36 + .12 * p + .9 * blink(t, .48, 1.52), open=m, st=.045, z=0, pitch=2 * p); robe(F, o, .5, w, t=t); wham(F, o, ang, 1, tl, .56)
    put('jhero', h, -.37, 1.40, .42, -98)
def cam(t): k = t / 1.75; aim((-.10 + .05 * k, -.18 + .06 * k, 1.12), (-.02 + .02 * k, 1.5, .86 + .03 * k), 49 + 2 * k, 1.62, 5)
if __name__ == '__main__': import world as W; W.run(34, draw, cam, place='room')
