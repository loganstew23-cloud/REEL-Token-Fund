"""Beats 37-42.5, the finale: one crew, one routine, everybody on the same count, freeze on 42."""
from show import *
def go(b, keys, snap=.34, hop=.16, dip=.07):
    """keys [(beat, pose)]: planted until `snap` before the next key, then hop there faster and faster and LAND on the beat; knees give, then rise."""
    i = max(k for k, q in enumerate(keys) if b >= q[0] - 1e-6 or k == 0); b0, p0 = keys[i]; b1, p1 = keys[min(i + 1, len(keys) - 1)]
    t = min(1, max(0, (b - (b1 - snap)) / snap)) if b1 > b0 else 0; e = t ** 1.6; p = mix(p0, p1, e); arc = (4 * e * (1 - e)) ** .6
    for f, sd in (('fl', 1), ('fr', -1)):
        far = np.linalg.norm((p1['root'] + p1[f][:3] - p0['root'] - p0[f][:3])[:2]); p[f] = p[f] + V(0, 0, hop * arc * min(1, far / .12), 0, 22 * arc * min(1, far / .12))
    g = dip * (math.exp(-max(0, b - b0) * 6) + (max(0, t - .7) / .3) ** 2 * (b1 > b0)); p['hip'] = p['hip'] + V(0, 0, .6 * hop * arc - g); return p
# ---- 37-39: side to side with arm pumps
def side_m(s, up):
    a = P(root=(.30 * s, 0, 0), hip=(.12 * s, 0, -.17 + .09 * (1 - up)), hroll=11 * s, lean=8 - 4 * up, side=-15 * s, cyaw=20 * s * (2 * up - 1), head=(-12 * s, 14 * up - 2, 8 * s), hl=(.78, -.30, .58) if up else (.44, -.50, .02), hr=(-.40, -.46, -.12), el=(1, .3, -.5), er=(-1, .4, -.5), cl=1, cr=1, fl=(.40, 0, 0, 26, 0), fr=(-.40, 0, 0, -26, 0))
    if s < 0: h = mirror(a); a = merge(a, hl=h['hl'], hr=h['hr'], el=h['el'], er=h['er'])
    return a
def side_f(s, up): return P(**X_, root=(.30 * s, 0, 0), hip=(.10 * s, 0, -.12 + .08 * (1 - up)), hroll=11 * s, lean=2 - 6 * up, side=-16 * s, cyaw=20 * s * (2 * up - 1), head=(-14 * s, 10 * up, 8 * s), fl=(.27, 0, 0, 24, 0), fr=(-.27, 0, 0, -24, 0))
SK = lambda f: [(37 + k / 2, f(1 if k // 2 % 2 == 0 else -1, 1 - k % 2)) for k in range(5)]
SM, SF = SK(side_m), SK(side_f)
# ---- 39-41: criss-cross jumps, then flick kicks, two hits a beat
def out_m(): return P(hip=(0, 0, -.26), lean=10, head=(0, 8, 0), hl=(.88, -.22, .12), hr=(-.88, -.22, .12), el=(.3, .5, -1), er=(-.3, .5, -1), cl=0, cr=0, fl=(.48, 0, 0, 32, 0), fr=(-.48, 0, 0, -32, 0))
def crs_m(s): return P(hip=(0, 0, -.10), lean=6, cyaw=16 * s, head=(-12 * s, 2, 0), hl=(.20, -.50, -.26 + .05 * s), hr=(-.20, -.44, -.26 - .05 * s), el=(1, 0, -.4), er=(-1, 0, -.4), cl=1, cr=1, fl=(-.13, -.19 * s, 0, 8, 0), fr=(.13, .19 * s, 0, -8, 0))
def kick_m(s):
    a = P(hip=(-.12, .04, -.16), hroll=-7, lean=-7, side=5, cyaw=-20, head=(16, 10, 0), hl=(.62, -.12, -.36), hr=(-.34, -.54, .20), el=(.6, 1, .1), er=(-1, .1, -.6), cl=1, cr=1, fl=(.32, -.64, .42, 12, -34), fr=(-.16, .04, 0, -16, 0)); return a if s > 0 else mirror(a)
def fishy(p, k=.66): return merge(p, **X_, hip=p['hip'] * V(.6, .6, .62), side=p['side'] * 1.2, lean=p['lean'] * .5, fl=p["fl"] * V(k, k * .8, k * .8, 1, 1), fr=p['fr'] * V(k, k * .8, k * .8, 1, 1))
FT = [(39, out_m()), (39.5, crs_m(1)), (40, kick_m(1)), (40.5, kick_m(-1)), (41, out_m())]; FTF = [(q, fishy(p)) for q, p in FT]
# ---- 41-42.5: coil, jump with a full turn, freeze ON 42
COIL = P(hip=(0, .04, -.44), lean=26, cyaw=-34, side=-6, head=(24, -4, 0), hl=(.10, -.50, -.30), hr=(-.62, -.20, -.44), el=(1, .2, 0), er=(-.8, .8, 0), cl=1, cr=1, fl=(.40, 0, 0, 28, 0), fr=(-.40, 0, 0, -28, 0))
FRZ = merge(m_freeze(.5), hip=(-.06, 0, -.17), hroll=-6, side=9, lean=-9, cyaw=10, head=(-6, -9, -5), hl=(-.22, -.48, -.30), hr=(.22, -.40, -.17), el=(1, -.4, -.35), er=(-1, -.4, -.35), cl=.8, cr=.8, fl=(.52, -.10, 0, 36, 0), fr=(-.44, .04, 0, -30, 0))
def fend(i):
    if i < 2: s = -1 if i == 0 else 1; return P(**X_, hip=(-.05 * s, 0, -.12), hroll=-6 * s, side=17 * s, lean=-10, head=(-22 * s, 4, -10 * s), fl=(.27, -.04, 0, 26, 0), fr=(-.27, -.04, 0, -26, 0))
    return P(**X_, hip=(0, 0, -.10), lean=-8, side=-8, head=(8, 2, -9), fl=(.27, -.04, 0, 30, 0), fr=(-.27, -.04, 0, -30, 0))
def leap(b, p0, coil, end, turn, h, t0=41.42):
    """Lands low on 41, sinks deeper, one turn in the air, hits `end` on 42; then only a nod."""
    if b < t0: t = smooth((b - 41) / .30); return mix(p0, coil, t)
    t = min(1, (b - t0) / (42 - t0)); e = t ** 1.25; p = mix(coil, end, smooth(t)); a = 4 * t * (1 - t); d = max(0, b - 42)
    p['root'] = p['root'] + V(0, 0, h * a); p['spin'] = p['spin'] + V(turn * (e - 1), 0, 0); tk = .16 * a
    for f in ('fl', 'fr'): p[f] = p[f] * V(1 - .55 * a, 1, 1, 1, 1) + V(0, 0, tk, 0, 25 * a)
    if t == 1: p['hip'] = p['hip'] - V(0, 0, .05 * math.exp(-d * 8)); p['head'] = p['head'] + V(0, 9 * math.exp(-d * 5), 0)
    return p
def crowd(S, key, front, clear=(), H=1., nf=13):
    """Whole crowd slaps on EVERY beat here (the kit lets a quarter of them rest every 2nd beat). front = (x range, y range) of the rows near the camera, clear = lane that stays free."""
    if key not in S.lay: k = KEEP + list(clear); f = floor_spots(nf, 5, *front, k, .82); S.lay[key] = f + floor_spots(30 - len(f), 6, (-3.2, 3.2), (-2.4, 1.7), k + [(q[0], q[1], .8) for q in f], .78)
    old = [(f.every, f.H) for f in S.F]
    for f in S.F: f.every = 1; f.H *= H
    S.floppers(key)
    for f, (e, h) in zip(S.F, old): f.every, f.H = e, h
# one formation for all shots: king in front, Sal and Blu at his shoulders, Gre up on the dais (from a camera on the right his face stands over Blu)
FM = V(0, -1.1, 0); FF = ((-1.5, -.15, 0), (1.55, -.15, 0), (1.12, 2.86, .9))
KEEP = [(0, -1.1, 1.45), (-1.5, -.15, 1.05), (1.55, -.15, 1.05)]
def gang(S, mp, fp, jaw=0.): S.moose(mp, FM, jaw=jaw); [S.fish(i, fp(i), FF[i]) for i in range(3)]
def bounce(S, b, u): gang(S, go(b, SM), lambda i: go(b, SF), .5); crowd(S, 'q6a', ((-1.8, 2.9), (-5.7, -2.9))); k = smooth(u / 2); return (2.3 - .5 * k, -10.4 + 1.3 * k, 4.4 - 1.0 * k), (.2, -.6, 1.3), 42
def feet1(S, b, u): gang(S, go(b, FT, .3), lambda i: go(b, FTF, .3, .1, .05), .3); crowd(S, 'q6b', ((-2.3, 3.6), (-5.0, -1.6)), [(.3, -2.3, 1.4), (.75, -3.5, 1.35), (1.2, -4.7, 1.2)], .8, 9); return (1.6 - .3 * u, -8.2, 1.35), (.14, -.6, 1.75), 41, 3
def feet2(S, b, u):
    o = bpy.data.objects; o['RimM'].location = (-6.6, 1.0, 4.0); S.W.low.data.energy = 40        # else a white lamp blob on the shiny floor and burnt fish near the lens (Show.frame puts both back)
    gang(S, go(b, FT, .3), lambda i: go(b, FTF, .3, .1, .05), .3); crowd(S, 'q6c', ((-1.6, 3.6), (-4.8, -1.8)), [(.6, -2.4, 1.35), (1.25, -3.6, 1.2)], .8, 11); return (3.3 - .3 * u, -7.6, 2.9), (.27, -.5, 1.4), 39, -4
FCOIL = merge(COIL, **X_, hip=(0, .04, -.30), cyaw=-20, lean=14, fl=(.28, 0, 0, 28, 0), fr=(-.28, 0, 0, -28, 0))
def poster(S, b, u):
    p0 = FT[-1][1]; gang(S, leap(b, p0, COIL, FRZ, 360, .55), lambda i: leap(b, fishy(p0), FCOIL, fend(i), 360 if i != 1 else -360, .4)); crowd(S, 'q6d', ((-1.6, 2.5), (-4.9, -3.2)), [], .7, 11); S.punch = 1.4 if b > 41.5 else 1.
    k = smooth(u); return (1.5, -9.6 + .9 * k, 1.7 + .1 * k), (.19, -.5, 1.62), 41.5
SHOTS = [(37, 39, bounce), (39, 40, feet1), (40, 41, feet2), (41, 42.5, poster)]
