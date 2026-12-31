"""PIGEON 09 cast and props (the dating app that is a food app). cm, z up. Things that stand face +x: put them with yaw -90 so they face the camera."""
from claybody import *; import clay, claybody
from clay import _lids, sm, cut, ell, cap, surf, seeds, grad, ss, lerp, noise, rotp, round_, ico, _HC, f32, L
from props import candle, cushion, pillow
from props5 import fork_, flower, tears, bird_tears, steam, suit, hanky
from props7 import _chest, plant
GOLD, RED, CREAM, WOOD, SILVER, INK = '#f0b428', '#e3172e', '#f3e3c0', '#7a4526', '#dfe5ee', '#17171c'
APP = '#ff4a2a'                                                              # colour of the app, the bag and the moped
def tone(a, b, w): return lerp(np.tile(L(a), (len(w), 1)), L(b), np.clip(w, 0, 1))
def seg(M, *q):
    m = np.eye(4) if M is None else M
    for x in q: m = m @ x
    return m
def basis(p, z, x=(1, 0, 0)):
    """matrix at p whose z axis points along z and x as near as possible to x"""
    z = unit(z); x = A3(x) - z * (z @ A3(x)); x = unit(x if np.linalg.norm(x) > .05 else np.cross((0, 1, 0), z)); m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, np.cross(z, x), z, p; return m
# ------------------------------------------------------------------ THE HAWK
KIND = dict(                                                                 # back, dark, chest, bars, head, cheek, brow
    hawk=('#8a5530', '#4f2f1c', '#f3e3c0', '#8f4a24', '#7d4a28', '#efd9ae', '#4a2a18'),
    eagle=('#4a3226', '#2a1c16', '#5a3e2e', '#3a281e', '#fbf8f2', '#ffffff', '#d9d2c4'),
    chick=('#b9a58c', '#8a745c', '#efe6d6', '#c9b79c', '#e9dfcd', '#fbf6ea', '#a8937a'))
def _hf(o=0, up=30, lo=-55, bw=0):
    def f(p, part=None):
        q = p.copy(); q[:, 1] = np.abs(q[:, 1]); d = sm(ell(q, (-.10, 0, .10), (1.18, .95, .86)), ell(q, (.55, 0, -.08), (.62, .58, .58)), .35); d = sm(d, cap(q, (-.2, 0, -.4), (-.45, 0, -1.7), .84, 1.02), .4)
        d = sm(d, cap(q, (1.08, .28, .36 + .13 * min(bw, 0) + .10 * max(bw, 0)), (.12, .95, .52 - .05 * bw), .16, .15), .10)      # the hard brow of a hawk
        a, b = _lids(q, (.58, .56, .14), .37, up, lo, 1.3, tw=38); d = sm(d, a, .12); d = np.maximum(d, -b); return (d, b, a) if part else d
    return f
def _hbeak(p, k):
    q = p.copy(); q[:, 1] = np.abs(q[:, 1])
    if k == 0:
        d = sm(cap(q, (.90, 0, .0), (1.30, 0, .03), .34, .27, .80), cap(q, (1.30, 0, .03), (1.62, 0, -.14), .26, .15, .74), .12); d = sm(d, cap(q, (1.62, 0, -.14), (1.64, 0, -.58), .15, .02, .7), .08)
        return np.maximum(d, -(q[:, 2] + .19 + .50 * ss(1.34, 1.54, q[:, 0])))
    d = cap(q, (.80, 0, -.25), (1.32, 0, -.28), .27, .11, .84); return np.maximum(d, q[:, 2] + .215)
def hawk_head(F, M, open=0, lid=.22, gaze=(0, 0), brow=0, pup=.42, st=.055, crest=0, kind='hawk', lash=1, cross=0):
    """hawk lady. open = beak 0..1, lid 0 wide .. 1 shut (.22 = cool), brow -1 angry .. 1 soft / sad, pup .25 pinpoint .. .75 in love, crest 0..1 = head feathers stand up, gaze -1..1 (left, up)"""
    K = KIND[kind]; up = 50 * (1 - lid) - 50 * lid; bq = round_(brow, 4) / 4; f = _hf(open, up, -55, bq); key = ('hk', kind, st, round_(up, .25), bq)
    if key not in _HC:
        v, t, n = surf(f, (-1.75, -1.65, -1.6), (1.7, 1.65, 1.35), st); d, b, a = f(v.astype(f32), 1); y = np.abs(v[:, 1]); c = tone(K[4], K[0], ss(.3, -.9, v[:, 2])) * (1 + .10 * noise(v, 5, 2))[:, None]
        c = lerp(c, L(K[5]), ss(-.10, -.34, v[:, 2]) * ss(.0, .35, v[:, 0]) * .95); c = lerp(c, L(K[6]), ss(.16, .07, np.abs(np.hypot(v[:, 0] - .56, (v[:, 2] + .52) * .45) - .02)) * ss(.35, .5, y) * (v[:, 2] < -.18) * .9)      # pale cheek, dark tear stripe
        c = lerp(c, L(K[5]), ss(-.7, -1.2, v[:, 2]) * ss(-.2, .4, v[:, 0])); rg = ss(.12, .02, a); c = lerp(c, L('#f2b63a'), .9 * rg * (v[:, 0] > .3)); c = lerp(c, L('#120c0a'), .95 * ss(.055, .012, np.abs(b)) * ss(.10, .02, a)); _HC[key] = (v, t, c)
    v, t, c = _HC[key]; F.add(v, t, c, 'skin', M)
    for s in (1, -1): F.eyeball((.58, s * .56, .14), .37, (.92, s * (.27 - .24 * cross) + .42 * gaze[0], .02 + .40 * gaze[1]), '#ffc400' if kind != 'chick' else '#ffb000', M, ir=.86, pr=pup, white='#f3e6d8')
    J = 32 * open; H = (.50, 0, -.20)
    for k in (0, 1):
        if ('hb', k) not in _HC: _HC['hb', k] = surf(lambda p: _hbeak(p, k), (.4, -.5, -.72), (2.1, .5, .5), .034)[:2]
        bv, bt = _HC['hb', k]; w = ss(1.24, 1.30, bv[:, 0] + .10 * np.abs(bv[:, 2]))
        if k == 0: cc = lerp(tone('#ffc21e', '#5a5560', w) if kind != 'eagle' else tone('#ffc21e', '#f0a80c', w), L('#1c1a20'), ss(1.42, 1.72, bv[:, 0] - .3 * bv[:, 2]) * (kind != 'eagle')); cc = lerp(cc, L('#c2566a'), ss(-.165, -.19, bv[:, 2]) * ss(1.5, 1.4, bv[:, 0]))
        else: cc = tone('#ffc21e', '#3a363e' if kind != 'eagle' else '#e09a10', ss(1.02, 1.12, bv[:, 0])); cc = lerp(cc, L('#c2566a'), ss(-.245, -.218, bv[:, 2]) * ss(1.45, 1.35, bv[:, 0])); bv = rotp(bv.astype(f32), H, -J)
        F.add(bv, bt, cc, 'horn', M)
    for s in (1, -1): F.blob((1.17, s * .235, .13), (.05, .03, .05), '#3a2410', 1, .02, M)                                                   # nostrils
    if open > .03: q = rotp(np.array([[.75, 0, -.22], [1.1, 0, -.19], [1.26, 0, -.20 + .1 * open]], f32), H, -J * .8); F.tube(q, (.14, .13, .04), '#e07488', 8, M=M, mat='wet', lump=0); g = rotp(np.array([[.72, 0, -.24]], f32), H, -J * .5)[0]; V, T_ = ico(2); F.add(V * (.30, .27, .06 + .28 * open) + g, T_, '#6e1f2c', 'skin', M)
    r = seeds(('hk', 'fe'), _hf(), (-1.75, -1.65, -1.6), (1.7, 1.65, 1.35), 9500, .09, lambda p: (_hf()(p.astype(f32), 1)[2] > .06) & (np.linalg.norm(p - [1.15, 0, -.05], axis=1) > .42)); y = np.abs(r[:, 1]); c = tone(K[4], K[0], ss(.3, -.9, r[:, 2])); c = lerp(c, L(K[5]), ss(-.10, -.34, r[:, 2] + .05 * np.random.RandomState(3).normal(0, 1, len(r))) * ss(.0, .35, r[:, 0]) * .95)
    c = lerp(c, L(K[6]), ss(.16, .07, np.abs(np.hypot(r[:, 0] - .56, (r[:, 2] + .52) * .45) - .02)) * ss(.35, .5, y) * (r[:, 2] < -.18) * .9); g = grad(_hf(), r, .01); F.strands(r, g * .22 + [-.75, 0, -.40], .12 + .17 * ss(.9, -.4, r[:, 0]), .055 + .03 * ss(.9, .2, r[:, 0]), c, M, bend=(-.1, 0, -.25), jit=.13, seg=2, cj=.16)
    for i in range(9): a = math.radians(-58 + 13 * (i % 5) - 46 * crest); y = .10 * (i - 4); l = .55 + .16 * (i % 3); b = np.array([-.62 - .08 * (i % 3), y, .62]); F.tube([b, b + [math.sin(a) * l * .5, y * .4, math.cos(a) * l * .5 + .05], b + [math.sin(a) * l - .10, y * .9, math.cos(a) * l]], (.10, .13, .02), (K[0], K[1], K[4])[i % 3], 5, .4, M, lump=.02, side=(0, 1, 0), seed=i)
    if lash:                                                                 # long lashes on the edge of the upper lid
        for s in (1, -1):
            for i in range(6): a = math.radians(-14 + 17 * i); e = math.radians(min(78, up + 10)); d = A3((math.cos(e) * math.cos(a + .35), s * math.cos(e) * math.sin(a + .35), math.sin(e))); p = A3((.58, s * .56, .14)) + .43 * d; F.tube([p, p + .10 * d + [0, 0, .04], p + .17 * d + [.02, 0, .13]], (.021, .017, .003), '#120c0a', 5, M=M, lump=0, seed=i)
def feather9(F, M, l, w, col, tip=None, seed=1):
    """one flat broad feather: root at 0, grows along +z of M, flat side = x"""
    F.tube([(0, 0, 0), (0, 0, l * .35), (.4, 0, l * .75), (1.2, 0, l * .92)], (w * .55, w, w * .92, w * .45), col, 7, .30, M, side=(1, 0, 0), seed=seed, lump=.05); tip is not None and F.tube([(.3, 0, l * .66), (.7, 0, l * .80)], (w * 1.03, w * .94), tip, 7, .34, M, side=(1, 0, 0), seed=seed, lump=0, ends=False)
def hawk(F, s=1.0, hip=(0, 0, 50), lean=0, twist=0, roll=0, head=(0, 0, 0), hx=(0, 0), hands=(None, None), tool=((0, 0, 1), (0, 0, 1)), feet=((14, 13, 0), (14, -13, 0)), gown=1, puff=1.0, kind='hawk', pearls=1, hoops=1, rose=1, legs=1, spread=None, st=.055, hk=1.0, **face):
    """the hawk lady, big as a person: sits (hip z 50) or stands (hip z 58). hands = points her wing tips hold (cm, her space before s) or None = wing folded; tool = direction the thing in that wing points up to.
    spread = (a, a) = both wings open, degrees above level (then no hands). feet = soles. gown = red satin dress, pearls, hoops (earrings), rose (flower on her head). kind = hawk | eagle | chick; hk = head size.
    Returns body, head, hold (matrices: z = along the tool, x = along the wing), face (same place, x = her front: M= for knife / fork_ so their flat side shows), neck (point), chest (point for a bib)"""
    K = KIND[kind]; TIP = mix(K[0], K[2], .45); S = Sc(s); B = S @ Tr(*hip) @ Rz(twist) @ Rx(roll) @ Ry(lean); BI = np.linalg.inv(S) @ B; q = np.random.RandomState(4)
    def skin(v):
        x, y, z = v[:, 0], v[:, 1], v[:, 2]; fr = ss(.12, .34, x - .10 * np.abs(y)); bar = ss(.35, .75, np.sin(z * 26 + 2.2 * np.cos(y * 9)) * np.cos(y * 17 + (np.floor(z * 4.1) % 2) * 1.57)); c = lerp(tone(K[0], K[1], .5 + .5 * np.sin(z * 15 + y * 4) * .5), L(K[2]), fr); c = lerp(c, L(K[3]), .85 * bar * fr)
        if gown: c = lerp(c, L('#d3102c'), ss(.02, -.02, z - (.20 + .16 * np.cos(y * 5.2) * (x > 0) - .16 * (x < 0))))
        return c
    F.blob((0, 0, 33), (23 * puff, 27 * puff, 41), skin, 4, .012, B, seed=2); gown and F.blob((-1, 0, 5), (25.5 * puff, 28.5 * puff, 22), '#d3102c', 3, .02, B, seed=6)
    if gown: F.tube([(24.2 * puff * math.cos(a) - .5, 27.6 * puff * math.sin(a), 41.4 + 5.2 * math.cos(a * 2) * (math.cos(a) > 0)) for a in np.linspace(0, 2 * math.pi, 37)], 1.5, '#ff3a4e', 7, M=B, lump=.05, ends=False, side=(0, 0, 1))
    if gown and hip[2] > 55:                                                 # long skirt when she stands
        a = np.linspace(0, 2 * math.pi, 57)[:-1]; V, T_ = [], []; c0 = ap(BI, (0, 0, 8))
        for g, (rr, z) in enumerate(((26.5, c0[2] + 9), (29.5, c0[2] - 10), (31, 34), (38, 12))): V += [(c0[0] * (1 - g / 3) + (feet[0][0] + feet[1][0]) / 2 * .35 * g / 3 + (rr + 1.1 * g * math.sin(9 * q_)) * math.cos(q_), c0[1] * (1 - g / 3) + (rr * 1.06 + 1.1 * g * math.sin(9 * q_)) * math.sin(q_), z) for q_ in a]
        for g in range(3): T_ += [t for i in range(56) for j in [(i + 1) % 56] for t in ((g * 56 + i, (g + 1) * 56 + i, g * 56 + j), (g * 56 + j, (g + 1) * 56 + i, (g + 1) * 56 + j))]
        F.add(V, T_, '#d3102c', 'clay', S, seed=9, jit=.03)
    if legs:
        for i, f in enumerate(feet):
            sg = 1 if i == 0 else -1; f = A3(f); h = ap(BI, (4, 13 * sg, 2)); k, a = ik(h, f + [0, 0, 5], 27, 26, (1, .1 * sg, .5)); F.tube([h, (h + k) / 2, k, k * .55 + a * .45], (12.5, 12, 9, 5.2), K[0] if not gown else '#d3102c', 9, M=S, seed=i); F.tube([k * .5 + a * .5, a], (4.0, 3.6), '#f0b428', 8, M=S, seed=i)
            for an, l in ((-30, 13), (0, 15), (30, 13), (180, 8)): d = A3((math.cos(math.radians(an)), math.sin(math.radians(an)), 0)); F.tube([a - [0, 0, 1], f + d * l * .6 + [0, 0, 2.6], f + d * l + [0, 0, 1.6]], (3.4, 2.7, 1.9), '#f0b428', 7, M=S, seed=i, lump=.08); F.tube([f + d * l + [0, 0, 1.8], f + d * (l + 4) + [0, 0, 1.6], f + d * (l + 6) + [0, 0, -.2]], (1.5, 1.0, .1), INK, 6, M=S, mat='horn', lump=0)
    for i in range(5): y = (i - 2) * 6; m = B @ Tr(-19, y * .6, 2) @ Rz(-y * .9) @ Ry(-(158 - 3 * abs(i - 2))); feather9(F, m, 44, 6.4, K[0] if i % 2 else K[1], K[2] if kind != 'eagle' else '#ffffff', i)
    hold, face_ = [], []
    for i, sg in enumerate((1, -1)):
        sh = A3((-1, 23.5 * puff * sg, 57))
        if spread is not None:
            a = math.radians(spread[i]); a2 = a * .6 + math.radians(6); r0 = sh; r1 = r0 + 40 * A3((.05, sg * math.cos(a), math.sin(a))); r2 = r1 + 46 * A3((-.12, sg * math.cos(a2), math.sin(a2))); F.tube([r0, r1, r2], (10, 8, 4), K[0], 9, .8, B, seed=4)
            for j in range(12): u = j / 11; b_ = r0 + (r1 - r0) * min(1, u * 2) if u < .5 else r1 + (r2 - r1) * (u * 2 - 1); dn = unit(A3((-.10, 0, -1)) * (1 - u ** 2) + unit(r2 - r1) * u ** 1.5 + [0, 0, .15 * u]); feather9(F, B @ basis(b_, dn), 38 + 16 * u, 6.2, (K[0], K[1])[j % 2], TIP, j)
            for j in range(9): u = (j + .5) / 9; b_ = r0 + (r1 - r0) * min(1, u * 2) if u < .5 else r1 + (r2 - r1) * (u * 2 - 1); dn = unit(A3((-.10, 0, -1)) * (1 - u ** 2) + unit(r2 - r1) * u ** 1.5); feather9(F, B @ Tr(1.6, 0, 0) @ basis(b_, dn), 20 + 8 * u, 5.6, K[3] if j % 2 else K[0], None, j)
            hold.append(B @ basis(r2, r2 - r1))
        elif hands[i] is None:
            m = B @ Tr(-3, 24.5 * puff * sg, 38) @ Rz(5 * sg) @ Rx(-7 * sg); F.blob((0, 0, 4), (15, 7.5, 24), K[0], 3, .03, m, seed=5)
            for r_ in range(3):
                for j in range(5 - r_): feather9(F, m @ Tr(8.5 - 5.0 * j - 1.5 * r_, (5.0 - .9 * r_) * sg, 8 - 11 * r_) @ Rz(90 * sg) @ Ry(0) @ Rx(180 + 9 * (j - 1) * sg), 19 + 11 * r_, 4.3, (K[3], K[0], K[1])[r_] if j % 2 else K[0], TIP if r_ == 2 else None, j + 5 * r_)
            hold.append(m @ Tr(0, 0, -20))
        else:
            tg = A3(hands[i]); g = ap(np.linalg.inv(BI), tg); el, w = ik(sh, g, 34, 36, (-.45, .85 * sg, -.55)); d = unit(w - el); F.tube([sh, (sh + el) / 2 + [0, 1.5 * sg, 0], el], (10.5, 10, 8.2), K[0], 10, M=B, seed=4, lump=.04); F.tube([el, (el + w) / 2, w - d * 4], (8.2, 7.0, 4.8), K[0], 10, M=B, seed=5, lump=.04)
            for j in range(8): u = j / 7; b_ = el + (w - el) * (.05 + .72 * u); b0 = sh + (el - sh) * (.45 + .5 * u); dn = unit(A3((-.35, .10 * sg, -1)) + d * .45 * u); feather9(F, B @ basis(b_, dn), 21 + 7 * u, 5.0, (K[0], K[1])[j % 2], TIP, j); j % 2 and feather9(F, B @ basis(b0, dn), 20, 5.4, K[3], None, j)
            z = unit(np.linalg.inv(BI)[:3, :3] @ A3(tool[i])); HW = basis(w, z, d); hold.append(B @ HW); face_.append(B @ basis(w, z))                        # feather fingers close round the handle
            for j in range(4): zz = 4.2 - 2.8 * j; a = w - d * 6 + z * zz * .6; o = np.cross(z, d) * sg; F.tube([a, w - d * .5 + z * zz + o * 2.9, w + d * 2.9 + z * (zz - .2) + o * .6, w + d * 1.6 + z * (zz - .5) - o * 2.6], (3.0, 2.5, 2.1, 1.0), (K[1], K[0])[j % 2], 7, M=B, seed=j, lump=.05)
            F.tube([w - d * 6, w - d * 1.0 - o * 2.7 + z * 1.0, w + d * 2.0 - o * 2.9 + z * 2.6], (3.0, 2.4, 1.1), K[3], 7, M=B, seed=7, lump=.05)
    n0 = ap(BI, (1, 0, 62)); hc = ap(BI, (9 + hx[0], 0, 97 + hx[1])); HM = S @ Tr(*hc) @ Rz(twist + head[0]) @ Ry(head[1]) @ Rx(head[2]) @ Sc(22 * hk); e = ap(np.linalg.inv(S) @ HM, (-.32, 0, -1.25)); F.tube([n0, (n0 + e) / 2, e], (22 * puff, 20.5, 20.5 * hk), K[2] if kind != 'eagle' else K[4], 14, M=S, seed=6, lump=.03); F.tube([n0 + [-7, 0, 0], (n0 + e) / 2 + [-6, 0, 0], e + [-3.5, 0, 0]], (21 * puff, 18.5, 18.5 * hk), K[0] if kind != 'eagle' else K[4], 14, M=S, seed=6, lump=.03)
    r = q.rand(420, 2); u = r[:, 1]; a = (r[:, 0] - .5) * 2.6; ce = n0 * (1 - u[:, None]) + e * u[:, None]; F.strands(ce + np.stack([np.cos(a) * 20.6, np.sin(a) * 20.6, 0 * a], 1), np.stack([np.cos(a) * .3, np.sin(a) * .3, -1 + 0 * a], 1), 8.5, 3.0, K[2] if kind != 'eagle' else K[4], S, bend=(0, 0, -.2), jit=.12, seg=2, cj=.12)
    hawk_head(F, HM, st=st, kind=kind, **face); nk = n0 * .62 + e * .38; ax = unit(e - n0)
    if pearls:
        for j in range(26): a = 2 * math.pi * j / 26; p = nk + A3((math.cos(a) * 23.6, math.sin(a) * 23.0, -4.5 * math.cos(a) - 1)); F.blob(p, (2.05,) * 3, '#fffaf2', 2, .01, S, seed=j, mat='horn')
    if hoops: [ring(F, (-.02, 1.06 * sg, -.62), .24, .045, GOLD, 'y', HM) for sg in (1, -1)]
    if rose:
        c = A3((-.12, .62, .90)); [F.blob(c + [.16 * math.cos(a), .16 * math.sin(a) * .8, .10 * math.sin(a * 2)], (.19, .17, .13), RED if j % 2 else '#ff4f63', 2, .06, HM, seed=j) for j, a in enumerate(np.linspace(0, 2 * math.pi, 7)[:-1])]; F.blob(c + [0, .04, .07], (.13, .13, .12), '#a80f22', 2, .06, HM)
    return dict(body=B, head=HM, hold=hold, face=face_, neck=ap(S, nk), chest=ap(B, (24 * puff, 0, 52)))
def bib(F, o, col='#ffffff'):
    """white napkin round her neck (o = what hawk() returned); the fork-and-knife badge in red on it"""
    B = o['body']; P = [(24.5, 60, 14), (27.2, 50, 19), (26.6, 36, 21), (25.6, 22, 19)]; V, T_ = [], []; n = 11
    for i in range(9):
        u = i / 8; x = np.interp(u, (0, .33, .7, 1), (23.5, 26.6, 26.6, 25.4)); z = 62 - 42 * u; w = np.interp(u, (0, .25, .8, 1), (15, 20, 21, 14))
        for j in range(n): y = w * (2 * j / (n - 1) - 1); V.append((x - .016 * y * y + .7 * math.sin(j * 1.9 + i), y, z - (3.5 * (abs(y) / w) ** 2 if i < 8 else -3 * (abs(y) / w) ** 2)))
    for i in range(8):
        for j in range(n - 1): a = i * n + j; T_ += [(a, a + n, a + 1), (a + 1, a + n, a + n + 1)]
    F.add(V, T_, col, 'clay', B, seed=2); F.add(V, [t[::-1] for t in T_], col, 'clay', B, seed=2)
    for s in (1, -1): F.tube([(22, 14 * s, 61), (8, 22 * s, 66), (-14, 18 * s, 69), (-24, 4 * s, 70)], 1.9, col, 7, .7, B, seed=3, side=(0, 0, 1))
    icon(F, B @ Tr(27.6, 0, 40), 8.5, RED)
# ------------------------------------------------------------------ on our birds
def bowtie(F, o, col=RED, k=1.0):
    """the hero's date bow tie on the front of his collar (o = what pigeon() returned)"""
    m = o['body'] @ Tr(_chest(0, 17) + 5.4, 0, 17) @ Ry(-24) @ Sc(k); [F.tube([(0, 1.0 * s, 0), (.6, 6.0 * s, .3), (.4, 10.4 * s, .3)], (2.2, 4.6, 5.6), col, 8, .42, m, seed=3, lump=.04, side=(1, 0, 0)) for s in (1, -1)]; F.blob((1.0, 0, 0), (2.4, 2.5, 3.0), mix(col, '#000000', .22), 2, .03, m)
DENISE, KEVIN = (1.85, .92, 1.02), (2.1, 1.15, .50)                            # cast= for put
def bonnet(F, HM, col='#ff4f9a', hoop=1):
    """Denise: pink satin bonnet, gold band and hoop, lashes (HM = o['head'])"""
    F.blob((-.38, 0, .42), (1.12, 1.12, .98), col, 3, .035, HM @ Ry(-14), seed=6); F.tube([(.62 * math.cos(a) - .08 + .10, 1.02 * math.sin(a), .30 + .52 * math.cos(a)) for a in np.linspace(-1.9, 1.9, 21)], .085, GOLD, 7, M=HM, lump=0, side=(0, 0, 1), mat='horn'); [F.blob((-.45 + .5 * math.cos(a), .75 * math.sin(a), 1.10 - .1 * abs(math.sin(a))), (.10, .10, .05), '#ffe9f3', 1, .02, HM) for a in (0, 1.4, 2.9, 4.4)]
    hoop and [ring(F, (-.05, 1.02 * s, -.66), .24, .045, GOLD, 'y', HM) for s in (1, -1)]
    for s in (1, -1):
        for i in range(4): a = math.radians(4 + 19 * i); d = A3((math.cos(a + .5) * .75, s * math.sin(a + .5), .55)); p = A3((.50, s * .60, .16)) + .38 * unit(d); F.tube([p, p + .10 * unit(d) + [0, 0, .04], p + .17 * unit(d) + [0, 0, .14]], (.028, .022, .004), '#120c0a', 5, M=HM, lump=0)
def helmet(F, HM, visor=1, col=APP, lift=0):
    """closed moped helmet over a pigeon's head (HM = o['head']); hides the whole head and beak. visor 0..1 = black glass (1) or see-through hole left out (0 = no glass). lift = head units up"""
    m = HM @ Tr(.42, 0, .10 + lift)
    def c(v): a = np.abs(np.arctan2(v[:, 1], v[:, 0])); w = ss(1.10, 1.02, a) * ss(-.30, -.24, v[:, 2]) * ss(.44, .38, v[:, 2]); q = tone(col, '#ffffff', ss(.10, .06, np.abs(v[:, 1])) * (v[:, 2] > .3)); q = lerp(q, L('#0d0e14'), w); return lerp(q, L('#17171c'), ss(-.60, -.66, v[:, 2]))      # dark inside, seen from below
    F.blob((0, 0, 0), (2.02, 1.52, 1.56), c, 5, .003, m, seed=2, mat='horn'); F.tube([(1.62 * math.cos(a), 1.22 * math.sin(a), -1.02) for a in np.linspace(0, 2 * math.pi, 29)], .16, '#23242e', 8, M=m, lump=0, ends=False, side=(0, 0, 1)); return m
# ------------------------------------------------------------------ the other matches
def duck(F, s=.5, lie=1, head=(0, 0, 0), open=0, lid=.45, wink=0, kick=0, gaze=(0, 0)):
    """white duck lady. lie=1: on her side along y, head at +y end propped on a wing, front to +x (yaw -90 = to the camera); lie=0 stands, faces +x"""
    W, O = '#fbf9f4', '#ff9a1e'; S = Sc(s); B = S @ (Tr(0, 0, 21) @ Rz(90) if lie else Tr(0, 0, 40)); F.blob((0, 0, 0), (40, 20, 21), W, 3, .02, B, seed=2); F.blob((-34, 0, 9), (15, 12, 9), W, 2, .05, B, seed=3); F.tube([(-42, 0, 12), (-50, 0, 20), (-45, 0, 26)], (5, 4, 2), W, 7, M=B)
    m = B @ Tr(-6, (-17 if lie else 17), 5); [F.tube([(12 - 7 * j, -2, 4 - 3 * j), (-8 - 6 * j, -4, 1 - 3 * j), (-26 - 5 * j, -2, 3 - 3 * j)], (7, 6.5, 2), ('#ffffff', '#ece8de', W)[j], 8, .5, m, seed=j) for j in range(3)]
    for i, sg in enumerate((1, -1)):
        if lie: h = A3((-20, -6 + 4 * i, -8 + 10 * i)); f = h + [-24 + 6 * i, -12, -4 + 14 * i + 10 * math.sin(kick + i * 1.6)]
        else: h = A3((0, 8 * sg, -16)); f = A3((4, 9 * sg, -38))
        F.tube([h, (h + f) / 2, f], (4.4, 3.0, 2.6), O, 7, M=B, seed=i)
        for a in (-34, 0, 34): a = math.radians(a); d = A3((math.cos(a), math.sin(a), 0)) if not lie else A3((-.35, -.5 * math.cos(a), math.sin(a) + .5)); F.tube([f, f + d * 13], (2.4, 1.6), O, 6, M=B, seed=i)
        if lie: V = [f] + [f + 12.4 * A3((-.35, -.5 * math.cos(a), math.sin(a) + .5)) for a in (-.59, -.2, .2, .59)]; F.add(V, [(0, i_ + 1, i_ + 2) for i_ in range(3)] + [(0, i_ + 2, i_ + 1) for i_ in range(3)], O, 'clay', B)
    hc = ap(np.linalg.inv(S) @ B, (44, -4, 40) if lie else (34, 0, 46)); HM = S @ Tr(*hc) @ Rz(head[0]) @ Ry(head[1]) @ Rx(head[2]) @ Sc(15.5); n0 = ap(np.linalg.inv(S) @ B, (27, 0, 6)); e = ap(np.linalg.inv(S) @ HM, (-.2, 0, -.7)); F.tube([n0, (n0 + e) / 2 + (0, 3 * lie, 2), e], (15, 10.5, 9.5), W, 11, M=S, seed=5, lump=.03)
    f = lambda p: sm(ell(p, (0, 0, .05), (1.10, .92, .95)), ell(p, (.45, 0, -.12), (.66, .60, .52)), .3); ('dk' in _HC) or _HC.update(dk=surf(f, (-1.4, -1.2, -1.2), (1.4, 1.2, 1.3), .06)[:2]); F.add(*_HC['dk'], W, 'skin', HM)
    for i, sg in enumerate((1, -1)):
        l = max(lid, 1 if (wink and i == 0) else lid * (1 - 0 * wink)); l = lid + (1 - lid) * (wink if i == 0 else 0); c = A3((.62, .56 * sg, .22)); F.eyeball(c, .30, (.74, .62 * sg + .25 * gaze[0], .1 + .3 * gaze[1]), '#3f7fd0', HM, ir=.80, pr=.42); v, t = ico(3); u = v[v[:, 2] > -9]; cut_ = v[t].mean(1)[:, 2] > (.86 - 1.5 * l); F.add(v * .335 + c, t[cut_], '#ff8fb8', 'skin', HM)
        for j in range(4): a = math.radians(-20 + 30 * j); zz = (.86 - 1.5 * l); r_ = math.sqrt(max(.02, 1 - zz * zz)); d = A3((math.cos(a + .55) * r_, sg * math.sin(a + .55) * r_, zz)); p = c + .345 * d; F.tube([p, p + .16 * d + [.02, 0, .10 - .16 * (l > .8)]], (.03, .006), '#120c0a', 5, M=HM, lump=0)
        F.blob((.70, .70 * sg, -.20), (.10, .15, .11), '#ffb3c8', 2, .02, HM)
    F.tube([(.85, 0, -.06), (1.35, 0, -.02), (1.85, 0, -.06), (2.05, 0, -.05)], (.36, .36, .46, .34), O, 12, .42, HM, side=(0, 0, 1), lump=.01, mat='horn'); J = 24 * open; q = [rotp(np.array([p], f32), (.7, 0, -.2), -J)[0] for p in ((.85, 0, -.26), (1.35, 0, -.27), (1.82, 0, -.28))]; F.tube(q, (.32, .32, .38), '#e8780c', 12, .30, HM, side=(0, 0, 1), lump=.01, mat='horn')
    if lie: a, b, c = A3((20, -12, 10)), A3((30, -22, -14)), A3((41, -14, 22)); F.tube([a, b, c], (6.5, 6, 4.5), W, 9, .7, B, seed=8); [F.tube([c, c + [5, 3 - 3 * j, 7 + j]], (3.0, 1.4), '#ece8de', 6, .5, B, seed=j) for j in range(3)]
    return dict(body=B, head=HM)
def lettuce(F, r=60, n=15, seed=1):
    """bed of big curly lettuce leaves, flat, middle at 0"""
    q = np.random.RandomState(seed)
    for i in range(n):
        a = 2.4 * i; d = r * (.25 + .75 * ((i + .5) / n) ** .6); w = r * q.uniform(.38, .52); m = Tr(d * .62 * math.cos(a), d * math.sin(a), 1 + .32 * (n - i)) @ Rz(math.degrees(a)) @ Ry(-q.uniform(6, 20)); V, T_, C = [(0, 0, 0)], [], [0]; k = 22
        for ring_, (rr, h) in enumerate(((.5, .5), (.85, 3), (1.0, 8))):
            for j in range(k): b = 2 * math.pi * j / k; f = 1 + .05 * ring_ * math.sin(7 * b + i); V.append((w * rr * f * math.cos(b), w * rr * f * math.sin(b) * .8, h * .5 + ring_ * 1.6 * math.sin(6 * b + 2 * i + ring_))); C.append(ring_ / 2)
        for j in range(k):
            b = (j + 1) % k; T_.append((0, 1 + j, 1 + b))
            for g in (0, 1): o = 1 + g * k; T_ += [(o + j, o + k + j, o + b), (o + b, o + k + j, o + k + b)]
        F.add(V, T_ + [t[::-1] for t in T_], tone('#dff0a0', ('#4fae3a', '#6cc448', '#3f9a38')[i % 3], np.array(C)), 'clay', m, seed=i, jit=.09)
def orange(F, p, r=9, M=None, seed=1):
    """a slice of orange, flat side +x"""
    m = seg(M, Tr(*p)); F.tube([(-1.1, 0, 0), (1.1, 0, 0)], r, '#ff8a14', 20, M=m, lump=0, ends=False); F.tube([(1.0, 0, 0), (1.3, 0, 0)], r * .92, '#fff0cf', 20, M=m, lump=0, ends=False)
    for i in range(8): a = i * math.pi / 4 + .2; b = lambda q, x: (1.7, r * q * math.cos(a + x), r * q * math.sin(a + x)); F.add([b(.10, 0), b(.80, -.30), b(.86, 0), b(.80, .30)], [(0, 1, 2), (0, 2, 3)], '#ffa62e', 'wet', m)
def plank(F, M=None, bat=0):
    """the wooden match: chopping board that stands, faces +x, 34 wide 56 high, foot at z 0. Two knots = eyes, a crack = calm mouth. bat is ignored: she never blinks"""
    m = seg(M); g = '#c98f52'; n = 40; out = []
    for i in range(n): a = 2 * math.pi * i / n; e = .32; out.append((17 * math.copysign(abs(math.cos(a)) ** e, math.cos(a)), 21 + 21 * math.copysign(abs(math.sin(a)) ** e, math.sin(a))))
    V = [(x, y, z) for x in (-2, 2) for y, z in out] + [(-2, 0, 21), (2, 0, 21)]; T_ = [t for i in range(n) for j in [(i + 1) % n] for t in ((i, j, n + i), (j, n + j, n + i), (2 * n, j, i), (2 * n + 1, n + i, n + j))]; F.add(V, T_, g, 'clay', m, jit=.02)
    ring(F, (0, 0, 49.5), 4.6, 2.1, g, 'x', m, n=20); q = np.random.RandomState(3)
    for i in range(9): y = -14 + 3.5 * i + q.uniform(-.6, .6); w = .9 * math.sin(i * 1.7); F.tube([(2.02, y, 2.5), (2.05, y + w, 14), (2.05, y - w * .5, 28), (2.02, y + w * .4, 39.5)], (.16, .34, .28, .14), '#a46a34', 5, .4, m, side=(1, 0, 0), lump=0)
    for s in (1, -1): F.blob((2.0, 6.6 * s, 27), (.55, 3.5, 3.1), '#8a5226', 3, .03, m); F.blob((2.3, 6.6 * s, 27), (.5, 2.3, 2.0), '#5a3216', 3, .03, m); F.blob((2.6, 6.6 * s + .3, 27.2), (.4, 1.1, 1.0), '#2a1608', 2, .03, m); F.blob((2.95, 6.6 * s + .9, 28.0), (.15, .35, .35), '#ffffff', 1, 0, m)
    F.tube([(2.1, -5.2, 15.4), (2.2, -2, 14.6), (2.2, 2.2, 14.7), (2.1, 5.4, 15.8)], (.2, .5, .5, .2), '#3a200e', 6, .6, m, side=(1, 0, 0), lump=.05)
# ------------------------------------------------------------------ the app
def icon(F, M=None, r=8, disc=APP):
    """THE clue: fork and knife in white on a round badge, flat, faces +x"""
    m = seg(M) @ Sc(r / 8); F.tube([(-.5, 0, 0), (.5, 0, 0)], 8, disc, 28, M=m, lump=0, ends=False, mat='horn')
    w = '#ffffff'; F.tube([(.9, 2.7, -5), (.9, 2.7, .6)], .62, w, 6, .5, m, side=(1, 0, 0), lump=0); F.tube([(.9, 2.7, .2), (.9, 2.7, 1.6)], (1.0, 1.75), w, 8, .3, m, side=(1, 0, 0), lump=0); [F.tube([(.9, 2.7 + y, 1.4), (.9, 2.7 + y, 4.8)], .40, w, 5, .5, m, side=(1, 0, 0), lump=0) for y in (-1.35, 0, 1.35)]
    F.tube([(.9, -2.7, -5), (.9, -2.7, -.6)], .70, w, 6, .5, m, side=(1, 0, 0), lump=0); F.tube([(.9, -2.9, -.6), (.9, -2.9, 2.4), (.9, -2.4, 4.8)], (1.25, 1.35, .5), w, 8, .3, m, side=(1, 0, 0), lump=0)
def heart(F, M=None, r=8, col=RED, mat='horn'):
    m = seg(M) @ Sc(r / 8); [F.blob((0, 3.4 * s, 2.2), (2.6, 4.7, 4.5), col, 3, .01, m, mat=mat) for s in (1, -1)]; F.tube([(0, 0, 2.6), (0, 0, -2), (0, 0, -7.0)], (6.2, 4.6, .4), col, 14, .40, m, side=(1, 0, 0), lump=0, mat=mat)
def cross_(F, M=None, r=8, col='#8a93a8'):
    m = seg(M) @ Sc(r / 8); [bx(F, (0 + .02 * i, 0, 0), (2.2, 3.0, 14), col, m @ Rx(45 + 90 * i), mat='horn') for i in (0, 1)]
def cell(F, M=None, w=92, h=164, bg='#ff9cc0', deep=34, bar=1, btn=1, frame=INK, press=0):
    """GIANT phone that stands at z 0, faces +x. Its screen is a room `deep` cm deep: put people and things inside (y -w/2..w/2, z 22..h-20, x -deep..0). Fork-and-knife badge on top, buttons cross (left of the picture: +y... seen with yaw -90) and heart below"""
    m = seg(M); t = 5; bx(F, (0, w / 2 + t / 2, h / 2), (9, t, h), frame, m, mat='horn'); bx(F, (0, -w / 2 - t / 2, h / 2), (9, t, h), frame, m, mat='horn'); bx(F, (0, 0, h - 3.5), (9, w, 7), frame, m, mat='horn'); bx(F, (0, 0, 3.5), (9, w, 7), frame, m, mat='horn')
    z0, z1 = 7, h - 7; bx(F, (-deep - 1, 0, h / 2), (2, w + 4, h - 8), bg, m); [bx(F, (-deep / 2 - 2.4, s * (w / 2 + 1), h / 2), (deep - 4.4, 2, h - 14), mix(bg, '#ffffff', .12), m) for s in (1, -1)]; bx(F, (-deep / 2 - 2.4, 0, z1 + 1), (deep - 4.4, w, 2), mix(bg, '#ffffff', .2), m); bx(F, (-deep / 2 - 2.4, 0, z0 - 1), (deep - 4.4, w, 2), mix(bg, '#ffffff', .3), m)
    if bar: bx(F, (1.0, 0, h - 15), (4, w - .4, 16), '#ffffff', m, mat='horn'); icon(F, m @ Tr(3.6, 0, h - 15), 6.6); [F.tube([(3.2, y - 5, h - 15), (3.2, y + 5, h - 15)], 1.3, '#c9ced8', 7, .6, m, side=(1, 0, 0), lump=0) for y in (-w * .36, w * .36)]
    if btn: bx(F, (1.0, 0, 16), (4, w - .4, 18), '#ffffff', m, mat='horn'); cross_(F, m @ Tr(4.4, -w * .24, 16), 5.4); heart(F, m @ Tr(4.0 - 2 * press, w * .24, 15.6) @ Sc(1 - .15 * press), 7.4)
def fone(F, M=None, k=1.0, on='#ff9cc0', pic=None, glow=0):
    """phone to hold: 9 wide (y) 18 high (z), middle at 0, screen +x, badge on the back too. pic = 'hero' | 'bell' | None"""
    m = seg(M) @ Sc(k); bx(F, (0, 0, 0), (1.0, 9.4, 18.6), INK, m, mat='horn'); bx(F, (.62, 0, 0), (.3, 8.4, 17.0), on, m, mat='glow' if glow else 'horn'); icon(F, m @ Tr(.95, 0, 6.3), 1.5); icon(F, m @ Tr(-.8, 0, 3.0) @ Rz(180), 3.0); heart(F, m @ Tr(.9, 2, -6), 1.3); cross_(F, m @ Tr(.9, -2, -6), 1.1)
    if pic == 'hero': F.blob((.7, 0, -.8), (.5, 2.6, 2.6), '#8493bd', 3, .02, m); F.blob((1.0, .9, -.3), (.3, .7, .7), '#ff7a12', 2, 0, m); F.tube([(1.1, -.6, -.8), (1.2, -2.4, -1.2)], (.6, .1), '#575060', 6, .5, m, side=(1, 0, 0)); F.tube([(.7, 0, -3), (.7, 0, -4)], 1.9, '#22a07f', 9, .3, m, side=(1, 0, 0))
    if pic == 'bell': F.tube([(1, 0, 1.6), (1, 0, -.4), (1, 0, -1.6)], (1.2, 1.9, 2.8), '#ffffff', 12, .3, m, side=(1, 0, 0), lump=0); F.blob((1.1, 0, -2.6), (.4, .8, .8), '#ffffff', 2, 0, m)
def dbag(F, M=None, flap=0, k=1.0, col=APP):
    """delivery bag, open cube 54 x 54 x 50, foot at z 0, badge on +x, silver inside. flap = lid degrees open (hinge at the back)"""
    m = seg(M) @ Sc(k); D = mix(col, '#000000', .14); w = 27
    bx(F, (0, 0, 1), (54, 54, 2), D, m); [bx(F, ((w - 1) * s, 0, 26), (2, 54, 48), col, m) for s in (1, -1)]; [bx(F, (0, (w - 1) * s, 26), (50, 2, 48), D, m) for s in (1, -1)]
    [bx(F, ((w - 2.4) * s, 0, 25), (.8, 49, 45), SILVER, m, mat='horn') for s in (1, -1)]; [bx(F, (0, (w - 2.4) * s, 25), (48, .8, 45), SILVER, m, mat='horn') for s in (1, -1)]
    H = m @ Tr(-w, 0, 51.2) @ Ry(-flap); bx(F, (w, 0, 1.4), (55.5, 55.5, 2.4), D, H); bx(F, (w, 0, -.2), (48, 48, .7), SILVER, H, mat='horn')
    q = m @ Tr(w + .7, 0, 27); F.tube([(-.5, 0, 0), (.3, 0, 0)], 15, '#ffffff', 30, M=q, lump=0, ends=False); icon(F, q @ Tr(.9, 0, 0), 12.6); [F.tube([(w + .6, y, 48), (w + .8, y, 4)], 1.0, '#2a2a30', 5, .6, m, side=(1, 0, 0), lump=0) for y in (-21, 21)]
def moped(F, spin=0, steer=0, box=1, flap=0, light=1, col=APP):
    """moped for a pigeon (s .5): 92 long, wheels at x +-31, seat top z 36 at x -10, faces +x, box on the back = dbag"""
    for x in (31, -31):
        ring(F, (x, 0, 11), 8.6, 2.9, INK, 'y', n=22); F.tube([(x, -1.8, 11), (x, 1.8, 11)], 5.2, '#c9ced8', 14, lump=0, ends=False, mat='horn'); [F.tube([(x + 5 * math.cos(spin + a), s * 2.0, 11 + 5 * math.sin(spin + a)), (x, s * 2.0, 11)], .7, '#8a93a8', 5, lump=0) for a in (0, 2.1, 4.2) for s in (1, -1)]
    F.tube([(33, 0, 19), (24, 0, 21), (20, 0, 14)], (4.6, 5.6, 4), col, 10, .8, seed=2, mat='horn', lump=.01); F.tube([(22, 0, 13), (6, 0, 11), (-8, 0, 12)], (7, 8.5, 8), col, 10, .45, seed=3, mat='horn', lump=.01, side=(0, 0, 1)); F.tube([(-6, 0, 17), (-20, 0, 21), (-37, 0, 22)], (8, 11, 6), col, 12, .8, seed=4, mat='horn', lump=.01)
    F.tube([(-2, 0, 32.5), (-14, 0, 33), (-28, 0, 32.5)], (6, 7.6, 6), '#2a1c16', 10, .42, seed=5, side=(0, 0, 1), lump=.02); F.tube([(-16, 0, 20), (-16, 0, 31)], 7, col, 10, lump=0, mat='horn', ends=False)
    m = Tr(30, 0, 11) @ Rz(steer); F.tube([(0, 0, 4), (-4, 0, 22), (-9, 0, 45)], (3.2, 3.0, 2.4), '#c9ced8', 9, M=m, lump=0, mat='horn'); F.tube([(-2, 0, 14), (-4, 0, 24), (-6, 0, 36)], (11, 13, 9), col, 12, .30, m, side=(1, 0, 0), lump=.01, mat='horn'); F.tube([(-12, 15, 46), (-9, 0, 46), (-12, -15, 46)], 1.5, '#c9ced8', 7, M=m, lump=0, mat='horn'); [F.tube([(-12, 12 * s, 46), (-13, 18 * s, 46)], 2.0, INK, 8, M=m, lump=0) for s in (1, -1)]; F.blob((-3, 0, 41), (4.6, 6, 6), '#c9ced8', 3, 0, m, mat='horn'); F.blob((.6, 0, 41), (2.0, 4.8, 4.8), '#fff3c0', 3, 0, m, mat='glow' if light else 'horn')
    if box: dbag(F, Tr(-41, 0, 36) @ Rz(180) @ Sc(.62), flap)
# ------------------------------------------------------------------ the restaurant
def rtable(F, r=56, h=78, cloth='#ffffff'):
    """round table with a cloth that falls in folds, top at z h"""
    n = 64; V = [(0, 0, h)] + [(r * math.cos(a), r * math.sin(a), h) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]]; T_ = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    for g, (dr, z) in enumerate(((1.8, h - 1.6), (3, h - 14), (6, 26))):
        V += [((r + dr + (1.0 + 1.9 * g) * math.sin(11 * a) * (g > 0)) * math.cos(a), (r + dr + (1.0 + 1.9 * g) * math.sin(11 * a) * (g > 0)) * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]]
        T_ += [t for i in range(n) for j in [(i + 1) % n] for t in ((1 + g * n + i, 1 + (g + 1) * n + i, 1 + g * n + j), (1 + g * n + j, 1 + (g + 1) * n + i, 1 + (g + 1) * n + j))]
    F.add(V, T_, cloth, 'clay', jit=.015); F.tube([(0, 0, 0), (0, 0, 3)], (26, 22), INK, 16, lump=0, ends=False); F.tube([(0, 0, 2), (0, 0, h - 2)], 5, INK, 10, lump=0, ends=False)
def rchair(F, col='#a3202e', wood='#3a2218', k=1.0, high=96):
    """dining chair, seat top z 47, back at -x, faces +x"""
    S = Sc((k, k, 1)); F.tube([(0, 0, 40), (0, 0, 46)], (25, 24), col, 12, M=S, lump=.02, seed=3); [F.tube([(x, y, 42), (x * 1.12, y * 1.12, 0)], (2.4, 1.6), wood, 7, M=S, lump=0) for x in (-18, 18) for y in (-18, 18)]
    F.tube([(-23, 0, 50), (-26, 0, 72), (-29, 0, high)], (19, 23, 17), col, 14, .20, S, side=(1, 0, 0), lump=.02, seed=4); F.tube([(-29 + 6.2 * math.cos(a) * 0 - 1 * math.sin(a), 23 * math.cos(a), 76 + 27 * math.sin(a)) for a in np.linspace(-.6, math.pi + .6, 17)], 2.0, GOLD, 7, M=S, lump=0, mat='horn')
def dish(F, p=(0, 0, 0), r=16, col='#ffffff', M=None):
    m = seg(M, Tr(*p)); n = 40; V = []; T_ = []
    for rr, z in ((0, 1.0), (.62, 1.0), (.70, 1.5), (1.0, 2.8), (1.0, 2.2), (.6, 0)): V += [(r * rr * math.cos(a), r * rr * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]]
    for g in range(5): T_ += [t for i in range(n) for j in [(i + 1) % n] for t in ((g * n + i, (g + 1) * n + i, g * n + j), (g * n + j, (g + 1) * n + i, (g + 1) * n + j))]
    F.add(V, T_, col, 'horn', m); F.tube([(r * .86 * math.cos(a), r * .86 * math.sin(a), 2.45) for a in np.linspace(0, 2 * math.pi, 37)], .35, GOLD, 5, M=m, lump=0, ends=False, side=(0, 0, 1), mat='horn')
def knife(F, M=None, k=1.0):
    """table knife, blade up +z, 0 = where the blade starts, handle down 14, blade 19"""
    m = seg(M) @ Sc(k); F.tube([(0, 0, -14), (0, 0, -7), (0, 0, -.6)], (1.3, 1.25, 1.0), '#2a1c16', 8, .6, m, side=(1, 0, 0), lump=0, mat='horn'); F.tube([(0, 0, -.8), (0, 0, .6)], 1.5, GOLD, 8, .7, m, side=(1, 0, 0), lump=0, mat='horn')
    P = [(-1.2, 0), (1.3, 0), (2.0, 5), (2.0, 12), (1.0, 17), (-1.0, 19.4), (-1.2, 12)]; V = [(x, y, z) for x in (-.28, .28) for y, z in P]; n = len(P); T_ = [(0, i + 1, i) for i in range(1, n - 1)] + [(n, n + i, n + i + 1) for i in range(1, n - 1)] + [t for i in range(n) for j in [(i + 1) % n] for t in ((i, j, n + i), (j, n + j, n + i))]; F.add(V, T_, SILVER, 'horn', m)
def glass(F, p, k=1.0, wine=1, M=None):
    m = seg(M, Tr(*p)) @ Sc(k); F.tube([(0, 0, 0), (0, 0, .5)], (4, 3.6), '#e6eef6', 16, M=m, lump=0, mat='horn', ends=False); F.tube([(0, 0, .4), (0, 0, 9)], .5, '#e6eef6', 7, M=m, lump=0, mat='horn'); F.tube([(0, 0, 9), (0, 0, 11.5), (0, 0, 15)], (1, 4.0, 4.4), '#8c1024' if wine else '#e6eef6', 16, M=m, lump=0, mat='horn', ends=False); F.tube([(0, 0, 15.02), (0, 0, 19)], (4.45, 3.8), '#f2f6fb', 16, M=m, lump=0, mat='horn', ends=False)
def rosevase(F, p, M=None):
    m = seg(M, Tr(*p)); F.tube([(0, 0, 0), (0, 0, 6), (0, 0, 14)], (3.4, 4, 1.5), '#ffffff', 12, M=m, lump=0, mat='horn'); F.tube([(0, 0, 13), (.6, 0, 26)], .45, '#2f8a3a', 6, M=m, lump=0); [F.blob((.6 + 1.8 * math.cos(a), 1.8 * math.sin(a), 27.5), (2.1, 2.1, 2.4), RED, 2, .06, m, seed=j) for j, a in enumerate(np.linspace(0, 2 * math.pi, 6)[:-1])]; F.blob((.6, 0, 28.8), (1.7, 1.7, 1.9), '#b30f22', 2, .05, m)
def butter(F, p, k=1.0, M=None): m = seg(M, Tr(*p)) @ Sc(k); dish(F, (0, 0, 0), 11, M=m); bx(F, (0, 0, 4), (7, 13, 5.6), '#ffe25a', m, seed=2, mat='wet')
def menu(F, M=None, op=0, col='#8c1024'):
    """tall red leather menu, faces +x, 24 wide 34 high, foot at z 0; op degrees; a gold fork badge on it"""
    m = seg(M); bx(F, (0, 0, 17), (1.2, 24, 34), col, m); [F.tube([(.8, y0, z0), (.8, y1, z1)], .3, GOLD, 5, M=m, lump=0, mat='horn') for y0, z0, y1, z1 in ((-10, 2, 10, 2), (10, 2, 10, 32), (10, 32, -10, 32), (-10, 32, -10, 2))]; icon(F, m @ Tr(1.0, 0, 18), 5, GOLD); H = m @ Tr(-.8, 12, 0) @ Rz(-op); op and bx(F, (0, -12, 17), (.8, 23.6, 33.6), '#fbf3df', H)
def cloche(F, p, k=1.0, M=None): m = seg(M, Tr(*p)) @ Sc(k); v, t = ico(4); u = v[t].mean(1)[:, 2] > -.02; F.add(v * (17, 17, 16), t[u], SILVER, 'horn', m); F.tube([(17 * math.cos(a), 17 * math.sin(a), .3) for a in np.linspace(0, 2 * math.pi, 33)], .8, GOLD, 6, M=m, lump=0, ends=False, side=(0, 0, 1), mat='horn'); F.blob((0, 0, 17.6), (2.2, 2.2, 2.4), GOLD, 2, 0, m, mat='horn')
def star9(F, M=None, r=10, col='#ffc52e'):
    m = seg(M); P = [((r if i % 2 == 0 else r * .45) * math.sin(i * math.pi / 5), (r if i % 2 == 0 else r * .45) * math.cos(i * math.pi / 5)) for i in range(10)]; V = [(r * .22, 0, 0), (-r * .22, 0, 0)] + [(0, y, z) for y, z in P]; F.add(V, [t for i in range(10) for j in [(i + 1) % 10] for t in ((0, 2 + j, 2 + i), (1, 2 + i, 2 + j))], col, 'horn', m)
def gdoor(F, op=0, t=0):
    """the restaurant's door in a wall piece, faces -x like doorwall (put yaw 90 at the back): dark wood arch with glass, night outside"""
    bx(F, (0, 0, 236), (12, 150, 18), WOOD); [bx(F, (0, s * 69, 113.5), (12, 12, 227), WOOD) for s in (1, -1)]
    for s in (1, -1): m = Tr(-4, s * 63, 0) @ Rz(s * op); [bx(F, (0, -s * y, 112), (4, 7, 222), '#5a3018', m) for y in (4, 57)]; [bx(F, (0, -s * 30.5, z), (4, 46, h), '#5a3018', m) for z, h in ((14, 26), (110, 8), (219, 8))]; [bx(F, (0, -s * 30.5, z), (1, 46, h), '#16244a', m, mat='horn') for z, h in ((66.5, 79), (164.5, 101))]; F.blob((-4, -s * 57, 104), (3, 3, 3), GOLD, 2, 0, m, mat='horn')
# ------------------------------------------------------------------ home: Denise's gutter
def gutterwall(F, w=420):
    """brick house front with a zinc gutter on top: gutter lip at z 0, faces +x, roof tiles rise behind (-x). The birds live in the gutter at x 0"""
    bx(F, (-12, 0, -138), (20, w, 246), '#a8543a', seed=1); q = np.random.RandomState(2)
    for r in range(15):
        for c in range(int(w / 27)):
            y = -w / 2 + 13.5 + 27 * c + (r % 2) * 13; abs(y) < w / 2 - 12 and bx(F, (-1.6, y, -22 - 15.5 * r), (2.4, 24.5, 13), mix(('#b85f42', '#a34d34', '#c26d4c')[q.randint(3)], '#ffffff', .04 * q.rand()), seed=c)
    a = np.linspace(0, math.pi, 13); V = [(12 - 13 * math.cos(b), y, -1 - 14 * math.sin(b)) for y in (-w / 2, w / 2) for b in a]; n = 13; T_ = [t for i in range(n - 1) for t in ((i, i + 1, n + i), (i + 1, n + i + 1, n + i))]; F.add(V, T_ + [t[::-1] for t in T_], '#aebcc4', 'horn')
    [F.tube([(x, -w / 2, 0), (x, w / 2, 0)], 1.5, '#c6d2d8', 8, lump=0, mat='horn', side=(0, 0, 1)) for x in (25, -1)]
    for r in range(4):
        for c in range(int(w / 24)): y = -w / 2 + 12 + 24 * c + (r % 2) * 12; F.tube([(-6 - 26 * r, y, 4 + 13 * r), (-36 - 26 * r, y, 19 + 13 * r)], (11.5, 10.5), ('#c4553a', '#b04a32', '#cf6547')[(c * 5 + r) % 3], 8, .55, seed=c + r, side=(0, 0, 1), lump=.03)
def twignest(F, p=(0, 0, 0), r=34, seed=1, front=1, back=1):
    """round nest of twigs with a few pink bits, rim at z 14 above p, room for a bird in the middle"""
    q = np.random.RandomState(seed); m = Tr(*p); F.tube([(0, 0, 0), (0, 0, 3)], r * .8, '#6a4a30', 14, M=m, lump=.05, ends=False)
    for i in range(150):
        a = q.uniform(0, 6.28); z = q.uniform(1, 15); rr = r * (.74 + .24 * z / 15) + q.uniform(-3, 3); d = q.uniform(.25, .5); P = [(rr * math.cos(a + k * d), rr * math.sin(a + k * d), z + q.uniform(-2.5, 2.5)) for k in (-1, 0, 1)]
        F.tube(P, (.5, 1.0, .5), ('#8a6238', '#6e4a28', '#a87a48', '#5a3a22', '#ff8fc0')[min(4, int(q.rand() * 4.25))], 5, M=m, seed=i, lump=.1, side=(0, 0, 1))
def flatpic(F, M=None):
    """HIS PROFILE PICTURE: life size cardboard hawk with a hole for the face, faces +x, 104 high, foot at z 0; hole middle (0, 0, 80), radius 13"""
    m = seg(M); P = [(-20, 0), (20, 0), (24, 26), (58, 44), (74, 78), (66, 100), (46, 82), (30, 66), (24, 90), (13, 104), (-13, 104), (-24, 90), (-30, 66), (-46, 82), (-66, 100), (-74, 78), (-58, 44), (-24, 26)]
    from shapely.geometry import Polygon, Point; import shapely; g = Polygon(P).buffer(4).buffer(-2).difference(Point(0, 80).buffer(13.5))
    for x, c in ((-.6, '#c99a5e'), (.6, '#8a5530')):
        for tr in shapely.constrained_delaunay_triangles(g).geoms: k = list(tr.exterior.coords)[:3]; V = [(x, a, b) for a, b in k]; F.add(V, [(0, 1, 2), (0, 2, 1)], c, 'clay', m)
    F.blob((.9, 0, 40), (.9, 19, 26), CREAM, 3, .02, m); [F.tube([(1.6, y - 3, z), (1.8, y, z - 4), (1.6, y + 3, z)], .9, '#8f4a24', 5, .5, m, side=(1, 0, 0)) for i, z in enumerate((58, 50, 42, 34, 26)) for y in (np.arange(-10, 11, 10) + 5 * (i % 2))]
    for s in (1, -1): [F.tube([(1, s * (32 + 8 * j), 52 + 6 * j), (1.2, s * (40 + 8 * j), 68 + 6 * j), (1, s * (50 + 5 * j), 82 + 5 * j)], (2.5, 4.5, 1), ('#4f2f1c', '#6e4226')[j % 2], 6, .25, m, side=(1, 0, 0)) for j in range(4)]; F.tube([(1.2, 9 * s, 2), (1.2, 9 * s, 12)], 4, '#ffc21e', 7, .4, m, side=(1, 0, 0))
    ring(F, (.8, 0, 80), 14.2, 1.3, '#4f2f1c', 'x', m, n=30)
