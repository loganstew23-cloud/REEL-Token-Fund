"""27: So (.1), who next (.7) in the chair (1.0-1.3)? A huge afro sits down; ends on the first frame of shot 01"""
import world as W; from world import *; import shot01 as S1
C, A, L = S1.C, S1.A, S1.L; H = 1.78; HX = S1.HX
def draw(t):
    dn = ease((t - .05) / .62); st = 1 - dn; bo = sit(H)['bob']; land = pop(t, .62, .05, .02, .22)
    x = HX + .16 * st; P = blend(dict(legF=8, kneeF=6, legB=-2, kneeB=4, ankF=0, ankB=0, lean=10, head=-6, bob=2), {**sit(H), 'lean': -4}, dn); P['bob'] += 1.6 * land; P['lean'] += 10 * math.sin(math.pi * dn)
    wig = 4 * wave(t, 1.6) * dn; P['head'] += wig * .6
    person('afro', x, CHAIR[1] + .02, H, armF=26 + 20 * dn, elbF=-40 - 18 * dn, armB=20 + 20 * dn, elbB=-45 - 14 * dn, mouth=.35 + .2 * land, smile=1, brow=.7, blush=.5, eye=1.08, gaze=(1, .2), **P)
    # barber: the empty hand comes up over the hair, as in the first frame of shot 01
    k = ease((t - .85) / .4); bx, by = -.27, CHAIR[1] - .02; ln = 2 + 5 * k; hv = wave(t, 1.3)
    a, e = hand(-.02 + .19 * k + .012 * hv, 1.24 + .52 * k - .012 * hv, bx, 1.9, ln, 2, wide=1.2); b, f = hand(.0, 1.20, bx, 1.9, ln, 2, wide=1.2, back=True)
    barber(bx, by, tool=False, push=12, key='bh0', lean=ln, bob=2, head=2 - 6 * k, armF=a, elbF=e, armB=b, elbB=f, wrF=25 * k, gaze=(1, .1 - .2 * k), smile=.5, brow=.2 + .7 * ease((t - .9) / .15), mouth=.05, eye=1 + .12 * k, **foot('F', 7, 0, 2), **foot('B', -9, 0, 2))
    person('waiter1', on_screen(.02, 4.2, S1.C, A, L), 4.2, 1.78, lean=4, head=24 + 4 * wave(t - 2.22, .3), lid=1, mouth=.25 + .2 * wave(t - 2.22, .3), bob=2, **foot('F', 5, 0, 2), **foot('B', -6, 0, 2))
    v = t - 2.22; person('waiter2', on_screen(.985, 4.0, S1.C, A, L), 4.0, 1.70, flip=True, extra=phone, armF=52 + 4 * wave(v, 2.2), elbF=-70, armB=30 + 25 * wave(v, 1.6), elbB=-60, head=5 * wave(v, 2.2), mouth=.3 + .5 * abs(wave(v, 2.4)), brow=-1, bob=2, **foot('F', 5, 0, 2), **foot('B', -6, 0, 2))
    # both birds snap to him together on "next", then he turns to us on "chair"
    s, us = snap(t, .68), snap(t, 1.22)
    hero(-.33, 1.18, .86, yaw=2, turn=-.8 + 1.8 * s - .3 * us, head=-2 - 8 * s + 6 * us, gaze=(1 - .8 * us, -.3 + .4 * us), lid=.36 - .10 * s - .16 * us + .6 * blink(t, .45, 1.75), puff=1 + .015 * wave(v, .5))
    denise(.20, 1.28, .86, .38, curls=0, flip=True, turn=-.8 + 1.8 * s, head=2 - 6 * s, lid=.3 - .1 * s + .6 * blink(t, .4, 1.9))
    pole(-.86, 3.0, 1.75, v)
def cam(t): k = 1 - t / 2.22; aim((C[0] - .04 * k, C[1] - .14 * k, C[2]), A, L, 3.9, 9)
if __name__ == '__main__': W.run(27, draw, cam, props=shop)
