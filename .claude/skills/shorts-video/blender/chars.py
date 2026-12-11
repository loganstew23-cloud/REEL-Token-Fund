"""
chars.py -- stylised egg-head characters for the Paperclip Short (Blender / Cycles).

Usage (inside an already-open scene):
    import chars
    chars.build_hero(pose="shot1_first_frame")   # -> collection "CHAR_HERO", empty "HERO_GRIP"
    chars.build_roommate_a()                     # -> collection "CHAR_ROOMMATE_A"
    chars.build_roommate_b()                     # -> collection "CHAR_ROOMMATE_B"

v2 multi-character API (all shots 2-12):
    inst = chars.build_char("A", "slap_down", base=(x, y, 0), facing_deg=0, expression="grin",
                            props={"R": "ENVELOPE"}, outline=1.0, detail=2)
    -> collection CHAR_<who>_<n>, empties CHAR_<who>_<n>_ROOT/_SPINE/_GRIP_R/_GRIP_L/_HUG/_LAP/_CHEST/_HEAD
    who: CAST keys; pose: POSES_G keys; expression: EXPRESSIONS keys; arm_r/arm_l: _arm_preset names.
    Flat-2D look (shot1 `flatten`) is applied automatically via flatten_char_materials().
    build_hero("shot1_first_frame") is unchanged (legacy path, no auto-flatten; shot1.py flattens itself).

Does NOT touch render settings, camera, world or other collections.
Outlines: inverted hull objects "<part>_OL" (shared mesh + Solidify, flipped normals,
material "CHAR_outline_black" = black emission on front faces / transparent on back faces,
ray visibility camera-only so they never cast shadows or show in reflections).
"""
import bpy
import bmesh
import math
import random
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree

V = Vector

# --------------------------------------------------------------------------------------
# materials
# --------------------------------------------------------------------------------------

def _mat(name, color, rough=0.5, spec=0.5, coat=0.0, sheen=0.0, metallic=0.0,
         bump=0.0, bump_scale=300.0, emission=None, sss=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (400, 0)
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    p.inputs["Base Color"].default_value = (*color, 1.0)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Specular IOR Level"].default_value = spec
    p.inputs["Metallic"].default_value = metallic
    if coat:
        p.inputs["Coat Weight"].default_value = coat
        p.inputs["Coat Roughness"].default_value = 0.25
    if sheen:
        p.inputs["Sheen Weight"].default_value = sheen
        p.inputs["Sheen Roughness"].default_value = 0.6
    if sss:
        p.inputs["Subsurface Weight"].default_value = sss
        p.inputs["Subsurface Radius"].default_value = (0.4, 0.3, 0.25)
        p.inputs["Subsurface Scale"].default_value = 0.02
    if emission:
        p.inputs["Emission Color"].default_value = (*emission[0], 1.0)
        p.inputs["Emission Strength"].default_value = emission[1]
    if bump:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = bump_scale
        nz.inputs["Detail"].default_value = 4.0
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        b = nt.nodes.new("ShaderNodeBump")
        b.inputs["Strength"].default_value = bump
        b.inputs["Distance"].default_value = 0.002
        nt.links.new(nz.outputs["Fac"], b.inputs["Height"])
        nt.links.new(b.outputs["Normal"], p.inputs["Normal"])
    nt.links.new(p.outputs["BSDF"], out.inputs["Surface"])
    m.diffuse_color = (*color, 1.0)
    return m


def _fabric_mat(name, color, weave_scale=900.0, strength=0.25, sheen=0.08, rough=0.8):
    """Cloth: soft sheen + fine weave bump + very low-frequency colour variation."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    p.inputs["Roughness"].default_value = rough
    p.inputs["Specular IOR Level"].default_value = 0.35
    p.inputs["Sheen Weight"].default_value = sheen
    p.inputs["Sheen Roughness"].default_value = 0.5
    tc = nt.nodes.new("ShaderNodeTexCoord")
    # colour variation
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    c0 = tuple(max(0.0, c * 0.86) for c in color)
    c1 = tuple(min(1.0, c * 1.06) for c in color)
    ramp.color_ramp.elements[0].color = (*c0, 1)
    ramp.color_ramp.elements[1].color = (*c1, 1)
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[1].position = 0.7
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    # weave bump (wave texture both directions)
    w1 = nt.nodes.new("ShaderNodeTexWave")
    w1.inputs["Scale"].default_value = weave_scale
    w1.inputs["Distortion"].default_value = 2.0
    nt.links.new(tc.outputs["Object"], w1.inputs["Vector"])
    nz2 = nt.nodes.new("ShaderNodeTexNoise")
    nz2.inputs["Scale"].default_value = weave_scale * 0.6
    nt.links.new(tc.outputs["Object"], nz2.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMath")
    mix.operation = "ADD"
    nt.links.new(w1.outputs["Fac"], mix.inputs[0])
    nt.links.new(nz2.outputs["Fac"], mix.inputs[1])
    b = nt.nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = strength
    b.inputs["Distance"].default_value = 0.001
    nt.links.new(mix.outputs["Value"], b.inputs["Height"])
    nt.links.new(b.outputs["Normal"], p.inputs["Normal"])
    nt.links.new(p.outputs["BSDF"], out.inputs["Surface"])
    m.diffuse_color = (*color, 1.0)
    return m



def _add_ao(m, dist=0.04, strength=0.55):
    """Multiply base colour by local ambient occlusion -> darker creases (folds, armpits, under hair)."""
    if m.get("ao_done"):
        return m
    m["ao_done"] = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = dist
    ao.only_local = True
    ao.samples = 8
    base = p.inputs["Base Color"]
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
    mix.inputs["Factor"].default_value = strength
    if base.links:
        nt.links.new(base.links[0].from_socket, mix.inputs["A"])
    else:
        mix.inputs["A"].default_value = base.default_value
    nt.links.new(ao.outputs["AO"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], base)
    return m


def _plaid_mat(name, color, scale=9.0):
    """Flannel check: two perpendicular band sets darkening the base colour."""
    m = _fabric_mat(name, color, weave_scale=700, strength=0.3)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    ramp_link = p.inputs["Base Color"].links[0]
    base_out = ramp_link.from_socket
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    bands = []
    for axis in ("X", "Z"):
        mul = nt.nodes.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = scale
        nt.links.new(sep.outputs[axis], mul.inputs[0])
        fr = nt.nodes.new("ShaderNodeMath"); fr.operation = 'PINGPONG'; fr.inputs[1].default_value = 0.5
        nt.links.new(mul.outputs[0], fr.inputs[0])
        st = nt.nodes.new("ShaderNodeMath"); st.operation = 'GREATER_THAN'; st.inputs[1].default_value = 0.32
        nt.links.new(fr.outputs[0], st.inputs[0])
        bands.append(st)
    add = nt.nodes.new("ShaderNodeMath"); add.operation = 'ADD'
    nt.links.new(bands[0].outputs[0], add.inputs[0]); nt.links.new(bands[1].outputs[0], add.inputs[1])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Max"].default_value = 2.0
    mr.inputs["To Min"].default_value = 1.0
    mr.inputs["To Max"].default_value = 0.25
    nt.links.new(add.outputs[0], mr.inputs["Value"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
    mix.inputs["Factor"].default_value = 1.0
    nt.links.new(base_out, mix.inputs["A"])
    comb = nt.nodes.new("ShaderNodeCombineColor")
    for k in ("Red", "Green", "Blue"):
        nt.links.new(mr.outputs["Result"], comb.inputs[k])
    nt.links.new(comb.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], p.inputs["Base Color"])
    return m


def _outline_mat():
    name = "CHAR_outline_black"
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_backface_culling = True  # EEVEE / viewport
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.012, 0.010, 0.010, 1)
    em.inputs["Strength"].default_value = 1.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geo.outputs["Backfacing"], mix.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(em.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    m.diffuse_color = (0, 0, 0, 1)
    return m


def _flat_mat(name, color, strength=1.0):
    """Unlit flat colour (eye dots, highlights, mouth interior)."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    m.diffuse_color = (*color, 1)
    return m


def _glossy_dark(name, color, rough=0.25):
    """Eye / mouth: near-black with a soft gloss so it reads as a shiny dot."""
    return _mat(name, color, rough=rough, spec=0.8, coat=0.6)


# --------------------------------------------------------------------------------------
# mesh builders
# --------------------------------------------------------------------------------------

def _mesh_from_rings(name, rings, pole_start=None, pole_end=None, closed=True):
    bm = bmesh.new()
    vr = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(rings[0])
    for a, b in zip(vr[:-1], vr[1:]):
        for j in range(n):
            if not closed and j == n - 1:
                continue
            k = (j + 1) % n
            bm.faces.new((a[j], a[k], b[k], b[j]))
    if pole_start is not None:
        ps = bm.verts.new(pole_start)
        for j in range(n):
            bm.faces.new((ps, vr[0][(j + 1) % n], vr[0][j]))
    if pole_end is not None:
        pe = bm.verts.new(pole_end)
        for j in range(n):
            bm.faces.new((pe, vr[-1][j], vr[-1][(j + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def _catmull(pts, n):
    P = [V(p) for p in pts]
    m = len(P)
    if m == 2:
        return [P[0].lerp(P[1], k / (n - 1)) for k in range(n)]
    ext = [P[0] + (P[0] - P[1])] + P + [P[-1] + (P[-1] - P[-2])]
    out = []
    for k in range(n):
        t = k / (n - 1) * (m - 1)
        i = min(int(t), m - 2)
        f = t - i
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f
                          + (-p0 + 3 * p1 - 3 * p2 + p3) * f ** 3))
    return out


def _tube_mesh(name, pts, radius, seg=14, samples=None, sec=(1.0, 1.0), up=None,
               cap0=True, cap1=True, cap_steps=4, ring_mod=None):
    """Swept tube along a Catmull-Rom path through pts.
    radius: float, list per control point, or callable(u in 0..1).
    ring_mod: optional callable(u, angle) -> radius multiplier (for folds).
    A radius ~0 at an end produces a pointed tip."""
    pts = [V(p) for p in pts]
    L = sum((b - a).length for a, b in zip(pts[:-1], pts[1:]))
    if samples is None:
        samples = max(8, int(L / 0.012) + 1)
    P = _catmull(pts, samples)
    if callable(radius):
        R = [radius(k / (samples - 1)) for k in range(samples)]
    elif isinstance(radius, (list, tuple)):
        m = len(radius)
        R = []
        for k in range(samples):
            t = k / (samples - 1) * (m - 1)
            i = min(int(t), m - 2)
            f = t - i
            R.append(radius[i] * (1 - f) + radius[i + 1] * f)
    else:
        R = [radius] * samples
    T = []
    for i in range(samples):
        a = P[max(i - 1, 0)]
        b = P[min(i + 1, samples - 1)]
        T.append((b - a).normalized())
    up = V(up) if up is not None else (V((0, 0, 1)) if abs(T[0].z) < 0.9 else V((0, -1, 0)))
    N = (up - T[0] * up.dot(T[0]))
    if N.length < 1e-6:
        N = T[0].orthogonal()
    N.normalize()
    frames = []
    for i in range(samples):
        if i > 0:
            q = T[i - 1].rotation_difference(T[i])
            N = q @ N
            N = (N - T[i] * N.dot(T[i])).normalized()
        frames.append((N.copy(), T[i].cross(N).normalized()))
    sx, sy = sec

    def ring(c, r, Nn, Bn, u):
        out = []
        for j in range(seg):
            a = 2 * math.pi * j / seg
            rr = r * (ring_mod(u, a) if ring_mod else 1.0)
            out.append(c + (Nn * (math.cos(a) * sx) + Bn * (math.sin(a) * sy)) * rr)
        return out

    rings = []
    pole_s = pole_e = None
    first, last = 0, samples - 1
    if R[0] < 1e-4:
        pole_s = P[0]
        first = 1
    if R[-1] < 1e-4:
        pole_e = P[-1]
        last = samples - 2
    if pole_s is None and cap0:
        for s in range(cap_steps, 0, -1):
            ph = s / (cap_steps + 1) * math.pi / 2
            rings.append(ring(P[0] - T[0] * R[0] * math.sin(ph) * 0.9, R[0] * math.cos(ph), *frames[0], 0.0))
        pole_s = P[0] - T[0] * R[0] * 0.9
    for i in range(first, last + 1):
        rings.append(ring(P[i], R[i], *frames[i], i / (samples - 1)))
    if pole_e is None and cap1:
        for s in range(1, cap_steps + 1):
            ph = s / (cap_steps + 1) * math.pi / 2
            rings.append(ring(P[-1] + T[-1] * R[-1] * math.sin(ph) * 0.9, R[-1] * math.cos(ph), *frames[-1], 1.0))
        pole_e = P[-1] + T[-1] * R[-1] * 0.9
    return _mesh_from_rings(name, rings, pole_s, pole_e)


def _sphere_mesh(name, fn, u=32, v=20):
    """UV sphere whose unit-sphere vertex d is mapped through fn(d)->Vector."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=1.0)
    for vert in bm.verts:
        d = vert.co.normalized()
        vert.co = fn(d)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def _superellipsoid(rx, ry, rz, e=2.6):
    def f(d):
        def s(c):
            return math.copysign(abs(c) ** (2.0 / e), c)
        # normalise towards a squarer shape
        return V((s(d.x) * rx, s(d.y) * ry, s(d.z) * rz))
    return f


def _rounded_box_mesh(name, size, bevel=0.02, seg=3):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for vert in bm.verts:
        vert.co = V((vert.co.x * size[0], vert.co.y * size[1], vert.co.z * size[2]))
    bmesh.ops.bevel(bm, geom=list(bm.verts) + list(bm.edges), offset=bevel, segments=seg,
                    profile=0.5, affect='EDGES')
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# --------------------------------------------------------------------------------------
# object helpers
# --------------------------------------------------------------------------------------

class Ctx:
    def __init__(self, prefix, coll, outline_scale=1.0):
        self.prefix = prefix
        self.coll = coll
        self.outline_scale = outline_scale
        self.objects = []
        self.mprefix = prefix  # material-name prefix (shared by all instances of one character)


def _obj(ctx, name, me, mats, loc=(0, 0, 0), rot=None, subsurf=2, smooth=True, parent=None,
         outline=None):
    full = f"{ctx.prefix}_{name}"
    me.name = full
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]):
        me.materials.append(m)
    ob = bpy.data.objects.new(full, me)
    ctx.coll.objects.link(ob)
    ob.location = loc
    if rot is not None:
        ob.rotation_mode = 'QUATERNION'
        ob.rotation_quaternion = rot
    if subsurf:
        subsurf = min(subsurf, getattr(ctx, "max_subsurf", 2))
    if subsurf:
        md = ob.modifiers.new("Subsurf", 'SUBSURF')
        md.levels = subsurf
        md.render_levels = subsurf
    if parent is not None:
        ob.parent = parent
    ctx.objects.append(ob)
    if outline:
        _add_outline(ctx, ob, outline)
    return ob


def _add_outline(ctx, ob, thickness):
    t = thickness * ctx.outline_scale
    ol = bpy.data.objects.new(ob.name + "_OL", ob.data)
    ctx.coll.objects.link(ol)
    for md in ob.modifiers:
        if md.type == 'SUBSURF':
            n = ol.modifiers.new(md.name, 'SUBSURF')
            n.levels = md.levels
            n.render_levels = md.render_levels
        elif md.type == 'SOLIDIFY':
            n = ol.modifiers.new(md.name, 'SOLIDIFY')
            n.thickness = md.thickness
            n.offset = md.offset
            n.use_rim = md.use_rim
            n.use_even_offset = md.use_even_offset
    s = ol.modifiers.new("OutlineHull", 'DISPLACE')
    s.direction = 'NORMAL'
    s.mid_level = 0.0
    s.strength = t
    olm = _outline_mat()
    for slot in ol.material_slots:
        slot.link = 'OBJECT'
        slot.material = olm
    if not ol.material_slots:
        ol.data.materials.append(olm)
    ol.parent = ob
    ol.visible_shadow = False
    ol.visible_diffuse = False
    ol.visible_glossy = False
    ol.visible_transmission = False
    ol.visible_volume_scatter = False
    ol.hide_select = True
    ctx.objects.append(ol)
    return ol


def _empty(ctx, name, loc=(0, 0, 0), parent=None, size=0.05, etype='PLAIN_AXES'):
    e = bpy.data.objects.new(f"{ctx.prefix}_{name}" if not name.isupper() else name, None)
    e.empty_display_type = etype
    e.empty_display_size = size
    ctx.coll.objects.link(e)
    e.location = loc
    if parent is not None:
        e.parent = parent
    ctx.objects.append(e)
    return e


def _get_collection(name):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    else:
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    return c


def _look_quat(fwd, up=(0, 0, 1)):
    """Quaternion that maps local +Y -> fwd, local +Z -> approx up."""
    f = V(fwd).normalized()
    u = V(up)
    x = f.cross(u)
    if x.length < 1e-6:
        x = f.orthogonal()
    x.normalize()
    z = x.cross(f).normalized()
    m = Matrix((x, f, z)).transposed()
    return m.to_quaternion()


def _two_bone(S, W, L1, L2, pole):
    S, W, pole = V(S), V(W), V(pole)
    d = (W - S).length
    d = min(d, (L1 + L2) * 0.999)
    a = (L1 * L1 - L2 * L2 + d * d) / (2 * d)
    h = math.sqrt(max(L1 * L1 - a * a, 0.0))
    u = (W - S).normalized()
    p = pole - u * pole.dot(u)
    p.normalize()
    return S + u * a + p * h


# --------------------------------------------------------------------------------------
# character parameters
# --------------------------------------------------------------------------------------

HERO_PARAMS = dict(
    prefix="HERO",
    collection="CHAR_HERO",
    head_h=0.21, head_w=0.168, head_d=0.158, egg=0.07,
    hair="messy", hair_color=(0.085, 0.034, 0.011), brows="arched",
    top_color=(0.72, 0.012, 0.016), top="hoodie",
    pants_color=(0.10, 0.22, 0.52), pants="jeans",
    shoe_color=(0.93, 0.93, 0.92),
    torso_w=0.145, torso_d=0.105, shoulder_z_off=-0.305,  # shoulders relative to head centre
    upper_arm=0.25, forearm=0.23, arm_r=0.036,
    glasses=False,
)

ROOMMATE_A_PARAMS = dict(
    prefix="ROOMA", collection="CHAR_ROOMMATE_A",
    head_h=0.205, head_w=0.175, head_d=0.162, egg=0.05,
    hair="buzz", hair_color=(0.17, 0.10, 0.06), brows="thick",
    top_color=(0.86, 0.62, 0.10), top="tshirt",
    pants_color=(0.45, 0.46, 0.47), pants="sweats",
    shoe_color=(0.20, 0.20, 0.22),
    torso_w=0.185, torso_d=0.13, shoulder_z_off=-0.285,
    upper_arm=0.21, forearm=0.20, arm_r=0.042,
    glasses=False, leg_len=0.70,
)

ROOMMATE_B_PARAMS = dict(
    prefix="ROOMB", collection="CHAR_ROOMMATE_B",
    head_h=0.215, head_w=0.16, head_d=0.152, egg=0.08,
    hair="shaggy", hair_color=(0.04, 0.035, 0.035), brows="flat",
    top_color=(0.05, 0.50, 0.50), top="flannel",
    pants_color=(0.72, 0.62, 0.42), pants="shorts",
    shoe_color=(0.92, 0.92, 0.9),
    torso_w=0.13, torso_d=0.095, shoulder_z_off=-0.30,
    upper_arm=0.30, forearm=0.27, arm_r=0.033,
    glasses=True, leg_len=0.98,
)


# --------------------------------------------------------------------------------------
# head
# --------------------------------------------------------------------------------------

def _head_fn(p):
    H, W, D, e = p["head_h"], p["head_w"], p["head_d"], p["egg"]

    def f(d):
        z = d.z
        # egg: broader crown, softly narrower jaw; slightly flattened face plane
        wz = W * (1 + e * z - 0.02 * max(-z, 0) ** 2)
        dz = D * (1 + 0.5 * e * z)
        y = d.y * dz
        if d.y < 0:
            y *= 0.97
        return V((d.x * wz, y, z * H))
    return f


def _surface_hit(bvh, direction, center=V((0, 0, 0))):
    d = V(direction).normalized()
    o = center + d * 1.0
    loc, nrm, idx, dist = bvh.ray_cast(o, -d, 2.0)
    return loc, nrm


def _front_hit(bvh, x, z):
    loc, nrm, idx, dist = bvh.ray_cast(V((x, -1.0, z)), V((0, 1, 0)), 2.0)
    return loc, nrm


def _polar_decal(name, center2d, boundary2d, plane_y=-0.4, rings=6):
    """Disc mesh (fan of rings) in the XZ plane; boundary2d list of (u, v)."""
    cu, cv = center2d
    rr = []
    for r in range(1, rings + 1):
        f = r / rings
        rr.append([V((cu + (bu - cu) * f, plane_y, cv + (bv - cv) * f)) for bu, bv in boundary2d])
    me = _mesh_from_rings(name, rr, pole_start=V((cu, plane_y, cv)))
    # make normals face -Y
    return me


def _shrinkwrap(ob, target, offset):
    s = ob.modifiers.new("Wrap", 'SHRINKWRAP')
    s.target = target
    s.wrap_method = 'PROJECT'
    s.use_project_y = True
    s.use_negative_direction = True
    s.use_positive_direction = True
    s.wrap_mode = 'OUTSIDE_SURFACE'
    s.offset = offset
    return s


def _build_head(ctx, p, expr):
    """Builds the head assembly around the local origin (= head centre).
    Returns root empty (unparented, at origin)."""
    root = _empty(ctx, "head_root", (0, 0, 0), size=0.25, etype='SPHERE')
    skin = _add_ao(_mat(f"{ctx.mprefix}_skin_white", (0.93, 0.92, 0.90), rough=0.55, spec=0.35, coat=0.12),
                   dist=0.05, strength=0.45)
    fn = _head_fn(p)
    head = _obj(ctx, "head", _sphere_mesh("head", fn, 48, 32), skin, parent=root, outline=0.0130)
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    bvh = BVHTree.FromObject(head, dg)

    H = p["head_h"]
    # ---- eyes -------------------------------------------------------------------------
    eye_mat = _mat("CHAR_eye_black", (0.004, 0.004, 0.005), rough=0.45, spec=0.15)
    hl_mat = _flat_mat("CHAR_eye_highlight", (1, 1, 1), 2.5)
    look = expr.get("look", (0.0, 0.0))  # dx, dz shift of pupils (m)
    eye_sep = expr.get("eye_sep", 0.056)
    eye_z = expr.get("eye_z", 0.035)
    er = expr.get("eye_size", (0.0155, 0.0215))
    eyes = expr.get("eyes", "dot")
    line_mat = _flat_mat("CHAR_line_black", (0.012, 0.01, 0.01), 1.0)
    for side in (-1, 1):
        tg = 'L' if side < 0 else 'R'
        x = side * eye_sep + look[0]
        if eyes == "closed":  # happy upside-down arcs  ^ ^
            pts = []
            for k in range(7):
                u = -0.019 + 0.038 * k / 6
                v = eye_z - 0.004 + 0.013 * (1 - (u / 0.019) ** 2)
                loc, nrm = _front_hit(bvh, side * eye_sep + u, v)
                pts.append(loc + nrm * 0.004)
            _, n0 = _front_hit(bvh, side * eye_sep, eye_z)
            me = _tube_mesh("eyearc", pts, lambda t: 0.0052 * (0.55 + 0.45 * math.sin(math.pi * t)), seg=10,
                            sec=(1.0, 0.55), up=n0, samples=18)
            _obj(ctx, f"eye_{tg}", me, line_mat, subsurf=1, parent=root)
            continue
        ez = eye_z + look[1]
        erz = er[1]
        if eyes == "half":  # deadpan / smug half-lidded
            erz = er[1] * 0.55
            ez -= er[1] * 0.30
        loc, nrm = _front_hit(bvh, x, ez)
        q = _look_quat(-nrm, (0, 0, 1))  # local +Y into the head
        me = _sphere_mesh("eye", lambda d, erz=erz: V((d.x * er[0], d.y * 0.010, d.z * erz)), 20, 12)
        _obj(ctx, f"eye_{tg}", me, eye_mat,
             loc=loc + nrm * 0.0035, rot=q, subsurf=1, parent=root)
        hme = _sphere_mesh("eyehl", lambda d: d * 0.0056 * (0.75 if eyes == "half" else 1.0), 12, 8)
        _obj(ctx, f"eye_hl_{tg}", hme, hl_mat,
             loc=loc + nrm * 0.0115 + V((-0.0055, 0, 0.0085 * erz / er[1])), subsurf=1, parent=root)
        if eyes == "half":  # straight upper lid line
            pts = []
            for k in range(5):
                u = -0.020 + 0.040 * k / 4
                l2, n2 = _front_hit(bvh, side * eye_sep + u, ez + erz * 0.95 + 0.0015 * side * (u / 0.02))
                pts.append(l2 + n2 * 0.0045)
            me = _tube_mesh("lid", pts, lambda t: 0.0040 * (0.6 + 0.4 * math.sin(math.pi * t)), seg=10,
                            sec=(1.0, 0.55), up=nrm, samples=12)
            _obj(ctx, f"lid_{tg}", me, line_mat, subsurf=1, parent=root)

    # ---- brows ------------------------------------------------------------------------
    brow_mat = _flat_mat("CHAR_line_black", (0.012, 0.01, 0.01), 1.0)
    bstyle = p.get("brows", "arched")
    lift = expr.get("brow_lift", 0.0)
    for side in (-1, 1):
        bx = side * eye_sep
        bz = eye_z + 0.040 + lift
        if bstyle == "thick":
            ctrl = [(bx - side * 0.030, bz - 0.002), (bx, bz + 0.004), (bx + side * 0.030, bz - 0.006)]
            rad, sec = 0.0075, (1.0, 0.55)
        elif bstyle == "flat":
            ctrl = [(bx - side * 0.024, bz + 0.0), (bx, bz + 0.003), (bx + side * 0.026, bz - 0.002)]
            rad, sec = 0.0048, (1.0, 0.5)
        else:
            ctrl = [(bx - side * 0.025, bz - 0.001), (bx + side * 0.002, bz + 0.0075),
                    (bx + side * 0.026, bz - 0.004)]
            rad, sec = 0.0068, (1.0, 0.6)
        ang = expr.get("brow_angle", 0.0)   # + = inner ends raised (sad / worried), - = frown
        asym = expr.get("brow_asym", 0.0) * (1 if side > 0 else 0)  # raise the +X brow (sceptical)
        if ang or asym:
            ctrl = [(u, v + asym + ang * (1.0 if i == 0 else (0.2 if i == 1 else -0.6)))
                    for i, (u, v) in enumerate(ctrl)]
        pts = []
        for (u, v) in ctrl:
            loc, nrm = _front_hit(bvh, u, v)
            pts.append(loc + nrm * 0.0045)
        _, n0 = _front_hit(bvh, bx, bz)
        me = _tube_mesh("brow", pts, lambda t: rad * (0.55 + 0.45 * math.sin(math.pi * (0.15 + 0.7 * t))),
                        seg=10, sec=sec, up=n0, samples=14)
        _obj(ctx, f"brow_{'L' if side < 0 else 'R'}", me, brow_mat, subsurf=1, parent=root)

    # ---- mouth (decal layers, shrink-wrapped to the head surface) -----------------------
    mouth = expr.get("mouth", "grin")
    mc_z = expr.get("mouth_z", -0.072)
    mc_x = expr.get("mouth_x", 0.004)
    dark = _flat_mat("CHAR_mouth_dark", (0.16, 0.025, 0.03), 1.0)
    tongue_m = _mat("CHAR_tongue_pink", (0.95, 0.38, 0.42), rough=0.45, spec=0.4)
    teeth_m = _mat("CHAR_teeth_white", (0.97, 0.97, 0.95), rough=0.4)
    line_m = _flat_mat("CHAR_line_black", (0.012, 0.01, 0.01), 1.0)
    if mouth == "grin":
        w = expr.get("mouth_w", 0.060)
        h = expr.get("mouth_h", 0.062)
        curve = 0.016

        def top(u):
            return mc_z + curve * (u / w) ** 2

        def bot(u):
            q = max(1 - (u / w) ** 2, 0)
            return mc_z + curve * (u / w) ** 2 - h * q ** 0.62

        N = 56
        bnd = []
        for k in range(N):
            a = k / N
            if a < 0.5:  # top edge left->right
                u = -w + 2 * w * (a / 0.5)
                bnd.append((u, top(u)))
            else:  # bottom edge right->left
                u = w - 2 * w * ((a - 0.5) / 0.5)
                bnd.append((u, bot(u)))
        cen = (0.0, mc_z - h * 0.45)
        # black lip line: scaled-out copy
        grow = 1.0 + 0.0065 / w
        bnd_o = [(cen[0] + (u - cen[0]) * grow, cen[1] + (v - cen[1]) * (1 + 0.0065 / h * 1.4)) for u, v in bnd]
        for nm, b, mat, off in (("mouth_line", bnd_o, line_m, 0.0012), ("mouth", bnd, dark, 0.0022)):
            me = _polar_decal(nm, (cen[0] + mc_x, cen[1]), [(u + mc_x, v) for u, v in b], rings=8)
            o = _obj(ctx, nm, me, mat, subsurf=0, parent=root)
            _shrinkwrap(o, head, off)
        # tongue: ellipse hugging the bottom of the mouth
        tb = []
        for k in range(40):
            a = 2 * math.pi * k / 40
            u = math.cos(a) * w * 0.52
            v = mc_z - h * 0.80 + math.sin(a) * h * 0.36
            v = max(v, bot(u) + 0.0035)
            v = min(v, mc_z - h * 0.40)
            tb.append((u + mc_x, v))
        me = _polar_decal("tongue", (mc_x, mc_z - h * 0.68), tb, rings=6)
        o = _obj(ctx, "tongue", me, tongue_m, subsurf=0, parent=root)
        _shrinkwrap(o, head, 0.0030)
        # upper teeth strip
        tw = w * 0.80
        trs = []
        for r in range(5):
            f = r / 4
            row = []
            for k in range(30):
                u = -tw + 2 * tw * k / 29
                row.append(V((u + mc_x, -0.4, top(u) - 0.0015 - f * 0.0125 * (1 - 0.6 * (u / tw) ** 4))))
            trs.append(row)
        me = _mesh_from_rings("teeth", trs, closed=False)
        o = _obj(ctx, "teeth", me, teeth_m, subsurf=0, parent=root)
        _shrinkwrap(o, head, 0.0032)
    elif mouth in ("smug", "flat", "wavy", "frown", "smile"):
        w = expr.get("mouth_w", {"smug": 0.036, "flat": 0.026, "wavy": 0.030, "frown": 0.030, "smile": 0.036}[mouth])
        def vf(t):  # t in -1..1 across the mouth
            if mouth == "smug":
                return 0.011 * t + 0.008 * t * t - (0.004 if t < 0 else 0.0) * t * t
            if mouth == "flat":
                return 0.0
            if mouth == "wavy":
                return 0.0045 * math.sin(math.pi * 1.5 * t) - 0.002 * t
            if mouth == "frown":
                return -0.016 * t * t + 0.004
            return 0.015 * t * t
        pts = []
        for k in range(9):
            t = -1 + 2 * k / 8
            loc, nrm = _front_hit(bvh, t * w + mc_x, mc_z + vf(t))
            pts.append(loc + nrm * 0.003)
        me = _tube_mesh("mouth", pts, lambda t: 0.0050 * (0.55 + 0.45 * math.sin(math.pi * t)), seg=10,
                        sec=(1, 0.5), up=V((0, -1, 0)), samples=24)
        _obj(ctx, "mouth", me, line_m, subsurf=1, parent=root)
        if mouth == "smug":  # dimple tick at the raised corner
            l0, n0 = _front_hit(bvh, w * 1.05 + mc_x, mc_z + vf(1) + 0.004)
            l1, n1 = _front_hit(bvh, w * 1.22 + mc_x, mc_z + vf(1) - 0.006)
            me = _tube_mesh("dimple", [l0 + n0 * 0.003, l1 + n1 * 0.003], [0.0034, 0.0016], seg=8, samples=6)
            _obj(ctx, "mouth_dimple", me, line_m, subsurf=1, parent=root)
    else:  # neutral / smirk: a black line
        w = expr.get("mouth_w", 0.03)
        tilt = 0.008 if mouth == "smirk" else 0.0
        pts = []
        for k in range(5):
            u = -w + 2 * w * k / 4
            v = mc_z + tilt * (u / w) + (0.004 if mouth == "smirk" and u > 0 else 0) * (u / w) ** 2
            loc, nrm = _front_hit(bvh, u + mc_x, v)
            pts.append(loc + nrm * 0.003)
        me = _tube_mesh("mouth", pts, lambda t: 0.0042 * (0.6 + 0.4 * math.sin(math.pi * t)), seg=10,
                        sec=(1, 0.5), up=V((0, -1, 0)), samples=16)
        _obj(ctx, "mouth", me, line_m, subsurf=1, parent=root)

    # ---- blush --------------------------------------------------------------------------
    if expr.get("blush", 0.0) > 0:
        bl = _mat("CHAR_blush", (1.0, 0.62, 0.62), rough=0.6)
        for side in (-1, 1):
            cx, cz = side * 0.092 + mc_x, -0.038
            b = [(cx + math.cos(2 * math.pi * k / 24) * 0.019, cz + math.sin(2 * math.pi * k / 24) * 0.011)
                 for k in range(24)]
            me = _polar_decal("blush", (cx, cz), b, rings=4)
            o = _obj(ctx, f"blush_{'L' if side < 0 else 'R'}", me, bl, subsurf=0, parent=root)
            _shrinkwrap(o, head, 0.0012)

    # ---- hair -----------------------------------------------------------------------------
    _build_hair(ctx, p, head, bvh, root)
    if p.get("glasses"):
        _build_glasses(ctx, p, bvh, root, eye_sep, eye_z)
    if p.get("hat"):
        _build_hat(ctx, p, head, bvh, root)
    return root, head


def _hair_cap_mesh(p, scale, hairline, puff=0.0):
    fn = _head_fn(p)

    def f(d):
        return fn(d) * (scale + puff * max(d.z, 0) ** 2)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=1.0)
    for vert in bm.verts:
        d = vert.co.normalized()
        vert.co = f(d)
    kill = []
    for vert in bm.verts:
        d = vert.co.normalized()
        az = math.atan2(d.x, -d.y)  # 0 = facing camera
        if d.z < hairline(az):
            kill.append(vert)
    bmesh.ops.delete(bm, geom=kill, context='VERTS')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("haircap")
    bm.to_mesh(me)
    bm.free()
    return me


def _build_hair(ctx, p, head, bvh, root):
    style = p.get("hair", "messy")
    if p.get("hat") in ("cap", "beanie"):
        style = "buzz"  # anything bulkier pokes through a close-fitting hat
    col = p["hair_color"]
    hm = _add_ao(_mat(f"{ctx.mprefix}_hair", col, rough=0.38, spec=0.45, coat=0.0, bump=0.2, bump_scale=80),
                 dist=0.03, strength=0.6)
    H = p["head_h"]
    rnd = random.Random(7 if style == "messy" else 11)

    def sp(az_deg, z):
        """unit direction from azimuth (0 = toward camera, + = screen right) and z (-1..1)."""
        a = math.radians(az_deg)
        r = math.sqrt(max(1 - z * z, 0))
        return V((math.sin(a) * r, -math.cos(a) * r, z))

    def surf(az, z, lift=0.0):
        loc, nrm = _surface_hit(bvh, sp(az, z))
        return loc + nrm * lift, nrm

    if style == "buzz":
        def hl(az):
            a = abs(az)
            return 0.56 - 0.75 * min(a / math.pi, 1) ** 1.1
        hm = _mat(f"{ctx.mprefix}_hair", col, rough=0.75, spec=0.3, bump=0.6, bump_scale=900)
        cap = _obj(ctx, "hair_cap", _hair_cap_mesh(p, 1.008, hl), hm, outline=0.004)
        s = cap.modifiers.new("Thick", 'SOLIDIFY')
        s.thickness = 0.004
        s.offset = 1.0
        cap.parent = root
        # outline copy needs the same solidify first
        ol = bpy.data.objects.get(cap.name + "_OL")
        t = ol.modifiers.new("Thick", 'SOLIDIFY')
        t.thickness = 0.004
        t.offset = 1.0
        ol.modifiers.move(len(ol.modifiers) - 1, 1)
        # stubble texture via strong bump
        return

    # cap (under the clumps)
    if style == "messy":
        def hl(az):
            a = abs(az)
            return 0.62 - 0.72 * (a / math.pi) ** 0.9
    elif style == "short":
        def hl(az):
            a = abs(az)
            return 0.60 - 0.85 * (a / math.pi) ** 1.0
    elif style == "bun":
        def hl(az):
            a = abs(az)
            return 0.55 - 0.75 * (a / math.pi) ** 0.9
    else:  # shaggy / bob
        def hl(az):
            a = abs(az)
            return 0.42 - 0.85 * (a / math.pi) ** 0.8
    cap = _obj(ctx, "hair_cap", _hair_cap_mesh(p, 1.02, hl, puff=0.05 if style == "messy" else 0.03), hm,
               outline=0.0 if style in ("messy", "shaggy", "short") else 0.006)
    s = cap.modifiers.new("Thick", 'SOLIDIFY')
    s.thickness = 0.012
    s.offset = 1.0
    cap.parent = root

    clumps = []  # list of (pts, radius_fn, up)

    def clump(az, z0, z1, daz=0.0, lift0=0.008, lift1=0.02, r0=0.026, flat=0.5, bend=0.0,
              tipout=0.0, n=5):
        pts = []
        for k in range(n):
            t = k / (n - 1)
            z = z0 + (z1 - z0) * t
            a = az + daz * t
            loc, nrm = surf(a, z, lift0 + (lift1 - lift0) * t + bend * math.sin(math.pi * t))
            pts.append(loc)
        # tip flick outward
        if tipout:
            _, nrm_t = surf(az + daz, z1)
            pts[-1] = pts[-1] + nrm_t * tipout
        _, n0 = surf(az, z0)

        def rf(t, r0=r0):
            return r0 * (1 - t) ** 0.85 * (0.75 + 0.25 * math.sin(math.pi * min(t * 1.6, 1)))
        clumps.append((pts, rf, n0, flat))

    if style == "messy":
        # crown: big chunky clumps radiating from the crown, flicking out at the tips
        for i in range(11):
            az = -180 + i * 33 + rnd.uniform(-6, 6)
            zt = 0.58 + rnd.uniform(-0.06, 0.04)
            if abs(az) < 60:
                zt = 0.66
            clump(az, 0.995, zt, daz=rnd.uniform(-14, 14), lift0=0.03, lift1=0.03,
                  r0=0.050, flat=0.55, bend=0.025, tipout=0.035)
        # upward / sideways tufts sticking out of the top (messy silhouette)
        for az, h, lean in ((-55, 0.075, -0.5), (-18, 0.085, -0.15), (20, 0.09, 0.2), (58, 0.07, 0.55),
                            (110, 0.06, 0.6), (-115, 0.06, -0.6), (170, 0.055, 0.0)):
            base, nrm = surf(az, 0.90, 0.018)
            tipd = (nrm * 0.8 + V((lean, rnd.uniform(-0.05, 0.15), 0.9))).normalized()
            mid = base + tipd * h * 0.5 + V((0, 0, 0.012))
            tip = base + tipd * h + V((math.copysign(0.018, lean if lean else 1), 0.0, -0.004))
            clumps.append(([base, mid, tip], lambda t: 0.036 * (1 - t) ** 0.8, nrm, 0.6))
        # fringe: zig-zag chunks falling over the forehead
        for i, az in enumerate(range(-72, 73, 16)):
            zt = 0.56 + (0.07 if i % 2 else 0.0) + rnd.uniform(-0.015, 0.015)
            clump(az + rnd.uniform(-3, 3), 0.86, zt, daz=rnd.uniform(-6, 6) + az * 0.12,
                  lift0=0.022, lift1=0.012, r0=0.042, flat=0.55, bend=0.012, tipout=0.012)
        # sides and back, flicking outward at the ends
        for az in (-160, -138, -116, -95, 95, 116, 138, 160, 180):
            zt = 0.10 + rnd.uniform(-0.04, 0.05)
            if abs(az) < 100:
                zt = 0.32
            clump(az, 0.80, zt, daz=math.copysign(rnd.uniform(4, 10), az), lift0=0.02, lift1=0.012,
                  r0=0.044, flat=0.55, bend=0.016, tipout=0.024)
    elif style == "short":  # neat short cut, side-swept (reporter)
        for i in range(10):
            az = -165 + i * 36
            clump(az, 0.98, 0.50 if abs(az) > 90 else 0.60, daz=18, lift0=0.010, lift1=0.006, r0=0.030,
                  flat=0.45, bend=0.010, tipout=0.004)
        for az in range(-70, 71, 20):
            clump(az, 0.94, 0.70 + 0.03 * (az / 70), daz=28, lift0=0.016, lift1=0.010, r0=0.034, flat=0.45,
                  bend=0.012, tipout=0.0)
    elif style == "bob":  # chin-length bob with a fringe
        for i in range(12):
            az = -165 + i * 30
            clump(az, 0.98, 0.70, daz=rnd.uniform(-8, 8), lift0=0.012, lift1=0.03, r0=0.038, bend=0.02,
                  tipout=0.01)
        for i, az in enumerate(range(-64, 65, 16)):
            clump(az, 0.90, 0.46 + (0.03 if i % 2 else 0.0), daz=az * 0.1, lift0=0.012, lift1=0.012, r0=0.030,
                  bend=0.018, tipout=0.006)
        for az in (-175, -150, -128, -108, -90, 90, 108, 128, 150, 175):
            zt = -0.62 + rnd.uniform(-0.03, 0.03)
            clump(az, 0.80, zt, daz=math.copysign(4, az), lift0=0.014, lift1=0.026, r0=0.044, bend=0.035,
                  tipout=0.006, n=6)
    elif style == "bun":  # hair pulled back into a bun
        for i in range(14):
            az = -170 + i * 26
            clump(az, 0.55 if abs(az) < 100 else 0.20, 0.97, daz=0.0, lift0=0.006, lift1=0.012, r0=0.030,
                  flat=0.45, bend=0.006)
        loc, nrm = surf(180, 0.62, 0.05)
        me = _sphere_mesh("bun", lambda d: V((d.x * 0.062, d.y * 0.055, d.z * 0.058)), 24, 16)
        _obj(ctx, "hair_bun", me, hm, loc=loc, parent=root, outline=0.0070)
        for az in (-80, 80):  # loose strands by the ears
            clump(az, 0.45, -0.15, daz=math.copysign(-6, az), lift0=0.006, lift1=0.010, r0=0.012, bend=0.01)
    else:  # shaggy: long black clumps covering ears, fringe over brows
        for i in range(12):
            az = -165 + i * 30
            clump(az, 0.98, 0.70, daz=rnd.uniform(-10, 10), lift0=0.012, lift1=0.03, r0=0.038,
                  bend=0.02, tipout=0.01)
        for i, az in enumerate(range(-72, 73, 16)):
            zt = 0.40 + (0.05 if i % 2 else -0.02)
            clump(az, 0.88, zt, daz=az * 0.15, lift0=0.012, lift1=0.012, r0=0.030, bend=0.02, tipout=0.008)
        for az in (-160, -140, -120, -102, -88, 88, 102, 120, 140, 160, 180):
            zt = -0.05 + rnd.uniform(-0.05, 0.05)
            if abs(az) < 95:
                zt = 0.12
            clump(az, 0.82, zt, daz=math.copysign(6, az), lift0=0.012, lift1=0.016, r0=0.038, bend=0.02,
                  tipout=0.03)

    bm_all = bmesh.new()
    for i, (pts, rf, up, flat) in enumerate(clumps):
        me = _tube_mesh(f"cl{i}", pts, rf, seg=12, sec=(flat, 1.0), up=up, samples=16)
        bm_all.from_mesh(me)
        bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new("hair_clumps")
    bm_all.to_mesh(me)
    bm_all.free()
    _obj(ctx, "hair_clumps", me, hm, parent=root, outline=0.0080)


def _build_glasses(ctx, p, bvh, root, eye_sep, eye_z):
    fm = _mat("CHAR_glasses_frame", (0.02, 0.02, 0.025), rough=0.3, coat=0.5)
    for side in (-1, 1):
        cx = side * eye_sep
        loc, nrm = _front_hit(bvh, cx, eye_z)
        c = loc + V((0, -0.016, 0))
        pts = [c + V((math.cos(a) * 0.033, 0, math.sin(a) * 0.031)) for a in
               [2 * math.pi * k / 16 for k in range(17)]]
        me = _tube_mesh("rim", pts, 0.0032, seg=8, samples=40, cap0=False, cap1=False)
        _obj(ctx, f"glasses_rim_{side}", me, fm, subsurf=1, parent=root)
    l, _ = _front_hit(bvh, 0, eye_z)
    me = _tube_mesh("bridge", [V((-eye_sep + 0.033, l.y - 0.016, eye_z)), V((0, l.y - 0.02, eye_z + 0.006)),
                               V((eye_sep - 0.033, l.y - 0.016, eye_z))], 0.003, seg=8)
    _obj(ctx, "glasses_bridge", me, fm, subsurf=1, parent=root)


# --------------------------------------------------------------------------------------
# body
# --------------------------------------------------------------------------------------

def _torso(ctx, p, hip_c, shoulder_c, lean, mat, rib_mat):
    """Hoodie / shirt torso as a lofted superellipse with modelled fabric folds."""
    W, D = p["torso_w"], p["torso_d"]
    hz, sz = hip_c.z, shoulder_c.z
    L = sz - hz
    prof = [  # (t along torso, width, depth)
        (0.00, 1.00, 1.15), (0.08, 1.04, 1.12), (0.30, 1.00, 1.03), (0.55, 1.00, 1.0),
        (0.75, 1.06, 1.0), (0.88, 1.08, 0.97), (0.96, 1.00, 0.92), (1.02, 0.78, 0.78),
        (1.07, 0.48, 0.60), (1.10, 0.34, 0.50)]
    seg = 64
    rings = []
    rnd = random.Random(3)
    phases = [rnd.uniform(0, 6.28) for _ in range(4)]
    ridges = p.get("folds", [
        # (a0, t0, a1, t1, amplitude, width)  a: 0 = +X side, -pi/2 = front (camera)
        (-0.25, 0.97, -1.35, 0.55, 0.065, 0.11),   # pull fold toward the raised right arm
        (-0.55, 0.92, -1.75, 0.50, 0.050, 0.10),
        (-0.15, 0.80, -0.90, 0.42, 0.040, 0.09),
        (-2.75, 0.90, -2.45, 0.45, 0.050, 0.10),   # drape under the left arm
        (-2.30, 0.70, -2.00, 0.35, 0.035, 0.09),
        (0.40, 0.95, 1.10, 0.55, 0.040, 0.10),     # back folds
        (2.60, 0.92, 2.10, 0.50, 0.035, 0.10),
    ])

    def seg_dist(a, t, r):
        a0, t0, a1, t1 = r[:4]
        # wrap angle near the segment
        am = (a0 + a1) / 2
        a = am + (a - am + math.pi) % (2 * math.pi) - math.pi
        P = V((a, t * 3.0))
        A = V((a0, t0 * 3.0))
        B = V((a1, t1 * 3.0))
        AB = B - A
        k = max(0.0, min(1.0, (P - A).dot(AB) / AB.length_squared))
        return (P - (A + AB * k)).length, k

    def interp(tt):
        for (t0, w0, d0), (t1, w1, d1) in zip(prof[:-1], prof[1:]):
            if t0 <= tt <= t1:
                f = (tt - t0) / (t1 - t0)
                f = f * f * (3 - 2 * f)
                return w0 + (w1 - w0) * f, d0 + (d1 - d0) * f
        return prof[-1][1], prof[-1][2]
    tts = [i * 0.02 for i in range(int(1.10 / 0.02) + 1)]
    for tt in tts:
        wf, df = interp(tt)
        if True:
            z = hz + L * tt
            cy = hip_c.y + (shoulder_c.y - hip_c.y) * tt
            cx = hip_c.x + (shoulder_c.x - hip_c.x) * tt
            ring = []
            for j in range(seg):
                a = 2 * math.pi * j / seg
                c, s = math.cos(a), math.sin(a)
                e = 2.5
                xx = math.copysign(abs(c) ** (2 / e), c) * W * wf
                yy = math.copysign(abs(s) ** (2 / e), s) * D * df
                fold = 0.0
                if tt < 0.5:  # waist bunching above the hem
                    k = (0.5 - tt) / 0.5
                    fold += 0.03 * k * math.sin(7 * a + phases[0] + tt * 9)
                fold += 0.008 * math.sin(11 * a + phases[1] + tt * 5)
                if tt < 1.0:
                    for r in ridges:
                        d, k = seg_dist(a, tt, r)
                        taper = math.sin(math.pi * (0.15 + 0.85 * k))
                        x = d / r[5]
                        fold += r[4] * taper * (math.exp(-x * x) - 0.45 * math.exp(-(x - 1.6) ** 2 * 1.5))
                ring.append(V((cx + xx * (1 + fold), cy + yy * (1 + fold), z)))
            rings.append(ring)
    me = _mesh_from_rings("torso", rings, pole_start=V((hip_c.x, hip_c.y, hz - 0.035)),
                          pole_end=V((shoulder_c.x, shoulder_c.y, hz + L * 1.11)))
    return me


def _arm(ctx, p, side, S, W, pole, hand, mats, outline, grip=None, elbow=None):
    sleeve_m, cuff_m, skin_m = mats
    L1, L2 = p["upper_arm"], p["forearm"]
    E = V(elbow) if elbow is not None else _two_bone(S, W, L1, L2, pole)
    r = p["arm_r"]
    tag = 'R' if side > 0 else 'L'
    pts = [S, S.lerp(E, 0.45), S.lerp(E, 0.78), E.lerp(W, 0.22), E.lerp(W, 0.55), W]

    def rfun(t):
        base = r * (1.08 - 0.12 * t)
        # bunching creases around the elbow and near the cuff
        bump = 0.0
        if 0.35 < t < 0.65:
            bump += 0.06 * math.sin((t - 0.35) / 0.3 * math.pi * 3) ** 2
        if t > 0.80:
            bump += 0.04 * math.sin((t - 0.8) / 0.2 * math.pi * 2) ** 2
        return base * (1 + bump)

    def rmod(t, a):
        return 1 + 0.06 * math.sin(3 * a + t * 20) * math.sin(math.pi * t)
    short = p.get("top") == "tshirt" or p.get("sleeve") == "short"
    if short:
        # short sleeve to just above the elbow, bare white arm below
        Sm = S.lerp(E, 0.60)
        S0 = S + (S - E).normalized() * 0.012 + V((-0.018 * side, 0, 0))
        me = _tube_mesh("sleeve", [S0, S.lerp(Sm, 0.5), Sm], lambda t: r * (1.30 - 0.06 * t),
                        seg=18, ring_mod=rmod, cap1=False)
        _obj(ctx, f"sleeve_{tag}", me, sleeve_m, outline=outline)
        dd = (Sm - S).normalized()
        me = _tube_mesh("sleeve_hem", [Sm - dd * 0.016, Sm + dd * 0.002], r * 1.30, seg=20, cap_steps=2)
        _obj(ctx, f"sleeve_hem_{tag}", me, cuff_m, outline=outline * 0.7)
        me = _tube_mesh("arm", [S.lerp(E, 0.5), E, E.lerp(W, 0.5), W], r * 0.62, seg=12)
        _obj(ctx, f"arm_{tag}", me, skin_m, outline=outline)
    else:
        me = _tube_mesh("sleeve", pts, rfun, seg=18, ring_mod=rmod)
        _obj(ctx, f"sleeve_{tag}", me, sleeve_m, outline=outline)
        d = (W - E).normalized()
        me = _tube_mesh("cuff", [W - d * 0.040, W + d * 0.004], r * 1.04, seg=44,
                        ring_mod=lambda t, a: 1 + 0.028 * math.cos(22 * a))
        _obj(ctx, f"cuff_{tag}", me, cuff_m, outline=outline)
    fd = (W - E).normalized()
    if isinstance(hand, dict):
        ctx.last_grip = _hand_g(ctx, tag, W, fd, side, hand, skin_m, outline)
        return E
    if hand == "fist":
        _fist(ctx, tag, W, fd, skin_m, outline, grip)
    elif hand == "flat":
        _flat_hand(ctx, tag, W, fd, side, skin_m, outline)
    else:
        _relaxed_hand(ctx, tag, W, fd, side, skin_m, outline)
    return E


def _fist(ctx, tag, W, fd, skin_m, outline, grip):
    """Cartoon fist pinching a small object at `grip` between thumb and index."""
    up = fd
    fwd = V((0, -1, 0))
    fwd = (fwd - up * fwd.dot(up)).normalized()
    side = up.cross(fwd).normalized()  # ~ +X
    F = grip - up * 0.036 if grip is not None else W + up * 0.05
    q = Matrix((side, fwd, up)).transposed().to_quaternion()
    me = _sphere_mesh("fist", _superellipsoid(0.040, 0.036, 0.043, 2.4), 24, 16)
    _obj(ctx, f"fist_{tag}", me, skin_m, loc=F, rot=q, outline=outline)
    # curled fingers: three rolls across the front of the fist
    for i, dz in enumerate((0.018, -0.004, -0.025)):
        c = F + fwd * 0.026 + up * dz
        half = 0.030 - 0.003 * i
        pts = [c - side * half + fwd * -0.006, c + fwd * 0.004, c + side * half + fwd * -0.008]
        me = _tube_mesh("finger", pts, 0.0125 - 0.001 * i, seg=12, samples=10)
        _obj(ctx, f"fist_finger{i}_{tag}", me, skin_m, outline=outline * 0.7)
    # thumb along the top, tip meeting the index at the grip point
    t0 = F - side * 0.030 + up * 0.020 + fwd * -0.004
    t1 = F - side * 0.012 + up * 0.036 + fwd * 0.010
    t2 = grip + fwd * 0.012 + side * 0.004 if grip is not None else F + up * 0.04 + fwd * 0.02
    me = _tube_mesh("thumb", [t0, t1, t2], [0.0145, 0.0135, 0.0115], seg=12, samples=10)
    _obj(ctx, f"fist_thumb_{tag}", me, skin_m, outline=outline * 0.7)


def _flat_hand(ctx, tag, W, fd, side, skin_m, outline):
    """Mitten lying palm-down (on the desk)."""
    f = V((fd.x, fd.y, 0)).normalized()
    up = V((0, 0, 1))
    q = _look_quat(f, up)
    C = W + f * 0.048 + V((0, 0, -0.006))
    me = _sphere_mesh("mitten", _superellipsoid(0.036, 0.052, 0.017, 2.3), 24, 16)
    _obj(ctx, f"hand_{tag}", me, skin_m, loc=C, rot=q, outline=outline)
    inward = f.cross(up) * (-side)  # toward body centre
    if inward.dot(V((-side, 0, 0))) < 0:
        inward = -inward
    t0 = C + inward * 0.026 - f * 0.012
    t1 = C + inward * 0.042 + f * 0.010
    t2 = C + inward * 0.040 + f * 0.034
    me = _tube_mesh("thumb", [t0, t1, t2], [0.014, 0.012, 0.010], seg=12, samples=10)
    _obj(ctx, f"hand_thumb_{tag}", me, skin_m, outline=outline * 0.7)
    # finger split lines (subtle creases)
    for i, o in enumerate((-0.012, 0.0, 0.012)):
        a = C + f * 0.030 + inward.cross(up) * 0 + (inward * o) + V((0, 0, 0.0155))
        b = C + f * 0.050 + inward * o * 1.15 + V((0, 0, 0.010))
        me = _tube_mesh("crease", [a, b], [0.0015, 0.0005], seg=6, samples=4)
        _obj(ctx, f"hand_crease{i}_{tag}", me, _flat_mat("CHAR_line_black", (0.012, 0.01, 0.01)), subsurf=0)


def _relaxed_hand(ctx, tag, W, fd, side, skin_m, outline):
    C = W + fd * 0.05
    q = _look_quat(fd, V((side, 0, 0)))
    me = _sphere_mesh("mitten", _superellipsoid(0.032, 0.05, 0.02, 2.3), 24, 16)
    _obj(ctx, f"hand_{tag}", me, skin_m, loc=C, rot=q, outline=outline)
    t0 = C + V((0, -0.02, 0)) - fd * 0.01
    t1 = C + V((0, -0.035, 0)) + fd * 0.01
    me = _tube_mesh("thumb", [t0, t1], [0.013, 0.011], seg=12, samples=6)
    _obj(ctx, f"hand_thumb_{tag}", me, skin_m, outline=outline * 0.7)


def _hood(ctx, p, N, mat, inner_mat, string_mat, aglet_mat, outline):
    """Hood bunched around the back of the neck + drawstrings with metal aglets."""
    W = p["torso_w"]
    pts = [N + V((-0.042, -0.072, -0.02)), N + V((-0.085, -0.035, -0.005)), N + V((-0.098, 0.03, 0.012)),
           N + V((-0.06, 0.085, 0.03)), N + V((0.0, 0.10, 0.04)), N + V((0.06, 0.085, 0.03)),
           N + V((0.098, 0.03, 0.012)), N + V((0.085, -0.035, -0.005)), N + V((0.042, -0.072, -0.02))]
    me = _tube_mesh("hood_roll", pts, [0.018, 0.026, 0.036, 0.046, 0.05, 0.046, 0.036, 0.026, 0.018], seg=20,
                    sec=(1.0, 0.8), up=V((0, 0, 1)),
                    ring_mod=lambda t, a: 1 + 0.08 * math.sin(5 * a + 13 * t) * math.sin(math.pi * t))
    _obj(ctx, "hood_roll", me, mat, outline=outline)
    # draped hood mass on the upper back
    me = _sphere_mesh("hood_back", _superellipsoid(0.115, 0.05, 0.10, 2.2), 28, 18)
    _obj(ctx, "hood_back", me, mat, loc=N + V((0, 0.115, -0.075)),
         rot=Quaternion(V((1, 0, 0)), math.radians(-12)), outline=outline)
    # neck opening shadow (inner lining peeking out at the front)
    me = _tube_mesh("collar_in", [N + V((-0.05, -0.05, -0.012)), N + V((0, -0.062, -0.032)),
                                  N + V((0.05, -0.05, -0.012))], 0.012, seg=12)
    _obj(ctx, "collar_inner", me, inner_mat, outline=outline * 0.6)
    # drawstrings
    for s in (-1, 1):
        a = N + V((0.028 * s, -0.078, -0.03))
        b = a + V((0.006 * s, -0.012, -0.07))
        c = a + V((0.004 * s + 0.002, -0.016, -0.135))
        me = _tube_mesh("string", [a, b, c], 0.0052, seg=10, sec=(1.0, 0.7))
        _obj(ctx, f"drawstring_{'R' if s > 0 else 'L'}", me, string_mat, subsurf=1, outline=0.0022)
        d = (c - b).normalized()
        me = _tube_mesh("aglet", [c, c + d * 0.026], [0.0068, 0.0060], seg=12, cap_steps=2)
        _obj(ctx, f"aglet_{'R' if s > 0 else 'L'}", me, aglet_mat, subsurf=1, outline=0.0022)
        # eyelet
        ring = [a + V((math.cos(t) * 0.0085, -0.004, math.sin(t) * 0.0085)) for t in
                [2 * math.pi * k / 12 for k in range(13)]]
        me = _tube_mesh("eyelet", ring, 0.0022, seg=8, samples=26, cap0=False, cap1=False)
        _obj(ctx, f"eyelet_{'R' if s > 0 else 'L'}", me, aglet_mat, subsurf=1)


def _legs(ctx, p, hip_c, seated, mats, outline):
    pants_m, shoe_m, sole_m, lace_m, accent_m, skin_m = mats
    rr = 0.052 if p.get("pants") != "shorts" else 0.05
    shorts = p.get("pants") == "shorts"
    # pelvis
    me = _sphere_mesh("pelvis", _superellipsoid(p["torso_w"] * 1.0, p["torso_d"] * 1.15, 0.075, 2.3), 28, 16)
    _obj(ctx, "pelvis", me, pants_m, loc=hip_c + V((0, 0.01, 0.0)), outline=outline)
    for s in (-1, 1):
        tag = 'R' if s > 0 else 'L'
        Hp = hip_c + V((0.075 * s, 0.0, -0.01))
        if seated:
            K = Hp + V((0.018 * s, -0.40, 0.03))
            A = V((K.x + 0.006 * s, K.y - 0.03, 0.085))
            fwd = V((0.08 * s, -1, 0)).normalized()
        else:
            ll = p.get("leg_len", 0.8)
            K = Hp + V((0.008 * s, -0.01, -ll * 0.5))
            A = V((Hp.x + 0.016 * s, Hp.y, 0.085))
            fwd = V((0.12 * s, -1, 0)).normalized()

        def leg_r(t):
            return rr * (1.12 - 0.22 * t) * (1 + 0.06 * math.sin(t * 25))
        if shorts:
            Mid = Hp.lerp(K, 0.85)
            me = _tube_mesh("shorts", [Hp, Hp.lerp(Mid, 0.5), Mid], lambda t: rr * 1.35, seg=18)
            _obj(ctx, f"shorts_{tag}", me, pants_m, outline=outline)
            me = _tube_mesh("leg", [Hp.lerp(K, 0.6), K, K.lerp(A, 0.5), A], rr * 0.5, seg=12)
            _obj(ctx, f"leg_{tag}", me, skin_m, outline=outline)
        else:
            me = _tube_mesh("leg", [Hp, Hp.lerp(K, 0.5), K, K.lerp(A, 0.5), A + V((0, 0, -0.01))], leg_r, seg=18,
                            ring_mod=lambda t, a: 1 + 0.04 * math.sin(4 * a + 30 * t))
            _obj(ctx, f"pantleg_{tag}", me, pants_m, outline=outline)
        _sneaker(ctx, tag, V((A.x, A.y, 0.0)), fwd, (shoe_m, sole_m, lace_m, accent_m), outline)


def _sneaker(ctx, tag, base, fwd, mats, outline):
    shoe_m, sole_m, lace_m, accent_m = mats
    side = fwd.cross(V((0, 0, 1))).normalized()
    q = _look_quat(fwd)
    L = 0.27
    # upper: loft of rounded sections from heel to toe
    rings = []
    seg = 24
    prof = [(-0.42, 0.040, 0.075), (-0.34, 0.046, 0.085), (-0.15, 0.048, 0.088), (0.02, 0.050, 0.07),
            (0.20, 0.052, 0.05), (0.36, 0.048, 0.04), (0.46, 0.036, 0.032)]
    for t, w, h in prof:
        ring = []
        for j in range(seg):
            a = 2 * math.pi * j / seg
            c, s = math.cos(a), math.sin(a)
            zz = 0.025 + (s * 0.5 + 0.5) * h if s > 0 else 0.025 + s * 0.006
            ring.append(base + fwd * (t * L) + side * (c * w) + V((0, 0, zz)))
        rings.append(ring)
    me = _mesh_from_rings("shoe", rings, pole_start=base + fwd * (-0.45 * L) + V((0, 0, 0.06)),
                          pole_end=base + fwd * (0.49 * L) + V((0, 0, 0.04)))
    _obj(ctx, f"shoe_{tag}", me, shoe_m, outline=outline)
    # sole
    me = _rounded_box_mesh("sole", (0.112, L * 0.98, 0.028), bevel=0.012, seg=3)
    _obj(ctx, f"sole_{tag}", me, sole_m, loc=base + fwd * 0.01 + V((0, 0, 0.016)), rot=q, subsurf=1,
         outline=outline * 0.7)
    # accent swoosh-free stripe (plain curved band) + laces
    pts = [base + fwd * (-0.08) + side * 0.051 + V((0, 0, 0.05)), base + fwd * 0.0 + side * 0.053 + V((0, 0, 0.06)),
           base + fwd * 0.06 + side * 0.052 + V((0, 0, 0.045))]
    me = _tube_mesh("stripe", pts, 0.006, seg=8, sec=(0.4, 1))
    _obj(ctx, f"shoe_stripe_{tag}", me, accent_m, subsurf=1)
    for i in range(4):
        c = base + fwd * (-0.02 + i * 0.03) + V((0, 0, 0.098 - i * 0.012))
        me = _tube_mesh("lace", [c - side * 0.026, c + V((0, 0, 0.004)), c + side * 0.026], 0.0042, seg=8)
        _obj(ctx, f"lace{i}_{tag}", me, lace_m, subsurf=1)


def _chair(ctx, base):
    fab = _fabric_mat("CHAIR_fabric_charcoal", (0.075, 0.08, 0.09), weave_scale=500, strength=0.3)
    plast = _mat("CHAIR_plastic_black", (0.02, 0.02, 0.022), rough=0.35, spec=0.5)
    metal = _mat("CHAIR_metal_chrome", (0.8, 0.8, 0.82), rough=0.18, metallic=1.0)
    b = V(base)
    seat = _obj(ctx, "chair_seat", _rounded_box_mesh("seat", (0.48, 0.46, 0.075), 0.03, 4), fab,
                loc=b + V((0, 0.03, 0.435)), subsurf=1)
    _obj(ctx, "chair_seat_shell", _rounded_box_mesh("shell", (0.44, 0.42, 0.03), 0.01, 2), plast,
         loc=b + V((0, 0.03, 0.39)), subsurf=1)
    back_q = Quaternion(V((1, 0, 0)), math.radians(-8))
    _obj(ctx, "chair_back", _rounded_box_mesh("back", (0.44, 0.075, 0.50), 0.035, 4), fab,
         loc=b + V((0, 0.30, 0.86)), rot=back_q, subsurf=1)
    _obj(ctx, "chair_back_shell", _rounded_box_mesh("bshell", (0.40, 0.03, 0.46), 0.012, 2), plast,
         loc=b + V((0, 0.345, 0.86)), rot=back_q, subsurf=1)
    me = _tube_mesh("spine", [b + V((0, 0.12, 0.38)), b + V((0, 0.32, 0.40)), b + V((0, 0.37, 0.62))], 0.018,
                    seg=12)
    _obj(ctx, "chair_spine", me, plast, subsurf=1)
    me = _tube_mesh("gas", [b + V((0, 0.03, 0.09)), b + V((0, 0.03, 0.38))], 0.022, seg=16)
    _obj(ctx, "chair_gaslift", me, metal, subsurf=1)
    me = _tube_mesh("gas2", [b + V((0, 0.03, 0.09)), b + V((0, 0.03, 0.24))], 0.032, seg=16)
    _obj(ctx, "chair_gas_cover", me, plast, subsurf=1)
    for i in range(5):
        a = math.radians(90 + i * 72)
        d = V((math.cos(a), math.sin(a), 0))
        c = b + V((0, 0.03, 0))
        me = _tube_mesh("leg", [c + V((0, 0, 0.09)), c + d * 0.16 + V((0, 0, 0.085)), c + d * 0.31 + V((0, 0, 0.07))],
                        [0.024, 0.02, 0.016], seg=10, sec=(1, 0.65), up=V((0, 0, 1)))
        _obj(ctx, f"chair_leg{i}", me, plast, subsurf=1)
        me = _sphere_mesh("caster", lambda v: V((v.x * 0.018, v.y * 0.028, v.z * 0.028)), 16, 10)
        _obj(ctx, f"chair_caster{i}", me, plast, loc=c + d * 0.31 + V((0, 0, 0.03)), rot=_look_quat(d), subsurf=1)
    return seat


# --------------------------------------------------------------------------------------
# public builders
# --------------------------------------------------------------------------------------

POSES = {
    # seated at the desk, right fist raised holding the paperclip, left hand resting on the desk
    "shot1_first_frame": dict(
        seated=True, base=(0.0, 0.2, 0.0), chair=True,
        head_center=(0.015, 0.135, 1.36), head_tilt=6.0, head_yaw=-4.0, head_pitch=3.0,
        lean=0.05,
        grip=(0.30, 0.12, 1.36), r_pole=(1.0, 0.35, -0.9),
        l_hand=(-0.12, -0.05, 0.80), l_pole=(-1.0, -0.1, -0.35), l_elbow=(-0.30, -0.035, 0.826),
        expr=dict(mouth="grin", look=(0.010, 0.006), brow_lift=0.006, blush=0.0),
    ),
    "standing": dict(
        seated=False, base=(0.0, 0.0, 0.0), chair=False, head_tilt=0.0, head_yaw=0.0, head_pitch=0.0,
        lean=0.0, expr=dict(mouth="neutral", look=(0.0, 0.0)),
    ),
}


def build_character(params, pose):
    p = params
    if isinstance(pose, str):
        pose = POSES[pose]
    coll = _get_collection(p["collection"])
    ctx = Ctx(p["prefix"], coll)
    OUT = 0.0100  # body outline thickness (m)

    if p["top"] == "flannel":
        top_m = _plaid_mat(f"{ctx.mprefix}_flannel_main", p["top_color"])
    else:
        top_m = _fabric_mat(f"{ctx.mprefix}_{p['top']}_main", p["top_color"])
    rib_m = _fabric_mat(f"{ctx.mprefix}_{p['top']}_rib", tuple(c * 0.72 for c in p["top_color"]),
                        weave_scale=300, strength=0.5)
    pants_m = _fabric_mat(f"{ctx.mprefix}_{p['pants']}", p["pants_color"], weave_scale=1200, strength=0.35,
                          sheen=0.2)
    shoe_m = _mat(f"{ctx.mprefix}_sneaker_upper", p["shoe_color"], rough=0.5, spec=0.4, bump=0.1, bump_scale=500)
    sole_m = _mat("CHAR_sneaker_sole", (0.82, 0.82, 0.80), rough=0.6)
    lace_m = _mat("CHAR_sneaker_lace", (0.97, 0.97, 0.96), rough=0.7)
    accent_m = _mat(f"{ctx.mprefix}_sneaker_accent", tuple(c * 0.9 for c in p["top_color"]), rough=0.4)
    skin_m = _add_ao(_mat(f"{ctx.mprefix}_skin_white", (0.93, 0.92, 0.90), rough=0.55, spec=0.35, coat=0.12),
                     dist=0.05, strength=0.45)
    for _m in (top_m, rib_m, pants_m):
        _add_ao(_m, dist=0.05, strength=0.6)
    string_m = _mat("CHAR_drawstring_white", (0.95, 0.94, 0.92), rough=0.8, bump=0.3, bump_scale=900)
    aglet_m = _mat("CHAR_aglet_metal", (0.85, 0.85, 0.88), rough=0.15, metallic=1.0)

    base = V(pose["base"])
    seated = pose["seated"]
    H = p["head_h"]
    if seated:
        hc = V(pose["head_center"])
    else:
        leg = p.get("leg_len", 0.8)
        hc = base + V((0, 0, 0.085 + leg + 0.08 + 0.50 + H + 0.02))
    neck_base = hc + V((0, 0.012, p["shoulder_z_off"] + 0.06))
    shoulder_c = hc + V((0, 0.025, p["shoulder_z_off"]))
    hip_c = V((base.x, base.y + 0.03, 0.525)) if seated else V((hc.x, hc.y + 0.02, shoulder_c.z - 0.55))
    if not seated:
        shoulder_c = V((hip_c.x, hip_c.y - 0.01, shoulder_c.z))

    # ---- torso & hood -------------------------------------------------------------------
    me = _torso(ctx, p, hip_c, shoulder_c, pose.get("lean", 0), top_m, rib_m)
    _obj(ctx, p["top"] + "_body", me, top_m, outline=OUT)
    # hem rib band
    hem = [hip_c + V((math.cos(a) * p["torso_w"] * 1.03, math.sin(a) * p["torso_d"] * 1.18, 0.012))
           for a in [2 * math.pi * k / 24 for k in range(25)]]
    me = _tube_mesh("hem", hem, 0.022, seg=12, samples=48, cap0=False, cap1=False, sec=(0.5, 1.0))
    _obj(ctx, "hem_rib", me, rib_m, outline=OUT * 0.6)
    if p["top"] == "hoodie":
        _hood(ctx, p, neck_base + V((0, 0.005, 0.0)), top_m, rib_m, string_m, aglet_m, OUT)
        # kangaroo pocket on the belly
        fy = hip_c.y - p["torso_d"] * 1.06 + (shoulder_c.y - hip_c.y) * 0.25
        me = _sphere_mesh("pocket", _superellipsoid(0.105, 0.014, 0.065, 3.2), 28, 14)
        _obj(ctx, "kangaroo_pocket", me, top_m, loc=V((hip_c.x, fy, hip_c.z + 0.15)), outline=OUT * 0.7)
    elif p["top"] == "flannel":
        # collar wings + button placket
        for s in (-1, 1):
            a = neck_base + V((0.05 * s, -0.04, -0.005))
            me = _tube_mesh("collar", [a + V((-0.02 * s, 0.05, 0.01)), a, a + V((-0.035 * s, -0.035, -0.05))],
                            [0.012, 0.016, 0.004], seg=10, sec=(1, 0.35), up=V((0, -1, 0)))
            _obj(ctx, f"collar_{s}", me, rib_m, outline=OUT * 0.7)
    else:  # tshirt crew neck
        ring = [neck_base + V((math.cos(a) * 0.058, math.sin(a) * 0.052 + 0.004, -0.015))
                for a in [2 * math.pi * k / 20 for k in range(21)]]
        me = _tube_mesh("crew", ring, 0.009, seg=10, samples=40, cap0=False, cap1=False)
        _obj(ctx, "crew_neck", me, rib_m, outline=OUT * 0.6)

    # ---- neck ---------------------------------------------------------------------------
    nb = neck_base
    me = _tube_mesh("neck", [nb + V((0, 0, -0.04)), hc + V((0, 0.0, -H * 0.80))], 0.036, seg=16)
    _obj(ctx, "neck", me, skin_m, outline=OUT * 0.8)

    # ---- arms ---------------------------------------------------------------------------
    W2 = p["torso_w"] * 1.04
    S_r = shoulder_c + V((W2, 0.0, -0.035))
    S_l = shoulder_c + V((-W2, 0.0, -0.035))
    arm_mats = (top_m, rib_m, skin_m)
    grip_empty = None
    if seated and "grip" in pose:
        G = V(pose["grip"])
        F = G - V((0, 0, 0.036))
        Wt = F - V((0, 0, 0.05))
        for _ in range(3):
            E = _two_bone(S_r, Wt, p["upper_arm"], p["forearm"], V(pose["r_pole"]))
            Wt = F - (F - E).normalized() * 0.05
        # leave Wt, the fist is aligned with the forearm
        _arm(ctx, p, +1, S_r, Wt, V(pose["r_pole"]), "fist", arm_mats, OUT, grip=G)
        grip_empty = bpy.data.objects.new(f"{p['prefix']}_GRIP", None)
        grip_empty.empty_display_type = 'ARROWS'
        grip_empty.empty_display_size = 0.04
        grip_empty.location = G
        coll.objects.link(grip_empty)
        Lh = V(pose["l_hand"])
        El = V(pose["l_elbow"]) if "l_elbow" in pose else None
        ref = El if El is not None else S_l
        dir_l = V((Lh.x - ref.x, Lh.y - ref.y, 0)).normalized()
        Wl = V((Lh.x, Lh.y, 0)) - dir_l * 0.048 + V((0, 0, 0.812))
        _arm(ctx, p, -1, S_l, Wl, V(pose["l_pole"]), "flat", arm_mats, OUT, elbow=El)
    else:
        for s, S in ((1, S_r), (-1, S_l)):
            Wt = S + V((0.05 * s, 0.0, -(p["upper_arm"] + p["forearm"]) * 0.93))
            _arm(ctx, p, s, S, Wt, V((0.3 * s, 1.0, 0)), "relaxed", arm_mats, OUT)

    # ---- legs + shoes -------------------------------------------------------------------
    _legs(ctx, p, hip_c, seated, (pants_m, shoe_m, sole_m, lace_m, accent_m, skin_m), OUT)
    if pose.get("chair"):
        _chair(ctx, base)

    # ---- head (built at origin then placed via a neck pivot) ----------------------------
    root, head = _build_head(ctx, p, pose.get("expr", {}))
    pivot = _empty(ctx, "neck_pivot", neck_base, size=0.08)
    root.parent = pivot
    root.location = hc - neck_base
    pivot.rotation_mode = 'XYZ'
    pivot.rotation_euler = (math.radians(pose.get("head_pitch", 0)), math.radians(pose.get("head_tilt", 0)),
                            math.radians(pose.get("head_yaw", 0)))
    bpy.context.view_layer.update()
    return coll


def build_hero(pose="shot1_first_frame"):
    c = build_character(HERO_PARAMS, pose)
    return c


def build_roommate_a(pose="standing", base=(0.0, 0.0, 0.0)):
    ps = dict(POSES[pose]) if isinstance(pose, str) else dict(pose)
    ps["base"] = base
    return build_character(ROOMMATE_A_PARAMS, ps)


def build_roommate_b(pose="standing", base=(0.0, 0.0, 0.0)):
    ps = dict(POSES[pose]) if isinstance(pose, str) else dict(pose)
    ps["base"] = base
    return build_character(ROOMMATE_B_PARAMS, ps)


# ======================================================================================
# v2 -- multi-character pose API  (build_char)
# ======================================================================================
#  Coordinates used while building: character stands at the origin facing -Y (camera),
#  "R" = local +X side (screen right when facing the camera), "L" = local -X.
#  Hierarchy per instance:  ROOT (base, facing) -> legs/pelvis
#                                               -> SPINE (hip pivot: lean/side/twist) -> torso, arms, hands,
#                                                  grip empties, neck pivot -> head root -> face/hair/hat

def _grid_mesh(name, rows, toward=V((0, -1, 0))):
    """Open quad grid from a list of rows of points; normals flipped to face `toward`."""
    bm = bmesh.new()
    vr = [[bm.verts.new(p) for p in r] for r in rows]
    for a, b in zip(vr[:-1], vr[1:]):
        for j in range(len(a) - 1):
            bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    avg = sum((f.normal for f in bm.faces), V((0, 0, 0)))
    if avg.dot(toward) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def _bvh_of(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    return BVHTree.FromObject(ob, dg)


def _fhit(bvh, x, z, off=0.0):
    loc, nrm = _front_hit(bvh, x, z)
    if loc is None:  # outside the silhouette: fall back to a point in front of the body axis
        return V((x, -0.12, z)), V((0, -1, 0))
    return loc + nrm * off, nrm


def _front_panel(ctx, name, bvh, z0, z1, xfn, off, mat, outline=None, rows=12, cols=8, solid=0.0, subsurf=1):
    rr = []
    for i in range(rows + 1):
        z = z0 + (z1 - z0) * i / rows
        x0, x1 = xfn((z - z0) / (z1 - z0) if z1 != z0 else 0)
        rr.append([_fhit(bvh, x0 + (x1 - x0) * j / cols, z, off)[0] for j in range(cols + 1)])
    me = _grid_mesh(name, rr)
    ob = _obj(ctx, name, me, mat, subsurf=subsurf)
    if solid:
        sm = ob.modifiers.new("Thick", 'SOLIDIFY')
        sm.thickness = solid
        sm.offset = 1.0
    if outline:
        _add_outline(ctx, ob, outline)
    return ob


def _obj_solid(ctx, name, me, mat, thick, outline, parent=None, loc=(0, 0, 0), rot=None, subsurf=2):
    ob = _obj(ctx, name, me, mat, loc=loc, rot=rot, subsurf=subsurf, parent=parent)
    sm = ob.modifiers.new("Thick", 'SOLIDIFY')
    sm.thickness = thick
    sm.offset = 1.0
    if outline:
        _add_outline(ctx, ob, outline)
    return ob


def _button(ctx, name, loc, nrm, mat, r=0.0085):
    me = _sphere_mesh("button", lambda d: V((d.x * r, d.y * r * 0.45, d.z * r)), 14, 8)
    return _obj(ctx, name, me, mat, loc=loc, rot=_look_quat(-nrm, (0, 0, 1)), subsurf=1, outline=0.0022)


# ---------------------------------------------------------------- hats ------------------
def _build_hat(ctx, p, head, bvh, root):
    kind = p["hat"]
    col = p.get("hat_color", (0.2, 0.5, 0.2))
    fn = _head_fn(p)
    H, W, D = p["head_h"], p["head_w"], p["head_d"]

    def sp(az, z):
        r = math.sqrt(max(1 - z * z, 0))
        return V((math.sin(az) * r, -math.cos(az) * r, z))

    if kind == "beanie":
        m = _add_ao(_fabric_mat(f"{ctx.mprefix}_beanie", col, weave_scale=300, strength=0.7, sheen=0.15), 0.04, 0.5)

        def hl(az):
            return 0.50 - 0.22 * (abs(az) / math.pi)
        cap = _hair_cap_mesh(p, 1.075, hl, puff=0.16)
        _obj_solid(ctx, "beanie", cap, m, 0.012, 0.0075, parent=root)
        pts = []
        for k in range(33):
            az = -math.pi + 2 * math.pi * k / 32
            pts.append(fn(sp(az, hl(az) + 0.03)) * 1.115)
        me = _tube_mesh("beanie_cuff", pts, 0.026, seg=12, samples=260, cap0=False, cap1=False, sec=(1.0, 0.5),
                        up=V((0, 0, 1)), ring_mod=lambda t, a: 1 + 0.07 * max(0.0, math.cos(t * 2 * math.pi * 56)))
        _obj(ctx, "beanie_cuff", me, m, parent=root, outline=0.0075)
        # little folded tip on top
        me = _sphere_mesh("tip", _superellipsoid(0.05, 0.035, 0.03, 2.2), 20, 12)
        _obj(ctx, "beanie_tip", me, m, loc=V((0.01, 0.02, H * 1.22)), parent=root, outline=0.006,
             rot=Quaternion(V((0, 1, 0)), math.radians(-14)))
    elif kind == "cap":
        m = _add_ao(_fabric_mat(f"{ctx.mprefix}_cap", col, weave_scale=500, strength=0.4), 0.04, 0.5)
        cap = _hair_cap_mesh(p, 1.07, lambda az: 0.40 - 0.10 * (abs(az) / math.pi), puff=0.07)
        _obj_solid(ctx, "cap", cap, m, 0.010, 0.0075, parent=root)
        me = _sphere_mesh("bill", _superellipsoid(0.095, 0.080, 0.009, 2.6), 24, 10)
        _obj(ctx, "cap_bill", me, m, loc=V((0, -D * 1.02 - 0.055, H * 0.42)),
             rot=Quaternion(V((1, 0, 0)), math.radians(24)), parent=root, outline=0.006)
        me = _sphere_mesh("btn", lambda d: d * 0.012, 12, 8)
        _obj(ctx, "cap_button", me, m, loc=V((0, 0, H * 1.15 + 0.004)), parent=root, outline=0.003)
    elif kind == "sunhat":
        m = _add_ao(_fabric_mat(f"{ctx.mprefix}_straw", col, weave_scale=260, strength=0.9, sheen=0.05,
                                rough=0.85), 0.04, 0.5)
        band_m = _fabric_mat(f"{ctx.mprefix}_hatband", p.get("hat_band", (0.55, 0.12, 0.08)), weave_scale=600)
        rx, ry = W * 1.26, D * 1.30
        zb, zt = H * 0.47, H * 1.26
        seg = 48
        rings = []
        prof = [(0.35, zt), (0.70, zt - 0.006), (0.92, zt - 0.016), (1.0, zt - 0.03), (1.02, (zt + zb) * 0.5),
                (1.04, zb + 0.008)]
        brim = [(0.03, zb - 0.002), (0.07, zb - 0.008), (0.11, zb - 0.018), (0.15, zb - 0.032)]
        for f, z in prof:
            rings.append([V((math.cos(2 * math.pi * j / seg) * rx * f, math.sin(2 * math.pi * j / seg) * ry * f, z))
                          for j in range(seg)])
        for e, z in brim:
            rr = []
            for j in range(seg):
                a = 2 * math.pi * j / seg
                wob = 0.006 * math.sin(3 * a + 0.7) * (e / 0.15)
                rr.append(V((math.cos(a) * (rx * 1.04 + e), math.sin(a) * (ry * 1.04 + e), z + wob)))
            rings.append(rr)
        bm = bmesh.new()
        vr = [[bm.verts.new(q) for q in r] for r in rings]
        pole = bm.verts.new(V((0, 0, zt + 0.002)))
        for j in range(seg):
            bm.faces.new((pole, vr[0][j], vr[0][(j + 1) % seg]))
        for a, b in zip(vr[:-1], vr[1:]):
            for j in range(seg):
                k = (j + 1) % seg
                bm.faces.new((a[j], b[j], b[k], a[k]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.normal_update()
        if bm.faces[0].normal.z < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        me = bpy.data.meshes.new("sunhat")
        bm.to_mesh(me)
        bm.free()
        _obj_solid(ctx, "sunhat", me, m, 0.007, 0.0065, parent=root)
        pts = [V((math.cos(2 * math.pi * k / 40) * rx * 1.035, math.sin(2 * math.pi * k / 40) * ry * 1.035,
                  zb + 0.03)) for k in range(41)]
        me = _tube_mesh("band", pts, 0.020, seg=10, samples=80, cap0=False, cap1=False, sec=(1.0, 0.3),
                        up=V((0, 0, 1)))
        _obj(ctx, "hat_band", me, band_m, parent=root, outline=0.004)


# ---------------------------------------------------------------- hands ------------------
def _fist_g(ctx, tag, F, up, fwd, skin_m, outline, point=None):
    """Cartoon fist at F. up = item axis (grip point on top of the fist), fwd = knuckle side.
    point: optional direction -> extended index finger instead of the top finger roll."""
    up = V(up).normalized()
    fwd = (V(fwd) - up * V(fwd).dot(up))
    if fwd.length < 1e-4:
        fwd = up.orthogonal()
    fwd.normalize()
    side = fwd.cross(up).normalized()
    me = _sphere_mesh("fist", _superellipsoid(0.040, 0.036, 0.043, 2.4), 24, 16)
    _obj(ctx, f"fist_{tag}", me, skin_m, loc=F, rot=_look_quat(fwd, up), outline=outline)
    for i, dz in enumerate((0.018, -0.004, -0.025)):
        if point is not None and i == 0:
            continue
        c = F + fwd * 0.026 + up * dz
        half = 0.030 - 0.003 * i
        pts = [c - side * half + fwd * -0.006, c + fwd * 0.004, c + side * half + fwd * -0.008]
        me = _tube_mesh("finger", pts, 0.0125 - 0.001 * i, seg=12, samples=10)
        _obj(ctx, f"fist_finger{i}_{tag}", me, skin_m, outline=outline * 0.7)
    G = F + up * 0.036
    t0 = F - side * 0.030 + up * 0.020 - fwd * 0.004
    t1 = F - side * 0.012 + up * 0.036 + fwd * 0.010
    t2 = G + fwd * 0.012 + side * 0.004
    if point is not None:
        t2 = F + up * 0.012 + fwd * 0.030 - side * 0.004
        t1 = F - side * 0.014 + up * 0.026 + fwd * 0.016
    me = _tube_mesh("thumb", [t0, t1, t2], [0.0145, 0.0135, 0.0115], seg=12, samples=10)
    _obj(ctx, f"fist_thumb_{tag}", me, skin_m, outline=outline * 0.7)
    if point is not None:
        d = V(point).normalized()
        b = F + fwd * 0.022 + up * 0.016
        me = _tube_mesh("index", [b, b + d * 0.04, b + d * 0.078], [0.0125, 0.0118, 0.0105], seg=12, samples=12)
        _obj(ctx, f"index_{tag}", me, skin_m, outline=outline * 0.7)
    return G, _look_quat(fwd, up)


def _open_hand(ctx, tag, W, fingers, palm, side, skin_m, outline, spread=1.0):
    """Cartoon 4-finger hand (3 fingers + thumb). fingers: finger direction, palm: palm normal."""
    f = V(fingers).normalized()
    pn = V(palm) - f * V(palm).dot(f)
    if pn.length < 1e-4:
        pn = f.orthogonal()
    pn.normalize()
    across = f.cross(pn).normalized()
    thumb_dir = pn.cross(f).normalized() * (1 if side > 0 else -1)
    C = W + f * 0.036
    me = _sphere_mesh("palm", _superellipsoid(0.036, 0.034, 0.017, 2.3), 24, 16)
    _obj(ctx, f"hand_{tag}", me, skin_m, loc=C, rot=_look_quat(f, pn), outline=outline)
    for i, o in enumerate((-1, 0, 1)):
        b = C + f * 0.018 + across * (o * 0.0215)
        d = (f + across * (o * 0.16 * spread)).normalized()
        L = 0.040 if o == 0 else 0.035
        me = _tube_mesh("finger", [b, b + d * L * 0.5 - pn * 0.002, b + d * L], [0.0118, 0.0112, 0.0102],
                        seg=12, samples=10)
        _obj(ctx, f"hand_finger{i}_{tag}", me, skin_m, outline=outline * 0.7)
    t0 = C + thumb_dir * 0.022 - f * 0.012
    t1 = C + thumb_dir * 0.040 + f * 0.002 + pn * 0.004
    t2 = C + thumb_dir * 0.050 + f * 0.022 + pn * 0.006
    me = _tube_mesh("thumb", [t0, t1, t2], [0.0135, 0.0125, 0.0108], seg=12, samples=10)
    _obj(ctx, f"hand_thumb_{tag}", me, skin_m, outline=outline * 0.7)
    return C + pn * 0.024, _look_quat(f, pn)


def _hand_g(ctx, tag, W, fd, side, spec, skin_m, outline):
    """Returns (grip location, grip quaternion) in build coordinates."""
    kind = spec.get("type", "relaxed")
    if kind in ("grip", "fist"):
        up = V(spec.get("up", fd))
        F = W + fd * 0.045
        if up.dot(fd) > 0.8:
            F = W + fd * 0.05
        return _fist_g(ctx, tag, F, up, V(spec.get("fwd", (0, -1, 0))), skin_m, outline)
    if kind == "point":
        d = V(spec["dir"]).normalized()
        up = V(spec.get("up", (0, 0, 1)))
        F = W + fd * 0.042
        return _fist_g(ctx, tag, F, up, d, skin_m, outline, point=d)
    if kind == "open":
        return _open_hand(ctx, tag, W, V(spec.get("fingers", fd)), V(spec.get("palm", (0, -1, 0))), side,
                          skin_m, outline, spec.get("spread", 1.0))
    _relaxed_hand(ctx, tag, W, fd, side, skin_m, outline)
    return W + fd * 0.05, _look_quat(fd, V((side, 0, 0)))


# ---------------------------------------------------------------- cast ------------------
NEUTRAL_FOLDS = [
    (-1.30, 0.95, -1.42, 0.45, 0.030, 0.10),
    (-1.84, 0.95, -1.72, 0.45, 0.030, 0.10),
    (-0.55, 0.92, -0.80, 0.40, 0.035, 0.10),
    (-2.59, 0.92, -2.34, 0.40, 0.035, 0.10),
    (0.60, 0.95, 1.00, 0.50, 0.035, 0.10),
    (2.54, 0.95, 2.14, 0.50, 0.035, 0.10),
]

_DEF = dict(head_h=0.205, head_w=0.165, head_d=0.155, egg=0.06, hair="buzz", hair_color=(0.12, 0.07, 0.035),
            brows="arched", top="tshirt", top_color=(0.5, 0.5, 0.5), pants="jeans", pants_color=(0.1, 0.2, 0.45),
            shoe_color=(0.92, 0.92, 0.9), torso_w=0.145, torso_d=0.105, shoulder_z_off=-0.30,
            upper_arm=0.23, forearm=0.21, arm_r=0.034, glasses=False, leg_len=0.58, torso_len=0.42,
            folds=NEUTRAL_FOLDS)


def _P(base, **kw):
    d = dict(_DEF)
    d.update(base)
    d.update(kw)
    return d


BOOTS = (0.30, 0.17, 0.08)
DENIM = (0.12, 0.24, 0.50)
STRAW = (0.86, 0.68, 0.36)
CAST = {
    "HERO": _P(HERO_PARAMS, leg_len=0.64, torso_len=0.45, folds=NEUTRAL_FOLDS),
    "A": _P(ROOMMATE_A_PARAMS, leg_len=0.46, torso_len=0.40, torso_w=0.175, sweat_cuffs=True),
    "B": _P(ROOMMATE_B_PARAMS, leg_len=0.80, torso_len=0.48, collar=True, buttons=True),
    "STRANGER": _P({}, prefix="STRANGER", hair="buzz", hair_color=(0.10, 0.06, 0.03), hat="beanie",
                   hat_color=(0.10, 0.45, 0.16), top="jacket", top_color=(0.36, 0.19, 0.08),
                   inner_color=(0.90, 0.85, 0.72), pants="jeans", pants_color=(0.16, 0.16, 0.19),
                   shoe_color=BOOTS, brows="flat", egg=0.05, torso_w=0.150),
    "STRANGER_1": _P({}, prefix="STR1", hair="bob", hair_color=(0.30, 0.13, 0.05), top="tshirt",
                     top_color=(0.50, 0.22, 0.66), pants="jeans", pants_color=(0.07, 0.10, 0.25),
                     shoe_color=(0.95, 0.95, 0.93), head_h=0.20, head_w=0.16, torso_w=0.13, torso_d=0.095,
                     leg_len=0.56, arm_r=0.031, brows="arched"),
    "STRANGER_2": _P({}, prefix="STR2", hair="buzz", hair_color=(0.55, 0.55, 0.56), hat="cap",
                     hat_color=(0.92, 0.48, 0.10), top="tshirt", top_color=(0.36, 0.62, 0.85), pants="pants",
                     pants_color=(0.62, 0.52, 0.33), shoe_color=(0.35, 0.22, 0.12), glasses=True, egg=0.04,
                     torso_w=0.16, torso_d=0.12, leg_len=0.55, brows="thick"),
    "STRANGER_3": _P({}, prefix="STR3", hair="bun", hair_color=(0.70, 0.50, 0.18), top="hoodie",
                     top_color=(0.92, 0.42, 0.58), pants="sweats", pants_color=(0.42, 0.43, 0.46),
                     shoe_color=(0.95, 0.95, 0.93), head_h=0.20, head_w=0.16, torso_w=0.135, torso_d=0.1,
                     leg_len=0.58, sweat_cuffs=True),
    "REPORTER": _P({}, prefix="REPORTER", hair="short", hair_color=(0.50, 0.50, 0.52), top="blazer",
                   top_color=(0.05, 0.08, 0.24), inner_color=(0.93, 0.93, 0.92), tie_color=(0.55, 0.05, 0.08),
                   pants="pants", pants_color=(0.08, 0.09, 0.15), shoe_color=(0.06, 0.05, 0.05), brows="flat",
                   egg=0.05, leg_len=0.60, torso_w=0.15),
    "TOWN_1": _P({}, prefix="TOWN1", hat="sunhat", hat_color=STRAW, top="plaid", top_color=(0.70, 0.08, 0.06),
                 overalls=True, pants="jeans", pants_color=DENIM, shoe_color=BOOTS, sleeve="long",
                 torso_w=0.16, torso_d=0.12),
    "TOWN_2": _P({}, prefix="TOWN2", hat="cap", hat_color=(0.20, 0.38, 0.16), top="plaid",
                 top_color=(0.15, 0.45, 0.20), pants="jeans", pants_color=(0.10, 0.17, 0.36), shoe_color=BOOTS,
                 collar=True, buttons=True, brows="thick"),
    "TOWN_3": _P({}, prefix="TOWN3", hair="messy", hair_color=(0.55, 0.32, 0.10), top="tshirt",
                 top_color=(0.95, 0.93, 0.88), overalls=True, pants="jeans", pants_color=DENIM, shoe_color=BOOTS,
                 leg_len=0.54, torso_w=0.15),
    "TOWN_4": _P({}, prefix="TOWN4", hair="bob", hair_color=(0.85, 0.62, 0.25), hat="sunhat", hat_color=STRAW,
                 hat_band=(0.15, 0.35, 0.70), top="plaid", top_color=(0.18, 0.35, 0.75), collar=True,
                 buttons=True, pants="pants", pants_color=(0.66, 0.56, 0.36), shoe_color=BOOTS, head_h=0.20,
                 head_w=0.16, torso_w=0.13, torso_d=0.095),
    "TOWN_5": _P({}, prefix="TOWN5", hair="buzz", hair_color=(0.08, 0.05, 0.03), hat="sunhat", hat_color=STRAW,
                 top="tshirt", top_color=(0.95, 0.70, 0.12), overalls=True, pants="jeans",
                 pants_color=(0.30, 0.36, 0.30), shoe_color=BOOTS, torso_w=0.16, torso_d=0.125, leg_len=0.55),
    "TOWN_6": _P({}, prefix="TOWN6", hair="short", hair_color=(0.20, 0.12, 0.06), hat="cap",
                 hat_color=(0.75, 0.10, 0.08), top="plaid", top_color=(0.85, 0.45, 0.10), collar=True,
                 buttons=True, pants="jeans", pants_color=DENIM, shoe_color=BOOTS, leg_len=0.64),
    "TOWN_7": _P({}, prefix="TOWN7", hair="bun", hair_color=(0.30, 0.15, 0.06), top="plaid",
                 top_color=(0.65, 0.10, 0.30), collar=True, buttons=True, pants="jeans",
                 pants_color=(0.10, 0.17, 0.40), shoe_color=(0.95, 0.95, 0.93), head_h=0.20, head_w=0.16,
                 torso_w=0.13, torso_d=0.095),
    "TOWN_8": _P({}, prefix="TOWN8", hair="short", hair_color=(0.78, 0.78, 0.78), hat="sunhat", hat_color=STRAW,
                 top="plaid", top_color=(0.45, 0.27, 0.12), overalls=True, pants="jeans",
                 pants_color=(0.14, 0.20, 0.40), shoe_color=BOOTS, glasses=True, torso_w=0.16, torso_d=0.125,
                 brows="thick", sleeve="long"),
}

# ---------------------------------------------------------------- expressions ----------
EXPRESSIONS = {
    "grin": dict(mouth="grin", look=(0.0, 0.004), brow_lift=0.006),
    "smug": dict(mouth="smug", eyes="half", brow_asym=0.010, brow_angle=-0.002, look=(0.006, 0.0)),
    "laugh": dict(mouth="grin", mouth_w=0.068, mouth_h=0.080, mouth_z=-0.066, eyes="closed", brow_lift=0.012,
                  blush=1.0),
    "deadpan": dict(mouth="flat", eyes="half", brow_lift=-0.004, brow_angle=-0.001),
    "unsure": dict(mouth="wavy", brow_angle=0.009, brow_lift=0.004, look=(0.008, 0.004)),
    "sad": dict(mouth="frown", brow_angle=0.012, look=(0.0, -0.008), brow_lift=-0.002),
    "beaming": dict(mouth="grin", mouth_w=0.066, mouth_h=0.066, brow_lift=0.010, blush=1.0, look=(0.0, 0.004)),
    "smile": dict(mouth="smile", brow_lift=0.004),
    "neutral": dict(mouth="neutral"),
}

# ---------------------------------------------------------------- arm presets ----------
# w  = wrist offset from the arm's own shoulder joint (scaled by arm length), for the +X ("R") arm;
# wc = wrist position relative to the shoulder centre (x scaled by torso width); mirrored for the L arm.
# pole = elbow pole direction; hand = hand spec (vectors for the R arm; x is mirrored for L).


def _arm_preset(name, point_dir=None):
    pd = tuple(point_dir) if point_dir is not None else (0.92, -0.32, 0.12)
    P = {
        "down": dict(w=(0.045, 0.01, -0.445), pole=(0.3, 1, 0), hand=dict(type="relaxed")),
        "down_grip": dict(w=(0.05, -0.02, -0.44), pole=(0.3, 1, 0),
                          hand=dict(type="grip", up=(0, -0.2, -1), fwd=(1, 0, 0))),
        "swing_fwd": dict(w=(0.025, -0.17, -0.41), pole=(0.2, 1, 0.2), hand=dict(type="relaxed")),
        "swing_back": dict(w=(0.035, 0.16, -0.415), pole=(0.2, 1, 0), hand=dict(type="relaxed")),
        "crossed_front": dict(wc=(-0.090, -0.175, -0.250), pole=(1, 0.2, -0.9),
                              hand=dict(type="fist", up=(-1, 0, 0.25), fwd=(0, -1, 0))),
        "crossed_back": dict(wc=(-0.080, -0.125, -0.215), pole=(1, 0.2, -0.9),
                             hand=dict(type="fist", up=(-1, 0, 0.1), fwd=(0, -1, 0.3))),
        "point": dict(dirw=pd, reach=0.90, pole=(0, 1, -1), hand=dict(type="point", dir=pd)),
        "hold_up": dict(w=(0.14, -0.06, 0.24), pole=(1.0, 0.35, -0.9),
                        hand=dict(type="grip", up=(0, 0, 1), fwd=(0, -1, 0))),
        "hold_out": dict(w=(-0.01, -0.37, -0.12), pole=(1, 0.3, -0.6),
                         hand=dict(type="grip", up=(0, 0, 1), fwd=(1, -0.3, 0))),
        "hold_out_low": dict(w=(-0.01, -0.33, -0.24), pole=(1, 0.3, -0.6),
                             hand=dict(type="grip", up=(0, 0, 1), fwd=(1, -0.3, 0))),
        "handshake": dict(w=(-0.07, -0.33, -0.22), pole=(1, 0.3, -1),
                          hand=dict(type="open", fingers=(-0.25, -1, 0.05), palm=(-1, 0.2, 0), spread=0.3)),
        "slap": dict(w=(-0.03, -0.30, -0.33), pole=(1, 0.4, -0.3),
                     hand=dict(type="open", fingers=(-0.1, -1, -0.12), palm=(0, 0, -1), spread=0.7)),
        "wave": dict(w=(0.20, -0.06, 0.17), pole=(1, 0.3, -1),
                     hand=dict(type="open", fingers=(0.25, 0, 1), palm=(0, -1, 0), spread=1.4)),
        "shrug": dict(w=(0.15, -0.17, -0.27), pole=(0.25, 1, -0.6),
                      hand=dict(type="open", fingers=(0.75, -0.6, 0.15), palm=(0, 0, 1), spread=1.2)),
        "tear": dict(wh=(0.140, -0.125, -0.065), pole=(1, 0.3, -1),
                     hand=dict(type="fist", up=(-0.45, -0.25, 1), fwd=(0.3, -1, -0.2))),
        "belly": dict(wc=(0.02, -0.165, -0.31), pole=(1, 0.6, -0.2),
                      hand=dict(type="open", fingers=(-1, -0.1, -0.25), palm=(0, 1, 0), spread=0.6)),
        "lap": dict(wc=(0.115, -0.30, -0.40), pole=(1, 0.6, -0.4),
                    hand=dict(type="open", fingers=(-0.35, -1, 0.0), palm=(-1, 0, 0.1), spread=0.5)),
        "lap_grip": dict(wc=(0.10, -0.28, -0.33), pole=(1, 0.6, -0.5),
                         hand=dict(type="grip", up=(0, 0, 1), fwd=(0, -1, 0))),
        "hug": dict(wc=(0.050, -0.30, -0.20), pole=(1, -0.2, -0.3),
                    hand=dict(type="open", fingers=(-1, 0.25, 0), palm=(0, 1, 0), spread=0.6)),
        "paper": dict(wc=(0.115, -0.28, -0.26), pole=(1, 0.5, -0.6),
                      hand=dict(type="grip", up=(0, 0.35, 1), fwd=(1, 0, 0))),
        "counter": dict(w=(0.25, -0.10, -0.43), pole=(1, 0.6, -0.2),
                        hand=dict(type="open", fingers=(0.2, -1, -0.05), palm=(0, 0, -1), spread=0.6)),
        "hip": dict(wc=(0.150, 0.02, -0.36), pole=(1, 0.1, 0.1),
                    hand=dict(type="fist", up=(0, 0.3, -1), fwd=(1, 0, 0))),
    }
    return dict(P[name])


# ---------------------------------------------------------------- leg presets ----------
# per leg (R = +X): x = extra outward offset of the ankle, y = ankle y, lift = ankle lift, toe = toe direction
LEG_PRESETS = {
    "stand": dict(R=dict(x=0.012, y=0.0), L=dict(x=0.012, y=0.0)),
    "stand_wide": dict(R=dict(x=0.06, y=-0.02), L=dict(x=0.05, y=0.03)),
    "walk_a": dict(R=dict(x=0.0, y=-0.20, toe=(0.06, -1, 0)), L=dict(x=0.0, y=0.17, lift=0.035,
                                                                       toe=(0.06, -1, -0.25))),
    "walk_b": dict(L=dict(x=0.0, y=-0.20, toe=(0.06, -1, 0)), R=dict(x=0.0, y=0.17, lift=0.035,
                                                                       toe=(0.06, -1, -0.25))),
    "sit": dict(sit=0.45, R=dict(x=0.02), L=dict(x=0.02)),
}

# ---------------------------------------------------------------- poses -----------------
POSES_G = {
    "stand_neutral": dict(legs="stand", R="down", L="down", expr="smile", head=(0, 2, 0)),
    "stand_arms_crossed": dict(legs="stand", R="crossed_front", L="crossed_back", expr="smug", head=(-3, 5, 0),
                               lean=-3),
    "stand_point": dict(legs="stand", R="point", L="down", expr="grin", head=(0, -3, 6), lean=2),
    "stand_laugh_doubled": dict(legs="stand_wide", R="point", L="belly", expr="laugh", lean=30, head=(-24, -6, 4),
                                point_dir=(0.95, -0.25, -0.05)),
    "stand_wipe_tear": dict(legs="stand_wide", R="point", L="tear", expr="laugh", lean=8, head=(-6, -8, 0),
                            point_dir=(0.95, -0.25, 0.0)),
    "walk": dict(legs="walk_a", R="swing_back", L="swing_fwd", expr="smile", lean=4, head=(-2, 0, 0)),
    "walk_a": dict(legs="walk_a", R="swing_back", L="swing_fwd", expr="smile", lean=4, head=(-2, 0, 0)),
    "walk_b": dict(legs="walk_b", R="swing_fwd", L="swing_back", expr="smile", lean=4, head=(-2, 0, 0)),
    "hold_up": dict(legs="stand", R="hold_up", L="down", expr="grin", head=(0, 6, -4), lean=-2),
    "hold_out": dict(legs="stand", R="hold_out", L="down", expr="grin", lean=5, head=(-2, 3, 0)),
    "handshake": dict(legs="stand", R="handshake", L="down", expr="grin", lean=6, head=(0, 3, 0)),
    "handshake_right": dict(legs="stand", R="handshake", L="down", expr="grin", lean=6, head=(0, 3, 0)),
    "handshake_left": dict(legs="stand", R="down", L="handshake", expr="grin", lean=6, head=(0, -3, 0)),
    "slap_down": dict(legs="stand_wide", R="slap", L="hip", expr="grin", lean=24, head=(-16, 4, 0)),
    "sit_bench_hold": dict(legs="sit", R="lap_grip", L="lap", expr="grin", lean=3, head=(0, 4, 0)),
    "lean_counter": dict(legs="stand", R="counter", L="down", expr="grin", lean=4, side=-7, head=(0, 6, 0)),
    "wave": dict(legs="stand", R="wave", L="down", expr="beaming", head=(0, 5, 0)),
    "hug_item": dict(legs="walk_a", R="hug", L="hug", expr="beaming", lean=-3, head=(-3, 4, 0)),
    "look_down_hold": dict(legs="stand", R="paper", L="paper", expr="unsure", lean=6, head=(26, 0, 0)),
    "trudge_hold_out": dict(legs="walk_a", R="hold_out_low", L="swing_fwd", expr="sad", lean=12, head=(10, 0, 0)),
    "shrug": dict(legs="stand", R="shrug", L="shrug", expr="unsure", shrug=0.03, head=(0, 9, 0)),
}


class CharInstance:
    """Handle returned by build_char."""

    def __init__(self, who, coll, root, spine, grips, empties):
        self.who, self.coll, self.root, self.spine = who, coll, root, spine
        self.grips = grips          # {"R": Empty, "L": Empty}
        self.empties = empties      # extra helper empties (HUG / LAP / PAPER / HEAD)

    @property
    def name(self):
        return self.coll.name


def _instance_name(who):
    n = 1
    while bpy.data.collections.get(f"CHAR_{who}_{n}"):
        n += 1
    return f"CHAR_{who}_{n}"


def _mirror(v, s):
    return V((v[0] * s, v[1], v[2]))


def build_char(who, pose="stand_neutral", base=(0.0, 0.0, 0.0), facing_deg=0.0, expression=None, props=None,
               arm_r=None, arm_l=None, legs=None, point_dir=None, lean=None, head=None, outline=1.0,
               flatten=True, name=None, detail=2):
    """Build one character instance.
    who: HERO, A, B, STRANGER, STRANGER_1..3, REPORTER, TOWN_1..8
    pose: key of POSES_G (or a dict in the same format)
    base: floor point under the character; facing_deg: 0 = faces camera (-Y), 90 = faces +X (screen right),
          -90 = faces -X, 180 = faces away.
    expression: key of EXPRESSIONS or a dict of head-expression keys (overrides the pose default).
    arm_r / arm_l: override an arm with an arm-preset name or a full arm dict; legs: leg-preset name.
    props: {"R": obj_or_name, "L": ...}: parented to the grip empty (prop origin = grip point, prop +Z = item axis).
    outline: outline thickness multiplier (use ~1.5-2.5 for wide shots).
    detail: max subdivision level (2 = close-ups, ~0.8M polys/char; 1 = medium/wide shots, ~0.2M).
    Returns CharInstance (coll name CHAR_<who>_<n>, grips CHAR_<who>_<n>_GRIP_R/_L)."""
    p = CAST[who]
    pz = dict(POSES_G[pose]) if isinstance(pose, str) else dict(pose)
    if lean is not None:
        pz["lean"] = lean
    if head is not None:
        pz["head"] = head
    if legs is not None:
        pz["legs"] = legs
    if arm_r is not None:
        pz["R"] = arm_r
    if arm_l is not None:
        pz["L"] = arm_l
    pdir = point_dir if point_dir is not None else pz.get("point_dir")
    ex = expression if expression is not None else pz.get("expr", "smile")
    expr = dict(EXPRESSIONS[ex]) if isinstance(ex, str) else dict(ex)

    inst = name or _instance_name(who)
    coll = _get_collection(inst)
    ctx = Ctx(inst, coll, outline)
    ctx.mprefix = p["prefix"]
    ctx.max_subsurf = detail
    ctx.last_grip = None
    OUT = 0.0100
    mp = ctx.mprefix

    # ---- materials --------------------------------------------------------------------
    top = p["top"]
    if top in ("flannel", "plaid"):
        top_m = _plaid_mat(f"{mp}_{top}_main", p["top_color"])
    else:
        top_m = _fabric_mat(f"{mp}_{top}_main", p["top_color"])
    rib_m = _fabric_mat(f"{mp}_{top}_rib", tuple(c * 0.72 for c in p["top_color"]), weave_scale=300, strength=0.5)
    pants_m = _fabric_mat(f"{mp}_{p['pants']}", p["pants_color"], weave_scale=1200, strength=0.35, sheen=0.2)
    pants_rib = _fabric_mat(f"{mp}_{p['pants']}_rib", tuple(c * 0.78 for c in p["pants_color"]), weave_scale=300,
                            strength=0.6)
    shoe_m = _mat(f"{mp}_sneaker_upper", p["shoe_color"], rough=0.5, spec=0.4, bump=0.1, bump_scale=500)
    sole_m = _mat("CHAR_sneaker_sole", (0.82, 0.82, 0.80), rough=0.6)
    lace_m = _mat("CHAR_sneaker_lace", (0.97, 0.97, 0.96), rough=0.7)
    accent_m = _mat(f"{mp}_sneaker_accent", tuple(c * 0.9 for c in p["top_color"]), rough=0.4)
    skin_m = _add_ao(_mat(f"{mp}_skin_white", (0.93, 0.92, 0.90), rough=0.55, spec=0.35, coat=0.12),
                     dist=0.05, strength=0.45)
    for _m in (top_m, rib_m, pants_m, pants_rib):
        _add_ao(_m, dist=0.05, strength=0.6)
    string_m = _mat("CHAR_drawstring_white", (0.95, 0.94, 0.92), rough=0.8, bump=0.3, bump_scale=900)
    aglet_m = _mat("CHAR_aglet_metal", (0.85, 0.85, 0.88), rough=0.15, metallic=1.0)
    line_m = _flat_mat("CHAR_line_black", (0.012, 0.01, 0.01), 1.0)
    inner_m = _add_ao(_fabric_mat(f"{mp}_inner", p.get("inner_color", (0.9, 0.9, 0.88)), weave_scale=700),
                      0.04, 0.5)
    button_m = _mat(f"{mp}_button", tuple(min(1, c * 0.55 + 0.35) for c in p["top_color"]), rough=0.35)

    # ---- skeleton -----------------------------------------------------------------------
    lp = LEG_PRESETS[pz.get("legs", "stand")]
    ll = p["leg_len"]
    TL = p["torso_len"]
    sit = lp.get("sit")
    if sit is not None:
        hip_z = sit + 0.075
    else:
        stride = max(abs(lp[k].get("y", 0.0)) for k in ("R", "L"))
        reach = ll * 0.985
        hip_z = 0.085 + 0.01 + math.sqrt(max(reach * reach - stride * stride, 0.01))
    hip_c = V((0.0, 0.02, hip_z))
    shoulder_c = hip_c + V((0.0, -0.01, TL + pz.get("shrug", 0.0)))
    hc = shoulder_c + V((0, -0.025, -p["shoulder_z_off"]))
    neck_base = hc + V((0, 0.012, p["shoulder_z_off"] + 0.06))
    H = p["head_h"]

    # ---- legs (lower body, parented to ROOT) --------------------------------------------
    pelvis_me = _sphere_mesh("pelvis", _superellipsoid(p["torso_w"] * 1.0, p["torso_d"] * 1.15, 0.075, 2.3), 28, 16)
    pel = p["pants"]
    _obj(ctx, "pelvis", pelvis_me, pants_m, loc=hip_c + V((0, 0.01, 0.0)), outline=OUT)
    rr = 0.050 if pel == "shorts" else 0.052
    for s in (-1, 1):
        tag = 'R' if s > 0 else 'L'
        f = lp[tag]
        Hp = hip_c + V((min(0.075, p["torso_w"] * 0.52) * s, 0.0, -0.01))
        if sit is not None:
            K = Hp + V((f.get("x", 0.02) * s, -ll * 0.48, 0.03))
            A = V((K.x + 0.006 * s, K.y - 0.04, 0.085))
            fwd = V((0.08 * s, -1, 0)).normalized()
        else:
            A = V((Hp.x + f.get("x", 0.012) * s, Hp.y + f.get("y", 0.0), 0.085 + f.get("lift", 0.0)))
            K = _two_bone(Hp, A, ll * 0.5, ll * 0.5, V((0, -1, 0.05)))
            t = f.get("toe", (0.12, -1, 0))
            fwd = V((t[0] * s, t[1], 0)).normalized()

        def leg_r(t):
            return rr * (1.12 - 0.22 * t) * (1 + 0.06 * math.sin(t * 25))
        if pel == "shorts":
            Mid = Hp.lerp(K, 0.88)
            d = (Mid - Hp).normalized()
            me = _tube_mesh("shorts", [Hp, Hp.lerp(Mid, 0.5), Mid], lambda t: rr * (1.20 + 0.06 * t), seg=20,
                            ring_mod=lambda t, a: 1 + 0.025 * math.sin(3 * a + 4 * t) * math.sin(math.pi * t),
                            cap1=False)
            _obj(ctx, f"shorts_{tag}", me, pants_m, outline=OUT)
            me = _tube_mesh("shorts_hem", [Mid - d * 0.030, Mid + d * 0.002], rr * 1.29, seg=24, cap_steps=2)
            _obj(ctx, f"shorts_hem_{tag}", me, pants_rib, outline=OUT * 0.7)
            me = _tube_mesh("leg", [Hp.lerp(K, 0.7), K, K.lerp(A, 0.5), A], 0.024, seg=12)
            _obj(ctx, f"leg_{tag}", me, skin_m, outline=OUT)
            sd = (K - A).normalized()
            me = _tube_mesh("sock", [A + sd * 0.004, A + sd * 0.06], 0.029, seg=16, cap_steps=2,
                            ring_mod=lambda t, a: 1 + 0.03 * math.cos(16 * a))
            _obj(ctx, f"sock_{tag}", me, _mat("CHAR_sock_grey", (0.80, 0.80, 0.80), rough=0.8), outline=OUT * 0.6)
        else:
            me = _tube_mesh("leg", [Hp, Hp.lerp(K, 0.5), K, K.lerp(A, 0.5), A + V((0, 0, -0.01))], leg_r, seg=18,
                            ring_mod=lambda t, a: 1 + 0.04 * math.sin(4 * a + 30 * t))
            _obj(ctx, f"pantleg_{tag}", me, pants_m, outline=OUT)
            if p.get("sweat_cuffs") or pel == "sweats":
                sd = (K - A).normalized()
                me = _tube_mesh("cuff", [A + sd * 0.005, A + sd * 0.055], rr * 0.92, seg=24, cap_steps=2,
                                ring_mod=lambda t, a: 1 + 0.03 * math.cos(20 * a))
                _obj(ctx, f"pant_cuff_{tag}", me, pants_rib, outline=OUT * 0.7)
        _sneaker(ctx, tag, V((A.x, A.y, A.z - 0.085)), fwd, (shoe_m, sole_m, lace_m, accent_m), OUT)
    n_lower = len(ctx.objects)

    # ---- torso ------------------------------------------------------------------------
    pp = dict(p)
    pp.setdefault("folds", NEUTRAL_FOLDS)
    me = _torso(ctx, pp, hip_c, shoulder_c, 0.0, top_m, rib_m)
    torso = _obj(ctx, top + "_body", me, top_m, outline=OUT)
    bvh = _bvh_of(torso)
    Dz = shoulder_c.z
    if top in ("hoodie", "jacket", "sweater"):
        hem = [hip_c + V((math.cos(a) * p["torso_w"] * 1.03, math.sin(a) * p["torso_d"] * 1.18, 0.012))
               for a in [2 * math.pi * k / 24 for k in range(25)]]
        me = _tube_mesh("hem", hem, 0.022, seg=12, samples=48, cap0=False, cap1=False, sec=(0.5, 1.0))
        _obj(ctx, "hem_rib", me, rib_m, outline=OUT * 0.6)
    if top == "hoodie":
        _hood(ctx, p, neck_base + V((0, 0.005, 0.0)), top_m, rib_m, string_m, aglet_m, OUT)
        fy = hip_c.y - p["torso_d"] * 1.06 + (shoulder_c.y - hip_c.y) * 0.25
        me = _sphere_mesh("pocket", _superellipsoid(0.105 * p["torso_w"] / 0.145, 0.014, 0.065, 3.2), 28, 14)
        _obj(ctx, "kangaroo_pocket", me, top_m, loc=V((hip_c.x, fy, hip_c.z + 0.13)), outline=OUT * 0.7)
    elif top in ("tshirt", "sweater") and not p.get("collar"):
        ring = [neck_base + V((math.cos(a) * 0.058, math.sin(a) * 0.052 + 0.004, -0.015))
                for a in [2 * math.pi * k / 20 for k in range(21)]]
        me = _tube_mesh("crew", ring, 0.009, seg=10, samples=40, cap0=False, cap1=False)
        _obj(ctx, "crew_neck", me, rib_m, outline=OUT * 0.6)
    if p.get("collar") or top in ("flannel",):
        # shirt collar: standing band + two pointed wings lying on the chest + button placket
        ring = [neck_base + V((math.cos(a) * 0.056, math.sin(a) * 0.050 + 0.006, -0.012 + 0.008 * math.sin(a)))
                for a in [2 * math.pi * k / 24 for k in range(25)]]
        me = _tube_mesh("collar_band", ring, 0.014, seg=10, samples=48, cap0=False, cap1=False, sec=(1.0, 0.45),
                        up=V((0, 0, 1)))
        _obj(ctx, "collar_band", me, top_m, outline=OUT * 0.6)
        zt = neck_base.z - 0.022
        for s in (-1, 1):
            pts = [_fhit(bvh, s * 0.010, zt + 0.006, 0.010)[0], _fhit(bvh, s * 0.040, zt - 0.022, 0.009)[0],
                   _fhit(bvh, s * 0.056, zt - 0.068, 0.008)[0]]
            _, n0 = _fhit(bvh, s * 0.04, zt - 0.03)
            me = _tube_mesh("collar_wing", pts, [0.021, 0.019, 0.002], seg=12, sec=(0.28, 1.0), up=n0, samples=14)
            _obj(ctx, f"collar_wing_{'R' if s > 0 else 'L'}", me, top_m, outline=OUT * 0.55)
    if p.get("buttons") or top in ("flannel",):
        pl = [_fhit(bvh, 0.0, zt - 0.03 - (zt - 0.03 - hip_c.z - 0.03) * k / 8, 0.003)[0] for k in range(9)]
        me = _tube_mesh("placket", pl, 0.0022, seg=6, samples=24)
        _obj(ctx, "placket", me, line_m, subsurf=0)
        for k in range(5):
            z = zt - 0.05 - k * (zt - 0.05 - hip_c.z - 0.06) / 4
            loc, nrm = _fhit(bvh, 0.010, z, 0.005)
            _button(ctx, f"button{k}", loc, nrm, button_m)
    if top == "jacket":  # open casual jacket over a tee
        z0, z1 = Dz + 0.035, hip_c.z + 0.012
        _front_panel(ctx, "tee_front", bvh, z0, z1, lambda t: (-0.046 - 0.004 * t, 0.046 + 0.004 * t), 0.0025,
                     inner_m, rows=14, cols=6)
        ring = [neck_base + V((math.cos(a) * 0.054, math.sin(a) * 0.048 + 0.002, -0.022))
                for a in [2 * math.pi * k / 20 for k in range(21)]]
        me = _tube_mesh("crew", ring, 0.008, seg=10, samples=40, cap0=False, cap1=False)
        _obj(ctx, "tee_neck", me, inner_m, outline=OUT * 0.5)
        for s in (-1, 1):
            pts = [_fhit(bvh, s * (0.050 + 0.004 * k / 6), z0 + (z1 - z0) * k / 6, 0.006)[0] for k in range(7)]
            me = _tube_mesh("jacket_edge", pts, 0.012, seg=12, sec=(1.0, 0.45), up=V((0, -1, 0)), samples=30)
            _obj(ctx, f"jacket_edge_{'R' if s > 0 else 'L'}", me, rib_m, outline=OUT * 0.6)
            # zipper teeth line
            pts = [_fhit(bvh, s * (0.040 + 0.004 * k / 6), z0 + (z1 - z0) * k / 6, 0.010)[0] for k in range(7)]
            me = _tube_mesh("zip", pts, 0.0028, seg=6, samples=30)
            _obj(ctx, f"zip_{'R' if s > 0 else 'L'}", me, aglet_m, subsurf=0)
            # pocket flap
            cx = s * min(0.092, p["torso_w"] * 0.62)
            _front_panel(ctx, f"pocket_{'R' if s > 0 else 'L'}", bvh, hip_c.z + 0.16, hip_c.z + 0.12,
                         lambda t, cx=cx: (cx - 0.035, cx + 0.035), 0.004, rib_m, outline=OUT * 0.45, rows=3, cols=6)
        # folded-over collar: band behind the neck + two broad wings
        ring = [neck_base + V((math.cos(a) * 0.066, math.sin(a) * 0.058 + 0.012, -0.004))
                for a in [math.radians(-20 + 220 * k / 20) for k in range(21)]]
        me = _tube_mesh("jcollar", ring, 0.020, seg=12, samples=40, sec=(1.0, 0.45), up=V((0, 0, 1)))
        _obj(ctx, "jacket_collar", me, top_m, outline=OUT * 0.6)
        for s_ in (-1, 1):
            pts = [_fhit(bvh, s_ * 0.058, z0 + 0.010, 0.010)[0], _fhit(bvh, s_ * 0.066, z0 - 0.030, 0.010)[0],
                   _fhit(bvh, s_ * 0.058, z0 - 0.085, 0.009)[0]]
            _, n0 = _fhit(bvh, s_ * 0.06, z0 - 0.04)
            me = _tube_mesh("jwing", pts, [0.030, 0.026, 0.004], seg=12, sec=(0.3, 1.0), up=n0, samples=14)
            _obj(ctx, f"jacket_lapel_{'R' if s_ > 0 else 'L'}", me, top_m, outline=OUT * 0.55)
    if top == "blazer":
        zv = Dz - 0.23
        z0 = Dz + 0.04
        _front_panel(ctx, "shirt_v", bvh, z0, zv, lambda t: (-0.055 * (1 - t) - 0.002, 0.055 * (1 - t) + 0.002),
                     0.0025, inner_m, rows=14, cols=8)
        tie_m = _mat(f"{mp}_tie", p.get("tie_color", (0.5, 0.05, 0.08)), rough=0.4, spec=0.5)
        _front_panel(ctx, "tie", bvh, z0 - 0.035, zv + 0.01, lambda t: (-0.012 - 0.008 * t, 0.012 + 0.008 * t),
                     0.0045, tie_m, outline=OUT * 0.35, rows=10, cols=4)
        loc, nrm = _fhit(bvh, 0, z0 - 0.022, 0.008)
        me = _sphere_mesh("knot", _superellipsoid(0.016, 0.009, 0.014, 2.4), 16, 10)
        _obj(ctx, "tie_knot", me, tie_m, loc=loc, rot=_look_quat(-nrm), outline=OUT * 0.35)
        for s in (-1, 1):
            pts = [_fhit(bvh, s * (0.060 * (1 - k / 6) + 0.004), z0 + (zv - z0) * k / 6, 0.007)[0] for k in range(7)]
            _, n0 = _fhit(bvh, s * 0.03, (z0 + zv) / 2)
            me = _tube_mesh("lapel", pts, [0.024, 0.026, 0.006], seg=12, sec=(1.0, 0.3), up=n0, samples=30)
            _obj(ctx, f"lapel_{'R' if s > 0 else 'L'}", me, rib_m, outline=OUT * 0.55)
            cx = s * min(0.09, p["torso_w"] * 0.6)
            _front_panel(ctx, f"pocket_{'R' if s > 0 else 'L'}", bvh, hip_c.z + 0.10, hip_c.z + 0.085,
                         lambda t, cx=cx: (cx - 0.035, cx + 0.035), 0.004, rib_m, outline=OUT * 0.4, rows=2, cols=6)
        for k in range(2):
            loc, nrm = _fhit(bvh, 0.004, zv - 0.035 - k * 0.07, 0.004)
            _button(ctx, f"button{k}", loc, nrm, _mat("CHAR_button_dark", (0.03, 0.03, 0.04), rough=0.3), 0.010)
        # blazer edge line below the V (slightly open)
        pts = [_fhit(bvh, 0.002 + 0.03 * (k / 6) ** 2, zv - (zv - hip_c.z + 0.01) * k / 6, 0.004)[0] for k in range(7)]
        me = _tube_mesh("edge", pts, 0.0028, seg=6, samples=24)
        _obj(ctx, "blazer_edge", me, line_m, subsurf=0)
    if p.get("overalls"):
        den_m = pants_m
        zb_top = Dz - 0.15
        bw = min(0.08, p["torso_w"] * 0.55)
        _front_panel(ctx, "bib", bvh, zb_top, hip_c.z - 0.005, lambda t: (-bw, bw), 0.004, den_m,
                     outline=OUT * 0.6, rows=10, cols=8, solid=0.006)
        _front_panel(ctx, "bib_pocket", bvh, zb_top - 0.03, zb_top - 0.10, lambda t: (-0.04, 0.04), 0.011, pants_rib,
                     outline=OUT * 0.35, rows=4, cols=6)
        gold = _mat("CHAR_overall_brass", (0.85, 0.62, 0.25), rough=0.3, metallic=1.0)
        # waist band
        wb = [hip_c + V((math.cos(a) * p["torso_w"] * 1.05, math.sin(a) * p["torso_d"] * 1.2, 0.012))
              for a in [2 * math.pi * k / 24 for k in range(25)]]
        me = _tube_mesh("waist", wb, 0.026, seg=12, samples=48, cap0=False, cap1=False, sec=(0.45, 1.0))
        _obj(ctx, "overall_waist", me, den_m, outline=OUT * 0.6)
        for s in (-1, 1):
            c, n = _fhit(bvh, s * (bw - 0.018), zb_top - 0.012, 0.012)
            sx = s * (bw - 0.006)

            def hit(o, d):
                l, nn, _, _ = bvh.ray_cast(V(o), V(d), 2.0)
                return (l + nn * 0.008) if l is not None else V(o) + V(d) * 0.5
            pts = [c, _fhit(bvh, sx, Dz - 0.06, 0.008)[0],
                   hit((sx, shoulder_c.y - p["torso_d"] * 0.5, Dz + 1.0), (0, 0, -1)),
                   hit((sx, shoulder_c.y + p["torso_d"] * 0.5, Dz + 1.0), (0, 0, -1)),
                   hit((sx, 1.0, Dz - 0.06), (0, -1, 0)),
                   hit((s * (bw - 0.02), 1.0, Dz - 0.20), (0, -1, 0))]
            me = _tube_mesh("strap", pts, 0.0145, seg=12, sec=(1.0, 0.35), up=V((0, -1, 0.3)), samples=30)
            _obj(ctx, f"strap_{'R' if s > 0 else 'L'}", me, den_m, outline=OUT * 0.5)
            _button(ctx, f"overall_button_{'R' if s > 0 else 'L'}", c + n * 0.006, n, gold, 0.011)
    # neck
    me = _tube_mesh("neck", [neck_base + V((0, 0, -0.04)), hc + V((0, 0.0, -H * 0.80))], 0.036, seg=16)
    _obj(ctx, "neck", me, skin_m, outline=OUT * 0.8)

    # ---- arms -------------------------------------------------------------------------
    W2 = p["torso_w"] * 1.04
    k_arm = (p["upper_arm"] + p["forearm"]) / 0.48
    grips = {}
    arm_mats = (top_m, rib_m, skin_m)
    for s in (1, -1):
        tag = 'R' if s > 0 else 'L'
        spec = pz.get(tag, "down")
        preset = isinstance(spec, str)
        a = _arm_preset(spec, pdir) if preset else dict(spec)
        # mirror preset vectors for the L arm, except an explicit pointing direction (always literal)
        mir = s if preset else 1
        mir_dir = mir if pdir is None else 1
        S = shoulder_c + V((W2 * s, 0.0, -0.035))
        if "wc" in a:
            wc = a["wc"]
            Wt = shoulder_c + V((wc[0] * s * p["torso_w"] / 0.145, wc[1] - (p["torso_d"] - 0.105) * 1.3,
                                 wc[2] * TL / 0.46))
        elif "wh" in a:
            Wt = hc + _mirror(a["wh"], mir)
        elif "dirw" in a:
            d = _mirror(a["dirw"], mir_dir).normalized()
            Wt = S + d * (p["upper_arm"] + p["forearm"]) * a.get("reach", 0.9)
        elif "world" in a:
            Wt = V(a["world"])  # in build coordinates (character at origin facing -Y)
        else:
            Wt = S + _mirror(a["w"], mir) * k_arm
        Lsum = p["upper_arm"] + p["forearm"]
        if (Wt - S).length > Lsum * 0.985:
            Wt = S + (Wt - S).normalized() * Lsum * 0.985
        hand = dict(a.get("hand", {"type": "relaxed"}))
        for key in ("up", "fwd", "fingers", "palm"):
            if key in hand:
                hand[key] = _mirror(hand[key], mir)
        if "dir" in hand:
            hand["dir"] = _mirror(hand["dir"], mir_dir)
        pole = _mirror(a.get("pole", (0.3, 1, 0)), s)
        ctx.last_grip = None
        _arm(ctx, p, s, S, Wt, pole, hand, arm_mats, OUT)
        g = ctx.last_grip
        ge = bpy.data.objects.new(f"{inst}_GRIP_{tag}", None)
        ge.empty_display_type = 'ARROWS'
        ge.empty_display_size = 0.05
        coll.objects.link(ge)
        ge.location = g[0]
        ge.rotation_mode = 'QUATERNION'
        ge.rotation_quaternion = g[1]
        ctx.objects.append(ge)
        grips[tag] = ge
    extra = {}
    for nm, loc in (("HUG", (grips["R"].location + grips["L"].location) * 0.5 + V((0, 0.06, 0))),
                    ("LAP", (grips["R"].location + grips["L"].location) * 0.5),
                    ("CHEST", shoulder_c + V((0, -p["torso_d"] - 0.02, -0.12)))):
        e = bpy.data.objects.new(f"{inst}_{nm}", None)
        e.empty_display_size = 0.06
        coll.objects.link(e)
        e.location = loc
        ctx.objects.append(e)
        extra[nm] = e

    # ---- head -------------------------------------------------------------------------
    root_h, headob = _build_head(ctx, p, expr)
    pivot = _empty(ctx, "neck_pivot", neck_base, size=0.08)
    root_h.parent = pivot
    root_h.location = hc - neck_base
    hd = pz.get("head", (0, 0, 0))
    pivot.rotation_mode = 'XYZ'
    pivot.rotation_euler = (math.radians(hd[0]), math.radians(hd[1]), math.radians(hd[2]))
    he = bpy.data.objects.new(f"{inst}_HEAD", None)
    coll.objects.link(he)
    he.parent = root_h
    extra["HEAD"] = he

    # ---- hierarchy: ROOT -> lower body, SPINE -> upper body ----------------------------
    root = bpy.data.objects.new(f"{inst}_ROOT", None)
    root.empty_display_type = 'CIRCLE'
    root.empty_display_size = 0.3
    coll.objects.link(root)
    spine = bpy.data.objects.new(f"{inst}_SPINE", None)
    spine.empty_display_size = 0.15
    coll.objects.link(spine)
    spine.parent = root
    spine.location = hip_c
    inv = Matrix.Translation(-hip_c)
    for i, ob in enumerate(ctx.objects):
        if ob.parent is not None or ob in (root, spine):
            continue
        if i < n_lower:
            ob.parent = root
        else:
            ob.parent = spine
            ob.matrix_parent_inverse = inv
    spine.rotation_mode = 'XYZ'
    spine.rotation_euler = (math.radians(pz.get("lean", 0.0)), math.radians(pz.get("side", 0.0)),
                            math.radians(pz.get("twist", 0.0)))
    root.location = V(base)
    root.rotation_euler = (0, 0, math.radians(facing_deg))
    bpy.context.view_layer.update()

    # ---- props + look ------------------------------------------------------------------
    for tag, pr in (props or {}).items():
        ob = bpy.data.objects.get(pr) if isinstance(pr, str) else pr
        tgt = grips.get(tag) or extra.get(tag)
        if ob is None or tgt is None:
            continue
        ob.parent = tgt
        ob.matrix_parent_inverse = Matrix.Identity(4)
        ob.location = (0, 0, 0)
    if flatten:
        flatten_char_materials(colls=[coll])
    return CharInstance(who, coll, root, spine, grips, extra)


# ---------------------------------------------------------------- flat-2D look ---------
_FLAT_SKIP = ("CHAIR_", "CHAR_outline")


def _flatten_mat(m, emit=1.9, diff=0.22):
    """shot1.py look pass: mostly emission of the base colour + 22% diffuse (keeps AO-darkened creases)."""
    if not m or not m.use_nodes or m.get("flat_done"):
        return
    nt = m.node_tree
    P = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    O = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
    if not P or not O:
        return
    if P.inputs["Metallic"].default_value > 0.5:
        return
    m["flat_done"] = True
    E = nt.nodes.new("ShaderNodeEmission")
    D = nt.nodes.new("ShaderNodeBsdfDiffuse")
    M = nt.nodes.new("ShaderNodeMixShader")
    E.inputs[1].default_value = emit
    bc = P.inputs["Base Color"]
    if bc.is_linked:
        src = bc.links[0].from_socket
        nt.links.new(src, E.inputs[0])
        nt.links.new(src, D.inputs[0])
    else:
        E.inputs[0].default_value = bc.default_value
        D.inputs[0].default_value = bc.default_value
    M.inputs[0].default_value = diff
    nt.links.new(E.outputs[0], M.inputs[1])
    nt.links.new(D.outputs[0], M.inputs[2])
    nt.links.new(M.outputs[0], O.inputs["Surface"])


def flatten_char_materials(colls=None, emit=1.9, diff=0.22):
    """Apply the approved flat-2D character look to every material used by character objects
    (collections named CHAR_* by default). Idempotent (materials are tagged 'flat_done')."""
    if colls is None:
        colls = [c for c in bpy.data.collections if c.name.startswith("CHAR_")]
    seen = set()
    for c in colls:
        for ob in c.all_objects:
            for slot in ob.material_slots:
                m = slot.material
                if m is None or m.name in seen or m.name.startswith(_FLAT_SKIP):
                    continue
                seen.add(m.name)
                _flatten_mat(m, emit, diff)
