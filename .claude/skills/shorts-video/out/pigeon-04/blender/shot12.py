"""12: Then a cop handed me a piece of paper, (T0 23.00) The cop folds down to bird height and holds a ticket right under the beak"""
from kit_r2 import *
T0 = 23.0; CX, CY, YC = .50, 1.98, 197; HP = (-.20, 1.93, .45); YH = -28
def draw(t):
    x = T0 + t; m = talk(x)['open']; base(-.26, 1.98, 0, -90)
    dn = ease((t - .06) / .42); ov = 3.5 * math.exp(-max(0, t - .48) * 7) * math.sin(max(0, t - .48) * 16) * (t > .48); g = path(t, (.52, 0), (.78, .55), (1.00, 1.06), (1.12, 1.0)); nod = snap(t, 1.42, .16) - snap(t, 1.60, .16)
    lean = 4 + 37 * dn + ov; hip = (-13 * dn, .6 * wave(t, .5), 62.6 - 3.5 * dn); T_ = tm(hip, lean, 0); pocket = ap(T_, (19, -7, 24)); out = A3((36.5, -4 + .5 * wave(t, 1.1), 78.5 + .5 * wave(t, .9) + 1.5 * nod)); H = mixp(pocket, out, g) + A3((0, 0, 7 * math.sin(math.pi * clamp(g))))
    def f(F):
        o = person(F, 'cop', hat=police_cap, hip=hip, lean=lean, twist=4 * g, feet=((1, 10, 0, 0), (-3, -10, 0, 0)), hands=(ap(tm(hip, lean), (-6, 23, 4)), H), palm=((.3, -1, .1), mixp((-1, .3, 0), (-.25, 1, .1), clamp(g))), grip=(.35, .55), elbow=((-.6, 1, .5), (-.4, -1, -.3)), head=(6 + 5 * dn + 3 * nod, 2 + 9 * dn + 7 * nod - .6 * ov, -5 * snap(t, .85)), lid=.14 + .12 * dn + .9 * blink(t, .30, 1.30), brow=-.3 + .9 * snap(t, 1.42), smile=.15, gaze=(.1, -.35), st=.22); star(F, o['torso'] @ Tr(18.5, 10, 33) @ Ry(-8), 4.2)
        if t > .60: fl = 13 * math.sin(16 * (t - .9)) * math.exp(-max(0, t - .9) * 4.0) * (t > .7); h = o['hold'][1]; ticket(F, Tr(h[0] + 5.5, h[1] + .5, h[2] + .5) @ Rz(-62) @ Ry(fl) @ Sc(1.25))
    put('cop', f, CX, CY, 0, YC)
    lk = snap(t, .12); tk = snap(t, 1.02); bk = snap(t, 1.52); pk = snap(t, 1.80)
    put('hero', lambda F: hero(F, .5, head=(-30 + 34 * lk - 14 * tk + 14 * bk - 20 * pk, 8 - 27 * lk + 38 * tk - 38 * bk + 34 * pk - 5 * m, 13 * snap(t, 1.24) * (1 - bk) - 10 * bk * (1 - pk)), hx=(-3 * snap(t, .2) + 5 * tk - 5 * bk + 5 * pk, 2 * lk - 3 * tk + 2 * bk), pitch=1.1 * wave(t, .9) - 4 * snap(t, .22) + 5 * tk, tail=-8 * snap(t, .22) + 8 * tk, lid=.36 - .18 * tk + .18 * bk + .9 * blink(t, .62, 1.70), open=m, st=.048, feet=((-2, 7, 0), (5, -7, 0))), *HP, YH)
    stroll(t, 'auntie', -1.30, 5.0, 6, .5, p=.2, hat=church_hat, head=(-35, 0, 0)); stroll(t, 'teen', 2.0, 6.2, 178, .65, p=.5, hat=beanie); stander(t, 'gran', -.30, 6.8, -60); birds(t, .9, 6.0, 3, 5)
def cam(t): k = ease(t / 2.08); aim((-.10 + .05 * k, -.50, 1.02), (.075, 1.95, .955), 87 + 3 * k, 2.42, 4)
if __name__ == '__main__': import world as W; W.run(12, draw, cam)
