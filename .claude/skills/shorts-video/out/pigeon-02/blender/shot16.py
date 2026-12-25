"""This dude been looking at his own hand since Tuesday."""
import world as W; from world import *; from kit_p4 import *; from kit_q4 import nest, chick; from kit_q6 import fowl
X, Y, H, BOB = -.10, 4.6, 1.8, 37; K = H / 100
def draw(t):
    ro = wave(t, .23); lean = 5 + .8 * ro; tu = -14 - 152 * ease((t - .15) / 2.5); wv = lambda o: 7 + 6 * wave(t, .5, o)
    P = dict(sit(30, BOB, lean), head=3 + 3 * wave(t, .3, .1), **HIGH); P.update(mouth=round(.65 + .3 * wave(t, .4), 1), smile=-.2, brow=1.5, eye=1.55, lid=.25, gaze=(1.1, -.3))
    P.update(reach(25, 45 + .5 * ro, lean, BOB, 'river')); P.update(reach(16, 14, lean, BOB, 'river', True))
    r = man('river', X, Y, H, hide='F', push=2, **P); w = r['wF']; a = r['at']((w @ [0, 0, 1.0])[:2], .0); d = w @ [0, 1, 0.0]; up = (d[0] * .3 + .06, -.08, 1)
    hand3('hand', (a[0], a[1] + .035, a[2]), up, tu, .39, (wv(0), wv(.12), wv(.24), wv(.36)), 1.0 + .15 * wave(t, .35), left=True)
    # since Tuesday: nest, web, spider, snail
    q = headp(r, 2.6, -16.5); n = (X + q[0] * K, Y - .10, -q[1] * K)
    nest(n[0], n[1] + .05, n[2] + .025, .36, 0); pk = ease((t - 1.75) / .2); g = abs(wave(t, 2.6)) * pk
    chick(n[0] + .02, n[1] + .01, n[2] + .01 + .035 * pk, .30, (n[0] - .03, n[2] + .085 + .075 * pk), 28, gape=.15 + .85 * g, lid=.1, flap=20 * g)
    nest(n[0], n[1] - .03, n[2] + .025, .36, 1)
    el = r['at']((w @ [0, -10.5, 1.0])[:2], .02); wr = r['at']((w @ [-2.5, -2, 1.0])[:2], .02); ch = r['at'](headp(r, 4.5, 1.6), .015); bd = r['at']((r['body'] @ [8, -25, 1.0])[:2], .02); y0 = min(el[1], wr[1], ch[1], bd[1])
    E = [np.array((p[0], y0 + .5 * (p[1] - y0), p[2])) for p in (ch, wr, el, bd)]; mid = lambda a, b, s=.0: (a + b) / 2 + np.array([0, 0, s]); hub = sum(E) / 4 + np.array([.01, 0, 0])
    web('web', hub, [E[0], mid(E[0], E[1], -.02), E[1], mid(E[1], E[2]), E[2], mid(E[2], E[3]), E[3], mid(E[3], E[0])], 5, r=.0019)
    q = r['at']((w @ [5.4, -3.5, 1.0])[:2], .03); q = (q[0], min(q[1], a[1] - .05), q[2]); dz = .13 + .03 * wave(t, .45); sx = q[0] + .012 * wave(t, .8); strands('thread', [[(q[0], q[1], q[2]), (sx, q[1], q[2] - dz)]], .0013); spider(sx, q[1], q[2] - dz - .01, .085, t)
    # him on the shoulder
    lk = snap(t, .55); sh = r['at']((r['body'] @ [-6, -30, 1.0])[:2], 0); us = snap(t, 1.95); bk = snap(t, 2.5)
    fowl(sh[0] - .035, sh[1] - .05, sh[2] + .04, head=-4 + 10 * lk - 12 * us + 10 * bk, lid=.32 - .2 * lk * (1 - us) + .1 * us, gaze=(1 - us + bk, -.2 * (1 - us)), turn=1 - .3 * (us - bk))
def cam(t): aim((.03 + .03 * t, 0, 1.0), (.035, 4.6, .915 + .008 * t), 176, 4.5, 6)
if __name__ == '__main__': W.run(16, draw, cam, 'woods')
