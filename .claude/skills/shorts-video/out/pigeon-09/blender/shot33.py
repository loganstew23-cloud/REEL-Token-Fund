"""33: Bitch, I can't read. (T0 48.50). He screams right into the camera on 'bitch': shoots up off the plate, every feather on end, lemon and salad fly; the menu in his wing is upside down, he shakes it at us on 'read'; she is blown back behind him"""
from kit_r4 import *
T0 = 48.5; P0 = (-.082, 1.96)
def cam(t): k = t / 1.25; aim((.03 - .02 * k, .98 + .02 * k, 1.17), (.02, 1.9, 1.178), 56 + 4 * k, .72, 6)
def draw(t):
    dinner(t, vase=0, men=0, plate=0); guests(t, ((-1.35, 4.6, 2), (1.4, 4.4, 1)), st=.6); platter(t, *P0); m = min(1, 1.15 * talk(T0 + t)['open'] ** .6)
    j = snap(t, .02, .10); br = j * (.78 + .30 * math.exp(-5 * max(0, t - .12)) + .16 * snap(t, .74, .08) * math.exp(-4 * max(0, t - .82)) + .03 * wave(t, 9)); rd = snap(t, .72, .08); sh = rd * math.sin(2 * math.pi * 6.0 * (t - .72)) * math.exp(-1.2 * max(0, t - .8)); mu = ease((t - .16) / .22)
    lg = j * (1 - .35 * snap(t, .40)) + .30 * rd; puff = 1.0 + .42 * br
    def bird(F):
        i0 = len(F.P); T1 = A3((26, 24, 2)) * (1 - mu) + A3((37 + 4 * rd, 31 + 1.5 * sh, 26 + 4 * rd + 2 * sh)) * mu; T2 = A3((8, -30, 4)) * (1 - j) + A3((16 + 8 * wave(t, 2.2), -56, 26 + 9 * wave(t, 2.2, .2))) * j
        o = hero2(F, (tuple(T1), tuple(T2)), z=-17 + 19 * j, pitch=-14 + 20 * lg, feet=((4, 11, 6), (10, -11, 6)), head=(-3 + 16 * (snap(t, .34) - snap(t, .56)) - 7 * snap(t, .56) + 3 * sh, 4 - 5 * m - 2 * lg, 6 * snap(t, .34) - 14 * snap(t, .56) + 5 * sh), hx=(3 + 18 * lg, -5 * lg), lid=.36 * (1 - j) + .10 * snap(t, .40) * (1 - rd), st=.038, open=m, puff=puff, tuft=1.3 * j, gaze=(0, .05), akw=(dict(pole=(-.2, 1, -.6), fd=(-.8, .3, -.5)), dict(pole=(-.2, 1, -.6), fd=(-.7, .2, -.7))))
        del F.P[-3:]; bristle(F, o, br, puff); glaze(F, i0, i0 + 24, tint=(1.05, 1.03, .92), k=.6)
        t_ = np.eye(4); t_[:3, 3] = o['arm'][0]['tip']; M = t_ @ Rz(-2) @ Rx(-9 + 11 * sh) @ Ry(-6); menu(F, M @ Tr(4.4, 5.4, 18.5) @ Sc(.69) @ Rx(180), op=0)      # upside down
        for i in range(3): z = -3.0 + 2.9 * i; F.tube([(.5, -4.4, z - 1), (4.0, -5.0, z - .4), (5.9, -2.6, z), (6.2, 1.6 - .5 * i, z + .4)], (1.5, 1.6, 1.4, .6), ('#5d6884', '#454e68')[i % 2], 7, .6, M, side=(1, 0, 0), seed=i, lump=.04)      # wing tip feathers round its edge
        bow_at(F, o['head'] @ Tr(.92, 0, -1.58) @ Ry(-14 + 6 * sh) @ Sc(1.2 / 15.5))
        return o
    put('hero', bird, *P0, TOP + .025, -88)
    s = max(0, t - .06); q = np.random.RandomState(6)                          # the lemon and bits of salad go up
    fly = lambda v, z0, r: (P0[0] + v[0] * s, P0[1] - .05 + v[1] * s, z0 + v[2] * s - 3.2 * s * s)
    s < .9 and put('lem', lambda F: lemon(F, Rx(500 * s) @ Ry(20 + 300 * s), 5.2), *fly((-.55, -.15, 2.2), 1.27, 0), 0)
    for i in range(11):
        a = q.uniform(0, 6.28); v = (.9 * math.cos(a) * q.uniform(.5, 1), .35 * math.sin(a), q.uniform(.7, 1.5)); p = fly(v, .86, 0); k = q.uniform(1.6, 3.2); c = ('#4fae3a', '#8fd05a', '#3f9a38')[i % 3]
        t > .06 and p[2] > TOP + .01 and put('leaf%d' % i, lambda F: F.tube([(-k, 0, 0), (0, 0, .5 * k), (k, 0, 0)], (.3 * k, .9 * k, .2 * k), c, 7, .18, side=(0, 0, 1), seed=i, lump=.12), p[0] + .25 * math.cos(a), p[1], p[2], 90 * i, tilt=400 * s * (1 - 2 * (i % 2)), roll=250 * s)
    for i in range(9):                                                         # a little spit, loose
        t0, a, w_, k = .07 + .22 * q.rand(), q.uniform(0, 6.28), q.uniform(.03, .15), q.choice((.22, .3, .4, .62)); u = (t - t0) / q.uniform(.16, .30)
        if 0 < u < 1: put('sp%d' % i, lambda F: F.blob((0, 0, 0), (k, k, 1.25 * k), '#dff2ff', 2, .02, mat='wet'), P0[0] + .015 + w_ * u * math.cos(a), 1.66 - .34 * u, 1.19 + .6 * w_ * u * math.sin(a) - .07 * u * u)
    bl = math.exp(-2.2 * max(0, t - .1)) * j
    lady(t, x=.12, y=3.05, bib_=1, lean=-13 * bl - 3 * j, head=(4 * wave(t, .7) - 8, -10 * bl + 4, 6 + 6 * bl), hx=(-3 * bl, 2 * bl), crest=j, lid=.22 * (1 - j) + .9 * blink(t, .66), pup=.42 - .16 * j, brow=1.0 * j, open=.45 * j, gaze=(-.1, -.3))
if __name__ == '__main__': import world as W; W.run(33, draw, cam)
