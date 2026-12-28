"""07: paid forty dollars (.2) to lose four (1.2-1.6)"""
import world as W; from world import *
import kit_p2 as K
C, A, L = (.22, -.35, 1.52), (.38, 3.3, 1.46), 146
H, X, Y = 1.74, CHAIR[0] - .06, CHAIR[1] + .02
CUT = ((.90, 1), (1.15, 4), (1.40, 7), (1.65, 9))                                       # (time, hair), back to front
def draw(t):
    gone = [j for c, j in CUT if t >= c]; lo = wave(t, .5); P = {**sit(H), 'head': 3 + 2.5 * lo + 3 * pop(t, 1.78, .15, .2, .2), 'lean': -8}
    U = chain(T(0, -48 + P['bob']), Rot(P['lean'])); HD = chain(U, T(.4, -34.5), Rot(P['head']), S(1.16)); w = lambda a, b: K.pt(HD, X, Y, H, a, b)
    J = [0, .75, .90, 1.15, 1.40, 1.65, 1.95]; path = [(-6.4, -11), (-6.0, -10.6), (-5.4, -12), (-1.8, -16), (1.4, -16.2), (4.2, -15.4), (-7.6, -19)]; k = max(j for j in range(7) if t >= J[j]) if t < 1.95 else 5; q = ease((t - J[k]) / (J[k + 1] - J[k])); a_, b_ = [path[k][i] * (1 - q) + path[k + 1][i] * q for i in (0, 1)]
    cx, cz = w(a_, b_); near = lambda j: math.exp(-(((UNC_HAIR[j][0] - a_) / 1.6) ** 2)) * (t > .7)
    ma, me_ = hand(X + .35, 1.19 + .012 * lo, X, H, P['lean'], P['bob'], wide=1.04)
    person('unc', X, Y, H, mid=cape, over=K.hairs(gone, lambda j: 4 * wave(t, .8, j * .13) + 14 * near(j) * wave(t, 13, j * .3)), extra=lambda F, M_: K.hand_mirror(F, K.turned(M_, 186 + 3 * lo)), armF=ma, elbF=me_, wrF=8, smile=1, mouth=.2 + .25 * pop(t, 1.75, .12, .4, .2), brow=.9 + .2 * lo, blush=.5, lid=blink(t, .45, 1.55), gaze=(1, .1), breath=lo, **P)
    bx, by = X - .64 + .10 * ease((t - .9) / .75) * (1 - ease((t - 1.68) / .3)), Y + .26; ln = 9; dx, dz = -.135, .055                                 # clippers point down and right, the hand sits up and left of the teeth
    a, e = hand(cx + dx, cz + dz, bx, 1.9, ln, 2, wide=1.2); b, f = hand(X - .16, 1.30, bx, 1.9, ln, 2, wide=1.2, back=True)
    barber(bx, by, extra=lambda F, M_: clippers(F, K.turned(M_, -66), wave(t, 12) * .8), push=6, lean=ln, bob=2, head=9, armF=a, elbF=e, wrF=0, armB=b, elbB=f, gaze=(1, .6), smile=.2, brow=.1, lid=blink(t, 1.0), **foot('F', 7, 0, 2), **foot('B', -9, 0, 2))
    for n, (c, j) in enumerate(CUT):                                                        # each hair: hops up, then rocks down like a leaf
        u = t - c
        if u >= 0: x0, z0 = w(*UNC_HAIR[j][:2]); K.loose_hair(n, x0 + .02 + (.24 + .05 * n) * u * u / (u + .3) + .05 * wave(u, .9) * min(1, u * 3), Y - .5 - .02 * n, z0 + .06 + .55 * u * math.exp(-4 * u) - .24 * u * u / (u + .35), UNC_HAIR[j][2] + 75 * wave(u, .9, .02) + 40 * u, H)
def cam(t): k = t / 2.08; aim((C[0] - .03 * k, C[1] + .15 * k, C[2]), A, L, 3.65, 6)
if __name__ == '__main__': W.run(7, draw, cam, props=lambda: shop(sill_=False))
