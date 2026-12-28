"""13: Then they laid one dude back (.1-1.2) and covered his whole face (1.5-2.1)"""
import world as W; from world import *; from kit_p3 import *
FX, FZ = face_at(6, -7)                                           # middle of the face
BX, BY = FX - .60, LY + .04
@primed(0, 2.6)
def draw(t):
    dn = ease((t - .75) / .95); off = ease((t - 1.95) / .5)           # towel comes down, hands leave
    laid(t, mouth=.12, smile=.6)
    # hands: hold the towel high like a relic, lower it, smooth it, fold them
    up = (FX + .03, FZ + .36 + .02 * wave(t, .5)); A0 = (up[0] - .17, up[1]); B0 = (up[0] + .17, up[1] + .01); A1 = face_at(1, -17); B1 = face_at(8.4, 1); G = lambda a, b, k: (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)
    a, b = G(A0, A1, dn), G(B0, B1, dn); cover(ease((t - 1.25) / .55), a, b, t=t)
    ln = 8 + 12 * dn - 14 * off; F0, F1 = (BX + .25, 1.31), (BX + .27, 1.27); a, b = G(a, F0, off), G(b, F1, off)
    p, e = hand(a[0], a[1], BX, 1.90, ln, 2, wide=1.2); q, f = hand(b[0], b[1], BX, 1.90, ln, 2, wide=1.2, back=True)
    barber(BX, BY, tool=False, push=9, lean=ln, bob=2, head=12 + 6 * dn + 10 * off, lid=.45 + .55 * snap(t, 2.0, .3), brow=.6, smile=-.3, armF=p, elbF=e, armB=q, elbB=f, breath=wave(t, .3), **foot('F', 5, 0, 2), **foot('B', -8, 0, 2))
    for j in range(3): x, z = face_at(9.5, -13 + 6 * j); steam(x, LY - .16, z + .02, t, .46 + .1 * (j % 2), .045, j * 2.1, .8 * ease((t - 1.6 - .12 * j) / .6))
    n = max(0, wave(t, .33, .1)); person('waiter1', .21, 4.05, 1.80, flip=True, lean=5, head=20 + 9 * n, lid=1, mouth=.2 + .25 * n, bob=2, **foot('F', 5, 0, 2), **foot('B', -6, 0, 2))      # asleep on his feet: looks like a mourner
    s_ = snap(t, 1.72) ; px, pz = spot(.80, .735, 1.18, C, A, L); hero(px + .13, 1.18, pz - .55, flip=True, key='sil', cast=(.34, .32, .42), turn=.9, head=4 - 8 * s_, bob=-3 * s_, lid=.32 + .6 * blink(t, .6, 2.6) - .27 * s_)
C, A, L = (-.24, -.7, 1.40), (-.37, 3.3, 1.25), 112
def cam(t): k = t / 3; aim((C[0], C[1], C[2]), (A[0], A[1], A[2] - .03 * k), L + 14 * k, 3.95, 8)
if __name__ == '__main__': W.run(13, draw, cam, props=lambda: flat_shop(sill_=False))
