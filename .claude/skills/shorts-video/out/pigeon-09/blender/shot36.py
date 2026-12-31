"""36: you was gonna eat your cousin? (T0 52.58). He whips a framed family picture up over his head on 'cousin' (.94): a hawk in a party hat with a birthday cake. She stops, knife and fork drop, beak falls open, wing to her heart, eyes fill"""
from world import *; from kit_r5 import *
T0 = 52.5833; HP = (-.14, 1.86, TOP); HY = -82; LP = (.45, 2.50, 0); LYAW = -112; LS = 1.08; UP = .94
def pic(t):
    """middle of the frame (m) and its tilt: from behind his back, over the head"""
    p = track(t, (0, (-.30, 2.10, .99)), (.70, (-.30, 2.10, .99)), (.80, (-.32, 2.12, 1.20)), (UP - .02, (-.145, 1.88, 1.545)), (1.02, (-.145, 1.87, 1.525)), (1.12, (-.145, 1.87, 1.535)), (3, (-.145, 1.87, 1.535))); a = track(t, (0, 62), (.70, 66), (.80, 80), (UP - .02, -7), (1.02, 5), (1.12, 0), (3, 1)); return p, track(t, (0, 180), (.72, 180), (UP - .02, 0)), a + 1.5 * damp(t - UP, 6, 5)
def draw(t):
    m = talk(T0 + t)['open']; sad = ease((t - 1.02) / .20); k = snap(t, .74, .16); p, yw, a = pic(t); jab = damp(t - .10, 5, 6) + damp(t - .56, 5, 7)
    guests(t, ((-1.25, 4.5, 3),), st=.5); put('table', lambda F: (rtable(F, 56), candle(F, (-14, 34, 78), t, 1, 12)), 0, TY, 0, -90); put('plate', lambda F: salad(F, 25), HP[0], HP[1] + .02, TOP); put('lchair', lambda F: rchair(F, k=1.15, high=112), LP[0] + .05, LP[1] + .06, 0, LYAW)
    FM = Tr(*p) @ Rz(HY + 8 + yw) @ Ry(-a) @ Rx(3 * wave(t, 1.9) * (t > UP)); put('pic', lambda F: (setattr(F, 'M', Sc(100) @ FM @ Sc(.01)), cousin(F)), 0, 0)
    def g(F):
        i0 = len(F.P); b = pigeon(F, .5, legs=False, pitch=-3 - 6 * m + 5 * jab, z=1.5 * k - 1, head=(18 - 30 * snap(t, .04) + 22 * snap(t, .32) - 24 * snap(t, .54) + 14 * snap(t, .80) - 10 * snap(t, 1.36) + 16 * snap(t, 1.52), 5 - 9 * m, 3 * wave(t, 1.1)), hx=(2 * m + 2 * jab, -1.5 * k), lid=.22 - .16 * snap(t, .02) + .7 * blink(t, .70), open=m, tuft=.7, st=.04, puff=1.02 + .04 * m); nowing(F, i0, 1); nowing(F, i0, 0)
        legs(F, .5, b['body'], ((-2, 7, 1), (5, -7, 1))); bowtie(F, b); at = (HP[0], HP[1], TOP + .012)
        for i, sg in enumerate((1, -1)): c = ap(FM, (.004, sg * .185 * (-1 if yw > 90 else 1), -.13)); arm(F, .5, b['body'], i, loc(c, at, HY), point=0)
    put('hero', g, HP[0], HP[1], TOP + .012, HY)
    heart = (36, 1, 103 + 1.2 * wave(t, 2.2)); h0, h1 = (38, 30, 92), (36, -33, 100 + 2 * wave(t, .8)); look = (-17 + 12 * (1 - k) + 3 * wave(t, .5), 10 - 12 * sad + 5 * jab, 6 * sad)
    def w(F):
        o = hawk(F, LS, hip=(0, 0, 50), lean=7 - 3 * sad, legs=0, st=.045, hands=(tuple(A3(h0) * (1 - sad) + A3(heart) * sad), tuple(A3(h1) * (1 - sad) + A3((33, -30, 82)) * sad)), tool=((.1 - .6 * sad, -.25 - 1.0 * sad, 1), (.1, .25, 1)), head=look, gaze=(-.25 - .4 * k, -.45 + .55 * k), brow=-.7 + 1.7 * snap(t, 1.0, .16), lid=.20 - .16 * snap(t, .96) + .8 * blink(t, .40) + .9 * blink(t, 1.30), pup=.40 - .10 * snap(t, .96) + .20 * sad, open=.06 + .04 * jab + .62 * ease((t - 1.0) / .22) - .10 * ease((t - 1.4) / .2), crest=.5 * snap(t, .96) * (1 - sad))
        bib5(F, o); welled(F, o['head'], ease((t - 1.08) / .35), (0, ease((t - 1.42) / .5) * .7))
        if t < .99: knife(F, o['face'][0] @ Tr(0, 0, 9), 1.5); fork_(F, o['face'][1] @ Tr(0, 0, 15), 1.7)
        return o
    o = put('lady', w, *LP, LYAW)
    if t >= .99:                                                             # knife and fork slip out of her wings
        u = t - .99
        def fall(F):
            for i, (q0, f_, kk, l) in enumerate((((.30, 2.17, 1.12), knife, 1.5, 9), ((.02, 2.16, 1.12), fork_, 1.7, 15))): z = q0[2] - 4.9 * u * u; z > .5 and f_(F, Tr(*(A3(q0) * 100 + (12 * u, 6 * u, (z - q0[2]) * 100))) @ Rz(-100) @ Rx((-1) ** i * 330 * u), kk)
        put('fall', fall, 0, 0)
def cam(t): k = t / 1.67; aim((.02 + .02 * k, .32 - .04 * k, 1.36), (.085, 2.1, 1.325), 61 + 5 * ease((t - .85) / .5), 1.62, 7)
if __name__ == '__main__': import world as W; W.run(36, draw, cam)
