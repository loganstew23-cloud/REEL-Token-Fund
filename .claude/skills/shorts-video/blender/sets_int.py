"""INTERIOR sets for the Paperclip short (shots 2, 3, 6, 9, 10).

Each set_* function builds into the OPEN bpy scene (no scene reset, no render-engine/resolution settings) and returns
    {"camera": {"pos": (x,y,z), "look": (x,y,z), "fov_y_deg": N},
     "marks":  {name: (x, y, z, facing_deg)},
     "lights": [light object names]}
Marks: (x, y, z) = floor point under the character (z = floor height, or seat height for sitting marks).
facing_deg = rotation about Z in degrees for a character modelled facing -Y (like HERO in shot1):
    0 = faces -Y (toward the shot-1 camera), 90 = faces +X (screen right in shot 1), -90 = faces -X, 180 = faces +Y.
Lights go into collection "LIGHTS_<set>"; each set also creates its own world and sets the colour management
used in shot1.py (Standard + Medium Contrast, exposure -1.0).

Living-room sets (living_wide, living_closeup_a, floor_topdown) call env.build_environment() if ENV is not built yet
and add their extras into collection "SET_<name>".  The kitchen is built in its own space at X offset KX (=30 m) so it
never overlaps the living room.  Re-usable props: make_camping_stove(), make_tumbleweed(), make_envelope(), make_calendar().
"""
import bpy, bmesh, math, os, random, sys
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import env
from env import MB, bbox, lathe, tube, mat_simple, mat_fabric, mat_ceramic, _bevel, _smooth, _obj, _coll, _link

FONT_BOLD = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
KX = 30.0  # kitchen origin offset (x)


# =========================================================== common helpers
def _ensure_env():
    if "ENV" not in bpy.data.collections or not bpy.data.collections["ENV"].all_objects:
        env.build_environment()
    return env.materials()


def _set_coll(name):
    return _coll("SET_" + name)


def _look_rot(frm, to):
    return (Vector(to) - Vector(frm)).to_track_quat("-Z", "Y").to_euler()


def _world(strength=0.6, tint=None):
    w = bpy.data.worlds.new("W_int")
    sc = bpy.context.scene
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    et = nt.nodes.new("ShaderNodeTexEnvironment")
    et.image = bpy.data.images.load(os.path.join(HERE, "assets/tex/env.hdr"), check_existing=True)
    if tint:
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0
        mx.inputs[7].default_value = (*tint, 1)
        nt.links.new(et.outputs[0], mx.inputs[6]); nt.links.new(mx.outputs[2], bg.inputs[0])
    else:
        nt.links.new(et.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = strength
    vs = sc.view_settings
    vs.view_transform = "Standard"
    vs.look = "Medium Contrast"
    vs.exposure = -1.0
    return w


def _light(coll, name, kind, energy, loc, aim=None, size=1.0, color=(1, 1, 1), size_y=None, rot=None):
    d = bpy.data.lights.new(name, kind)
    d.energy = energy
    d.color = color
    if kind == "AREA":
        if size_y:
            d.shape = "RECTANGLE"; d.size = size; d.size_y = size_y
        else:
            d.size = size
    if kind == "SUN":
        d.angle = math.radians(3)
    o = bpy.data.objects.new(name, d)
    coll.objects.link(o)
    o.location = loc
    if aim:
        o.rotation_euler = _look_rot(loc, aim)
    if rot:
        o.rotation_euler = rot
    return o


def _lights_coll(setname):
    return _coll("LIGHTS_" + setname)


def _uv_planar(ob, axes=("x", "z"), size=(1, 1)):
    me = ob.data
    uvl = me.uv_layers.new()
    for poly in me.polygons:
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uvl.data[li].uv = (getattr(co, axes[0]) / size[0] + 0.5, getattr(co, axes[1]) / size[1] + 0.5)


def _text_mesh(name, body, coll, mat, size, loc, rot, extrude=0.0005, align="CENTER"):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    try:
        cu.font = bpy.data.fonts.load(FONT_BOLD, check_existing=True)
    except Exception:
        pass
    cu.size = size
    cu.align_x = align
    cu.align_y = "CENTER"
    cu.extrude = extrude
    cu.resolution_u = 6
    ob = bpy.data.objects.new(name, cu)
    coll.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    cu.materials.append(mat)
    return ob


def _sheet(name, coll, mat, w, d, loc, rot=(0, 0, 0), n=6, warp=None, thick=0.0006):
    """Thin paper/cardboard sheet (grid, optional warp(u,v)->dz) with solidify; UV 0..1."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new()
    g = []
    for j in range(n + 1):
        row = []
        for i in range(n + 1):
            u, v = i / n, j / n
            z = warp(u, v) if warp else 0.0
            row.append(bm.verts.new(((u - 0.5) * w, (v - 0.5) * d, z)))
        g.append(row)
    for j in range(n):
        for i in range(n):
            f = bm.faces.new((g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]))
            for l, (a, b) in zip(f.loops, [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]):
                l[uv].uv = (a / n, b / n)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free(); _smooth(me)
    ob = _obj(name, me, coll, loc, rot)
    ob.data.materials.append(mat)
    if thick:
        s = ob.modifiers.new("t", "SOLIDIFY"); s.thickness = thick; s.offset = 1
    return ob


def _mat_noise_color(name, c1, c2, scale=8.0, rough=0.6, coat=0.0, bump=0.0, detail=4.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    P = nt.nodes["Principled BSDF"]; L = nt.links
    tc = nt.nodes.new("ShaderNodeTexCoord"); no = nt.nodes.new("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value = scale; no.inputs["Detail"].default_value = detail
    L.new(tc.outputs["Object"], no.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = (*c1, 1); r.color_ramp.elements[1].color = (*c2, 1)
    r.color_ramp.elements[0].position = 0.3; r.color_ramp.elements[1].position = 0.7
    L.new(no.outputs["Fac"], r.inputs[0]); L.new(r.outputs[0], P.inputs["Base Color"])
    P.inputs["Roughness"].default_value = rough
    if coat:
        P.inputs["Coat Weight"].default_value = coat; P.inputs["Coat Roughness"].default_value = 0.05
    if bump:
        b = nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = bump; b.inputs["Distance"].default_value = 0.002
        L.new(no.outputs["Fac"], b.inputs["Height"]); L.new(b.outputs[0], P.inputs["Normal"])
    m.diffuse_color = (*c1, 1)
    return m


def _mat_blocks(name, cols, scale=(1, 1), rough=0.45, coat=0.4):
    """Glossy 'magazine cover' / poster style: random colour blocks (no text)."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; L = nt.links
    P = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale[0], scale[1], 1)
    L.new(tc.outputs["UV"], mp.inputs[0])
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 2.2; vo.feature = "F1"
    try:
        vo.inputs["Randomness"].default_value = 0.8
    except Exception:
        pass
    L.new(mp.outputs[0], vo.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.interpolation = "CONSTANT"
    els = r.color_ramp.elements
    els[0].color = (*cols[0], 1); els[1].position = 1 / len(cols); els[1].color = (*cols[1], 1)
    for i, c in enumerate(cols[2:], 2):
        e = els.new(i / len(cols)); e.color = (*c, 1)
    L.new(vo.outputs["Color"], r.inputs[0])
    sep = nt.nodes.new("ShaderNodeSeparateColor"); L.new(vo.outputs["Color"], sep.inputs[0]); L.new(sep.outputs[0], r.inputs[0])
    L.new(r.outputs[0], P.inputs["Base Color"])
    P.inputs["Roughness"].default_value = rough
    P.inputs["Coat Weight"].default_value = coat; P.inputs["Coat Roughness"].default_value = 0.1
    return m


def _M():
    """Extra materials for interior sets (created once, by name)."""
    M = env.materials()
    X = {}
    X["paper_env"] = mat_simple("INT_envelope_paper", (0.78, 0.56, 0.3), 0.7, **{"Sheen Weight": 0.2})
    X["ink_red"] = mat_simple("INT_ink_red", (0.75, 0.02, 0.02), 0.4, **{"Coat Weight": 0.3})
    X["ink_dark"] = mat_simple("INT_ink_dark", (0.03, 0.03, 0.05), 0.5)
    X["mag1"] = _mat_blocks("INT_mag1", [(0.9, 0.25, 0.15), (0.95, 0.75, 0.2), (0.1, 0.45, 0.7), (0.95, 0.9, 0.8)])
    X["mag2"] = _mat_blocks("INT_mag2", [(0.1, 0.55, 0.45), (0.95, 0.92, 0.85), (0.85, 0.2, 0.45), (0.2, 0.2, 0.35)])
    X["mag3"] = _mat_blocks("INT_mag3", [(0.95, 0.85, 0.3), (0.2, 0.35, 0.75), (0.9, 0.9, 0.9), (0.6, 0.15, 0.1)])
    X["remote"] = mat_simple("INT_remote", (0.03, 0.03, 0.035), 0.35, **{"Coat Weight": 0.3})
    X["btn_red"] = mat_simple("INT_btn_red", (0.8, 0.05, 0.04), 0.3)
    X["btn_grey"] = mat_simple("INT_btn_grey", (0.35, 0.35, 0.38), 0.4)
    X["chip"] = _mat_noise_color("INT_chip", (0.95, 0.62, 0.12), (0.8, 0.4, 0.06), 30, 0.45, 0.2, 0.3)
    X["popcorn"] = _mat_noise_color("INT_popcorn", (0.98, 0.92, 0.72), (0.9, 0.72, 0.35), 40, 0.6, 0.0, 0.5)
    X["mug_red"] = mat_ceramic("INT_mug_red", (0.7, 0.07, 0.05))
    X["mug_yellow"] = mat_ceramic("INT_mug_yellow", (0.92, 0.66, 0.1))
    X["mug_teal"] = mat_ceramic("INT_mug_teal", (0.05, 0.42, 0.42))
    X["tea"] = mat_simple("INT_tea", (0.18, 0.07, 0.02), 0.05, **{"Coat Weight": 1.0, "Coat Roughness": 0.02})
    X["rug2"] = _mat_rug2()
    X["cal_paper"] = mat_simple("INT_cal_paper", (0.93, 0.91, 0.86), 0.7)
    X["cal_grid"] = mat_simple("INT_cal_grid", (0.55, 0.55, 0.6), 0.6)
    X["cal_red"] = mat_simple("INT_cal_red", (0.8, 0.02, 0.02), 0.35, **{"Coat Weight": 0.2})
    X["wire"] = mat_simple("INT_wire", (0.75, 0.75, 0.78), 0.25, 1.0)
    X["cal_pic"] = _mat_cal_picture()
    return M, X


def _mat_rug2():
    """Round-ish braided/geometric rug: concentric warm stripes via wave texture (UV radial)."""
    name = "INT_rug2"
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; L = nt.links
    P = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    gr = nt.nodes.new("ShaderNodeTexGradient"); gr.gradient_type = "QUADRATIC_SPHERE"
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (-0.5, -0.5, 0)
    mp.inputs["Scale"].default_value = (1, 1, 1)
    L.new(tc.outputs["UV"], mp.inputs[0])
    # box-distance rings: max(|u|,|v|)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L.new(mp.outputs[0], sep.inputs[0])
    ax = nt.nodes.new("ShaderNodeMath"); ax.operation = "ABSOLUTE"; L.new(sep.outputs[0], ax.inputs[0])
    ay = nt.nodes.new("ShaderNodeMath"); ay.operation = "ABSOLUTE"; L.new(sep.outputs[1], ay.inputs[0])
    mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MAXIMUM"; L.new(ax.outputs[0], mx.inputs[0]); L.new(ay.outputs[0], mx.inputs[1])
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 80; ns.inputs["Detail"].default_value = 3
    L.new(tc.outputs["UV"], ns.inputs["Vector"])
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = 0.012
    L.new(ns.outputs["Fac"], ad.inputs[0]); L.new(mx.outputs[0], ad.inputs[2])
    r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.interpolation = "CONSTANT"
    cols = [(0.62, 0.18, 0.1), (0.85, 0.62, 0.35), (0.12, 0.3, 0.35), (0.85, 0.62, 0.35), (0.75, 0.38, 0.12), (0.88, 0.78, 0.6),
            (0.62, 0.18, 0.1), (0.15, 0.12, 0.1)]
    pos = [0.0, 0.12, 0.2, 0.26, 0.32, 0.4, 0.44, 0.48]
    els = r.color_ramp.elements
    els[0].color = (*cols[0], 1); els[0].position = 0; els[1].color = (*cols[1], 1); els[1].position = pos[1]
    for p, c in zip(pos[2:], cols[2:]):
        e = els.new(p); e.color = (*c, 1)
    L.new(ad.outputs[0], r.inputs[0])
    # woven fibre: fine wave bump
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 160; wv.inputs["Distortion"].default_value = 3
    L.new(tc.outputs["UV"], wv.inputs["Vector"])
    mm = nt.nodes.new("ShaderNodeMix"); mm.data_type = "RGBA"; mm.blend_type = "MULTIPLY"; mm.inputs[0].default_value = 0.25
    L.new(r.outputs[0], mm.inputs[6]); L.new(wv.outputs["Color"], mm.inputs[7])
    L.new(mm.outputs[2], P.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.6; bp.inputs["Distance"].default_value = 0.003
    L.new(wv.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs[0], P.inputs["Normal"])
    P.inputs["Roughness"].default_value = 0.95
    P.inputs["Sheen Weight"].default_value = 0.7
    return m


def _mat_cal_picture():
    """Calendar top picture: painted landscape (sky, hills, sun) from gradients — no text."""
    name = "INT_cal_picture"
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; L = nt.links
    P = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["UV"], sep.inputs[0])
    # hill line: v < 0.35 + 0.12*sin(u*6)
    s1 = nt.nodes.new("ShaderNodeMath"); s1.operation = "MULTIPLY"; s1.inputs[1].default_value = 6.0; L.new(sep.outputs[0], s1.inputs[0])
    s2 = nt.nodes.new("ShaderNodeMath"); s2.operation = "SINE"; L.new(s1.outputs[0], s2.inputs[0])
    s3 = nt.nodes.new("ShaderNodeMath"); s3.operation = "MULTIPLY_ADD"; s3.inputs[1].default_value = 0.1; s3.inputs[2].default_value = 0.4
    L.new(s2.outputs[0], s3.inputs[0])
    lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; L.new(sep.outputs[1], lt.inputs[0]); L.new(s3.outputs[0], lt.inputs[1])
    # sky gradient
    sky = nt.nodes.new("ShaderNodeValToRGB")
    sky.color_ramp.elements[0].color = (0.98, 0.75, 0.45, 1); sky.color_ramp.elements[1].color = (0.25, 0.55, 0.9, 1)
    L.new(sep.outputs[1], sky.inputs[0])
    # sun disc
    vec = nt.nodes.new("ShaderNodeVectorMath"); vec.operation = "DISTANCE"; vec.inputs[1].default_value = (0.7, 0.68, 0)
    L.new(tc.outputs["UV"], vec.inputs[0])
    sun = nt.nodes.new("ShaderNodeMath"); sun.operation = "LESS_THAN"; sun.inputs[1].default_value = 0.1; L.new(vec.outputs["Value"], sun.inputs[0])
    m1 = nt.nodes.new("ShaderNodeMix"); m1.data_type = "RGBA"; m1.inputs[7].default_value = (1.0, 0.92, 0.55, 1)
    L.new(sun.outputs[0], m1.inputs[0]); L.new(sky.outputs[0], m1.inputs[6])
    hill = nt.nodes.new("ShaderNodeValToRGB")
    hill.color_ramp.elements[0].color = (0.1, 0.35, 0.12, 1); hill.color_ramp.elements[1].color = (0.35, 0.65, 0.2, 1)
    L.new(sep.outputs[1], hill.inputs[0])
    m2 = nt.nodes.new("ShaderNodeMix"); m2.data_type = "RGBA"
    L.new(lt.outputs[0], m2.inputs[0]); L.new(m1.outputs[2], m2.inputs[6]); L.new(hill.outputs[0], m2.inputs[7])
    L.new(m2.outputs[2], P.inputs["Base Color"])
    P.inputs["Roughness"].default_value = 0.35
    P.inputs["Coat Weight"].default_value = 0.3
    return m


# =========================================================== reusable props
def make_mug(coll, mat, loc, rot_z=0.0, name="INT_mug", fill=None, R=0.04, H=0.09):
    x, y, z = loc
    wt = 0.004
    prof = [(0.0, 0.004), (R - 0.006, 0.0), (R - 0.002, 0.002), (R, 0.008), (R + 0.001, H * 0.5), (R + 0.0015, H - 0.003),
            (R + 0.0005, H), (R - wt + 0.0005, H), (R - wt, H - 0.004), (R - wt - 0.0005, 0.012), (R - wt - 0.006, 0.008), (0.0, 0.008)]
    mug = lathe(name, prof, coll, [mat], 48, (x, y, z))
    if fill:
        lathe(name + "_fill", [(0, H - 0.02), (R - wt - 0.0003, H - 0.02), (R - wt - 0.0003, H - 0.022)], coll, [fill], 40, (x, y, z))
    pts = []
    for i in range(21):
        t = i / 20
        ang = -math.pi / 2 + math.pi * t
        pts.append((R - 0.002 + 0.025 * math.cos(ang), 0, H * 0.5 + 0.028 * math.sin(ang)))
    rot = Matrix.Rotation(rot_z, 3, "Z")
    pts = [tuple(rot @ Vector(p) + Vector((x, y, z))) for p in pts]
    tube(name + "_handle", pts, 0.0055, coll, mat, res=4, to_mesh=True)
    return mug


def make_envelope(coll, loc, rot_z=0.0, number="1", name="INT_envelope", M=None):
    """Kraft rent envelope (~0.23 x 0.11) lying flat, flap closed, big hand-drawn red number on the front (only writing)."""
    _, X = M or _M()
    w, d = 0.26, 0.14
    root = bpy.data.objects.new(name, None); coll.objects.link(root)
    root.location = loc; root.rotation_euler = (0, 0, rot_z)
    body = _sheet(name + "_body", coll, X["paper_env"], w, d, (0, 0, 0), n=8,
                  warp=lambda u, v: 0.004 * math.sin(u * math.pi) * math.sin(v * math.pi), thick=0.004)
    body.parent = root
    _bevel(body, 0.0015, 2)
    # flap (triangle) on the back is hidden; front gets a pale address-window rectangle (blank) and the number
    win = bbox(name + "_window", (0.09, 0.035, 0.0006), (0.05, -0.025, 0.0085), X["cal_paper"], coll, bevel=0.0)
    win.parent = root
    num = _text_mesh(name + "_num", number, coll, X["ink_red"], 0.12, (-0.065, 0.0, 0.0083), (0, 0, 0), extrude=0.0003)
    num.parent = root
    # hand-drawn underline + circle stroke around the number
    pts = [(-0.065 + 0.042 * math.cos(a), 0.0 + 0.055 * math.sin(a), 0.0088) for a in [i / 30 * 2 * math.pi * 1.08 + 0.4 for i in range(31)]]
    c = tube(name + "_circle", pts, 0.0012, coll, X["ink_red"], res=2)
    c.parent = root
    # little stamp square top-right (plain colour)
    st = bbox(name + "_stamp", (0.022, 0.026, 0.0006), (w / 2 - 0.02, d / 2 - 0.022, 0.0085), X["btn_red"], coll, bevel=0.0)
    st.parent = root
    return root


def make_calendar(coll, loc, rot_z=0.0, number="13", name="INT_calendar", M=None, w=0.42, h=0.62):
    """Wall calendar hung on a nail: picture page above, month grid below (blank boxes), ONE big red number circled."""
    _, X = M or _M()
    root = bpy.data.objects.new(name, None); coll.objects.link(root)
    root.location = loc; root.rotation_euler = (0, 0, rot_z)
    # calendar is modelled in local XZ, front faces local -Y
    ph = h * 0.48
    top = _sheet(name + "_pic", coll, X["cal_pic"], w, ph, (0, -0.004, h / 2 - ph / 2), rot=(math.pi / 2, 0, 0), n=4, thick=0.0008)
    top.parent = root
    bot = _sheet(name + "_grid", coll, X["cal_paper"], w, h - ph, (0, -0.003, -(ph) / 2 + 0.0), rot=(math.pi / 2, 0, 0), n=6,
                 warp=lambda u, v: -0.006 * (1 - v) ** 2, thick=0.0008)
    bot.location.z = h / 2 - ph - (h - ph) / 2
    bot.parent = root
    # back board
    bb = bbox(name + "_board", (w, 0.003, h), (0, 0.0005, 0), X["cal_paper"], coll, bevel=0.0008)
    bb.parent = root
    # spiral binding at the fold (between picture and grid) and at the top
    zt = h / 2
    for k in range(17):
        xx = -w / 2 + 0.025 + k * (w - 0.05) / 16
        pts = [(xx + 0.003 * math.sin(a), -0.004 + 0.007 * math.cos(a) - 0.0035, zt + 0.007 * math.sin(a) - 0.004) for a in [i / 12 * 2 * math.pi for i in range(13)]]
        r = tube(name + f"_ring{k}", pts, 0.0011, coll, X["wire"], res=1)
        r.parent = root
    # hook + nail
    hk = tube(name + "_hanger", [(-0.02, -0.001, zt + 0.004), (0, -0.001, zt + 0.035), (0.02, -0.001, zt + 0.004)], 0.0012, coll, X["wire"], res=1)
    hk.parent = root
    nl = lathe(name + "_nail", [(0, 0), (0.004, 0), (0.004, 0.002), (0.0015, 0.003), (0.0015, 0.012), (0, 0.012)], coll, [X["wire"]], 12)
    nl.rotation_euler = (math.pi / 2, 0, 0); nl.location = (0, 0.005, zt + 0.035); nl.parent = root
    # month grid: 7 x 5 boxes (lines only), date cells empty except the big number
    gz0, gz1 = -h / 2 + 0.02, h / 2 - ph - 0.05
    gx0, gx1 = -w / 2 + 0.02, w / 2 - 0.02
    yy = -0.0055
    # header bar (plain colour band where the month name would be - left blank)
    hb = bbox(name + "_hdr", (gx1 - gx0, 0.0006, 0.022), (0, yy - 0.0012, gz1 + 0.022), X["cal_red"], coll, bevel=0.0)
    hb.parent = root
    for i in range(8):
        xx = gx0 + i * (gx1 - gx0) / 7
        o = bbox(name + f"_vl{i}", (0.0018, 0.0006, gz1 - gz0), (xx, yy - 0.0006, (gz0 + gz1) / 2), X["cal_grid"], coll, bevel=0.0)
        o.parent = root
    for j in range(6):
        zz = gz0 + j * (gz1 - gz0) / 5
        o = bbox(name + f"_hl{j}", (gx1 - gx0, 0.0006, 0.0018), (0, yy - 0.0006, zz), X["cal_grid"], coll, bevel=0.0)
        o.parent = root
    # crossed-off days (red X strokes) before the 13th - hand drawn, no words
    cw, chh = (gx1 - gx0) / 7, (gz1 - gz0) / 5
    for k in range(9):
        ci, cj = (k + 3) % 7, 4 - (k + 3) // 7
        cx, cz = gx0 + (ci + 0.5) * cw, gz0 + (cj + 0.5) * chh
        for s in (-1, 1):
            o = tube(name + f"_x{k}{s}", [(cx - 0.3 * cw, yy - 0.0012, cz - s * 0.3 * chh), (cx + 0.3 * cw, yy - 0.0012, cz + s * 0.3 * chh)], 0.0012, coll, X["ink_red"], res=1)
            o.parent = root
    # the big red 13 sits over cell (5, row 3) area, much larger than a cell (hand-written marker style), circled
    ci, cj = 5, 2
    cx, cz = gx0 + (ci + 0.5) * cw - 0.03, gz0 + (cj + 0.5) * chh
    cx, cz = 0.0, (gz0 + gz1) / 2
    # white-out patch so the big number sits on clean paper
    wp = bbox(name + "_patch", (0.3, 0.0006, 0.2), (cx, yy - 0.0016, cz), X["cal_paper"], coll, bevel=0.0)
    wp.parent = root
    num = _text_mesh(name + "_num", number, coll, X["cal_red"], 0.2 * w / 0.42, (cx, yy - 0.0024, cz), (math.pi / 2, 0, 0), extrude=0.0004)
    num.parent = root
    pts = [(cx + 0.15 * w / 0.42 * math.cos(a), yy - 0.0026, cz + 0.095 * w / 0.42 * math.sin(a)) for a in [i / 36 * 2 * math.pi * 1.1 + 0.3 for i in range(37)]]
    c = tube(name + "_circle", pts, 0.0025, coll, X["cal_red"], res=2)
    c.parent = root
    return root


def make_camping_stove(coll=None, loc=(0, 0, 0), rot_z=0.0, scale=1.0, name="PROP_stove"):
    """Green single-burner camping stove: glossy green gas canister body with domed shoulders, brass valve block,
    burner head with flame ports, 4 folding pot-support arms (grate), black control knob + wire valve handle,
    3 fold-out stabiliser feet.  ~0.24 m tall at scale 1.  Returns the root EMPTY (origin = bottom centre)."""
    coll = coll or bpy.context.scene.collection
    green = mat_simple("PROP_stove_green", (0.04, 0.38, 0.1), 0.22, **{"Coat Weight": 0.8, "Coat Roughness": 0.06})
    green_dk = mat_simple("PROP_stove_green_dark", (0.02, 0.16, 0.05), 0.4, **{"Coat Weight": 0.4})
    steel = mat_simple("PROP_stove_steel", (0.78, 0.78, 0.8), 0.22, 1.0)
    steel_dk = mat_simple("PROP_stove_steel_dark", (0.2, 0.2, 0.22), 0.35, 1.0)
    brass = mat_simple("PROP_stove_brass", (0.85, 0.6, 0.25), 0.25, 1.0)
    black = mat_simple("PROP_stove_black", (0.02, 0.02, 0.02), 0.4, **{"Coat Weight": 0.3})
    white = mat_simple("PROP_stove_band", (0.92, 0.9, 0.84), 0.35, **{"Coat Weight": 0.5})
    root = bpy.data.objects.new(name, None); coll.objects.link(root)
    parts = []
    R = 0.062
    # canister: lathe with rim at bottom, straight wall, domed shoulder, neck
    prof = [(0, 0.0), (R - 0.01, 0.0), (R - 0.004, 0.003), (R - 0.002, 0.008), (R, 0.012), (R, 0.044), (R, 0.046), (R, 0.069), (R, 0.071), (R, 0.1), (R - 0.006, 0.118), (R - 0.02, 0.13),
            (0.025, 0.137), (0.017, 0.139), (0.0165, 0.146), (0.0, 0.146)]
    def band_mi(c):
        return 1 if 0.047 < c.z < 0.068 and math.hypot(c.x, c.y) > R - 0.002 else 0
    can = lathe(name + "_canister", prof, coll, [green, white], 64, mi_func=band_mi)
    parts.append(can)
    lathe(name + "_crimp", [(R - 0.0005, 0.097), (R + 0.0022, 0.099), (R + 0.0022, 0.103), (R - 0.0005, 0.105)], coll, [steel], 64)
    parts.append(bpy.data.objects[name + "_crimp"])
    # valve block (brass) + connector collar
    v = lathe(name + "_valve", [(0, 0.146), (0.021, 0.146), (0.022, 0.15), (0.02, 0.165), (0.014, 0.168), (0.014, 0.18), (0.018, 0.183),
                                (0.018, 0.19), (0.0, 0.19)], coll, [brass], 40)
    parts.append(v)
    # burner tube + burner head with flame ports (ring of small dark slots)
    bh = lathe(name + "_burner", [(0, 0.19), (0.008, 0.19), (0.008, 0.205), (0.022, 0.21), (0.03, 0.215), (0.031, 0.222), (0.028, 0.226),
                                  (0.012, 0.226), (0.012, 0.23), (0.0, 0.23)], coll, [steel], 48)
    parts.append(bh)
    mb = MB()
    for k in range(20):
        a = k / 20 * 2 * math.pi
        mb.box((0.0025, 0.006, 0.0025), loc=(0.0305 * math.cos(a), 0.0305 * math.sin(a), 0.2195), rot=(0, 0, a + math.pi / 2))
    parts.append(mb.obj(name + "_ports", coll, [black]))
    lathe(name + "_cap", [(0, 0.23), (0.016, 0.23), (0.018, 0.233), (0.016, 0.236), (0, 0.236)], coll, [steel_dk], 32)
    parts.append(bpy.data.objects[name + "_cap"])
    # pot supports: 4 serrated arms (zig-zag top), hinged on a ring under the burner
    lathe(name + "_supring", [(0.024, 0.196), (0.036, 0.196), (0.036, 0.2), (0.024, 0.2)], coll, [steel_dk], 40)
    parts.append(bpy.data.objects[name + "_supring"])
    for k in range(4):
        a = k / 4 * 2 * math.pi + math.pi / 4
        ca, sa = math.cos(a), math.sin(a)
        pts = [(0.034, 0.198), (0.055, 0.205), (0.07, 0.232), (0.075, 0.24)]
        teeth = [(0.075 - 0.009 * i, 0.24 + (0.004 if i % 2 else 0.0)) for i in range(5)]
        prof = pts + teeth
        p3 = [(r * ca, r * sa, z) for r, z in prof]
        parts.append(tube(name + f"_arm{k}", p3, 0.0022, coll, steel, res=2, to_mesh=True))
    # control: wire valve handle loop + black knob on a side spindle
    sp = lathe(name + "_spindle", [(0, 0), (0.005, 0), (0.005, 0.03), (0, 0.03)], coll, [brass], 16)
    sp.rotation_euler = (0, math.pi / 2, 0); sp.location = (0.018, 0, 0.172)
    parts.append(sp)
    kn = lathe(name + "_knob", [(0, 0), (0.014, 0), (0.016, 0.003), (0.016, 0.015), (0.013, 0.02), (0, 0.021)], coll, [black], 24)
    kn.rotation_euler = (0, math.pi / 2, 0); kn.location = (0.045, 0, 0.172)
    parts.append(kn)
    mb = MB()
    for k in range(10):
        a = k / 10 * 2 * math.pi
        mb.box((0.012, 0.003, 0.003), loc=(0.004, 0.0165 * math.cos(a), 0.0165 * math.sin(a)), rot=(a, 0, 0))
    g = mb.obj(name + "_knurl", coll, [black], loc=(0.055, 0, 0.172))
    parts.append(g)
    wh = tube(name + "_wirehandle", [(-0.016, 0.0, 0.175), (-0.03, 0.0, 0.18), (-0.05, 0.008, 0.183), (-0.058, 0.0, 0.183), (-0.05, -0.008, 0.183),
                                     (-0.03, 0.0, 0.18)], 0.0018, coll, steel, res=2, to_mesh=True)
    parts.append(wh)
    # igniter button (red) on the valve
    ig = lathe(name + "_igniter", [(0, 0), (0.006, 0), (0.006, 0.01), (0.004, 0.012), (0, 0.012)], coll,
               [mat_simple("PROP_stove_red", (0.75, 0.04, 0.03), 0.3, **{"Coat Weight": 0.5})], 16)
    ig.rotation_euler = (math.pi / 2, 0, 0); ig.location = (0, -0.018, 0.165)
    parts.append(ig)
    # stabiliser feet: 3 plastic legs clipped under the canister
    for k in range(3):
        a = k / 3 * 2 * math.pi + 0.5
        o = bbox(name + f"_foot{k}", (0.085, 0.018, 0.008), (math.cos(a) * 0.062, math.sin(a) * 0.062, 0.004), green_dk, coll,
                 rot=(0, 0, a), bevel=0.003)
        parts.append(o)
    # embossed decorative stripes on the canister (no text): two thin raised bands
    for zz in (0.035, 0.08):
        lathe(name + f"_strip{zz}", [(R - 0.0005, zz), (R + 0.0008, zz + 0.001), (R + 0.0008, zz + 0.003), (R - 0.0005, zz + 0.004)], coll, [green_dk], 64)
        parts.append(bpy.data.objects[name + f"_strip{zz}"])
    for p in parts:
        p.parent = root
        _link(p, coll)
    root.location = loc; root.rotation_euler = (0, 0, rot_z); root.scale = (scale, scale, scale)
    return root


def make_tumbleweed(coll=None, loc=(0, 0, 0), radius=0.22, seed=7, name="PROP_tumbleweed"):
    """Tangled ball of dry, thin, curving branches (bevel curves) - sun-bleached tan/grey. Origin = centre.
    Returns the root object (a single joined mesh)."""
    coll = coll or bpy.context.scene.collection
    r = random.Random(seed)
    m1 = _mat_noise_color("PROP_tumble_wood", (0.36, 0.24, 0.12), (0.62, 0.47, 0.27), 25, 0.75, 0.0, 0.4)
    m2 = _mat_noise_color("PROP_tumble_wood_dk", (0.2, 0.12, 0.06), (0.34, 0.22, 0.11), 25, 0.8, 0.0, 0.4)
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 1.0; cu.bevel_resolution = 1
    cu.use_fill_caps = True
    cu.bevel_mode = "ROUND"
    def add(pts, rad, mi):
        sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
        for i, (p, c) in enumerate(zip(sp.points, pts)):
            p.co = (c[0], c[1], c[2], 1)
            p.radius = rad * (1 - 0.7 * i / max(1, len(pts) - 1))
        sp.material_index = mi
    def rnd_dir():
        while True:
            v = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1)))
            if 0.1 < v.length <= 1:
                return v.normalized()
    # main arcs: great-circle-ish wiggly loops on/inside the sphere surface
    squash = Vector((1.0, r.uniform(0.85, 1.1), 0.88))
    for k in range(95):
        axis = rnd_dir(); start = rnd_dir()
        start = (start - axis * start.dot(axis)).normalized()
        span = r.uniform(1.2, 3.6)
        n = 14
        rr = radius * r.uniform(0.6, 1.0)
        pts = []
        for i in range(n):
            a = span * i / (n - 1)
            q = Matrix.Rotation(a, 3, axis) @ start
            jitter = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))) * radius * 0.06
            pp = q * rr * (1 + 0.15 * math.sin(i * 1.3 + k) + 0.1 * math.sin(i * 3.1 + 2 * k)) + jitter
            pts.append(Vector((pp.x * squash.x, pp.y * squash.y, pp.z * squash.z)))
        add(pts, r.uniform(0.0018, 0.0048), 0 if r.random() < 0.65 else 1)
        # twigs branching off
        for _ in range(r.randint(1, 3)):
            i0 = r.randint(1, n - 2)
            p0 = pts[i0]
            d = (rnd_dir() * 0.6 + p0.normalized() * 0.4).normalized()
            tw = [p0 + d * radius * 0.08 * j + Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))) * radius * 0.02 * j for j in range(4)]
            add(tw, r.uniform(0.0012, 0.002), 0)
    # inner tangle
    for k in range(25):
        p = rnd_dir() * radius * r.uniform(0.1, 0.5)
        pts = [p]
        d = rnd_dir()
        for i in range(8):
            d = (d + rnd_dir() * 0.6).normalized()
            p = p + d * radius * 0.15
            if p.length > radius:
                p = p.normalized() * radius
            pts.append(p.copy())
        add(pts, r.uniform(0.002, 0.0035), 1)
    ob = bpy.data.objects.new(name, cu)
    coll.objects.link(ob)
    cu.materials.append(m1); cu.materials.append(m2)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)
    _smooth(me)
    ob = _obj(name, me, coll, loc)
    return ob


# =========================================================== living room pieces
COFFEE = (0.32, -1.62)   # coffee table centre for shots 2/9/10


def _coffee_table_area(C, M, X, envelope=False, offset=(0.0, 0.0)):
    """Coffee table with rich clutter + rug under it, centre of the room in front of the desk."""
    cx, cy = COFFEE[0] + offset[0], COFFEE[1] + offset[1]
    # rug (rectangular, woven, concentric border pattern)
    rug = _sheet("INT_rug2", C, X["rug2"], 1.9, 1.35, (cx + 0.05, cy - 0.05, 0.0012), rot=(0, 0, -0.04), n=24,
                 warp=lambda u, v: 0.0, thick=0.007)
    _bevel(rug, 0.003, 2, angle=60)
    # fringe on short sides
    mb = MB()
    for side in (-1, 1):
        for i in range(48):
            fy = -0.65 + i * 1.3 / 47
            mb.box((0.05, 0.006, 0.003), loc=(side * (0.95 + 0.024), fy, 0.0015))
    mb.obj("INT_rug2_fringe", C, [M["ceramic_white"]], loc=(cx + 0.05, cy - 0.05, 0.0012), rot=(0, 0, -0.04))
    # table: walnut-stained solid wood, rounded top, lower shelf with board-game box + books, tapered legs
    TW, TD, TH = 1.15, 0.6, 0.42
    walnut = env.mat_pbr("INT_walnut", os.path.join(env.EA, "dl", "oak_veneer_01"), 1.6, "Object", tint=(0.75, 0.42, 0.2), tint_fac=0.75,
                         rough_mul=0.5, rough_add=0.05, nor_str=0.4, coat=0.35, rot=(0, 0, math.pi / 2), hsv=(0.5, 1.2, 0.8))
    top = bbox("INT_ctable_top", (TW, TD, 0.045), (cx, cy, TH - 0.0225), walnut, C, bevel=0.012, segs=4, bake=True)
    bbox("INT_ctable_apron", (TW - 0.12, TD - 0.12, 0.07), (cx, cy, TH - 0.08), walnut, C, bevel=0.004, bake=True)
    bbox("INT_ctable_shelf", (TW - 0.14, TD - 0.12, 0.025), (cx, cy, 0.12), walnut, C, bevel=0.005, bake=True)
    for sx_ in (-1, 1):
        for sy_ in (-1, 1):
            lx, ly = cx + sx_ * (TW / 2 - 0.07), cy + sy_ * (TD / 2 - 0.07)
            lathe(f"INT_ctable_leg{sx_}{sy_}", [(0, 0), (0.017, 0), (0.019, 0.01), (0.026, TH - 0.06), (0.028, TH - 0.045), (0, TH - 0.045)], C, [walnut], 24, (lx, ly, 0.0))
    # stuff on the lower shelf
    bx = bbox("INT_boardgame", (0.36, 0.26, 0.06), (cx - 0.2, cy + 0.02, 0.1325 + 0.03), X["mag2"], C, rot=(0, 0, 0.06), bevel=0.003)
    _uv_planar(bx, ("x", "y"), (0.36, 0.26))
    rr_ = random.Random(8)
    for i in range(3):
        env.book(C, M, (0.24, 0.17, 0.03), (cx + 0.22, cy, 0.1325 + 0.015 + i * 0.031), (0, 0, 0.15 * i - 0.1), rr_, flat=True)
    tz = TH
    # props on top (table top spans x cx-0.6..cx+0.6, y cy-0.3..cy+0.3)
    r = random.Random(11)
    # stack of magazines (left), fanned
    for i, (mat, rz) in enumerate([(X["mag1"], 0.15), (X["mag2"], -0.2), (X["mag3"], 0.42)]):
        mg = _sheet(f"INT_mag{i}", C, mat, 0.21, 0.28, (cx - 0.36 + 0.03 * i, cy + 0.02 - 0.02 * i, tz + 0.0005 + i * 0.0045), (0, 0, rz + math.pi / 2), n=3,
                    thick=0.004)
        _bevel(mg, 0.001, 1)
    # remote control
    rc = bbox("INT_remote", (0.05, 0.19, 0.018), (cx + 0.05, cy + 0.17, tz + 0.009), X["remote"], C, rot=(0, 0, 0.5), bevel=0.007, segs=4)
    for k in range(12):
        bx, by = (k % 3 - 1) * 0.013, 0.05 - (k // 3) * 0.022
        p = Matrix.Rotation(0.5, 3, "Z") @ Vector((bx, by, 0))
        bbox(f"INT_remote_btn{k}", (0.008, 0.008, 0.004), (cx + 0.05 + p.x, cy + 0.17 + p.y, tz + 0.019), X["btn_red"] if k == 0 else X["btn_grey"], C,
             rot=(0, 0, 0.5), bevel=0.0015, segs=2)
    # snack bowl with chips
    bowl = env.import_asset("wooden_bowl_01", C, (cx + 0.3, cy - 0.06, tz), 0.0, 0.85, "INT_snackbowl")
    for k in range(34):
        a = r.uniform(0, 2 * math.pi); rr = r.uniform(0, 0.09)
        mb = MB()
        mb.sphere(0.022, scale=(1, 0.8, 0.12), segs=10, rings=6)
        for vv in mb.bm.verts:
            vv.co.z += 0.008 * (vv.co.x / 0.022) ** 2
        mb.obj(f"INT_chip{k}", C, [X["chip"]], smooth=True, loc=(cx + 0.3 + rr * math.cos(a), cy - 0.06 + rr * math.sin(a), tz + 0.035 + (0.09 - rr) * 0.35 + r.uniform(0, 0.012)),
               rot=(r.uniform(-0.6, 0.6), r.uniform(-0.6, 0.6), r.uniform(0, 3)))
    # crumbs/spilled chips on the table
    for k in range(4):
        mb = MB(); mb.sphere(0.02, scale=(1, 0.8, 0.12), segs=10, rings=6)
        mb.obj(f"INT_chip_spill{k}", C, [X["chip"]], smooth=True, loc=(cx + 0.18 + r.uniform(-0.05, 0.05), cy - 0.2 + r.uniform(-0.04, 0.04), tz + 0.003), rot=(0, 0, r.uniform(0, 3)))
    # mugs
    make_mug(C, X["mug_red"], (cx - 0.12, cy + 0.2, tz), 2.2, "INT_mug_a", X["tea"])
    make_mug(C, X["mug_yellow"], (cx + 0.47, cy + 0.17, tz), 0.6, "INT_mug_b", X["tea"])
    # coaster
    lathe("INT_coaster", [(0, 0), (0.05, 0), (0.052, 0.003), (0, 0.004)], C, [M["cork"]], 32, (cx - 0.2, cy + 0.2, tz))
    # soda can lying on its side by the bowl
    can = lathe("INT_can", [(0, 0), (0.028, 0), (0.033, 0.01), (0.033, 0.11), (0.027, 0.122), (0.0, 0.122)], C, [M["can_green"]], 32, (0, 0, 0))
    can.rotation_euler = (math.pi / 2, 0, 1.1); can.location = (cx + 0.5, cy - 0.2, tz + 0.033)
    if envelope:
        make_envelope(C, (cx + 0.02, cy - 0.12, tz + 0.0005), 0.08, "1", "INT_rent_envelope")
    return tz


def _living_polish(C, M, X):
    """Extra detail for the front half of the room that the wide camera sees (left wall, right wall, floor)."""
    x0, x1 = env.ROOM["x0"], env.ROOM["x1"]
    # floor continues toward the doorway/camera (room is open at y=-3.2)
    bm = bmesh.new(); uv = bm.loops.layers.uv.new()
    f = bm.faces.new([bm.verts.new(v) for v in [(x0, -8.0, 0), (x1, -8.0, 0), (x1, env.ROOM["y_front"], 0), (x0, env.ROOM["y_front"], 0)]])
    for l in f.loops:
        l[uv].uv = (l.vert.co.y / 1.6, l.vert.co.x / 1.6)
    me = bpy.data.meshes.new("INT_floor_ext"); bm.to_mesh(me); bm.free()
    _obj("INT_floor_ext", me, C).data.materials.append(M["floor"])
    r = random.Random(3)
    # floating wall shelf on the left wall with plants, books, jar, small frame
    sz = 1.55
    SY = -0.6
    bbox("INT_shelf_L", (0.22, 0.85, 0.03), (x0 + 0.11, SY, sz), M["desk_wood"], C, bevel=0.003)
    for k, yy in enumerate((SY - 0.32, SY + 0.32)):
        bbox(f"INT_shelf_L_bracket{k}", (0.16, 0.015, 0.1), (x0 + 0.08, yy, sz - 0.065), M["black_metal"], C, bevel=0.002)
    env.import_asset("potted_plant_04", C, (x0 + 0.12, SY - 0.3, sz + 0.015), 0.4, 0.8, "INT_shelf_plant")
    for i in range(6):
        bh = 0.2 + 0.04 * r.random()
        env.book(C, M, (0.17, 0.03 + 0.01 * r.random(), bh), (x0 + 0.11, SY - 0.05 + i * 0.038, sz + 0.015 + bh / 2), (0, 0, 0), r)
    lathe("INT_jar", [(0, 0), (0.04, 0), (0.045, 0.01), (0.045, 0.12), (0.035, 0.13), (0.035, 0.145), (0, 0.145)], C, [M["glass"]], 32, (x0 + 0.11, SY + 0.3, sz + 0.015))
    # vines trailing from the shelf plant
    try:
        env.vines(C, M, Vector((x0 + 0.14, SY - 0.3, sz + 0.05)), r)
    except Exception:
        pass
    # cork board with pinned photos / notes (colour blocks only, no writing) on the left wall
    by, bz = -1.0, 1.5
    bbox("INT_cork_frame", (0.025, 0.62, 0.44), (x0 + 0.0125, by, bz), M["wood_dark"], C, bevel=0.004)
    bbox("INT_cork", (0.012, 0.56, 0.38), (x0 + 0.026, by, bz), env.mat_simple("INT_corkboard", (0.6, 0.4, 0.2), 0.95), C, bevel=0.0)
    pin_cols = [X["mag1"], X["mag3"], X["cal_pic"], M["sticky_yellow"], M["sticky_pink"], X["mag2"], M["sticky_yellow"]]
    for k in range(7):
        w_, h_ = r.uniform(0.08, 0.14), r.uniform(0.07, 0.12)
        yy, zz = by - 0.22 + (k % 4) * 0.145 + r.uniform(-0.02, 0.02), bz + 0.09 - (k // 4) * 0.17 + r.uniform(-0.02, 0.02)
        o = bbox(f"INT_pinned{k}", (0.002, w_, h_), (x0 + 0.034, yy, zz), pin_cols[k], C, rot=(r.uniform(-0.12, 0.12), 0, 0), bevel=0.0)
        _uv_planar(o, ("y", "z"), (w_, h_))
        lathe(f"INT_pin{k}", [(0, 0), (0.007, 0), (0.007, 0.006), (0, 0.008)], C, [X["btn_red"] if k % 2 else M["pencil_blue"]], 12).matrix_world = \
            Matrix.Translation((x0 + 0.036, yy, zz + h_ / 2 - 0.015)) @ Matrix.Rotation(math.pi / 2, 4, "Y")
    # light switch + thermostat near the front of the left wall
    bbox("INT_switchL", (0.01, 0.07, 0.11), (x0 + 0.005, -2.6, 1.2), M["trim"], C, bevel=0.003)
    bbox("INT_switchL_rocker", (0.012, 0.02, 0.035), (x0 + 0.01, -2.6, 1.2), M["trim"], C, bevel=0.002)
    # coat hooks + hanging jacket/bag by the door (right wall, front)
    dy = -2.3
    bbox("INT_hookrail", (0.03, 0.6, 0.08), (x1 - 0.015, dy + 0.95, 1.65), M["desk_wood"], C, bevel=0.004)
    for k in range(4):
        tube(f"INT_hook{k}", [(x1 - 0.03, dy + 0.72 + k * 0.15, 1.65), (x1 - 0.08, dy + 0.72 + k * 0.15, 1.64), (x1 - 0.09, dy + 0.72 + k * 0.15, 1.68)], 0.006, C, M["brass"], res=2)
    for k, (mat, yy, ln) in enumerate([(M["cloth_green"], dy + 0.72, 0.7), (M["knit_mustard"], dy + 1.02, 0.5)]):
        bm = bmesh.new(); n, m_ = 8, 10; g = []
        for j in range(m_ + 1):
            row = []
            for i in range(n + 1):
                u, v = i / n, j / m_
                row.append(bm.verts.new((x1 - 0.09 - 0.07 * math.sin(u * math.pi) * (0.3 + v), yy + (u - 0.5) * (0.12 + 0.3 * v), 1.68 - v * ln + 0.02 * math.sin(u * 7 + k))))
            g.append(row)
        for j in range(m_):
            for i in range(n):
                bm.faces.new((g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]))
        me = bpy.data.meshes.new("INT_coat"); bm.to_mesh(me); bm.free(); _smooth(me)
        ob = _obj(f"INT_coat{k}", me, C); ob.data.materials.append(mat)
        so = ob.modifiers.new("t", "SOLIDIFY"); so.thickness = 0.01
        ob.modifiers.new("s", "SUBSURF").levels = 1
    # shoe rack / door mat
    mat = _sheet("INT_doormat", C, mat_fabric("INT_doormat_coir", (0.42, 0.26, 0.12), 0.95, 0.3, 1.0, 30.0), 0.5, 0.8, (x1 - 0.3, dy, 0.0015), n=2, thick=0.012)
    # floor clutter in front of the coffee table: game controller, slippers
    env.import_asset("gamepad", C, (COFFEE[0] - 0.75, COFFEE[1] - 0.5, 0.0), 2.4, 0.42, "INT_floor_gamepad")
    for k in range(2):
        mb = MB(); mb.sphere(0.5, scale=(0.26, 0.1, 0.06), segs=20, rings=10)
        for v in mb.bm.verts:
            if v.co.z < 0:
                v.co.z *= 0.2
        mb.obj(f"INT_slipper{k}", C, [M["cloth_grey"]], smooth=True, loc=(COFFEE[0] + 0.95 + 0.08 * k, COFFEE[1] - 0.65 + 0.06 * k, 0.003), rot=(0, 0, 1.2 + 0.3 * k))
    # foreground floor clutter toward the doorway: pouf (shot 2 only), books, magazine
    mb = MB(); mb.sphere(0.5, scale=(0.5, 0.5, 0.16), segs=32, rings=12)
    for v in mb.bm.verts:  # tufted square-ish floor pouf
        v.co.x *= 1 + 0.25 * abs(v.co.y) * 2; v.co.y *= 1 + 0.25 * abs(v.co.x) * 2
        if abs(v.co.z) > 0.05 and math.hypot(v.co.x, v.co.y) < 0.05:
            v.co.z *= 0.6
    mb.obj("INT_floor_cushion", C, [M["knit_mustard"]], smooth=True, loc=(-0.12, -2.6, 0.075), rot=(0.05, 0.06, 0.4)).modifiers.new("s", "SUBSURF").levels = 1
    rb = random.Random(9)
    for i in range(2):
        env.book(C, M, (0.26, 0.19, 0.035), (0.92, -2.7, 0.018 + i * 0.036), (0, 0, 0.3 + 0.25 * i), rb, flat=True)
    _sheet("INT_floor_mag", C, X["mag1"], 0.21, 0.28, (0.62, -2.95, 0.002), (0, 0, 1.2), n=3, thick=0.003)
    # wall art cluster on the right wall above the console (blank frames with abstract art)
    for k, (yy, zz, w, h) in enumerate([(-0.25, 2.0, 0.3, 0.38), (-0.85, 2.05, 0.38, 0.28)]):
        before = set(C.objects)
        env.wall_picture(C, M, (0, 0, 0), w, h)
        for o in [o for o in C.objects if o not in before]:
            o.name = f"INT_rpic{k}_" + o.name
            o.matrix_world = Matrix.Translation((x1, yy, zz)) @ Matrix.Rotation(-math.pi / 2, 4, "Z") @ o.matrix_world
        art = bbox(f"INT_rpic{k}_art2", (0.003, w - 0.1, h - 0.1), (x1 - 0.018, yy, zz), [X["mag2"], X["mag1"]][k], C, bevel=0.0)
        _uv_planar(art, ("y", "z"), (w - 0.1, h - 0.1))


def _living_lights(name, extra=()):
    L = _lights_coll(name)
    _world(0.45)
    out = []
    s = _light(L, f"{name}_Sun", "SUN", 4.0, (0, 0, 5), color=(1.0, 0.92, 0.8))
    s.rotation_euler = (math.radians(-55), 0, math.radians(200)); out.append(s)
    for args in extra:
        out.append(_light(L, *args))
    return [o.name for o in out]


def _hide_desk_chair(hide_chair=False):
    if hide_chair and "ENV_CHAIR" in bpy.data.collections:
        for o in bpy.data.collections["ENV_CHAIR"].all_objects:
            o.hide_render = True


# =========================================================== sets
def set_living_wide(shot=2):
    """Shots 2 and 9: the living room wide from the front doorway, coffee table centre."""
    M, X = _M()
    _ensure_env()
    C = _set_coll(f"LIVING_WIDE_{shot}")
    _coffee_table_area(C, M, X, envelope=(shot == 2), offset=(0.0, 0.0) if shot == 2 else (0.55, 0.05))
    _living_polish(C, M, X)
    cx, cy = COFFEE
    if shot == 9:
        # calendar on the left wall, in front of the beanbag corner
        make_calendar(C, (env.ROOM["x0"] + 0.012, -2.0, 1.42), math.pi / 2, "13", "INT_wall_calendar", w=0.5, h=0.74)
        for nm in ("INT_floor_cushion",):
            if nm in bpy.data.objects:
                bpy.data.objects.remove(bpy.data.objects[nm])
        bb = bpy.data.objects.get("ENV_beanbag")
        if bb:
            bb.location = (-1.1, -2.85, bb.location.z)
        # wall gallery around the calendar + tall plant in the front corner
        for k, (yy, zz, w_, h_) in enumerate([(-2.75, 1.62, 0.36, 0.46), (-2.62, 2.12, 0.26, 0.2), (-1.35, 2.05, 0.3, 0.22)]):
            before = set(C.objects)
            env.wall_picture(C, M, (0, 0, 0), w_, h_)
            for o in [o for o in C.objects if o not in before]:
                o.name = f"INT_lpic{k}_" + o.name
                o.matrix_world = Matrix.Translation((env.ROOM["x0"], yy, zz)) @ Matrix.Rotation(math.pi / 2, 4, "Z") @ o.matrix_world
            art = bbox(f"INT_lpic{k}_art2", (0.003, w_ - 0.1, h_ - 0.1), (env.ROOM["x0"] + 0.018, yy, zz), [X["mag3"], X["cal_pic"], X["mag1"]][k], C, bevel=0.0)
            _uv_planar(art, ("y", "z"), (w_ - 0.1, h_ - 0.1))
        env.import_asset("potted_plant_02", C, (-1.42, -3.35, 0), 0.7, 0.85, "INT_corner_plant")
    if shot == 2:
        cam = {"pos": (0.78, -5.0, 1.7), "look": (0.22, -1.0, 0.72), "fov_y_deg": 58}
    else:
        cam = {"pos": (2.05, -3.15, 1.62), "look": (-1.7, -1.45, 0.95), "fov_y_deg": 60}
    if shot == 2:
        marks = {"A_left": (cx - 0.78, cy + 0.32, 0.0, 65.0), "B_left": (cx - 0.85, cy - 0.45, 0.0, 40.0), "HERO_right": (cx + 0.85, cy - 0.1, 0.0, -70.0)}
    else:
        marks = {"A_calendar": (-1.12, -2.55, 0.0, 75.0), "B_calendar": (-1.3, -1.5, 0.0, 100.0), "HERO": (0.1, -1.72, 0.0, 60.0)}
    lights = _living_lights(f"living_wide_{shot}", [
        (f"lw{shot}_Fill", "AREA", 110, (0.9, -3.6, 2.2), (0.1, -1.2, 1.0), 2.5, (1.0, 0.95, 0.9)),
        (f"lw{shot}_Key", "AREA", 120, (2.0, -2.6, 2.4), (0.2, -1.5, 1.1), 1.2, (1.0, 0.9, 0.78)),
        (f"lw{shot}_Room", "AREA", 60, (0.3, -1.4, 2.55), None, 3.0, (1.0, 0.9, 0.8)),
        (f"lw{shot}_Back", "AREA", 70, (0.3, 0.8, 2.55), None, 3.0, (1.0, 0.92, 0.85)),
    ])
    return {"camera": cam, "marks": marks, "lights": lights}


def set_living_closeup_a():
    """Shot 3: low camera looking slightly up at roommate A standing in the living room (room blurred behind)."""
    M, X = _M()
    _ensure_env()
    C = _set_coll("LIVING_CLOSEUP_A")
    _coffee_table_area(C, M, X, envelope=True)
    _living_polish(C, M, X)
    a = (-0.45, -1.35, 0.0, 0.0)
    cam = {"pos": (-0.28, -2.65, 0.78), "look": (-0.45, -1.35, 1.0), "fov_y_deg": 44,
           "focus": (-0.45, -1.35, 1.25), "fstop": 2.0}  # optional DOF hint: background room should blur
    lights = _living_lights("living_closeup_a", [
        ("lca_Key", "AREA", 110, (0.8, -2.6, 2.0), (-0.45, -1.35, 1.2), 1.2, (1.0, 0.92, 0.82)),
        ("lca_Fill", "AREA", 60, (-1.3, -2.8, 1.4), (-0.45, -1.35, 1.1), 1.5, (1.0, 0.96, 0.92)),
        ("lca_Rim", "AREA", 90, (-0.6, -0.3, 2.3), (-0.45, -1.35, 1.3), 1.0, (1.0, 0.85, 0.65)),
        ("lca_Room", "AREA", 70, (0.3, 0.8, 2.55), None, 3.0, (1.0, 0.92, 0.85)),
    ])
    return {"camera": cam, "marks": {"A": a}, "lights": lights}


def set_floor_topdown():
    """Shot 10: living-room floor from straight above over HERO's head; laminate + rug edge, tumbleweed prop."""
    M, X = _M()
    _ensure_env()
    C = _set_coll("FLOOR_TOPDOWN")
    _coffee_table_area(C, M, X, envelope=False)
    _living_polish(C, M, X)
    hx, hy = 0.55, -2.62
    make_tumbleweed(C, (hx - 0.42, hy + 0.12, 0.19), 0.19, 7, "PROP_tumbleweed")
    # a little floor life: odd sock, paper ball, coin, dust
    mb = MB(); mb.sphere(0.5, scale=(0.22, 0.08, 0.03), segs=20, rings=10)
    mb.obj("INT_sock", C, [M["cloth_red"]], smooth=True, loc=(hx + 0.5, hy - 0.75, 0.012), rot=(0, 0, 0.7))
    mb = MB(); mb.sphere(0.03, segs=12, rings=8)
    rr_ = random.Random(4)
    for v in mb.bm.verts:
        v.co *= rr_.uniform(0.75, 1.2)
    mb.obj("INT_floor_paperball", C, [M["paper_white"]], loc=(hx - 0.45, hy - 0.85, 0.026))
    lathe("INT_coin", [(0, 0), (0.012, 0), (0.012, 0.002), (0, 0.002)], C, [M["brass"]], 24, (hx + 0.38, hy + 0.55, 0.0))
    # camera sits above the ceiling: ceiling/crown/pendant are hidden from camera rays only (still bounce light)
    for o in bpy.data.objects:
        if o.name.startswith(("ENV_ceiling", "ENV_crown", "ENV_pendant")):
            o.visible_camera = False
    cam = {"pos": (hx, hy - 0.02, 3.6), "look": (hx, hy, 0.0), "fov_y_deg": 38}
    marks = {"HERO": (hx, hy, 0.0, 0.0), "tumble_a": (hx - 0.42, hy + 0.12, 0.0, 0.0), "tumble_b": (hx + 0.47, hy - 0.08, 0.0, 0.0)}
    lights = _living_lights("floor_topdown", [
        ("ftd_Key", "AREA", 300, (hx + 1.2, hy - 0.8, 2.5), (hx, hy, 0.0), 1.5, (1.0, 0.9, 0.78)),
        ("ftd_Fill", "AREA", 160, (hx - 1.0, hy + 0.5, 2.5), (hx, hy, 0.0), 2.0, (1.0, 0.96, 0.92)),
    ])
    return {"camera": cam, "marks": marks, "lights": lights}


# =========================================================== kitchen
def _mat_tiles(name, c_tile, c_grout, scale=(13.0, 26.0), rough=0.08, accent=None):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; L = nt.links
    P = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mpp = nt.nodes.new("ShaderNodeMapping"); mpp.inputs["Rotation"].default_value = (-math.pi / 2, 0, 0)
    nt.links.new(tc.outputs["Object"], mpp.inputs[0])
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Color1"].default_value = (*c_tile, 1); br.inputs["Color2"].default_value = (*[c * 0.93 for c in c_tile], 1)
    br.inputs["Mortar"].default_value = (*c_grout, 1)
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.012
    br.inputs["Brick Width"].default_value = 1.0 / scale[0] * 2
    br.inputs["Row Height"].default_value = 1.0 / scale[1] * 2
    br.inputs["Mortar Smooth"].default_value = 0.3
    L.new(mpp.outputs[0], br.inputs["Vector"])
    # subtle per-tile colour variation via noise
    no = nt.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 3.0
    L.new(tc.outputs["Object"], no.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "OVERLAY"; mx.inputs[0].default_value = 0.12
    L.new(br.outputs["Color"], mx.inputs[6]); L.new(no.outputs["Color"], mx.inputs[7])
    L.new(mx.outputs[2], P.inputs["Base Color"])
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs[3].default_value = 0.8; rr.inputs[4].default_value = rough
    L.new(br.outputs["Fac"], rr.inputs[0]); L.new(rr.outputs[0], P.inputs["Roughness"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.5; bp.inputs["Distance"].default_value = 0.002
    bp.invert = True
    L.new(br.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs[0], P.inputs["Normal"])
    P.inputs["Coat Weight"].default_value = 0.3; P.inputs["Coat Roughness"].default_value = 0.05
    return m


def _mat_checker_floor(name="INT_kitchen_floor"):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; L = nt.links
    P = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ck = nt.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = 3.3
    ck.inputs["Color1"].default_value = (0.82, 0.74, 0.6, 1); ck.inputs["Color2"].default_value = (0.55, 0.2, 0.12, 1)
    L.new(tc.outputs["Object"], ck.inputs["Vector"])
    br = nt.nodes.new("ShaderNodeTexBrick"); br.offset = 0.0
    br.inputs["Scale"].default_value = 1.0; br.inputs["Brick Width"].default_value = 0.303; br.inputs["Row Height"].default_value = 0.303
    br.inputs["Mortar Size"].default_value = 0.004
    L.new(tc.outputs["Object"], br.inputs["Vector"])
    no = nt.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 6.0; no.inputs["Detail"].default_value = 8
    L.new(tc.outputs["Object"], no.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 0.25
    L.new(ck.outputs["Color"], mx.inputs[6]); L.new(no.outputs["Color"], mx.inputs[7])
    mg = nt.nodes.new("ShaderNodeMix"); mg.data_type = "RGBA"; mg.inputs[7].default_value = (0.25, 0.22, 0.2, 1)
    L.new(br.outputs["Fac"], mg.inputs[0]); L.new(mx.outputs[2], mg.inputs[6])
    L.new(mg.outputs[2], P.inputs["Base Color"])
    P.inputs["Roughness"].default_value = 0.3; P.inputs["Coat Weight"].default_value = 0.2
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.3; bp.invert = True
    L.new(br.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs[0], P.inputs["Normal"])
    return m


def _plate(C, mat, loc, r=0.12, name="INT_plate"):
    return lathe(name, [(0, 0), (r * 0.55, 0), (r * 0.6, 0.004), (r * 0.62, 0.008), (r, 0.018), (r + 0.002, 0.021), (r - 0.004, 0.021),
                        (r * 0.6, 0.012), (0, 0.012)], C, [mat], 48, loc)


def set_kitchen():
    """Shot 6: cramped apartment kitchen.  Built at x offset KX.  Counter run along the back wall (y = 1.2),
    camping stove on the counter between B (leaning, left) and HERO (right)."""
    M, X = _M()
    C = _set_coll("KITCHEN")
    K = lambda x, y, z: (KX + x, y, z)
    r = random.Random(21)
    # ---------------- materials
    wall = env.mat_wall()
    wall_k = mat_simple("INT_k_wall", (0.86, 0.68, 0.36), 0.8)
    # reuse the plaster normal look by tinting: copy ENV wall material and recolour
    wk = bpy.data.materials.get("INT_k_wall_plaster")
    if not wk:
        wk = wall.copy(); wk.name = "INT_k_wall_plaster"
        for n in wk.node_tree.nodes:
            if n.type == "VALTORGB":
                n.color_ramp.elements[0].color = (0.62, 0.55, 0.3, 1); n.color_ramp.elements[-1].color = (0.75, 0.68, 0.4, 1)
    cab = mat_simple("INT_k_cabinet", (0.08, 0.32, 0.36), 0.35, **{"Coat Weight": 0.3})
    cab_in = mat_simple("INT_k_cabinet_in", (0.7, 0.65, 0.55), 0.6)
    counter = env.mat_pbr("INT_k_butcher", os.path.join(env.EA, "dl", "oak_veneer_01"), 2.5, "Object", tint=(1.0, 0.7, 0.42), tint_fac=0.4,
                          rough_mul=0.5, rough_add=0.1, nor_str=0.3, coat=0.3, rot=(0, 0, 0), hsv=(0.5, 1.1, 1.0))
    tiles = _mat_tiles("INT_k_tiles", (0.9, 0.88, 0.82), (0.55, 0.52, 0.48))
    tiles_acc = _mat_tiles("INT_k_tiles_acc", (0.85, 0.45, 0.12), (0.55, 0.52, 0.48))
    steel = mat_simple("INT_k_steel", (0.75, 0.75, 0.77), 0.18, 1.0)
    steel_br = mat_simple("INT_k_steel_brushed", (0.62, 0.62, 0.64), 0.35, 1.0)
    fridge_m = mat_simple("INT_k_fridge", (0.86, 0.84, 0.76), 0.18, **{"Coat Weight": 0.6, "Coat Roughness": 0.05})
    floor = _mat_checker_floor()
    white_cer = M["ceramic_white"]
    # ---------------- room shell (local coords; back wall y=1.2, left x=-1.7, right x=1.8, ceiling 2.5)
    x0, x1, yb, yf, ch = -1.7, 1.8, 1.2, -3.5, 2.5
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(K(*v)) for v in [(x0, yf, 0), (x1, yf, 0), (x1, yb, 0), (x0, yb, 0)]])
    me = bpy.data.meshes.new("INT_k_floor"); bm.to_mesh(me); bm.free()
    _obj("INT_k_floor", me, C).data.materials.append(floor)
    WX0, WX1, WZ0, WZ1 = 0.05, 0.85, 1.25, 2.05  # window
    t = 0.15
    for i, ((a, b), (c, d)) in enumerate([((x0, WX0), (0, ch)), ((WX1, x1), (0, ch)), ((WX0, WX1), (0, WZ0)), ((WX0, WX1), (WZ1, ch))]):
        bbox(f"INT_k_wall_back{i}", (b - a, t, d - c), K((a + b) / 2, yb + t / 2, (c + d) / 2), wk, C, bevel=0, bake=True)
    bbox("INT_k_wall_left", (t, yb - yf, ch), K(x0 - t / 2, (yb + yf) / 2, ch / 2), wk, C, bevel=0, bake=True)
    bbox("INT_k_wall_right", (t, yb - yf, ch), K(x1 + t / 2, (yb + yf) / 2, ch / 2), wk, C, bevel=0, bake=True)
    bbox("INT_k_ceiling", (x1 - x0 + 0.3, yb - yf, 0.1), K((x0 + x1) / 2, (yb + yf) / 2, ch + 0.05), M["ceiling"], C, bevel=0, bake=True)
    # window: casing, sash, glass, exterior
    cx_w, cz_w, ww, wh = (WX0 + WX1) / 2, (WZ0 + WZ1) / 2, WX1 - WX0, WZ1 - WZ0
    for nm, sz, lc in [("top", (ww + 0.16, 0.025, 0.07), (cx_w, yb - 0.012, WZ1 + 0.035)), ("L", (0.07, 0.025, wh), (WX0 - 0.035, yb - 0.012, cz_w)),
                       ("R", (0.07, 0.025, wh), (WX1 + 0.035, yb - 0.012, cz_w)), ("sill", (ww + 0.12, t + 0.06, 0.03), (cx_w, yb + t / 2 - 0.03, WZ0 - 0.01))]:
        bbox("INT_k_win_" + nm, sz, K(*lc), M["trim"], C, bevel=0.004)
    yS = yb + t * 0.6
    for nm, sz, lc in [("ft", (ww - 0.09, 0.042, 0.045), (cx_w, yS, WZ1 - 0.022)), ("fb", (ww - 0.09, 0.042, 0.045), (cx_w, yS, WZ0 + 0.022)),
                       ("fl", (0.045, 0.048, wh), (WX0 + 0.022, yS, cz_w)), ("fr", (0.045, 0.048, wh), (WX1 - 0.022, yS, cz_w)),
                       ("fm", (0.035, 0.04, wh - 0.09), (cx_w, yS, cz_w)), ("fh", (ww - 0.09, 0.034, 0.035), (cx_w, yS + 0.001, cz_w + 0.05))]:
        bbox("INT_k_win_" + nm, sz, K(*lc), M["window_frame"], C, bevel=0.0)
    for nm, sz, lc in [("jL", (0.015, t, wh), (WX0 + 0.0075, yb + t / 2, cz_w)), ("jR", (0.015, t, wh), (WX1 - 0.0075, yb + t / 2, cz_w)),
                       ("jT", (ww, t, 0.015), (cx_w, yb + t / 2, WZ1 - 0.0075)), ("jB", (ww, t, 0.015), (cx_w, yb + t / 2, WZ0 + 0.0075))]:
        bbox("INT_k_win_" + nm, sz, K(*lc), M["trim"], C, bevel=0.002)
    bbox("INT_k_win_glass", (ww - 0.06, 0.004, wh - 0.06), K(cx_w, yS + 0.012, cz_w), M["glass"], C, bevel=0)
    def plane(name, xa, xb, za, zb, y, mat):
        bm = bmesh.new(); uv = bm.loops.layers.uv.new()
        f = bm.faces.new([bm.verts.new(K(*v)) for v in [(xa, y, za), (xb, y, za), (xb, y, zb), (xa, y, zb)]])
        for l, u in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
            l[uv].uv = u
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        o = _obj(name, me, C); o.data.materials.append(mat); o.visible_shadow = False
        return o
    plane("INT_k_ext_city", -4.0, 6.0, -2.5, 5.5, 7.0, M["city"])
    plane("INT_k_ext_sky", -14, 16, -4, 16, 20.0, M["sky"])
    # cafe curtain on a tension rod across the lower half of the window
    tube("INT_k_win_rod", [K(WX0, yb - 0.03, 1.62), K(WX1, yb - 0.03, 1.62)], 0.006, C, M["brass"], res=2)
    bm = bmesh.new(); g = []
    nn, mm = 40, 6
    for j in range(mm + 1):
        row = []
        for i in range(nn + 1):
            u, v = i / nn, j / mm
            row.append(bm.verts.new(K(WX0 + 0.02 + u * (ww - 0.04), yb - 0.035 + 0.012 * math.sin(u * 40), 1.62 - v * 0.34)))
        g.append(row)
    for j in range(mm):
        for i in range(nn):
            bm.faces.new((g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]))
    me = bpy.data.meshes.new("INT_k_cafe_curtain"); bm.to_mesh(me); bm.free(); _smooth(me)
    cc = _obj("INT_k_cafe_curtain", me, C)
    cc.data.materials.append(mat_fabric("INT_k_gingham", (0.85, 0.3, 0.25), 0.9, 0.4, 0.5, 12.0, translucent=0.3))
    cc.modifiers.new("t", "SOLIDIFY").thickness = 0.002
    # ---------------- base cabinets + counter along the back wall (x -1.7 .. 1.0), depth 0.62
    cx0, cx1, D, CH = x0, 1.0, 0.62, 0.9
    cy = yb - D / 2
    bbox("INT_k_base_carcass", (cx1 - cx0, D - 0.05, CH - 0.1), K((cx0 + cx1) / 2, cy + 0.025, 0.1 + (CH - 0.1) / 2), cab_in, C, bevel=0.002)
    bbox("INT_k_toekick", (cx1 - cx0, 0.02, 0.1), K((cx0 + cx1) / 2, yb - D + 0.07, 0.05), M["dark_plastic"], C, bevel=0.001)
    SINK = 0.45
    nb = 5
    bw = (cx1 - cx0) / nb
    for k in range(nb):
        bx = cx0 + bw * (k + 0.5)
        fy = yb - D + 0.025
        # drawer
        bbox(f"INT_k_drawer{k}", (bw - 0.01, 0.022, 0.16), K(bx, fy, CH - 0.03 - 0.08), cab, C, bevel=0.004)
        env.pull(C, M, K(bx, fy - 0.005, CH - 0.03 - 0.08), 0.14)
        # door with raised panel
        dh = CH - 0.1 - 0.2 - 0.02
        bbox(f"INT_k_door{k}", (bw - 0.01, 0.022, dh), K(bx, fy, 0.1 + 0.005 + dh / 2), cab, C, bevel=0.004)
        bbox(f"INT_k_door_panel{k}", (bw - 0.12, 0.008, dh - 0.12), K(bx, fy - 0.014, 0.1 + 0.005 + dh / 2), cab, C, bevel=0.006)
        o = bbox(f"INT_k_knob{k}", (0.02, 0.03, 0.02), K(bx + (bw / 2 - 0.06) * (1 if k % 2 else -1), fy - 0.025, 0.1 + dh - 0.07), M["brass"], C, bevel=0.009, segs=4)
    # countertop with sink cut-out
    ct, sw, sd = 0.04, 0.56, 0.42
    zc = CH + ct / 2
    for nm, (a, b), (c, d) in [("L", (cx0, SINK - sw / 2), (yb - D - 0.02, yb)), ("R", (SINK + sw / 2, cx1 + 0.02), (yb - D - 0.02, yb)),
                               ("F", (SINK - sw / 2, SINK + sw / 2), (yb - D - 0.02, yb - D - 0.02 + 0.09)), ("B", (SINK - sw / 2, SINK + sw / 2), (yb - D - 0.02 + 0.09 + sd, yb))]:
        bbox("INT_k_counter_" + nm, (b - a, d - c, ct), K((a + b) / 2, (c + d) / 2, zc), counter, C, bevel=0.004, bake=True)
    # sink basin (open steel box) + drain + tap
    sy0 = yb - D - 0.02 + 0.09
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= sw - 0.01; v.co.y *= sd - 0.01; v.co.z *= 0.2
    top = [f for f in bm.faces if f.normal.z > 0.5]
    bmesh.ops.delete(bm, geom=top, context="FACES")
    me = bpy.data.meshes.new("INT_k_sink"); bm.to_mesh(me); bm.free()
    sk = _obj("INT_k_sink", me, C, K(SINK, sy0 + sd / 2, CH + ct - 0.1))
    sk.data.materials.append(steel_br)
    sk.modifiers.new("t", "SOLIDIFY").thickness = 0.004
    _bevel(sk, 0.02, 4, angle=60, harden=False)
    lathe("INT_k_drain", [(0, 0), (0.03, 0), (0.032, 0.003), (0, 0.003)], C, [steel], 24, K(SINK, sy0 + sd / 2, CH + ct - 0.2 + 0.002))
    tb = yb - 0.06
    tap_pts = [K(SINK, tb, CH + ct), K(SINK, tb, CH + ct + 0.2), K(SINK, tb - 0.03, CH + ct + 0.28), K(SINK, tb - 0.1, CH + ct + 0.29),
               K(SINK, tb - 0.17, CH + ct + 0.25), K(SINK, tb - 0.19, CH + ct + 0.2)]
    tube("INT_k_tap", env.smooth_path(tap_pts, 6), 0.014, C, steel, res=4, to_mesh=True)
    lathe("INT_k_tap_base", [(0, 0), (0.032, 0), (0.03, 0.02), (0.02, 0.04), (0, 0.04)], C, [steel], 32, K(SINK, tb, CH + ct))
    for sx_ in (-1, 1):
        lathe(f"INT_k_tap_valve{sx_}", [(0, 0), (0.022, 0), (0.02, 0.03), (0.012, 0.04), (0, 0.045)], C, [steel], 24, K(SINK + sx_ * 0.13, tb, CH + ct))
        bbox(f"INT_k_tap_lever{sx_}", (0.07, 0.012, 0.01), K(SINK + sx_ * 0.16, tb, CH + ct + 0.045), steel, C, bevel=0.004)
    # dishes in the sink (stack + bowl + mug)
    for i in range(3):
        _plate(C, white_cer, K(SINK - 0.07, sy0 + 0.2, CH + ct - 0.198 + i * 0.013), 0.11, f"INT_k_sinkplate{i}")
    make_mug(C, X["mug_teal"], K(SINK + 0.13, sy0 + 0.14, CH + ct - 0.198), 0.5, "INT_k_sinkmug")
    # ---------------- backsplash tiles + accent row
    bbox("INT_k_splash", (cx1 - cx0, 0.012, 1.48 - (CH + ct)), K((cx0 + cx1) / 2, yb - 0.006, (CH + ct + 1.48) / 2), tiles, C, bevel=0, bake=True)
    bbox("INT_k_splash_acc", (cx1 - cx0, 0.014, 0.05), K((cx0 + cx1) / 2, yb - 0.007, CH + ct + 0.3), tiles_acc, C, bevel=0, bake=True)
    # tiles around window up to the window sill (window sits within)
    # ---------------- upper cabinets (left of the window) + open shelf (right of the window)
    ux0, ux1, uz0, uz1, UD = x0, WX0 - 0.12, 1.48, 2.28, 0.34
    bbox("INT_k_upper", (ux1 - ux0, UD - 0.02, uz1 - uz0), K((ux0 + ux1) / 2, yb - UD / 2 + 0.01, (uz0 + uz1) / 2), cab_in, C, bevel=0.002)
    nu = 3
    uw = (ux1 - ux0) / nu
    for k in range(nu):
        ux = ux0 + uw * (k + 0.5)
        bbox(f"INT_k_udoor{k}", (uw - 0.01, 0.022, uz1 - uz0 - 0.01), K(ux, yb - UD - 0.0, (uz0 + uz1) / 2), cab, C, bevel=0.004)
        bbox(f"INT_k_udoor_panel{k}", (uw - 0.11, 0.008, uz1 - uz0 - 0.12), K(ux, yb - UD - 0.014, (uz0 + uz1) / 2), cab, C, bevel=0.006)
        bbox(f"INT_k_uknob{k}", (0.02, 0.03, 0.02), K(ux + (uw / 2 - 0.05) * (1 if k % 2 else -1), yb - UD - 0.025, uz0 + 0.07), M["brass"], C, bevel=0.009, segs=4)
    # under-cabinet light strip (warm)
    bbox("INT_k_ucl", (ux1 - ux0 - 0.1, 0.03, 0.01), K((ux0 + ux1) / 2, yb - UD + 0.08, uz0 - 0.006), M["bulb"], C, bevel=0.0)
    # open shelf right of window with jars + plates
    shx0, shx1 = WX1 + 0.12, cx1
    for zz in (1.62, 1.98):
        bbox(f"INT_k_shelf{zz}", (shx1 - shx0, 0.24, 0.025), K((shx0 + shx1) / 2, yb - 0.12, zz), counter, C, bevel=0.003, bake=True)
    for k in range(2):
        lathe(f"INT_k_jar{k}", [(0, 0), (0.04, 0), (0.042, 0.01), (0.042, 0.13), (0.03, 0.14), (0.03, 0.16), (0, 0.16)], C, [M["glass"]], 32, K(shx0 + 0.04 + 0.08 * k, yb - 0.12, 1.6325))
        lathe(f"INT_k_jarfill{k}", [(0, 0.005), (0.037, 0.005), (0.037, 0.09 - 0.03 * k), (0, 0.09 - 0.03 * k)], C, [X["popcorn"] if k else X["chip"]], 24, K(shx0 + 0.04 + 0.08 * k, yb - 0.12, 1.6325))
    for i in range(4):
        _plate(C, [X["mug_yellow"], white_cer, X["mug_teal"], white_cer][i], K((shx0 + shx1) / 2, yb - 0.12, 1.9925 + i * 0.013), 0.075, f"INT_k_shelfplate{i}")
    # ---------------- fridge (right, x 1.05..1.78)
    fx0, fx1, FD, FH = 1.06, 1.77, 0.68, 1.78
    fcx, fcy = (fx0 + fx1) / 2, yb - FD / 2
    mb = MB(); mb.box((fx1 - fx0, FD, FH - 0.05))
    fr = mb.obj("INT_k_fridge", C, [fridge_m], smooth=True, loc=K(fcx, fcy, 0.05 + (FH - 0.05) / 2)); _bevel(fr, 0.04, 5, harden=False)
    split = 1.2
    bbox("INT_k_fridge_gap", (fx1 - fx0 - 0.02, 0.01, 0.012), K(fcx, yb - FD - 0.002, split), M["dark_plastic"], C, bevel=0.0)
    for nm, (za, zb) in (("lo", (0.1, split - 0.04)), ("hi", (split + 0.05, FH - 0.1))):
        tube(f"INT_k_fridge_handle_{nm}", [K(fx0 + 0.07, yb - FD - 0.002, za + 0.08), K(fx0 + 0.07, yb - FD - 0.04, za + 0.12), K(fx0 + 0.07, yb - FD - 0.04, zb - 0.06),
                                           K(fx0 + 0.07, yb - FD - 0.002, zb - 0.02)] if nm == "lo" else
             [K(fx0 + 0.07, yb - FD - 0.002, za + 0.02), K(fx0 + 0.07, yb - FD - 0.04, za + 0.05), K(fx0 + 0.07, yb - FD - 0.04, zb - 0.1), K(fx0 + 0.07, yb - FD - 0.002, zb - 0.06)],
             0.011, C, steel, res=3)
    bbox("INT_k_fridge_kick", (fx1 - fx0 - 0.06, 0.02, 0.06), K(fcx, yb - FD + 0.02, 0.03), M["dark_plastic"], C, bevel=0.003)
    # drawings + magnets on the fridge door (sketch of a house, landscape doodle, colour-block doodles)
    sk_m = bpy.data.materials.get("ENV_sketch_paper") or X["cal_paper"]
    doodles = [(sk_m, 0.2, 0.26, fcx + 0.12, 1.5, 0.08), (X["cal_pic"], 0.18, 0.14, fcx - 0.08, 1.65, -0.1), (X["mag3"], 0.14, 0.18, fcx + 0.05, 0.85, 0.05),
               (X["mag1"], 0.12, 0.1, fcx - 0.12, 0.95, -0.12), (M["sticky_yellow"], 0.075, 0.075, fcx + 0.2, 1.08, 0.2), (M["sticky_pink"], 0.075, 0.075, fcx - 0.18, 1.42, -0.15)]
    magnet_cols = [X["btn_red"], M["pencil_blue"], M["sticky_yellow"], M["pencil_green"], M["pencil_orange"], X["mug_teal"]]
    for k, (mat, w_, h_, xx, zz, rz) in enumerate(doodles):
        o = _sheet(f"INT_k_doodle{k}", C, mat, w_, h_, K(xx, yb - FD - 0.003, zz), rot=(math.pi / 2, rz, 0), n=4,
                   warp=lambda u, v: -0.004 * (u - 0.5) ** 2 * 4 * (1 - v), thick=0.0005)
        mb = MB(); mb.sphere(0.014, scale=(1, 0.5, 1), segs=16, rings=8)
        mb.obj(f"INT_k_magnet{k}", C, [magnet_cols[k]], smooth=True, loc=K(xx - math.sin(rz) * h_ * 0.4, yb - FD - 0.01, zz + math.cos(rz) * h_ * 0.4))
    for k in range(5):  # loose fruit/letter-free shape magnets
        mb = MB(); mb.sphere(0.017, scale=(1, 0.5, 1), segs=16, rings=8)
        mb.obj(f"INT_k_magnet_x{k}", C, [magnet_cols[(k + 2) % 6]], smooth=True, loc=K(fx0 + 0.15 + k * 0.11, yb - FD - 0.01, 1.28 + (k % 2) * 0.05))
    # stuff on top of the fridge: cereal boxes (no words), basket
    for k, (mat, w_, h_) in enumerate([(X["mag1"], 0.2, 0.3), (X["mag3"], 0.18, 0.26)]):
        bx = bbox(f"INT_k_fridgetop_box{k}", (w_, 0.07, h_), K(fx0 + 0.18 + 0.22 * k, yb - 0.3, FH + h_ / 2), mat, C, rot=(0, 0, 0.1 - 0.2 * k), bevel=0.003)
        _uv_planar(bx, ("x", "z"), (w_, h_))
    # ---------------- counter clutter (counter top z = CH + ct)
    zt = CH + ct
    # cereal box (colour blocks, no words)
    cb = bbox("INT_k_cereal", (0.2, 0.075, 0.3), K(-1.28, yb - 0.14, zt + 0.15), X["mag3"], C, rot=(0, 0, 0.12), bevel=0.003)
    _uv_planar(cb, ("x", "z"), (0.2, 0.3))
    cb2 = bbox("INT_k_cereal2", (0.18, 0.07, 0.26), K(-1.05, yb - 0.12, zt + 0.13), X["mag1"], C, rot=(0, 0, -0.08), bevel=0.003)
    _uv_planar(cb2, ("x", "z"), (0.18, 0.26))
    # toaster (rounded chrome-ish body in cream, two slots, lever)
    mb = MB(); mb.box((0.28, 0.17, 0.19))
    to = mb.obj("INT_k_toaster", C, [mat_simple("INT_k_toaster_red", (0.7, 0.08, 0.06), 0.2, **{"Coat Weight": 0.8, "Coat Roughness": 0.04})], smooth=True,
                loc=K(-0.78, yb - 0.2, zt + 0.095), rot=(0, 0, 0.08))
    _bevel(to, 0.04, 5, harden=False)
    for k in (-1, 1):
        bbox(f"INT_k_toaster_slot{k}", (0.2, 0.03, 0.01), K(-0.78, yb - 0.2 + k * 0.04, zt + 0.19), M["dark_plastic"], C, rot=(0, 0, 0.08), bevel=0.002)
    bbox("INT_k_toaster_lever", (0.03, 0.04, 0.02), K(-0.63, yb - 0.21, zt + 0.12), M["dark_plastic"], C, rot=(0, 0, 0.08), bevel=0.006)
    for k in (-1, 1):
        bbox(f"INT_k_toaster_foot{k}", (0.24, 0.02, 0.012), K(-0.78, yb - 0.2 + k * 0.06, zt + 0.004), M["brushed_metal"], C, rot=(0, 0, 0.08), bevel=0.003)
    # kettle (asset) right of the sink
    env.import_asset("vintage_electric_kettle", C, K(SINK + 0.4, yb - 0.24, zt), -0.5, 0.9, "INT_k_kettle")
    # fruit bowl (asset bowl + bananas/apples/lemons)
    fb = (-0.35, yb - 0.38)
    env.import_asset("wooden_bowl_01", C, K(fb[0], fb[1], zt), 0.0, 1.0, "INT_k_fruitbowl")
    env.import_asset("bananas", C, K(fb[0] - 0.02, fb[1] + 0.02, zt + 0.05), 0.6, 1.0, "INT_k_bananas")
    for k, (dx, dy) in enumerate([(0.06, -0.05), (-0.07, -0.06), (0.08, 0.06)]):
        env.import_asset("food_apple_01", C, K(fb[0] + dx, fb[1] + dy, zt + 0.03), r.uniform(0, 6), 1.0, f"INT_k_apple{k}")
    for k, (dx, dy) in enumerate([(-0.02, -0.1), (0.13, -0.0)]):
        env.import_asset("lemon", C, K(fb[0] + dx, fb[1] + dy, zt + 0.06 if k == 0 else zt + 0.035), r.uniform(0, 6), 1.0, f"INT_k_lemon{k}")
    # sponge + dish soap + dish rack with plates left of the sink
    bbox("INT_k_sponge", (0.1, 0.065, 0.025), K(SINK - 0.36, yb - D + 0.12, zt + 0.0125), mat_simple("INT_k_sponge_y", (0.95, 0.75, 0.1), 0.95), C, rot=(0, 0, 0.3), bevel=0.006)
    bbox("INT_k_sponge_g", (0.1, 0.065, 0.008), K(SINK - 0.36, yb - D + 0.12, zt + 0.029), mat_simple("INT_k_sponge_gr", (0.1, 0.45, 0.15), 0.9), C, rot=(0, 0, 0.3), bevel=0.003)
    lathe("INT_k_soap", [(0, 0), (0.03, 0), (0.033, 0.01), (0.033, 0.15), (0.015, 0.18), (0.009, 0.2), (0.009, 0.22), (0, 0.22)], C,
          [mat_simple("INT_k_soap_m", (0.1, 0.55, 0.3), 0.05, **{"Transmission Weight": 0.6, "Coat Weight": 1.0})], 32, K(SINK - 0.34, yb - 0.08, zt))
    # dish rack (wire) with standing plates, on the right of the sink
    rx, ry = SINK + 0.05, yb - 0.25
    for k in range(6):
        tube(f"INT_k_rack_w{k}", [K(rx - 0.5 + 0.0, ry - 0.12 + k * 0.05, zt + 0.01), K(rx - 0.25, ry - 0.12 + k * 0.05, zt + 0.01)], 0.003, C, steel, res=1)
    # cutting board leaning against the backsplash + knife block
    cbd = bbox("INT_k_cutboard", (0.32, 0.022, 0.42), K(-0.15, yb - 0.04, zt + 0.2), counter, C, rot=(-0.12, 0, 0), bevel=0.01)
    kb = bbox("INT_k_knifeblock", (0.1, 0.16, 0.2), K(-1.5, yb - 0.25, zt + 0.1), M["wood_dark"], C, rot=(0.25, 0, 0.3), bevel=0.01)
    for k in range(3):
        bbox(f"INT_k_knife{k}", (0.018, 0.03, 0.1), K(-1.5 + (k - 1) * 0.028, yb - 0.24 + 0.01, zt + 0.22), M["dark_plastic"], C, rot=(0.25, 0, 0.3), bevel=0.006)
    # utensil crock with wooden spoons
    lathe("INT_k_crock", [(0, 0), (0.06, 0), (0.065, 0.02), (0.06, 0.16), (0.064, 0.17), (0.054, 0.17), (0.05, 0.01), (0, 0.01)], C, [X["mug_teal"]], 40, K(SINK + 0.4 + 0.18, yb - 0.1, zt))
    for k in range(4):
        a = k / 4 * 6.28
        tube(f"INT_k_spoon{k}", [K(SINK + 0.58 + 0.02 * math.cos(a), yb - 0.1 + 0.02 * math.sin(a), zt + 0.03), K(SINK + 0.58 + 0.07 * math.cos(a), yb - 0.1 + 0.07 * math.sin(a), zt + 0.33)],
             0.007, C, M["pencil_wood"], res=2)
    # stack of plates + bowls by the stove + enamel pot
    for i in range(4):
        _plate(C, white_cer, K(-0.62, yb - 0.45, zt + i * 0.014), 0.105, f"INT_k_stackplate{i}")
    env.import_asset("pot_enamel_01", C, K(-1.32, yb - 0.42, zt - 0.129), 0.3, 1.0, "INT_k_pot")
    # paper towel holder
    lathe("INT_k_towel", [(0, 0), (0.06, 0), (0.06, 0.27), (0, 0.27)], C, [M["paper_white"]], 32, K(0.9, yb - 0.15, zt + 0.01))
    lathe("INT_k_towel_base", [(0, 0), (0.075, 0), (0.075, 0.01), (0.008, 0.012), (0.008, 0.31), (0, 0.32)], C, [M["wood_dark"]], 32, K(0.9, yb - 0.15, zt))
    # ---------------- the camping stove on the counter between B and HERO
    stove = make_camping_stove(C, K(0.0, yb - 0.36, zt), 0.35, 1.25, "PROP_stove")
    # ---------------- floor bits: mat by the sink, trash bin, chair edge
    _sheet("INT_k_rug", C, mat_fabric("INT_k_runner", (0.15, 0.3, 0.45), 0.95, 0.4, 1.0, 20.0), 1.2, 0.5, K(SINK - 0.2, yb - D - 0.35, 0.001), n=2, thick=0.006)
    lathe("INT_k_bin", [(0, 0), (0.15, 0), (0.17, 0.6), (0.172, 0.62), (0, 0.63)], C, [steel_br], 40, K(-1.4, -0.1, 0))
    # ceiling light
    lathe("INT_k_ceiling_lamp", [(0, 0), (0.2, 0), (0.18, -0.06), (0.1, -0.1), (0, -0.11)], C, [M["lampshade"]], 40, K(0, -0.3, ch))
    # ---------------- lights + world
    L = _lights_coll("kitchen")
    _world(0.4)
    lts = []
    sun = _light(L, "kit_Sun", "SUN", 3.0, K(0, 3, 4), color=(1.0, 0.9, 0.75)); sun.rotation_euler = (math.radians(-60), 0, math.radians(195)); lts.append(sun)
    wl = _light(L, "kit_Window", "AREA", 60, K(cx_w, yb - 0.04, cz_w), K(cx_w, -1.0, 1.0), ww - 0.05, (1.0, 0.95, 0.88), size_y=wh - 0.05)
    wl.visible_camera = False; wl.visible_glossy = False
    lts.append(wl)
    lts.append(_light(L, "kit_Key", "AREA", 90, K(1.0, -1.8, 2.3), K(0.0, 0.6, 1.1), 1.3, (1.0, 0.9, 0.78)))
    lts.append(_light(L, "kit_Fill", "AREA", 45, K(-1.2, -2.0, 1.8), K(0.0, 0.6, 1.0), 2.0, (1.0, 0.96, 0.92)))
    lts.append(_light(L, "kit_Ceil", "AREA", 30, K(0, -0.3, ch - 0.12), None, 1.5, (1.0, 0.85, 0.65)))
    cam = {"pos": K(0.05, -2.35, 1.55), "look": K(0.05, 0.6, 1.1), "fov_y_deg": 50}
    marks = {"B_counter": (KX - 0.45, yb - D - 0.18, 0.0, 15.0), "HERO_right": (KX + 0.5, yb - D - 0.42, 0.0, -35.0)}
    return {"camera": cam, "marks": marks, "lights": [o.name for o in lts]}
