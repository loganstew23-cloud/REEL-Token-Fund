"""17: and bars so can't no CAT get in. (T0 31.00) the cat reaches through, the paw stops a hand short of his tail"""
from kit_r3 import *
T0 = 31.00; C = (.268, 1.99)
def draw(t):
    m = talk(T0 + t)['open']; put('bars', lambda F: bars(F, 300, 230, 26, '#3c424e', 2.2), .0, 1.80, 0, -90)
    sw = wave(t, 1.9, .1) * (.5 + .5 * snap(t, 1.16, .2)); reach = .75 + .25 * snap(t, 1.20, .1) - .5 * snap(t, 1.62, .25)
    def c(F):
        p = dogpose('cat', 'sit'); p.update(pitch=-58, z=30, x=-6, neck=30, nod=6); p['feet'] = [[14, 10, 26], [24 + 14 * reach, -13 + 7 * sw, 25 + 6 * wave(t, 1.9, .35)], [-12, 7, 0], [-12, -7, 0]]
        cat(F, p, head=(5 * wave(t, .8), 6 + 5 * wave(t, 1.1), 8 * sw), wag=wave(t, 1.4), lid=.0 + .9 * blink(t, .5), tongue=0, open=.04 + .6 * snap(t, 1.2, .1) * (1 - snap(t, 1.7)), angry=.8, gaze=(-.5, -.35), st=.24)
    put('cat', c, *C, .0, -100, .0165)
    st = ease((t - .62) / .2); h = snap(t, .30) * (1 - snap(t, .98)) + snap(t, 1.30) * (1 - snap(t, 1.72))
    put('hero', lambda F: hero(F, .5, z=1.0 * wave(t, .8), pitch=-3, head=(16 + 95 * h - 10 * snap(t, 1.72), 2 - 4 * m, 0), feet=((-2, 7, 0), (4, -7, 0)), tail=8 * math.sin(math.pi * clamp((t - 1.24) / .3)), lid=.38 + .9 * blink(t, .98, 1.72), st=.045, open=m), -.14, 1.22, 0, -112)
def cam(t): aim((.05 - .03 * t, -.25 + .03 * t, .56), (.025, 1.4, .37), 76, 1.5, 6)
if __name__ == '__main__': import world as W; W.run(17, draw, cam, place='jail', yaw=CORR, strength=1.3)
