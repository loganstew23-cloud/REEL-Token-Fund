"""30: He said, "Six years." (T0 57.25, 1.58 s). Kevin on the boss desk, a little cake with six candles on his wing, party hat, nobody came. KEVIN's beak speaks 'Six years' (.77); on 'years' (1.09) one candle dies by itself, his eyes follow the smoke"""
from kit_r5 import *
T0 = 57.25; KX, KY = 0, 1.90
def cam(t): k = t / 1.58; aim((.12 - .03 * k, .55 + .06 * k, 1.25), (.066, KY - .08, 1.115), 99 + 5 * k, 1.24, 13)
def cake(F, o, p, t):
    """six years: small pink cake, six candles, the third goes out at 1.12"""
    i0 = len(F.P); _M = F.M; F.M = _M @ Tr(*ap(o['body'], p)) @ Rx(2 * wave(t, .6)) @ Sc(.80); F.tube([(0, 0, 0), (0, 0, .8), (0, 0, 1.4)], (8, 11.5, 11.9), '#ffffff', 20, lump=0, mat='horn', ends=False); F.tube([(0, 0, 1), (0, 0, 5.4)], (8.7, 8.7), '#f7d9a0', 18, lump=.02, ends=False); F.tube([(0, 0, 4.4), (0, 0, 6.2), (0, 0, 7.0)], (9.0, 8.9, 8.2), '#ff8fc0', 18, lump=.02, ends=False)
    for i in range(12): a = i * math.pi / 6; F.blob((8.7 * math.cos(a), 8.7 * math.sin(a), 4.6 - .9 * (i % 3 == 0) - .5 * (i % 2)), (1.1, 1.1, 1.7), '#ff8fc0', 1, .04, seed=i)
    for i in range(6):
        a = i * math.pi / 3 + .35; q = A3((5.6 * math.cos(a), 5.6 * math.sin(a), 7.2)); dead = i == 5 and t > 1.10; F.tube([q, q + [0, 0, 6]], .62, CLOTH[i % 5], 7, lump=0, mat='horn'); F.tube([q + [0, 0, 6], q + [0, 0, 7.2]], .14, '#2a2730', 5, lump=0); w = 1 + .18 * math.sin(t * 17 + i * 5) + .1 * math.sin(t * 29 + i)
        if not dead: e = q + [0, 0, 7.2]; F.tube([e, e + [0, 0, 1.0], e + [.35 * math.sin(t * 7 + i), .3 * math.sin(t * 9 + 2 * i), 3.4 * w]], (.35, .8, .06), '#ffb040', 7, lump=0, mat='glow')
        else: [F.blob(q + [.8 * math.sin(3 * u + i), 1.2 * math.sin(5 * u), 8 + 13 * u], (.5 + 1.1 * u, .5 + 1.1 * u, .6 + 1.2 * u), '#c9ccd6', 1, .05) for u in [(t - 1.10) * 1.6 - .13 * j for j in range(5)] if u > 0]
    F.M = _M; raw(F, i0)
def hat(F, HM):
    i0 = len(F.P); m = HM @ Tr(-.12, .22, .82) @ Rx(-17) @ Ry(-6); F.tube([(0, 0, 0), (0, 0, .5), (0, 0, 1.0), (0, 0, 1.45)], (.46, .31, .16, .03), '#2f8fe0', 14, M=m, lump=0, ends=False); [F.tube([(0, 0, z), (0, 0, z + .13)], (r, r - .035), '#ffe14a', 14, M=m, lump=0, ends=False) for z, r in ((.18, .43), (.58, .31), (.95, .20))]; F.blob((0, 0, 1.48), (.15, .15, .15), '#ff4f9a', 2, .12, m, spike=.3); raw(F, i0)
def draw(t):
    office(t, desk=(0, 2.2), chair=None, lamp=0, pencil=0); m = talk(T0 + t)['open'] * (t > .55); br = wave(t, .6); ye = ease((t - 1.14) / .16)
    def h(F):
        o = kev(F, .5, face=1, st=.045, open=m, puff=1.12 + .02 * br, pitch=2, roll=1.5 * wave(t, .5), lid=.56 + .9 * blink(t, .50) - .05 * ye, gaze=(0, -.2), head=(6 - 9 * snap(t, .22) + 8 * snap(t, .68) - 13 * snap(t, 1.16), 6 - 6 * snap(t, .68) + 8 * snap(t, 1.16) - 4 * m, 5 - 9 * snap(t, .68)), hx=(0, 1.5 * m))
        hat(F, o['head']); p = A3((36, 33, 4 + .7 * br)); cake(F, o, p, t); arm(F, o, 1, p + [6, 1, -9], (20, 25, -21), grip=.3, dirn=(.75, .62, .22), n=5)
    put('kevin', h, KX, KY, TOP, -90, cast=KEVIN)
    put('horn', lambda F: [F.blob((6 * math.cos(i * 2.4) * (3 + i % 5), 7 * math.sin(i * 2.4) * (3 + i % 4), .3), (.9, 1.3, .25), CLOTH[i % 5], 1, .05, seed=i) for i in range(26)], 0, KY - .05, TOP, 0)
if __name__ == '__main__': import world as W; W.run(30, draw, cam, fill=(1.9, -32, 22))
