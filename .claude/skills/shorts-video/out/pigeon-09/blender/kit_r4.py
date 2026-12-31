"""r4's own helpers (shots 26-33)."""
from world import *
import clay
from clay import _HC, MATS
def eye_m(HM, s, gaze=(0, 0), cross=0, up=0):
    """matrix on the front of the hawk's eye s (+1 / -1): x = out of the eye, z = up, 1 unit = eye radius"""
    k = unit(A3((.92, s * (.27 - .24 * cross) + .42 * gaze[0], .02 + .40 * gaze[1]))); y = unit(np.cross((0, 0, 1.0), k)); m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2] = k * .37, y * .37, np.cross(k, y) * .37; m[:3, 3] = A3((.58, s * .56, .14)) + k * .37 * 1.035; return HM @ m
def drumstick(F, M, k=1.0, t=0):
    """golden roast leg, flat enough to sit in a pupil; middle at 0, faces +x"""
    m = M @ Sc(k) @ Rx(38); F.blob((0, 0, .26), (.10, .36, .40), '#d9791c', 3, .02, m, mat='horn'); F.tube([(0, 0, 0), (0, 0, -.34)], (.22, .10), '#d9791c', 10, .4, m, side=(1, 0, 0), lump=0, mat='horn'); F.tube([(0, 0, -.32), (0, 0, -.62)], .075, '#fff6e2', 8, .6, m, side=(1, 0, 0), lump=0, mat='horn'); [F.blob((0, .085 * s, -.68), (.06, .10, .10), '#fff6e2', 2, 0, m, mat='horn') for s in (1, -1)]; F.blob((.09, .13, .40), (.03, .07, .13), '#ffd58a', 2, 0, m, mat='horn')
def glaze(F, i0=0, i1=None, tint=(1.12, 1.02, .66), k=.7):
    """BUTTERED: everything drawn since F.P index i0 gets shiny and a little yellow (feathers stick together)"""
    for j in range(i0, len(F.P) if i1 is None else i1):
        v, tt, col, m, r = F.P[j]
        if MATS[m] in ('clay', 'skin', 'hair'): F.P[j] = (v, tt, np.clip(np.asarray(col) * (1 - k + k * np.array(tint)), 0, 1), MATS.index('wet'), r)
from clay import _pf, round_, pigeon_head
def wink_head(st, lid, wink, side=1):
    """context: while it is open the pigeon's head has the lid of eye `side` closed by wink 0..1 (two meshes joined on the middle line, they are the same there)"""
    class C:
        def __enter__(s):
            key = lambda l: ('p', st, round_(48 * (1 - l) - 52 * l, .25)); l2 = lid + (1 - lid) * wink; s.k = key(lid)
            for l in (lid, l2):
                if key(l) not in _HC: pigeon_head(Fig(), np.eye(4), lid=l, st=st)
            s.old = _HC[s.k]; b = _HC[key(l2)]; V, T_, C_, n = [], [], [], 0
            for (v, t, c), sg in ((s.old, -side), (b, side)): t = t[v[t].mean(1)[:, 1] * sg > 0]; V.append(v); T_.append(t + n); C_.append(c); n += len(v)
            _HC[s.k] = np.concatenate(V), np.concatenate(T_), np.concatenate(C_)
        def __exit__(s, *a): _HC[s.k] = s.old
    return C()
def arm(F, B, q, tip, pole=(-.3, 1, -.4), fd=(-.7, .5, -.6), l=(33, 36), col=('#5d6884', '#454e68'), k=1.0, fl=27):
    """one wing of the hero that BENDS: from the shoulder to `tip` (body cm: head top about (22, 0, 70), beak tip (58, 0, 45)). q = +1 his left, -1 his right; pole / fd (elbow side, side the feathers hang to) are given for the left wing"""
    m = A3((1, q, 1)); r0 = A3((7, 14 * q, 8)); el, w = ik(r0, A3(tip), l[0], l[1], A3(pole) * m); d = unit(w - el); fd = unit(A3(fd) * m); g, d2 = col; F.tube([r0, el, w], (7 * k, 5.6 * k, 3.4 * k), g, 9, .8, B, seed=4)
    for j in range(11):
        u = j / 10; b_ = r0 + (el - r0) * min(1, u * 2) if u < .5 else el + (w - el) * (u * 2 - 1); v = unit(fd * (1 - u ** 2) + d * u ** 1.5 * 1.1); e = b_ + fl * k * (.85 + .1 * u) * v; ax = np.cross(v, d if abs(v @ d) < .98 else (el - r0)); F.tube([b_, (b_ + e) / 2, e], (4.4 * k, 5.2 * k, 2.0 * k), (d2, g, mix(g, '#ffffff', .15))[j % 3], 7, .32, B, seed=j, side=ax if np.linalg.norm(ax) > .05 else (1, 0, 0))
    return dict(tip=ap(B, w), dir=B[:3, :3] @ d, w=w, d=d)
def hero2(F, arms=(None, None), s=.5, wink=0, wside=1, akw=({}, {}), **k):
    """hero with bow tie whose wings can touch things: arms = (tip of the left, tip of the right) in body cm, None = folded. wink 0..1 of eye wside"""
    k = dict(lid=.36, st=.045) | k; i0 = len(F.P); w = 17 if k.get('legs', True) else 7
    with wink_head(k['st'], k['lid'], wink, wside): o = pigeon(F, s, **k)
    for i in (1, 0):
        if arms[i] is not None: del F.P[i0 + w + 4 * i:i0 + w + 4 * i + 4]
    o['arm'] = [None if arms[i] is None else arm(F, o['body'], (1, -1)[i], arms[i], **akw[i]) for i in (0, 1)]; bowtie(F, o); return o
def spoon(F, M=None, k=1.0):
    """spoon, bowl up +z, 0 = where the bowl starts, hollow side +x"""
    m = (np.eye(4) if M is None else M) @ Sc(k); s = '#dfe5ee'; F.tube([(0, 0, -16), (0, 0, -7), (0, 0, .4)], (1.2, .7, .7), s, 7, .5, m, side=(1, 0, 0), lump=0, mat='horn'); F.blob((0, 0, 4), (.9, 2.9, 4.4), s, 3, 0, m, mat='horn'); F.blob((.45, 0, 4), (.62, 2.4, 3.8), '#8f98a8', 3, 0, m, mat='horn')
def glint(name, p, u, r=.05, yaw=-90, col='#fff3c4'):
    """star flash that faces the camera, u 0..1 = its life"""
    if not 0 < u < 1: return
    k = math.sin(math.pi * u) ** .7
    def f(F):
        for i in range(4): a = math.radians(45 * i + 40 * u); l = (1.0, .5)[i % 2]; d = A3((0, math.cos(a), math.sin(a))) * l; F.tube([-d, -d * .15, d * .15, d], (.004, .055, .055, .004), col, 4, M=None, lump=0, ends=False, mat='glow', side=(1, 0, 0))
        F.blob((0, 0, 0), (.11,) * 3, '#ffffff', 2, 0, mat='glow')
    put(name, f, *p, yaw, k=r * k)
def spa_leg(F, B, q, u, seed=1):
    """a leg of the hero when he lies on his belly: knee behind him, u 0 = foot on the table, 1 = kicked up. B = body matrix"""
    a, k = A3((-22, 9 * q, -9)), A3((-40, 12 * q, -13)); an = math.radians(178 - 100 * u); d = A3((math.cos(an), .12 * q, math.sin(an))); f = k + 19 * d; F.tube([a, k, f], (4.4, 3.0, 2.5), '#e8697a', 8, M=B, seed=seed)
    n = unit(np.cross(d, (0, 1, 0))); n = n if u < .02 or n[0] < 0 else -n
    for b in (-34, 0, 34, 180): b = math.radians(b); l = 7 if abs(b) > 3 else 13; v = n * math.cos(b) * (1 if l == 13 else 1) + A3((0, 1, 0)) * math.sin(b) + d * .25; F.tube([f, f + v * l * .6, f + v * l], (2.2, 1.8, 1.0), '#e8697a', 6, M=B, seed=seed, lump=.08)
def palm(F, H, k=1.0, curl=0, col=('#4f2f1c', '#8a5530')):
    """big soft feather hand on top of the hawk's grip (H = o['hold'][i]): x = along the wing, y = back of the hand, z = across"""
    for j in range(5): z = (j - 2) * 4.4; sp = (j - 2) * 1.7; F.tube([(-6, 1.5, z * .8), (3, 3.6, z), (12, 1.6 - curl, z + sp), (19 - 1.2 * abs(j - 2), -3.2 - 2.2 * curl, z + 1.7 * sp)], (3.6 * k, 3.6 * k, 3.1 * k, 1.3 * k), col[j % 2], 8, .55, H, seed=j, side=(0, 1, 0), lump=.04)
def drips(F, M, pts, col='#ffd94a', seed=1):
    """melted butter that lies on something: loose flat drops / runs; pts = (x, y, z, radius, length down)"""
    for i, (x, y, z, r, l) in enumerate(pts): F.blob((x, y, z), (r, r * 1.1, r * .55), col, 2, .05, M, seed=seed + i, mat='wet'); l > .1 and F.tube([(x, y, z), (x * 1.02, y * (1 + .02 * l), z - l * .6), (x * 1.02, y * (1 + .03 * l), z - l)], (r * .5, r * .38, r * .55), col, 7, M=M, mat='wet', lump=0, seed=seed + i)
def coat(F, B, puff=1.0, col='#a7a795'):
    """smooth shiny butter coat over the hero's body blobs (B = o['body'], same puff)"""
    for c, r, s in (((0, 0, 0), (33.7, 19.6 * puff, 21.6 * puff), 2), ((14, 0, 3), (19.6, 17.1 * puff, 19.6 * puff), 3)): F.blob(c, r, col, 4, .006, B, seed=s, mat='wet')
from clay import snapto, grad
def on_head(p, up=.0):
    """(point on the pigeon's head next to p, normal), head units"""
    f = _pf(); q = snapto(f, np.array([p], np.float32), 6); n = unit(grad(f, q, .03)[0]); return q[0] + n * up, n
def smirk(F, HM, u, col='#3a2c34'):
    """dirty smile: the corners of his beak run up into the cheeks, u 0..1"""
    if u < .03: return
    for s, k in ((1, 1.0), (-1, .75)):
        P = [(1.25, .17 * s, -.17), (1.12, .30 * s, -.19 + .02 * u * k), (1.0, (.38 + .08 * u) * s, -.17 + .12 * u * k), (.95, (.42 + .10 * u) * s, -.13 + .20 * u * k)]; P = [on_head(p, .03)[0] for p in P]; F.tube(P, (.03, .05, .045, .012), col, 7, M=HM, lump=0, mat='skin')
def slab(F, M, w=5.2, l=5.2, h=1.5, col='#ffe04a', seed=2):
    """slice of butter with soft corners, lies in the xy plane of M"""
    V, T_ = ico(4); q = lambda a: np.sign(a) * np.abs(a) ** .32; F.add(np.stack([q(V[:, 0]) * w / 2, q(V[:, 1]) * l / 2, q(V[:, 2]) * h / 2], 1) * (1 + .03 * noise(V, 3, seed))[:, None], T_, col, 'wet', M)
def bow_at(F, m, col='#e3172e'):
    """the date bow tie on any matrix (x = front), body cm"""
    [F.tube([(0, 1.0 * s, 0), (.6, 6.0 * s, .3), (.4, 10.4 * s, .3)], (2.2, 4.6, 5.6), col, 8, .42, m, seed=3, lump=.04, side=(1, 0, 0)) for s in (1, -1)]; F.blob((1.0, 0, 0), (2.4, 2.5, 3.0), mix(col, '#000000', .22), 2, .03, m)
