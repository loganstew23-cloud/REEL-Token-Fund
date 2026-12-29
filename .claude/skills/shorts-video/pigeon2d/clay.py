"""CLAY cast (PIGEON series from part 3): lumpy flat-facet clay bodies + sculpted realistic heads that talk. Real 3D, so any camera angle works.
  F = Fig(); ...add parts...; F.build(name, (x, y, z), scale, yaw)          model space: +x = ahead, +y = its left, z up. yaw 0 looks right on screen, 180 left, -90 at the camera.
Bodies: F.blob / F.tube / F.fluff = clay with fixed topology (no flicker). Heads: distance fields (ell, cap, sm) -> marching cubes, + eyeballs, teeth, tongue, strands of hair.
  human_head(F, M, who, open, round, ...)  dog_head(F, M, breed, open, ...)  pigeon_head(F, M, open, ...)      M = 4x4 matrix head space -> model space
Nothing here is keyframed: call it with the pose of this moment."""
import math, numpy as np, bpy
from skimage.measure import marching_cubes
from lp2d import rgb, mix
f32 = np.float32
def lin(c): c = np.asarray(c, float); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def L(c): return lin(rgb(c))
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
# ------------------------------------------------------------------ matrices
def Tr(x, y=0, z=0): m = np.eye(4); m[:3, 3] = (x, y, z); return m
def Sc(s): return np.diag([s, s, s, 1.0]) if np.isscalar(s) else np.diag([*s, 1.0])
def _r(i, j, d): m = np.eye(4); a = math.radians(d); m[i, i] = m[j, j] = math.cos(a); m[i, j] = -math.sin(a); m[j, i] = math.sin(a); return m
def Rx(d): return _r(1, 2, d)
def Ry(d): return _r(2, 0, d)                       # + = nose DOWN
def Rz(d): return _r(0, 1, d)                       # + = turn to its left
def ap(M, p): p = np.asarray(p, float); return p @ M[:3, :3].T + M[:3, 3]
# ------------------------------------------------------------------ distance fields (p: (n, 3))
def sm(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def cut(a, b, k): return -sm(-a, b, k)               # a without b
def ell(p, c, r):
    q = p - np.array(c, f32); r = np.array(r, f32); a = np.sqrt(((q / r) ** 2).sum(1)); b = np.sqrt(((q / (r * r)) ** 2).sum(1)) + 1e-6; return a * (a - 1) / b
def cap(p, a, b, ra, rb, sy=1.0):
    """round cone from a to b; sy squeezes it sideways (y)"""
    a, b = np.array(a, f32), np.array(b, f32); q = p - a; d = b - a; t = np.clip(q @ d / (d @ d), 0, 1); e = q - t[:, None] * d; e[:, 1] /= sy; return np.sqrt((e * e).sum(1)) - (ra + (rb - ra) * t)
def rotp(p, c, deg):
    """points turned back by deg round the y axis at c: a part evaluated there is swung DOWN by deg"""
    if abs(deg) < 1e-4: return p
    a = math.radians(-deg); q = p - np.array(c, f32); s, k = math.sin(a), math.cos(a); return np.stack([q[:, 0] * k + q[:, 2] * s, q[:, 1], -q[:, 0] * s + q[:, 2] * k], 1).astype(f32) + np.array(c, f32)
def surf(f, lo, hi, st):
    """marching cubes, fine only near the surface"""
    lo, hi = np.array(lo, float), np.array(hi, float); B = 6; nb = np.ceil((hi - lo) / (st * B)).astype(int); bc = np.stack(np.meshgrid(*[np.arange(n) for n in nb], indexing='ij'), -1).reshape(-1, 3)
    d = f(((bc + .5) * B * st + lo).astype(f32)); near = np.abs(d) < st * B * 1.5; V = np.repeat(np.repeat(np.repeat(d.reshape(nb), B, 0), B, 1), B, 2).astype(f32)
    o = np.stack(np.meshgrid(*[np.arange(B)] * 3, indexing='ij'), -1).reshape(-1, 3); ix = (bc[near][:, None] * B + o).reshape(-1, 3); V[ix[:, 0], ix[:, 1], ix[:, 2]] = f((ix * st + lo).astype(f32))
    v, t, n, _ = marching_cubes(V, 0, spacing=(st,) * 3); return v + lo, t[:, ::-1], n
def grad(f, p, e=.03):
    g = np.stack([f((p + np.eye(3, dtype=f32)[i] * e).astype(f32)) - f((p - np.eye(3, dtype=f32)[i] * e).astype(f32)) for i in range(3)], 1); return g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-9)
def snapto(f, p, n=3):
    for _ in range(n): p = p - grad(f, p) * f(p.astype(f32))[:, None] * .95
    return p
_SEED = {}
def seeds(key, f, lo, hi, n, st=.5, keep=None):
    """n points spread over the resting surface, always the same ones (hair roots)"""
    if key not in _SEED:
        v, t, _ = surf(f, lo, hi, st); a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; w = np.linalg.norm(np.cross(b - a, c - a), axis=1); r = np.random.RandomState(7); k = r.choice(len(t), n, p=w / w.sum()); u = np.sort(r.rand(n, 2), 1)
        p = a[k] * u[:, :1] + b[k] * (u[:, 1:] - u[:, :1]) + c[k] * (1 - u[:, 1:])
        if keep is not None: p = p[keep(p) > r.rand(len(p))]
        _SEED[key] = p
    return _SEED[key]
# ------------------------------------------------------------------ figure = parts by material
_ICO = {}
def ico(n):
    if n not in _ICO:
        g = (1 + 5 ** .5) / 2; v = [(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)]
        t = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
        v = [np.array(a) / np.linalg.norm(a) for a in v]
        for _ in range(n):
            m = {}; q = []
            def mid(a, b):
                k = (min(a, b), max(a, b))
                if k not in m: w = v[a] + v[b]; v.append(w / np.linalg.norm(w)); m[k] = len(v) - 1
                return m[k]
            for a, b, c in t: x, y, z = mid(a, b), mid(b, c), mid(c, a); q += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
            t = q
        _ICO[n] = np.array(v), np.array(t)
    return _ICO[n]
MATS = 'clay skin wet horn hair glow'.split()
class Fig:
    def __init__(s, cast=(1, 1, 1)): s.P = []; s.cast = np.array(cast, float); s.M = np.eye(4)
    def add(s, v, t, col, mat='clay', M=None, jit=0, seed=1):
        """col: one colour, or (n, 3) linear per point; clay = flat facets with a little colour jitter per facet"""
        v = np.asarray(v, float); t = np.asarray(t); rest = v; c = np.broadcast_to(L(col), (len(v), 3)) if isinstance(col, str) or np.ndim(col) == 1 else np.asarray(col); w = ap(s.M if M is None else s.M @ M, v)
        if mat == 'clay': j = np.random.RandomState(seed).uniform(1 - (jit or .045), 1 + (jit or .045), len(t)); c = np.repeat(c[t].mean(1) * j[:, None], 3, 0); w = w[t].reshape(-1, 3); rest = rest[t].reshape(-1, 3); t = np.arange(len(w)).reshape(-1, 3)
        s.P.append((w, t, c, MATS.index(mat), rest))
    def blob(s, c, r, col, n=2, lump=.07, M=None, seed=1, mat='clay', spike=0):
        """fat clay ball; spike = tufts like the fluffy dog's coat. col may be a function(unit points) -> linear colours"""
        v, t = ico(n); q = np.random.RandomState(seed); k = 1 + q.uniform(-lump, lump, len(v))
        if spike: k = k + spike * (q.rand(len(v)) < .42)
        s.add(v * k[:, None] * np.array(r) + np.array(c), t, col(v) if callable(col) else col, mat, M, seed=seed)
    def tube(s, pts, rad, col, n=8, sq=1.0, M=None, seed=1, lump=.05, mat='clay', side=(0, 1, 0), ends=True):
        """limb through pts (few), rad per point; sq squeezes it along `side`"""
        P = np.array(pts, float); R_ = np.broadcast_to(np.array(rad, float), (len(P),)); q = np.random.RandomState(seed); V, F_ = [], []; m = len(P); sd = np.array(side, float)
        if ends: a, b = P[0] - P[1], P[-1] - P[-2]; a /= np.linalg.norm(a) + 1e-9; b /= np.linalg.norm(b) + 1e-9; P = np.concatenate([[P[0] + a * R_[0] * .55], P, [P[-1] + b * R_[-1] * .55]]); R_ = np.concatenate([[R_[0] * .55], R_, [R_[-1] * .55]]); m += 2
        for i in range(m):
            d = P[min(i + 1, m - 1)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d) + 1e-9; u = sd - d * (sd @ d)
            if np.linalg.norm(u) < .05: u = np.array([0, 0, 1.0]) - d * d[2]
            u /= np.linalg.norm(u); w = np.cross(d, u)
            for j in range(n): a = 2 * math.pi * (j + .5 * (i % 2)) / n; V.append(P[i] + R_[i] * (1 + q.uniform(-lump, lump)) * (u * math.cos(a) * sq + w * math.sin(a)))
        for i in range(m - 1):
            for j in range(n):
                a, b = i * n + j, i * n + (j + 1) % n
                F_ += [(a, b, a + n), (b, b + n, a + n)] if i % 2 == 0 else [(a, b, b + n), (a, b + n, a + n)]
        V += [P[0], P[-1]]; F_ += [(len(V) - 2, (j + 1) % n, j) for j in range(n)] + [(len(V) - 1, (m - 1) * n + j, (m - 1) * n + (j + 1) % n) for j in range(n)]
        s.add(V, F_, col, mat, M, seed=seed)
    def strands(s, p, d, ln, w, col, M=None, bend=(0, 0, -.3), jit=.35, seg=3, seed=3, cj=.12, mat='hair'):
        """hair / fur: p roots, d directions, ln length, w width (cm); numbers or one per root. bend is added along the strand."""
        n = len(p)
        if not n: return
        q = np.random.RandomState(seed); d = d + q.normal(0, jit, (n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); ln = np.broadcast_to(ln, (n,)) * q.uniform(.7, 1.25, n); w = np.broadcast_to(w, (n,)); sd = np.cross(d, q.normal(0, 1, (n, 3))); sd /= np.linalg.norm(sd, axis=1, keepdims=True); bend = np.broadcast_to(np.array(bend, float), (n, 3))
        V = []
        for i in range(seg + 1): a = i / seg; c = p + (d * a + bend * a * a) * ln[:, None]; h = (w * (1 - a) ** .7 * .5)[:, None]; V += [c - sd * h, c + sd * h] if i < seg else [c]
        m = np.arange(n); T_ = []
        for i in range(seg): a, b = 2 * i * n + m, (2 * i + 1) * n + m; e = (2 * i + 2) * n + m; T_ += [np.stack([a, b, e], 1)] if i == seg - 1 else [np.stack([a, b, e], 1), np.stack([b, (2 * i + 3) * n + m, e], 1)]
        c = np.broadcast_to(L(col) if isinstance(col, str) else np.asarray(col), (n, 3)) * q.uniform(1 - cj, 1 + cj, (n, 1)); s.add(np.concatenate(V), np.concatenate(T_), np.tile(c, (2 * seg + 1, 1)), mat, M)
    def eyeball(s, c, r, look, iris, M=None, white='#efe9e2', ir=.52, pr=.24, wet=1):
        """look = direction of the gaze in head space. Rings sit exactly on the edge of pupil and iris."""
        k = np.array(look, float); k /= np.linalg.norm(k); u = np.cross(k, (0, 0, 1.0)); u /= np.linalg.norm(u); w = np.cross(u, k); A = 40; ai, ap_ = math.asin(ir), math.asin(pr)
        rings = [0, ap_ * .6, ap_ * .98, ap_ * 1.06, ap_ + (ai - ap_) * .35, ap_ + (ai - ap_) * .7, ai * .93, ai, ai * 1.07, ai * 1.5, 1.1, 1.5, 2.0, 2.6]; V, C_, T_ = [], [], []; q = np.random.RandomState(4); st = q.uniform(.72, 1.25, A); I = L(iris); K = np.array([.004, .003, .004]); Wh = L(white)
        for i, th in enumerate(rings):
            for j in range(A):
                a = 2 * math.pi * j / A; bulge = 1 + .035 * max(0, 1 - (th / (ai * 1.15)) ** 2); V.append(np.array(c) + r * bulge * (k * math.cos(th) + math.sin(th) * (u * math.cos(a) + w * math.sin(a))))
                C_.append(K if i <= 2 else I * st[j] * (1.35 if i == 4 else 1.0 if i <= 5 else .42) if i <= 7 else Wh * (.8 if i == 8 else 1) * (1 - np.array([0, .10, .11]) * (i > 10)))
        for i in range(len(rings) - 1):
            for j in range(A): a, b = i * A + j, i * A + (j + 1) % A; T_ += [(a, a + A, b), (b, a + A, b + A)]
        s.add(V, T_, np.array(C_), 'wet', M)
    def build(s, name, loc, k=1.0, yaw=0, tilt=0, roll=0):
        """k = metres per model unit; tilt + = nose down"""
        n = 0; V, T_, C_, I, R_ = [], [], [], [], []
        for v, t, c, m, r in s.P: V.append(v); T_.append(t + n); C_.append(c); I.append(np.full(len(t), m)); R_.append(r); n += len(v)
        V, T_, C_, I, R_ = (np.concatenate(a) for a in (V, T_, C_, I, R_)); me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', (V * k).astype(f32).ravel())
        me.loops.add(len(T_) * 3); me.loops.foreach_set('vertex_index', T_.astype('i').ravel()); me.polygons.add(len(T_)); me.polygons.foreach_set('loop_start', np.arange(0, len(T_) * 3, 3, dtype='i'))
        me.polygons.foreach_set('material_index', I.astype('i')); me.polygons.foreach_set('use_smooth', (I > 0)); col = np.ones((len(V), 4), f32); col[:, :3] = np.clip(C_ * s.cast, 0, 1)
        me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', col.ravel()); me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', R_.astype(f32).ravel()); me.update(calc_edges=True)
        for m in MATS: me.materials.append(material(m))
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = (math.radians(roll), math.radians(tilt), math.radians(yaw)); return o
def material(kind):
    m = bpy.data.materials.get('clay_' + kind)
    if m: return m
    m = bpy.data.materials.new('clay_' + kind); m.use_fake_user = True; m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; p = N['Principled BSDF']; a = N.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; K.new(a.outputs[0], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = dict(clay=.6, skin=.5, wet=.06, horn=.32, hair=.55, glow=.5)[kind]; p.inputs['Specular IOR Level'].default_value = dict(clay=.3, skin=.4, wet=.6, horn=.5, hair=.25, glow=0)[kind]
    if kind == 'glow': K.new(a.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = 5      # flames, lamps
    if kind == 'skin':                                                     # pores and tiny folds
        p.inputs['Subsurface Weight'].default_value = .12; p.inputs['Subsurface Radius'].default_value = (1, .35, .2); p.inputs['Subsurface Scale'].default_value = .012
        r = N.new('ShaderNodeAttribute'); r.attribute_name = 'rest'; n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 3.2; n.inputs['Detail'].default_value = 5; n.inputs['Roughness'].default_value = .65; b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .28; b.inputs['Distance'].default_value = .004
        K.new(r.outputs['Vector'], n.inputs['Vector']); K.new(n.outputs[0], b.inputs['Height']); K.new(b.outputs[0], p.inputs['Normal'])
    return m
def noise(p, s, seed=0):
    """cheap smooth mottling, -1..1"""
    r = np.random.RandomState(seed); o = 0
    for _ in range(5): k = r.normal(0, 1, 3); o = o + np.sin(p @ (k / np.linalg.norm(k)) * s * r.uniform(.6, 1.6) + r.uniform(0, 6))
    return o / 3
def lerp(a, b, w): return a * (1 - w[:, None]) + b * w[:, None]
# ------------------------------------------------------------------ HUMAN HEAD (cm; 0 = between the eyes, chin z -11.5, crown z +12)
EYE, ER = (6.9, 3.15, 0.0), 1.24; HINGE = (-1.0, 0, -3.0)
def _lids(p, e, r, up, lo, w, k=.4, side=1, tw=0):
    """(ball of skin round an eye, opening between the lids). up / lo = degrees of the lid edges, tw turns the slit outwards"""
    q = p - np.array(e, f32); a = math.radians(tw * side); x = q[:, 0] * math.cos(a) + q[:, 1] * math.sin(a); y = -q[:, 0] * math.sin(a) + q[:, 1] * math.cos(a); an = np.degrees(np.arctan2(q[:, 2], np.maximum(x, 1e-3))); b = np.clip(1 - (y / (r * w)) ** 2, -.4, 1)
    o = np.minimum(np.minimum(up * b - an, an - lo * b), 80 * b) * math.pi / 180 * r; return np.sqrt((q * q).sum(1)) - r * 1.16, np.where(x > 0, -o, 1.0)
def head_field(P, o=0, rd=0, sml=0, up=26, lo=-20, brow=0, peek=0):
    w, fat, old, jaw = P.get('w', 1.0), P.get('fat', 0), P.get('old', 0), P.get('jaw', 1.0); nz = P.get('nose', 1.0); lp = P.get('lips', 1.0); J = 17 * o; mw = 2.55 * (1 - .32 * rd) * (1 + .16 * sml)
    def f(p, part=None):
        q = p.copy(); q[:, 1] = np.abs(q[:, 1]) / w; j = rotp(q, HINGE, J)
        d = sm(ell(q, (-1, 0, 4.4), (9.3, 7.5, 7.9)), ell(q, (1.6, 0, -3.4), (6.2, 5.9, 7.2)), 2.0)
        d = sm(d, sm(cap(j, (-1.5, 5.1 * jaw, -5.0), (5.6, 1.4, -10.0), 1.5, 1.7), ell(j, (6.7, 0, -10.2), (1.9, 2.3 * jaw, 1.7)), 1.4), 2.0); d = sm(d, ell(j, (3.0, 0, -8.6), (4.6, 3.9, 3.0 + fat)), 1.6)
        d = sm(d, cap(q, (7.2, .9, 1.9 + .3 * brow), (5.9, 4.5, 2.1 + .6 * brow), .95, .8), 1.1); d = cut(d, ell(q, (8.6, 3.2, .1), (1.9, 1.9, 1.35)), 1.1)      # brow, socket
        d = sm(d, ell(q, (5.0, 4.4, -2.9 + .5 * sml), (2.5, 2.1 + .5 * fat, 1.7)), 1.4)                                                          # cheek
        d = sm(d, ell(j * .5 + q * .5, (6.4, 0, -6.6), (2.5, 3.3, 2.7)), 1.0)                                                                  # round the teeth
        n = sm(cap(q, (7.6, 0, .9), (9.9, 0, -3.2), .72, .95 * nz), ell(q, (10.25, 0, -3.55), (1.15, 1.15 * nz, 1.0)), .5); n = sm(n, ell(q, (9.15, 1.35 * nz, -3.85), (1.15, .85, .85)), .45); n = cut(n, ell(q, (9.95, .72 * nz, -4.65), (.62, .36, .55)), .25); d = sm(d, n, .55)
        if old: d = cut(d, cap(q, (8.4, 2.3, -3.6), (7.0, 3.7, -7.2), .22, .12), .55); d = cut(d, cap(q, (7.6, 2.4, -1.9), (6.4, 4.4, -1.75), .16, .1), .35)      # folds
        for i in range(3): d = cut(d, cap(q, (8.3 - i * .45, 0, 3.6 + 1.25 * i), (6.9 - i * .45, 4.0, 3.9 + 1.25 * i), .10 + .08 * old, .05), .3) if old else d
        y = q[:, 1] / mw; cz = .55 * sml * y * y; bow = .22 * np.exp(-((y - .28) / .2) ** 2) - .12 * np.exp(-(y / .14) ** 2)
        x0 = 9.05 + .55 * rd - 1.55 * y * y; U = np.sqrt((q[:, 0] - x0 + .1) ** 2 + ((q[:, 2] + 6.35 - cz - bow * lp) * 1.0) ** 2) - .52 * lp * np.sqrt(np.clip(1 - y * y, .02, 1)); U = np.maximum(U, (np.abs(y) - 1.02) * mw)
        LL = np.sqrt((j[:, 0] - x0 + .25) ** 2 + (j[:, 2] + 7.35 - cz * .8) ** 2) - .60 * lp * np.sqrt(np.clip(1 - y * y, .02, 1)); LL = np.maximum(LL, (np.abs(y) - 1.02) * mw); lips = np.minimum(U, LL)
        gap = 9.2 * math.sin(math.radians(J)); mz = -6.86 - gap * .5; cav = ell(q, (7.9, 0, mz), (3.4, mw * .93, .07 + gap * .52)); d = sm(d, lips, .35); d = cut(d, cav, .12)
        a_ = .50; u, v_ = q[:, 0] + .9, q[:, 1] - 7.15; l = np.stack([u * math.cos(a_) - v_ * math.sin(a_), u * math.sin(a_) + v_ * math.cos(a_), q[:, 2] + .1], 1); l[:, 0] += .28 * (l[:, 2] - 0) * .5      # ear: leans back, stands off a little
        E = sm(ell(l, (-1.0, .1, .5), (1.55, .42, 2.25)), ell(l, (-.55, .05, -1.9), (.75, .36, .95)), .5); hx = np.sqrt(((l[:, 0] + 1.05) / 1.12) ** 2 + ((l[:, 2] - .55) / 1.72) ** 2); E = cut(E, np.sqrt(((hx - 1) * 1.1) ** 2 + (l[:, 1] - .56) ** 2) - .20 + .3 * ss(-.6, -1.4, l[:, 2]), .12)
        E = cut(E, ell(l, (-.45, .62, -.35), (.62, .50, .95)), .18); E = sm(E, ell(l, (.25, .30, -.45), (.30, .28, .5)), .15); d = sm(d, E, .35) if not P.get('noear') else d
        a, b = _lids(q, EYE, ER, up + (46 * peek * (p[:, 1] > 0) if peek else 0), lo, 1.22, tw=8); d = sm(d, a, .55); d = np.maximum(d, -b)
        if part: return d, lips, cav, b, E
        return d
    return f
WHO = dict(
 oldman=dict(skin='#8a5a3e', hair='#8b8d98', brow='#9a9ca6', beard=1, old=1, nose=1.18, lips=1.0, iris='#4a2c18', cut='short'),
 poopman=dict(skin='#e0a884', hair='#5a3520', brow='#4e2e1c', stub=1, fat=.8, nose=1.1, lips=.8, iris='#4f7f9a', cut='short', w=1.04),
 lady=dict(skin='#c98d66', hair='#2a1a16', brow='#2a1a16', w=.93, jaw=.88, nose=.86, lips=1.2, iris='#5b3a1e', cut='long', lash=1),
 staff=dict(skin='#6b432f', hair='#17110f', brow='#17110f', w=.95, jaw=.92, nose=1.05, lips=1.25, iris='#3a2214', cut='bun', lash=1),
 stoneman=dict(skin='#7a4a30', hair='#2a1a14', brow='#2a1a14', beard='mous', nose=1.05, lips=1.1, iris='#5a3418', cut='short', jaw=1.05),
 cop=dict(skin='#e3ac8a', hair='#6a3a20', brow='#5a3018', beard='mous', fat=.5, nose=1.15, lips=.85, iris='#4a6f8f', cut='short', w=1.02),
 auntie=dict(skin='#5e3826', hair='#1a1210', brow='#1a1210', fat=.6, old=.5, w=1.0, jaw=.95, nose=1.05, lips=1.3, iris='#3a2214', cut='bun', lash=1),
 tank=dict(skin='#c08a66', hair='#15100e', brow='#15100e', beard=1, fat=.9, nose=1.25, lips=1.0, iris='#3a2a1a', cut='bald', w=1.08, jaw=1.15),
 sculptor=dict(skin='#e8b896', hair='#d8d4cc', brow='#cfcac0', beard=1, old=1, nose=1.2, lips=.85, iris='#5a7a8a', cut='bun', w=.96),
 teen=dict(skin='#9a6240', hair='#120d0c', brow='#120d0c', w=.94, jaw=.9, nose=.95, lips=1.15, iris='#3a2214', cut='bun'),
 tourist=dict(skin='#f0bfa2', hair='#d9b25a', brow='#b88f45', fat=.5, nose=1.05, lips=.9, iris='#5a8fb0', cut='short', w=1.02),
 gran=dict(skin='#c99a78', hair='#e6e4e6', brow='#c9c6c6', old=1, w=.95, nose=1.0, lips=.95, iris='#4a3a28', cut='bun', lash=1),
 jogger=dict(skin='#edbd9b', hair='#c0622c', brow='#a5532a', w=.98, nose=.95, lips=.9, iris='#5d8a55', cut='short', stub=.3))
_HC = {}
def _hline(x, y): return np.interp(x, (-9, -4.6, -3.2, -1.6, .8, 2.6, 4.2, 6.4, 9), (-6.5, -6.0, -1.0, 3.0, 2.6, 2.2, 4.6, 6.3, 6.9)) - .05 * np.minimum(y, 5) ** 2 * (x > 5)
def hair_field(P, hat=False):
    """the hair as one solid shape over the skull; strands lie on it"""
    h = head_field({**P, 'noear': 1}); w = P.get('w', 1.0); C_ = P['cut']
    def f(p):
        q = p.copy(); q[:, 1] = np.abs(q[:, 1]) / w; up = q[:, 2] - _hline(q[:, 0], q[:, 1]); d = np.maximum(h(p) - np.minimum(dict(short=.95, long=.9, bun=.55)[C_], .12 + .45 * np.maximum(up, 0)), -up * .7)
        if C_ == 'long':
            k = ell(q, (-2.4, 0, 4.4), (9.7, 8.7, 9.2)); k = sm(k, ell(q, (-4.6, 0, -6.5), (5.2, 7.9, 12.5)), 3.0); k = cut(k, ell(q, (10.2, 0, -3.8), (9.6, 6.9, 11.6)), .8); k = cut(k, cap(q, (6, 0, 12.9), (-4, 0, 14.4), .45, .3), .8); d = sm(d, k, .5)
        if C_ == 'bun': d = sm(d, ell(q, (-6.6, 0, 13.2), (3.7, 3.9, 3.5)), .5)
        return np.maximum(d, q[:, 2] - 5.6) if hat else d
    return f
def hair(F, M, who, st, den, hat=False):
    P = WHO[who]
    if P['cut'] == 'bald': return
    f = hair_field(P, hat); C_ = P['cut']; bx = ((-13, -11, -20), (9.5, 11, 17.5)); H = L(P['hair']); q = 1 / math.sqrt(den); pole = np.array(dict(short=(-4.5, 1.0, 12.5), long=(2.5, 0, 14.0), bun=(-6.6, 0, 11.0))[C_])
    if ('hs', who, st, hat) not in _HC:
        v, t, n = surf(f, *bx, max(st, .25)); an = np.arctan2(v[:, 1], v[:, 0] - pole[0]); c = H * (.62 + .22 * np.sin(an * 61 + 2 * noise(v, .5, 4)) + .10 * np.sin(an * 23))[:, None]; _HC['hs', who, st] = v, t, c
    v, t, c = _HC['hs', who, st]; F.add(v, t, c, 'hair', M)
    if hat: return
    r = seeds((who, 'hs'), f, *bx, int(dict(short=15000, long=12000, bun=9000)[C_]), .5)[:int(dict(short=15000, long=12000, bun=9000)[C_] * den)]; k_ = (who, 'flow', len(r))
    if k_ not in _HC:
        r2 = snapto(f, r, 2); g = grad(f, r2); d = r2 - pole; d = d / (np.linalg.norm(d, axis=1, keepdims=True) + 1e-6); d = -d if C_ == 'bun' else d
        if C_ == 'long': d = d * .5 + [-.25, 0, -.9]
        if C_ == 'bun': b = np.linalg.norm(r2 - [-6.6, 0, 13.2], axis=1) < 4.6; d[b] = np.cross(r2[b] - [-6.6, 0, 13.2], (.35, .2, 1.0)) / 3.8
        d = d - g * (d * g).sum(1, keepdims=True); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-6; _HC[k_] = r2, d, g
    r2, d, g = _HC[k_]; F.strands(r2 - g * .05, d + g * dict(short=.30, long=.06, bun=.05)[C_], dict(short=1.5, long=4.5, bun=2.6)[C_], .15 * q, P['hair'], M, g * -.18, dict(short=.22, long=.06, bun=.06)[C_], 3, cj=.35)
def capp(F, M, col='#c8343c'):
    """baseball cap in clay"""
    N = 14; V = [(-1.4, 0, 14.6)]; T_ = []
    for i in range(1, 5):
        a = i / 4 * math.pi / 2
        for j in range(N): b = 2 * math.pi * (j + .5 * (i % 2)) / N; V.append((-1.4 + 10.2 * math.sin(a) ** .8 * math.cos(b), 9.0 * math.sin(a) ** .8 * math.sin(b), 5.0 + 9.4 * math.cos(a) ** .9 - .9 * (math.cos(b) < 0) * (i == 4)))
    for j in range(N): T_.append((0, 1 + j, 1 + (j + 1) % N))
    for i in range(3):
        for j in range(N):
            a, b = 1 + i * N + j, 1 + i * N + (j + 1) % N; T_ += [(a, a + N, b), (b, a + N, b + N)] if (i + 1) % 2 == 0 else [(a, a + N, b + N), (a, b + N, b)]
    F.add(V, T_, col, 'clay', M, seed=3); F.blob((-1.4, 0, 14.5), (.9, .9, .5), col, 1, M=M)
    B = []; n = 9
    for z in (0, .55):
        for k in range(n + 1): y = -7.4 + 14.8 * k / n; e = math.sqrt(max(0, 1 - (y / 7.6) ** 2)); B += [(5.2 + 2.2 * e, y, 5.3 + z), (6.6 + 9.0 * e, y * .98, 5.0 + z - 1.1 * (y / 7.4) ** 2)]
    m = 2 * (n + 1); T_ = []
    for k in range(n): a = 2 * k; T_ += [(a, a + 2, a + 1), (a + 1, a + 2, a + 3), (m + a, m + a + 1, m + a + 2), (m + a + 1, m + a + 3, m + a + 2), (a + 1, a + 3, m + a + 1), (a + 3, m + a + 3, m + a + 1)]
    F.add(B, T_, '#a3262e', 'clay', M, seed=2)
def human_head(F, M, who='oldman', open=0, round=0, smile=0, brow=0, lid=0, gaze=(0, 0), st=.27, tongue=0, hat=False, peek=0):
    """open = mouth 0..1, round = lips pushed out (o, u), lid 0 awake .. 1 shut, gaze = (left/right, up/down) -1..1. peek 0..1 = with lid=1 only HIS LEFT eye opens. st = mesh step in cm: .2 close-up, .3 mid, .45 far"""
    P = WHO[who]; o = f32(open); up = (27 + 6 * max(0, brow)) * (1 - lid) - 19 * lid; lo = -19 + 1.5 * smile; f = head_field(P, open, round, smile, up, lo, brow, peek); bx = ((-11.5, -10, -14.6), (12.6, 10, 13.4)); key = (who, st, round_(peek), round_(open), round_(round), round_(smile), round_(up, 30), round_(brow))
    if key not in _HC:
        if len(_HC) > 60: _HC.clear()
        v, t, n = surf(f, *bx, st); d, lips, cav, b, E = f(v.astype(f32), 1); S = L(P['skin']); w = P.get('w', 1); y = np.abs(v[:, 1]) / w; c = np.tile(S, (len(v), 1)); R = S * np.array([1.12, .62, .55])
        c = lerp(c, R, .38 * np.exp(-((v[:, 0] - 10) ** 2 + y ** 2 + (v[:, 2] + 3.6) ** 2) / 3.5) + .30 * np.exp(-((y - 4.6) ** 2 + (v[:, 2] + 3) ** 2) / 5) * (v[:, 0] > 2) + .16 * ss(.3, 0, E)); c = lerp(c, S * .60, .55 * np.exp(-(((v[:, 0] - 8) ** 2 + (y - 3.2) ** 2 + ((v[:, 2] + .3) * 1.1) ** 2) / 3.2)))
        c *= (1 + .07 * noise(v, .55, 3) + .05 * noise(v, 2.2, 5))[:, None]
        if P.get('stub'): c = lerp(c, S * .45 + L(P['hair']) * .2, .5 * P['stub'] * ss(-4.4, -6.2, v[:, 2]) * ss(1.5, 5, v[:, 0] + .3 * -v[:, 2]) * ss(.3, .8, lips))
        lc = S * np.array([.80, .42, .42]) if P.get('lash') is None else S * .4 + L('#a8303c') * .6; c = lerp(c, lc, .9 * ss(.16, -.02, lips) * (v[:, 0] > 5)); inn = ss(.22, .0, cav) * ss(9.2, 8.3, v[:, 0]); c = lerp(c, np.array([.10, .012, .014]), inn)
        c = lerp(c, S * .14 if P.get('lash') is None else np.array([.01, .008, .01]), .85 * ss(.20, .02, np.abs(b)) * (np.abs(v[:, 2]) < 1.6) * (v[:, 0] > 6.6) * (y > 1.6) * (y < 4.8))
        _HC[key] = v, t, c
    v, t, c = _HC[key]; F.add(v, t, c, 'skin', M); w = P.get('w', 1); J = 17 * open; jr = lambda p: rotp(np.asarray(p, f32), HINGE, -J)
    for s in (1, -1): F.eyeball((EYE[0], s * EYE[1] * w, EYE[2]), ER, (1, .55 * gaze[0] - s * .02, .45 * gaze[1]), P['iris'], M)
    if open > .04:                                                          # teeth and tongue
        for z, x0, h, jj in ((-6.72, 8.35, .62, 0), (-7.15, 8.05, .50, 1)):
            for i in range(-4, 5):
                a = i * .50; q = np.array([x0 - .16 * a * a, a * (1 - .2 * round), z]); q = jr(q[None])[0] if jj else q; V, T_ = ico(2); V = np.sign(V) * np.abs(V) ** .45; F.add(V * (.17, .235, h * .62 * (1 - .04 * abs(i))) + q, T_, '#efe6d6', 'horn', M)
        q = jr([[6.4, 0, -7.7 + .3 * tongue]])[0]; V, T_ = ico(2); F.add(V * (2.0, 1.55, .5) + q, T_, '#c8566a', 'wet', M)
    rest = head_field(P); near = lambda p, n=3: snapto(f, p, n)
    def roots(tag, n, keep, st_=.5): return seeds((who, tag), rest, *bx, n, st_, keep)
    def jawed(p): k = ss(-4.5, -7.0, p[:, 2]) * ss(-1, 4, p[:, 0]); return near(p + (jr(p) - p) * k[:, None])
    den = 1.0 if st < .25 else .7 if st < .4 else .4; q = 1 / math.sqrt(den)
    def lipd(p): return rest(p.astype(f32), 1)[1]
    r = roots('brow', 60000, lambda p: ((p[:, 0] > 5) & (np.abs(p[:, 2] - 2.25 + .12 * (np.abs(p[:, 1]) / w - 3) ** 2) < .42) & (np.abs(np.abs(p[:, 1]) / w - 3.3) < 2.0)) * .5); r = near(r + [0, 0, .45 * brow]); F.strands(r, np.stack([.6 + 0 * r[:, 0], np.sign(r[:, 1]) * .9, .25 + 0 * r[:, 0]], 1), .75 if not P.get('old') else 1.05, .07, P['brow'], M, (0, 0, -.35), .22, 2)
    if P.get('beard'):
        def kb(p): y = np.abs(p[:, 1]) / w; a = np.maximum(ss(-5.0, -6.0, p[:, 2]) * (p[:, 0] > -2.5), ((np.abs(y - 6.2) < 2.2) & (p[:, 2] < 1) & (np.abs(p[:, 0] - 1.2) < 1.9))); a = a if P['beard'] != 'mous' else a * (p[:, 2] > -6.3) * (y < 3.0) * (p[:, 0] > 6); return a * (lipd(p) > .16) * (p[:, 2] > -12.4) * ~((y < .5) & (np.abs(p[:, 2] + 8.6) < .3))
        mo = P['beard'] == 'mous'; r = jawed(roots('beard', int((70000 if mo else 9000) * den), kb)); g = grad(f, r)
        if mo: F.strands(r, g * .55 + np.stack([0 * r[:, 0], np.sign(r[:, 1]) * .75, -.35 + 0 * r[:, 0]], 1), 1.5, .16 * q, P['hair'], M, (0, 0, -.25), .18, 3, cj=.32)
        else: F.strands(r, g * .75 + [0, 0, -.55], 1.0 + 1.9 * ss(-7, -11, r[:, 2]), .15 * q, P['hair'], M, (0, 0, -.5), .28, 3, cj=.32)
    hair(F, M, who, st, den, hat)
    if hat: (hat if callable(hat) else capp)(F, M)                          # hat = True (cap) or a function(F, M head matrix)
    if P.get('lash'):
        for s in (1, -1): a = np.linspace(-.95, .95, 22); th = np.radians(up * (1 - (a / 1.22) ** 2 * .9)); r = np.stack([EYE[0] + ER * 1.2 * np.cos(th) * np.sqrt(1 - (a * .8) ** 2), s * w * EYE[1] + a * ER * s, ER * 1.2 * np.sin(th)], 1); F.strands(r, np.stack([.8 + 0 * a, s * (.25 + .5 * a), .35 + 0 * a], 1), .75, .09, '#0c0809', M, (0, 0, .6), .06, 3)
def round_(x, n=12): return int(np.round(float(x) * n))
# ------------------------------------------------------------------ DOG HEAD (cm; 0 = between the eyes)
def _two(a, b, f): return lambda v: lerp(np.tile(L(a), (len(v), 1)), L(b), f(v))
DOG = dict(                                                                 # len / wid / hgt of the muzzle, skull width, ear kind, fur (cm), colours
 fluffy=dict(ln=8.0, wd=1.12, sk=1.08, ear='flop', earc='#d99a52', fur=3.9, col='#fbf5e6', c2='#fffdf6', n=20000, iris='#4a2a14', size=1.0),
 sausage=dict(ln=10.2, wd=.78, sk=.90, ear='long', earc='#6e3418', fur=.55, col='#8c4522', c2='#c98448', n=9000, iris='#4a2412', size=.72),
 bulldog=dict(ln=3.6, wd=1.55, sk=1.28, ear='rose', earc='#b98a62', fur=.45, col='#d9b088', c2='#fbf3e6', n=9000, iris='#4a2814', under=1, wr=1, size=.95),
 poodle=dict(ln=9.2, wd=.72, sk=.86, ear='pom', earc='#c78c7c', fur=1.0, col='#e2aa9b', c2='#e8b6a8', n=6000, iris='#2c1a12', curl=1, size=.86),
 spotty=dict(ln=9.0, wd=.95, sk=.98, ear='flop', earc='#1b191d', fur=.5, col='#f7f5f0', c2='#f7f5f0', n=9000, iris='#6a4422', spots=1, size=.95),
 ugly=dict(ln=3.0, wd=.92, sk=1.0, ear='bat', earc='#a77f74', fur=.5, col='#b98f80', c2='#8d7471', n=1500, iris='#3a2a20', bug=1, under=1, wisp=1, size=.62),
 cat=dict(ln=1.7, wd=.80, sk=1.02, ear='prick', earc='#4a4c58', fur=.8, col='#5a5d6b', c2='#eceaf0', n=9000, iris='#b7d63a', size=.7),
 shiba=dict(ln=6.6, wd=.92, sk=1.05, ear='prick', earc='#c9742f', fur=1.2, col='#d98438', c2='#fdf1df', n=9000, iris='#3a2010', size=.85))
DH = (-3.4, 0, -3.2)
def dog_field(P, o=0, up=38, lo=-34, ang=0):
    ln, wd, sk = P['ln'], P['wd'], P['sk']; J = 27 * o; un = P.get('under', 0); bug = P.get('bug', 0); er = 1.15 * (1.32 if bug else 1); e = (1.5 + .3 * bug, 2.75 * sk + .25 * bug, 1.4)
    def f(p, part=None):
        q = p.copy(); q[:, 1] = np.abs(q[:, 1]); j = rotp(q, DH, J)
        d = ell(q, (-3.6, 0, 1.4), (6.4, 5.3 * sk, 5.4)); d = sm(d, ell(q, (-2.8, 3.2 * sk, -2.0), (3.8, 2.3, 3.2)), 1.6)
        m = cap(q, (.6, 0, -1.4), (ln, 0, -2.2), 2.9 * (.6 + .4 * wd), 2.0 * (.75 + .25 * wd), wd); m = sm(m, ell(q, (ln - 1.0, 1.15 * wd, -3.0), (2.4, 1.35 * wd, 1.75)), .8); d = sm(d, m, 1.5)
        d = sm(d, ell(q, (1.6, 1.9 * sk, 3.0), (1.3, 1.5, .85)), 1.0)
        d = cut(d, cap(q, (ln + 1.6, 0, -2.2), (ln + .2, 0, -4.4), .10, .06), .3)                                                               # split lip
        if P.get('wr'):
            for i in range(3): d = cut(d, cap(q, (3.6 - i * 1.0, 0, 1.0 + 1.5 * i), (1.6 - i * .9, 4.2, .2 + 1.6 * i), .2, .1), .5)
            d = sm(d, ell(q, (ln - 1.0, 3.0, -4.2), (2.4, 1.5, 2.6)), .9)
        jw = cap(j, (-2.0, 0, -4.4), (ln - .6 + 1.4 * un, 0, -4.7 + .5 * un), 1.9, 1.25 + .3 * un, max(.8, wd)); mid = rotp(q, DH, J * .5); cav = ell(mid, (ln * .45 + .6, 0, -3.75), (ln * .55 + 1.6, 1.55 * wd, .10 + 3.4 * math.sin(math.radians(J * .5)) * (.35 + ln / 14)))
        d = sm(d, jw, .30 + .3 * (1 - o)); d = cut(d, cav, .22)
        a, b = _lids(q, e, er, up + ang * 0, lo, 1.25, tw=24); d = sm(d, a, .7); d = np.maximum(d, -b)
        if part: return d, cav, b, jw
        return d
    f.e, f.er, f.J = e, er, J; return f
def dog_head(F, M, breed='fluffy', open=0, lid=0, gaze=(0, 0), ear=0, st=.32, tongue=1, sway=0, angry=0):
    """open = jaws 0..1, ear = lift of the ears (-1 flat .. 1 up), tongue 0..1 how far it hangs, sway its swing in cm"""
    P = DOG[breed]; bug = P.get('bug', 0); up = (40 + 16 * bug - 16 * angry) * (1 - lid) - 30 * lid; lo = -32 - 10 * bug; f = dog_field(P, open, up, lo); ln, wd, sk = P['ln'], P['wd'], P['sk']; bx = ((-11, -9.5, -13.5), (ln + 4.5, 9.5, 8.4)); key = ('d', breed, st, round_(open), round_(up, .2)); jr = lambda p: rotp(np.asarray(p, f32), DH, -f.J)
    A, B = L(P['col']), L(P['c2']); spots = np.random.RandomState(11).uniform((-9, -6, -5), (ln, 6, 7), (26, 3))
    def coat(v):
        y = np.abs(v[:, 1]); w = np.maximum(ss(1.0, 4.0, v[:, 0]) * ss(1.2, -.8, v[:, 2] - .12 * (v[:, 0] - 2)), ss(-3, -5.5, v[:, 2])); c = lerp(np.tile(A, (len(v), 1)), B, w); c = lerp(c, B, .8 * np.exp(-(((y - 1.9 * sk) / .7) ** 2 + ((v[:, 2] - 3.6) / .5) ** 2)) * (breed in ('sausage', 'shiba')))
        if P.get('spots'): c = lerp(c, np.array([.012, .011, .013]), ss(1.45, 1.15, np.min(np.linalg.norm(v[:, None] - spots[None], axis=2), 1)))
        if breed == 'bulldog': c = lerp(c, B, ss(1.2, .8, np.abs(v[:, 1])) * (v[:, 0] > -4))
        return c * (1 + .06 * noise(v, .8, 2))[:, None]
    if key not in _HC:
        if len(_HC) > 60: _HC.clear()
        v, t, n = surf(f, *bx, st); d, cav, b, jw = f(v.astype(f32), 1); c = coat(v) * (.93 if P['fur'] < 1 else .82); K = np.array([.012, .009, .010]); c = lerp(c, K, .92 * ss(.42, .16, np.abs(b)) * (v[:, 0] > .4) * (np.abs(v[:, 2] - 1.4) < 1.5) * (np.abs(v[:, 1]) > 1)); c = lerp(c, K, .9 * ss(.75, .35, np.abs(cav)) * (v[:, 0] > 0)); c = lerp(c, np.array([.26, .045, .055]), ss(.40, .18, cav)); _HC[key] = v, t, c
    v, t, c = _HC[key]; F.add(v, t, c, 'skin', M)
    for s in (1, -1): e = f.e; F.eyeball((e[0], s * e[1], e[2]), f.er, (1, s * (.32 + .35 * bug) + .5 * gaze[0], .4 * gaze[1] + .04), P['iris'], M, ir=.74 if not bug else .60, pr=.42 if not bug else .30)
    nz = lambda p: cut(sm(ell(p, (ln + 1.75, 0, -1.15), (1.15, 1.55 * (.7 + .3 * wd), 1.05)), ell(p, (ln + 1.3, 0, -1.9), (1.0, .8, .9)), .5), np.minimum(ell(p, (ln + 2.75, .62, -1.2), (.75, .34, .36)), ell(p, (ln + 2.75, -.62, -1.2), (.75, .34, .36))), .2)
    if ('nose', breed) not in _HC: _HC['nose', breed] = surf(nz, (ln, -2.2, -3.4), (ln + 3.4, 2.2, .6), .14)[:2]
    nv, nt = _HC['nose', breed]; F.add(nv, nt, dict(ugly='#4a3537', cat='#e58a98').get(breed, '#19161a'), 'horn', M)
    if open > .06 or P.get('under'):
        for s in (1, -1):
            for x, z, h, jj in ((ln - .1, -3.3, -1.5, 0), (ln - .5 + 1.3 * P.get('under', 0), -4.2, 1.5, 1), (ln - 2.2, -3.5, -.7, 0), (ln - 2.6, -4.3, .7, 1)):
                if open <= .06 and not jj: continue
                b = np.array([[x, s * 1.12 * wd, z], [x + .1, s * 1.12 * wd, z + h]]); b = jr(b) if jj else b; F.tube(b, (.30, .04), '#f3ead8', 6, M=M, mat='horn', lump=0)
    if open > .06 or bug:
        a = jr([[1, 0, -4.3], [ln * .6, 0, -4.1], [ln + .6, 0, -4.25]]); g = 3.6 * tongue; e = a[-1]; F.tube([*a, e + [.9, sway * .3, -.35 - .2 * g], e + [1.2, sway * .7, -.65 * g - .4], e + [1.0, sway, -1.1 * g - .5]], np.array([1.2, 1.35, 1.35, 1.3, 1.35, .95]) * (.65 + .35 * wd), '#e8677c', 12, sq=1.0, M=M, mat='wet', lump=.02) if tongue else None
        if tongue: F.tube([a[-1] + [-1.5, 0, 1.0], e + [.95, sway * .3, .85 - .2 * g], e + [2.35, sway * .7, -.6 * g - .2], e + [1.95, sway, -.95 * g - .5]], (.16, .2, .2, .1), '#b8485c', 6, M=M, mat='wet', lump=0)
    rest = dog_field(P); r = seeds((breed, 'fur'), rest, *bx, P['n'], .5, lambda p: ((rest(p.astype(f32), 1)[1] > .5) & (np.abs(rest(p.astype(f32), 1)[2]) > .25) & (np.linalg.norm(p - [ln + 1.6, 0, -1.3], axis=1) > 1.7)) * 1.0)
    k = ss(-3.2, -4.6, r[:, 2]) * ss(-3, 1, r[:, 0]); c = coat(r); p = snapto(f, r + (jr(r) - r) * k[:, None], 2); g = grad(f, p); d = np.stack([-1.0 + 0 * r[:, 0], .25 * np.sign(r[:, 1]), -.25 + 0 * r[:, 0]], 1); far = np.linalg.norm(p - [ln, 0, -2], axis=1); fl = P['fur'] * (.28 + .72 * ss(2.5, 11.5, far)) if P['fur'] > 2 else P['fur']
    e = np.min([np.linalg.norm(p - [f.e[0] + .8, s * f.e[1], f.e[2]], axis=1) for s in (1, -1)], 0); fl = fl * (.25 + .75 * ss(1.6, 4.0, e))
    F.strands(p, g * (.45 if P['fur'] < 2 else .8) + d * .8, fl, np.clip(.10 + .032 * fl, .1, .22), c, M, (-.1, 0, -.5), .22, 3, cj=.12)
    if P.get('wisp'): q = p[p[:, 2] > 4.6][:110]; F.strands(q, np.stack([.1 * q[:, 0], .25 * q[:, 1], 1 + 0 * q[:, 0]], 1), 6.5, .16, '#efe6d8', M, (-.4, 0, -.3), .22, 5)
    ec = P['earc']; fur_e = lambda b, n=900, ln_=.7: None
    for s in (1, -1):                                                       # ears: clay slabs like in the chosen design, with a furry edge
        if P['ear'] in ('flop', 'long'):
            q = 1.35 if P['ear'] == 'long' else 1.0; pts = np.array([(-3.4, s * 4.3 * sk, 5.0), (-3.6, s * (6.2 * sk + 1.2 * ear), 4.6 + 1.5 * ear), (-3.0, s * (7.2 * sk + 3.2 * max(0, ear)), .8 * q + 3.5 * ear), (-2.4, s * (7.3 * sk + 4 * max(0, ear)), -3.4 * q + 6 * ear)]); F.tube(pts, np.array([1.3, 1.9, 2.5, 1.8]) * (.9 + .1 * q), ec, 9, .36, M, seed=5 + s, mat='skin')
        elif P['ear'] in ('prick', 'bat'):
            q = 1.7 if P['ear'] == 'bat' else 1.0; b = np.array([-4.2, s * 3.7 * sk, 4.6]); tip = b + [-1.2 - 3 * max(0, -ear), s * (1.0 + 2.2 * (q - 1) + 1.5 * max(0, -ear)), 5.6 * q * (1 - .4 * max(0, -ear))]; F.tube([b, b * .55 + tip * .45, tip], (2.3 * q ** .4, 1.75 * q ** .5, .25), ec, 9, .42, M, seed=5, mat='skin', side=(1, 0, 0)); F.tube([b + [1.0, 0, .5], b * .55 + tip * .45 + [.75, 0, 0], tip + [.1, 0, -.6]], (1.4, 1.1, .12), '#e3a596', 7, .3, M, mat='skin', side=(1, 0, 0))
        elif P['ear'] == 'rose': b = np.array([-3.8, s * 4.9 * sk, 4.6]); F.tube([b, b + [-.6, s * 1.5, 1.6 + ear], b + [1.0, s * 2.7, .3]], (1.5, 1.3, .4), ec, 8, .4, M, mat='skin')
        elif P['ear'] == 'pom': F.blob((-3.4, s * 6.2, -1.5 + 2 * ear), (2.7, 2.1, 4.2), ec, 3, .10, M, seed=8 + s, spike=.16)
    if P['ear'] == 'pom': F.blob((-3.6, 0, 7.6), (4.7, 4.5, 3.9), P['col'], 3, .09, M, seed=3, spike=.16)
# ------------------------------------------------------------------ PIGEON HEAD (unit = radius of his head)
def _pf(o=0, up=30, lo=-60):
    def f(p, part=None):
        q = p.copy(); q[:, 1] = np.abs(q[:, 1]); d = sm(ell(q, (-.05, 0, .05), (1.12, .90, .98)), ell(q, (.55, 0, -.10), (.72, .55, .56)), .35); d = sm(d, cap(q, (-.15, 0, -.4), (-.35, 0, -1.7), .80, .92), .4)
        d = sm(d, ell(q, (.45, .60, .42), (.42, .26, .14)), .22); a, b = _lids(q, (.50, .60, .16), .34, up, lo, 1.3, tw=52); d = sm(d, a, .14); d = np.maximum(d, -b); return (d, b, a) if part else d
    return f
def _beak(p, k):
    q = p.copy(); q[:, 1] = np.abs(q[:, 1])
    if k == 0: d = sm(cap(q, (.95, 0, .06), (1.75, 0, .02), .31, .20, .85), cap(q, (1.75, 0, .02), (2.12, 0, -.25), .20, .07, .8), .12); d = np.maximum(d, -(q[:, 2] + .16 + .10 * ss(1.7, 2.1, q[:, 0]))); return d
    if k == 1: return sm(ell(q, (1.18, .15, .30), (.36, .19, .17)), ell(q, (1.02, .20, .24), (.24, .20, .20)), .1)
    d = cap(q, (.85, 0, -.19), (1.86, 0, -.21), .26, .085, .85); return np.maximum(d, q[:, 2] + .175)
def pigeon_head(F, M, open=0, lid=.4, gaze=(0, 0), st=.055, tuft=0, cast=None):
    """open = beak 0..1 (follow mouth.json), lid .4 = his usual unimpressed half-shut eye, gaze -1..1"""
    up = 48 * (1 - lid) - 52 * lid; f = _pf(open, up); key = ('p', st, round_(up, .25)); G = lambda v: lerp(np.tile(L('#8493bd'), (len(v), 1)), L('#5f6f9c'), ss(-.2, .9, v[:, 2])) * (1 + .10 * noise(v, 5, 2))[:, None]
    if key not in _HC:
        v, t, n = surf(f, (-1.7, -1.6, -1.55), (1.7, 1.6, 1.4), st); d, b, a = f(v.astype(f32), 1); c = G(v); g = ss(-.35, -1.2, v[:, 2]); c = lerp(c, L('#22a07f'), g); rg = ss(.17, .03, a) * ss(.03, .012, np.abs(v[:, 1]) * 0); hd = v[:, 0] > .3; c = lerp(c, L('#cfc6cf'), .85 * ss(.13, .05, a) * hd * (np.abs(v[:, 1]) > .3)); c = lerp(c, np.array([.02, .014, .018]), .9 * ss(.05, .012, np.abs(b)) * ss(.10, .02, a) * (np.abs(v[:, 1]) > .3)); _HC[key] = v, t, c
    v, t, c = _HC[key]; F.add(v, t, c, 'skin', M)
    for s in (1, -1): F.eyeball((.50, s * .60, .16), .34, (.62 + .1 * gaze[0] * s, s * .80 + .28 * gaze[0], .30 * gaze[1]), '#ff7a12', M, ir=.80, pr=.40, white='#f3e6d8')
    J = 30 * open; H = (.55, 0, -.16)
    for k, cc, m, bx in ((0, None, 'horn', ((.5, -.45, -.5), (2.3, .45, .5))), (1, '#f3ece4', 'skin', ((.6, -.5, 0), (1.7, .5, .6))), (2, '#4a4250', 'horn', ((.5, -.4, -.6), (2.1, .4, .1)))):
        if ('bk', k) not in _HC: _HC['bk', k] = surf(lambda p: _beak(p, k), *bx, .035)[:2]
        bv, bt = _HC['bk', k]
        if k == 0: cc = lerp(np.tile(L('#575060'), (len(bv), 1)), L('#26222c'), ss(1.3, 2.05, bv[:, 0])); cc = lerp(cc, L('#c2566a'), ss(-.13, -.158, bv[:, 2]) * ss(1.95, 1.7, bv[:, 0]))
        if k == 2: cc = lerp(np.tile(L(cc), (len(bv), 1)), L('#c2566a'), ss(-.21, -.178, bv[:, 2]) * ss(1.8, 1.6, bv[:, 0])); bv = rotp(bv.astype(f32), H, -J)
        F.add(bv, bt, cc, m, M)
    if open > .03: q = rotp(np.array([[.8, 0, -.17], [1.2, 0, -.13], [1.62, 0, -.15 + .1 * open]], f32), H, -J * .8); F.tube(q, (.12, .11, .03), '#e07488', 8, M=M, mat='wet', lump=0); g = rotp(np.array([[.75, 0, -.2]], f32), H, -J * .5)[0]; V, T_ = ico(2); F.add(V * (.30, .24, .06 + .28 * open) + g, T_, '#6e1f2c', 'skin', M)
    r = seeds(('p', 'fe'), _pf(), (-1.7, -1.6, -1.5), (1.7, 1.6, 1.4), 9000, .09, lambda p: (_pf()(p.astype(f32), 1)[2] > .055) & (np.linalg.norm(p - [1.12, 0, .1], axis=1) > .36)); c = lerp(G(r), L('#27b08c'), ss(-.35, -1.15, r[:, 2] + .16 * np.random.RandomState(2).normal(0, 1, len(r)))); g = grad(f, r, .01); F.strands(r, g * .22 + [-.75, 0, -.45], .11 + .17 * ss(.9, -.4, r[:, 0]), .055 + .03 * ss(.9, .2, r[:, 0]), c * 1.04, M, (0, 0, -.2), .10, 2, cj=.16)      # small feathers
    for i, (a, l) in enumerate(((-34, .55), (-14, .72), (8, .62), (26, .42))): a = math.radians(a - 8 - 16 * tuft); b = np.array([-.12 + .09 * i, .04 * (-1) ** i, .92]); F.tube([b, b + [math.sin(a) * l * .5, .03, math.cos(a) * l * .5], b + [math.sin(a) * l - .08, .05 * (-1) ** i, math.cos(a) * l]], (.075, .10, .02), '#a9b6dc', 5, .4, M, mat='clay', lump=.02, side=(0, 1, 0))
