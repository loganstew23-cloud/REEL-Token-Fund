"""And everybody get a turn."""
import world as W; from world import *; from kit_p4 import *; from kit_q4 import pucker; from kit_q6 import fowl
X, Y, H, BOB = -.26, 4.5, 1.8, 37; K = H / 100; OFF, BLOW, HIT = .40, .56, .93
PINCH = dict(turn=-78, size=.27, curl=(38, 46, 52, 58), spread=.4, thumb=62, thumbcurl=20, left=True)
def draw(t):
    out = ease((t - OFF) / .22); bl = ease((t - BLOW) / .1) * (1 - ease((t - 1.12) / .2)); full = ease((t - .12) / .3) * (1 - ease((t - BLOW - .02) / .3)); pull = (1 - ease((t - OFF + .04) / .08)) * (.55 + .45 * ease(t / .15))
    lean = -9 - 4 * full + 7 * bl; P = dict(sit(33, BOB, lean), head=9 - 5 * full + 4 * bl, **HIGH); P.update(mouth=.1, smile=-.2, brow=1.0 + .5 * full, eye=1.45, lid=.5 - .25 * bl + .3 * pull, gaze=(1, .35 * bl), breath=1.6 * full, blush=.3 + .7 * full)
    px = 7.7 + .5 * bl
    hm = chain(T(0, -48 + BOB), Rot(lean), T(.4, -34.5), Rot(P['head']), S(1.16)); lip = (hm @ [px - .3, -3.8, 1.0])[:2]
    # hand: at the lips, then down to the lap
    A0 = np.array([lip[0], -lip[1]]); A1 = np.array([15.5, 33.0]); m0 = A0 + (A1 - A0) * out; ang = math.radians(6 - 34 * out); L = 8.4
    tip2 = m0 + L * np.array([math.cos(ang), math.sin(ang)]); pin2 = m0 + (.42 - .12 * out) * (tip2 - m0); ua = math.radians(119 - 82 * out); up = (math.cos(ua), -.05, math.sin(ua))
    w0 = hand3('', (0, 0, 0), up, pin=(pin2[0] * K, 0, pin2[1] * K), dry=True, **PINCH) / K; P.update(reachw(w0[0], w0[2], lean, BOB)); P.update(reachw(-22, 18, lean, BOB, back=True, down=-1))
    def ov(F, r):
        pucker(F, r['head'], round(px, 1), RSK, .5 + .2 * bl, '#8a5046')
        f2 = round(full, 2)
        if f2 > .03: c = 1 + f2 * .8; F.draw(M('chk%.2f' % f2, [(2.7 * math.cos(a * .698) * (.7 + .3 * f2), 2.5 * math.sin(a * .698) * (.7 + .3 * f2)) for a in range(9)], lambda a, b: mix(mix(RSK, '#ffffff', .1), mix(RSK, '#a8343f', .35), min(1, max(0, (b + 2) / 4))), puff=2.2 * c, rings=3), r['head'] @ T(2.6, -4.6))
    r = man('river', X, Y, H, hide='F', push=2, over=ov, **P); yf = r['at'](lip, 0)[1] - .015 - .05 * out
    wd = lambda p, d=0: np.array([X + p[0] * K, yf + d, p[1] * K])
    tip = stick('jo', wd(m0), wd(tip2), min(1, .45 + .55 * pull)); hand3('hand', (0, 0, 0), up, pin=wd(pin2), **PINCH)
    ember(*tip, .009 + .006 * pull, 6 + 16 * pull); smoke('tr', t, *tip, rate=5, life=1.3, rise=.22, r=(.006, .045), alpha=.4, drift=.04)
    # him on the knee
    kn = knee('river', P); bx, bz = X + kn[0] * K + .06, kn[1] * K + .045; hit = ease((t - HIT) / .12); by = Y - .16
    lb = -.0; fowl(bx, by, bz, flip=True, head=-12 + 8 * snap(t, .30) + 12 * hit * (1 - ease((t - 1.1) / .12)) - 4, lid=.32 - .22 * pop(t, .62, .1, .28, .02) + .6 * hit * (1 - .62 * ease((t - 1.1) / .12)), gaze=(1, -.35), rot=-9 * hit, turn=1 - .3 * ease((t - 1.14) / .1), tail=-10 * hit, puff=1 + .07 * hit)
    # the smoke: a ring first, the rest behind it
    m = wd(np.array([lip[0], -lip[1]])); u = (t - BLOW) / (HIT - BLOW)
    if u > 0:
        hd = np.array([bx - .115, by - .03, bz + .50]); e = min(1, u) ** .8; o = m + np.array([.03, 0, 0]); p = o + (hd - o) * e; v = max(0, t - HIT)
        if v > 0: p = hd + np.array([.10 * (1 - math.exp(-4 * v)), 0, -.03 * v])
        ring('ring', p, .035 + .115 * e + .09 * v, .012 + .026 * e + .03 * v, (52, 14 * e), .8 * min(1, u / .1) * (1 - .55 * ease(v / .5)), 5 * t)
        for j in range(9):
            q = t - BLOW - .10 - .05 * j
            if q > 0: f = 1 - math.exp(-2.6 * q); cloud(f'pf{j}', o[0] + (.44 - .012 * j) * f, o[1] - .02 + .10 * f * math.sin(j * 2.4), o[2] - .13 * f + .06 * f * math.cos(j * 1.9) + .05 * q, .016 + .105 * f, .5 * min(1, q / .06) * (1 - .45 * f) * (1 - .6 * ease((t - 1.1) / .3)), seed=j)
def cam(t): aim((.05, 0, .95), (.015 + .012 * t, 4.5, .77), 174, 4.35, 7)
draw = primed(draw, .3)
if __name__ == '__main__': W.run(14, draw, cam, 'woods')
