"""24: Dude said, 'life too heavy' (T0 34.92, 1.58 s). A man creeps along the street bent double under his whole flat: couch, fridge, washer, washing, lamp, and a cat on top; on 'heavy' (1.10) his knees shake"""
from kit_r4 import *
T0 = 34.92; ST = 13
def cam(t): k = t / 1.58; aim((.42 - .12 * k, -.55 + .10 * k,   .66), (.02, 2.6, 1.30 - .03 * k), 59, 2.9, 11)
def draw(t):
    hv = snap(t, 1.04, .14); sh = hv * math.sin(2 * math.pi * 9 * t); d = .34 * (t if t < .85 else .85 + .16 * (1 - math.exp(-(t - .85) / .16)))
    ph = d / (stride(ST) / 100) - .34 * 1.01 / (stride(ST) / 100) + 1.05; w = walk(ph, ST, 6, 12, 57); y = 3.10 - d; YAW = -64
    H = A3(w['hip']) + [0, 2.2 * wave(t, .9) + 2.2 * sh, -6 * hv]; fe = [(a + 1.2 * sh, b * (1 + .15 * hv) + 1.5 * sh * (1 - 2 * i), c, e) for i, (a, b, c, e) in enumerate(w['feet'])]; T = Tr(*H) @ Ry(40)
    def man(F):
        hs = [tuple(ap(T, (22, 13 * s, 27))) for s in (1, -1)]
        o = person(F, 'hauler', hip=tuple(H), lean=40, twist=0, feet=fe, hands=hs, palm=((-.5, -.6, -.3), (-.5, .6, -.3)), grip=(.95, .95), head=(-6 + 4 * wave(t, .6), 2 + 9 * hv, 5 * wave(t, .8) + 2 * sh), smile=-.9 - .1 * sh, brow=1, lid=.30 - .22 * hv + .5 * snap(t, .55, .1) * (1 - snap(t, .8, .1)), gaze=(0, .55 * hv), st=.24, foot_yaw=(14 + 5 * sh, -14 + 5 * sh))
        for i in range(7): u = (t * 1.5 + .37 * i) % 1; s = 1 if i % 2 else -1; F.blob(ap(o['head'], (4, s * (7 + 5 * u), 7 + 5 * u - 13 * u * u)), (.9, .9, 1.4), '#bfe6ff', 1, 0, mat='wet')
        return o
    put('man', man, 0, y, 0, YAW)
    sw = 2.0 * wave(t, .9) + 1.5 * sh + 2 * hv; Z = H[2] + 47
    def pile(F):
        about(F, (-12, 0, Z), 0, -2 + 1.5 * wave(t, .7, .2) - 2 * hv, sw)
        k = .78; _M = F.M
        F.M = _M @ Tr(-24, 0, Z) @ Sc(k); couch(F, 150, '#c8322a'); F.M = _M; b = Z + 46 * k
        fridge(F, Tr(-26, -24, b) @ Rz(-6) @ Sc(.80)); washer(F, Tr(-20, 29, b) @ Rz(5) @ Sc(.80)); laundry(F, Tr(-14, 29, b + 47) @ Rz(20) @ Sc(.92))
        F.tube([(-50, 58, Z + 20), (-52, 64, Z + 112)], 1.3, GOLD, 7, lump=0); F.tube([(-52, 64, Z + 104), (-52, 64, Z + 130)], (17, 10), '#ff9cc4', 12, lump=.02)
        F.M = _M @ Tr(-24, -76, Z + 34) @ Rx(12); plant(F, .62); F.M = _M
        for s in (1, -1): F.tube([(-10, 15 * s, Z - 2), ap(T, (4, 14.5 * s, 47)), ap(T, (15, 13.5 * s, 38)), ap(T, (22, 13 * s, 27)), ap(T, (22, 12 * s, 16))], (2.1, 2.3, 2.1, 1.9, 1.7), '#e8d8a8', 7, lump=.03)
        bx(F, (-58, -4, b + 52), (16, 112, 128), '#8a6ae0', None, Rx(-5), seed=6); [bx(F, (-49.6, -4 + 24 * i, b + 52), (1.2, 8, 127), '#d8ccff', None, Rx(-5), seed=7) for i in (-2, -1, 0, 1, 2)]
        F.M = _M @ Tr(-10, -68, Z + 2) @ Rx(sw * 1.5); suitcase(F, Rz(80) @ Sc(.7)); F.M = _M @ Tr(-14, 66, Z - 2) @ Rx(sw * 1.8); F.tube([(0, 0, 4), (0, 0, -7)], .8, '#e8d8a8', 5); ball(F, (0, 0, -23), 16, '#ff4f9a', 30); F.M = _M
        F.M = _M @ Tr(-20, 26, b + 82) @ Rz(-12) @ Rx(8); tv(F, np.eye(4), 'teen', '#ff7a3c', .4, open=.5, brow=1, head=(10, 8, -8)); F.M = _M
        F.M = _M @ Tr(-26, -24, b + 96) @ Rz(10) @ Rx(-.7 * sw); cat(F, dogpose('cat', 'sit'), head=(14 * wave(t, .5) - 20 * hv, 10 * hv, 0), wag=wave(t, 1.1), lid=.45 - .4 * hv, st=.3); F.M = _M
    put('pile', pile, 0, y, 0, YAW)
if __name__ == '__main__': import world as W; W.run(24, draw, cam, place='street')
