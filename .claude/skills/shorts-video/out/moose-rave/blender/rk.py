"""Rave kit: skinned tubes + IK, everything a function of time (no keyframes). See ../STATUS.md."""
import bpy, bmesh, math, numpy as np
from mathutils import Matrix, Vector
V = lambda *a: np.array(a, float)
def nrm(v): v = np.asarray(v, float); return v / max(np.linalg.norm(v), 1e-9)
def lin(h): h = h.lstrip('#'); return tuple(((int(h[i:i+2], 16) / 255) / 12.92 if int(h[i:i+2], 16) / 255 <= .04045 else ((int(h[i:i+2], 16) / 255 + .055) / 1.055) ** 2.4) for i in (0, 2, 4)) + (1,)
_M = {}
def mat(name, c='#888888', rough=.5, metal=0., emit=0., coat=0., bump=None, sss=0.):
    if name in _M: return _M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N['Principled BSDF']
    p.inputs['Base Color'].default_value = lin(c); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal; p.inputs['Coat Weight'].default_value = coat
    if emit: p.inputs['Emission Color'].default_value = lin(c); p.inputs['Emission Strength'].default_value = emit
    if emit < 3: m.cycles.emission_sampling = 'NONE'
    if bump:   # (kind, scale, dist)
        k, sc, d = bump; tc = N.new('ShaderNodeTexCoord'); t = N.new('ShaderNodeTexVoronoi' if k == 'scale' else 'ShaderNodeTexNoise'); t.inputs['Scale'].default_value = sc
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, .3) if k == 'fur' else (1, 1, 1); L.new(tc.outputs['UV' if k == 'scale' else 'Object'], mp.inputs[0]); L.new(mp.outputs[0], t.inputs['Vector'])
        b = N.new('ShaderNodeBump'); b.inputs['Distance'].default_value = d; b.inputs['Strength'].default_value = .7; L.new(t.outputs[0], b.inputs['Height']); L.new(b.outputs[0], p.inputs['Normal'])
    _M[name] = m; return m
def obj(name, me, parent=None):
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if parent: o.parent = parent
    return o
def empty(name, parent=None): return obj(name, None, parent)
def frame(o, pos, x, y, z):
    M = Matrix.Identity(4)
    for i in range(3): M[i][0], M[i][1], M[i][2], M[i][3] = float(x[i]), float(y[i]), float(z[i]), float(pos[i])
    o.matrix_world = M
def prim(name, kind, size, loc=(0, 0, 0), m=None, parent=None, rot=(0, 0, 0), bevel=0., seg=24, r2=None):
    bm = bmesh.new(); s = size if isinstance(size, (tuple, list)) else (size,) * 3
    if kind == 'box': bmesh.ops.create_cube(bm, size=1)
    if kind == 'ball': bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(8, seg * 2 // 3), radius=1)
    if kind == 'cyl': bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=1, radius2=1 if r2 is None else r2, depth=1)
    bmesh.ops.scale(bm, vec=s, verts=bm.verts)
    if bevel: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_face_angle(0) > .5], offset=bevel, segments=3, affect='EDGES', profile=.5)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = obj(name, me, parent); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]
    for f in me.polygons: f.use_smooth = kind != 'box' or bevel > 0
    if kind == 'cyl' or bevel: me.set_sharp_from_angle(angle=math.radians(40))
    if m: me.materials.append(m)
    return o
def torus(name, R, r, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), sc=(1, 1, 1), n=24, k=10):
    v = [((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)) for a in np.arange(n) * math.tau / n for b in np.arange(k) * math.tau / k]
    f = [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n) for j in range(k)]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(m); me.shade_smooth(); o = obj(name, me, parent); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; o.scale = sc; return o
def wire(name, pts, r, m, parent=None, closed=False, smooth=False):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3; cu.use_fill_caps = True
    if smooth:
        s = cu.splines.new('BEZIER'); s.bezier_points.add(len(pts) - 1)
        for b, p in zip(s.bezier_points, pts): b.co = p; b.handle_left_type = b.handle_right_type = 'AUTO'
    else:
        s = cu.splines.new('POLY'); s.points.add(len(pts) - 1)
        for b, p in zip(s.points, pts): b.co = (*p, 1)
    s.use_cyclic_u = closed; cu.materials.append(m); return obj(name, cu, parent)
def plate(name, pts, th, bev, m, parent=None, smooth=False):
    """Flat filled shape (x,y outline) with thickness."""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = th; cu.bevel_depth = bev; cu.bevel_resolution = 2
    if smooth:
        s = cu.splines.new('BEZIER'); s.bezier_points.add(len(pts) - 1)
        for b, p in zip(s.bezier_points, pts): b.co = (*p, 0); b.handle_left_type = b.handle_right_type = 'AUTO'
    else:
        s = cu.splines.new('POLY'); s.points.add(len(pts) - 1)
        for b, p in zip(s.points, pts): b.co = (*p, 0, 1)
    s.use_cyclic_u = True; cu.materials.append(m); return obj(name, cu, parent)
class Tube:
    """R rings x S points; update() moves the skin. pick(ring01, angle) -> material index. Angle 0 = +X axis, 90 = +Y axis of the ring frame."""
    def __init__(s, name, R, S, mats, pick=None):
        s.R, s.S = R, S; a = np.arange(S) * math.tau / S; s.c, s.s = np.cos(a)[None, :, None], np.sin(a)[None, :, None]
        f = [(i * S + j, i * S + (j + 1) % S, (i + 1) * S + (j + 1) % S, (i + 1) * S + j) for i in range(R - 1) for j in range(S)] + [tuple(range(S))[::-1], tuple((R - 1) * S + j for j in range(S))]
        me = bpy.data.meshes.new(name); me.from_pydata(np.random.rand(R * S, 3).tolist(), [], f)
        for m in mats: me.materials.append(m)
        uv = me.uv_layers.new(); k = 0
        for q, p in enumerate(me.polygons):
            for v in p.vertices: i, j = divmod(v, S); jj = S if (q < (R - 1) * S and q % S == S - 1 and j == 0) else j; uv.data[k].uv = (jj / S, i / (R - 1)); k += 1
            if pick and q < (R - 1) * S: p.material_index = pick((q // S + .5) / (R - 1), ((q % S + .5) * 360 / S))
        me.shade_smooth(); s.me = me; s.o = obj(name, me)
    def update(s, c, rx, ry, X, Y):
        v = c[:, None] + s.c * np.asarray(rx)[:, None, None] * X[:, None] + s.s * np.asarray(ry)[:, None, None] * Y[:, None]
        s.me.vertices.foreach_set('co', v.ravel()); s.me.update(); s.last = (c, X, Y)
class Sheet:
    """Fin: n columns x 3 rows of skin."""
    def __init__(s, name, n, m):
        me = bpy.data.meshes.new(name); me.from_pydata([(i, j, 0) for i in range(n) for j in range(3)], [], [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(n - 1) for j in range(2)]); me.materials.append(m); me.shade_smooth(); s.me = me; s.o = obj(name, me)
        d = s.o.modifiers.new('t', 'SOLIDIFY'); d.thickness = .02; d.offset = 0
    def update(s, a, b): s.me.vertices.foreach_set('co', np.stack([a, (a + b) / 2, b], 1).ravel()); s.me.update()
def path(pts, n, k=.5):
    """Points on a broken line with soft corners (quadratic), n samples; returns centres + tangents + 0..1."""
    P = [np.asarray(p, float) for p in pts]; out = []
    if len(P) == 3:
        a, b, c = P; p, q = b + (a - b) * k, b + (c - b) * k; L = [np.linalg.norm(p - a), .8 * (np.linalg.norm(b - p) + np.linalg.norm(q - b)), np.linalg.norm(c - q)]; T = sum(L)
        for t in np.linspace(0, T, n):
            if t <= L[0]: out.append(a + (p - a) * t / max(L[0], 1e-6))
            elif t <= L[0] + L[1]: u = (t - L[0]) / L[1]; out.append((1-u)**2 * p + 2*u*(1-u) * b + u*u * q)
            else: out.append(q + (c - q) * (t - L[0] - L[1]) / max(L[2], 1e-6))
    c = np.array(out); d = np.gradient(c, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; return c, d
def axes(d, ref):
    X = ref - d * (d @ ref)[:, None]; X /= np.linalg.norm(X, axis=1)[:, None] + 1e-9; return X, np.cross(d, X)
def ik(a, t, l1, l2, pole):
    d = t - a; L = np.linalg.norm(d); m = (l1 + l2) * .995
    if L > m: t = a + d / L * m; d = t - a; L = m
    L = max(L, abs(l1 - l2) + .02, .08); u = nrm(d); x = (l1*l1 - l2*l2 + L*L) / (2 * L); h = math.sqrt(max(l1*l1 - x*x, 0)); p = np.asarray(pole, float); p = nrm(p - u * (p @ u)); return a + u * x + p * h, t
def rot(yaw=0, pitch=0, roll=0):
    """deg; yaw about Z (+ = turns to its own left), pitch about X (+ = leans forward/looks down, front is -Y), roll about Y."""
    y, p, r = map(math.radians, (yaw, pitch, roll)); return np.array(Matrix.Rotation(y, 3, 'Z') @ Matrix.Rotation(p, 3, 'X') @ Matrix.Rotation(r, 3, 'Y'))
smooth = lambda x: (lambda t: t * t * (3 - 2 * t))(min(1., max(0., x)))

def mat2(name, c1, c2, mid=.75, prof=((0, .05), (.3, .14), (.62, .14), (.68, 0)), rough=.26, coat=.7, scale=26, trim=None):
    """Two-tone skin split by UV (u = round the body, v = along it): soft clean edge. prof = (v, half width) steps; trim = colour of a thin edge line."""
    if name in _M: return _M[name]
    m = mat(name, c1, rough, coat=coat, bump=('scale', scale, .02) if scale else None); N, L = m.node_tree.nodes, m.node_tree.links; p = N['Principled BSDF']; tc = N.new('ShaderNodeTexCoord'); q = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['UV'], q.inputs[0])
    def ma(op, a, b=0.):
        o = N.new('ShaderNodeMath'); o.operation = op
        for i, v in enumerate((a, b)):
            if hasattr(v, 'links'): L.new(v, o.inputs[i])
            else: o.inputs[i].default_value = v
        return o.outputs[0]
    fc = N.new('ShaderNodeFloatCurve'); cu = fc.mapping.curves[0]
    while len(cu.points) < len(prof): cu.points.new(.5, .5)
    for pt, (x, y) in zip(cu.points, prof): pt.location = (x, y); pt.handle_type = 'AUTO_CLAMPED'
    fc.mapping.update(); L.new(q.outputs['Y'], fc.inputs['Value']); d = ma('SUBTRACT', fc.outputs[0], ma('ABSOLUTE', ma('SUBTRACT', q.outputs['X'], mid)))
    def step(d, w=.006): return ma('MINIMUM', ma('MAXIMUM', ma('DIVIDE', d, w), 0.), 1.)
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(step(d), mx.inputs[0]); mx.inputs[6].default_value = lin(c1); mx.inputs[7].default_value = lin(c2); o = mx.outputs[2]
    if trim: my = N.new('ShaderNodeMix'); my.data_type = 'RGBA'; L.new(ma('MULTIPLY', step(ma('ADD', d, .022)), ma('SUBTRACT', 1., step(d))), my.inputs[0]); L.new(o, my.inputs[6]); my.inputs[7].default_value = lin(trim); o = my.outputs[2]
    L.new(o, p.inputs['Base Color']); return m
