"""CLAY bodies + props for the heads of clay.py. Model units = cm, build with F.build(name, (x, y, 0), .01, yaw). +x ahead, +y its left, z up.
  person(F, who, hip, feet, hands, ...)   dog(F, breed, pose, ...)   pigeon(F, ...)      index 0 = left (+y), 1 = right (-y)
All poses are plain numbers for this moment (functions of time); helpers: walk, sit, gait, dogpose."""
from clay import *
A3 = lambda p: np.array(p, float)
def unit(v): v = A3(v); return v / (np.linalg.norm(v) + 1e-9)
def ik(a, b, l1, l2, pole):
    """(middle joint, end) for a two-bone limb a -> b, joint pushed towards pole"""
    a, b = A3(a), A3(b); d = b - a; l = np.linalg.norm(d); m = (l1 + l2) * .998
    if l > m: b = a + d / l * m; d = b - a; l = m
    l = max(l, abs(l1 - l2) + .1); u = d / l; x = (l1 * l1 - l2 * l2 + l * l) / (2 * l); q = A3(pole) - u * (A3(pole) @ u); return a + u * x + unit(q) * math.sqrt(max(0, l1 * l1 - x * x)), b
def bx(F, c, sz, col, M=None, rot=None, seed=1, mat='clay'):
    x, y, z = (v / 2 for v in sz); V = [(a * x, b * y, e * z) for a in (-1, 1) for b in (-1, 1) for e in (-1, 1)]; Q_ = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; T_ = [t for a, b, c_, d in Q_ for t in ((a, b, c_), (a, c_, d))]
    m = Tr(*c) @ (np.eye(4) if rot is None else rot); F.add(V, T_, col, mat, m if M is None else M @ m, seed=seed)
def ring(F, c, r, th, col, axis='y', M=None, n=14):
    P = []
    for i in range(n + 1): a = 2 * math.pi * i / n; u, v = r * math.cos(a), r * math.sin(a); P.append(A3(c) + ((u, 0, v) if axis == 'y' else (u, v, 0) if axis == 'z' else (0, u, v)))
    F.tube(P, th, col, 6, M=M, lump=.03, side=dict(y=(0, 1, 0), z=(0, 0, 1), x=(1, 0, 0))[axis], ends=False)
def rope(F, a, b, sag=12, r=.7, col='#2f6fe0', n=9):
    a, b = A3(a), A3(b); F.tube([a + (b - a) * (i / n) - [0, 0, sag * 4 * (i / n) * (1 - i / n)] for i in range(n + 1)], r, col, 6, lump=.02)
# ------------------------------------------------------------------ people
WEAR = dict(
 oldman=dict(top='#ffb52e', st='#d97f1a', pant='#2a4fb0', shoe='#f4f4f2', fat=1),
 poopman=dict(top='#35c06a', st='#f7f7f2', pant='#7a5a3c', shoe='#e8443a', fat=5),
 lady=dict(top='#ff4f9a', st='#ffe14a', pant='#3a2c66', shoe='#f4f4f2', fat=-2),
 staff=dict(top='#22b4d8', st='#ffffff', pant='#22242e', shoe='#ffcf3a', fat=0),
 stoneman=dict(top='#8a8a8a', st='#a0a0a0', pant='#8a8a8a', shoe='#777777', fat=1),
 cop=dict(top='#1f3566', st='#16264a', pant='#16203a', shoe='#15161a', fat=4),
 auntie=dict(top='#7a2fb8', st='#ffd24a', pant='#5a2090', shoe='#ffd24a', fat=5),
 tank=dict(top='#ff7a1e', st='#f0660e', pant='#ff7a1e', shoe='#f4f4f2', fat=12),
 sculptor=dict(top='#e9e2d2', st='#c9543a', pant='#4a5a72', shoe='#8a5a34', fat=-1),
 teen=dict(top='#c8ff3a', st='#111318', pant='#3a2c66', shoe='#ff4f9a', fat=-3),
 tourist=dict(top='#ff5a4a', st='#ffd24a', pant='#d8c49a', shoe='#7a5a3c', fat=4),
 gran=dict(top='#2fb8a8', st='#f7f7f2', pant='#4a5a9a', shoe='#7a4a8a', fat=2),
 jogger=dict(top='#8a4fd0', st='#c8ff4a', pant='#1f2a3a', shoe='#ff7a2e', fat=-2))
def hand(F, w, R, col, s, grip=.4):
    """w = wrist, R = 3x3 (x fingers, z back of the hand), s = side of the thumb (+1/-1 along y), grip 0 flat .. 1 fist"""
    M = np.eye(4); M[:3, :3] = R; M[:3, 3] = w; F.blob((4.2, 0, 0), (5.4, 4.8, 2.7), col, 2, .05, M, seed=4)
    for i in range(4):
        y = (-3.3 + 2.2 * i) * -s; a = 0; p = A3((7.6, y, .2)); P = [p]
        for l in (3.4, 3.0, 2.4): a += math.radians(12 + 70 * grip); p = p + l * A3((math.cos(a), 0, -math.sin(a))); P.append(p)
        F.tube(P, (1.5, 1.45, 1.35, 1.1), col, 6, M=M, seed=i)
    F.tube([(2.0, 3.8 * s, -.4), (5.0, (6.4 - 2.4 * grip) * s, -1.4 - 1.6 * grip), (8.0, (6.6 - 4.6 * grip) * s, -2.2 - 3.6 * grip)], (1.8, 1.6, 1.2), col, 6, M=M, seed=9)
def person(F, who='oldman', hip=(0, 0, 63), lean=3, twist=0, feet=((0, 9, 0, 0), (0, -9, 0, 0)), hands=(None, None), palm=(None, None), grip=(.45, .45), head=(0, 0, 0), hat=None, knees=(1, 1), st=.3, foot_yaw=(8, -8), elbow=None, **face):
    """hands = point the palm holds (or None: hanging), palm = where the palm faces (default in / down), grip 0..1; head = (yaw, pitch, roll), + pitch looks down; feet = (x, y, z of the sole, toe pitch down). Returns points: head matrix, wrists, hold points"""
    W = WEAR[who]; S = WHO[who]['skin']; fat = W['fat']; T0 = Tr(*hip) @ Rz(twist) @ Ry(lean); hat = who == 'oldman' if hat is None else hat; out = {}
    for i, s in enumerate((1, -1)):                                          # legs
        h = ap(T0, (0, 7.5 * s, -1)); fx, fy, fz, tp = feet[i]; RF = Tr(fx, fy, fz) @ Rz(foot_yaw[i]) @ Tr(7, 0, 0) @ Ry(tp) @ Tr(-7, 0, 0); an = ap(RF, (-3, 0, 8)); k, an = ik(h, an, 29.5, 28, (knees[i], .10 * s, .15)); o = (k - (h + an) / 2) * .12
        F.tube([h, (h + k) / 2 + o, k, (k + an) / 2 + o, an], (9.2 + fat * .3, 8.6 + fat * .2, 7.4, 6.9, 7.0), W['pant'], 9, seed=3 + i); d = unit(an - k); F.tube([an - d * 1.5, an + d * 1.5], 7.5, mix(W['pant'], '#ffffff', .14), 9, seed=5, lump=.03)
        F.blob((3.5, 0, 5.0), (13, 6.4, 5.4), W['shoe'], 2, .05, RF, seed=6); F.blob((4, 0, 1.9), (14, 7.0, 2.2), '#dcdcd8' if W['shoe'] != '#f4f4f2' else '#c4c8d2', 2, .02, RF, seed=7)
    F.blob((0, 0, -1), (12.4 + fat, 16.4 + fat, 11), W['pant'], 2, .03, T0, seed=5); F.tube([(0, 0, -3), (.6, 0, 7), (1.6 + fat * .3, 0, 18), (1.2, 0, 32), (-.6, 0, 43), (-.6, 0, 48.5), (-.6, 0, 50)], (13.6 + fat, 14.4 + fat, 14.6 + fat, 14.4, 12.2, 7.5, 2), W['top'], 12, 1.32, T0, seed=2, lump=.03, ends=False)
    F.tube([(1.3 + fat * .2, 0, 21), (1.3 + fat * .15, 0, 27)], 15.5 + fat * 1.02, W['st'], 12, 1.32, T0, seed=8, lump=0, ends=False); F.tube([(0, 0, -5.5), (0, 0, -1.5)], 14.3 + fat, W['st'], 12, 1.32, T0, seed=8, lump=0, ends=False)
    ny = ap(T0, (2.2, 0, 51.5)); HM = Tr(*ny) @ Rz(twist + head[0]) @ Ry(head[1]) @ Rx(head[2]) @ Sc(1.95) @ Tr(2.4, 0, 11.2); F.tube([ap(T0, (-.8, 0, 46)), ap(T0, (0, 0, 52)), ap(HM, (-1.8, 0, -7))], (8.6, 8.4, 9.0), S, 10, seed=3); F.tube([ap(T0, (-.8, 0, 48)), ap(T0, (-.4, 0, 51.5))], 9.8, W['st'], 12, 1.12, seed=8, ends=False, side=(0, 1, 0))
    human_head(F, HM, who, hat=hat, st=st, **face); out['head'] = HM; out['torso'] = T0; out['wrist'] = []; out['hold'] = []
    for i, s in enumerate((1, -1)):                                          # arms
        sh = ap(T0, (-.5, (17.5 + fat * .3) * s, 41)); tg = hands[i]; pl = palm[i]
        if tg is None: tg = ap(T0, (5 , (26 + fat) * s, -9)); tg = A3(tg); pl = (0, -s, 0) if pl is None else pl; fw = unit(tg - sh + [6, 0, 0])
        else: tg = A3(tg); pl = (0, -.35 * s, -1) if pl is None else pl; fw = unit(tg - sh + [14, 0, 0])
        z = -unit(pl); x = unit(fw - z * (fw @ z)); R = np.stack([x, np.cross(z, x), z], 1); w = tg - R @ A3((8.2, 0, -3.2)); el, w2 = ik(sh, w, 25, 23, elbow[i] if elbow and elbow[i] is not None else (-.7, .55 * s, -.7)); o = (el - (sh + w2) / 2) * .10
        F.tube([sh, (sh + el) / 2 + o, el, (el + w2) / 2 + o, w2 - unit(w2 - el) * 2.5], (7.6, 6.8, 6.1, 5.6, 5.2), W['top'], 9, seed=11 + i); d = unit(w2 - el); F.tube([w2 - d * 4.5, w2 - d * 1.5], 5.9, W['st'], 9, seed=5, lump=.03, ends=False); F.tube([w2 - d * 3, w2 + d * 1.0], 3.6, S, 8, seed=6)
        th = s; th = th if np.cross(z, x)[1] * 1 > -2 else -th; hand(F, w2, R, S, -s if z[2] < .0 and abs(z[2]) > .5 else s * (1 if z[2] > -.5 else -1), grip[i]); out['wrist'].append(w2); out['hold'].append(w2 + R @ A3((8.2, 0, -3.2)))
    return out
def walk(ph, step=26, lift=9, w=8, hip=62):
    """keyword pose of a walk; ph in steps*2 (1 = both feet). Feet are planted when the figure moves 2 * step / .6 * ... = walk.stride(step) cm per ph"""
    fe = []
    for i, s in enumerate((1, -1)):
        f = (ph + .5 * i) % 1; du = .6
        if f < du: u = f / du; fe.append((step * (1 - 2 * u), w * s, 0, 22 * ss(.75, 1, u) - 12 * ss(.12, 0, u)))
        else: u = (f - du) / (1 - du); fe.append((step * (-1 + 2 * ss(0, 1, u)), w * s, lift * math.sin(math.pi * u), 22 * (1 - ss(0, .5, u)) - 12 * ss(.5, 1, u)))
    sw = math.cos(2 * math.pi * (ph + .2)); return dict(hip=(0, 0, hip - 2.2 + 1.6 * math.cos(4 * math.pi * (ph + .2 - .25 + .0))), feet=fe, twist=-5 * sw, lean=5, _sw=sw)
def stride(step=26): return 2 * step / .6                                  # cm travelled per ph
def swing(p, i, amp=20, z=58):
    """free arm of a walk"""
    s = 1 if i == 0 else -1; q = p['_sw'] * (-s) * amp; return (6 + q, 27 * s, z + abs(q) * .16)
# ------------------------------------------------------------------ dogs. le leg, ln distance front - hind, r half depth of the body, hs head scale, nk neck length, lr leg thickness
BR = dict(
 fluffy=dict(le=30, ln=48, r=27, hs=2.75, nk=19, lr=7.2, tail='puff', leg='#e9d9b8'),
 sausage=dict(le=9, ln=56, r=10.5, hs=1.25, nk=15, lr=3.8, tail='thin', leg='#8c4522'),
 bulldog=dict(le=16, ln=30, r=15.5, hs=1.75, nk=11, lr=5.6, tail='nub', leg='#fbf3e6'),
 poodle=dict(le=34, ln=30, r=12, hs=1.45, nk=23, lr=3.6, tail='pom', leg='#e8b6a8'),
 spotty=dict(le=33, ln=38, r=13.5, hs=1.6, nk=20, lr=4.4, tail='thin', leg='#f7f5f0'),
 ugly=dict(le=13, ln=20, r=8, hs=1.35, nk=12, lr=2.7, tail='wisp', leg='#b98f80'),
 cat=dict(le=19, ln=27, r=9.5, hs=1.3, nk=11, lr=3.1, tail='thin', leg='#d9d8e0'),
 shiba=dict(le=22, ln=30, r=13, hs=1.55, nk=15, lr=4.6, tail='curl', leg='#fdf1df'))
def dstride(breed, run=False, k=1.0): b = BR[breed]; return 2 * (b['le'] * 1.15 + 4) * k / (.32 if run else .62)
def clamp_(x, a, b): return max(a, min(b, x))
def dogpose(breed, mode='stand', ph=0.0, k=1.0):
    """mode stand | walk | run | sit | sniff | squat | bow | sniffbutt. ph = steps cycle for walk / run"""
    b = BR[breed]; le, ln, r = b['le'], b['ln'], b['r']; w = r * .55; z = le + r * .62; F0 = [[ln / 2 + 1, w, 0], [ln / 2 + 1, -w, 0], [-ln / 2 - 1, w, 0], [-ln / 2 - 1, -w, 0]]; p = dict(z=z, x=0, pitch=0, feet=F0, neck=52, nod=0, tail=.4, squash=1.0)
    if mode in ('walk', 'run'):
        run = mode == 'run'; du = .32 if run else .62; A = (le * 1.15 + 4) * k
        for i, o in enumerate((0, .12, .52, .64) if run else (0, .5, .75, .25)):
            f = (ph + o) % 1
            if f < du: F0[i][0] += A * (1 - 2 * f / du)
            else: u = (f - du) / (1 - du); F0[i][0] += A * (-1 + 2 * ss(0, 1, u)); F0[i][2] = le * (.62 if run else .3) * math.sin(math.pi * u)
        a = 2 * math.pi * ph; p.update(z=z + (le * .22 * math.cos(a * 1 - 5.2) + le * .10 if run else .03 * le * math.cos(2 * a)), pitch=(9 * math.sin(a - .6) if run else 1.5 * math.sin(2 * a)), neck=30 if run else 48, nod=(-6 * math.sin(a - .6) if run else 3 * math.sin(2 * a)), tail=.8 if run else .5)
    if mode == 'sit': L1 = (le + r * .35) * .56; sn = clamp_((1.92 * L1 + .75 * b['lr'] - .47 * r) / ln, .15, .8); p.update(pitch=-math.degrees(math.asin(sn)), x=-ln * .10, z=r * .75 + ln * .5 * sn, neck=66); F0[0][0] = F0[1][0] = ln * .5 * math.sqrt(1 - sn * sn) - ln * .10 + r * .2 + 1; F0[2][0] = F0[3][0] = -ln * .18; F0[2][1] = w * 1.5; F0[3][1] = -w * 1.5
    if mode == 'sniff': p.update(pitch=7, neck=-38, nod=34, z=z - le * .06)
    if mode == 'sniffbutt': p.update(pitch=1, neck=14, nod=-8)
    if mode == 'squat': p.update(pitch=-24, z=z - le * .30, neck=62, tail=1.0); F0[2][0] += ln * .30; F0[3][0] += ln * .30; F0[2][1] *= 1.35; F0[3][1] *= 1.35
    if mode == 'bow': p.update(pitch=24, z=z - le * .22, neck=62, tail=1.0); F0[0][0] += le * .7; F0[1][0] += le * .7
    return p
def dog(F, breed='fluffy', p=None, head=(0, 0, 0), wag=0, st=.36, collar='#e0342e', sweater=None, legs=True, dz=0, **face):
    """p = dogpose(...), head = (yaw, pitch, roll) on top of the pose, wag -1..1. Returns head matrix, collar point, bottom point"""
    b = BR[breed]; D_ = DOG[breed]; p = p or dogpose(breed); le, ln, r = b['le'], b['ln'], b['r']; C, C2 = D_['col'], D_['c2']; B = Tr(p['x'], 0, p['z'] + dz) @ Ry(p['pitch']); w = r * .55; L1 = (le + r * .35) * .56
    fl = breed == 'fluffy'
    if legs:
        for i, f in enumerate(p['feet']):
            s = 1 if i % 2 == 0 else -1; fr = i < 2; j = ap(B, ((ln / 2 if fr else -ln / 2), w * s, -r * .28)); an = A3(f) + [-.4 * b['lr'], 0, b['lr'] * .75]; an[2] += dz * 0; k, an = ik(j, an, L1, L1, (-1, .1 * s, 0) if fr else (1, .25 * s, 0)); lr = b['lr']
            F.tube([j, (j + k) / 2, k, (k + an) / 2, an], (lr * (1.25 if fr else 1.6), lr * 1.15, lr, lr * .9, lr * .92), b['leg'], 8, seed=i + 2); F.blob(an + [lr * .55, 0, -.02 * lr], (lr * 1.45, lr * 1.12, lr * .82), b['leg'], 2, .06, seed=i + 5)
            for t in (-.45, 0, .45): F.blob(an + [lr * 1.75, lr * t * 1.25, -.18 * lr], (lr * .42, lr * .38, lr * .48), mix(b['leg'], '#8a6a50', .22), 1, .05, seed=4)
            if breed == 'poodle': q = k * .35 + an * .65; F.blob(q, (6.4, 6.2, 6), C, 2, .10, seed=i, spike=.14)
    if fl: F.blob((0, 0, 0), (ln * .72, r * 1.02, r * .98), '#f4ead6', 3, .06, B, seed=1, spike=.18); F.blob((ln * .42, 0, r * .22), (r * .95, r * .92, r * .98), '#f7efdf', 3, .06, B, seed=2, spike=.17); F.blob((-ln * .45, 0, r * .05), (r * .85, r * .95, r * .92), '#f2e7d0', 3, .06, B, seed=3, spike=.17)
    else:
        q = 1.12 if breed == 'bulldog' else 1.0; tuck = .86 if breed in ('poodle', 'spotty', 'ugly') else .97; cc = sweater or C
        F.tube([(-ln * .5 - r * .35, 0, .10 * r), (-ln * .42, 0, 0), (-ln * .1, 0, .06 * r), (ln * .25, 0, -.04 * r), (ln * .5, 0, .02 * r), (ln * .5 + r * .45, 0, .22 * r)], (r * .72, r * .92, r * tuck, r * 1.02 * q, r * 1.0 * q, r * .66 * q), cc, 11, .86 * q, B, seed=3, lump=.04)
        if sweater:
            for j in range(4): F.tube([(-ln * .42 + ln * .28 * j, 0, .02 * r), (-ln * .42 + ln * .28 * j + ln * .10, 0, .02 * r)], r * 1.10, '#ffe14a' if j % 2 else '#ffffff', 11, .9, B, seed=4, lump=.03, ends=False)
        elif breed != 'poodle': F.tube([(-ln * .3, 0, -.42 * r), (ln * .2, 0, -.44 * r), (ln * .5 + r * .25, 0, -.12 * r)], (r * .5, r * .66 * q, r * .74 * q), C2, 9, .98, B, seed=6)
        if breed == 'poodle': F.blob((ln * .38, 0, r * .15), (r * 1.35, r * 1.35, r * 1.45), C, 3, .08, B, seed=2, spike=.15); F.blob((-ln * .5, 0, .2 * r), (r * .95, r * 1.12, r * 1.0), C, 3, .08, B, seed=6, spike=.14)
        if breed == 'spotty':
            u = np.random.RandomState(5)
            for j in range(26): a, x = u.uniform(0, 2 * math.pi), u.uniform(-ln * .5, ln * .5); n_ = A3((0, math.cos(a) * .87, math.sin(a))); g = u.uniform(.16, .30) * r; F.blob(A3((x, 0, 0)) + n_ * r * .90, (g * 1.2, g if abs(n_[1]) < .6 else g * .5, g if abs(n_[1]) >= .6 else g * .5), '#1b191d', 1, .1, B, seed=j)
    nb = ap(B, (ln * .5 + r * .22, 0, r * .42)); a = math.radians(p['neck']); hp = nb + b['nk'] * A3((math.cos(a), 0, math.sin(a))); hs = b['hs']; HM = Tr(*hp) @ Rz(head[0]) @ Ry(p['nod'] + head[1]) @ Rx(head[2]) @ Sc(hs) @ Tr(5.2, 0, .6); nr = r * (.62 if breed != 'sausage' else .78)
    e = ap(HM, (-5.0, 0, -1.2)); F.tube([ap(B, (ln * .42, 0, r * .12)), nb, (nb + e) / 2, e], (r * .85, nr * 1.15, max(nr, hs * 4.2), hs * 4.2), C, 10, seed=4) if not fl else F.blob((nb + e) / 2 + [0, 0, -2], (r * .72, r * .8, r * .82), '#f7efdf', 3, .06, seed=7, spike=.18)
    cp = nb * .55 + e * .45; d = unit(e - nb); cr = max(nr, hs * 4.2) * 1.12
    if collar and not fl: F.tube([cp - d * hs * .8, cp + d * hs * .8], cr, collar, 11, seed=2, lump=.02, ends=False); F.blob(cp + unit([d[2], 0, -d[0]]) * cr * 1.05 + [0, 0, -hs], (hs * .8, hs * .8, hs), '#ffd24a', 1, .03)
    tl = p['tail']; tb = A3((-ln * .5 - r * .42, 0, r * .42)); tw = wag * 26; TM = B @ Tr(*tb) @ Rz(tw)
    if b['tail'] == 'puff': F.blob((-9, 0, 8 + 6 * tl), (13, 11, 12), '#f4ead6', 3, .06, TM, seed=8, spike=.2); F.blob((-22, tw * .10, 15 + 14 * tl), (13, 11, 13), '#fbf4e4', 3, .06, TM, seed=9, spike=.2)
    elif b['tail'] == 'thin': l = r * 2.3; F.tube([(2, 0, -2), (-l * .35, 0, l * .12 * tl), (-l * .7, tw * .05, l * .45 * tl), (-l * .95, tw * .12, l * .95 * tl)], (r * .26, r * .2, r * .14, r * .06), C, 7, M=TM)
    elif b['tail'] == 'nub': F.blob((-1, 0, 1), (4, 3, 3), C, 1, M=TM)
    elif b['tail'] == 'pom': F.tube([(1, 0, 0), (-5, 0, 13)], (2, 1.6), C, 7, M=TM); F.blob((-7, tw * .06, 18), (6.4, 6.4, 6.6), C, 3, .08, TM, seed=5, spike=.15)
    elif b['tail'] == 'wisp': F.tube([(1, 0, 0), (-6, 0, 4), (-10, tw * .08, 11)], (1.6, 1.1, .7), C, 6, M=TM); F.strands(np.tile(A3((-10, tw * .08, 11)), (40, 1)), np.tile(A3((-.4, 0, 1)), (40, 1)), 8, .35, '#efe6d8', TM, (-.4, 0, -.4), .3, 4)
    else: F.tube([(2, 0, -1), (-6, 0, 9), (-3, tw * .04, 18), (6, tw * .08, 19), (9, tw * .08, 13)], (4.6, 5.6, 5.6, 4.6, 2), C, 8, M=TM); F.tube([(-1, 0, 13), (5, tw * .08, 14.5)], (3.6, 3), C2, 7, M=TM)
    dog_head(F, HM, breed, st=st, **face); return dict(head=HM, collar=cp - unit([d[2], 0, -d[0]]) * cr * .9, bum=ap(B, (-ln * .5 - r * .6, 0, -r * .1)))
# ------------------------------------------------------------------ the pigeon (drawn 100 units high, scale s; s = .5 -> 50 cm)
def pigeon(F, s=.5, pitch=0, z=0, feet=((-2, 7, 0), (6, -7, 0)), wings=None, head=(0, 0, 0), hx=(0, 0), tail=0, puff=1.0, st=.055, leash=False, chain=False, legs=True, roll=0, **face):
    """wings = None folded or (angle, angle) of the left / right wing in degrees above level; head = (yaw, pitch, roll); hx = head pushed (ahead, up)"""
    g, d, d2 = '#8f9bb8', '#5d6884', '#454e68'; K = Sc(s); B = K @ Tr(0, 0, 40 + z) @ Rx(roll) @ Ry(pitch)
    if legs:
        for i, f in enumerate(feet):
            q = 1 if i == 0 else -1; h = ap(np.linalg.inv(K) @ B, (0, 8 * q, -15)); f = A3(f); k, f2 = ik(h, f + [0, 0, 2.0], 15, 15, (-1, 0, 0)); F.tube([h, k, f2], (4.0, 2.6, 2.3), '#e8697a', 7, M=K, seed=i)
            for a, l in ((-32, 12), (0, 14), (32, 12), (180, 7)): a = math.radians(a); F.tube([f2, f2 + [math.cos(a) * l * .6, math.sin(a) * l * .6, -.1], f2 + [math.cos(a) * l, math.sin(a) * l, -.8]], (2.0, 1.7, 1.0), '#e8697a', 6, M=K, seed=i, lump=.08)
    F.blob((0, 0, 0), (33, 19 * puff, 21 * puff), g, 3, .025, B, seed=2); F.blob((14, 0, 3), (19, 16.5 * puff, 19 * puff), g, 3, .025, B, seed=3)
    T1 = B @ Tr(-22, 0, 3) @ Ry(-tail)
    for i in range(5): y = (i - 2) * 4.2; F.tube([(0, y * .5, 0), (-20, y, -4), (-42, y * 1.5, -9)], (7.5, 7, 5.5), d if i % 2 else d2, 7, .55, T1, seed=i, side=(0, 0, 1))
    for i, q in enumerate((1, -1)):
        if wings is None:
            M = B @ Tr(-6, 17 * puff * q, 1) @ Rz(5 * q) @ Ry(-10); F.blob((3, 0, 0), (22, 5.5, 13), d, 3, .04, M, seed=5)
            for j in range(3): F.tube([(-6, .6 * q, 3 - 5 * j), (-24, -1.0 * q, 1 - 4.4 * j), (-37 + 5 * j, -5 * q, -1 - 3.4 * j)], (5, 4.4, 1.4), d2 if j != 1 else mix(d, '#ffffff', .12), 7, .42, M, seed=j)
        else:
            a = math.radians(wings[i]); a2 = a * .55 + math.radians(4); r0 = A3((9, 14 * q, 8)); r1 = r0 + 30 * A3((.10, q * math.cos(a), math.sin(a))); r2 = r1 + 36 * A3((-.22, q * math.cos(a2), math.sin(a2))); F.tube([r0, r1, r2], (6.5, 5.5, 3), d, 8, .8, B, seed=4)
            for j in range(11): u = j / 10; b_ = r0 + (r1 - r0) * min(1, u * 2) if u < .5 else r1 + (r2 - r1) * (u * 2 - 1); an = -math.radians(178 - 66 * u ** 1.6); l = 29 + 8 * u; v = A3((math.cos(an), 0, 0)); out = unit(r2 - r1 if u > .5 else r1 - r0); e = b_ + l * (A3((-1, 0, -.10)) * abs(math.cos(an)) + out * abs(math.sin(an))); F.tube([b_, (b_ + e) / 2 + [0, 0, .8], e], (4.4, 5.2, 2.2), (d2, d, mix(d, '#ffffff', .15))[j % 3], 7, .34, B, seed=j, side=np.cross(out, (1, 0, 0)))
    Bi = np.linalg.inv(K) @ B; n0 = ap(Bi, (17, 0, 6)); hc = ap(Bi, (24, 0, 47)) * [1, 1, 1] + [hx[0], 0, hx[1]]; HM = K @ Tr(*hc) @ Rz(head[0]) @ Ry(head[1]) @ Rx(head[2]) @ Sc(15.5); e = ap(np.linalg.inv(K) @ HM, (-.28, 0, -1.25)); F.tube([n0, (n0 + e) / 2, e], (11.5 * puff, 13.4, 13.6), '#22a07f', 12, M=K, seed=6, lump=.03)
    m = n0 * .72 + e * .28; u = unit(e - n0); F.tube([m - u * 3.4, m, m + u * 3.4], (15.6 * puff, 16.4 * puff, 15.0), '#8a4fd0', 12, M=K, seed=7, lump=.05, ends=False)
    if leash: m = n0 * .45 + e * .55; F.tube([m - u * 1.8, m + u * 1.8], 15.4, '#e0342e', 12, M=K, seed=7, lump=.02, ends=False); F.blob(m + [15.5, 0, -5], (3, 2.4, 3.4), '#ffd24a', 1, M=K)
    if chain:                                                              # Kevin's thin gold chain, hangs lower in front
        m = n0 * .62 + e * .38; a_ = unit(np.cross(u, (0, 1, 0))); a_ = a_ if a_[0] > 0 else -a_; P_ = [m + 17.4 * (a_ * math.cos(q) + A3((0, math.sin(q), 0))) - A3((0, 0, 5.5)) * (.5 + .5 * math.cos(q)) for q in np.linspace(0, 2 * math.pi, 27)]; F.tube(P_, 1.15, '#ffc52e', 6, M=K, lump=.12, mat='horn', side=(0, 0, 1), ends=False); F.blob(P_[0] + [1.2, 0, -3], (1.6, 2.6, 3), '#ffc52e', 2, .02, K, mat='horn')
    pigeon_head(F, HM, st=st, **face); return dict(body=B, head=HM, collar=ap(K, n0 * .45 + e * .55 + [-15, 0, 0]))
# ------------------------------------------------------------------ props (cm)
def bench(F, w=150):
    for i in range(4): bx(F, (-18 + 12 * i, 0, 41), (10.5, w, 3.5), ('#a86a3a', '#9a5e32')[i % 2], seed=i)
    for i in range(3): bx(F, (-28 - 2.6 * i, 0, 54 + 12 * i), (3.5, w, 10), ('#a86a3a', '#9a5e32')[i % 2], rot=Ry(-12), seed=i)
    for y in (-w * .4, w * .4): F.tube([(20, y, 0), (19, y, 38), (-24, y, 38), (-35, y, 84)], 2.2, '#2c3038', 6, seed=3); F.tube([(-24, y, 38), (-28, y, 0)], 2.2, '#2c3038', 6)
def bread(F, M, bites=0): F.tube([(-13, 0, 0), (-6, 0, .8), (6 - 4 * bites, 0, .8), (13 - 9 * bites, 0, 0)], (3.2, 4.6, 4.6, 3.2), '#d99a4a', 9, .9, M, seed=2); [F.tube([(x, -3, 4.3), (x + 2.4, 3, 4.3)], .8, '#f3d9a0', 5, M=M) for x in (-7, -1.5) + (() if bites else (4,))]
def fence(F, w=300, h=46):
    n = int(w / 50)
    for i in range(n + 1): F.tube([(0, -w / 2 + i * w / n, 0), (0, -w / 2 + i * w / n, h + 5)], 4.4, '#8a6a4a', 7, seed=i)
    for z in (h * .42, h * .92): F.tube([(0, -w / 2, z), (0, 0, z - .5), (0, w / 2, z)], 3.4, '#9c7a55', 7, seed=int(z), lump=.08)
def stroller(F, roll=0):
    """pushed towards +x, handle behind at (-52, 0, 92); passenger stands / sits at (4, 0, 50)"""
    c, k = '#d6336c', '#2a2c34'
    for x in (-22, 26):
        for y in (-22, 22):
            ring(F, (x, y, 11), 9.4, 2.0, '#22242a', M=None); F.blob((x, y, 11), (3, 1.8, 3), '#d8dce4', 1)
            for j in range(3): a = roll + j * 2.094; F.tube([(x, y, 11), (x + 8.6 * math.cos(a), y, 11 - 8.6 * math.sin(a))], .8, '#d8dce4', 5)
    for y in (-22, 22): F.tube([(26, y, 11), (4, y, 40), (-30, y, 72), (-52, y, 92)], 1.7, '#c9ced6', 6); F.tube([(-22, y, 11), (2, y, 38)], 1.7, '#c9ced6', 6)
    F.tube([(-52, -23, 92), (-52, 23, 92)], 2.6, k, 7, side=(1, 0, 0))
    bx(F, (4, 0, 43), (56, 38, 5), mix(c, '#000000', .25)); bx(F, (32, 0, 51), (4, 38, 17), c); bx(F, (-24, 0, 56), (4, 38, 28), c); [bx(F, (4, y, 51), (56, 3.5, 17), c) for y in (-19, 19)]
    for i in range(5): a = math.radians(186 - 24 * i); F.tube([(-14, -20, 62), (-14 + 30 * math.cos(a), -19, 62 + 34 * math.sin(a)), (-14 + 32 * math.cos(a), 0, 62 + 38 * math.sin(a)), (-14 + 30 * math.cos(a), 19, 62 + 34 * math.sin(a)), (-14, 20, 62)], 5.0, (c, '#ffd24a')[i % 2], 7, .5, side=(math.cos(a), 0, math.sin(a)))
def ball(F, p, r=5.5, col='#c8f03a', spin=0): F.blob((0, 0, 0), (r, r, r), col, 2, .02, Tr(*p) @ Ry(spin)); ring(F, (0, 0, 0), r * .99, r * .09, '#ffffff', 'x', Tr(*p) @ Ry(spin) @ Rz(30))
def poop(F, p, k=1.0):
    for r, z in ((5.2, 2), (3.8, 5.4), (2.3, 8.4)): ring(F, A3(p) + [0, 0, z * k], r * .62 * k, r * .52 * k, '#5a3a22', 'z', n=9); F.blob(A3(p) + [0, 0, z * k], (r * .7 * k,) * 3, '#5a3a22', 1)
    F.tube([A3(p) + [0, 0, 9 * k], A3(p) + [1.4 * k, 0, 13 * k]], (1.6 * k, .4 * k), '#5a3a22', 6)
def bag(F, p, full=1, col='#2e9a4a'): F.blob(A3(p) - [0, 0, 9], (5.5 * (.5 + .5 * full), 4.6 * (.5 + .5 * full), 7), col, 2, .08, seed=3); F.tube([A3(p) - [0, 0, 4], A3(p), A3(p) + [0, 0, 3]], (2.2, 1.0, 2.4), col, 7)
def couch(F, w=190, col='#2f6b4a'):
    """faces +x; seat top z 44, seat from x -30 to 34, back rest behind"""
    d = mix(col, '#0a1a14', .25); bx(F, (0, 0, 12), (78, w + 30, 24), d); F.tube([(0, -w / 2 + 8, 16), (0, 0, 15), (0, w / 2 - 8, 16)], (36, 37, 36), d, 10, .42, seed=1, side=(0, 0, 1), lump=.03)
    for i in (-1, 1): F.tube([(2, i * w / 4 - w / 4 + 14, 35), (3, i * w / 4, 36), (2, i * w / 4 + w / 4 - 14, 35)], (31, 33, 31), col, 10, .30, seed=3 + i, side=(0, 0, 1), lump=.03); F.tube([(-33, i * w / 4 - w / 4 + 14, 66), (-32, i * w / 4, 67), (-33, i * w / 4 + w / 4 - 14, 66)], (27, 29, 27), col, 10, .42, seed=5 + i, side=(1, 0, 0), lump=.03)
    for i in (-1, 1): F.tube([(-34, i * (w / 2 + 6), 40), (0, i * (w / 2 + 6), 42), (32, i * (w / 2 + 6), 40)], (19, 20, 18), d, 10, .62, seed=7 + i, lump=.03)
def bowl(F, p, col='#e0342e', food=1):
    p = A3(p); ring(F, p + [0, 0, 6.5], 11.5, 1.6, col, 'z'); F.tube([p + [0, 0, .5], p + [0, 0, 4], p + [0, 0, 6.5]], (13.5, 13, 11.8), col, 14, seed=2, lump=.02, ends=False, side=(1, 0, 0)); F.blob(p + [0, 0, 4.5], (11.2, 11.2, 1.2), mix(col, '#000000', .35), 2, 0)
    if food:
        r = np.random.RandomState(3)
        for i in range(26): a, q = r.uniform(0, 6.28), 8.5 * math.sqrt(r.rand()); F.blob(p + [q * math.cos(a), q * math.sin(a), 6.4 + 2.2 * (1 - q / 9)], (1.7, 1.4, 1.2), ('#e9b949', '#c98a3a', '#f2d98a')[i % 3], 1, .1, seed=i)
