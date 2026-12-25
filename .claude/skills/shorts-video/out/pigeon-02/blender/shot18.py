"""This man LOVE his."""
import world as W; from world import *; from kit_p4 import *; from kit_q4 import nest, chick, pucker; from kit_q6 import fowl
X, Y, H, BOB = .10, 4.6, 1.8, 37; K = H / 100; CUD = .62
def draw(t):
    ks = pop(t, .06, .12, .10, .12) + pop(t, .38, .10, .06, .12); cu = ease((t - CUD) / .22); rub = cu * wave(t - CUD, 1.5)
    lean = 1 + 5 * ks + 8 * cu + .8 * rub; P = dict(sit(33, BOB, lean), head=2 + 4 * ks + 9 * cu + 3.5 * rub, **HIGH); P.update(lid=1, mouth=.1, smile=.3 + .7 * cu, brow=1.1 + .4 * cu, blush=.15 + .1 * cu, breath=.6 * cu)
    # the hand waits for him: palm to us, thumb on his side
    up = np.array([-.16 + .10 * cu, .04, 1.0]); size = .37; tu = 14 - 8 * cu; cz = 51.0 - 1.0 * cu; hx = 17.5 - 1.2 * cu - .4 * rub; w = (hx, cz - 7.5)
    P.update(reachw(w[0], w[1], lean, BOB, back=True)); P.update(reach(17, 15, lean, BOB, 'river'))
    px = 7.6 + .7 * ks
    def ov(F, r):
        if cu < .5: pucker(F, r['head'], round(px, 1), RSK, .5, '#8a5046')
    r = man('river', X, Y, H, flip=True, hide='B', over=ov, key='riv%d' % (cu < .5), **P); wm = (r['wB'] @ [0, 0, 1.0])[:2]
    hand3('hand', (X + wm[0] * K, Y - .015, -wm[1] * K), up, tu, size, (4 + 8 * cu, 4 + 9 * cu + 3 * rub, 5 + 9 * cu, 8 + 9 * cu), .9, thumb=4, left=True)
    # still the nest on his head
    q = headp(r, .5, -16.5); n = (X + q[0] * K, Y - .10, -q[1] * K); g = abs(wave(t, 2.6))
    nest(n[0], n[1] + .05, n[2] + .025, .36, 0); chick(n[0] + .02, n[1] + .01, n[2] + .045, .30, (n[0] - .045, n[2] + .16), 14, gape=.2 + .8 * g * (t < .7), lid=.1, flap=20 * g); nest(n[0], n[1] - .03, n[2] + .025, .36, 1)
    # him: looks, then at us
    a, us = snap(t, .16), snap(t, .80); sh = r['at']((r['body'] @ [-6, -30, 1.0])[:2], 0)
    fowl(sh[0] + .035, sh[1] - .05, sh[2] + .04, flip=True, head=-2 + 12 * a - 14 * us, lid=max(.32 - .15 * a * (1 - us) + .14 * us, blink(t, 1.2)), gaze=(1 - us, .3 * a * (1 - us)), turn=1 - .32 * us)
    lp = headp(r, 8.6, -4.0); hy = Y - .22
    for j, (t0, dx, dz, rr, k) in enumerate(((.20, -.10, .30, -14, .075), (.26, -.21, .20, 16, .05), (.48, -.17, .33, 10, .085), (.55, -.04, .38, -8, .05), (.84, -.20, .30, -12, .08), (.98, -.09, .36, 14, .06), (1.12, -.24, .24, 8, .055))):
        v = (t - t0) / .85
        if 0 < v < 1: e = 1 - (1 - v) ** 2.2; s_ = ease(v / .14) * (1 + .35 * math.exp(-((v - .16) / .07) ** 2)) * (1 - ease((v - .72) / .28)); heart(X - .29 + (dx + .05) * e + .012 * math.sin(9 * v + j), hy, .97 + dz * e, k * max(.02, s_), rr + 8 * math.sin(7 * v + j), '#ff3d6e' if j % 2 == 0 else '#ff7aa8', j)
def cam(t): aim((-.05 - .02 * t, 0, 1.08), (.0, 4.6, .985 + .006 * t), 212 + 4 * t, 4.5, 7)
draw = primed(draw, .9)
if __name__ == '__main__': W.run(18, draw, cam, 'woods')
