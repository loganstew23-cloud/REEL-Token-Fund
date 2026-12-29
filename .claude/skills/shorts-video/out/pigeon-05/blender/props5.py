"""PIGEON 05 cast and props. cm. Box space: x along the coffin (head end +x), front side -y, floor z = 0, rim z = RIM."""
from claybody import *; import clay, claybody
from props import stone, church_hat, beanie, top_hat, star, drop, pillow
RIM = 88; UX = -70; UZ = 70                                               # unc's back lies on z about UZ
LIE_AT = np.eye(4); LIE_AT[:3, :3] = np.array([[0, 0, 1], [0, -1, 0], [1, 0, 0]], float); LIE_AT[:3, 3] = (UX, 0, UZ)      # his standing frame -> box: head to +x, chest up, his left (+y) to the camera
clay.WHO.update(
 unc=dict(skin='#7a4a30', hair='#d9d9de', brow='#cfcfd4', beard=1, old=1, fat=.5, nose=1.2, lips=1.15, iris='#4a2c18', cut='short', w=1.02),
 preacher=dict(skin='#5e3826', hair='#8d8d94', brow='#6a6a70', beard='mous', old=.8, nose=1.2, lips=1.2, iris='#3a2214', cut='short', w=.98, jaw=1.05),
 sister=dict(skin='#7a4a30', hair='#1a1210', brow='#1a1210', fat=.9, w=1.05, jaw=1.0, nose=1.0, lips=1.35, iris='#3a2214', cut='bun', lash=1),
 mother=dict(skin='#6b4230', hair='#c9c6c6', brow='#8a8686', old=1, fat=.3, w=.96, nose=1.05, lips=1.25, iris='#3a2214', cut='bun', lash=1),
 deacon=dict(skin='#54331f', hair='#120d0c', brow='#120d0c', beard='mous', nose=1.15, lips=1.2, iris='#2a1a10', cut='short', w=.97, jaw=1.1),
 cousin=dict(skin='#a06a46', hair='#17110f', brow='#17110f', beard=1, nose=1.0, lips=1.15, iris='#4a2c18', cut='bun', w=.98),
 niece=dict(skin='#8a5636', hair='#1a1210', brow='#1a1210', w=.92, jaw=.88, nose=.92, lips=1.3, iris='#4a2c18', cut='long', lash=1),
 robber=dict(skin='#c98d66', hair='#2a1a16', brow='#2a1a16', nose=1.15, lips=1.15, iris='#4f7f5a', cut='bald', w=1.0, jaw=1.0))
claybody.WEAR.update(
 unc=dict(top='#f2b51d', st='#f2b51d', pant='#d99a12', shoe='#ffffff', fat=4), preacher=dict(top='#f4f1ea', st='#f4f1ea', pant='#17171c', shoe='#17171c', fat=2),
 sister=dict(top='#ff4f9a', st='#ffe14a', pant='#d6336c', shoe='#ffe14a', fat=9), mother=dict(top='#e0342e', st='#ffffff', pant='#b3241f', shoe='#ffffff', fat=1),
 deacon=dict(top='#5a2fd0', st='#5a2fd0', pant='#3a1f96', shoe='#c8ff3a', fat=0), cousin=dict(top='#2b2c36', st='#2b2c36', pant='#17171c', shoe='#ff7a1e', fat=3),
 niece=dict(top='#18a08a', st='#ffffff', pant='#0f6a5c', shoe='#ffd24a', fat=-3), robber=dict(top='#1c1d24', st='#c8ff3a', pant='#2a2c36', shoe='#c8ff3a', fat=2))
def dress(who): return dict(hat=HATS[who]) if who in HATS else {}
def extra(F, who, o):
    """clothes that go over the body: robe, suit, mask"""
    if who == 'preacher': robe(F, o['torso'])
    if who in ('deacon', 'cousin'): suit(F, o['torso'], fork=0, shirt='#ffffff', tie='#ff7a1e' if who == 'cousin' else '#c8ff3a', lapel=claybody.WEAR[who]['pant'])
# ------------------------------------------------------------------ the coffin
def _shell(F, x0, x1, y0, y1, z0, z1, th, col, seed=1, mat='clay', ends=(1, 1)):
    ym, zm, xm = (y0 + y1) / 2, (z0 + z1) / 2, (x0 + x1) / 2
    for y in (y0 + th / 2, y1 - th / 2): bx(F, (xm, y, zm), (x1 - x0, th, z1 - z0), col, seed=seed, mat=mat)
    for x, e in ((x0 + th / 2, ends[0]), (x1 - th / 2, ends[1])): e and bx(F, (x, ym, zm - .15), (th - .3, y1 - y0 - .8, z1 - z0 - .3), col, seed=seed, mat=mat)
def coffin(F, lid=1.0, foot=1, flowers=1, wheels=0, col='#f3efe6', satin='#f49ab8', gold='#f0b428', spill=0, dip=0):
    """half-open: the foot half (x < 4) stays shut and carries the flowers, a bird can stand on it (z 101). lid 0 shut .. 1 open = head half, hinged at the back. dip = cm the pillow is pressed down"""
    W2, L2 = 38, 98; _shell(F, -L2, L2, -W2, W2, 48, RIM, 4.5, col, 2); bx(F, (0, 0, 51), (2 * L2 - 3, 2 * W2 - 3, 5), col, seed=3); bx(F, (0, 0, 46), (2 * L2 + 8, 2 * W2 + 8, 5), mix(col, '#000000', .06), seed=4)
    for y in (-W2 - 1.2, W2 + 1.2): F.tube([(-L2 - 1, y, RIM - 1), (L2 + 1, y, RIM - 1)], 2.2, gold, 7, mat='horn', lump=0, side=(0, 0, 1))
    for x in (-L2 - 1.2, L2 + 1.2): F.tube([(x, -W2 - 1, RIM - 1), (x, W2 + 1, RIM - 1)], 2.2, gold, 7, mat='horn', lump=0, side=(0, 0, 1))
    for y in (-W2 - 7,) + ((W2 + 7,) if wheels else ()):                    # handle bar
        F.tube([(-80, y, 68), (80, y, 68)], 2.1, gold, 8, mat='horn', lump=0, side=(0, 0, 1))
        for x in (-72, -24, 24, 72): F.tube([(x, y, 68), (x, y * .86, 71)], 1.7, gold, 6, mat='horn', lump=0); F.blob((x, y * .855, 71), (5, 1.6, 5), gold, 1, .02, mat='horn')
    if wheels:
        for x in (-70, 70):
            for y in (-28, 28): F.tube([(x, y, 46), (x, y, 10)], 2.0, '#c9ced6', 6, mat='horn', lump=0); ring(F, (x, y, 8), 6.5, 2.2, '#22242a'); F.blob((x, y, 8), (3, 2, 3), '#c9ced6', 1)
        for y in (-28, 28): F.tube([(-70, y, 26), (70, y, 26)], 1.6, '#c9ced6', 6, mat='horn', lump=0, side=(0, 0, 1))
    else:                                                                  # pleated skirt of the bier
        A = 72; per = 2 * (170 + 60); V, T_ = [], []
        def edge(u):
            d = (u % 1) * per
            return (-85 + d, -30, 0, -1) if d < 170 else (85, -30 + d - 170, 1, 0) if d < 230 else (85 - (d - 230), 30, 0, 1) if d < 400 else (-85, 30 - (d - 400), -1, 0)
        n = 150
        for i in range(n):
            x, y, nx, ny = edge(i / n); r = 2.0 * (i % 2) - 1; V += [(x + nx * r * .3, y + ny * r * .3, 45), (x + nx * (r * 1.4 + 3), y + ny * (r * 1.4 + 3), .5)]
        T_ = [t for i in range(n) for a, b in [(2 * i, 2 * ((i + 1) % n))] for t in ((a, a + 1, b), (b, a + 1, b + 1))]; F.add(V, T_, '#7a2fb8', 'clay', seed=6)
    # soft inside of the head half
    for y, s in ((-W2 + 5, 1), (W2 - 5, -1)):
        for i in range(8): F.blob((10 + 11.6 * i, y, RIM - 5.0 + .4 * (i % 2)), (7.2, 4.2, 6.4), satin, 2, .04, seed=i)
    for i in range(6): F.blob((L2 - 5, -25 + 10 * i, RIM - 5), (4.2, 6.2, 6.4), satin, 2, .04, seed=i)
    F.tube([(2, 0, 56), (50, 0, 56), (92, 0, 57)], (33, 33, 32), satin, 14, .26, side=(0, 0, 1), lump=.04, seed=7)
    F.tube([(74, -26, 74 - dip), (75, 0, 73 - 1.5 * dip), (74, 26, 74 - dip)], (15, 18, 15), '#ffffff', 14, .55, side=(0, 0, 1), lump=.05, seed=8)
    if foot:
        bx(F, (-47, 0, RIM + 2), (102, 2 * W2 + 5, 5), col, seed=5); F.tube([(-78, 0, RIM + 4), (-47, 0, RIM + 5.5), (-16, 0, RIM + 4)], (36, 37, 36), col, 14, .20, side=(0, 0, 1), lump=.01, seed=6)
        F.tube([(4.6, -W2 - 2, RIM + 2), (4.6, W2 + 2, RIM + 2)], 2.0, gold, 7, mat='horn', lump=0, side=(1, 0, 0))
    if flowers: spray(F, (-52, 0, RIM + 11))
    M = Tr(0, W2 + 1, RIM + 1)  @ Rx(-98 * lid)      # hinge line at the back; lid 0 = flat over the box
    if lid is not None:
        bx(F, (51.5, -W2 - 1, 2), (93, 2 * W2 + 5, 5), col, M, seed=5); F.tube([(24, -W2 - 1, 4), (51, -W2 - 1, 5.5), (79, -W2 - 1, 4)], (36, 37, 36), col, 14, .20, M, side=(0, 0, 1), lump=.01, seed=6)
        if lid > .05:
            for i in range(6):
                for j in range(5): F.blob((13 + 15.5 * i, -11 - 14 * j, -1.5), (8.6, 7.8, 3.4), satin, 2, .04, M, seed=i * 7 + j)
        for x in (5, 98): F.tube([(x, 0, .5), (x, -2 * W2 - 2, .5)], 1.7, gold, 6, M=M, mat='horn', lump=0, side=(1, 0, 0))
        F.tube([(5, -2 * W2 - 3, .5), (98, -2 * W2 - 3, .5)], 1.7, gold, 6, M=M, mat='horn', lump=0, side=(0, 0, 1))
def spray(F, p, k=1.0, seed=3, n=26):
    """flowers"""
    q = np.random.RandomState(seed); p = A3(p)
    for i in range(16): a = i * .3927 * 1.02; F.tube([p, p + k * A3((26 * math.cos(a), 15 * math.sin(a), 1)), p + k * A3((42 * math.cos(a), 25 * math.sin(a), -5))], (2, 5 * k, .8), '#3f8f4a', 5, .3, side=(0, 0, 1), seed=i)
    for i in range(n):
        r = math.sqrt((i + .5) / n); a = i * 2.4; c = p + k * A3((30 * r * math.cos(a), 18 * r * math.sin(a), 9 * (1 - r * r) + 1)); flower(F, c, 5.4 * k * q.uniform(.85, 1.15), ('#ffffff', '#ff5aa8', '#ffd24a', '#ff7a4a', '#ffffff', '#b06aff')[i % 6], i)
def flower(F, c, r, col, seed=0):
    for j in range(6): a = j * math.pi / 3 + seed; F.blob(A3(c) + [.62 * r * math.cos(a), .62 * r * math.sin(a), .12 * r], (.50 * r, .50 * r, .34 * r), col, 1, .05, seed=j)
    F.blob(A3(c) + [0, 0, .32 * r], (.36 * r,) * 3, '#ffb52e' if col != '#ffd24a' else '#a85a1e', 1, .05)
def fork_(F, M, k=1.0):
    """fork, tines up +z, handle down, 0 = where the tines start"""
    s = '#dfe5ee'; M = M @ Sc(k); F.tube([(0, 0, -16), (0, 0, -8), (0, 0, -2)], (1.1, .7, .8), s, 6, .5, M, mat='horn', lump=0); F.tube([(0, 0, -2.4), (0, 0, 0), (0, 0, 1.6)], (.9, 2.5, 2.7), s, 8, .35, M, mat='horn', lump=0, side=(1, 0, 0))
    for y in (-2.1, -.7, .7, 2.1): F.tube([(0, y, 1), (0, y, 7.6)], (.48, .34), s, 5, M=M, mat='horn', lump=0)
def suit(F, T0, fork=1, shirt='#ffffff', tie='#d6336c', lapel='#d99a12'):
    """jacket front on any person: shirt V, tie, lapels, buttons, breast pocket with the FORK (his left side)"""
    f = lambda y, z: 1.0 + math.sqrt(max(0, 1 - (y / 21.5) ** 2)) * np.interp(z, (0, 7, 18, 27, 36, 43, 49), (16.6, 17.4, 18.4, 17.8, 15.0, 12.6, 8.4)) + .4
    def patch(P, col, up, th=.5, seed=1): V = [(f(y, z) + up, y, z) for y, z in P]; n = len(P); F.add(V, [(0, i, i + 1) for i in range(1, n - 1)], col, 'clay', T0, seed=seed)
    for i in range(6):                                                     # shirt in strips so it follows the chest
        a, b = i / 6, (i + 1) / 6; za, zb = 47 - 25 * a, 47 - 25 * b; ya, yb = 8.2 * (1 - a) + .4, 8.2 * (1 - b) + .4; patch([(ya, za), (-ya, za), (-yb, zb), (yb, zb)], shirt, .9, seed=i)
        for s in (1, -1): q = [(s * ya, za), (s * (ya + 5.2 * (1 - .45 * a)), za - 1.5), (s * (yb + 5.2 * (1 - .45 * b)), zb - 1.5), (s * yb, zb)]; patch(q[::-s], lapel, 1.5, seed=i + 7)
    F.tube([(f(0, z) + 1.9, 0, z) for z in (45, 43, 36, 29, 24)], (2.6, 1.6, 2.2, 2.6, .6), tie, 6, .5, T0, side=(1, 0, 0), lump=.02)
    for z in (17, 9): F.blob((f(0, z) + 1.2, 0, z), (.9, 1.5, 1.5), '#fff3c8', 1, .02, T0, mat='horn')
    z0, y0 = 30, 10; M = T0 @ Tr(f(y0, z0) + 1.0, y0, z0) @ Rz(26) @ Ry(-8); bx(F, (0, 0, -2.4), (1.6, 8.6, 5.2), lapel, M)
    if fork: fork_(F, M @ Tr(1.6, 0, 5.5) @ Ry(52) @ Rx(-6) @ Rz(68), 1.7)
def robe(F, T0, c='#2a1a5e', stole='#ffc52e'):
    """preacher's robe with wide stole"""
    F.tube([(-2, 0, -50), (-1, 0, -20), (.5, 0, 3), (1.5, 0, 20), (.8, 0, 36), (-.6, 0, 47)], (26, 22.5, 20.5, 20, 17.6, 11.0), c, 16, 1.27, T0, seed=4, lump=.04, ends=False)
    for s in (1, -1): F.tube([(3, 9.5 * s, 48), (17.4, 9 * s, 36), (21.4, 8 * s, 20), (22, 7.5 * s, 3), (23.5, 7.5 * s, -18)], (3.6, 4.2, 4.4, 4.6, 5), stole, 6, .24, T0, side=(1, 0, 0), lump=.02, seed=5); star(F, T0 @ Tr(23.6, 7.8 * s, 8), 3.0, '#ffffff')
def bird_hat(F, M):
    """the lady's hat with a whole fake bird on it (pink, stiff)"""
    church_hat(F, M, '#e0342e'); i0 = len(F.P); m = F.M; F.M = m @ M @ Tr(-1.5, 0, 13.6) @ Rz(38); o = pigeon(F, .20, st=.11, lid=.05, legs=False, z=-16, tail=20); F.M = m; stone(F, i0, .92, tint='#ff9ccb')
def hat_c(c): return lambda F, M: church_hat(F, M, c)
HATS = dict(sister=hat_c('#ffffff'), mother=bird_hat)
def mask(F, i0, col='#ff3f8e'):
    """balaclava: call with i0 = len(F.P) taken BEFORE person(F, 'robber', ...). Skin shows at the eyes and the mouth; the beanie rim is added by balaclava()"""
    for i in range(i0, len(F.P)):
        w, t, c, m, r = F.P[i]
        if MATS[m] == 'skin':
            y = np.abs(r[:, 1]); d = np.minimum(np.sqrt(((y - 3.2) / 2.9) ** 2 + ((r[:, 2] - .3) / 2.3) ** 2), np.sqrt((y / 3.6) ** 2 + ((r[:, 2] + 7.1) / 2.6) ** 2)); a = np.where(r[:, 0] > 3, ss(.95, 1.03, d), 1); rib = 1 + .10 * np.sin(r[:, 1] * 5.5); F.P[i] = (w, t, lerp(np.array(c, float), L(col) * rib[:, None], a), m, r)
def robber(F, **k):
    """the dude in the mask; k = person kwargs"""
    i0 = len(F.P); o = person(F, 'robber', hat=lambda F, M: beanie(F, M, '#ff3f8e'), **k); mask(F, i0); return o
def sack(F, p, full=.4, k=1.0):
    """big cloth sack hanging from the hand at p"""
    p = A3(p); F.tube([p + [0, 0, 3 * k], p - [0, 0, 3 * k], p - [0, 0, 12 * k], p - [0, 0, 28 * k], p - [0, 0, 36 * k]], (5 * k, 2.4 * k, (6 + 7 * full) * k, (9 + 9 * full) * k, (6 + 7 * full) * k), '#c9a26a', 10, .8, lump=.10, seed=4); F.tube([p - [0, 0, 1.8 * k], p - [0, 0, 4.2 * k]], 3.2 * k, '#8a6a3a', 7, ends=False)
# ------------------------------------------------------------------ the blanket ghost
def ghost(F, open=0, t=0, turn=0, x=0, lean=0, hem=0.0, flare=1.0, tall=1.0, col='#fbf8f2', beak=1, run=0, st=60):
    """the hero under the white blanket, 55 cm high, facing +x, floor z = hem. open = beak opening (from talk), turn = head yaw deg, lean = cm the head goes ahead, run 0..1 blows the cloth back, tall stretches him. The beak tip pokes out, two shadowy eye dents. Add his feet with ghost_feet()"""
    H = 54 * tall; hx = 11 + lean; A = st; Z = (1.0, .985, .95, .90, .84, .78, .72, .66, .60, .54, .47, .40, .32, .24, .16, .08, 0.0); V, C_ = [], []; ce, sh, bk = L(col), L('#8d8494'), L('#2a2730')
    for i, u in enumerate(Z):
        z = u * H; r = np.interp(u, (0, .16, .32, .47, .60, .72, .84, .95, .985, 1), (25, 22.5, 20, 16.5, 12, 10.6, 10.6, 7.4, 4.0, .6)); cx = np.interp(u, (0, .3, .47, .65, 1), (-2, 0, 4, hx, hx)); fo = np.interp(u, (0, .3, .6, .8), (1, .55, .16, 0)) * flare
        for j in range(A):
            a = 2 * math.pi * j / A; rr = r * (1 + fo * (.13 * math.sin(9 * a + .8 * math.sin(2 * a + t * 3)) + .07 * math.sin(17 * a + 1.3 + t * 2))); fw = np.interp(u, (.15, .5), (1.25, 1)); c = ce.copy(); ha = (a - math.radians(turn) + math.pi) % (2 * math.pi) - math.pi if u > .5 else a
            px = cx + rr * math.cos(a) * fw; py = rr * math.sin(a); zz = z
            if u > .55: g = math.exp(-(ha / .30) ** 2 - ((u - .755) / .055) ** 2) * beak; px += 9.5 * g * math.cos(a); py += 9.5 * g * math.sin(a); zz -= 1.5 * g
            if u > .7: e = math.exp(-((abs(ha) - .62) / .23) ** 2 - ((u - .845) / .040) ** 2); px -= 2.4 * e * math.cos(a); py -= 2.4 * e * math.sin(a); c = c * (1 - .93 * e) + sh * .06 * e
            px -= run * 26 * (1 - u) ** 1.4 + run * 3 * (1 - u) * math.sin(6 * a + t * 22); zz += run * 7 * (1 - u) * (1 - math.cos(a)) * .5; V.append((px + x, py, zz + hem)); C_.append(c)
    T_ = [t_ for i in range(len(Z) - 1) for j in range(A) for a, b in [(i * A + j, i * A + (j + 1) % A)] for t_ in ((a, a + A, b), (b, a + A, b + A))]; V.append((hx + x, 0, H + .3 + hem)); C_.append(ce); T_ += [(len(V) - 1, j, (j + 1) % A) for j in range(A)]
    F.add(V, T_, np.array(C_), 'clay', seed=9, jit=.02)
    if beak:
        M = Tr(hx + x, 0, .752 * H + hem) @ Rz(turn); up, lo = Ry(-9 * open), Ry(30 * open); F.tube([(15, 0, .6), (20.5, 0, .4), (24.0, 0, -1.6)], (3.4, 2.7, .7), '#2f2c38', 8, 1, M @ up, mat='horn', lump=.02); F.tube([(15, 0, -1.4), (19.5, 0, -1.6), (21.8, 0, -1.8)], (2.7, 2.0, .6), '#3a3644', 8, 1, M @ lo, mat='horn', lump=.02)
def ghost_feet(F, p1, p2):
    """two pink pigeon feet under the hem at (x, y, z)"""
    for i, f in enumerate((A3(p1), A3(p2))):
        F.tube([f + [-1, 0, 9], f + [0, 0, 1]], 1.3, '#e8697a', 6, seed=i)
        for a, l in ((-32, 6), (0, 7), (32, 6), (180, 3.5)): a = math.radians(a); F.tube([f + [0, 0, 1], f + [math.cos(a) * l, math.sin(a) * l, .4]], (1.0, .5), '#e8697a', 5, seed=i, lump=.08)
def blanket(F, x0=6, x1=50, z=98, bump=0, bx_=40, col='#fbf8f2', t=0):
    """white blanket over unc inside the box, from x0 to x1; bump 0..1 = something (a bird) under it at bx_, up to 30 cm high"""
    nx, ny = 22, 16; V = []
    for i in range(nx + 1):
        for j in range(ny + 1): x = x0 + (x1 - x0) * i / nx; v = 2 * j / ny - 1; y = 31 * v; h = z - 12 * v ** 4 * 1.2 - 4 + 1.1 * math.sin(i * 1.3 + 2 * v) * (.5 + .5 * abs(v)) + bump * 30 * math.exp(-((x - bx_) / 13) ** 2 - ((y + 8) / 13) ** 2) + 2.4 * (i in (nx - 1, nx - 2)); V.append((x, y, h))
    n = ny + 1; T_ = [t_ for i in range(nx) for j in range(ny) for a in [i * n + j] for t_ in ((a, a + n, a + 1), (a + 1, a + n, a + n + 1))]; F.add(V, T_, col, 'clay', seed=4, jit=.02)
# ------------------------------------------------------------------ church things
def pew(F, w=330, col='#7a4526'):
    """bench for sitter(): seat top z 42, sitters face +x"""
    bx(F, (0, 0, 39), (44, w, 5), col, seed=1); bx(F, (-23, 0, 68), (4.5, w, 58), mix(col, '#ffffff', .05), rot=Ry(-7), seed=2); bx(F, (-26, 0, 98), (8, w + 4, 5), mix(col, '#000000', .15), seed=3)
    for y in (-w / 2, w / 2): bx(F, (-2, y, 32), (52, 6, 64), mix(col, '#000000', .1), seed=4)
def hanky(F, p, t=0, k=1.0, col='#ffffff'):
    p = A3(p); n = 7; V = [p + k * A3((3 * math.sin(i * 1.7 + j * .9) + .8 * math.sin(9 * t + j), (j - 3) * 3.6, (3 - i) * 3.4 - .25 * (j - 3) ** 2)) for i in range(n) for j in range(n)]; F.add(V, [q for i in range(n - 1) for j in range(n - 1) for a in [i * n + j] for q in ((a, a + n, a + 1), (a + 1, a + n, a + n + 1), (a, a + 1, a + n), (a + 1, a + n + 1, a + n))], col, 'clay', seed=3, jit=.03)
def tears(F, HM, t, k=1.0, n=5, jet=0):
    """drops down both cheeks of a human head (jet = cartoon fountains to the sides)"""
    for s in (1, -1):
        for i in range(n):
            u = (t * 1.5 + i / n + .13 * s) % 1; p = (8.8 + .7 * u, s * (3.4 + .8 * u), -1.4 - 6 * u) if not jet else (8 + 5 * u, s * (4 + 22 * u), 0 + 14 * u - 26 * u * u); F.blob(ap(HM, p), (1.2 * k, 1.1 * k, 1.9 * k), '#9fdcff', 1, .02, mat='wet')
def bird_tears(F, HM, t, k=1.0, n=4, jet=0):
    """same for the pigeon's head (head units, scale from HM)"""
    for s in (1, -1):
        for i in range(n):
            u = (t * 1.6 + i / n + .2 * s) % 1; p = (.55 + .05 * u, s * (.66 + .1 * u), .0 - .9 * u) if not jet else (.5 + .3 * u, s * (.7 + 1.7 * u), .2 + 1.3 * u - 2.6 * u * u); F.blob(ap(HM, p), (.85 * k, .8 * k, 1.3 * k), '#9fdcff', 1, .02, mat='wet')
def doorwall(F, a=0, w=760, h=620, col='#efe8da', wood='#7a4526', glow=1):
    """white wall across y with a double door in the middle, faces -x (towards the people inside: put it with yaw 90 behind them); a = opening of both leaves in deg (swing inwards). Sun outside"""
    for s in (1, -1): bx(F, (0, s * (w / 4 + 36), h / 2), (12, w / 2 - 72, h), col, seed=2 + s); bx(F, (-5, s * 76, 112), (12, 9, 224), wood, seed=4); m = Tr(-4, s * 71, 0) @ Rz(s * a); bx(F, (0, -s * 35.5, 108), (6, 70, 214), mix(wood, '#ffffff', .10), m, seed=5); [bx(F, (-3.6, -s * 35.5, z), (2, 48, 66), wood, m, seed=6) for z in (62, 152)]; F.blob((-5.5, -s * 62, 104), (3, 3, 3), '#f0b428', 2, .02, m, mat='horn')
    bx(F, (0, 0, (h + 222) / 2), (12, 144, h - 222), col, seed=7); bx(F, (-5, 0, 226), (12, 162, 9), wood, seed=8)
    for s in (1, -1):                                                      # wood panels along the wall
        bx(F, (-5.5, s * (w / 4 + 42), 60), (3, w / 2 - 84, 120), wood, seed=19)
        for i in range(5): y = s * (108 + 58 * i); bx(F, (-6.5, y, 60), (4, 55, 120), mix(wood, '#ffffff', .06), seed=20 + i); bx(F, (-9, y, 62), (3, 38, 84), wood, seed=30 + i)
        bx(F, (-8, s * (w / 4 + 42), 122), (9, w / 2 - 84, 6), mix(wood, '#000000', .1), seed=40)
    if glow: F.add([(9, -72, 0), (9, 72, 0), (9, 72, 222), (9, -72, 222)], [(0, 2, 1), (0, 3, 2), (0, 1, 2), (0, 2, 3)], '#fff2cf', 'glow')
def mac(F, p, full=1.0, k=1.0, seed=1, yaw=0):
    """one foil pan of mac and cheese, 46 x 30, 8 high; full 1..0 (0 = scraped clean with a few noodles)"""
    M = Tr(*p) @ Rz(yaw) @ Sc(k); q = np.random.RandomState(seed); s = '#eef1f5'; _M = F.M; F.M = _M @ M; _shell(F, -23, 23, -15, 15, 0, 8, 1.4, s, seed, 'horn'); bx(F, (0, 0, .8), (44, 28, 1.2), s, mat='horn'); [F.tube([(-24, y, 8), (24, y, 8)], 1.2, '#e6ebf2', 5, mat='horn', side=(0, 0, 1), lump=.1) for y in (-15.5, 15.5)]; [F.tube([(x, -16, 8), (x, 16, 8)], 1.2, '#e6ebf2', 5, mat='horn', lump=.1, side=(0, 0, 1)) for x in (-23.5, 23.5)]
    if full > .04: F.tube([(-14, 0, 5 * full), (0, 0, 5.6 * full), (14, 0, 5 * full)], (12.8, 13, 12.8), '#f08a10', 12, .32 * full, side=(0, 0, 1), lump=.05, seed=seed)
    n = int(60 * full) + 5
    for i in range(n):
        x, y, a = q.uniform(-16.5, 16.5), q.uniform(-9, 9), q.uniform(0, 6.28); z = 1.6 + 8.0 * full * (1 - .25 * (y / 12) ** 2); r = 3.1; F.tube([(x + r * math.cos(b + a), y + r * math.sin(b + a), z + .5 * math.sin(b * 2)) for b in (0, .8, 1.6, 2.4)], 1.45, ('#ffb31f', '#ff9d10', '#ffc640', '#e8790c')[i % 4], 5, seed=i, lump=.04)
    F.M = _M
def table(F, L_=230, W_=110, cloth='#ffffff'):
    """long food table, top z 78, long side = y, front faces -x... use yaw 90 to show the long side to the camera"""
    bx(F, (0, 0, 76), (W_, L_, 4), cloth, seed=1); n = 44
    for s in (1, -1): V = [p for i in range(n + 1) for y in [-L_ / 2 + L_ * i / n] for p in ((s * W_ / 2, y, 78), (s * (W_ / 2 + 2 + 2.2 * (i % 2)), y, 34))]; F.add(V, [t for i in range(n) for a in [2 * i] for t in ((a, a + 1, a + 2), (a + 1, a + 3, a + 2), (a, a + 2, a + 1), (a + 1, a + 2, a + 3))], cloth, 'clay', seed=2)
    for x in (-W_ / 2 + 8, W_ / 2 - 8):
        for y in (-L_ / 2 + 8, L_ / 2 - 8): F.tube([(x, y, 0), (x, y, 75)], 2.4, '#8a8f9a', 6, mat='horn', lump=0)
def nine(F, full=1.0):
    """nine pans on table(): 3 x 3. full = number or list of nine"""
    for i in range(9): mac(F, (-34 + 34 * (i // 3), -70 + 70 * (i % 3), 78.4), full if np.isscalar(full) else full[i], seed=i + 1, yaw=90)
def steam(F, p, t, seed=0, k=1.0, n=4):
    """soft white puffs rising"""
    for i in range(n): u = (t * .5 + i / n + seed * .37) % 1; r = k * (1.2 + 3.2 * u) * math.sin(math.pi * min(1, u * 1.15 + .02)) ; r > .3 and F.blob(A3(p) + [2.5 * math.sin(5 * u + seed), 2.5 * math.cos(4 * u + seed), 32 * u * k], (r, r, r * 1.3), '#ffffff', 2, .05, seed=i)
