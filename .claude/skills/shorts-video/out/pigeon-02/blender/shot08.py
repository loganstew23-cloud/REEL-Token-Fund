"""08: Unc (.2), you cooked (.6)"""
import world as W; from world import *
import kit_p2 as K
C, A, L = (-.02, -.42, 1.44), (-.035, 1.18, 1.335), 116
GONE = (1, 4, 7, 9)
def draw(t):
    H, y = 1.74, 3.55; x = on_screen(.69, y, C, A, L); g1 = pop(t, .12, .05, .02, .2) + pop(t, .92, .05, .02, .2); g2 = pop(t, .42, .05, .02, .2) + pop(t, 1.2, .05, .02, .2); b = 2 + 1.2 * wave(t, 1.25)
    a, e = hand(x + .27, 1.40 + .07 * g1, x, H, -7, b, wide=1.04); c, d = hand(x + .33, 1.58 + .07 * g2, x, H, -7, b, wide=1.04, back=True)
    person('unc', x, y, H, key='uncback', over=K.hairs(GONE, lambda j: 6 * wave(t, 1.25, j * .1)), extra=lambda F, M_: K.finger_gun(F, M_, des=-105 - 40 * g1), armF=a, elbF=e, armB=c, elbB=d, lean=-7, head=-2 + 5 * wave(t, 1.25), bob=b, smile=1, mouth=.45, brow=1, blush=.5, gaze=(1, 0), lid=.9 * pop(t, .5, .08, .1, .1), **foot('F', 9, 0, b), **foot('B', -7, 0, b))
    s1, s2, s3 = snap(t, .22), snap(t, .52), snap(t, 1.12)
    tn = 1 - 1.8 * s1 + 1.7 * s2 - 1.7 * s3; tn = math.copysign(max(abs(tn), .5), tn); ld = .32 + .63 * ease((t - .60) / .10) * (1 - ease((t - 1.02) / .12)) + .08 * snap(t, 1.1)
    hero(-.20, 1.18, .86, yaw=2, turn=tn, head=-6 + 5 * s1 - 5 * s2 + 12 * ease((t - .6) / .12) - 5 * s3, gaze=(1, -.1) if tn > .5 else (.3, .1), lid=ld, puff=1 + .015 * wave(t, .6) + .03 * pop(t, .62, .2, .1, .4))
def cam(t): k = t / 1.5; aim((C[0], C[1] + .10 * k, C[2]), A, L, 1.62 - .1 * k, 6)
if __name__ == '__main__': W.run(8, draw, cam, props=lambda: shop(chair_=False))
