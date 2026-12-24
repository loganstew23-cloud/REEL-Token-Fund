"""2.5D: turns the lp2d cast into thick low-poly relief figures inside a realistic Blender world (Cycles).
  s = world('piazza_bologni', yaw)            photo world: sky, houses, ground that catches shadows, sun
  F = Fig(); human(F, 0, 0, 1, ...); F.build('man', (x, y, z), height=1.75, yaw=8)     draw with cast.py at scale 1, feet at (0, 0)
A Fig stacks every drawn part on top of what is already below it, so 2D draw order becomes real depth."""
import os, sys, math, numpy as np, bpy
from mathutils import Vector, Matrix
import lp2d
D = bpy.data; PH = os.path.expanduser('~/.cache/ph'); FLAT = .62; DEPTH = {}        # FLAT: share of the puff kept (1 = round, 0 = paper)
def _h(tri, p):
    """height of the triangles at points p (n,2); -inf where nothing is"""
    a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]; v0, v1 = (b - a)[:, :2], (c - a)[:, :2]; d = v0[:, 0] * v1[:, 1] - v1[:, 0] * v0[:, 1]; d = np.where(abs(d) < 1e-12, 1e-12, d)
    q = p[:, None] - a[None, :, :2]; u = (q[..., 0] * v1[:, 1] - v1[:, 0] * q[..., 1]) / d; w = (v0[:, 0] * q[..., 1] - q[..., 0] * v0[:, 1]) / d
    z = a[:, 2] + u * (b - a)[:, 2] + w * (c - a)[:, 2]; return np.where((u >= -1e-3) & (w >= -1e-3) & (u + w <= 1.001), z, -np.inf).max(1)
class Fig:
    def __init__(s, key=None):
        """key: same name every frame = parts keep the depth they got in the first frame (no flicker). Keep the part count equal."""
        s.t, s.c, s.push, s.key, s.n = [], [], 0.0, key, 0      # n counts the solid parts only: painted ones (decal) may come and go
    def draw(s, m, mat=None, tint=None, **k):
        M = np.eye(3) if mat is None else mat; sc = math.sqrt(abs(np.linalg.det(M[:2, :2]))); f = min(1, 2.6 / max(2.6, m.tri[..., 2].max())) ** .35
        t = np.concatenate([m.tri[..., :2] @ M[:2, :2].T + M[:2, 2], m.tri[..., 2:] * sc * FLAT * f], -1); off = 0.0; n = (s.key, s.n); s.n += not k.get('decal')
        if s.key and n in DEPTH: off = DEPTH[n]
        elif s.t:
            p = np.concatenate([t.reshape(-1, 3), t.mean(1)]); g = _h(np.concatenate(s.t), p[:, :2]) - p[:, 2]; g = g[np.isfinite(g)]
            if len(g): off = max(0, np.percentile(g, 96)) + .12 * sc
        if k.get('decal') and s.t:                                    # lies on the skin like paint, follows its shape, no slab edge
            A = np.concatenate(s.t[-40:]); v = t.reshape(-1, 3); g = _h(A, v[:, :2]); lo = g[np.isfinite(g)]; g = np.where(np.isfinite(g), g, lo.min() if len(lo) else 0)
            t[..., 2] = (g + v[:, 2] * .35).reshape(t.shape[:2]) + .035 * sc; e = t.mean(1); d = _h(A, e[:, :2]) - e[:, 2]; d = d[np.isfinite(d)]; t[..., 2] += max(0, d.max() + .02 * sc) if len(d) else 0
            s.t.append(t); s.c.append(m.col * (1 if tint is None else lp2d.rgb(tint))); return
        if s.key: DEPTH[n] = off
        t[..., 2] += off + s.push; s.t.append(t); s.c.append(m.col * (1 if tint is None else lp2d.rgb(tint)))
    def build(s, name, loc, height=1.75, yaw=0, units=100, tilt=0):
        k = height / units; t = np.concatenate(s.t); c = np.concatenate(s.c); n = len(t)
        base = np.concatenate([np.full(len(a), a[..., 2].min()) for a in s.t])
        fr = np.stack([t[..., 0], -t[..., 2], -t[..., 1]], -1) * k; bk = t.copy(); bk[..., 2] = -(t[..., 2] - base[:, None]) * .8 - .02 * units * 0
        bk = np.stack([bk[..., 0], -bk[..., 2] - 0 * k, -bk[..., 1]], -1) * k; v = np.concatenate([fr, bk]).reshape(-1, 3)
        me = D.meshes.new(name); me.from_pydata(v.tolist(), [], np.arange(len(v)).reshape(-1, 3).tolist()); lin = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
        col = np.ones((len(v), 4)); col[:, :3] = np.repeat(np.concatenate([lin, lin]), 3, 0); at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); at.data.foreach_set('color', col.ravel().astype('f'))
        me.materials.append(paint()); o = D.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = (0, math.radians(tilt), math.radians(yaw)); return o
def paint():
    m = D.materials.get('relief')
    if m: return m
    m = D.materials.new('relief'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N['Principled BSDF']; a = N.new('ShaderNodeVertexColor'); a.layer_name = 'Col'
    h = N.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = 1.12; L.new(a.outputs[0], h.inputs['Color']); L.new(h.outputs[0], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = .62; p.inputs['Specular IOR Level'].default_value = .3; return m
def rod(name, a, b, r, rgb):
    a, b = Vector(a), Vector(b); bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=r, depth=(b - a).length, location=(a + b) / 2); o = bpy.context.object; o.name = name
    o.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler(); m = D.materials.new(name); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*rgb, 1); o.data.materials.append(m); return o
def model(i, loc, rot=0, height=None):
    """Poly Haven scan (scripts/ph_raw.py fetches it), stood on the ground."""
    old = set(D.objects); bpy.ops.import_scene.gltf(filepath=f'{PH}/{i}/{i}.gltf'); new = [o for o in D.objects if o not in old]; bpy.context.view_layer.update()
    P = [o.matrix_world @ Vector(c) for o in new if o.type == 'MESH' for c in o.bound_box]; lo = Vector([min(p[k] for p in P) for k in range(3)]); hi = Vector([max(p[k] for p in P) for k in range(3)]); print(i, 'size', tuple(round(v, 2) for v in hi - lo))
    k = height / (hi.z - lo.z) if height else 1; e = D.objects.new(i, None); bpy.context.scene.collection.objects.link(e)
    for o in new:
        if o.parent is None: o.parent = e; o.matrix_parent_inverse = Matrix.Translation((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z))
    e.scale = (k,) * 3; e.location = loc; e.rotation_euler.z = math.radians(rot); return e
def world(hdri, yaw=0, eye=1.6, strength=1.0, ground=1.0, sun=(3.5, 38, -50), fade=(8, 13), samples=48, pct=100, expo=0.0):
    """yaw turns the photo. sun = (strength, height deg, compass deg: 0 = from behind the camera, -90 = from the left)."""
    bpy.ops.wm.read_factory_settings(use_empty=True); import addon_utils; addon_utils.enable('cycles', default_set=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles
    c.samples = samples; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 5; c.sample_clamp_indirect = 4; c.sample_clamp_direct = 12
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1080, 1920, pct; s.render.use_persistent_data = True; s.view_settings.view_transform = 'AgX'
    s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = expo; s.render.image_settings.file_format = 'PNG'; img = D.images.load(f'{PH}/hdri/{hdri}.hdr')
    w = D.worlds.new('W'); s.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value[2] = math.radians(yaw)
    e = N.new('ShaderNodeTexEnvironment'); e.image = img; L.new(tc.outputs['Generated'], mp.inputs[0]); L.new(mp.outputs[0], e.inputs[0]); L.new(e.outputs[0], N['Background'].inputs[0]); N['Background'].inputs[1].default_value = strength; w.cycles.sampling_method = 'MANUAL'; w.cycles.sample_map_resolution = 1024
    bpy.ops.mesh.primitive_plane_add(size=120); g = bpy.context.object; g.name = 'ground'; m = D.materials.new('ground'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N['Principled BSDF']      # the photo's own pavement, laid flat
    ge = N.new('ShaderNodeNewGeometry'); su = N.new('ShaderNodeVectorMath'); su.operation = 'SUBTRACT'; su.inputs[1].default_value = (0, 0, eye); mp = N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value[2] = math.radians(yaw)
    e = N.new('ShaderNodeTexEnvironment'); e.image = img; mu = N.new('ShaderNodeVectorMath'); mu.operation = 'SCALE'; mu.inputs['Scale'].default_value = ground
    L.new(ge.outputs['Position'], su.inputs[0]); L.new(su.outputs[0], mp.inputs[0]); L.new(mp.outputs[0], e.inputs[0]); L.new(e.outputs[0], mu.inputs[0]); L.new(mu.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = .8; p.inputs['Specular IOR Level'].default_value = .15; g.data.materials.append(m)
    ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(ge.outputs['Position'], ln.inputs[0]); mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = fade[0]; mr.inputs['From Max'].default_value = fade[1]      # far away the photo itself takes over
    mr.inputs['To Min'].default_value = 1; mr.inputs['To Max'].default_value = 0; L.new(ln.outputs['Value'], mr.inputs[0]); L.new(mr.outputs[0], p.inputs['Alpha'])
    ld = D.lights.new('sun', 'SUN'); ld.energy = sun[0]; ld.angle = .012; ld.color = (1, .9, .76); l = D.objects.new('sun', ld); s.collection.objects.link(l); l.rotation_euler = (math.radians(90 - sun[1]), 0, math.radians(sun[2]))
    cd = D.cameras.new('Cam'); cam = D.objects.new('Cam', cd); s.collection.objects.link(cam); s.camera = cam; cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36; cd.clip_start = .02; cd.clip_end = 500; return s
def aim(loc, at, lens=40, focus=None, f=2.8):
    c = bpy.context.scene.camera; c.location = loc; c.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens
    if focus: c.data.dof.use_dof = True; c.data.dof.focus_distance = focus; c.data.dof.aperture_fstop = f
    return c
