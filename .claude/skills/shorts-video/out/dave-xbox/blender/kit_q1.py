"""q1 kit (shots 2, 3): bendy meshes (worm tie, badge, ghosts, long finger), biting bin, pepperoni eyes, swallowing couch lips."""
import world as W, bpy, bmesh, math
from world import *

# ------------------------------------------------------------------ MORPH: one mesh, new vertex positions on every key frame
class Morph:
    """verts/faces with material index per face; key(f, verts) on successive frames; done() bakes them to absolute shape keys (linear)."""
    def __init__(self, name, n, faces, mats, idx=None):
        self.name, self.n, self.faces, self.mats, self.idx, self.k = name, n, faces, mats, idx or [0] * len(faces), []
    def key(self, f, verts): self.k.append((f, [tuple(v) for v in verts]))
    def done(self):
        me = bpy.data.meshes.new(self.name); me.from_pydata(self.k[0][1], [], self.faces)
        for m in self.mats: me.materials.append(m)
        me.polygons.foreach_set('material_index', self.idx); me.update()
        o = bpy.data.objects.new(self.name, me); T.link(o); self.o = o
        for i, (f, v) in enumerate(self.k):
            kb = o.shape_key_add(name=f'k{i}', from_mix=False); kb.data.foreach_set('co', [c for p in v for c in p]); kb.interpolation = 'KEY_LINEAR'
        sk = me.shape_keys; sk.use_relative = False
        for i, (f, v) in enumerate(self.k): sk.eval_time = sk.key_blocks[i].frame; sk.keyframe_insert('eval_time', frame=f)
        for fc in LP.fcurves(sk):
            for p in fc.keyframe_points: p.interpolation = 'LINEAR'
        return o

class Bend(Morph):
    """Rest mesh in (s along, a sideways, o outwards) metres; key(f, path, side) lays it along path(s) -> point."""
    def __init__(self, name): self.name = name; self.v = []; self.faces = []; self.idx = []; self.mats = []; self.k = []
    def add(self, verts, faces, m):
        if m not in self.mats: self.mats.append(m)
        b = len(self.v); self.v += verts; self.faces += [tuple(b + i for i in f) for f in faces]; self.idx += [self.mats.index(m)] * len(faces)
    def tube(self, rings, mats, seg=8, skew=0.0, band=1):
        """rings = [(s, ra, ro[, a0, o0])]; mats cycle per band of rings; skew = diagonal bands."""
        for j, (r, q) in enumerate(zip(rings, rings[1:])):
            vs = []
            for R in (r, q):
                s, ra, ro, a0, o0 = (list(R) + [0, 0])[:5]
                for i in range(seg): c = math.cos(2 * math.pi * (i + .5) / seg); vs.append((s + skew * c * ra, a0 + ra * c, o0 + ro * math.sin(2 * math.pi * (i + .5) / seg)))
            fs = [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)]
            if j == 0: fs.append(tuple(range(seg))[::-1])
            if j == len(rings) - 2: fs.append(tuple(range(seg, 2 * seg)))
            self.add(vs, fs, mats[(j // band) % len(mats)])
    def ball(self, c, r, m, seg=8, ring=5):
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=1); bm.verts.index_update()
        r = r if isinstance(r, tuple) else (r,) * 3
        self.add([tuple(c[i] + r[i] * v.co[i] for i in range(3)) for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces], m); bm.free()
    def flat(self, pts, o, m): self.add([(s, a, o) for s, a in pts], [tuple(range(len(pts)))], m)
    def key(self, f, path, side, scale=1.0):
        C = {}; side = V(side)
        def fr(s):
            k = round(s, 4)
            if k not in C:
                p = V(path(s)); t = (V(path(s + .004)) - V(path(s - .004))).normalized(); b = (side - t * side.dot(t)).normalized(); C[k] = (p, b, t.cross(b))
            return C[k]
        out = []
        for s, a, o in self.v: p, b, n = fr(s); out.append(p + b * a * scale + n * o * scale)
        self.k.append((f, [tuple(v) for v in out]))

class Curve:
    """Smooth curve through points, by arc length; runs on straight beyond both ends."""
    def __init__(self, pts, n=12):
        P = [V(p) for p in pts]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; self.p = []
        for i in range(1, len(P) - 2):
            for j in range(n):
                t = j / n; a, b, c, d = P[i - 1:i + 3]; self.p.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
        self.p.append(P[-2]); self.l = [0]
        for a, b in zip(self.p, self.p[1:]): self.l.append(self.l[-1] + (b - a).length)
        self.L = self.l[-1]
    def at(self, s):
        import bisect
        i = max(0, min(len(self.p) - 2, bisect.bisect_right(self.l, s) - 1)); u = (s - self.l[i]) / (self.l[i + 1] - self.l[i]); return self.p[i] + (self.p[i + 1] - self.p[i]) * u

def show(objs, f, on):
    for o in objs: o.hide_render = not on; o.keyframe_insert('hide_render', frame=f)
def fam(o): return [o] + [x for c in o.children for x in fam(c)]
def kf(o, f, loc=None, rot=None, scale=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if rot is not None: o.rotation_euler = [rad(x) for x in rot]; o.keyframe_insert('rotation_euler', frame=f)
    if scale is not None: o.scale = scale if hasattr(scale, '__len__') else (scale,) * 3; o.keyframe_insert('scale', frame=f)
def pop(f, a, b, over=.25):
    """0 -> 1 between frames a and b with overshoot and settle."""
    u = (f - a) / (b - a)
    if u <= 0: return 0.0
    return 1 - math.exp(-4.2 * u) * math.cos(u * 4.6) * 1.0 if u < 3 else 1.0

def table_set():
    z, lid = pizza(open_=172); z.location = (-.2, -.06, .43); z.rotation_euler = (0, 0, rad(186))
    cyl('Can', .045, .045, .15, (.42, -.05, .505), mat('CanR', '#19b8c9', rough=.3, metal=.3), 10); cyl('CanT', .038, .038, .005, (.42, -.05, .582), mat('CanS', '#d5d8e0', rough=.3), 10); return z, lid
def hide_tv():
    for o in bpy.data.objects:
        if o.name.startswith(('TV', 'Stand', 'Con', 'Router')): o.hide_render = True

# ------------------------------------------------------------------ WORMS
def tie():
    """Blue-yellow office tie, 0.66 long; s=0 tail knot .. .66 = pointed head with two eyes."""
    b = Bend('TieW'); A, B = mat('TieA', '#2f6fe0', floor=.15), mat('TieB', '#ffd23a', floor=.15)
    prof = [(0, .022), (.03, .034), (.06, .03), (.08, .020), (.16, .024), (.24, .029), (.32, .034), (.40, .040), (.48, .046), (.56, .052), (.60, .050), (.64, .024), (.665, .004)]
    R = []
    for s in [.015 * i for i in range(45)]:
        q = next((p, n) for p, n in zip(prof, prof[1:]) if p[0] <= s <= n[0]); w = q[0][1] + (q[1][1] - q[0][1]) * (s - q[0][0]) / (q[1][0] - q[0][0]); R.append((s, w, .012 + .10 * w))
    b.tube(R, [A, A, A, B], 6, .55)
    for sg in (1, -1): b.ball((.612, sg * .024, .027), .019, mat('EyeW', '#fbf7ea', floor=.3)); b.ball((.622, sg * .024, .041), .009, mat('Ink', '#2a1210', floor=.05), 6, 4)
    return b
def badge():
    """Office badge with a photo of Dave (no letters); s=0 bottom .. .19, clip at the head end."""
    b = Bend('BadgeW'); w = mat('BadgeC', '#f4f1ea', floor=.2); n = 9
    vs = [(i / n * .19, sg * .068, o) for i in range(n + 1) for sg, o in ((-1, -.004), (1, -.004), (1, .004), (-1, .004))]
    b.add(vs, [tuple(4 * i + x for x in q) for i in range(n) for q in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))] + [(3, 2, 1, 0), (4 * n, 4 * n + 1, 4 * n + 2, 4 * n + 3)], w)
    def strip(s0, s1, hw, o, m, k=8):       # follows the bend
        v = [(s0 + (s1 - s0) * i / k, sg * hw((i / k)) if callable(hw) else sg * hw, o) for i in range(k + 1) for sg in (-1, 1)]; b.add(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(k)], m)
    strip(.160, .184, .058, .006, mat('BadgeB', '#e8402f')); strip(.030, .152, .050, .006, mat('BadgeP', '#46b8c8'))
    e = lambda p: (lambda u: p * math.sqrt(max(0, 1 - (2 * u - 1) ** 2)))
    strip(.040, .128, e(.030), .008, mat('BadgeS', '#d9b49a')); strip(.105, .140, lambda u: .030 - .012 * u, .010, mat('BadgeH', '#3a241a'), 4)
    strip(.030, .046, .042, .009, mat('BadgeT', '#f3e6c4'), 2)
    for sg in (1, -1): b.ball((.094, sg * .013, .012), (.011, .010, .006), mat('BadgeE', '#e02818', floor=.3), 7, 4); b.ball((.094, sg * .013, .018), (.004, .004, .003), mat('Ink', '#2a1210', floor=.05), 5, 3)
    strip(.060, .070, lambda u: .013 + .006 * u, .010, mat('Tooth', '#f7f2df', floor=.3), 2); strip(.012, .020, .04, .006, mat('BadgeG', '#9aa0b0'))
    b.tube([(.185, .012, .006), (.215, .012, .008), (.235, .018, .006)], [mat('Clip', '#c9ccd6', rough=.3, metal=.3)], 6)
    return b

class Bin:
    """Pedal bin that is a mouth: root (squash it), lid pivot (open deg), teeth round the rim, tongue."""
    def __init__(self, loc, rz=0):
        self.root = r = empty('BinR', loc, None, (0, 0, rad(rz))); s = mat('BinS', '#37b0a4', LP.pix_noise('bin', 8, .85, 1), 6, rough=.45, spec=.4); d = mat('BinD', '#1f6a68'); red = mat('BinIn', '#8a1626', floor=.16); t = mat('Tooth', '#f7f2df', floor=.3); R = .155
        loft('BinFoot', [(0, .135, .135), (.025, .135, .135)], d, r, seg=12)
        o = loft('BinBody', [(.02, .125, .125), (.12, .150, .150), (.24, .155, .155), (.30, R, R)], s, r, seg=14, cap=(True, False)); self.body = o
        loft('BinThr', [(.10, .09, .09), (.22, .13, .13), (.305, R - .012, R - .012)], red, r, seg=14, cap=(True, False))
        cyl('BinRimO', R + .012, R + .012, .02, (0, 0, .292), d, 14, r); cyl('BinRimI', R - .004, R - .004, .021, (0, 0, .2935), red, 14, r)
        for i in range(14):
            a = 2 * math.pi * i / 14; h = .045 if i % 2 else .034; cyl(f'BinT{i}', .017, .002, h, ((R - .014) * math.cos(a), (R - .014) * math.sin(a), .298), t, 4, r, base=True)
        self.lid = l = empty('BinLid', (0, R, .315), r); loft('BinLidM', [(0, R + .01, R + .01, 0, -R), (.03, R, R, 0, -R), (.055, .09, .09, 0, -R)], s, l, seg=14); cyl('BinLidI', R - .01, R - .01, .01, (0, -R, -.004), red, 14, l)
        for i in range(9): a = rad(180 + 180 * (i + .5) / 9); cyl(f'BinU{i}', .015, .002, .036, ((R - .02) * math.cos(a), -R + (R - .02) * math.sin(a), -.006), t, 4, l, rot=(rad(180), 0, 0), base=True)
        self.eyes = []
        for sg in (1, -1):
            b = ball(f'BinE{sg}', .034, (sg * .06, -R - .055, .062), mat('EyeW', '#fbf7ea', floor=.3), l, seg=8, ring=6); ball(f'BinEp{sg}', .016, (sg * .055, -R - .083, .066), mat('Ink', '#2a1210', floor=.05), l, seg=6, ring=4)
        self.ton = empty('BinTon', (0, -.02, .235), r); loft('BinTonM', [(0, .06, .03), (.09, .055, .022, 0, -.05), (.15, .045, .018, 0, -.125), (.17, .02, .01, 0, -.15)], mat('Tongue', '#ff6a78', floor=.12), self.ton, seg=8)
        box('BinPed', (.09, .08, .015), (0, -.17, .02), d, r)
    def key(self, f, open_, squash=1.0, tongue=1.0, tilt=0):
        w = 1 / math.sqrt(squash); kf(self.root, f, scale=(w, w, squash), rot=(tilt, 0, math.degrees(self.root.rotation_euler.z))); kf(self.lid, f, rot=(-open_, 0, 0)); kf(self.ton, f, scale=(1, max(.05, tongue), max(.05, tongue)))

# ------------------------------------------------------------------ PIZZA
def ghost_mat():
    k = ('g', 'GhostM')
    if k in LP._M: return LP._M[k]
    m = bpy.data.materials.new('GhostM'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    o = N.new('ShaderNodeOutputMaterial'); e = N.new('ShaderNodeEmission'); lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .45; r = N.new('ShaderNodeMix'); r.data_type = 'RGBA'
    A = [i for i in r.inputs if i.type == 'RGBA']; A[0].default_value = (*LP.lin('#bfeef2'), 1); A[1].default_value = (*LP.lin('#5fb4e8'), 1); L.new(lw.outputs['Facing'], r.inputs[0]); L.new(next(x for x in r.outputs if x.type == 'RGBA'), e.inputs[0]); e.inputs[1].default_value = .85
    t = N.new('ShaderNodeBsdfTransparent'); g = N.new('ShaderNodeNewGeometry'); mx = N.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; mx.inputs[1].default_value = .14; L.new(g.outputs['Backfacing'], mx.inputs[0])
    s = N.new('ShaderNodeMixShader'); L.new(mx.outputs[0], s.inputs[0]); L.new(e.outputs[0], s.inputs[1]); L.new(t.outputs[0], s.inputs[2]); L.new(s.outputs[0], o.inputs[0]); LP._M[k] = m; return m
def ghost(i, h=.20):
    """Steam ghost: s=0 tail tip .. h head; face on +o. mood by i."""
    b = Bend(f'Ghost{i}'); g = ghost_mat(); r = h * .30
    b.tube([(0, .002, .002), (h * .15, r * .22, r * .2), (h * .35, r * .55, r * .5), (h * .58, r * .95, r * .8), (h * .78, r, r * .85), (h * .92, r * .72, r * .6), (h, r * .22, r * .2)], [g], 10)
    k = mat('GhostK', '#26203c', floor=.1); pk = mat('GhostC', '#ff8fa8', floor=.5)
    for sg in (1, -1):
        b.ball((h * .80, sg * r * .38, r * .80), (r * .2, r * .12, r * .1), k, 7, 5); b.ball((h * .68, sg * r * .62, r * .60), (r * .1, r * .16, r * .08), pk, 6, 4)
        b.ball((h * .62, sg * r * 1.0, r * .35), (r * .16, r * .34, r * .16), g, 6, 4)
    if i % 2: b.ball((h * .66, 0, r * .82), (r * .17, r * .24, r * .1), k, 8, 5)
    else:
        q = [(h * .68 - r * .2 * math.cos(a), r * .32 * math.sin(a)) for a in (-1.3, -.65, 0, .65, 1.3)]
        for (s0, a0) in q: b.ball((s0, a0, r * .83), (r * .07, r * .11, r * .06), k, 5, 4)
    return b

class PepEyes:
    """Every pepperoni of pizza() is an eye: key(f, i, open 0..1, look)."""
    def __init__(self, z, cam, r=.0275):
        bpy.context.view_layer.update(); Mi = z.matrix_world.inverted(); red = mat('Pep', '#c8321f'); red2 = mat('PepL', '#a82616'); self.e = []; n = 0
        for i in range(8):
            for k in range(2):
                p = bpy.data.objects[f'Pizza_p{i}{k}']; c = p.location.copy(); d = ((Mi @ V(cam)) - c).normalized() * .75 + V((0, 0, .6)); d.normalize()
                b = empty(f'PeE{n}', c, z); b.rotation_euler = (-d).to_track_quat('Y', 'Z').to_euler(); ball(f'PeW{n}', r, (0, 0, 0), mat('PeEyeW', '#fff6da', floor=.3, rough=.35, spec=.5), b, seg=12, ring=8)
                g = empty(f'PeG{n}', (0, 0, 0), b); ball(f'PeI{n}', r * .56, (0, -r * .70, 0), mat('PeIris', '#7fbf2a', floor=.25), g, (1, .5, 1), seg=10, ring=6); ball(f'PeP{n}', r * .34, (0, -r * .90, 0), mat('Ink', '#2a1210', floor=.05), g, (.8, .4, 1.2), seg=8, ring=5); ball(f'PeGl{n}', r * .10, (r * .2, -r * .93, r * .25), glow('Glint', '#ffffff', 1.6), g, seg=5, ring=3)
                L = {}
                for nm, up in (('u', 1), ('l', -1)):
                    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=r * 1.13); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z * up < -1e-4], context='VERTS'); L[nm] = LP._obj(f'PeL{nm}{n}', bm, red if up > 0 else red2, b)
                self.e.append((b, g, L, c)); n += 1
    def key(self, f, i, op, look=(0, 0)):
        b, g, L, c = self.e[i]; s = .55 + .45 * min(1.25, op); kf(b, f, loc=c + V((0, 0, -.008 + .012 * op)), scale=s); o = max(0, min(1, op))
        kf(L['u'], f, rot=(46 - 100 * o, 0, 0)); kf(L['l'], f, rot=(36 + 22 * o, 0, 0)); kf(g, f, rot=(-look[1] * 28, 0, look[0] * 30))

# ------------------------------------------------------------------ COUCH MOUTH
class Lips:
    """A warm mouth growing out of the couch seat. key(f, grow 0..1, (a, b) opening half axes, wob)."""
    def __init__(self, c=(0, 1.13, .60), tilt=30, seg=28):
        self.c, self.t, self.seg = V(c), rad(tilt), seg; o1 = mat('CouchL', '#ee7434', LP.pix_noise('cs', 16, .86, 1), 3.0); lp = mat('LipIn', '#c8404a', floor=.12); dk = mat('LipD', '#4a0d18', floor=.12)
        n = 9; fs = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(n - 1) for i in range(seg)] + [tuple(range((n - 1) * seg, n * seg))]
        idx = [0 if j < 5 else 1 if j < 6 else 2 for j in range(n - 1) for i in range(seg)] + [2]; self.m = Morph('Lips', n * seg, fs, [o1, lp, dk], idx)
        self.v = V((0, math.cos(self.t), math.sin(self.t))); self.n = V((0, -math.sin(self.t), math.cos(self.t)))
    def key(self, f, g, ab, wob=0.0, c=None, fat=1.0):
        a, b = ab; w = .105 * fat; vs = []; C = V(c) if c else self.c
        rows = [(.50, .46, -.30), (.47, .42, -.12), (a + w * 1.9, b + w * 1.9, -.01), (a + w * 1.35, b + w * 1.35, .075), (a + w * .75, b + w * .75, .11), (a + w * .2, b + w * .2, .085), (a, b, .03), (a * .9, b * .9, -.05), (a * .6, b * .6, -.07)]
        for j, (ra, rb, h) in enumerate(rows):
            for i in range(self.seg):
                p = 2 * math.pi * i / self.seg; k = 1 + (.05 * wob * math.sin(3 * p + f * 1.9) if 2 <= j <= 5 else 0); hh = h + (.018 * wob * math.sin(2 * p - f * 1.6) if 2 <= j <= 5 else 0) + (.012 * (i % 2) if 3 <= j <= 4 else 0)
                vs.append(C + V((1, 0, 0)) * (ra * k * math.cos(p)) + self.v * (rb * k * math.sin(p)) + self.n * (hh * (.2 + .8 * g) - .34 * (1 - g)))
        self.m.key(f, vs)
    def done(self): return self.m.done()

class CushEyes:
    """Two button eyes in the back cushions: key(f, lid 0..1, look)."""
    def __init__(self, pos=((.44, 1.47, .88), (-.44, 1.47, .88)), r=.12):
        self.e = []; o1 = mat('CouchL', '#ee7434', LP.pix_noise('cs', 16, .86, 1), 3.0)
        for n, p in enumerate(pos):
            b = empty(f'CuE{n}', p); ball(f'CuW{n}', r, (0, 0, 0), mat('CuWm', '#ffe9b8', floor=.25, rough=.35, spec=.5), b, seg=12, ring=8); g = empty(f'CuG{n}', (0, 0, 0), b)
            ball(f'CuP{n}', r * .45, (0, -r * .82, 0), mat('Ink', '#2a1210', floor=.05), g, (1, .45, 1), seg=8, ring=6); ball(f'CuGl{n}', r * .11, (r * .15, -r * .95, r * .18), glow('Glint', '#ffffff', 1.6), g, seg=5, ring=3); L = {}
            for nm, up in (('u', 1), ('l', -1)):
                bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=r * 1.13); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z * up < -1e-4], context='VERTS'); L[nm] = LP._obj(f'CuL{nm}{n}', bm, o1, b)
            self.e.append((b, g, L))
    def key(self, f, up, lo, look=(0, 0), tilt=0):
        """up/lo: 0 open .. 1 shut for the upper / lower lid (lower lid up = happy squint)."""
        for n, (b, g, L) in enumerate(self.e): kf(L['u'], f, rot=(-60 + 66 * up, (1 if n else -1) * tilt, 0)); kf(L['l'], f, rot=(60 - 66 * lo, (1 if n else -1) * tilt, 0)); kf(g, f, rot=(-look[1] * 28, 0, look[0] * 30))

# ------------------------------------------------------------------ SHOT 3: long finger, console eye
class Finger(Bend):
    """Rubber index finger. Rest s: -1 at the hand .. 0 at the tip; the last .16 keeps its size, the rest stretches. o+ = nail side."""
    def __init__(self, name='LongF', r=.034):
        super().__init__(name); sk = mat('LFSkin', '#d9b49a'); cr = mat('LFCrease', '#b88a72'); J = (-.82, -.62, -.44, -.27, -.115); R = []; M = []
        s = -1.0
        S = sorted({round(x, 3) for x in [-1 + .04 * i for i in range(22)] + [j + e for j in J for e in (-.012, 0, .012)] + [-.16, -.14, -.09, -.06, -.04, -.022, -.008, 0]})
        for s in S:
            k = max(math.exp(-((s - j) / .022) ** 2) for j in J); t = 1 if s < -.05 else math.sqrt(max(.02, 1 - ((s + .05) / .05) ** 2)); q = r * (1 - .16 * (s + 1)) * (1 + .30 * k) * t; R.append((s, q, q * .95, 0, 0)); M.append(any(abs(s - j) < .013 for j in J))
        for a, b, m in zip(R, R[1:], M): self.tube([a, b], [cr if m and any(abs(b[0] - j - .012) < .002 for j in J) else sk], 9)
        n = [(s_, sg * w) for s_, w in ((-.066, .012), (-.055, .019), (-.030, .021), (-.012, .016), (-.004, .006)) for sg in (-1, 1)]
        self.add([(s_, a_, .0325 - (abs(a_) / .034) ** 2 * .012 - max(0, s_ + .03) ** 2 * 14) for s_, a_ in n], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(4)], mat('LFNail', '#f6d6c4', rough=.35, spec=.4))
    def lay(self, f, pts, nail, upto=None):
        """nail = world direction the nail faces; the frame is carried from the tip backwards, so the finger never twists."""
        c = Curve(pts); L = upto or c.L; path = lambda q: c.at(L + q if q > -.16 else (L - .16) * (q + 1) / .84); C = {}; b = None
        for q in sorted({round(v[0], 4) for v in self.v}, reverse=True):
            t = (path(q + .006) - path(q - .006)).normalized(); b = V(nail).cross(t) if b is None else b; b = (b - t * b.dot(t)).normalized(); C[q] = (path(q), b.copy(), t.cross(b))
        out = []
        for q, a, o in self.v: p, b, n = C[round(q, 4)]; out.append(tuple(p + b * a + n * o))
        self.k.append((f, out))

class RingEye:
    """The console's green ring as an eye: key(f, open 0..1, look, size, push, glow)."""
    def __init__(self, con):
        for n in ('ConRing', 'ConRingI'): bpy.data.objects[n].hide_render = True
        self.b = b = empty('ReB', (0, .118, .24), con, (0, 0, math.pi)); self.m = glow('ReG', '#2cf05c', .3); k = mat('ReK', '#1d1f25', rough=.35, spec=.5); r = .044       # local -Y looks out of the console
        n = 20; vs = []; prof = [(.043, -.002), (.047, -.012), (.056, -.012), (.061, .002)]
        for q, y in prof: vs += [(q * math.cos(2 * math.pi * i / n), y, q * math.sin(2 * math.pi * i / n)) for i in range(n)]
        poly('ReRing', vs, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)], self.m, b)
        self.e = e = empty('ReE', (0, .012, 0), b); ball('ReW', r, (0, 0, 0), mat('ReW', '#eafff0', floor=.25, rough=.25, spec=.6), e, seg=14, ring=10); self.g = g = empty('ReEg', (0, 0, 0), e)
        self.im = glow('ReI', '#0d8f3e', 1); ball('ReIr', r * .60, (0, -r * .74, 0), self.im, g, (1, .52, 1), seg=12, ring=8); ball('RePu', r * .36, (0, -r * .96, 0), mat('Ink', '#2a1210', floor=.05), g, (.62, .4, 1.35), seg=8, ring=6); ball('ReGl', r * .13, (r * .24, -r * .97, r * .30), glow('Glint', '#ffffff', 1.6), g, seg=6, ring=4)
        self.L = {}
        for nm, up in (('u', 1), ('l', -1)):
            bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=10, radius=r * 1.17); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z * up < -1e-4], context='VERTS'); self.L[nm] = LP._obj(f'ReL{nm}', bm, k, e)
    def key(self, f, op, look=(0, 0), size=1.0, push=0.0, g=.3):
        kf(self.e, f, scale=(1, .35 + .65 * min(1, op), 1))
        kf(self.b, f, loc=(0, .118 - push, .24), scale=size); kf(self.L['u'], f, rot=(2 - 66 * op, 0, 0)); kf(self.L['l'], f, rot=(-2 + 62 * op, 0, 0)); kf(self.g, f, rot=(-look[1] * 30, 0, look[0] * 34))
        for m, v in ((self.m, g), (self.im, .3 + .35 * g)): e = next(n for n in m.node_tree.nodes if n.type == 'EMISSION').inputs['Strength']; e.default_value = v; e.keyframe_insert('default_value', frame=f)
