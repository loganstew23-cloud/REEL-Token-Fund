"""26: just looked at me (T0 37.50). Her two yellow eyes fill the picture; pupils go from pinpoint to huge, on 'me' a roast leg shines in each of them. The back of his little head low in front, he looks from one eye to the other"""
from kit_r4 import *
T0 = 37.5; HERO = (.05, 2.02, TOP - .015)
def cam(t): k = ease(t / 1.33); aim((.05 - .02 * k, .62 + .10 * k, 1.42), (.05, 2.7, 1.455 - .01 * k), 152 + 20 * k, 2.12, 9)
def draw(t):
    g = ease((t - .10) / .72); pup = .16 + .52 * g + .10 * snap(t, .74, .10) - .04 * snap(t, .86, .12) + .012 * wave(t, 6); z = (.0, -.42); r = snap(t, .76, .12)
    guests(t, ((-1.35, 4.3, 0), (1.4, 4.6, 2)), st=.6)
    def f(F, o):
        if r > .02:
            for s in (1, -1): drumstick(F, eye_m(o['head'], s, z, .6) @ Tr(.05, 0, .09) @ Rx(5 * wave(t, 1.6, .2 * s)), .64 * (r + .22 * math.sin(math.pi * clamp((t - .76) / .22))))
    lady(t, st=.04, head=(1.2 * wave(t, .3), 9 + 5 * ease(t / 1.2), 3 * wave(t, .35) + 4 * snap(t, .74, .2)), hx=(4 * ease(t), 0), pup=pup, cross=.6, gaze=z, lid=max(.20 - .16 * g, 1.0 * blink(t, .11)), brow=-.5 + 1.0 * g, crest=.35 * snap(t, .74), f=f)
    y = 20 * (snap(t, .22) - 2 * snap(t, .52) + snap(t, .80)); put('hero', lambda F: bowtie(F, hero(F, .5, head=(y, -8, 5 * snap(t, .80)), hx=(0, 1.0 * wave(t, .9) - 3 * snap(t, .80)), st=.05)), *HERO, 90)
if __name__ == '__main__': import world as W; W.run(26, draw, cam)
