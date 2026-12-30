"""13: Dude said "Please, I wanna fly" (T0 18.08, 2.25 s). Dude in pink underpants with a red cape on the ridge of a tile roof, arms spread, flaps harder and harder, his MOUTH talks; on 'fly' (1.66) he hops, hangs for a blink, lands on the same spot"""
from kit_r2 import *
T0 = 18.08; SK = clay.WHO['flyer']['skin']; claybody.WEAR['flyer'] = dict(top=SK, st=SK, pant=SK, shoe=SK, fat=0)
def briefs(F, B):
    """pink underpants with yellow dots, on bare legs"""
    F.blob((0, 0, -2.5), (14.4, 18.6, 11.5), '#ff3f8e', 3, .02, B, seed=5); F.tube([(0, 0, -7), (.1, 0, -2), (.4, 0, 9)], (14.2, 15.4, 15.4), '#ff3f8e', 16, 1.30, B, lump=.01, ends=False); F.tube([(.4, 0, 8), (.5, 0, 11.5)], 15.9, '#ffd24a', 16, 1.30, B, lump=.01, ends=False)
    [F.blob((15.4 - .035 * y * y, y, z), (1.2, 2.0, 2.0), '#ffffff', 2, .02, B) for y, z in ((-8, 4), (0, 5.5), (8, 3), (-4, -2), (4.5, -3))]
def roof(F):
    """tile roof, ridge along y (across the picture) at z 0, falls towards us (+x) and away"""
    for s in (1, -1): F.add([(0, -420, -9), (0, 420, -9), (260 * s, 420, -165), (260 * s, -420, -165)], [(0, 1, 2), (0, 2, 3)] if s < 0 else [(0, 2, 1), (0, 3, 2)], '#8a3a24')
    for i in range(35):
        y = (i - 17) * 24
        for j in range(7): x0 = 5 + j * 34; F.tube([(x0, y, -7 - x0 * .6), (x0 + 39, y + .6 * math.sin(i * 3 + j), -7 - (x0 + 39) * .6 + 3.5)], (9.8, 10.8), mix('#b04424', '#8a3018', ((i * 5 + j * 3) % 7) / 6), 14, .9, seed=i * 7 + j, lump=.01)
    [F.tube([(0, (i - 11) * 36 - 20, -4), (0, (i - 11) * 36 + 19, -2.5)], (11, 12.4), mix('#b04424', '#983a1e', (i % 3) / 2), 16, .8, seed=i, lump=.01) for i in range(23)]
def cam(t): aim((-.34 + .10 * t, -.30, 1.02), (.0, 2.4, 2.05 + .02 * t), 67 + 4 * t, None)
def draw(t):
    put('roof', roof, 0, 2.4, 1.22, -90); m = talk(T0 + t)['open'] if .60 < t < 2.1 else 0
    put('chim', lambda F: (bx(F, (0, 0, 20), (44, 52, 130), '#8a3a24', seed=1), bx(F, (0, 0, 88), (54, 62, 9), '#e8dcc8', seed=2), F.tube([(0, 0, 90), (0, 0, 116)], (13, 12), '#c8643a', 12, lump=.02, ends=False)), 1.0, 3.5, 1.02, -90)
    amp = .35 + .65 * snap(t, 1.30, .3); ph = 2 * math.pi * (1.5 * t + .55 * max(0, t - .6) ** 2); fl = math.sin(ph) * amp; cr = snap(t, 1.48, .12) * (1 - snap(t, 1.62, .06)); u = clamp((t - 1.64) / .40); hop = 30 * math.sin(math.pi * u); ld = math.exp(-6 * (t - 2.04)) * snap(t, 2.0, .05) if t > 2 else 0; air = math.sin(math.pi * u) ** .5 if 0 < u < 1 else 0
    def g(F):
        hz = 62.5 - 13 * cr - 9 * ld + .8 * math.sin(2 * ph) + hop; bk = -3 + 5 * cr - 5 * air
        o = person(F, 'flyer', hip=(0, 0, hz), lean=bk, twist=3 * wave(t, .5), feet=((1 - 8 * air, 8, hop, 20 * air), (4 - 14 * air, -8, hop, 30 * air)), hands=((2, 63 - 12 * abs(fl), hz + 40 + 36 * fl), (2, -63 + 12 * abs(fl), hz + 40 + 36 * fl)), palm=((0, 0, -1), (0, 0, -1)), grip=(.05, .05),
                   head=(-6 + 8 * wave(t, .35), 9 - 14 * snap(t, .66, .15) + 12 * snap(t, 1.34, .15) - 16 * air, 5 * wave(t, .6)), open=m, brow=1, smile=.15 + .85 * snap(t, 1.6, .1) - .4 * ld, lid=.06 + .9 * max(blink(t, .5), snap(t, 1.46, .06) * (1 - snap(t, 1.60, .06))), gaze=(0, .3 * snap(t, .66, .1) * (1 - snap(t, 1.34, .1))), st=.24)
        briefs(F, o["torso"])
        cape(F, o['torso'], t); F.tube([ap(o['torso'], p) for p in ((6, 10, 47), (11.5, 0, 44), (6, -10, 47))], 1.8, '#ffd24a', 7, lump=.03); return o
    put('dude', g, 0, 2.4, 1.24, -86)
    if 2.0 < t: 
        def crumbs_(F): q = np.random.RandomState(4); [F.blob((20 + 60 * (t - 2.02) * q.uniform(.5, 1.6), q.uniform(-26, 26), 4 + 40 * (t - 2.02) * q.uniform(0, 1) - 300 * (t - 2.02) ** 2), (q.uniform(1, 3),) * 3, '#d8603a', 1, .1, seed=i) for i in range(9)]
        put('cr', crumbs_, 0, 2.4, 1.24, -86)
if __name__ == '__main__': import world as W; W.run(13, draw, cam, place='street')
