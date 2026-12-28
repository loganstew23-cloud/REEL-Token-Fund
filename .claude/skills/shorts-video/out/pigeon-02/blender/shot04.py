"""04: I'm a pigeon (.1). I stay over the barbershop (1.2), third gutter (2.3), me and my wife Denise (3.1-3.6)"""
import world as W; from world import *; from kit_p1 import *
X, Y, Z = -.31, 1.40, 1.36; DX = .25
def draw(t):
    pf = ease((t - .05) / .22); dn = pop(t, 1.18, .12, .30, .12); gt = pop(t, 2.26, .12, .26, .12); lk = snap(t, 3.22)
    hd = 6 - 14 * pf + 30 * dn + 40 * gt + 6 * pop(t, .62, .1, .1, .12); tn = 1 - .3 * (snap(t, .10) - snap(t, 1.06) + snap(t, 1.72) - snap(t, 2.20) + snap(t, 2.74) - lk)
    hero(X, Y, Z, .30, turn=tn, head=hd + 3 * lk, gaze=(.9, .9) if dn + gt > .4 else ((.45, .1) if tn < .85 else (1, 0)), lid=max(.32 + .06 * dn, .95 * blink(t, .86, 2.0, 3.0, 3.85)), puff=1 + .10 * pf - .06 * gt + .015 * wave(t, .5), rot=-5 * pf + 6 * gt, tail=5 * pf + 9 * gt + 3 * wave(t, .4))
    softnest(0)
    u = (t - 2.92) / .38
    if u > 0:                                                                       # up from behind the roof tiles, over the nest's end, onto the gutter
        v = min(1, u); q = ease(v); sq = pop(t, 3.30, .05, .02, .16); bat = max(blink(t, 3.56), blink(t, 3.72), blink(t, 3.88)); lean_ = ease((t - 3.46) / .2)
        denise(.17 + (DX - .17) * v, 1.98 - .58 * v, .98 + (Z - .98) * v + .46 * math.sin(math.pi * v), .29, flip=True, turn=1 - .2 * snap(t, 3.42), head=-6 + 10 * sq - 6 * lean_ + 4 * wave(t, 1.6) * lean_, gaze=(.6, -.3), lid=max(.28, .95 * bat), flap=-50 * (1 - q) * (1 - .5 * math.cos(22 * t)), puff=1 - .12 * sq + .015 * wave(t, .6), tail=8 * (1 - q) + 6 * sq)
    softnest(1)
    pole(-.24, 1.38, .62, t, h=.50, r=.062)
def cam(t):
    a = ease(t / 2.4); b = ease((t - 2.35) / .85); aim((-.10 + .08 * b, -.36 - .02 * b, 1.50 + .06 * a), (-.27 + .02 * a + .215 * b, 1.4, 1.43 + .10 * a + .0 * b), 104 + 10 * a - 21 * b, 1.72, 6)
if __name__ == '__main__': W.run(4, draw, cam, place='roof', props=roost)
