"""08: Now, everybody's seen a rock get up and walk. (T0 15.67) He climbs off the plinth and walks past us, the ride throws the hero off, the teen's ice cream falls"""
from kit_r2 import *
T0 = 15.67; Y = -62; ORG = (0, 2.35, .45); G = -45
def man(t):
    q = Rz(-22); a, b = ap(q, (5, 10, 0)), ap(q, (-6, -9, 0)); tw = -22 * (1 - ease((t - .75) / .45))
    L_ = step(t, a, (1.22, 1.62, (80, 9, G), 9), (1.99, 2.35, (152, 9, G), 9)); R_ = step(t, b, (.78, 1.12, (30, -8, 0), 9), (1.62, 1.98, (116, -8, G), 12), (2.36, 2.72, (188, -8, G), 9))
    hip = path(t, (0, (0, 0, 62.5)), (.45, (0, 0, 62.5)), (.62, (-1, 1, 58.5)), (.95, (8, 4, 61)), (1.2, (24, -5, 59)), (1.42, (40, -4, 43)), (1.60, (57, 2, 14)), (1.80, (76, 5, 14.5)), (1.98, (96, 1, 14)), (2.17, (115, -4, 16.5)), (2.36, (134, 1, 14)), (2.6, (158, 4, 16.5)))
    lean = path(t, (0, 1), (.62, 9), (1.1, 6), (1.45, 16), (1.75, 7), (2.4, 5)); T_ = tm(hip, lean, tw); sw = path(t, (1.1, 0), (1.42, 15), (1.62, 6), (1.95, -20), (2.33, 20), (2.7, -20)); u = ease((t - .15) / .4); v = ease((t - .30) / .4)
    bal = math.sin(math.pi * clamp((t - 1.15) / .7)); h0, h1 = hang(T_, 0, -sw), hang(T_, 1, sw); h0 = mixp(h0, ap(T_, (4, 44, 12)), bal * .8); h1 = mixp(h1, ap(T_, (4, -44, 12)), bal * .8)
    hands = (mixp(ap(q, (3, 23, 72)), h0, u), mixp(ap(q, (19, -4, 98)), h1, v)); pl = (mixp((0, -1, .2), (0, -1, 0), u), mixp((-1, .1, 0), (0, 1, 0), v))
    fy = (8 - 22 * (1 - ease((t - 1.25) / .3)), -8 - 22 * (1 - ease((t - .8) / .3)))
    head = (9 * snap(t, .1, .2) - 26 * ease((t - .45) / .25) + 25 * ease((t - .9) / .3) - 8 * ease((t - 1.9) / .3), 2 + 12 * bal, 13 * math.sin(2 * math.pi * clamp((t - .12) / .8)) * (t < .92))
    return dict(hip=hip, lean=lean, twist=tw, feet=(L_, R_), foot_yaw=fy, hands=hands, palm=pl, grip=(.45, .4), elbow=((-.7, 1, -.2), (-.7, -1, -.2)), head=head)
def still_(t, t1): return t if t < t1 - .2 else t1 - .2 + .2 * (1 - math.exp(-(t - t1 + .2) / .2))           # time runs out softly: people freeze
def draw(t):
    x = T0 + t; m = talk(x)['open']; base(*MAN[:2], 0, MAN[3]); got = {}; p = man(t)
    def f(F): o = statue(F, t, st=.27, wipe=WIPE, lid=.12 + .85 * blink(t, .32, 1.72), gaze=(.1, -.5 * math.sin(math.pi * clamp((t - 1.1) / .7))), smile=.25 + .3 * ease(t - 1.4), **p); got['p'] = ap(o['head'], (.4, 0, 12.8))
    put('man', f, *ORG, Y); h = A3(wpos(ORG, Y, got['p']))
    # the hero rides until the big step, then flaps, hangs in the air and lands on the empty plinth
    t1, t2 = 1.12, 2.10; w = ease((t - t1) / .08) * (1 - ease((t - t2) / .1)); half = max(0, math.sin(math.pi * clamp((t - .5) / .30)))
    if t > t1: man_h = A3((.130, 2.045, 2.014)); q = path(t, (t1, man_h), (1.38, (.03, 2.17, 2.13)), (1.70, (-.09, 2.33, 1.62)), (t2, (-.07, 2.30, .45)), (t2 + .01, (-.07, 2.30, .45)))
    else: q = h - (0, 0, .012)
    wi = None if w < .05 and half < .05 else flap(t, 7, 50, 16) if w >= .05 else (25 + 40 * half,) * 2; lg = 1 - w
    put('hero', lambda F: hero(F, .5, z=(-6 * math.sin(math.pi * clamp((t - t2) / .25)) if t > t2 else 0), pitch=-4 - 22 * w * (t > 1.4) + 6 * half, roll=7 * wave(t, 2.6) * half, wings=wi, head=(-20 * snap(t, .12) + 40 * snap(t, .55) - 25 * snap(t, 1.0) + 30 * snap(t, 2.12), 6 + 24 * snap(t, .5) * (1 - snap(t, 1.05)) + 18 * w - 5 * m, 0), lid=.34 - .26 * snap(t, .55) * (1 - snap(t, 2.2)) + .9 * blink(t, .3), feet=((-2 - 6 * w, 7, 6 * w), (6 - 10 * w, -7, 4 * w)), tail=-10 * w, st=.06, open=m), *q, -66)
    # the teen, ice cream in the hand; the scoops leave the cone on "walk"
    td = 1.62; tt = still_(t, 1.35); C = (31, 13, 113)
    def g(F):
        bend = 7 * ease((t - td) / .1); lk = snap(t, .75, .16); H = A3(C) - (0, 0, bend * .6); person(F, 'teen', hat=beanie, hip=(0, 1.2 * wave(tt, .3), 62.6), lean=3 - 5 * lk, head=(-8 + 26 * lk, 12 - 18 * lk + 24 * snap(t, 2.12, .14), 0), hands=(H + (0, 0, 3 - 16 * 0), None), palm=((.1, -1, 0), None), grip=(.62, .4), lid=.1 - .1 * lk, brow=1.2 * lk, st=.28); a = Tr(*(H + (1.5, 0, -1))) @ Ry(14 * ease((t - td + .12) / .15)); F.tube([(0, 0, -7), (0, 0, 7)], (.5, 4.3), '#d9a04e', 9, M=a, seed=2)
        u = max(0, t - td); z = 9.0
        for r, c, dz, sd in ((5.4, '#ff9cc4', 0, 2), (4.7, '#fff2d8', 7.0, 3)):
            P = ap(a, (0, 0, z + dz)); zz = P[2] - 490 * u * u; gx = P[0] + 26 * u; land = zz < 45 + r * .55 + dz * .35; k = ease((45 + r * .55 + dz * .35 - zz) / 14) if land else 0; F.blob((min(gx, P[0] + 12.5), P[1], max(zz, 45 + r * .55 + dz * .35)), (r * (1 + .55 * k), r * (1 + .55 * k), r * (1 - .45 * k)), c, 2, .06, seed=sd)
    put('teen', g, -.68, 2.04, 0, 10)
    t3 = still_(t, 1.15); lk = snap(t, 1.2, .16); stroll(t3, 'tourist', 1.95, 4.1, 186, .8, p=.3, head=(-6 + 44 * lk, 2, 0), brow=lk); t4 = still_(t, 1.5); lk2 = snap(t, 1.5, .16); stroll(t4, 'auntie', -1.18, 4.5, 6, .55, p=.1, hat=church_hat, head=(-50 * lk2, 0, 0), brow=lk2); stander(still_(t, 1.7), 'gran', .55, 6.2, -150, head=(-35 + 65 * snap(t, 1.7, .16), 2, 0)); birds(t, -.2, 7.2, 4, 3)
def cam(t): k = ease(t / 2.42); d = ease((t - .95) / .95); aim((-.18 + .10 * k, -.55, 1.12), (-.06 + .14 * k + .06 * d, 2.35, 1.47 - .36 * d), 45, 2.8 - .75 * ease((t - 1.3) / 1.0), 4)
if __name__ == '__main__': import world as W; W.run(8, draw, cam)
