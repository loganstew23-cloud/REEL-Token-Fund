"""helpers of shots 06-10: flying pigeon, butterfly, small crowd pieces (all functions of time)"""
import world as W; from world import *
def flap(t, f=3.1, up=62, dn=-28): a = (up + dn) / 2 + (up - dn) / 2 * wave(t, f); return (a, a)
def hover(t, f=3.1): return .022 * wave(t, f, -.22)                       # body sinks on the up stroke, rises on the down stroke
def butterfly(t, x, y, z, yaw=0, k=1.0, col='#ff8a1e'):
    a = 40 + 32 * wave(t, 4.3)
    def g(F):
        F.tube([(-3.2, 0, 0), (0, 0, .3), (3.4, 0, .2)], (.5, .8, .6), '#2a2024', 6)
        for s in (1, -1):
            F.tube([(3.2, .3 * s, .4), (5.6, 1.4 * s, 2.2)], .16, '#2a2024', 5)
            for (cx, cy, rx, ry, c) in ((1.7, 4.3, 3.4, 4.2, col), (-2.0, 3.3, 2.6, 3.2, mix(col, '#ffe14a', .5))): M = Rx(a * s) @ Tr(cx, cy * s, 0); F.blob((0, 0, 0), (rx, ry, .28), '#2a2024', 2, .02, M); F.blob((0, -.3 * s, 0), (rx * .78, ry * .78, .42), c, 2, .02, M)
    put('butterfly', g, x, y, z, yaw, .01 * k, -14, 34)
def bull(t, x, y, yaw, st=.42): put('bull', lambda F: dog(F, 'bulldog', dogpose('bulldog', 'sit'), wag=wave(t, 2), open=.35 + .1 * wave(t, 2.6), head=(20 * wave(t, .3), 0, 0), lid=.9 * blink(t % 2.3, 1.1), collar='#2f6fe0', st=st), x, y, 0, yaw)
def lady(t, x, y, yaw=215, st=.45): put('lady', lambda F: (person(F, 'lady', twist=10 * wave(t, .5), hands=((34, 26, 138 + 8 * wave(t, .5)), None), palm=((0, 0, 1), None), grip=(.5, .4), head=(0, 4, 0), smile=.6, st=st), ball(F, (36, 26, 146 + 8 * wave(t, .5)))), x, y, 0, yaw)
def spotty(t, x, y, yaw=20, st=.45): put('spotty', lambda F: dog(F, 'spotty', dogpose('spotty', 'bow'), wag=wave(t, 3), open=.5, head=(8 * wave(t, .7), -14, 0), st=st), x, y, 0, yaw)
def trot(t, breed, x, y, yaw, v=.8, mode='walk', name=None, st=.42, k=1.0, **kw):
    ph = t * v / (dstride(breed, mode == 'run', k) / 100); q = math.radians(yaw); put(name or breed, lambda F: dog(F, breed, dogpose(breed, mode, ph, k), wag=wave(t, 2.6), st=st, **kw), x + t * v * math.cos(q), y + t * v * math.sin(q), 0, yaw)
def stroll(t, who, x, y, yaw, v=.9, st=.45, step=25, **kw):
    p = walk(t * v / (stride(step) / 100) + .2, step); q = math.radians(yaw); h = (swing(p, 0), swing(p, 1)); put(who, lambda F: person(F, who, **pose(p), hands=h, st=st, **kw), x + t * v * math.cos(q), y + t * v * math.sin(q), 0, yaw)
