"""14: And one ugly little dog in a sweater got pushed around in a stroller"""
import world as W; from world import *; from kit_r3 import *
T0 = 33.25; X0, Y0, YAW, V_ = -.62, 5.75, -70, .66
def pos(t): d = V_ * t; a = math.radians(YAW); return X0 + d * math.cos(a), Y0 + d * math.sin(a)
def draw(t):
    x, y = pos(t); ph = t * V_ / (stride(24) / 100) + .1; r = t * V_ / .094; jig = .5 * wave(t, 3.1) + .3 * wave(t, 5.3)
    def f(F):
        F.M = Tr(-83, 0, 0); p = pose(walk(ph, 24)); p['lean'] = 10; person(F, 'staff', **p, hands=((30, 13, 92), (30, -13, 92)), grip=(.95, .95), palm=((.2, 0, -1),) * 2, head=(12 * wave(t, .22), 7, 0), lid=.15 + .85 * blink(t, .9, 2.8), st=.3)
        F.M = np.eye(4); stroller(F, r)
        F.M = Tr(7, 0, 49 + jig); up = path(t, (0, 0), (.25, 0), (.55, 1)); dog(F, 'ugly', dogpose('ugly', 'sit'), sweater='#e0342e', collar=None, st=.2, wag=.2 * wave(t, 1), head=(path(t, (0, 20), (.5, 20), (1.1, -16), (1.9, -12), (2.5, 14), (3.3, 10), (4, 0)), 8 * (1 - up) - 11 * up + 1.5 * wave(t, .8), 3 * wave(t, .4)), lid=.16 + .3 * path(t, (2.2, 0), (2.7, 1)) + .6 * blink(t, .35, 2.0, 3.5), open=.10 + .04 * wave(t, 1.3), tongue=.55, sway=.5 * wave(t, 3), ear=.1 * wave(t, 3)); F.M = np.eye(4)
    put('stroller', f, x, y, 0, YAW)
    put('bull', lambda F: dog(F, 'bulldog', dogpose('bulldog', 'sit'), wag=wave(t, 2.4), open=.3, head=(path(t, (0, 10), (2, 25), (4, 58)), 6 * snap(t, 2.2, .4), 0), collar='#ffb52e', st=.36), .62, 7.0, 0, 200)
    put('shiba', lambda F: dog(F, 'shiba', dogpose('shiba', 'bow'), wag=wave(t, 3), head=(8 * wave(t, .4), -6, 0), st=.4), -.85, 8.3, 0, 15)
    man_bench(t, 1.5, 10.0, -115, st=.45); put('poodle', lambda F: dog(F, 'poodle', dogpose('poodle', 'walk', t * .6 / (dstride('poodle') / 100)), wag=wave(t, 2.5), st=.45), -2.6 + .6 * t, 11.5, 0, 0)
def cam(t):
    x, y = pos(t); k = t / 4; e = ease(k); cy = -.45 + .15 * k; d = y - cy; h = 2.12 - .80 * e                       # h = metres of picture height at the stroller
    aim((.28 - .12 * k, cy, .52 + .10 * k), (x + .03 + .03 * e, y, .55 + .30 * e), 64 * d / h, d - .15, 9)
if __name__ == '__main__': W.run(14, draw, cam)
