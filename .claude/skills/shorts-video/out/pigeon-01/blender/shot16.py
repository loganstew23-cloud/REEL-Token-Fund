"""16: eleven loaves go in the coat, one after the other, faster and faster; the last one is pushed in with the head."""
from kit_q5 import *
MX, MY, H = -.24, 3.5, 2.0; U = H / 100; TOP, PY = .80, MY - .54
gap = [.40 - .23 * k / 8 for k in range(9)]; IN = [.24]
for g in gap: IN.append(IN[-1] + g)
IN[1:] = [.24 + (v - .24) * 2.46 / (IN[-1] - .24) for v in IN[1:]]; SET, DONE = 3.0, 3.42           # last loaf: stuck in the collar, then two head pushes
# the pile: x in figure units, height, turn, nearer to us (m). Taken from the top.
PILE = [(20, 20, 0, 0), (25, 13.6, -7, .03), (19, 9.4, 9, .06), (31, 9.2, -10, .0), (14.5, 4.6, -5, .02), (38.5, 5, 24, .07), (27, 4.6, 4, .05), (13, 0, 3, .10), (36, 0, -3, .02), (24.5, 0, -2, .07), (31, -.3, 5, .12)]
def spot(k): x, r, a, _ = PILE[k]; return np.array([x, -(TOP / U + 2.9 + r)]), a
def lean_for(k):
    """how far he must bend to get his palm on loaf k"""
    for l in range(0, 60):
        q = np.linalg.inv(frame_of(l, 6)) @ [*spot(k)[0], 1]
        if math.hypot(q[0] - .5, q[1] + 27.8) < 31: return l
    return 60
NEED = [lean_for(k) for k in range(11)]
def grabbed(k): return -.3 if k < 1 else IN[k - 2] + .34 * (IN[k] - IN[k - 2]) if 2 <= k < 10 else .16 if k == 1 else 2.56
def bounce(q): return 0 if q <= 0 else ease(q / .07) * (1 + .7 * math.exp(-q * 11) * math.cos(q * 26))
def body(t):
    a = np.array([t - v for v in IN + [3.18, DONE]]); n = [bounce(q) for q in a]; fat = 1.45 * sum(n[:10]) + 1.0 * n[10] + 2.2 * n[11]; k = sum(math.exp(-q * 13) * min(1, q / .03) for q in a[:10] if q > 0)
    dips = [(math.sin(math.pi * min(1, max(0, (t - grabbed(j) + .11) / .22))), NEED[j]) for j in range(1, 11)]; dip = max(d for d, _ in dips); low = max(d * max(0, l - 6) for d, l in dips); nod = pop(t, 3.06, .10, .02, .10) + pop(t, 3.30, .10, .10, .16)
    return fat, sum(ease(q / .08) for q in a[:10]) * .8, dict(lean=6 + low - 5 * k * (1 - dip) + 13 * nod - 5 * ease((t - 3.5) / .15), bob=3 + 3 * dip + 1.5 * k * (1 - dip) + 3 * nod, head=-4 - .3 * low + 10 * dip + 9 * k + 40 * nod - 4 * ease((t - 3.5) / .12)), nod
def mouth_of(t, fat, p, a, up=0): b = torso(p['lean'], p['bob'], fat); return (b @ [4.4, -17 - 8 * up, 1])[:2], a - p['lean'] * -1
def carry(k, t, fat, p):
    """loaf k at time t -> (matrix or None, palm point)"""
    g, e = grabbed(k), IN[k] if k < 10 else SET; s0, a0 = spot(k); u = (t - g) / (e - g); last = k == 10
    o, th = mouth_of(t, fat, p, -52 if not last else -48, last); ax = np.array([math.cos(math.radians(th)), math.sin(math.radians(th))]); go = ease(u / .5); pu = max(0, min(1, (u - .58) / .42)) ** 1.4
    if last: pu = .22 * pu + .28 * ease((t - 3.10) / .07) + .58 * ease((t - 3.34) / .08)
    c1 = o + ax * (10.5 - 20 * pu); c = s0 * (1 - go) + c1 * go + np.array([0, -5 * math.sin(math.pi * go)]); a = a0 * (1 - go) + th * go; r = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]); palm = c + r * (7.2 * go) + np.array([0, -1.6 * (1 - go)])
    return (chain(T(*c), Rot(a)) if pu < 1.02 else None), palm
def hand(ks, t, fat, p):
    for j, k in enumerate(ks):
        g, e = grabbed(k), IN[k] if k < 10 else SET + .04
        if t < g:                                                                               # on the way from the coat to the pile
            q = ks[j - 1] if j else None; t0 = IN[q] if j else -.3; A = carry(q, t0, fat, p)[1] if j else np.array([20, -62.]); v = ease((t - t0) / (g - t0)); return None, A * (1 - v) + (spot(k)[0] + [0, -1.6]) * v
        if t < e: return carry(k, t, fat, p)
    v = ease((t - e) / .2); A = carry(ks[-1], e, fat, p)[1]; b = torso(p['lean'], p['bob'], fat); pat = 1.5 * abs(wave(t, 3)); return None, A * (1 - v) + (b @ [6.5 + pat / 3, -15 if ks[-1] == 10 else -11, 1])[:2] * v
def draw(t):
    fat, lu, p, nod = body(t); lF, hF = hand([0, 2, 4, 6, 8, 10], t, fat, p); lB, hB = hand([1, 3, 5, 7, 9], t, fat, p); aF, eF = reach(hF, p['lean'], p['bob']); aB, eB = reach(hB, p['lean'], p['bob'], True)
    top = lF is not None and any(grabbed(k) <= t < grabbed(k) + .62 * ((IN[k] if k < 10 else SET + .15) - grabbed(k)) for k in (0, 2, 4, 6, 8, 10)); lT, lF = (lF, None) if top else (None, lF)
    st = carry(10, t, fat, p)[0] if SET + .04 <= t < DONE + .02 else None
    big('tall', MX, MY, H, 0, fat=fat, lumps=lu, loafF=lF, loafB=lB, stick=st, loafT=lT, armF=aF, elbF=eF, armB=aB, elbB=eB, wob=.5, ph=t * 9, **p, **foot('F', 6, 0, p['bob']), **foot('B', -7, 0, p['bob']))
    for k in range(1, 11):
        if t < grabbed(k): F = Fig('lo%d' % k); s, a = spot(k); loaf(F, chain(T(0, 0), Rot(a), S(LS)), k); F.build('lo%d' % k, (MX + s[0] * U, PY - PILE[k][3], -s[1] * U), H)
def cam(t): k = t / 3.75; aim((.02 - .06 * k, -.1 + .12 * k, 1.42), (.06 - .15 * ease(k), MY, 1.13), 70, MY - .3, 4)
W.run(16, draw, cam, yaw=35, props=lambda: model('small_wooden_table_01', (MX + 26 * U, PY - .02, 0), 0, TOP))
