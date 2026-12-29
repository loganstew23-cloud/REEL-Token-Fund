"""16: I said, 'Bitch, I swear all the damn time.' (T0 30.92) hero close in the stand, wing on the chest from .16, chin up on 'swear' (1.04), on 'damn' (1.68) both wings burst open and the bailiff behind ducks"""
from world import *; from kit_r3 import *
T0 = 30.92; H = (0, 1.75, .94); HY = -72; DAMN = 1.68
def draw(t):
    m = talk(T0 + t)['open']; court(y=4.7, witness=0, desk_=0); put('stand', stand, 0, H[1] + .27, 0, -90); d = snap(t, DAMN - .05, .12); sh = d * math.exp(-2.2 * max(0, t - DAMN))
    sw = bump(t, .62, .08, .2) * .5 + snap(t, .96); judge(t, y=4.7, st=.38, up=.25 * d, hands=((36, 17, 63), (36, -17, 63)), head=(0, 12, 6 * d), lid=.45 - .4 * d, brow=.7 * d)
    def b(F, o): m0 = F.M; F.M = m0 @ Tr(33, 0, 84 - 10 * d) @ Rz(0); lawbook(F, Rz(90)); F.M = m0
    stander(t, 'bailiff', -.44, 2.78, -62, st=.30, f=b, hands=((30, 9, 81.5 - 10 * d), (30, -9, 81.5 - 10 * d)), palm=((.1, -.1, 1), (.1, .1, 1)), grip=(.15, .15), elbow=((-.5, .8, -.8), (-.5, -.8, -.8)), hip=(-5 * d, 0, 62.5 - 13 * d), lean=5 - 8 * d, head=(10, 2 + 6 * d - 4 * snap(t, .66), 5 * wave(t, .4)), lid=.12 + .85 * blink(t, .72, 1.3) - .1 * d, brow=.2 + .8 * snap(t, .64))
    def h(F):
        kw = dict(z=1.5 * sw + 2 * d + 1.5 * d * abs(wave(t, 3.2)), pitch=-6 * sw - 5 * d, roll=3 * sh * wave(t, 3.2), head=(-14 + 10 * snap(t, .60) - 12 * snap(t, 1.36) + 14 * snap(t, 1.56) + 16 * sh * wave(t, 4.2), 2 - 9 * sw - 5 * m + 4 * d, -6 * snap(t, .60) + 8 * snap(t, 1.36) + 9 * sh * wave(t, 4.2, .2)), hx=(1.5 * m, 2 * sw + 2 * d), lid=clamp(.36 + .10 * sw * (1 - d) - .30 * d + .8 * blink(t, .60, 1.36, 2.3)), st=.045, open=m, tail=6 * d)
        up = snap(t, .14, .13)
        if d < .03: tip = mix3((14, -44, -14), (36, 2, 3 + 2 * bump(t, .62, .06, .12) + 2 * bump(t, 1.04, .06, .12)), up); o = hero_arm(F, .56, (None, tip if up > .02 else None), back=mix3((-1, 0, -.1), (-.2, -.5, -.9), up), **kw)
        else: a = -30 + 74 * d + 13 * sh * wave(t, 3.2, .1); o = hero(F, .56, wings=(a, a + 4), **kw)
        crumbs(F, o['body'], n=9 if t < DAMN else 6); fly(F, t - DAMN, (18, 0, 26), 22, 6, 110, 120, (.5, 1.4), d=(30, 0))
    put('hero', h, *H, HY)
def cam(t): k = t / 2.5; q = ease((t - DAMN + .08) / .16); aim((.05 - .05 * k, -.12 + .10 * k, 1.42), (-.01, 1.75, 1.235 + .01 * q), 104 + 5 * k - 27 * q, 1.80, 5)
if __name__ == '__main__': import world as W; W.run(16, draw, cam)
