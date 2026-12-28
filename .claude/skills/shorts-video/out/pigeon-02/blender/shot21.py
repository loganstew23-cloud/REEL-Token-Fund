"""21: Somebody (.09) stepped out the dark (1.01) and slid him (1.6) a quarter (1.83)"""
import kit_p5 as K, world as W; from kit_p5 import *
DK = (.020, .020, .032)
class Shade(Star):
    """nobody: a black shape, only a slit of eye catches the light"""
    def draw(s, m, mat=None, tint=None, **k):
        g = FK_c.get; c = s.cast; s.cast = np.array((1.5, 1.4, 1.3) if any(m is g(q) for q in ('piris', 'pspk')) else c, float); super().draw(m, mat, tint, **k); s.cast = c
def shade(*a, **k):
    old = K.Star; K.Star = Shade
    try: star(*a, cast=DK, key='shade', **k)
    finally: K.Star = old
BX, BY, HH = -.80, 2.78, (-.15, .10)
def draw(t):
    st = ease((t - .12) / .78); q = 1.2 * st; hop = abs(math.sin(math.pi * 3 * st)) * .012; psh = ease((t - 1.40) / .36); bk = ease((t - 1.92) / .2)
    dx = .52 - .26 * st; shade(dx, 2.66, hop, s=.40, flip=True, lid=.46 + .5 * blink(t, .18, 1.2), gaze=(1, .3), rot=4 + 6 * psh, head=6 * wave(st, 1.5) * (1 - st) + 8 * psh, flap=112 * ease((t - 1.12) / .2) + 14 * psh - 60 * bk, far=0)
    lid = LIDO[0]; lid.rotation_euler = (.10, .14 + .16 * pop(t, .10, .08, .02, .1) + .10 * pop(t, .34, .06, .01, .1), .5)
    cx = .02 - .135 * psh; on = ease((t - 1.24) / .08)
    up = .11 * ease((t - 1.98) / .2)                                         # he picks it up
    lean = 60; bob = 30; a, e = hand(HH[0], HH[1] + up, BX, 1.90, lean, bob, wide=1.2, up=False); nod = pop(t, 1.95, .1, .05, .15)
    man('barber', BX, BY, 1.90, mid=apron, over=comb_ear, key='bar21', lean=lean, bob=bob, head=-50 + 6 * snap(t, .5) + 5 * nod - 3 * wave(t, .5), armF=a, elbF=e, wrF=40, armB=-6, elbB=-60, gaze=(1, .5 + .4 * snap(t, .5)), brow=.3 + .6 * snap(t, .5) * (1 - snap(t, 1.9)), smile=.3 + .7 * snap(t, 1.9), mouth=.05, **foot('F', 11, 0, bob), **foot('B', -9, 0, bob, 34))
    if t > 1.22: coin(cx, 2.60, .058 + up, .058 * on, (90, 0, 0)); fl = pop(t, 1.80, .07, .05, .2); star4('gl', (cx + .02, 2.55, .085 + up), .20 * fl + .001, 90 - 25 * (t - 1.7))
def cam(t): k = t / 2.25; aim((.02, .0, .56), (-.005, 2.7, .40), 100 + 8 * k, 2.68, 8)
def props(): alley(key=(24, (-1.3, .6, 1.7), (-.3, 2.7, .5)), rim=(26, (-1.6, 3.7, 1.9), (-.4, 2.8, .7)))
if __name__ == '__main__': W.run(21, draw, cam, place='street', props=props)
