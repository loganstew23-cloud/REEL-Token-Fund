"""06: Unc walked in (.2) with eleven feathers left (.9-1.8)"""
import world as W; from world import *
import kit_p2 as K
C, A, L = (.0, -.45, 1.50), (.05, 2.4, 1.44), 116
H, Y = 1.74, 2.4; HALT = .72
def draw(t):
    w = 1 - ease((t - HALT + .25) / .35); u = min(t, HALT); s = u - max(0, u - HALT + .3) ** 2 / .6                          # brakes softly
    x = -.40 + .80 * s; q = step(x / (40 * H / 100) + .1, 10, 5); st = dict(bob=2, lean=-3, head=-4, armF=10, elbF=-16, armB=-8, elbB=-12, **foot('F', 7, 0, 2), **foot('B', -7, 0, 2)); q.update(lean=-4, head=-8 + q['head']); p = blend(st, q, w)
    up = ease((t - .62) / .14); ri = ease((t - .66) / .28); sw = ease((t - .95) / .62); hx = x + .16 - .30 * sw                # palm glides from the forehead to the back
    p['head'] += 10 * up; dn = ease((t - 1.62) / .3); a, e = hand(hx - .01 * dn - .02 * (1 - ri), 1.865 - .62 * (1 - ri) - .05 * abs(2 * sw - 1) ** 2 - .20 * dn, x, H, p['lean'], p['bob'], wide=1.04, back=True, up=True); p.update(armB=p['armB'] * (1 - up) + a * up, elbB=p['elbB'] * (1 - up) + e * up, wrB=60 * up)
    def off(j): return .95 + .62 * (10 - j) / 10 * .9                                                                              # when the palm is over hair j
    def bend(j): d = t - off(j); return 5 * wave(t, .9, j * .13) + (26 * math.exp(-3.2 * d) * math.cos(17 * d) * -1 if d > 0 else 0) + 9 * w * wave(t, 2.4, j * .04)
    def sq(j): d = t - off(j); return 1 - .45 * math.exp(-(d / .07) ** 2)
    person('unc', x, Y, H, over=K.hairs((), bend, sq), smile=.8, mouth=.1, brow=.7 + .4 * up, lid=.45 + .55 * max(blink(t, .45), up * (t > 1.0) * (t < 1.55)), gaze=(1, -.2), breath=wave(t, .4), **p)
    lk = snap(t, .35, .2); barber(.72, 3.95, flip=True, key='bfar', head=-4 + 8 * lk - 6 * pop(t, 1.1, .12, .1, .2), armF=-22, elbF=-62, armB=6, elbB=-20, gaze=(1, -.5), brow=.2 + 1.2 * lk, eye=1 + .3 * lk, smile=-.2, bob=2, on=wave(t, 9), **foot('F', 7, 0, 2), **foot('B', -7, 0, 2))
def cam(t): k = t / 2.33; aim((C[0], C[1] + .10 * k, C[2]), (A[0], A[1], A[2] + .02 * k), L, 2.8, 5)
if __name__ == '__main__': W.run(6, draw, cam, props=lambda: shop(sill_=False))
