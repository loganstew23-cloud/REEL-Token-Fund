"""helpers of shots 02-05 (the chase)"""
from world import *
from clay import rotp, DH
def ramp(t, *k):
    """smooth curve through (time, value) pairs"""
    if t <= k[0][0]: return k[0][1]
    for (a, u), (b, v) in zip(k, k[1:]):
        if t < b: return u + (v - u) * ease((t - a) / (b - a))
    return k[-1][1]
def lin(t, *k): return float(np.interp(t, [a for a, _ in k], [b for _, b in k]))
def wind_tongue(F, HM, open, t, side=-1, back=1.0, f=3.2, n=12, L_=15.0, slap=None):
    """long wet tongue. back 0 = hangs over the front lip, 1 = a ribbon in the wind: out at the side of the mouth, back past the cheek, tip free and waving. slap = time it hits the cheek (2-3 frames)"""
    J = 27 * open; ro = lambda p: rotp(np.array(p, np.float32), DH, -J).astype(float); s = side; hit = max(0, 1 - abs(t - slap) / .07) if slap is not None else 0
    A = [*ro([[2.5, 0, -4.0], [5.6, s * .2, -3.8], [8.3, s * .4, -3.8]])]; B = [*ro([[2.5, 0, -4.0], [5.4, s * 1.0, -3.6], [6.6, s * 2.9, -3.5]])]; l = L_ / n; pa, pb = A[-1].copy(), B[-1].copy()
    for i in range(n):
        u = (i + 1) / n; w = math.sin(2 * math.pi * (f * t - .95 * u)); pa = pa + l * .62 * unit([1.3 * (1 - u) ** 2 - .15, s * .5 * w * u, -.9 * min(1, 3 * u)]); A.append(pa)
        pb = pb + l * unit([-.85 * min(1, .15 + 2.6 * u), s * (.80 + .25 * w * u - .75 * hit * u), .05 + .42 * u + .80 * u * w]); B.append(pb)
    P = [p * (1 - back) + q * back for p, q in zip(A, B)]; r = [1.1, 1.3, 1.45] + [1.55 * (1 - ((i + 1) / n) ** 5) ** .5 + .12 for i in range(n)]
    v = (1 - back) * A3((.5, 0, .85)) + back * A3((.75, s * .65, 0)); F.tube(P, r, '#e8677c', 12, sq=.32, M=HM, mat='wet', lump=.01, side=v)
def rundog(x, y, yaw, ph, t, st=.33, k=1.0, z=0, wind=None, head=(0, 0, 0), mode='run', wag=None, p=None, **face):
    """the running fluffy: ph = distance / (dstride / 100). wind = dict for wind_tongue"""
    f_ = dict(open=.75 + .2 * wave(ph, 1), sway=2.5 * wave(ph, 1, .2), ear=.35 + .4 * wave(ph, 1, .1)) | face
    def f(F):
        if wind is not None: f_['tongue'] = 0
        o = dog(F, 'fluffy', p or dogpose('fluffy', mode, ph, k), wag=wave(t, 2.4) if wag is None else wag, head=head, st=st, **f_)
        if wind is not None: wind_tongue(F, o['head'], f_['open'], t, **wind)
        return o
    return put('fluffy', f, x, y, z, yaw)
RUN = dstride('fluffy', True) / 100
PST = .46                                                                  # metres the pigeon travels per ph
def prun(ph, A=16.0, up=13):
    """keywords of the running pigeon (s = .5): ph = distance / PST, has a hop between the steps"""
    fe = []; du = 2 * A * .5 / 100 / PST
    for i, q in enumerate((1, -1)):
        f = (ph + .5 * i) % 1
        if f < du: fe.append((2 + A * (1 - 2 * f / du), 5 * q, 0))
        else: u = (f - du) / (1 - du); fe.append((2 + A * (-1 + 2 * ease(u)), 5 * q, up * math.sin(math.pi * u)))
    return dict(feet=fe, z=1.5 + 2.2 * math.sin(4 * math.pi * ph), hx=(3 * math.sin(4 * math.pi * ph + 1), 0), roll=5 * math.sin(2 * math.pi * ph))
# the park of shot 01, same places
def far_bull(t, x=-1.62, y=5.9, yaw=-50): put('bull', lambda F: dog(F, 'bulldog', dogpose('bulldog', 'sit'), wag=wave(t, 2), open=.35 + .1 * wave(t, 2.6), head=(20 * wave(t, .3), 0, 0), collar='#2f6fe0', st=.42), x, y, 0, yaw)
def far_lady(t, x=1.0, y=9.0, yaw=215): put('lady', lambda F: (person(F, 'lady', twist=10 * wave(t, .5), hands=((34, 26, 138 + 8 * wave(t, .5)), None), palm=((0, 0, 1), None), grip=(.5, .4), head=(0, 4, 0), smile=.6, st=.45), ball(F, (36, 26, 146 + 8 * wave(t, .5)))), x, y, 0, yaw)
def far_spotty(t, x=.12, y=8.3, yaw=20): put('spotty', lambda F: dog(F, 'spotty', dogpose('spotty', 'bow'), wag=wave(t, 3), open=.5, head=(0, -14, 0), st=.45), x, y, 0, yaw)
def far_shiba(t, x=2.45, y=9.6, yaw=180): put('shiba', lambda F: dog(F, 'shiba', dogpose('shiba', 'sit'), wag=wave(t, 1.5), head=(-30 + 25 * wave(t, .3), -6, 0), st=.45), x, y, 0, yaw)
def far_poop(t, x=3.35, y=9.8, yaw=185): put('poopman', lambda F: (person(F, 'poopman', lean=16 + 3 * wave(t, .4), hands=((26, 20, 92), None), palm=((0, 0, -1), None), head=(0, 14, 0), smile=.7, st=.45), bag(F, (28, 20, 86), 0)), x, y, 0, yaw)
def jogger(t, x, y, yaw, v=2.0):
    ph = t * v / (stride(34) / 100); p = pose(w := walk(ph, 34, 16, 8, 62)); a = math.radians(yaw)
    put('jogger', lambda F: person(F, 'jogger', **(p | dict(lean=12)), hands=tuple((14 + 16 * w['_sw'] * (-s), 22 * s, 88 + 8 * w['_sw'] * (-s)) for s in (1, -1)), palm=((0, -1, 0), (0, 1, 0)), grip=(.9, .9), st=.45), x + t * v * math.cos(a), y + t * v * math.sin(a), 0, yaw)
