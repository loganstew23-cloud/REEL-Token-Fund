"""ENV set builder for the Paperclip short (shot 1).
Usage (inside an open bpy scene):  import env; env.build_environment()
Builds everything into collection "ENV" (desk props in "ENV_DESK", chair in "ENV_CHAIR",
exterior backdrop in "ENV_EXTERIOR").  Does not touch render settings, camera, world or lights.
"""
import bpy, bmesh, math, os, random, sys
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
EA = os.path.join(HERE, "env_assets")
TEX = os.path.join(ASSETS, "tex")
MODELS = os.path.join(ASSETS, "models")

if HERE not in sys.path:
    sys.path.append(HERE)

ROOM = dict(x0=-1.7, x1=2.3, y_back=2.0, y_front=-3.2, ceil=2.65, wall_t=0.15)
WIN = dict(x0=0.25, x1=1.45, z0=1.25, z1=2.45)

_rnd = random.Random(1234)
_cols = {}


# =========================================================== collections / helpers
def _coll(name, parent=None):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(c)
    _cols[name] = c
    return c


def _link(ob, coll):
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    coll.objects.link(ob)
    return ob


def _obj(name, me, coll, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    ob.scale = scale
    return ob


def _bevel(ob, width=0.004, segs=3, angle=40, harden=True):
    m = ob.modifiers.new("Bevel", "BEVEL")
    m.width = width
    m.segments = segs
    m.limit_method = "ANGLE"
    m.angle_limit = math.radians(angle)
    m.harden_normals = harden
    m.use_clamp_overlap = True
    return m


def _smooth(me):
    for p in me.polygons:
        p.use_smooth = True


def _set_mats(ob, mats):
    for m in mats:
        ob.data.materials.append(m)


class MB:
    """Tiny mesh builder: several primitives in one bmesh, each with a material index."""

    def __init__(self):
        self.bm = bmesh.new()

    def _tag(self, before, mi):
        for f in self.bm.faces:
            if f.index == -1 or f not in before:
                pass
        new = [f for f in self.bm.faces if f not in before]
        for f in new:
            f.material_index = mi
        return new

    def box(self, size, loc=(0, 0, 0), rot=(0, 0, 0), mi=0):
        before = set(self.bm.faces)
        M = Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((size[0], size[1], size[2], 1))
        bmesh.ops.create_cube(self.bm, size=1.0, matrix=M)
        return self._tag(before, mi)

    def cyl(self, r1, r2, depth, loc=(0, 0, 0), rot=(0, 0, 0), segs=24, mi=0, caps=True):
        before = set(self.bm.faces)
        M = Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4()
        bmesh.ops.create_cone(self.bm, cap_ends=caps, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth, matrix=M)
        return self._tag(before, mi)

    def sphere(self, r, loc=(0, 0, 0), scale=(1, 1, 1), segs=16, rings=10, mi=0):
        before = set(self.bm.faces)
        M = Matrix.Translation(loc) @ Matrix.Diagonal((scale[0], scale[1], scale[2], 1))
        bmesh.ops.create_uvsphere(self.bm, u_segments=segs, v_segments=rings, radius=r, matrix=M)
        return self._tag(before, mi)

    def obj(self, name, coll, mats, smooth=False, loc=(0, 0, 0), rot=(0, 0, 0)):
        me = bpy.data.meshes.new(name)
        self.bm.to_mesh(me)
        self.bm.free()
        if smooth:
            _smooth(me)
        ob = _obj(name, me, coll, loc, rot)
        _set_mats(ob, mats)
        return ob


def bbox(name, size, loc, mat, coll, rot=(0, 0, 0), bevel=0.004, segs=3, bake=False):
    """Bevelled box. bake=True puts vertices in world space (object at origin) for continuous texturing."""
    mb = MB()
    sm = bool(bevel)
    if bake:
        mb.box(size, loc, rot)
        ob = mb.obj(name, coll, [mat], smooth=sm)
    else:
        mb.box(size)
        ob = mb.obj(name, coll, [mat], smooth=sm, loc=loc, rot=rot)
    if bevel:
        _bevel(ob, bevel, segs)
    return ob


def lathe(name, prof, coll, mats, segs=48, loc=(0, 0, 0), mi_func=None):
    """Spin a (r,z) profile polyline around Z."""
    bm = bmesh.new()
    verts = [bm.verts.new((r, 0, z)) for r, z in prof]
    edges = [bm.edges.new((verts[i], verts[i + 1])) for i in range(len(verts) - 1)]
    bmesh.ops.spin(bm, geom=verts + edges, cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=segs, use_duplicate=False)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    if mi_func:
        for f in bm.faces:
            f.material_index = mi_func(f.calc_center_median())
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    _smooth(me)
    ob = _obj(name, me, coll, loc)
    _set_mats(ob, mats)
    return ob


def tube(name, pts, radius, coll, mat, res=4, caps=True, to_mesh=False, closed=False):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = res
    cu.use_fill_caps = caps
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts):
        p.co = (c[0], c[1], c[2], 1)
    sp.use_cyclic_u = closed
    ob = _obj(name, cu, coll)
    cu.materials.append(mat)
    if to_mesh:
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        bpy.data.objects.remove(ob)
        bpy.data.curves.remove(cu)
        _smooth(me)
        ob = _obj(name, me, coll)
    return ob


def smooth_path(ctrl, n=12):
    """Catmull-Rom through control points."""
    out = []
    P = [Vector(c) for c in ctrl]
    P = [P[0]] + P + [P[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-2])
    return [tuple(v) for v in out]


# =========================================================== materials
def _nodes(name):
    m = bpy.data.materials.get(name)
    if m:
        return m, None
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (600, 0)
    return m, nt


def _bsdf(nt, color=(0.8, 0.8, 0.8), rough=0.5, metal=0.0, **kw):
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (*color, 1) if len(color) == 3 else color
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    for k, v in kw.items():
        b.inputs[k].default_value = v
    nt.links.new(b.outputs[0], nt.nodes["Material Output"].inputs[0])
    return b


def mat_simple(name, color, rough=0.5, metal=0.0, **kw):
    m, nt = _nodes(name)
    if nt:
        _bsdf(nt, color, rough, metal, **kw)
        m.diffuse_color = (*color, 1)
    return m


def _img(path, noncolor=False):
    im = bpy.data.images.load(path, check_existing=True)
    if noncolor:
        im.colorspace_settings.name = "Non-Color"
    return im


def _texnode(nt, path, vec, noncolor=False, box=True):
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = _img(path, noncolor)
    if box:
        t.projection = "BOX"
        t.projection_blend = 0.3
    nt.links.new(vec, t.inputs["Vector"])
    return t


def mat_pbr(name, prefix, scale=1.0, coord="Object", tint=None, tint_fac=0.0, rough_mul=1.0, rough_add=0.0,
            nor_str=1.0, rot=(0, 0, 0), coat=0.0, random_tint=0.0, hsv=None):
    """prefix = path prefix like TEX/laminate_floor_02 -> _Diffuse.jpg/_Rough.jpg/_nor_gl.jpg"""
    m, nt = _nodes(name)
    if not nt:
        return m
    L = nt.links
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    mp.inputs["Rotation"].default_value = rot
    L.new(tc.outputs[coord], mp.inputs["Vector"])
    box = coord != "UV"
    vec = mp.outputs[0]
    b = _bsdf(nt, rough=0.5)
    dif = _texnode(nt, prefix + "_Diffuse.jpg", vec, box=box)
    col = dif.outputs["Color"]
    if hsv:
        h = nt.nodes.new("ShaderNodeHueSaturation")
        h.inputs["Hue"].default_value, h.inputs["Saturation"].default_value, h.inputs["Value"].default_value = hsv
        L.new(col, h.inputs["Color"])
        col = h.outputs[0]
    if tint:
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.blend_type = "MULTIPLY"
        mx.inputs["Factor"].default_value = tint_fac
        mx.inputs[7].default_value = (*tint, 1)
        L.new(col, mx.inputs[6])
        col = mx.outputs[2]
    if random_tint:
        oi = nt.nodes.new("ShaderNodeObjectInfo")
        h = nt.nodes.new("ShaderNodeHueSaturation")
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs[3].default_value = 1 - random_tint
        mr.inputs[4].default_value = 1 + random_tint
        L.new(oi.outputs["Random"], mr.inputs[0])
        L.new(mr.outputs[0], h.inputs["Value"])
        L.new(col, h.inputs["Color"])
        col = h.outputs[0]
    L.new(col, b.inputs["Base Color"])
    p = prefix + "_Rough.jpg"
    if os.path.exists(p):
        r = _texnode(nt, p, vec, True, box)
        ma = nt.nodes.new("ShaderNodeMath")
        ma.operation = "MULTIPLY_ADD"
        ma.inputs[1].default_value = rough_mul
        ma.inputs[2].default_value = rough_add
        L.new(r.outputs["Color"], ma.inputs[0])
        L.new(ma.outputs[0], b.inputs["Roughness"])
    p = prefix + "_nor_gl.jpg"
    if os.path.exists(p):
        n = _texnode(nt, p, vec, True, box)
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = nor_str
        L.new(n.outputs["Color"], nm.inputs["Color"])
        L.new(nm.outputs[0], b.inputs["Normal"])
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.08
    return m


def mat_image(name, path, rough=0.5, emission=0.0, uv=True, coat=0.0, bump=0.0, alpha=False, extra=None):
    m, nt = _nodes(name)
    if not nt:
        return m
    L = nt.links
    b = _bsdf(nt, rough=rough)
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = _img(path)
    t.extension = "EXTEND"
    L.new(t.outputs["Color"], b.inputs["Base Color"])
    if emission:
        L.new(t.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emission
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.05
    if bump:
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = 0.0005
        bp.invert = True
        L.new(t.outputs["Color"], bp.inputs["Height"])
        L.new(bp.outputs[0], b.inputs["Normal"])
    if alpha:
        L.new(t.outputs["Alpha"], b.inputs["Alpha"])
    for k, v in (extra or {}).items():
        b.inputs[k].default_value = v
    return m


def mat_wall():
    """Warm painted plaster: beige_wall normal + roughness, colour pushed to warm peach paint, faint mottling."""
    m, nt = _nodes("ENV_wall_paint")
    if not nt:
        return m
    L = nt.links
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.7, 0.7, 0.7)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    b = _bsdf(nt, rough=0.7)
    b.inputs["Specular IOR Level"].default_value = 0.35
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 2.5
    noise.inputs["Detail"].default_value = 6
    L.new(tc.outputs["Object"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = (0.80, 0.50, 0.33, 1)
    ramp.color_ramp.elements[1].position = 0.65
    ramp.color_ramp.elements[1].color = (0.86, 0.57, 0.38, 1)
    L.new(noise.outputs["Fac"], ramp.inputs[0])
    dif = _texnode(nt, TEX + "/beige_wall_001_Diffuse.jpg", mp.outputs[0])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = "OVERLAY"
    mx.inputs["Factor"].default_value = 0.35
    L.new(ramp.outputs[0], mx.inputs[6])
    L.new(dif.outputs["Color"], mx.inputs[7])
    L.new(mx.outputs[2], b.inputs["Base Color"])
    r = _texnode(nt, TEX + "/beige_wall_001_Rough.jpg", mp.outputs[0], True)
    ma = nt.nodes.new("ShaderNodeMapRange")
    ma.inputs[3].default_value = 0.55
    ma.inputs[4].default_value = 0.85
    L.new(r.outputs["Color"], ma.inputs[0])
    L.new(ma.outputs[0], b.inputs["Roughness"])
    n = _texnode(nt, TEX + "/beige_wall_001_nor_gl.jpg", mp.outputs[0], True)
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value = 0.8
    L.new(n.outputs["Color"], nm.inputs["Color"])
    L.new(nm.outputs[0], b.inputs["Normal"])
    m.diffuse_color = (0.85, 0.55, 0.37, 1)
    return m


def mat_fabric(name, color, rough=0.85, sheen=0.6, nor=0.6, scale=4.0, translucent=0.0):
    m, nt = _nodes(name)
    if not nt:
        return m
    L = nt.links
    b = _bsdf(nt, color, rough)
    b.inputs["Sheen Weight"].default_value = sheen
    b.inputs["Sheen Roughness"].default_value = 0.4
    b.inputs["Specular IOR Level"].default_value = 0.3
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale,) * 3
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    n = _texnode(nt, TEX + "/fabric_pattern_07_nor_gl.jpg", mp.outputs[0], True)
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value = nor
    L.new(n.outputs["Color"], nm.inputs["Color"])
    L.new(nm.outputs[0], b.inputs["Normal"])
    if translucent:
        tr = nt.nodes.new("ShaderNodeBsdfTranslucent")
        tr.inputs["Color"].default_value = (*color, 1)
        L.new(nm.outputs[0], tr.inputs["Normal"])
        mix = nt.nodes.new("ShaderNodeMixShader")
        mix.inputs[0].default_value = translucent
        L.new(b.outputs[0], mix.inputs[1])
        L.new(tr.outputs[0], mix.inputs[2])
        L.new(mix.outputs[0], nt.nodes["Material Output"].inputs[0])
    m.diffuse_color = (*color, 1)
    return m


def mat_glass(name="ENV_glass"):
    """Window glass: mostly transparent with a faint glossy sheen (keeps the exterior readable, lets sun through)."""
    m, nt = _nodes(name)
    if not nt:
        return m
    L = nt.links
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = 0.02
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.97, 0.99, 1.0, 1)
    fr = nt.nodes.new("ShaderNodeFresnel")
    fr.inputs["IOR"].default_value = 1.2
    mx = nt.nodes.new("ShaderNodeMixShader")
    L.new(fr.outputs[0], mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1])
    L.new(gl.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], nt.nodes["Material Output"].inputs[0])
    return m


def mat_emit_image(name, path, strength, alpha=False):
    """Pure emission backdrop (strength on node 'EMIT')."""
    m, nt = _nodes(name)
    if not nt:
        return m
    L = nt.links
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = _img(path)
    t.extension = "EXTEND"
    tc = nt.nodes.new("ShaderNodeTexCoord")
    L.new(tc.outputs["UV"], t.inputs["Vector"])
    e = nt.nodes.new("ShaderNodeEmission")
    e.name = "EMIT"
    e.inputs["Strength"].default_value = strength
    L.new(t.outputs["Color"], e.inputs["Color"])
    out = nt.nodes["Material Output"]
    if alpha:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader")
        L.new(t.outputs["Alpha"], mx.inputs[0])
        L.new(tr.outputs[0], mx.inputs[1])
        L.new(e.outputs[0], mx.inputs[2])
        L.new(mx.outputs[0], out.inputs[0])
    else:
        L.new(e.outputs[0], out.inputs[0])
    return m


def mat_books():
    """Book covers: colour from Object Info Random through a constant ramp; spine bands from Generated Z."""
    m, nt = _nodes("ENV_book_cover")
    if not nt:
        return m
    L = nt.links
    b = _bsdf(nt, rough=0.45)
    b.inputs["Coat Weight"].default_value = 0.3
    b.inputs["Coat Roughness"].default_value = 0.25
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    cols = [(0.62, 0.05, 0.04), (0.05, 0.18, 0.45), (0.9, 0.55, 0.05), (0.06, 0.35, 0.22), (0.85, 0.8, 0.68),
            (0.35, 0.08, 0.25), (0.02, 0.45, 0.5), (0.9, 0.3, 0.12), (0.12, 0.12, 0.14), (0.75, 0.62, 0.45),
            (0.15, 0.55, 0.75), (0.95, 0.75, 0.2), (0.45, 0.2, 0.08), (0.6, 0.65, 0.2)]
    els = ramp.color_ramp.elements
    els[0].color = (*cols[0], 1)
    els[1].position = 1 / len(cols)
    els[1].color = (*cols[1], 1)
    for i, c in enumerate(cols[2:], 2):
        e = els.new(i / len(cols))
        e.color = (*c, 1)
    L.new(oi.outputs["Random"], ramp.inputs[0])
    # bands
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Generated"], sep.inputs[0])
    def band(lo, hi):
        a = nt.nodes.new("ShaderNodeMath"); a.operation = "GREATER_THAN"; a.inputs[1].default_value = lo
        c = nt.nodes.new("ShaderNodeMath"); c.operation = "LESS_THAN"; c.inputs[1].default_value = hi
        L.new(sep.outputs["Z"], a.inputs[0]); L.new(sep.outputs["Z"], c.inputs[0])
        mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"
        L.new(a.outputs[0], mm.inputs[0]); L.new(c.outputs[0], mm.inputs[1])
        return mm.outputs[0]
    b1, b2, b3 = band(0.08, 0.12), band(0.84, 0.88), band(0.55, 0.70)
    s1 = nt.nodes.new("ShaderNodeMath"); s1.operation = "ADD"
    L.new(b1, s1.inputs[0]); L.new(b2, s1.inputs[1])
    # random gate for the label block
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.5
    fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = 7.0
    L.new(oi.outputs["Random"], mu.inputs[0]); L.new(mu.outputs[0], fr.inputs[0]); L.new(fr.outputs[0], gt.inputs[0])
    lab = nt.nodes.new("ShaderNodeMath"); lab.operation = "MULTIPLY"
    L.new(b3, lab.inputs[0]); L.new(gt.outputs[0], lab.inputs[1])
    mix1 = nt.nodes.new("ShaderNodeMix"); mix1.data_type = "RGBA"
    mix1.inputs[7].default_value = (0.85, 0.62, 0.22, 1)  # gilt bands
    L.new(s1.outputs[0], mix1.inputs["Factor"]); L.new(ramp.outputs[0], mix1.inputs[6])
    mix2 = nt.nodes.new("ShaderNodeMix"); mix2.data_type = "RGBA"
    mix2.inputs[7].default_value = (0.92, 0.88, 0.78, 1)  # blank label block
    L.new(lab.outputs[0], mix2.inputs["Factor"]); L.new(mix1.outputs[2], mix2.inputs[6])
    L.new(mix2.outputs[2], b.inputs["Base Color"])
    mt = nt.nodes.new("ShaderNodeMath"); mt.operation = "MULTIPLY"; mt.inputs[1].default_value = 0.9
    L.new(s1.outputs[0], mt.inputs[0]); L.new(mt.outputs[0], b.inputs["Metallic"])
    return m


def mat_pages():
    m, nt = _nodes("ENV_book_pages")
    if not nt:
        return m
    L = nt.links
    b = _bsdf(nt, (0.88, 0.83, 0.7), 0.8)
    w = nt.nodes.new("ShaderNodeTexWave")
    w.wave_type = "BANDS"
    w.bands_direction = "Z"
    w.inputs["Scale"].default_value = 60
    w.inputs["Distortion"].default_value = 2
    tc = nt.nodes.new("ShaderNodeTexCoord")
    L.new(tc.outputs["Object"], w.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.2
    L.new(w.outputs["Fac"], bp.inputs["Height"])
    L.new(bp.outputs[0], b.inputs["Normal"])
    return m


def mat_ceramic(name, color, rough=0.12):
    return mat_simple(name, color, rough, **{"Coat Weight": 0.6, "Coat Roughness": 0.03, "Subsurface Weight": 0.05})


# =========================================================== asset import
def import_asset(mid, coll, loc=(0, 0, 0), rot_z=0.0, scale=1.0, name=None):
    path = os.path.join(MODELS, mid, mid + "_1k.gltf")
    before = set(bpy.data.objects)
    lc = bpy.context.view_layer.layer_collection
    def find(lc, c):
        if lc.collection == c:
            return lc
        for ch in lc.children:
            r = find(ch, c)
            if r:
                return r
    prev = bpy.context.view_layer.active_layer_collection
    bpy.context.view_layer.active_layer_collection = find(lc, coll)
    bpy.ops.import_scene.gltf(filepath=path)
    bpy.context.view_layer.active_layer_collection = prev
    new = [o for o in bpy.data.objects if o not in before]
    M = Matrix.Translation(loc) @ Matrix.Rotation(rot_z, 4, "Z") @ Matrix.Diagonal((scale, scale, scale, 1))
    for o in new:
        if o.parent is None:
            o.matrix_world = M @ o.matrix_world
        o.name = (name or ("ENV_" + mid)) + ("_" + o.name if len(new) > 1 else "")
        _link(o, coll)
    return new


def ray_z(x, y, z_from=2.2, ignore=()):
    dg = bpy.context.evaluated_depsgraph_get()
    bpy.context.view_layer.update()
    o = Vector((x, y, z_from))
    for _ in range(10):
        hit, loc, nor, idx, ob, mtx = bpy.context.scene.ray_cast(dg, o, Vector((0, 0, -1)))
        if not hit:
            return 0.0
        if ob.name in ignore or ob.original.name in ignore:
            o = loc + Vector((0, 0, -1e-4))
            continue
        return loc.z
    return 0.0


# =========================================================== room
def build_room(C, M):
    x0, x1, yb, yf, ch, t = ROOM["x0"], ROOM["x1"], ROOM["y_back"], ROOM["y_front"], ROOM["ceil"], ROOM["wall_t"]
    # floor (UV in metres / 1.6)
    bm = bmesh.new()
    fx0, fx1, fy0, fy1 = x0, x1, yf, yb
    vs = [bm.verts.new(v) for v in [(fx0, fy0, 0), (fx1, fy0, 0), (fx1, fy1, 0), (fx0, fy1, 0)]]
    f = bm.faces.new(vs)
    uv = bm.loops.layers.uv.new()
    for l in f.loops:
        co = l.vert.co
        l[uv].uv = (co.y / 1.6, co.x / 1.6)  # planks run along depth
    me = bpy.data.meshes.new("ENV_floor")
    bm.to_mesh(me)
    bm.free()
    fl = _obj("ENV_floor", me, C)
    fl.data.materials.append(M["floor"])
    # back wall with window opening (4 pieces, world-space verts for continuous texture)
    W = WIN
    pieces = [((x0 - t, W["x0"]), (0, ch)), ((W["x1"], x1 + t), (0, ch)), ((W["x0"], W["x1"]), (0, W["z0"])), ((W["x0"], W["x1"]), (W["z1"], ch))]
    for i, ((a, b), (c, d)) in enumerate(pieces):
        bbox(f"ENV_wall_back_{i}", (b - a, t, d - c), ((a + b) / 2, yb + t / 2, (c + d) / 2), M["wall"], C, bevel=0, bake=True)
    bbox("ENV_wall_left", (t, yb - yf, ch), (x0 - t / 2, (yb + yf) / 2, ch / 2), M["wall"], C, bevel=0, bake=True)
    bbox("ENV_wall_right", (t, yb - yf, ch), (x1 + t / 2, (yb + yf) / 2, ch / 2), M["wall"], C, bevel=0, bake=True)
    bbox("ENV_ceiling", (x1 - x0 + 2 * t, yb - yf, 0.1), ((x0 + x1) / 2, (yb + yf) / 2, ch + 0.05), M["ceiling"], C, bevel=0, bake=True)
    # baseboards + crown moulding via profile extrusion
    base_prof = [(0, 0), (0.016, 0), (0.016, 0.07), (0.012, 0.085), (0.008, 0.095), (0.004, 0.1), (0, 0.1)]
    crown_prof = [(0, 0), (0, -0.09), (0.008, -0.088), (0.014, -0.075), (0.02, -0.06), (0.04, -0.045), (0.055, -0.03),
                  (0.07, -0.012), (0.075, -0.004), (0.078, 0), ]
    def extrude(name, prof, p0, p1, inward, z0, mat):
        p0, p1, n = Vector(p0), Vector(p1), Vector(inward)
        bm = bmesh.new()
        rows = []
        for P in (p0, p1):
            rows.append([bm.verts.new(P + n * d + Vector((0, 0, z0 + h))) for d, h in prof])
        for i in range(len(prof) - 1):
            bm.faces.new((rows[0][i], rows[0][i + 1], rows[1][i + 1], rows[1][i]))
        bm.faces.new(rows[0][::-1]); bm.faces.new(rows[1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me); bm.free()
        ob = _obj(name, me, C)
        ob.data.materials.append(mat)
        ob.modifiers.new("ws", "WEIGHTED_NORMAL")
        return ob
    extrude("ENV_baseboard_back", base_prof, (x0, yb, 0), (x1, yb, 0), (0, -1, 0), 0, M["trim"])
    extrude("ENV_baseboard_left", base_prof, (x0, yf, 0), (x0, yb, 0), (1, 0, 0), 0, M["trim"])
    extrude("ENV_baseboard_right", base_prof, (x1, yf, 0), (x1, yb, 0), (-1, 0, 0), 0, M["trim"])
    extrude("ENV_crown_back", crown_prof, (x0, yb, 0), (x1, yb, 0), (0, -1, 0), ch, M["trim"])
    extrude("ENV_crown_left", crown_prof, (x0, yf, 0), (x0, yb, 0), (1, 0, 0), ch, M["trim"])
    extrude("ENV_crown_right", crown_prof, (x1, yf, 0), (x1, yb, 0), (-1, 0, 0), ch, M["trim"])
    # wall outlet + light switch (small believable details)
    bbox("ENV_outlet", (0.07, 0.01, 0.11), (-0.15, yb - 0.005, 0.3), M["trim"], C, bevel=0.003)
    for dz in (0.022, -0.022):
        bbox("ENV_outlet_slot", (0.012, 0.004, 0.016), (-0.15, yb - 0.011, 0.3 + dz), M["dark_plastic"], C, bevel=0.001, segs=1)
    bbox("ENV_switch", (0.07, 0.01, 0.11), (x1 - 0.005, -0.4, 1.2), M["trim"], C, rot=(0, 0, math.pi / 2), bevel=0.003)


def build_window(C, M):
    W, yb, t = WIN, ROOM["y_back"], ROOM["wall_t"]
    cx = (W["x0"] + W["x1"]) / 2
    w, h = W["x1"] - W["x0"], W["z1"] - W["z0"]
    cz = (W["z0"] + W["z1"]) / 2
    cw, cd = 0.075, 0.022  # casing width / proud of wall
    # interior casing (architrave)
    bbox("ENV_win_casing_top", (w + 2 * cw + 0.02, cd, cw + 0.01), (cx, yb - cd / 2, W["z1"] + cw / 2 + 0.005), M["trim"], C, bevel=0.005)
    bbox("ENV_win_casing_L", (cw, cd, h), (W["x0"] - cw / 2, yb - cd / 2, cz), M["trim"], C, bevel=0.005)
    bbox("ENV_win_casing_R", (cw, cd, h), (W["x1"] + cw / 2, yb - cd / 2, cz), M["trim"], C, bevel=0.005)
    bbox("ENV_win_apron", (w + 2 * cw - 0.02, cd, 0.07), (cx, yb - cd / 2, W["z0"] - 0.055), M["trim"], C, bevel=0.005)
    # jamb liners in the reveal
    bbox("ENV_win_jamb_L", (0.015, t, h), (W["x0"] + 0.0075, yb + t / 2, cz), M["trim"], C, bevel=0.002)
    bbox("ENV_win_jamb_R", (0.015, t, h), (W["x1"] - 0.0075, yb + t / 2, cz), M["trim"], C, bevel=0.002)
    bbox("ENV_win_jamb_T", (w, t, 0.015), (cx, yb + t / 2, W["z1"] - 0.0075), M["trim"], C, bevel=0.002)
    # sill / stool
    bbox("ENV_win_sill", (w + 0.16, t + 0.07, 0.03), (cx, yb + t / 2 - 0.035, W["z0"] - 0.005), M["trim"], C, bevel=0.006)
    # sash frame + mullions (two panels + transom)
    yS = yb + t * 0.6
    fw = 0.05
    for nm, sz, lc in [("top", (w - 0.03, 0.05, fw), (cx, yS, W["z1"] - 0.015 - fw / 2)),
                       ("bot", (w - 0.03, 0.05, fw), (cx, yS, W["z0"] + 0.01 + fw / 2)),
                       ("L", (fw, 0.05, h - 0.03), (W["x0"] + 0.015 + fw / 2, yS, cz)),
                       ("R", (fw, 0.05, h - 0.03), (W["x1"] - 0.015 - fw / 2, yS, cz)),
                       ("mid", (0.04, 0.046, (W["z1"] - 0.015 - fw) - (W["z0"] + 0.01 + fw) + 0.004), (cx, yS, ((W["z1"] - 0.015 - fw) + (W["z0"] + 0.01 + fw)) / 2)),
                       ("transom", (w - 0.03 - 2 * fw + 0.004, 0.042, 0.035), (cx, yS, W["z0"] + h * 0.68))]:
        bbox("ENV_win_frame_" + nm, sz, lc, M["window_frame"], C, bevel=0.004)
    g = bbox("ENV_win_glass", (w - 0.08, 0.004, h - 0.08), (cx, yS + 0.012, cz), M["glass"], C, bevel=0)
    # latch
    bbox("ENV_win_latch", (0.02, 0.02, 0.06), (cx - 0.035, yS - 0.03, cz - 0.05), M["brass"], C, bevel=0.004)
    # curtain rod + brackets + finials
    rz, ry = W["z1"] + 0.08, yb - 0.135
    rx0, rx1 = W["x0"] - 0.28, W["x1"] + 0.28
    mb = MB()
    mb.cyl(0.011, 0.011, rx1 - rx0, loc=((rx0 + rx1) / 2, ry, rz), rot=(0, math.pi / 2, 0), segs=20)
    for x in (rx0 - 0.02, rx1 + 0.02):
        mb.sphere(0.024, loc=(x, ry, rz), segs=20, rings=12)
    for x in (rx0 + 0.06, rx1 - 0.06):
        mb.box((0.012, 0.135, 0.012), loc=(x, ry + 0.0675, rz))
        mb.cyl(0.025, 0.025, 0.008, loc=(x, yb - 0.004, rz), rot=(math.pi / 2, 0, 0), segs=20)
    rod = mb.obj("ENV_curtain_rod", C, [M["black_metal"]], smooth=True)
    _bevel(rod, 0.002, 2, harden=False)
    # fairy lights draped along the rod (3 swags)
    fairy_lights(C, M, rx0 - 0.02, rx1 + 0.02, ry - 0.02, rz - 0.02, 3, 0.17)
    # curtains (cloth folds)
    curtain(C, M, "ENV_curtain_L", rx0 + 0.07, W["x0"] + 0.17, ry, rz - 0.035, 1.05, seed=1)
    curtain(C, M, "ENV_curtain_R", W["x1"] - 0.17, rx1 - 0.07, ry, rz - 0.035, 1.05, seed=2)


def fairy_lights(C, M, xa, xb, y, z, swags, sag):
    pts = []
    n = 120
    for i in range(n + 1):
        t = i / n
        local = (t * swags) % 1.0
        zz = z - sag * 4 * local * (1 - local) + 0.004 * math.sin(i * 1.7)
        pts.append((xa + (xb - xa) * t, y - 0.012 * math.sin(local * math.pi), zz))
    tube("ENV_fairy_wire", pts, 0.0012, C, M["stem"], res=1)
    mb = MB()
    for i in range(3, n - 1, 4):
        p = pts[i]
        mb.sphere(0.0075, loc=(p[0], p[1], p[2] - 0.011), scale=(1, 1, 1.35), segs=10, rings=8)
    mb.obj("ENV_fairy_bulbs", C, [M["fairy"]], smooth=True)


def curtain(C, M, name, xa, xb, y, ztop, zbot, seed=0):
    r = random.Random(seed)
    nx, nz = 90, 46
    width = xb - xa
    folds = max(3, int(width / 0.075))
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new()
    grid = []
    phases = [r.uniform(0, 0.6) for _ in range(5)]
    famp = [r.uniform(0.75, 1.25) for _ in range(folds + 2)]
    for j in range(nz + 1):
        v = j / nz
        z = ztop - v * (ztop - zbot)
        row = []
        for i in range(nx + 1):
            u = i / nx
            uw = u + 0.025 * math.sin(u * 17 + phases[3]) + 0.015 * math.sin(u * 31 + phases[4] + v * 2)
            fi = min(folds + 1, max(0, int(uw * folds)))
            amp = (0.016 + 0.034 * v ** 0.8) * famp[fi]
            ph = 2 * math.pi * uw * folds
            yy = y + amp * math.sin(ph) + 0.006 * math.sin(ph * 2.0 + phases[0] + v * 3) + 0.004 * math.sin(v * 9 + u * 4 + phases[1])
            # gentle flare toward bottom + slight drift
            xx = xa + u * width + (u - 0.5) * 0.04 * v ** 2 + 0.01 * math.sin(v * 4 + phases[2]) * v
            zz = z + (0.012 * math.sin(ph + 1.3) * v ** 4)
            row.append(bm.verts.new((xx, yy, zz)))
        grid.append(row)
    for j in range(nz):
        for i in range(nx):
            f = bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
            for l, (a, b) in zip(f.loops, [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]):
                l[uvl].uv = (a / nx * width * 3, 1 - b / nz * 1.4 * 3)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    _smooth(me)
    ob = _obj(name, me, C)
    ob.data.materials.append(M["curtain"])
    s = ob.modifiers.new("thick", "SOLIDIFY")
    s.thickness = 0.004
    ob.modifiers.new("sub", "SUBSURF").levels = 1
    # rings
    mb = MB()
    for k in range(folds + 1):
        x = xa + k * width / folds
        mb_ring(mb, (x, y, ztop + 0.035))
    rg = mb.obj(name + "_rings", C, [M["black_metal"]], smooth=True)
    return ob


def mb_ring(mb, c):
    mb.cyl(0.019, 0.019, 0.006, loc=c, rot=(0, math.pi / 2, 0), segs=16)


def build_exterior(C, M):
    # buildings layer (10 m x 8 m), sky far behind.  UV-mapped planes.
    def plane(name, x0, x1, z0, z1, y, mat):
        bm = bmesh.new()
        uv = bm.loops.layers.uv.new()
        vs = [bm.verts.new(v) for v in [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]]
        f = bm.faces.new(vs)
        for l, u in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
            l[uv].uv = u
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me); bm.free()
        ob = _obj(name, me, C)
        ob.data.materials.append(mat)
        ob.visible_shadow = False
        return ob
    plane("ENV_ext_city", -3.2, 6.8, -2, 6, 8.0, M["city"])
    plane("ENV_ext_sky", -14, 16, -4, 16, 22.0, M["sky"])


# =========================================================== furniture & clutter
def build_bookshelf(C, M):
    sx, sy = -1.0, ROOM["y_back"] - 0.30
    import_asset("wooden_bookshelf_worn", C, (sx, sy, 0), 0, 1.0, "ENV_bookshelf")
    shelves = [0.11, 0.39, 0.67, 0.96, 1.28, 1.66]
    tops = [0.36, 0.64, 0.93, 1.25, 1.63, 2.03]
    BC = _coll("ENV_BOOKS", C)
    r = random.Random(42)
    front = sy - 0.26
    n_books = 0
    for si, (zb, zt) in enumerate(zip(shelves, tops)):
        H = zt - zb
        x = sx - 0.6 + 0.005
        xend = sx + 0.595
        lean_done = False
        while x < xend - 0.02:
            roll = r.random()
            room = xend - x
            if roll < 0.10 and room > 0.25:
                # horizontal stack
                bw = r.uniform(0.17, 0.24)
                z = zb
                for k in range(r.randint(2, 5)):
                    t = r.uniform(0.025, 0.045)
                    w = bw * r.uniform(0.85, 1.0)
                    d = r.uniform(0.15, 0.21)
                    if z + t > zt - 0.01:
                        break
                    book(BC, M, (w, d, t), (x + bw / 2 + r.uniform(-0.01, 0.01), front + d / 2 + 0.01, z + t / 2), (0, 0, r.uniform(-0.12, 0.12)), r, flat=True)
                    n_books += 1
                    z += t
                # small object on the stack sometimes
                if z < zt - 0.12 and r.random() < 0.6:
                    trinket(BC, M, (x + bw / 2, front + 0.1, z), r)
                x += bw + 0.015
            elif roll < 0.16 and room > 0.14:
                trinket(BC, M, (x + 0.06, front + 0.12, zb), r, big=True, hmax=H - 0.03)
                x += 0.13
            elif roll < 0.20:
                x += r.uniform(0.02, 0.06)  # gap
            else:
                run = r.randint(4, 12)
                hb = r.uniform(0.62, 0.92) * H
                for k in range(run):
                    t = r.uniform(0.016, 0.042)
                    hh = min(H - 0.015, hb * r.uniform(0.86, 1.08))
                    d = r.uniform(0.15, 0.22)
                    if x + t > xend:
                        break
                    book(BC, M, (t, d, hh), (x + t / 2, front + d / 2 + r.uniform(0, 0.02), zb + hh / 2), (0, 0, r.uniform(-0.02, 0.02)), r)
                    n_books += 1
                    x += t + r.uniform(0.0005, 0.003)
                # leaning book at the end of the run
                if r.random() < 0.55 and xend - x > 0.12:
                    t = r.uniform(0.02, 0.035)
                    hh = min(H - 0.03, hb * r.uniform(0.85, 1.0))
                    a = math.radians(r.uniform(12, 24))
                    px = x + hh * math.sin(a) * 0.98
                    cxz = Vector((px, zb)) + Vector((t / 2 * math.cos(a) - hh / 2 * math.sin(a), t / 2 * math.sin(a) + hh / 2 * math.cos(a)))
                    d = r.uniform(0.15, 0.2)
                    book(BC, M, (t, d, hh), (cxz.x, front + d / 2 + 0.01, cxz.y), (0, -a, 0), r)
                    n_books += 1
                    x = px + t * math.cos(a) + 0.01
    # top of shelf: boxes + plant
    import_asset("cardboard_box_01", C, (sx - 0.3, sy + 0.02, 2.063), 0.2, 0.75, "ENV_box_shelftop")
    import_asset("potted_plant_04", C, (sx + 0.38, sy - 0.05, 2.063), 0.0, 1.1, "ENV_plant_shelftop")
    # trailing plant on shelf top: pothos vines hanging down front edge
    vines(C, M, (sx + 0.38, sy - 0.12, 2.12), r)
    return n_books


def vines(C, M, start, r):
    for k in range(4):
        pts = [Vector(start) + Vector((r.uniform(-0.05, 0.05), 0, 0))]
        p = pts[0].copy()
        p.y -= 0.12
        pts.append(p.copy())
        L = r.uniform(0.35, 0.75)
        n = 10
        for i in range(n):
            p = p + Vector((r.uniform(-0.04, 0.04), -0.005, -L / n))
            pts.append(p.copy())
        path = smooth_path([tuple(v) for v in pts], 4)
        tube(f"ENV_vine_{k}", path, 0.0025, C, M["stem"], res=1, to_mesh=True)
        mb = MB()
        for i in range(2, len(path), 3):
            q = Vector(path[i])
            side = 1 if i % 2 else -1
            s = r.uniform(0.014, 0.021)
            mb.sphere(s, loc=(q.x + side * s * 0.9, q.y - 0.004, q.z), scale=(1.0, 0.12, 0.8), segs=10, rings=6)
        lv = mb.obj(f"ENV_vine_leaves_{k}", C, [M["leaf"]], smooth=True)
        for poly in lv.data.polygons:
            pass


def book(C, M, size, loc, rot, r, flat=False):
    w, d, h = size  # x, y, z extents in world-aligned (before rot)
    mb = MB()
    cov = 0.0022
    mb.box((w, d, h), mi=0)
    # pages: slightly smaller, sticking up a hair, set back from spine
    if flat:
        mb.box((w - 0.004, d - 0.008, h - 2 * cov), loc=(0.002, 0.004, 0), mi=1)
    else:
        mb.box((w - 2 * cov, d - 0.006, h - 0.006), loc=(0, 0.004, 0.0012), mi=1)
    ob = mb.obj("ENV_book", C, [M["book"], M["pages"]], smooth=True, loc=loc, rot=rot)
    _bevel(ob, min(0.0025, w * 0.2), 2, angle=60)
    return ob


def trinket(C, M, base, r, big=False, hmax=0.2):
    x, y, z = base
    kind = r.choice(["vase", "box", "frame", "globe"]) if big else r.choice(["vase", "cube", "candle"])
    if kind == "vase":
        h = min(hmax, r.uniform(0.1, 0.18) if big else r.uniform(0.06, 0.1))
        prof = [(0.0, 0), (0.03, 0), (0.042, h * 0.3), (0.035, h * 0.75), (0.02, h * 0.92), (0.024, h), (0.018, h), (0.012, h * 0.8), (0.0, h * 0.8)]
        sc = 1.0 if big else 0.7
        prof = [(a * sc, b) for a, b in prof]
        lathe("ENV_vase", prof, C, [r.choice([M["ceramic_teal"], M["ceramic_mustard"], M["ceramic_white"]])], 32, (x, y, z))
    elif kind in ("box", "cube"):
        s = r.uniform(0.07, 0.11) if big else r.uniform(0.04, 0.06)
        bbox("ENV_trinket_box", (s * 1.3, s, min(hmax, s * 0.7)), (x, y, z + min(hmax, s * 0.7) / 2), r.choice([M["wood_dark"], M["ceramic_teal"], M["cardboard"]]), C, rot=(0, 0, r.uniform(-0.3, 0.3)), bevel=0.003)
    elif kind == "candle":
        lathe("ENV_candle", [(0, 0), (0.025, 0), (0.025, 0.06), (0.02, 0.064), (0, 0.062)], C, [M["ceramic_white"]], 24, (x, y, z))
    elif kind == "frame":
        h = min(hmax, 0.16)
        fr = bbox("ENV_photo_frame", (0.12, 0.015, h), (x, y + 0.02, z + h / 2 * math.cos(0.15)), M["wood_dark"], C, rot=(0.15, 0, 0), bevel=0.003)
        bbox("ENV_photo", (0.09, 0.002, h - 0.035), (x, y + 0.02 - 0.008, z + h / 2 * math.cos(0.15) + 0.001), M["painting"], C, rot=(0.15, 0, 0), bevel=0)
    elif kind == "globe":
        hh = min(hmax, 0.2)
        rr = min(0.065, (hh - 0.06) / 2)
        lathe("ENV_globe_stand", [(0, 0), (0.045, 0), (0.045, 0.012), (0.008, 0.02), (0.008, 0.05), (0, 0.05)], C, [M["brass"]], 24, (x, y, z))
        mb = MB()
        mb.sphere(rr, loc=(x, y, z + 0.05 + rr), segs=24, rings=14)
        mb.obj("ENV_globe", C, [M["ceramic_teal"]], smooth=True)


def laundry_pile(C, M, name, loc, size, colors, seed, rot=0):
    r = random.Random(seed)
    objs = []
    for k, col in enumerate(colors):
        mb = MB()
        sx, sy, sz = size
        sx *= r.uniform(0.7, 1.0); sy *= r.uniform(0.7, 1.0)
        mb.sphere(0.5, scale=(sx, sy, sz * r.uniform(0.6, 1.0)), segs=32, rings=18)
        bm = mb.bm
        for v in bm.verts:
            if v.co.z < 0:
                v.co.z *= 0.15
            v.co.x += 0.25 * sz * math.sin(v.co.y * 40 + k) * (v.co.z > 0)
        ob = mb.obj(f"{name}_{k}", C, [col], smooth=True,
                    loc=(loc[0] + r.uniform(-0.08, 0.08) * size[0] * 3, loc[1] + r.uniform(-0.05, 0.05), loc[2] + k * size[2] * 0.4),
                    rot=(r.uniform(-0.15, 0.15), r.uniform(-0.15, 0.15), rot + r.uniform(-0.6, 0.6)))
        tx = bpy.data.textures.new(f"{name}_tx{k}", "CLOUDS")
        tx.noise_scale = 0.08
        dm = ob.modifiers.new("disp", "DISPLACE")
        dm.texture = tx
        dm.strength = 0.03
        dm.mid_level = 0.5
        ob.modifiers.new("sub", "SUBSURF").levels = 1
        objs.append(ob)
    return objs


def pizza_box(C, M, loc, rot_z, open_deg=0):
    s, hgt = 0.36, 0.045
    mb = MB()
    mb.box((s, s, 0.004), loc=(0, 0, 0.002))
    for (dx, dy, sx, sy) in [(0, -s / 2, s, 0.004), (0, s / 2, s, 0.004), (-s / 2, 0, 0.004, s), (s / 2, 0, 0.004, s)]:
        mb.box((sx, sy, hgt), loc=(dx, dy, hgt / 2))
    base = mb.obj("ENV_pizzabox_base", C, [M["cardboard"]], smooth=True, loc=loc, rot=(0, 0, rot_z))
    _bevel(base, 0.0015, 1)
    # lid hinged at back edge
    a = math.radians(open_deg)
    lid = bbox("ENV_pizzabox_lid", (s + 0.006, s + 0.006, 0.004), (0, 0, 0), M["pizzabox"], C, bevel=0.0015, segs=1)
    lid.parent = base
    hinge = Vector((0, s / 2, hgt))
    lid.matrix_parent_inverse = Matrix()
    lid.location = hinge + Vector((0, -math.cos(a) * s / 2, math.sin(a) * s / 2))
    lid.rotation_euler = (a, 0, 0)
    # UV for the lid top so the image maps once
    me = lid.data
    uvl = me.uv_layers.new()
    for poly in me.polygons:
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uvl.data[li].uv = (co.x / s + 0.5, co.y / s + 0.5)
    return base


def floor_lamp(C, M, loc):
    x, y = loc[0], loc[1]
    mb = MB()
    mb.cyl(0.14, 0.13, 0.025, loc=(x, y, 0.0125), segs=40)
    mb.cyl(0.012, 0.012, 1.5, loc=(x, y, 0.77), segs=16)
    mb.cyl(0.02, 0.02, 0.05, loc=(x, y, 1.5), segs=16)
    lamp = mb.obj("ENV_floorlamp_stand", C, [M["brass"]], smooth=True)
    _bevel(lamp, 0.003, 2, harden=False)
    shade = lathe("ENV_floorlamp_shade", [(0.13, 1.42), (0.2, 1.42), (0.135, 1.72), (0.13, 1.72)], C, [M["lampshade"]], 48)
    s = shade.modifiers.new("thick", "SOLIDIFY"); s.thickness = 0.004
    bulb = MB()
    bulb.sphere(0.035, loc=(x, y, 1.56), segs=20, rings=12)
    b = bulb.obj("ENV_floorlamp_bulb", C, [M["bulb"]], smooth=True)
    shade.location = (x, y, 0)


def wall_picture(C, M, loc, w=0.34, h=0.44):
    x, y, z = loc
    fw, fd = 0.03, 0.025
    mb = MB()
    mb.box((w, fd, fw), loc=(0, 0, h / 2 - fw / 2))
    mb.box((w, fd, fw), loc=(0, 0, -h / 2 + fw / 2))
    mb.box((fw, fd, h - 2 * fw), loc=(-w / 2 + fw / 2, 0, 0))
    mb.box((fw, fd, h - 2 * fw), loc=(w / 2 - fw / 2, 0, 0))
    fr = mb.obj("ENV_picture_frame", C, [M["wood_dark"]], smooth=True, loc=(x, y - fd / 2, z))
    _bevel(fr, 0.004, 3)
    bbox("ENV_picture_mat", (w - 2 * fw + 0.004, 0.004, h - 2 * fw + 0.004), (x, y - 0.006, z), M["trim"], C, bevel=0)
    art = bbox("ENV_picture_art", (w - 2 * fw - 0.05, 0.002, h - 2 * fw - 0.06), (x, y - 0.009, z), M["painting"], C, bevel=0)
    me = art.data
    uvl = me.uv_layers.new()
    for poly in me.polygons:
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uvl.data[li].uv = (co.x / (w - 2 * fw - 0.05) + 0.5, co.z / (h - 2 * fw - 0.06) + 0.5)


def build_rug(C, M):
    x, y, w, d = 0.55, 0.75, 2.1, 1.45
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new()
    vs = [bm.verts.new(v) for v in [(-w / 2, -d / 2, 0), (w / 2, -d / 2, 0), (w / 2, d / 2, 0), (-w / 2, d / 2, 0)]]
    f = bm.faces.new(vs)
    for l, u in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        l[uv].uv = u
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=24, use_grid_fill=True)
    me = bpy.data.meshes.new("ENV_rug")
    bm.to_mesh(me); bm.free()
    ob = _obj("ENV_rug", me, C, (x, y, 0.001), (0, 0, 0.06))
    ob.data.materials.append(M["rug"])
    s = ob.modifiers.new("thick", "SOLIDIFY"); s.thickness = 0.008; s.offset = 1
    _bevel(ob, 0.003, 2, angle=60)
    # corner flip/wrinkle
    # fringe
    mb = MB()
    for side in (-1, 1):
        for i in range(60):
            fx = -w / 2 + 0.02 + i * (w - 0.04) / 59
            mb.box((0.006, 0.05, 0.003), loc=(fx, side * (d / 2 + 0.024), 0.0015))
    fr = mb.obj("ENV_rug_fringe", C, [M["ceramic_white"]], loc=(x, y, 0.001), rot=(0, 0, 0.06))


def build_couch_area(C, M):
    sx, sy = 0.95, ROOM["y_back"] - 0.50
    for o in import_asset("sofa_02", C, (sx, sy, 0), 0.0, 1.0, "ENV_sofa"):
        if o.type == "MESH":
            o.data.materials.clear()
            o.data.materials.append(M["sofa"])
    bpy.context.view_layer.update()
    seat = ray_z(sx, sy - 0.05)
    # throw pillows (asset is two pillows ~1 m apart)
    pil = import_asset("throw_pillows_01", C, (sx + 0.02, sy + 0.12, seat - 0.02), 0.0, 1.0, "ENV_pillows")
    # extra knit pillow in mustard
    mb = MB()
    mb.sphere(0.5, scale=(0.4, 0.14, 0.36), segs=32, rings=18)
    for v in mb.bm.verts:
        v.co.x *= 1 - 0.25 * (v.co.z / 0.18) ** 2
        v.co.z *= 1 - 0.25 * (v.co.x / 0.2) ** 2
    p = mb.obj("ENV_pillow_mustard", C, [M["knit_mustard"]], smooth=True, loc=(sx - 0.18, sy + 0.12, seat + 0.17), rot=(-0.25, 0.15, 0.12))
    p.modifiers.new("sub", "SUBSURF").levels = 1
    # blanket draped over right arm (laundry-like)
    laundry_pile(C, M, "ENV_couch_laundry", (sx + 0.62, sy - 0.05, seat + 0.02), (0.38, 0.32, 0.12),
                 [M["cloth_blue"], M["cloth_grey"], M["cloth_white"]], 5)
    # gamepad on seat
    import_asset("gamepad", C, (sx + 0.15, sy - 0.12, seat + 0.002), 0.5, 0.42, "ENV_gamepad")
    # side table + pizza box in front of the couch
    import_asset("side_table_01", C, (sx - 0.1, sy - 0.85, 0), 0.1, 1.0, "ENV_coffee_table")
    bpy.context.view_layer.update()
    tz = ray_z(sx - 0.1, sy - 0.85)
    pizza_box(C, M, (sx - 0.1, sy - 0.86, tz), 0.25, 0)
    # soda cans
    for i, (dx, dy) in enumerate([(-0.16, 0.12), (0.17, -0.1)]):
        lathe(f"ENV_can_{i}", [(0, 0), (0.028, 0), (0.033, 0.01), (0.033, 0.11), (0.027, 0.122), (0.0, 0.122)], C,
              [M["can_red"] if i == 0 else M["can_green"]], 32, (sx - 0.1 + dx, sy - 0.85 + dy, tz))
    floor_lamp(C, M, (ROOM["x1"] - 0.2, ROOM["y_back"] - 0.25))
    # big plant between bookshelf and couch
    import_asset("potted_plant_02", C, (-0.06, ROOM["y_back"] - 0.36, 0), 0.0, 0.8, "ENV_plant_big")
    # small plant on the window sill
    import_asset("potted_plant_04", C, (WIN["x1"] - 0.14, ROOM["y_back"] + 0.03, WIN["z0"] + 0.01), 1.0, 0.85, "ENV_plant_sill")


def build_clutter(C, M):
    # cardboard boxes stacked against the left wall (moving-in boxes)
    import_asset("cardboard_box_01", C, (-1.42, 0.85, 0), 1.57, 1.0, "ENV_box_a")
    import_asset("cardboard_box_01", C, (-1.4, 0.88, 0.335), 1.4, 0.85, "ENV_box_b")
    import_asset("cardboard_box_01", C, (-1.38, 0.25, 0), 1.75, 0.9, "ENV_box_c")
    import_asset("trashbag", C, (ROOM["x1"] - 0.35, 0.35, 0), 0.4, 0.9, "ENV_trashbag")
    laundry_pile(C, M, "ENV_floor_laundry", (1.5, 0.75, 0.04), (0.42, 0.34, 0.12), [M["cloth_red"], M["cloth_blue"], M["cloth_white"]], 9)
    laundry_pile(C, M, "ENV_floor_laundry2", (-0.9, 0.95, 0.03), (0.3, 0.25, 0.09), [M["cloth_grey"], M["cloth_green"]], 3)
    # crumpled paper balls
    r = random.Random(5)
    for i in range(5):
        mb = MB()
        mb.sphere(0.03, segs=12, rings=8)
        for v in mb.bm.verts:
            v.co *= r.uniform(0.75, 1.2)
        ob = mb.obj(f"ENV_paperball_{i}", C, [M["paper_white"]], loc=(r.uniform(-0.8, 1.6), r.uniform(-0.4, 1.0), 0.026))
    # wall clock + picture above the desk-area
    import_asset("wall_clock", C, (0.02, ROOM["y_back"], 2.3), 0.0, 0.7, "ENV_clock")
    wall_picture(C, M, (-0.02, ROOM["y_back"], 1.78), 0.34, 0.44)
    build_more_furniture(C, M)


def build_more_furniture(C, M):
    """Extra pieces that make the room read as a cramped, lived-in apartment."""
    xr = ROOM["x1"]
    # media console + TV on the right wall (facing -X)
    con = bbox("ENV_tv_console", (1.2, 0.4, 0.48), (xr - 0.2, -0.55, 0.24), M["drawer_wood"], C, rot=(0, 0, math.pi / 2), bevel=0.006)
    for k, dy in enumerate((-0.3, 0.3)):
        bbox(f"ENV_tv_console_door{k}", (0.58, 0.015, 0.4), (xr - 0.405, -0.55 + dy, 0.26), M["trim"], C, rot=(0, 0, math.pi / 2), bevel=0.004)
        pull(C, M, (0, 0, 0), 0.08) if False else None
    for k in range(4):
        lathe(f"ENV_tv_console_leg{k}", [(0, 0), (0.018, 0), (0.012, 0.06), (0, 0.06)], C, [M["brass"]], 16,
              (xr - 0.05 - 0.3 * (k % 2), -1.1 + 1.1 * (k // 2), -0.06)).location.z = 0.0
    con.location.z = 0.3
    for o in C.objects:
        if o.name.startswith("ENV_tv_console_door"):
            o.location.z = 0.31
    mb = MB()
    mb.box((1.0, 0.035, 0.58), loc=(0, 0, 0))
    tv = mb.obj("ENV_tv", C, [M["dark_plastic"]], smooth=True, loc=(xr - 0.12, -0.55, 1.35), rot=(0, 0, math.pi / 2))
    _bevel(tv, 0.006, 3)
    bbox("ENV_tv_screen", (0.97, 0.002, 0.55), (xr - 0.12 - 0.0185, -0.55, 1.35), M["screen_black"], C, rot=(0, 0, math.pi / 2), bevel=0)
    import_asset("gamepad", C, (xr - 0.25, -0.35, 0.54), 2.0, 0.4, "ENV_gamepad2")
    import_asset("potted_plant_04", C, (xr - 0.22, -1.0, 0.54), 0.0, 1.0, "ENV_plant_console")
    for i in range(3):
        book(C, M, (0.2, 0.15, 0.02), (xr - 0.22, -0.05, 0.55 + i * 0.02), (0, 0, 0.1 * i), random.Random(i), flat=True)
    # door on the right wall, front part of the room
    dy, dw, dh = -2.3, 0.86, 2.05
    bbox("ENV_door", (0.04, dw, dh), (xr - 0.01, dy, dh / 2), M["trim"], C, bevel=0.004)
    for k, (zz, hh) in enumerate([(0.55, 0.75), (1.5, 0.85)]):
        bbox(f"ENV_door_panel{k}", (0.01, dw - 0.2, hh), (xr - 0.033, dy, zz), M["trim"], C, bevel=0.006)
    for k, (yy, ww, zz, hh) in enumerate([(dy - dw / 2 - 0.035, 0.07, dh / 2, dh), (dy + dw / 2 + 0.035, 0.07, dh / 2, dh), (dy, dw + 0.14, dh + 0.035, 0.07)]):
        bbox(f"ENV_door_casing{k}", (0.025, ww, hh), (xr - 0.0125, yy, zz), M["trim"], C, bevel=0.004)
    lathe("ENV_door_knob", [(0, 0), (0.028, 0), (0.028, 0.008), (0.01, 0.02), (0.01, 0.045), (0.026, 0.055), (0.02, 0.07), (0, 0.072)],
          C, [M["brass"]], 24, (0, 0, 0)).matrix_world = Matrix.Translation((xr - 0.03, dy + 0.33, 1.0)) @ Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Rotation(math.pi, 4, "X")
    # coat hooks + hoodie hanging next to the door
    # shoes by the door
    for k in range(4):
        mb = MB()
        mb.sphere(0.5, scale=(0.27, 0.1, 0.08), segs=20, rings=10)
        for v in mb.bm.verts:
            if v.co.z < 0:
                v.co.z *= 0.2
        sh = mb.obj(f"ENV_shoe{k}", C, [M["cloth_white"] if k < 2 else M["cloth_blue"]], smooth=True,
                    loc=(xr - 0.3 - 0.13 * (k % 2), -1.75 + 0.35 * (k // 2) + 0.03 * k, 0.004), rot=(0, 0, 0.3 * k + 1.3))
    # second picture + poster on the left wall
    picL = []
    wall_picture(C, M, (0, 0, 0), 0.5, 0.36)
    for o in [o for o in C.objects if o.name.startswith("ENV_picture") and o.location.x == 0 and o.location.z == 0]:
        o.matrix_world = Matrix.Translation((ROOM["x0"] + 0.0, -0.4, 1.65)) @ Matrix.Rotation(math.pi / 2, 4, "Z") @ Matrix.LocRotScale(o.location, o.rotation_euler, o.scale)
    # laundry drying rack with clothes (left side, front of the boxes)
    rx, ry = -1.25, -0.55
    pts_l = [(rx - 0.35, ry - 0.25, 0), (rx - 0.35, ry + 0.25, 0.9), ]
    for sx in (-0.35, 0.35):
        tube("ENV_rack_leg", [(rx + sx, ry - 0.28, 0), (rx + sx, ry + 0.0, 0.95), (rx + sx, ry + 0.28, 0)], 0.008, C, M["brushed_metal"], res=2)
    for k in range(7):
        yy = ry - 0.21 + k * 0.07
        zz = 0.95 - abs(yy - ry) / 0.28 * 0.95
        tube("ENV_rack_bar", [(rx - 0.35, yy, zz), (rx + 0.35, yy, zz)], 0.004, C, M["brushed_metal"], res=1)
    cloth_cols = [M["cloth_red"], M["cloth_white"], M["cloth_blue"], M["knit_mustard"]]
    for k, (yy, w, h) in enumerate([(-0.07, 0.3, 0.35), (0.0, 0.25, 0.3), (0.07, 0.35, 0.42), (-0.14, 0.2, 0.25)]):
        x0 = rx - 0.3 + k * 0.15
        zz = 0.95 - abs(yy) / 0.28 * 0.95
        bm = bmesh.new()
        n, m = 10, 8
        g = []
        for j in range(m + 1):
            row = []
            for i in range(n + 1):
                u, v = i / n, j / m
                row.append(bm.verts.new((x0 + u * w, ry + yy + 0.012 * math.sin(u * 9 + k) + (0.01 if v < 0.15 else 0) * (0.15 - v) * 0, zz + 0.006 - v * h + 0.01 * math.sin(u * 6 + k * 2) * v)))
            g.append(row)
        for j in range(m):
            for i in range(n):
                bm.faces.new((g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]))
        me = bpy.data.meshes.new("ENV_rack_cloth")
        bm.to_mesh(me); bm.free(); _smooth(me)
        ob = _obj(f"ENV_rack_cloth{k}", me, C)
        ob.data.materials.append(cloth_cols[k])
        so = ob.modifiers.new("t", "SOLIDIFY"); so.thickness = 0.003
        ob.modifiers.new("s", "SUBSURF").levels = 1
    # pendant lamp over the coffee table
    import_asset("modern_ceiling_lamp_01", C, (0.95, 0.7, ROOM["ceil"] - 1.173), 0.0, 1.0, "ENV_pendant")
    # bean bag in the corner
    mb = MB()
    mb.sphere(0.5, scale=(0.75, 0.7, 0.55), segs=32, rings=16)
    for v in mb.bm.verts:
        if v.co.z < -0.05:
            v.co.z = -0.05 + (v.co.z + 0.05) * 0.4
        if v.co.z > 0.12:
            v.co.z -= (v.co.z - 0.12) * 0.5 * (1 - min(1, abs(v.co.x) * 3))
    bb = mb.obj("ENV_beanbag", C, [M["knit_mustard"]], smooth=True, loc=(-1.1, -1.5, 0.155))
    bb.modifiers.new("s", "SUBSURF").levels = 1


# =========================================================== desk
DESK = dict(x0=-0.85, x1=0.85, y0=-0.75, y1=0.0, top=0.79, th=0.035)


def build_desk(C, M):
    D = DESK
    cx = (D["x0"] + D["x1"]) / 2
    cy = (D["y0"] + D["y1"]) / 2
    W, Dp = D["x1"] - D["x0"], D["y1"] - D["y0"]
    zt = D["top"] - D["th"] / 2
    top = bbox("ENV_desk_top", (W, Dp, D["th"]), (cx, cy, zt), M["desk_wood"], C, bevel=0.006, segs=4, bake=True)
    under = D["top"] - D["th"]
    # pedestals
    for side, (a, b) in (("L", (D["x0"] + 0.01, -0.44)), ("R", (0.44, D["x1"] - 0.01))):
        pw = b - a
        pc = (a + b) / 2
        fy = D["y0"] + 0.035  # carcass front
        bbox(f"ENV_desk_{side}_sideA", (0.018, Dp - 0.04, under), (a + 0.009, cy + 0.005, under / 2), M["desk_wood"], C, bevel=0.002, bake=True)
        bbox(f"ENV_desk_{side}_sideB", (0.018, Dp - 0.04, under), (b - 0.009, cy + 0.005, under / 2), M["desk_wood"], C, bevel=0.002, bake=True)
        bbox(f"ENV_desk_{side}_back", (pw, 0.012, under - 0.06), (pc, D["y1"] - 0.03, under / 2 + 0.03), M["desk_wood"], C, bevel=0.002, bake=True)
        bbox(f"ENV_desk_{side}_plinth", (pw - 0.04, 0.018, 0.06), (pc, fy + 0.03, 0.03), M["dark_plastic"], C, bevel=0.002)
        # drawers: heights from top
        hs = [0.15, 0.22, 0.29]
        z = under - 0.004
        for k, h in enumerate(hs):
            z0 = z - h
            fr = bbox(f"ENV_desk_{side}_drawer{k}", (pw - 0.008, 0.02, h - 0.005), (pc, fy - 0.01, z0 + h / 2), M["drawer_wood"], C, bevel=0.004, bake=True)
            pull(C, M, (pc, fy - 0.02, z0 + h / 2 + (h * 0.22 if k else 0)), 0.12 if k else 0.1)
            z = z0 - 0.004
        # drawer gap shadow backing
        bbox(f"ENV_desk_{side}_carcass_front", (pw, 0.004, under), (pc, fy + 0.002, under / 2), M["dark_plastic"], C, bevel=0)
    # centre: shallow pencil drawer + recessed modesty panel
    bbox("ENV_desk_center_drawer", (0.86, 0.02, 0.07), (0, D["y0"] + 0.025, under - 0.04), M["drawer_wood"], C, bevel=0.004, bake=True)
    pull(C, M, (0, D["y0"] + 0.015, under - 0.04), 0.16)
    bbox("ENV_desk_apron_back", (0.86, 0.004, 0.075), (0, D["y0"] + 0.038, under - 0.04), M["dark_plastic"], C, bevel=0)
    bbox("ENV_desk_modesty", (0.86, 0.018, 0.5), (0, D["y0"] + 0.1, under - 0.08 - 0.25), M["desk_wood"], C, bevel=0.003, bake=True)
    # grommet hole cover (cable port) at the back
    lathe("ENV_desk_grommet", [(0, 0.0), (0.03, 0.0), (0.03, 0.003), (0.0, 0.003)], C, [M["dark_plastic"]], 32, (0.62, -0.06, D["top"]))
    # coaster under mug (handled in props)


def pull(C, M, loc, length):
    x, y, z = loc
    mb = MB()
    mb.cyl(0.006, 0.006, length, loc=(x, y - 0.025, z), rot=(0, math.pi / 2, 0), segs=16)
    for dx in (-length / 2 + 0.012, length / 2 - 0.012):
        mb.cyl(0.0045, 0.0045, 0.025, loc=(x + dx, y - 0.0125, z), rot=(math.pi / 2, 0, 0), segs=12)
    ob = mb.obj("ENV_drawer_pull", C, [M["brushed_metal"]], smooth=True)
    _bevel(ob, 0.0015, 2, harden=False)


# --------------------------------------------------------- desk props
def build_laptop(C, M, loc=(-0.18, -0.4), rot_z=math.radians(20), open_deg=108):
    LC = C
    w, d, tb, tl = 0.325, 0.225, 0.013, 0.006
    z = DESK["top"]
    root = bpy.data.objects.new("ENV_laptop", None)
    LC.objects.link(root)
    root.location = (loc[0], loc[1], z)
    root.rotation_euler = (0, 0, rot_z)
    # base (keyboard toward camera = -Y local, hinge at +Y)
    mb = MB()
    mb.box((w, d, tb), loc=(0, 0, tb / 2))
    base = mb.obj("ENV_laptop_base", LC, [M["alu"]], smooth=True)
    _bevel(base, 0.004, 4)
    base.parent = root
    # rubber feet
    mb = MB()
    for fx in (-w / 2 + 0.02, w / 2 - 0.02):
        for fy in (-d / 2 + 0.02, d / 2 - 0.02):
            mb.cyl(0.006, 0.006, 0.002, loc=(fx, fy, -0.0005), segs=12)
    mb.obj("ENV_laptop_feet", LC, [M["dark_plastic"]]).parent = root
    # keyboard well + keys
    bbox("ENV_laptop_kbwell", (w - 0.04, 0.105, 0.0012), (0, 0.035, tb - 0.0004), M["dark_plastic"], LC, bevel=0.001, segs=1).parent = root
    mb = MB()
    kw, gap = 0.0155, 0.0025
    rows = [14, 14, 13, 12, 11]
    ky0 = 0.035 + 0.105 / 2 - 0.012
    for ri, n in enumerate(rows):
        total = w - 0.05
        kx = total / n
        for ki in range(n):
            kxw = kx - gap
            mb.box((kxw, 0.0165, 0.0016), loc=(-total / 2 + kx * (ki + 0.5), ky0 - ri * 0.0195, tb + 0.0005))
    # space bar row
    total = w - 0.05
    for (xx, ww) in [(-0.12, 0.02), (-0.097, 0.02), (-0.074, 0.02), (0.0, 0.12), (0.074, 0.02), (0.097, 0.02), (0.12, 0.02)]:
        mb.box((ww, 0.0165, 0.0016), loc=(xx, ky0 - 5 * 0.0195, tb + 0.0005))
    keys = mb.obj("ENV_laptop_keys", LC, [M["keys"]], smooth=True)
    _bevel(keys, 0.0012, 2)
    keys.parent = root
    # trackpad
    bbox("ENV_laptop_trackpad", (0.105, 0.065, 0.0008), (0, -0.07, tb), M["alu_dark"], LC, bevel=0.0015, segs=2).parent = root
    # hinge
    mb = MB()
    mb.cyl(0.005, 0.005, w - 0.09, loc=(0, d / 2 - 0.004, tb + 0.002), rot=(0, math.pi / 2, 0), segs=16)
    mb.obj("ENV_laptop_hinge", LC, [M["alu_dark"]], smooth=True).parent = root
    # lid: pivot at hinge, built in its own frame with screen facing -Y (toward keyboard side)
    lid_piv = bpy.data.objects.new("ENV_laptop_lid_pivot", None)
    LC.objects.link(lid_piv)
    lid_piv.parent = root
    lid_piv.location = (0, d / 2 - 0.004, tb + 0.003)
    lid_piv.rotation_euler = (-math.radians(open_deg - 90), 0, 0)
    lh = d - 0.005
    mb = MB()
    mb.box((w, tl, lh), loc=(0, tl / 2, lh / 2 + 0.002))
    lid = mb.obj("ENV_laptop_lid", LC, [M["alu"]], smooth=True)
    _bevel(lid, 0.0035, 4)
    lid.parent = lid_piv
    bez = bbox("ENV_laptop_bezel", (w - 0.006, 0.0008, lh - 0.006), (0, -0.0003, lh / 2 + 0.002), M["screen_black"], LC, bevel=0.002, segs=2)
    bez.parent = lid_piv
    sw, sh = w - 0.022, (w - 0.022) * 10 / 16
    scr = bbox("ENV_laptop_screen", (sw, 0.0004, sh), (0, -0.0009, lh / 2 + 0.002 + 0.004), M["screen"], LC, bevel=0)
    me = scr.data
    uvl = me.uv_layers.new()
    for poly in me.polygons:
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uvl.data[li].uv = (co.x / sw + 0.5, co.z / sh + 0.5)
    scr.parent = lid_piv
    # webcam dot
    mb = MB()
    mb.cyl(0.0018, 0.0018, 0.0006, loc=(0, -0.0012, lh - 0.004), rot=(math.pi / 2, 0, 0), segs=12)
    mb.obj("ENV_laptop_cam", LC, [M["screen_black"]]).parent = lid_piv
    return root


def build_mug(C, M, loc):
    x, y = loc
    z = DESK["top"]
    # coaster (cork)
    lathe("ENV_coaster", [(0, 0), (0.052, 0), (0.054, 0.002), (0.054, 0.004), (0.052, 0.005), (0, 0.005)], C, [M["cork"]], 40, (x, y, z))
    z += 0.005
    R, H, wt = 0.041, 0.095, 0.004
    prof = [(0.0, 0.004), (R - 0.006, 0.0), (R - 0.002, 0.002), (R, 0.008), (R + 0.001, H * 0.5), (R + 0.0015, H - 0.003),
            (R + 0.0005, H), (R - wt + 0.0005, H), (R - wt, H - 0.004), (R - wt - 0.0005, 0.012), (R - wt - 0.006, 0.008), (0.0, 0.008)]
    def mi(c):
        rr = math.hypot(c.x, c.y)
        return 1 if (c.z > H * 0.55 and c.z < H * 0.72 and rr > R - 0.0015) else 0
    mug = lathe("ENV_mug", prof, C, [M["mug"], M["mug_band"]], 64, (x, y, z), mi_func=mi)
    # coffee surface
    lathe("ENV_coffee", [(0, H - 0.017), (R - wt - 0.0003, H - 0.017), (R - wt - 0.0003, H - 0.019)], C, [M["coffee"]], 48, (x, y, z))
    # handle on the right (+X, slightly toward camera)
    a = math.radians(-25)
    pts = []
    for i in range(25):
        t = i / 24
        ang = -math.pi / 2 + math.pi * t
        rx = 0.026 * math.cos(ang)
        rz = 0.03 * math.sin(ang)
        px = R - 0.002 + rx * 1.0 + (0.004 if 0.1 < t < 0.9 else 0)
        pts.append((px, 0, H * 0.5 + rz))
    rot = Matrix.Rotation(a, 3, "Z")
    pts = [tuple(rot @ Vector(p) + Vector((x, y, z))) for p in pts]
    h = tube("ENV_mug_handle", pts, 0.0055, C, M["mug"], res=4, to_mesh=True)
    h.scale = (1, 1, 1)
    # steam is left to compositing
    return mug


def build_pencil_cup(C, M, loc):
    x, y = loc
    z = DESK["top"]
    R, H = 0.037, 0.1
    prof = [(0, 0.0), (R - 0.003, 0), (R, 0.003), (R + 0.002, H), (R - 0.003, H), (R - 0.004, 0.006), (0, 0.006)]
    lathe("ENV_pencilcup", prof, C, [M["ceramic_teal"]], 48, (x, y, z))
    r = random.Random(3)
    cols = [M["pencil_yellow"], M["pencil_red"], M["pencil_blue"], M["pencil_green"], M["pencil_yellow"], M["pencil_orange"]]
    for i, col in enumerate(cols):
        ang = i / len(cols) * 2 * math.pi + r.uniform(-0.3, 0.3)
        rr = r.uniform(0.008, 0.02)
        tilt = r.uniform(0.08, 0.22)
        L = r.uniform(0.15, 0.18)
        pencil(C, M, (x + rr * math.cos(ang), y + rr * math.sin(ang), z + 0.008), (tilt * math.sin(ang + math.pi), -tilt * math.cos(ang + math.pi), 0), L, col, i)
    # a pen too
    mb = MB()
    mb.cyl(0.0045, 0.0045, 0.14, loc=(0, 0, 0.07), segs=16)
    mb.cyl(0.0045, 0.0015, 0.016, loc=(0, 0, 0.148), segs=16, mi=1)
    mb.box((0.002, 0.004, 0.05), loc=(0, 0.005, 0.11), mi=1)
    ob = mb.obj("ENV_pen", C, [M["pen_black"], M["brushed_metal"]], smooth=True, loc=(x - 0.01, y + 0.012, z + 0.008), rot=(-0.12, 0.18, 0.5))


def pencil(C, M, base, rot, L, colmat, i, lying=False):
    mb = MB()
    r = 0.0037
    body = L - 0.03
    mb.cyl(r, r, body, loc=(0, 0, body / 2), segs=6, mi=0)
    mb.cyl(r * 0.98, 0.0012, 0.02, loc=(0, 0, body + 0.01), segs=6, mi=1)
    mb.cyl(0.0012, 0.0002, 0.005, loc=(0, 0, body + 0.0215), segs=8, mi=2)
    mb.cyl(r + 0.0003, r + 0.0003, 0.012, loc=(0, 0, -0.006), segs=16, mi=3)
    mb.cyl(r, r * 0.95, 0.008, loc=(0, 0, -0.016), segs=16, mi=4)
    # flip so the point is up for cup pencils
    ob = mb.obj(f"ENV_pencil_{i}", C, [colmat, M["pencil_wood"], M["graphite"], M["brushed_metal"], M["eraser"]], smooth=False, loc=base, rot=rot)
    if not lying:
        ob.location.z += 0.022
    _bevel(ob, 0.0004, 1, angle=50, harden=False)
    return ob


def build_paper_sketch(C, M, mug_loc):
    """Lined paper with pencil house sketch, slight curl, leaning back against the mug rim."""
    pw, ph = 0.15, 0.205
    nx, nz = 24, 32
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new()
    grid = []
    for j in range(nz + 1):
        v = j / nz
        row = []
        for i in range(nx + 1):
            u = i / nx
            xx = (u - 0.5) * pw
            zz = v * ph
            # gentle cylindrical curl across width + corner lift at top-right
            yy = -0.006 * (1 - (2 * u - 1) ** 2) + 0.012 * max(0, (u - 0.7) / 0.3) ** 2 * max(0, (v - 0.75) / 0.25) ** 2
            yy += 0.003 * math.sin(v * 3.0)
            row.append(bm.verts.new((xx, yy, zz)))
        grid.append(row)
    for j in range(nz):
        for i in range(nx):
            f = bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
            for l, (a, b) in zip(f.loops, [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]):
                l[uvl].uv = (a / nx, b / nz)
    me = bpy.data.meshes.new("ENV_sketch_paper")
    bm.to_mesh(me); bm.free()
    _smooth(me)
    mx, my = mug_loc
    R = 0.042
    lean = math.radians(22)
    rz = math.radians(-12)
    # bottom edge position: in front of the mug so the paper back touches the rim
    contact_h = 0.095
    by = my - R - contact_h * math.tan(lean) + 0.004
    ob = _obj("ENV_sketch_paper", me, C, (mx - 0.075, by, DESK["top"] + 0.0005), (-lean, 0, rz))
    ob.data.materials.append(M["sketch"])
    s = ob.modifiers.new("thick", "SOLIDIFY"); s.thickness = 0.0006
    return ob


def build_sticky_notes(C, M):
    specs = [((-0.04, -0.66), 0.25, M["sticky_yellow"]), ((0.075, -0.645), -0.12, M["sticky_pink"]), ((0.03, -0.69), 0.05, M["sticky_yellow"])]
    for i, ((x, y), rz, mat) in enumerate(specs):
        s = 0.076
        bm = bmesh.new()
        n = 8
        g = []
        for j in range(n + 1):
            row = []
            for k in range(n + 1):
                u, v = k / n, j / n
                zc = 0.004 * max(0, v - 0.6) ** 2 / 0.16  # curl up at the unglued edge
                row.append(bm.verts.new(((u - 0.5) * s, (v - 0.5) * s, zc)))
            g.append(row)
        for j in range(n):
            for k in range(n):
                bm.faces.new((g[j][k], g[j][k + 1], g[j + 1][k + 1], g[j + 1][k]))
        me = bpy.data.meshes.new(f"ENV_sticky_{i}")
        bm.to_mesh(me); bm.free()
        _smooth(me)
        ob = _obj(f"ENV_sticky_{i}", me, C, (x, y, DESK["top"] + 0.0006 + i * 0.0004), (0, 0, rz))
        ob.data.materials.append(mat)
        so = ob.modifiers.new("thick", "SOLIDIFY"); so.thickness = 0.0008 if i != 2 else 0.006
    # the third one is a little pad (thick stack)


def build_phone(C, M, loc, rot_z):
    x, y = loc
    w, d, t = 0.072, 0.15, 0.008
    mb = MB()
    mb.box((w, d, t), loc=(0, 0, t / 2))
    body = mb.obj("ENV_phone", C, [M["phone_case"]], smooth=True, loc=(x, y, DESK["top"]), rot=(0, 0, rot_z))
    _bevel(body, 0.006, 5, angle=30)
    scr = bbox("ENV_phone_screen", (w - 0.006, d - 0.006, 0.0006), (0, 0, t + 0.0002), M["screen_black"], C, bevel=0.004, segs=3)
    scr.parent = body
    # charging cable curving to the back of the desk
    rot = Matrix.Rotation(rot_z, 3, "Z")
    start = Vector((x, y, DESK["top"])) + rot @ Vector((0, d / 2 + 0.008, 0.004))
    ctrl = [start, start + rot @ Vector((0, 0.04, -0.0015)), Vector((x + 0.08, y + 0.18, DESK["top"] + 0.0025)),
            Vector((x + 0.02, y + 0.32, DESK["top"] + 0.0025)), Vector((x + 0.12, y + 0.47, DESK["top"] + 0.0025)), Vector((0.62, -0.06, DESK["top"] - 0.01)), Vector((0.62, -0.06, DESK["top"] - 0.25))]
    path = smooth_path([tuple(v) for v in ctrl], 10)
    tube("ENV_phone_cable", path, 0.0018, C, M["cable_white"], res=2)
    mb = MB()
    mb.box((0.009, 0.02, 0.005), loc=tuple(start + rot @ Vector((0, 0.002, 0))))
    plug = mb.obj("ENV_phone_plug", C, [M["cable_white"]])
    plug.rotation_euler = (0, 0, 0)


def build_desk_extras(C, M):
    # notebook stack at back-left (behind laptop)
    r = random.Random(8)
    z = DESK["top"]
    for i, mat in enumerate([M["cloth_blue"], M["notebook_red"], M["wood_dark"]]):
        t = 0.012
        book(C, M, (0.21, 0.15, t), (-0.6 + r.uniform(-0.01, 0.01), -0.18, z + t / 2), (0, 0, 0.1 + r.uniform(-0.08, 0.08)), r, flat=True)
        z += t
    # a few loose pencils / eraser near laptop
    pencil(C, M, (0.1, -0.3, DESK["top"] + 0.0037), (0, math.pi / 2, 0.4), 0.17, M["pencil_red"], 90, lying=True)
    bbox("ENV_eraser", (0.04, 0.02, 0.01), (0.13, -0.56, DESK["top"] + 0.005), M["eraser"], C, rot=(0, 0, 0.5), bevel=0.003)
    # desk lamp-free: a small succulent at the back right
    import_asset("potted_plant_04", C, (0.7, -0.12, DESK["top"]), 0.3, 0.75, "ENV_desk_plant")


def build_paperclip(coll, M, loc=(0.30, 0.12, 1.345), rot=(0, math.radians(12), 0)):
    """Gem clip: 7 cm long, 1.8 cm wide, wire r=1.8 mm. Origin at the bottom centre of the clip."""
    Wd, L = 0.018, 0.07
    pts = []
    def P(x, z):
        pts.append((x - Wd / 2, 0.0, z))
    def A(xc, zc, r, a0, a1, n=20):
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            P(xc + r * math.cos(a), zc + r * math.sin(a))
    rO = 0.5 * Wd
    rT = 0.4 * Wd
    rI = 0.3 * Wd
    P(0, 0.72 * L)
    A(0.5 * Wd, rO, rO, math.pi, 2 * math.pi)
    A(0.6 * Wd, L - rT, rT, 0, math.pi)
    A(0.5 * Wd, 0.0105 + rI, rI, math.pi, 2 * math.pi)
    P(0.8 * Wd, 0.69 * L)
    # remove duplicate consecutive points
    clean = [pts[0]]
    for p in pts[1:]:
        if (Vector(p) - Vector(clean[-1])).length > 1e-5:
            clean.append(p)
    ob = tube("PAPERCLIP", clean, 0.0018, coll, M["paperclip"], res=5, to_mesh=True)
    ob.name = "PAPERCLIP"
    ob.data.name = "PAPERCLIP"
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def build_chair(C, M):
    x, y = 0.0, 0.22
    mb = MB()
    for k in range(5):
        a = k * 2 * math.pi / 5 + math.pi / 2
        mb.box((0.3, 0.035, 0.03), loc=(x + 0.15 * math.cos(a), y + 0.15 * math.sin(a), 0.07), rot=(0, 0, a))
        mb.cyl(0.024, 0.024, 0.035, loc=(x + 0.29 * math.cos(a), y + 0.29 * math.sin(a), 0.03), rot=(math.pi / 2, 0, a + math.pi / 2), segs=16)
    mb.cyl(0.025, 0.025, 0.32, loc=(x, y, 0.24), segs=20)
    base = mb.obj("ENV_chair_base", C, [M["dark_plastic"]], smooth=True)
    _bevel(base, 0.005, 2, harden=False)
    seat = bbox("ENV_chair_seat", (0.48, 0.46, 0.08), (x, y + 0.02, 0.43), M["chair_fabric"], C, bevel=0.03, segs=4)
    # curved, tufted backrest
    bm = bmesh.new()
    nx, nz = 16, 14
    g = []
    for j in range(nz + 1):
        row = []
        for i in range(nx + 1):
            u, v = i / nx - 0.5, j / nz
            wdt = 0.44 * (1 - 0.18 * (v - 0.55) ** 2 * 4) if v > 0.55 else 0.44
            xx = u * wdt
            yy = 0.06 * (2 * u) ** 2 - 0.01 * math.sin(v * math.pi)
            row.append(bm.verts.new((xx, yy, v * 0.52)))
        g.append(row)
    for j in range(nz):
        for i in range(nx):
            bm.faces.new((g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]))
    me = bpy.data.meshes.new("ENV_chair_back")
    bm.to_mesh(me); bm.free(); _smooth(me)
    back = _obj("ENV_chair_back", me, C, (x, y + 0.27, 0.55), (-0.12, 0, 0))
    back.data.materials.append(M["chair_fabric"])
    so = back.modifiers.new("t", "SOLIDIFY"); so.thickness = 0.07; so.offset = 1
    back.modifiers.new("s", "SUBSURF").levels = 2
    bbox("ENV_chair_spine", (0.06, 0.03, 0.3), (x, y + 0.3, 0.56), M["dark_plastic"], C, rot=(-0.3, 0, 0), bevel=0.008)


# =========================================================== material library
def materials():
    M = {}
    M["wall"] = mat_wall()
    M["ceiling"] = mat_simple("ENV_ceiling", (0.85, 0.8, 0.72), 0.85)
    M["trim"] = mat_simple("ENV_trim_white", (0.86, 0.83, 0.77), 0.3, **{"Coat Weight": 0.2})
    M["floor"] = mat_pbr("ENV_floor_laminate", TEX + "/laminate_floor_02", 1.0, "UV", tint=(1.0, 0.82, 0.62), tint_fac=0.35, rough_mul=0.8, nor_str=0.6)
    OAK = os.path.join(EA, "dl", "oak_veneer_01")
    M["desk_wood"] = mat_pbr("ENV_desk_wood", OAK, 1.7, "Object", tint=(1.0, 0.7, 0.42), tint_fac=0.45, rough_mul=0.6, rough_add=0.05, nor_str=0.35, coat=0.2, rot=(0, 0, math.pi / 2), hsv=(0.5, 1.15, 1.0))
    M["drawer_wood"] = mat_pbr("ENV_drawer_wood", OAK, 1.7, "Object", tint=(1.0, 0.66, 0.38), tint_fac=0.5, rough_mul=0.6, rough_add=0.05, nor_str=0.35, coat=0.15, rot=(0, math.pi / 2, 0), random_tint=0.05, hsv=(0.5, 1.15, 0.92))
    M["sofa"] = mat_fabric("ENV_sofa_velvet", (0.03, 0.22, 0.26), 0.75, 1.0, 0.7, 7.0)
    M["wood_dark"] = mat_simple("ENV_wood_dark", (0.16, 0.07, 0.03), 0.35, **{"Coat Weight": 0.4})
    M["window_frame"] = mat_simple("ENV_window_frame", (0.9, 0.88, 0.84), 0.25)
    M["glass"] = mat_glass()
    M["brass"] = mat_simple("ENV_brass", (0.85, 0.62, 0.3), 0.25, 1.0)
    M["black_metal"] = mat_simple("ENV_black_metal", (0.03, 0.03, 0.03), 0.35, 1.0)
    M["brushed_metal"] = mat_simple("ENV_brushed_metal", (0.8, 0.8, 0.82), 0.25, 1.0)
    M["dark_plastic"] = mat_simple("ENV_dark_plastic", (0.025, 0.025, 0.028), 0.45)
    M["curtain"] = mat_fabric("ENV_curtain_linen", (0.88, 0.74, 0.52), 0.9, 0.5, 0.5, 6.0, translucent=0.2)
    M["sky"] = mat_emit_image("ENV_exterior_sky", os.path.join(EA, "sky.jpg"), 2.2)
    M["city"] = mat_emit_image("ENV_exterior_city", os.path.join(EA, "city.png"), 1.6, alpha=True)
    M["book"] = mat_books()
    M["pages"] = mat_pages()
    M["ceramic_teal"] = mat_ceramic("ENV_ceramic_teal", (0.02, 0.38, 0.36))
    M["ceramic_mustard"] = mat_ceramic("ENV_ceramic_mustard", (0.85, 0.52, 0.06))
    M["ceramic_white"] = mat_ceramic("ENV_ceramic_white", (0.85, 0.82, 0.76), 0.3)
    M["cardboard"] = mat_simple("ENV_cardboard", (0.55, 0.36, 0.18), 0.8)
    M["stem"] = mat_simple("ENV_stem", (0.12, 0.3, 0.06), 0.6)
    M["leaf"] = mat_simple("ENV_leaf", (0.06, 0.32, 0.05), 0.35, **{"Subsurface Weight": 0.2, "Coat Weight": 0.3})
    M["painting"] = mat_image("ENV_painting", os.path.join(EA, "painting.jpg"), 0.6)
    M["rug"] = mat_image("ENV_rug", os.path.join(EA, "rug.jpg"), 0.9, extra={"Sheen Weight": 0.6})
    M["pizzabox"] = mat_image("ENV_pizzabox", os.path.join(EA, "pizzabox.jpg"), 0.8)
    M["knit_mustard"] = mat_fabric("ENV_knit_mustard", (0.82, 0.48, 0.06), 0.9, 0.6, 1.0, 10.0)
    M["cloth_blue"] = mat_fabric("ENV_cloth_denim", (0.1, 0.2, 0.42), 0.85, 0.3, 0.8, 8.0)
    M["cloth_grey"] = mat_fabric("ENV_cloth_grey", (0.4, 0.4, 0.42), 0.9, 0.5, 0.8, 8.0)
    M["cloth_white"] = mat_fabric("ENV_cloth_white", (0.85, 0.85, 0.82), 0.9, 0.4, 0.8, 8.0)
    M["cloth_red"] = mat_fabric("ENV_cloth_red", (0.6, 0.06, 0.05), 0.9, 0.5, 0.8, 8.0)
    M["cloth_green"] = mat_fabric("ENV_cloth_green", (0.1, 0.35, 0.18), 0.9, 0.5, 0.8, 8.0)
    M["chair_fabric"] = mat_fabric("ENV_chair_fabric", (0.08, 0.09, 0.11), 0.85, 0.3, 0.6, 8.0)
    M["lampshade"] = mat_fabric("ENV_lampshade", (0.92, 0.85, 0.7), 0.9, 0.3, 0.3, 6.0, translucent=0.6)
    M["fairy"] = mat_simple("ENV_fairy_bulb", (1.0, 0.85, 0.6), 0.2, **{"Emission Color": (1.0, 0.7, 0.35, 1), "Emission Strength": 6.0})
    M["bulb"] = mat_simple("ENV_bulb", (1.0, 0.9, 0.7), 0.3, **{"Emission Color": (1.0, 0.78, 0.5, 1), "Emission Strength": 8.0})
    M["can_red"] = mat_simple("ENV_can_red", (0.7, 0.03, 0.03), 0.2, 0.6, **{"Coat Weight": 0.5})
    M["can_green"] = mat_simple("ENV_can_green", (0.05, 0.4, 0.1), 0.2, 0.6, **{"Coat Weight": 0.5})
    M["paper_white"] = mat_simple("ENV_paper_white", (0.9, 0.9, 0.86), 0.7)
    M["alu"] = mat_simple("ENV_laptop_alu", (0.72, 0.73, 0.76), 0.28, 1.0)
    M["alu_dark"] = mat_simple("ENV_laptop_alu_dark", (0.45, 0.46, 0.5), 0.22, 1.0)
    M["keys"] = mat_simple("ENV_laptop_keys", (0.03, 0.03, 0.035), 0.55)
    M["screen_black"] = mat_simple("ENV_screen_black", (0.005, 0.005, 0.006), 0.08, **{"Coat Weight": 1.0, "Coat Roughness": 0.02})
    M["screen"] = mat_image("ENV_laptop_screen", os.path.join(EA, "screen.png"), 0.12, emission=1.4, extra={"Coat Weight": 1.0, "Coat Roughness": 0.03})
    M["mug"] = mat_ceramic("ENV_mug", (0.88, 0.84, 0.74), 0.15)
    M["mug_band"] = mat_ceramic("ENV_mug_band", (0.05, 0.4, 0.55), 0.15)
    M["coffee"] = mat_simple("ENV_coffee", (0.06, 0.025, 0.01), 0.05, **{"Coat Weight": 1.0, "Coat Roughness": 0.02})
    M["cork"] = mat_simple("ENV_cork", (0.5, 0.3, 0.15), 0.9)
    M["pencil_yellow"] = mat_simple("ENV_pencil_yellow", (0.95, 0.65, 0.02), 0.3, **{"Coat Weight": 0.5})
    M["pencil_red"] = mat_simple("ENV_pencil_red", (0.75, 0.04, 0.03), 0.3, **{"Coat Weight": 0.5})
    M["pencil_blue"] = mat_simple("ENV_pencil_blue", (0.04, 0.2, 0.7), 0.3, **{"Coat Weight": 0.5})
    M["pencil_green"] = mat_simple("ENV_pencil_green", (0.05, 0.45, 0.12), 0.3, **{"Coat Weight": 0.5})
    M["pencil_orange"] = mat_simple("ENV_pencil_orange", (0.95, 0.3, 0.03), 0.3, **{"Coat Weight": 0.5})
    M["pencil_wood"] = mat_simple("ENV_pencil_wood", (0.8, 0.55, 0.32), 0.6)
    M["graphite"] = mat_simple("ENV_graphite", (0.05, 0.05, 0.05), 0.3, 0.6)
    M["eraser"] = mat_simple("ENV_eraser", (0.95, 0.45, 0.5), 0.6)
    M["pen_black"] = mat_simple("ENV_pen_black", (0.02, 0.02, 0.03), 0.2, **{"Coat Weight": 0.8})
    M["sketch"] = mat_image("ENV_sketch_paper", os.path.join(EA, "sketch.jpg"), 0.75, bump=0.15, extra={"Subsurface Weight": 0.1})
    M["sticky_yellow"] = mat_simple("ENV_sticky_yellow", (0.98, 0.78, 0.12), 0.6)
    M["sticky_pink"] = mat_simple("ENV_sticky_pink", (0.98, 0.35, 0.45), 0.6)
    M["phone_case"] = mat_simple("ENV_phone_case", (0.04, 0.22, 0.3), 0.35, **{"Coat Weight": 0.4})
    M["cable_white"] = mat_simple("ENV_cable_white", (0.85, 0.85, 0.85), 0.35)
    M["notebook_red"] = mat_simple("ENV_notebook_red", (0.6, 0.08, 0.06), 0.5)
    M["paperclip"] = mat_simple("ENV_paperclip_red", (0.32, 0.0, 0.003), 0.35, 0.0,
                                **{"Coat Weight": 1.0, "Coat Roughness": 0.03, "Coat IOR": 1.5, "Specular IOR Level": 0.5})
    return M


# =========================================================== entry point
def build_environment():
    import env_images
    env_images.make_all(force=False)
    ENV = _coll("ENV")
    DESKC = _coll("ENV_DESK", ENV)
    CHAIR = _coll("ENV_CHAIR", ENV)
    EXT = _coll("ENV_EXTERIOR", ENV)
    M = materials()
    build_room(ENV, M)
    build_window(ENV, M)
    build_exterior(EXT, M)
    build_rug(ENV, M)
    n = build_bookshelf(ENV, M)
    build_couch_area(ENV, M)
    build_clutter(ENV, M)
    build_desk(DESKC, M)
    build_laptop(DESKC, M)
    build_mug(DESKC, M, (0.34, -0.38))
    build_paper_sketch(DESKC, M, (0.34, -0.38))
    build_pencil_cup(DESKC, M, (0.45, -0.2))
    build_sticky_notes(DESKC, M)
    build_phone(DESKC, M, (-0.47, -0.55), 0.35)
    build_desk_extras(DESKC, M)
    build_chair(CHAIR, M)
    build_paperclip(ENV, M)
    bpy.context.view_layer.update()
    return ENV
