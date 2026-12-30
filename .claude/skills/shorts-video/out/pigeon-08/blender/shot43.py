"""43: Then he picked his bag back up, and (T0 67.33) God slips into his robe, hat flies off, bag up on 'bag back up', pats the hero, takes his halo back, turns and walks into the picture of 01. Runs shot 01 at u = t - LEN: the last frame IS 01 at t = 0"""
from kit_r6 import *; import shot01 as S
T0 = 67.33; LEN = 61 / 24; K = .0115                                       # time of the last frame
P0 = A3((-.60, 2.96, 0)); BAG = (.20, 2.50, DTOP + .475)
def end_(u):
    """God of shot 01 at u <= 0: position and pose"""
    w = walk(.15 + u * .8 / (stride(24) / 100), 24); return A3((-.52 - .05 * u, 3.9 + .55 * u, 0)), pose(w) | dict(twist=0, hands=((12, 50, 74), (6, -36, 134 + 5 * wave(u, 2.2))), palm=((0, -1, 0), (-1, -.2, 0)), grip=(.9, .05), head=(-84, -2, 0), smile=.9, lid=.1, brow=0)
def draw(t):
    u = t - LEN; S.office(min(0, u)); e = ease((t - 1.62) / .86)
    # ---- hero: at the back of the desk, hops to his place of 01
    hop = ease((t - 1.92) / .30); pat = max(0, math.sin(math.pi * clamp((t - 1.04) / .22))) + max(0, math.sin(math.pi * clamp((t - 1.28) / .22))); m = talk(T0 + t)['open'] * (1 - ease((t - 2.2) / .2)); hp = A3((.0, 2.27, DTOP)) * (1 - hop) + A3(S.HERO) * hop
    a = S.bird(0, 0); toss = math.sin(math.pi * clamp((t - 1.46) / .22)); b = 1 - ease((t - 1.95) / .35); f = math.sin(math.pi * hop)
    hk = dict(a, pitch=-3 + 5 * pat - 8 * toss, z=-7 * pat + 14 * f, wings=(-20 + 40 * f,) * 2 if .02 < f else None, open=m, puff=1 + .06 * pat, hx=(0, -5 * pat),
              head=(4 + b * (-38 * snap(t, .06) + 38 * snap(t, .50) + 30 * snap(t, .70) - 52 * snap(t, 1.0) + 22 * snap(t, 1.62)), 2 + b * (11 * pat - 16 * toss - 8 * snap(t, 1.0) * (1 - snap(t, 1.6))), 10 * b * snap(t, .5) * (1 - snap(t, 1.0))), lid=.36 + .5 * clamp(pat) + .9 * blink(t, .56, 1.86))
    ho = put('hero', lambda F: hero(F, .5, **hk), *hp, -86)
    # ---- God
    E, pe = end_(min(0, u)); pos = P0 * (1 - e) + E * e; pos[0] += .10 * ease((t - .4) / .3) * (1 - e); yaw = lerp1(-60, 100, e); T = lambda p: tofig(p, pos, yaw, K)
    lap = lambda s: (25, 10 * s, 88 + 4 * wave(t, 2.4)); g = ease((t - .42) / .27); up_ = ease((t - .74) / .52); r = lerp1(.30, 1, ease(t / .50)); h0 = A3(lap(1)) * (1 - g) + A3(T(BAG)) * g; h0 = h0 + (A3((20, 44, 128)) - h0) * up_
    pt = ease((t - .84) / .20) * (1 - ease((t - 1.50) / .22)); hd = toworld(ho['head'][:3, 3], hp, -86, .01); h1 = A3(lap(-1)) * (1 - pt) + A3(T((hd[0] - .01, hd[1] + .04, hd[2] + .15 - .06 * pat))) * pt
    p0 = dict(hip=(0, 0, 63 - 1.5 * math.sin(math.pi * clamp((t - .5) / .3))), lean=4 + 9 * g * (1 - .5 * up_) + 13 * pt, twist=-6 * pt + 8 * g * (1 - up_), feet=((0, 9, 0, 0), (0, -9, 0, 0)), hands=(tuple(h0), tuple(h1)), palm=((0, -.3, -1) if g > .5 else (-1, -.6, 0), (0, 0, -1) if pt > .5 else (-1, .6, 0)), grip=(.85, .8 - .65 * pt),
              head=(-8 + 14 * g * (1 - up_) - 4 * pt, 6 + 6 * pt, 5 * wave(t, .8)), smile=1, brow=.7, lid=.1 + .85 * blink(t, .40, 1.5))
    q = p0 if e <= 0 else mixd(p0, pe, e); got = t >= .70
    def gd(F):
        o = holiday(F, burn=1 - 1.1 * e, hat=0, glasses_=0, robe=r, **(dict(st=.34) | q)); got and suitcase(F, Tr(*o['hold'][0]) @ Rz(75 * (1 - e))); t >= 1.84 and godhalo(F, o['head']); return o
    o = put('god', gd, *pos, yaw, k=K)
    if not got: put('bag', lambda F: suitcase(F, Rz(75)), *BAG, yaw, k=K)
    # ---- the halo goes home: hero's crest -> God's head
    v = clamp((t - 1.54) / .30)
    if v <= 0: put('halo', lambda F: halo(F, ho['head'], 60 * t, 14, -8), *hp, -86)
    elif v < 1:
        A = toworld(ap(ho['head'], (-.15, 0, 1.6)), hp, -86, .01); B = toworld(ap(o['head'], (-2, 0, 21)), pos, yaw, K); c = A * (1 - v) + B * v + [0, 0, .20 * math.sin(math.pi * v)]; put('halo', lambda F: ring(F, (0, 0, 0), lerp1(15, 25.8, v), lerp1(1.55, 2.9, v), '#ffd24a', 'z', n=26), *c, 0, tilt=360 * ease(v) - 8, roll=10 * (1 - v))
    # ---- straw hat flies off, last cow drifts out of the sky
    if t < .75: H = toworld(ap(o['head'], (-1, 0, 9)), pos, yaw, K); x = max(0, t - .06); put('hat', lambda F: strawhat(F, Sc(1.95) @ Tr(1, 0, -8.6)), H[0] - 1.5 * x, H[1] - .2 * x, H[2] + 2.2 * x - 1.2 * x * x, -60 + 500 * x, k=K, roll=60 * x)
    if t < 1.5: put('cow', lambda F: cow(F, np.eye(4), t, turn=-25, legs=14), -1.9 - .9 * t, 7.6, 2.55 + .1 * t, -120 - 14 * t, tilt=8 * wave(t, .3))
def cam(t):
    k = 1 - ease((t - 1.25) / (LEN - 1.27)); S.look_cam(0); d = ease(t / 1.6)
    if k > 0: aim((.06 - .10 * k, .50, 1.40 + .06 * k), (.045 - .215 * k, 2.2, 1.215 + .115 * k), 47 + (6 + 4 * d) * k, 1.54 + .5 * k, 9)
if __name__ == '__main__': import world as W; W.run(43, draw, cam)
