"""12: Them two been stuck at the mouth (1.2) a whole song (2.0)"""
from kit_q4 import *
Y = 4.0; KX, KZ = .10, 1.405; FEET = dict(kim=(-.10, -.26), dre=(.32, .52))
def couple(t, y=Y):
    ro = wave(t, .62, .06); sq = .5 + .5 * wave(t, 1.24, .1); K = (KX + .045 * ro, KZ + .012 * abs(ro)); px = 9.15 + .2 * sq; fu = .35 + .65 * ease((t - .15) / .45) - .12 * (1 - sq)
    a, b = 6 + 3.2 * ro, -14 - 4 * ro - 2 * sq; hx, bob = solve(K, 1.66, False, a, b, px); face = dict(lid=1, smile=.4, blush=1)
    kisser('kim', hx, y - .03, 1.66, False, a, b, bob, px, FEET['kim'], up=fu, fat=1 + .2 * sq, push=7, armF=66 + 3 * ro, elbF=-52 - 6 * sq, wrF=-10 + 24 * sq, armB=80, elbB=-45, brow=.9, **face)
    a, b = 9 - 3.2 * ro, 13 - 4 * ro + 2 * sq; hx, bob = solve(K, 1.78, True, a, b, px)
    kisser('dre', hx, y + .03, 1.78, True, a, b, bob, px, FEET['dre'], fat=1 + .2 * sq, push=13, armF=34 - 2 * ro, elbF=-56, wrF=14 * wave(t, 1.24), armB=30, elbB=-60, brow=1.0, **face)
def draw(t):
    couple(t)
    for n, (x, o, c) in enumerate(((-.30, .0, '#ffd23c'), (.60, .33, '#38d6c4'), (-.42, .66, '#ff5fa2'))):
        u = (t * .42 + o + .1) % 1; s = .5 * min(1, u * 7, (1 - u) * 7); s > .02 and note(x + .07 * math.sin(6 * u + n), Y - .1, 1.30 + .50 * u, s, 14 * math.sin(7 * u + n), n % 2, c)
    b = .5 - .5 * math.cos(2 * math.pi * 1.24 * t); bird(.54, 3.25, 0, yaw=-10, flip=True, head=-52 + 9 * snap(t, .35) - 9 * snap(t, .95) + 34 * snap(t, 1.95), gaze=(1 - 1.0 * snap(t, 1.95), -.7 + .8 * snap(t, 1.95)), lid=.32 + .6 * blink(t, .7, 2.35), bob=.8 * b, tail=-5 * b)
def cam(t): aim((-.20 + .04 * t, -.35 + .06 * t, .85), (.17, Y, .70 + .02 * t), 100, 4.33, 8)
if __name__ == '__main__': W.run(12, draw, cam, lamp=None)
