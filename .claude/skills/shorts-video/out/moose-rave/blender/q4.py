"""Beats 22-29: cool fish squat kicks into a heel-toe glide, then the moose alone: liquid arm wave, sharp hits."""
from show import *
gs = lambda x, s=.3: math.exp(-(x / s) ** 2)
# ---- fish: cossack kicks on beat and half beat (u = half beats), then a real heel-toe glide (feet pivot, never slide)
def kick_env(d):
    """0..1 round the hit at d = 0: shoots out in the last .5, holds a blink, is planted again at .72."""
    if d < 0: return max(0, 1 + d / .5) ** 1.7
    return 1. if d < .14 else 1 - smooth((d - .14) / .58)
def cossack(b):
    u = 2 * b; dl, dr = [(u - o + 1) % 2 - 1 for o in (0, 1)]; kl, kr = kick_env(dl), kick_env(dr); s = kl - kr; k = max(kl, kr); n = max(0, 1 - k * 1.6)
    ft = lambda sd, k: (sd * (.17 + .24 * k), -.02 - .44 * k, .13 * math.sin(math.pi * k) + .25 * k, sd * (22 - 4 * k), -38 * k)
    return P(**X_, hip=(-.05 * s, .07, -.36 + .13 * k), lean=5 - 11 * k, side=-7 * s, cyaw=-12 * s, hroll=-4 * s, head=(8 * s, 2 + 6 * n - 3 * k, 5 * s), fl=ft(1, kl), fr=ft(-1, kr))
TOE, HEEL, SW = .24, -.13, 27.                                                  # shoe: toe / heel from its middle; swivel angle
def glide(b):
    """b = beats since the glide began. The right foot walks to -x on heel, toe, heel, toe (one swivel each quarter beat); the left foot taps in on each half beat."""
    q = b * 4; i = math.floor(q); t = min(1, (q - i) / .85); t = t * t * (3 - 2 * t); fw = lambda a: V(math.sin(math.radians(a)), -math.cos(math.radians(a)), 0)
    p, a = V(-.17, 0, 0), SW * .9
    for j in range(i + 1):
        a2 = -SW if j % 2 == 0 else SW; e = t if j == i else 1.; an = a + (a2 - a) * e; piv = HEEL if j % 2 == 0 else TOE; p = p + fw(a) * piv - fw(an) * piv; a = an
    sp = (2 * (TOE - HEEL) * math.sin(math.radians(SW))) * 2; x = -sp * b; c = math.cos(b * math.tau * 2)   # c = +1 on beat and half beat
    up = (.5 - .5 * c) ** .8; pit = -10 * (a / SW)
    r = V(x, 0, 0); return P(**X_, hip=r + V(-.02, .02, -.13 - .07 * max(0, c) + .04 * up), hroll=-7 * up, side=9 - 6 * up, lean=5, cyaw=-10 + 12 * c, head=(-10, 7 * max(0, c), -6 + 5 * up), fr=(*p, a, 0), fl=(x + .15 + .30 * up, -.03 - .13 * up, .29 * up, 18 + 14 * up, 24 * up)), pit
G0 = 23.5
def fish_m(b):
    if b < G0 - .22: return cossack(b)
    g = glide(max(0, b - G0))[0]
    if b >= G0: return g
    t = (b - G0 + .22) / .22; c = cossack(b); p = mix(c, g, smooth(t)); p['fl'] = c['fl'] * (1 - t) + g['fl'] * t; p['fr'] = c['fr'] * 1.; k = cossack(G0 - .22)['fr']; p['fr'] = k * (1 - t) + g['fr'] * t; p['fr'][2] += .07 * math.sin(math.pi * t); return p
def crew(S, b, u):
    f = fish_m(b); S.moose(m_bounce(b), (.88, 1.4, 0))
    for i, at in enumerate(((-.56, .15), (.28, -.85), (1.40, .15))): S.fish(i, f, at)
    S.floppers('q4a', 16, 11, keep=[(1., 1.4, 1.1), (-1.2, .1, 1.3), (0, -.9, 1.35), (1.4, .1, 1.45), (.3, -2.4, 1.5), (0, -3.6, 1.8), (-.6, -1.9, 1.3)])
    x = -.94 * smooth((b - G0 + .2) / 1.9); return (.95 + x * 1.25 - .25 * u, -4.15 + .06 * u, .42), (.34 + x, .2, 1.42), 28
# ---- moose: arms by angle, so shoulder, elbow, wrist and hand can carry one wave
UA, LA, SHX = .46, .44, .36
def arm(sd, a1, a2, y1=-.06, y2=-.10):
    """Upper arm and forearm lifted by a1, a2 degrees over the horizontal, y = how far each points forward. Returns hand, elbow side."""
    d = lambda a, y: nrm(V(sd * math.cos(math.radians(a)), y, math.sin(math.radians(a)))); S = V(sd * SHX, 0, -.082); E = S + UA * d(a1, y1); H = E + LA * d(a2, y2); return H, (E - S) - (H - S) * .5 + V(0, .012, 0)
def wave(u):
    """u = beats: right hand flicks up on 0, chest pops on 1, left hand flicks up on 2."""
    w = (u - 1) * 1.18; A = .36; z = lambda s: A * gs(s - w, .34) - .13 * gs(s - w - .62, .34) - .13 * gs(s - w + .62, .34); as_ = lambda q: math.degrees(math.asin(max(-.92, min(.92, q)))); out = {}
    for sd, h, e, c in ((1, 'hl', 'el', 'cl'), (-1, 'hr', 'er', 'cr')):
        m = gs(w, .42); zs, ze, zh = z(sd * .36) * .5, z(sd * .78) - .12 * m, z(sd * 1.18) - .26 * m; H, el = arm(sd, as_((ze - zs) / UA) - 3, as_((zh - ze) / LA) - 2); out.update({h: H, e: el * 10, c: .04 + .62 * gs(sd * .95 - w, .3)})
    sh = gs(w - .40, .36) - gs(w + .40, .36); pop = gs(w, .3); n = pul(u)
    return P(**out, hip=(.13 * math.sin(w * 1.35), -.10 * gs(w - .45, .35) + .05 * pop, -.13 - .05 * n - .05 * gs(w - .5, .3) - .05 * gs(w + .5, .3) + .08 * pop), hroll=-9 * math.sin(w * 1.35), hyaw=7 * w, side=-17 * sh, cyaw=8 * w, lean=3 - 19 * pop + 9 * gs(w - .5, .3) + 7 * gs(w + .5, .3), head=(26 * w / 1.18, 4 + 5 * n + 6 * pop, 8 * sh), fl=(.38, 0, 0, 24, 0), fr=(-.38, 0, 0, -24, 0))
def hp(a, b_, **k): (hl, el), (hr, er) = arm(1, *a), arm(-1, *b_); return P(hl=hl, el=el * 10, hr=hr, er=er * 10, **k)
W_ = dict(fl=(.50, 0, 0, 34, 0), fr=(-.50, 0, 0, -34, 0))
H = [(0, hp((4, 84, -.1, -.25), (4, 84, -.1, -.25), hip=(0, 0, -.30), lean=-7, head=(0, 6, 0), cl=1, cr=1, **W_)),
     (.5, hp((6, -80, -.1, -.3), (6, -80, -.1, -.3), hip=(0, -.05, -.20), lean=9, head=(0, 15, 0), cl=1, cr=1, **W_)),
     (1, hp((40, 44, -.15, -.2), (-32, -36, -.1, -.1), hip=(-.09, 0, -.24), hroll=-6, side=-11, cyaw=8, lean=-4, head=(0, 8, -5), cl=.05, cr=.05, fl=(.62, 0, 0, 38, 0), fr=(-.42, 0, 0, -26, 0))),
     (1.5, hp((-32, -36, -.1, -.1), (40, 44, -.15, -.2), hip=(.09, 0, -.24), hroll=6, side=11, cyaw=-8, lean=-4, head=(-14, 9, 5), cl=.05, cr=.05, fl=(.62, 0, 0, 38, 0), fr=(-.42, 0, 0, -26, 0)))]
def hits(u, sn=.2):
    """Each pose is slammed on its beat (4 frames, fastest at the end), 9 % too far, settles and holds dead still but for a breath."""
    i = max(j for j, (a, _) in enumerate(H) if u >= a - 1e-6); a, p = H[i]; f = u - a; ov = lambda f: 1 + .09 * math.exp(-f * 11); pr = H[i - 1][1] if i else merge(p, hip=p['hip'] + V(0, 0, .16), lean=p['lean'] + 10); r = mix(pr, p, ov(f))
    if i + 1 < len(H) and u > H[i + 1][0] - sn:
        t = 1 - (H[i + 1][0] - u) / sn; nx = H[i + 1][1]; r = mix(r, nx, t ** 1.7 * 1.09)
        for k in ('fl', 'fr'): m = np.linalg.norm(nx[k][:2] - p[k][:2]); r[k] = p[k] * (1 - t) + nx[k] * t; r[k][2] += min(.1, m) * math.sin(math.pi * t)
    else:
        for k in ('fl', 'fr'): r[k] = p[k]
    return r
def liquid(S, b, u):
    S.moose(wave(u)); S.floppers('q4b', 14, 5, keep=[(0, .2, 1.35), (0, -1.6, 1.3), (0, -3.2, 1.5)]); return (.0, -5.0 + .12 * u, 1.25), (0, .2, 1.72), 28.5
def slam(S, b, u):
    S.moose(hits(u), jaw=.5 * pul(b)); S.punch = 1.25; S.floppers('q4c', 16, 5, keep=[(0, .2, 1.45), (-1.1, -3.3, 1.7), (-.6, -1.6, 1.4)]); return (-1.15 + .25 * u, -3.55, .55), (0, .1, 1.66), 23.5
SHOTS = [(22, 25, crew), (25, 27, liquid), (27, 29, slam)]
