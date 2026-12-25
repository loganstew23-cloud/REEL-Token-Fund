"""Beats 14-22: the king gets up off the throne, struts down the steps, bounce -> running man at double speed."""
from show import *
# ---- 14-18: hips and feet in WORLD space, pose root = 0
FL = [(14, 3.28, .9), (16, 2.86, .6), (17, 1.76, 0), (18, .52, 0)]        # left foot: (beat it lands, y, z)
FR = [(14, 3.28, .9), (16.5, 2.41, .3), (17.5, 1.12, 0), (18.5, .0, 0)]
LAND = (16, 16.5, 17, 17.5, 18)
SW = .47                                                                 # a swing lasts this long and lands ON the beat
def ease(t, k=2.): return t ** k / (t ** k + (1 - t) ** k)
def herm(b, K):
    """Smooth monotone curve through [(beat, value)]."""
    x = np.array([k[0] for k in K], float); y = np.array([k[1] for k in K], float); d = np.diff(y) / np.diff(x); m = np.zeros(len(x))
    for i in range(1, len(x) - 1): m[i] = 0 if d[i-1] * d[i] <= 0 else 2 * d[i-1] * d[i] / (d[i-1] + d[i])
    i = int(np.clip(np.searchsorted(x, b, 'right') - 1, 0, len(x) - 2)); h = x[i+1] - x[i]; t = min(1, max(0, (b - x[i]) / h))
    return (2*t**3 - 3*t**2 + 1) * y[i] + (t**3 - 2*t**2 + t) * h * m[i] + (3*t**2 - 2*t**3) * y[i+1] + (t**3 - t**2) * h * m[i+1]
def tilt(x, y, z, yaw, pit):
    """Shoe turned about its toe (pit > 0) or heel (pit < 0) while that point stays on the ground."""
    py = -.30 if pit > 0 else .17; q = V(0, py, 0); o = V(x, y, z) + rot(yaw) @ q - rot(yaw, pit) @ q; o[2] -= math.sin(math.radians(abs(pit))) * .2 * 1.25; return (*o, yaw, pit)
def foot(b, K, sd):
    x = lambda i: sd * (.3 if i == 0 else .17); yw = lambda i: sd * (17 if i == 0 else 13); i = max(k for k, q in enumerate(K) if b >= q[0]); _, y0, z0 = K[i]
    if i + 1 == len(K): return tilt(x(i), y0, z0, yw(i), 0)
    b1, y1, z1 = K[i + 1]; s0 = b1 - SW
    if b < s0:
        roll = 34 * smooth((b - s0 + .17) / .17); strike = -16 * max(0, 1 - (b - K[i][0]) / .09) if i else 0; return tilt(x(i), y0, z0, yw(i), roll if roll > 0 else strike)
    t = (b - s0) / SW; dn = z0 > z1; e = ease(min(1, t / (.76 if z1 > 0 else 1)), 1.7); pit = np.interp(t, (0, .3, .72, 1), (34, 30, -14, -16)); y = y0 + (y1 - y0) * e; z = z0 + (z1 - z0) * ((max(0, t - .42) / .58) ** 1.5 if dn else t) + (.13 if dn else .19) * math.sin(math.pi * t ** .85) ** .8
    return tilt(x(i) + (x(i+1) - x(i)) * e, y, z, yw(i) + (yw(i+1) - yw(i)) * e, pit)
HY = [(14, 3.72), (14.45, 3.60), (15, 3.31), (15.5, 3.30), (16, 2.97), (16.5, 2.50), (17, 1.90), (17.5, 1.28), (18, .68), (18.5, .1)]
HZ = [(14, .75), (14.4, .73), (14.95, 1.17), (15.55, 1.15)]                # height over the top step while he gets up
def hipz(b):
    if b < 15.55: return .9 + herm(b, HZ)
    lv = [(15.55, .9), (16, .6), (16.5, .3), (17, 0), (17.5, 0), (18, 0), (18.5, 0)]; i = max(k for k, q in enumerate(lv) if b >= q[0]); a, c = lv[i], lv[i+1]; t = (b - a[0]) / (c[0] - a[0]); f = 0 if i == 0 else b - a[0]
    return a[1] + (c[1] - a[1]) * ease(t, 1.5) + 1.13 + .04 * math.sin(math.pi * t) - (.07 * math.sin(math.pi * min(1, f / .3)) if i else 0)
def to_chest(p, w):
    """World point -> chest space of a pose with root 0, spin 0."""
    hip = V(0, 0, 1.17) + p['hip']; Rh = rot(p['hyaw'], 0, p['hroll']); Rc = rot(p['hyaw'] + p['cyaw'], p['lean'], p['side']); mid = hip + (Rh @ V(0, 0, 1) * .5 + Rc @ V(0, 0, 1) * .5) * .41; return Rc.T @ (np.asarray(w, float) - mid - Rc @ V(0, 0, .41))
ARM = V(.70, 3.72, 2.10)
A0 = dict(lean=6., side=0., cyaw=0., hroll=0., hx=0., hd=V(0, 2, 0))
def K_(**k): d = dict(A0); d.update({a: (np.asarray(v, float) if not np.isscalar(v) else float(v)) for a, v in k.items()}); return d
OUT = dict(hl=(.86, -.16, .10), hr=(-.86, -.16, .10), el=(.5, .5, -1), er=(-.5, .5, -1), cl=.2, cr=.2)
def strut(s, k=1.):
    """Left foot forward (s 1) or right (s -1): other fist forward, chest wound up, shoulder dropped."""
    f, bk = (.42, -.60, -.16), (.66, .24, -.46); L, R = (bk, f) if s > 0 else (f, bk); m = lambda v: (-v[0], v[1], v[2]); return K_(lean=-1, side=-9 * s * k, cyaw=22 * s * k, hroll=7 * s * k, hx=.075 * s, hd=(-13 * s, 0, 6 * s), hl=L, hr=m(R), el=(.8, .6, -.5), er=(-.8, .6, -.5), cl=.8, cr=.8)
SIT = K_(**{**OUT, 'cl': .9, 'cr': .9}); PUSH = K_(**{**OUT, 'cl': 1., 'cr': 1.}, lean=30, hd=(0, 10, 0)); STAND = K_(**OUT, lean=-10, hd=(0, 1, 0)); POP = K_(lean=-6, side=7, cyaw=-14, hroll=-6, hx=-.07, hd=(14, 2, -5), hl=(.27, -.42, -.30), hr=(-.27, -.42, -.30), el=(1, .2, -.3), er=(-1, .2, -.3), cl=.9, cr=.9)
KEYS = [(14, SIT), (14.5, PUSH), (15, STAND), (15.5, POP), (16, strut(1, 1.15)), (16.5, strut(-1)), (17, strut(1, 1.2)), (17.5, strut(-1)), (18, strut(1)), (18.5, strut(-1))]
def rise(b):
    b = max(b, 14.)
    i = max(k for k, q in enumerate(KEYS[:-1]) if b >= q[0]); (a, p0), (c, p1) = KEYS[i], KEYS[i + 1]; t = min(1, max(0, (b - a - .06) / (c - a - .06))); q = mix(p0, p1, ease(t, 1.9)); n = pul(b)
    p = P(hip=(q['hx'], herm(b, HY), hipz(b) - 1.17), hroll=q['hroll'], hyaw=-q['cyaw'] * .35, lean=q['lean'] + 3 * n, side=q['side'], cyaw=q['cyaw'] * 1.35, head=q['hd'] + V(0, 13 * n, 0), hl=q['hl'], hr=q['hr'], el=q['el'], er=q['er'], cl=q['cl'], cr=q['cr'], fl=foot(b, FL, 1), fr=foot(b, FR, -1))
    g = 1 - smooth((b - 14.55) / .3)                                       # hands stay on the arm rests until the arms are long
    if g > 0:
        for h, sd in (('hl', 1), ('hr', -1)): p[h] = p[h] * (1 - g) + to_chest(p, ARM * V(sd, 1, 1)) * g
        p['el'] = p['el'] * (1 - g) + V(.7, 1, .2) * g; p['er'] = p['er'] * (1 - g) + V(-.7, 1, .2) * g
    return p
# ---- running man, v = double-speed beat: a foot stamps in front on every whole v, the other knee shoots up between
def run(v):
    def ft(ph):
        ph %= 2
        if ph < 1: e = ease(ph, 1.4); return -.30 + .56 * e, 0., 20 * smooth((ph - .7) / .3)
        u = ph - 1; return .26 - .56 * ease(u, 1.25) - .10 * math.sin(math.pi * u), .56 * math.sin(math.pi * u ** .9) ** .75, 20 * (1 - u) + 24 * math.sin(math.pi * u) - 0 * u
    n = pul(v, 4); a = snapc(v, .7); k = math.sin(math.pi * (v % 1)); acc = pul(v / 2)
    f = lambda y, z, p, sd: (sd * .19, y, z, sd * 8, p); hd = lambda q, sd: (sd * (.47 - .02 * q), -.32 - .26 * q, -.26 + .22 * q)
    return P(hip=(.03 * a, .02, -.15 - .05 * n - .04 * acc + .11 * k), lean=11 + 5 * acc, side=-5 * a, cyaw=20 * a, hyaw=-9 * a, hroll=4 * a, head=(-9 * a, 1 + 13 * acc, 4 * a), hl=hd(-a, 1), hr=hd(a, -1), cl=1, cr=1, fl=f(*ft(v), 1), fr=f(*ft(v + 1), -1))
def up(S, b, u):
    S.moose(rise(b), (0, 0, 0), jaw=.9 * (1 - smooth((b - 14) / .85)) + .5 * math.exp(-((b - 15.05) / .22) ** 2)); y = herm(b, HY)
    S.fish(0, f_rock(b), (-1.7, 1.3), 18)
    if 'q3a' not in S.lay: S.lay['q3a'] = floor_spots(16, 5, (-3.6, 3.6), (-2.4, 1.8), [(max(0, .55 - .35 * y_), y_, 1.3) for y_ in (2, 1, 0, -1, -2, -3)] + [(0, y_, 1.1) for y_ in (1, 0, -1)] + [(-1.7, 1.3, .8), (1.9, 1.2, 1.)], .95) + [(-1.36, 3.42, .9, 10, .62), (1.40, 3.40, .9, 170, .62), (-1.35, 2.43, .3, 175, .7), (1.45, 2.44, .3, 5, .7)]
    S.floppers('q3a')
    S.spot((0, y, 1.8)); S.punch = 1.25 if 14.9 < b < 15.5 else 1.
    cy = herm(b, [(14, 3.5), (15, 3.3), (16, 3.0), (17, 2.1), (18, .9)]); z = herm(b, [(14, 2.25), (15, 2.45), (16, 2.2), (17, 1.75), (18, 1.6)]); return (2.1 - .2 * u, cy - 4.75, 1.65 - .13 * u), (-.06, cy, z), 36
def runner(S, b, u):
    S.moose(chainm(b, [(18, m_bounce), (19.5, lambda b: run(2 * b))]), (0, .2, 0), 4 - 18 * smooth((b - 19.1) / .4) + 38 * ease(min(1, max(0, (b - 20.55) / .45)), 1.6)); S.fish(0, f_rock(b), (-2.0, 1.45), 24); S.fish(1, f_rock(b), (.5, 1.6), 24)
    S.floppers('q3b', 18, 8, keep=[(0, .2, 1.35), (-1.45, .75, .8), (-2., 1.5, .7), (.5, 1.6, .7), (1.4, -2, 1.3), (.8, -1, 1.)], y=(-2.6, 1.8))
    S.spot((0, .1, 1.8)); return (2.7 - .28 * u, -4.0 - .1 * u, 1.05), (0, .0, 1.62), 38, -3
SHOTS = [(14, 18, up), (18, 22, runner)]
