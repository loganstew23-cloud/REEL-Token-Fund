"""29: Man (.06). This bitch (.75-1.0) STILL (1.3) cold as fuck (1.65-2.3). The last picture is the first one of 01: same call, same camera, same flakes (time s = t - END)."""
import world as W; from world import *; from kit_p1 import *; from shot01 import bird1, nose, C, A, L
END = 71 / 24; FU = 1.66; PL = .24                                                             # PL: the snow lands on him
def draw(t):
    s = t - END; away = snap(t, .62) - snap(t, FU, .1); hit = pop(t, PL, .05, .04, .22); on = t >= PL
    H = bird1(s, hp=(1.0 + .35 * pop(t, PL, .04, .02, .2)) if on else .05, extra=band, us=1 - away, lid=.32 - .14 * away + .34 * pop(t, FU + .14, .14, .55, .2) + .6 * pop(t, PL, .04, .10, .10) + .6 * blink(t, 1.2), h=9 * hit - 12 * away + 5 * pop(t, FU, .08, .05, .2) + 3 * snap(t, FU, .1) * (1 - snap(t, 2.6, .2)), bob=1.5 + 1.5 * hit + .7 * shiv(s))
    if not on:                                                                             # the lump on its way down
        z = hpt(H, (2, -72))[2] + 2.6 * (PL - t) * 1.0; F = Fig('drop'); F.draw(M('p1dr', [(-15, 5), (-17, -3), (-9, -12), (3, -14), (14, -9), (18, -1), (13, 6), (-2, 8)], '#f4f9ff', puff=9, rings=3, seed=6, jit=.02)); F.build('drop', (hpt(H, (2, -72))[0], BY - .02, z), .42)
    else: chips(t, PL, hpt(H, (2, -74), d=.03), 11, .7, size=.010, life=.75, col='#ffffff', up=.9)
    g = 1.2 * (snap(t, .5, .1) - 2 * snap(t, 1.0, .1) + 2 * snap(t, 1.5, .1) - 1.0 * snap(t, 2.5, .1))
    frozen_man(s, (g, .3 + .5 * pop(t, 1.0, .1, .4, .1)), .9 * blink(t, .75, 2.05), cap=.16, foot=.34)
    # the dog froze too, on the drift beside him
    F = Fig('icedog'); terrier(F, 0, 0, .13, False); dx, dy, dz = .235, 3.75, .29; F.build('icedog', (dx - .01, dy, dz + .035), 1.5); iceblock('dogice', dx, dy, dz, .47, .34, .40, 3, cap=.05, drips=3); snowcap('drift', dx + .1, dy + .1, -.02, 1.7, 1.0, .34, 4)
    nose(t, H, .95, 1.75); snowcap('cap', -.23, 1.24, .795, .44, .34, .045); snowcap('cap2', -.40, 1.33, .81, .30, .18, .12, 7); flakes(s)
def cam(t): s = t - END; aim((C[0] + .018 * s, C[1] + .035 * s, C[2]), A, L, 1.6, 16)
if __name__ == '__main__': W.run(29, draw, cam, box=(-.23, 1.24), lamp=(1.84, 5.0))
