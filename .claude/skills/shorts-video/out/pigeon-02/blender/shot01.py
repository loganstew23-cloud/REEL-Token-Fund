"""01: Bro been plucking (.66) grown-ass men (1.62) since sunup (2.2)"""
import world as W; from world import *
C, A, L = (-.38, -.62, 1.50), (.16, 3.3, 1.24), 74
H, HX = 1.76, CHAIR[0] - .06; HEAD_ = (HX - .06, 1.46)                       # the client's crown
PL = (.10, .62, 1.12, 1.66, 2.20)                                             # one pluck each
TUFT = [(-4.6, -13, -40), (-2.4, -15, -20), (0, -15.8, 0), (2.4, -15.4, 18), (4.6, -14.2, 34)]
def tufts(n):
    def f(F, r):
        cape(F, r)
        for j, (a, b, an) in enumerate(TUFT): curl(F, chain(r['head'], T(a, b), Rot(an), S(1 if j < n else .01)), '#241a1c', r0=2.3, w=.62)
    return f
def draw(t):
    k = sum(ease((t - p) / .10) for p in PL); n = len(PL) - sum(t > p + .04 for p in PL); yank = sum(pop(t, p, .10, .12, .22) for p in PL)
    person('client', HX, CHAIR[1] + .02, H, over=tufts(n), mouth=.12 + .5 * yank, smile=1 - 1.2 * yank, lid=1 - .0 * t, brow=.4 + .5 * yank, blush=.6, **{**sit(H), 'head': 6 - 9 * yank, 'lean': -9 - 2 * yank})
    bx, by = -.23, CHAIR[1] + .24; px, pz = HEAD_[0] - .03 - .03 * yank, HEAD_[1] + .06 + .24 * yank; ln = 9 - 13 * yank
    a, e = hand(px, pz, bx, 1.9, ln, 2, wide=1.2); b, f = hand(HEAD_[0] - .10, 1.30, bx, 1.9, ln, 2, wide=1.2, back=True); held = yank > .25
    barber(bx, by, tool=False, extra=(lambda F, M_: curl(F, M_ @ T(0, 3), '#241a1c', r0=2.6, w=.7)) if held else None, push=5, key='bh%d' % held, lean=ln, bob=2, head=13 - 8 * yank, armF=a, elbF=e, armB=b, elbB=f, gaze=(1, .7), smile=.5, brow=.2, mouth=.05, **foot('F', 7, 0, 2), **foot('B', -9, 0, 2))
    for j, p in enumerate(PL):                                                # the tufts fly off over his shoulder
        u = t - p - .20
        if u > 0: F = Fig('fly%d' % j); curl(F, Rot(300 * u + 60 * j), '#241a1c', r0=2.6, w=.7); F.build('fly%d' % j, (HEAD_[0] - .10 - (.55 + .1 * (j % 3)) * u, by - .5, 1.76 + 1.1 * u - 1.7 * u * u), 1.9)
    # behind: unc naps against the wall, a girl argues with her phone
    person('waiter1', on_screen(.02, 4.2, C, A, L), 4.2, 1.78, lean=4, head=24 + 4 * wave(t, .3), lid=1, mouth=.25 + .2 * wave(t, .3), bob=2, **foot('F', 5, 0, 2), **foot('B', -6, 0, 2))
    person('waiter2', on_screen(.985, 4.0, C, A, L), 4.0, 1.70, flip=True, extra=phone, armF=52 + 4 * wave(t, 2.2), elbF=-70, armB=30 + 25 * wave(t, 1.6), elbB=-60, head=5 * wave(t, 2.2), mouth=.3 + .5 * abs(wave(t, 2.4)), brow=-1, bob=2, **foot('F', 5, 0, 2), **foot('B', -6, 0, 2))
    tn = 1 - 1.8 * snap(t, .95) + 1.8 * snap(t, 1.5) - 1.8 * snap(t, 2.25)
    hero(-.33, 1.18, .86, yaw=2, turn=tn, head=-10 + 8 * snap(t, .95) - 10 * snap(t, 1.5) + 14 * snap(t, 2.25), gaze=(1, -.3) if tn > .5 else (.2, .1), lid=.32 + .6 * blink(t, 1.25, 2.6), puff=1 + .015 * wave(t, .5))
    denise(.20, 1.28, .86, .38, curls=1, flip=True, turn=1 - 1.8 * snap(t, .55) + 1.8 * snap(t, 1.9), head=-4 + 8 * snap(t, .55) - 8 * snap(t, 1.9), lid=.3 + .6 * blink(t, 1.6), tail=5 * pop(t, .55, .1, .05, .2))
    pole(-.86, 3.0, 1.75, t)
def cam(t): k = t / 2.83; aim((C[0] + .04 * k, C[1] + .14 * k, C[2]), A, L, 3.9, 9)
if __name__ == '__main__': W.run(1, draw, cam, props=shop)
