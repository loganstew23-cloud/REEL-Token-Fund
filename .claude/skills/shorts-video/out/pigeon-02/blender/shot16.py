"""16: I mean (.2), I was gonna anyway (.9-1.5)"""
import world as W; from world import *
import kit_p4 as K4, kit_p3 as P3
def draw(t):
    back = snap(t, .20, .09); fwd = snap(t, .84, .09); sink = ease((t - .98) / .42); br = wave(t, .5); land = 1.36; hit = pop(t, land, .06, .02, .16)
    tn = 1 - 1.8 * back + 1.6 * fwd; h = -5 + 16 * snap(t, .44) * (1 - fwd) + 3 * fwd - 3 * snap(t, 1.0) + 4 * hit
    HM = chain(T(0, -26), T(24, -48), Rot(-8 * .35), T(5, -40), Rot(-8 * .65), T(-5, 40)); u = min(1, max(0, (t - .30) / (land - .30)))
    def fe(F):
        if u < 1: m = chain(HM, T(-2 + 17 * math.sin(7 * u) * (1 - u), -74 - 74 * (1 - u)), Rot(26 * math.cos(7 * u) * (1 - u) - 13))
        else: m = chain(F.head, T(-2, -74 + 2 * hit), Rot(-13 + 3 * wave(t, 1.2)))
        F.push = 3; F.draw(M('fe16', [(-17, 3), (-10, -2.2), (2, -4.6), (14, -3), (22, 2.4), (12, 3), (-1, 2.2), (-10, 4)], lambda a, b: mix('#ffffff', '#a9b6d6', min(1, max(0, (b + 4) / 8))), puff=.7, rings=2, seed=2), m); F.draw(M('fq16', [(-24, 6.4), (-10, .8), (4, -1), (17, .6), (17, 1.1), (4, -.3), (-10, 1.7), (-24, 7.2)], '#8a94b4', puff=.3, rings=1), m); F.push = 0
    hero(.09, 1.18, .86, yaw=-2, flip=True, turn=tn, head=h, gaze=(1, .5 * back * (1 - fwd)) if tn < .5 else (.35, .05), lid=.10 + .02 * back + .27 * sink + .55 * blink(t, 1.08) * (t > .99), puff=1 + .015 * br, tail=3 * hit, over=fe)
    K4.splat(.36, 1.12, .861, 1)
    K4.towelman_up(t + 2.42)
def cam(t): k = t / 1.83; aim((.06, -.40 + .08 * k, 1.20), (.045, 1.18, 1.165), 108, 1.55, 6)
if __name__ == '__main__': W.run(16, draw, cam, props=lambda: P3.flat_shop())
