"""And ain't nobody invite me. We was just at the cookout, Kevin."""
import world as W; from world import *; from kit_q6 import *
HX, HY = -.03, 1.55; KX, KY = .30, 2.62
G = [(0, .02, 3.05, 0), (1, -.46, 2.75, 0), (2, .66, 3.0, 1), (3, -.30, 3.35, 0), (4, .40, 3.45, 1), (5, -.62, 3.3, 0), (8, .12, 3.75, 1), (7, .72, 3.7, 1)]
def peck(t, f, o): p = (t * f + o) % 1; return ease(p / .14) * (1 - ease((p - .34) / .2)), p
def draw(t):
    # hero: turned away from the party, sinks; a crumb hits him; "Kevin": the head comes round
    dn = ease((t - .5) / 1.9); bonk = pop(t, 1.78, .06, .04, .22); tr = snap(t, 3.14, .13); gl = pop(t, .85, .1, .3, .1)
    turn = 1 - 2 * tr; sigh = pop(t, 2.3, .35, .1, .4)
    hd = -4 + 40 * dn * (1 - tr) + 9 * bonk - 4 * tr - 10 * gl
    def fe(F): feather(F, 1, chain(F.HH, T(1, -73), Rot(-20 + 16 * bonk + 5 * wave(t, .8)), S(1.05)))
    fowl(HX, HY, 0, flip=True, head=hd, turn=turn, lid=.34 + .30 * dn * (1 - tr) + .5 * blink(t, 2.72) - .02 * tr, gaze=(1, .7 * dn * (1 - tr) - .15 * tr), puff=1 + .05 * sigh - .035 * dn, tail=-7 * dn, bob=1.5 * dn, over=fe)
    if 1.35 < t < 2.5:                                                                          # the crumb: thrown over from the feast
        u = (t - 1.35) / .43; F = W.Fig('crumb'); F.draw(M('q6crb', [(-3, -1), (0, -2.6), (3, -1), (2.6, 1.8), (-1.6, 2.2)], '#eebb6a', puff=2), Rot(500 * t))
        if u < 1: p = (.12 + (HX - .16 - .12) * u, 2.6 + (HY - 2.6) * u, .28 + .55 * 4 * u * (1 - u) * .6 + .16 * u)
        else: v = t - 1.78; p = (HX - .16 - .32 * v, HY - .08, max(.015, .44 + .9 * v - 4.0 * v * v))
        F.build('crumb', p, .75)
    # the party
    for n, (x, y, r) in enumerate(((.05, 2.62, 6), (-.28, 2.86, -4), (.50, 2.80, 3), (.16, 3.25, -8), (-.12, 3.02, 14))): j = .012 * abs(wave(t, 2.3, n * .3)); bread(x, y, .05 + j, r + 4 * wave(t, 2.3, n * .3), n, k=1.7, key='pl', yaw=(-20, 15, 25, 0, 40)[n])
    bread(.10, 2.95, .13, 8 + 3 * wave(t, 1.9), 6, k=1.7, key='pl')
    fr = snap(t, 3.28, .1)
    for n, x, y, fl in G:
        d, p = peck(t, 1.15 + .13 * (n % 3), n * .29); s = COUS[n][1]; up = 1 - d
        cous(n, x, y, 0, key='g', flip=bool(fl), rot=24 * d, head=4 + 84 * d + 7 * wave(t, 5, n * .2) * up, lid=.05 + .25 * d, beak=.6 * abs(wave(t, 4.5, n * .3)) * up, tail=12 * d, flap=16 * max(0, wave(t, 6, n * .3)) * (n % 3 == 0))
        for c in range(2):                                                                      # crumbs fly off each peck
            v = (p - .14) / 1.2
            if 0 < v < .3: F = W.Fig(f'cr{n}{c}'); F.draw(M('q6crb', [(-3, -1), (0, -2.6), (3, -1), (2.6, 1.8), (-1.6, 2.2)], '#eebb6a', puff=2), Rot(900 * v)); sd = -1 if fl else 1; F.build(f'cr{n}{c}', (x + sd * .22 + (c - .5) * .8 * v, y - .15, .05 + 1.5 * v - 5 * v * v), .5)
    # Kevin: chews with a full beak; caught; looks anywhere else
    ch = abs(wave(t, 2.6)) * (1 - snap(t, 3.2, .05)); aw = snap(t, 3.42, .1)
    def bite(F):
        W.hatted(F, 0, 0, 4 * wave(t, 2.6) * (1 - fr))
        dr = max(0, t - 3.44); F.draw(M('q6bite', [(-5, -3), (0, -4.6), (5.4, -3), (6, 2), (1, 4), (-4.6, 2.6)], lambda x, y: mix('#f3cc82', '#b86a28', min(1, max(0, (y + 3) / 6))), puff=3), chain(F.head, T(33, -48.5 + 1.5 * ch), Rot(8 * ch)) if dr == 0 else chain(T(0, 330 * dr * dr), F.HH, T(33, -48.5), Rot(300 * dr)) if 330 * dr * dr < 78 else T(58, -3))
    kevin_eat(t, ch, fr, aw, bite)
def kevin_eat(t, ch, fr, aw, bite): fowl(KX, KY, 0, .44, key='kevin21', cast=KC, over=bite, flip=True, head=6 + 9 * wave(t, 1.3) * (1 - fr) - 8 * fr - 6 * aw, turn=1 - 2 * aw, beak=.35 + .6 * ch, lid=.30 * (1 - fr) + .05 + .3 * aw * 0, gaze=(1 - .0 * fr, .5 * fr * (1 - aw) - .9 * aw), puff=1 + .03 * ch, flap=10 * pop(t, 3.2, .05, .05, .15))
def cam(t): r = ease((t - 3.1) / .3); aim((-.06 + .03 * t, -.45 + .025 * t, .74 - .01 * t), (-.012 + .012 * t, HY, .262), 100, 2.05 + .75 * r, 8)
if __name__ == '__main__': W.run(21, draw, cam, place='alley')
