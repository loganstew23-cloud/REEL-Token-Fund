"""11: Lil man hollered (.1-.5) the whole damn time (1.4), so they fed him (2.1-2.6)"""
import world as W; from world import *; from kit_p3 import *
IN = 2.12; BX, BY = KX + .67, KY + .12; EX = -.02
@primed(0, 2.9)
def draw(t):
    s = t < IN; j = wave(t, 9); g = .84 + .16 * wave(t, 2.6)
    if s:
        ln, hd = -9 + 1.2 * j, -17 + 5 * wave(t, 2.6, .2) + 1.5 * j
        person('kid', KX, KY, KH, style='kid', key='kid_a', over=lambda F, r: (kid_cape(F, r, j), scream(F, r['head'], g, wave(t, 11))), lid=1, brow=-1.2, blush=1, **kid_pose(t, ln, hd))
        ex, ez = kid_head(5.4, -8.4, ln, hd)
        for q in range(8):                                                    # tears hop off both ways
            u = (t * 1.5 + q * .37) % 1; d = 1 if q % 2 else -1; F = Fig('tear'); F.draw(M('tear', [(0, -3.4), (1.5, -.6), (1.7, 1), (0, 2.4), (-1.7, 1), (-1.5, -.6)], lambda a, b: mix('#d8f4ff', '#39a9ee', min(1, max(0, (b + 3) / 5))), puff=1.2, rings=2), Rot(d * (20 + 130 * u))); F.build('tear', (ex + d * (.03 + (.30 + .05 * (q % 3)) * u), KY - .24, ez + (.62 + .1 * (q % 3)) * u - .95 * u * u), (.9 + .1 * (q % 3)) * min(1, 6 * u))
    else: k = t - IN; sucking(t, bulge=1 + .28 * math.exp(-7 * k) * math.cos(22 * k), lean=-6 - 7 * math.exp(-8 * k))
    # barber: leans away with the clippers up, then feeds the beak
    f = ease((t - 1.62) / .46); o = ease((t - IN - .14) / .4); ln = -3 + 11 * f - 5 * o; mx, mz = kid_head(7.2, -3.4, -8, -8); px, pz = mx + .03, mz; qx, qz = BX + .20, .90      # q = where the lolly waits
    lx, lz = qx + (px - qx) * f, qz + (pz - qz) * f + .10 * math.sin(math.pi * f) * (1 - f); st = -38; hx, hz = lx + .25 * math.cos(math.radians(st)), lz + .25 * math.sin(math.radians(st))
    if o > 0: hx, hz = hx + (.16) * o, hz - .16 * o
    c, d = hand(hx, hz, BX, 1.90, ln, 2, wide=1.2, back=True, flip=True); a, e = hand(BX - .46 + .32 * f, 1.64 - .50 * f + .012 * j * s, BX, 1.90, ln, 2, wide=1.2, flip=True)
    barber(BX, BY, flip=True, push=9, tr=8, on=wave(t, 12) * (1 - o), lean=ln, bob=2, head=-6 + 14 * f - 8 * o, lid=.75 * s * (1 - f) + .2 + .5 * o, brow=.9 - .4 * o, mouth=.12, smile=-.8 * (1 - o) + .5 * o, armF=a, elbF=e, armB=c, elbB=d, **foot('F', 6, 0, 2), **foot('B', -8, 0, 2))
    if s: lolly(lx, KY - .20, lz, 300 * f)
    # behind: a man holds his ears, then dares to listen
    H = 1.88; r = ease((t - IN - .25) / .3); X = .10; b = 2 + 1.5 * abs(wave(t, 1.3)) * s; ea, ee = hand(X + .02 + .1 * r, 1.672 - .1 * r, X, H, 3, b, wide=1.1, up=True); fa, fe = hand(X + .06 + .12 * r, 1.677 - .12 * r, X, H, 3, b, wide=1.1, back=True, up=True)
    person('waiter1', X, 4.12, H, push=6, lean=3, head=6 * (1 - r), lid=1 - r, brow=-1 + 2 * r, mouth=.5 * (1 - r), smile=-1 + 1.6 * r, armF=ea, elbF=ee, armB=fa, elbB=fe, bob=b, **foot('F', 5, 0, b), **foot('B', -6, 0, b))
C, A, L = (.36, .55, 1.45), (.545, 3.3, 1.35), 108
def cam(t): k = t / 3; aim(C, A, L + 8 * k, 2.6, 7)
if __name__ == '__main__': W.run(11, draw, cam, props=kid_shop)
