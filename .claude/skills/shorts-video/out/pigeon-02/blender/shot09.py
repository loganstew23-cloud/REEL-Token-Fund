"""09: Young boy got a lightning bolt (.7-1.3) cut in his head (1.5)"""
import world as W; from world import *
import kit_p2 as K
from kit_q4 import note, burst
C, A, L = (.12, -.35, 1.56), (.30, 3.3, 1.505), 212
H, X, Y = 1.70, CHAIR[0] - .06, CHAIR[1] + .02
def draw(t):
    k = .62 + .38 * ease((t - .05) / .80); out = ease((t - .92) / .30); gl = (t - 1.02) / .38; nod = max(0, wave(t, 1.9, .1)) * ease((t - 1.25) / .2)
    P = {**sit(H), 'head': 2 + 9 * nod, 'lean': -8 + 1.5 * nod}; HD = chain(T(0, -48 + P['bob']), Rot(P['lean']), T(.4, -34.5), Rot(P['head']), S(1.16)); w = lambda a, b: K.pt(HD, X, Y, H, a, b)
    a_, b_ = -1.4 - 2.6 * k + .5 * wave(t, 3), -16.2 + 9 * k + .3 * wave(t, 6)
    person('boy', X, Y, H, over=lambda F, r: (cape(F, r, '#ff3d8b', stripe=False), K.bolt_cut(k, gl)(F, r)), smile=.3 + .7 * out, mouth=.5 * ease((t - 1.15) / .15), brow=.3 + .7 * out, blush=.5 * out, lid=max(1 - out, blink(t, 1.75), .85 * pop(t, 1.95, .1, .3, .1)), gaze=(1, 0), **P)
    # the barber stands behind the chair on the left, his arm comes in front of the backrest
    cx, cz = w(a_, b_); bx = X - .64 - .12 * out; hx, hz = cx - .155 - .34 * out, cz + .03 - .06 * out; a, e = hand(hx, hz, bx, 1.9, 8, 2, wide=1.2)
    barber(bx, Y + .24, extra=lambda F, M_: clippers(F, K.turned(M_, -74 + 40 * out), wave(t, 12) * .8 * (1 - out)), push=30, lean=8 - 5 * out, bob=2, head=10, armF=a, elbF=e, armB=10, elbB=-20, gaze=(1, .5), smile=.3 + .5 * out, brow=.2, **foot('F', 7, 0, 2), **foot('B', -9, 0, 2))
    for j in range(7):                                                                        # sparks of hair
        u = t - (.02 + .13 * j)
        if 0 < u < .7: F = Fig('sp%d' % j); curl(F, Rot(400 * u + 50 * j), '#1a1415', r0=1.1, w=.32); F.build('sp%d' % j, (cx - .02 - (.18 + .07 * (j % 3)) * u, Y - .5, cz + (.35 + .1 * (j % 2)) * u - 1.5 * u * u), 1.8)
    if t > 1.3:                                                                               # his music
        for j, c in enumerate(('#ffd23c', '#29b6c9', '#ff5a3c')):
            u = (t - 1.3 - .3 * j)
            if u > 0: note(X + .16 - .13 * j + .03 * wave(u, 1.3), Y - .3, 1.72 + .15 * u + .03 * j, .30 * ease(u / .15), 12 * wave(u, 1.4), j % 2, c)
def cam(t): k = t / 2.42; aim((C[0] + .05 * k, C[1] + .14 * k, C[2]), A, L, 3.4, 8)
if __name__ == '__main__': W.run(9, draw, cam, props=lambda: shop(sill_=False))
