"""EXTERIOR sets + small props for the Paperclip short (shots 4, 5, 7, 8, 11, 12).

Usage (inside an open bpy scene, no reset, no render settings touched):
    import sets_ext
    info = sets_ext.set_sidewalk()      # -> {"camera": {pos, look, fov_y_deg}, "marks": {...}, "lights": [...]}
Each set builds into collection "EXT_<set>" plus its world + sun in "LIGHTS_<set>".
Marks are (x, y, z, facing_deg): z = floor height under the character, facing_deg = rotation about +Z of a
character built facing -Y (0 = faces -Y, 90 = faces +X / screen right in a camera looking +Y, 180 = faces +Y).
Colour management expected: Standard + Medium Contrast, exposure -1.0 (same as shot1.py).
Props: make_fish_pen(), make_brass_doorknob(), make_house_key(), make_film_contract(),
make_rent_envelope(number="1"), make_crowd_phones(n) -> each returns the root object (origin documented per prop).
"""
import bpy, bmesh, math, os, random, sys
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.append(HERE)
import env
from env import MB, bbox, lathe, tube, smooth_path, _bevel, _smooth, _set_mats, _obj, _link, _nodes, _bsdf, mat_simple, mat_fabric

XA = os.path.join(HERE, "ext_assets")
XT = os.path.join(XA, "tex")
XM = os.path.join(XA, "models")
XH = os.path.join(XA, "hdri")
V = Vector
_R = random.Random(7)


# =========================================================== collections / basic helpers
def coll(name, parent=None):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(c)
    return c


def hidden_coll(name):
    """Collection for instancing sources: not linked to the scene (so never rendered directly)."""
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
    return c


def box(name, size, loc, mat, C, rot=(0, 0, 0), bevel=0.01, segs=2):
    """World-space bevelled box (object at origin -> Object coords = world metres, good for tiling textures)."""
    return bbox(name, size, loc, mat, C, rot=rot, bevel=bevel, segs=segs, bake=True)


def lbox(name, size, loc, mat, C, rot=(0, 0, 0), bevel=0.01, segs=2):
    """Local box (object at loc)."""
    return bbox(name, size, loc, mat, C, rot=rot, bevel=bevel, segs=segs, bake=False)


def cyl(name, r, h, loc, mat, C, segs=24, rot=(0, 0, 0), r2=None, bevel=0.0):
    mb = MB()
    mb.cyl(r, r if r2 is None else r2, h, loc=(0, 0, 0), segs=segs)
    ob = mb.obj(name, C, [mat], smooth=True, loc=loc, rot=rot)
    if bevel:
        _bevel(ob, bevel, 2, 40)
    else:
        ob.data.polygons.foreach_set("use_smooth", [len(p.vertices) == 4 for p in ob.data.polygons])
    return ob


def sphere(name, r, loc, mat, C, scale=(1, 1, 1), segs=20, rings=12):
    mb = MB()
    mb.sphere(r, scale=scale, segs=segs, rings=rings)
    return mb.obj(name, C, [mat], smooth=True, loc=loc)


def plane(name, x0, x1, y0, y1, z, mat, C, cuts=0):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=max(1, cuts), y_segments=max(1, cuts), size=0.5,
                          matrix=Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, z)) @ Matrix.Diagonal((x1 - x0, y1 - y0, 1, 1)))
    bm.to_mesh(me)
    bm.free()
    ob = _obj(name, me, C)
    ob.data.materials.append(mat)
    return ob


def vplane(name, x0, x1, z0, z1, y, mat, C):
    """Vertical plane facing -Y (toward a camera at -Y)."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [], [(0, 1, 2, 3)])
    me.uv_layers.new()
    for i, uv in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        me.uv_layers[0].data[i].uv = uv
    ob = _obj(name, me, C)
    ob.data.materials.append(mat)
    return ob


def text_obj(name, s, C, mat, size=0.2, extrude=0.01, loc=(0, 0, 0), rot=(math.pi / 2, 0, 0), bevel=0.002):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = s
    cu.size = size
    cu.extrude = extrude
    cu.bevel_depth = bevel
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    ob = _obj(name, cu, C, loc, rot)
    cu.materials.append(mat)
    return ob


def import_model(mid, C, loc=(0, 0, 0), rot_z=0.0, scale=1.0, name=None):
    """Poly Haven glTF from ext_assets/models; returns the new objects (top-level ones transformed)."""
    path = os.path.join(XM, mid, mid + "_1k.gltf")
    before = set(bpy.data.objects)
    lc = bpy.context.view_layer.layer_collection

    def find(l, c):
        if l.collection == c:
            return l
        for ch in l.children:
            r = find(ch, c)
            if r:
                return r
    prev = bpy.context.view_layer.active_layer_collection
    tgt = find(lc, C)
    if tgt:
        bpy.context.view_layer.active_layer_collection = tgt
    bpy.ops.import_scene.gltf(filepath=path)
    bpy.context.view_layer.active_layer_collection = prev
    new = [o for o in bpy.data.objects if o not in before]
    M = Matrix.Translation(loc) @ Matrix.Rotation(rot_z, 4, "Z") @ Matrix.Diagonal((scale, scale, scale, 1))
    for o in new:
        if o.parent is None:
            o.matrix_world = M @ o.matrix_world
        o.name = (name or ("EXT_" + mid)) + ("_" + o.name if len(new) > 1 else "")
        _link(o, C)
    return new


_model_cache = {}


def model_instance(mid, C, loc, rot_z=0.0, scale=1.0, name=None):
    """Import a model once (into a hidden collection) and place collection instances (cheap duplicates)."""
    src = _model_cache.get(mid)
    if src is None or src.name not in bpy.data.collections:
        src = hidden_coll("EXTSRC_" + mid)
        if not src.objects:
            bpy.context.scene.collection.children.link(src)
            objs = import_model(mid, src)
            bpy.context.scene.collection.children.unlink(src)
        _model_cache[mid] = src
    e = bpy.data.objects.new(name or ("EXT_" + mid), None)
    e.instance_type = "COLLECTION"
    e.instance_collection = src
    e.location = loc
    e.rotation_euler = (0, 0, rot_z)
    e.scale = (scale,) * 3
    C.objects.link(e)
    return e


# =========================================================== materials
def tex(name, tid, scale=1.0, tint=None, tint_fac=0.0, hsv=None, rough_mul=1.0, rough_add=0.0, nor=1.0, coat=0.0, rot=(0, 0, 0), random_tint=0.0):
    """Poly Haven PBR texture, box-projected on Object coords (use with world-space 'box()' objects)."""
    return env.mat_pbr(name, os.path.join(XT, tid), scale, "Object", tint=tint, tint_fac=tint_fac, rough_mul=rough_mul,
                       rough_add=rough_add, nor_str=nor, rot=rot, coat=coat, random_tint=random_tint, hsv=hsv)


def paint(name, color, rough=0.35, coat=0.25, metal=0.0, **kw):
    kw.setdefault("Coat Weight", coat)
    kw.setdefault("Coat Roughness", 0.15)
    return mat_simple(name, color, rough, metal, **kw)


def mat_noise_color(name, c1, c2, scale=3.0, rough=0.5, coat=0.0, rand=0.0, detail=4.0, sss=0.0, coord="Object", bump=0.0):
    """Two-colour noise blend (+ optional per-object random value) - for foliage, grass, wheat, soil."""
    m, nt = _nodes(name)
    if not nt:
        return m
    L = nt.links
    b = _bsdf(nt, c1, rough)
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.2
    b.inputs["Subsurface Weight"].default_value = sss
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = detail
    L.new(tc.outputs[coord], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = (*c1, 1)
    ramp.color_ramp.elements[1].position = 0.65
    ramp.color_ramp.elements[1].color = (*c2, 1)
    L.new(nz.outputs["Fac"], ramp.inputs[0])
    col = ramp.outputs[0]
    if rand:
        oi = nt.nodes.new("ShaderNodeObjectInfo")
        h = nt.nodes.new("ShaderNodeHueSaturation")
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs[3].default_value = 1 - rand
        mr.inputs[4].default_value = 1 + rand
        L.new(oi.outputs["Random"], mr.inputs[0])
        L.new(mr.outputs[0], h.inputs["Value"])
        L.new(col, h.inputs["Color"])
        col = h.outputs[0]
    L.new(col, b.inputs["Base Color"])
    if bump:
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        nz2 = nt.nodes.new("ShaderNodeTexNoise")
        nz2.inputs["Scale"].default_value = scale * 6
        L.new(tc.outputs[coord], nz2.inputs["Vector"])
        L.new(nz2.outputs["Fac"], bp.inputs["Height"])
        L.new(bp.outputs[0], b.inputs["Normal"])
    m.diffuse_color = (*c1, 1)
    return m


def mat_blade(name, base, tip, rough=0.45, sss=0.15, rand=0.12, zmax=0.25):
    """Grass/wheat blade: dark base -> bright tip along object Z, per-instance random value."""
    m, nt = _nodes(name)
    if not nt:
        return m
    L = nt.links
    b = _bsdf(nt, base, rough)
    b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Coat Weight"].default_value = 0.15
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Object"], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs[1].default_value = 0.0
    mr.inputs[2].default_value = zmax
    L.new(sep.outputs[2], mr.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*base, 1)
    ramp.color_ramp.elements[1].color = (*tip, 1)
    L.new(mr.outputs[0], ramp.inputs[0])
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    h = nt.nodes.new("ShaderNodeHueSaturation")
    m2 = nt.nodes.new("ShaderNodeMapRange")
    m2.inputs[3].default_value = 1 - rand
    m2.inputs[4].default_value = 1 + rand
    L.new(oi.outputs["Random"], m2.inputs[0])
    L.new(m2.outputs[0], h.inputs["Value"])
    hue = nt.nodes.new("ShaderNodeMapRange")
    hue.inputs[3].default_value = 0.48
    hue.inputs[4].default_value = 0.53
    L.new(oi.outputs["Random"], hue.inputs[0])
    L.new(hue.outputs[0], h.inputs["Hue"])
    L.new(ramp.outputs[0], h.inputs["Color"])
    L.new(h.outputs[0], b.inputs["Base Color"])
    m.diffuse_color = (*tip, 1)
    return m


def mat_shop_glass(name="EXT_shop_glass", tint=(0.75, 0.88, 0.95)):
    """Shop window: mostly see-through, strong fresnel reflection of the sky."""
    m, nt = _nodes(name)
    if not nt:
        return m
    L = nt.links
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = 0.03
    gl.inputs["Color"].default_value = (*tint, 1)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.9, 0.96, 1.0, 1)
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs[3].default_value = 0.18
    mr.inputs[4].default_value = 0.85
    L.new(lw.outputs["Fresnel"], mr.inputs[0])
    mx = nt.nodes.new("ShaderNodeMixShader")
    L.new(mr.outputs[0], mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1])
    L.new(gl.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], nt.nodes["Material Output"].inputs[0])
    return m


def mat_stripes(name, c1, c2, freq=6.0, axis="X", rough=0.7, sheen=0.5):
    """Awning canvas: hard stripes along world X (Object coords)."""
    m, nt = _nodes(name)
    if not nt:
        return m
    L = nt.links
    b = _bsdf(nt, c1, rough)
    b.inputs["Sheen Weight"].default_value = sheen
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Object"], sep.inputs[0])
    mth = nt.nodes.new("ShaderNodeMath")
    mth.operation = "MULTIPLY"
    mth.inputs[1].default_value = freq
    L.new(sep.outputs["XYZ".index(axis)], mth.inputs[0])
    fr = nt.nodes.new("ShaderNodeMath")
    fr.operation = "FRACT"
    L.new(mth.outputs[0], fr.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath")
    gt.operation = "GREATER_THAN"
    gt.inputs[1].default_value = 0.5
    L.new(fr.outputs[0], gt.inputs[0])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs[6].default_value = (*c1, 1)
    mx.inputs[7].default_value = (*c2, 1)
    L.new(gt.outputs[0], mx.inputs[0])
    L.new(mx.outputs[2], b.inputs["Base Color"])
    m.diffuse_color = (*c1, 1)
    return m


def mat_far_windows(name, wall, glass, scale=(1.0, 0.7), rough=0.6):
    """Distant building facade: Brick Texture node used as a window grid (mortar = wall, bricks = glass)."""
    m, nt = _nodes(name)
    if not nt:
        return m
    L = nt.links
    b = _bsdf(nt, wall, rough)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale[0], scale[0], scale[1])
    mp.inputs["Rotation"].default_value = (math.pi / 2, 0, 0)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Color1"].default_value = (*glass, 1)
    br.inputs["Color2"].default_value = (*[c * 0.8 for c in glass], 1)
    br.inputs["Mortar"].default_value = (*wall, 1)
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.22
    br.inputs["Brick Width"].default_value = 1.0
    br.inputs["Row Height"].default_value = 1.0
    L.new(mp.outputs[0], br.inputs["Vector"])
    L.new(br.outputs["Color"], b.inputs["Base Color"])
    inv = nt.nodes.new("ShaderNodeMapRange")
    inv.inputs[3].default_value = rough
    inv.inputs[4].default_value = 0.08
    L.new(br.outputs["Fac"], inv.inputs[0])
    L.new(inv.outputs[0], b.inputs["Roughness"])
    m.diffuse_color = (*wall, 1)
    return m


def mat_water(name="EXT_pond_water"):
    m, nt = _nodes(name)
    if not nt:
        return m
    L = nt.links
    b = _bsdf(nt, (0.03, 0.18, 0.22), 0.04)
    b.inputs["Coat Weight"].default_value = 1.0
    b.inputs["Coat Roughness"].default_value = 0.02
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.0
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.08
    L.new(nz.outputs["Fac"], bp.inputs["Height"])
    L.new(bp.outputs[0], b.inputs["Normal"])
    L.new(bp.outputs[0], b.inputs["Coat Normal"])
    return m


def flat_char_mat(name, color, emit=1.9, diff=0.22):
    """Flat 2D character look (as shot1.py flatten()): emission mixed with a little diffuse."""
    m, nt = _nodes(name)
    if not nt:
        return m
    L = nt.links
    E = nt.nodes.new("ShaderNodeEmission")
    E.inputs[0].default_value = (*color, 1)
    E.inputs[1].default_value = emit
    D = nt.nodes.new("ShaderNodeBsdfDiffuse")
    D.inputs[0].default_value = (*color, 1)
    M = nt.nodes.new("ShaderNodeMixShader")
    M.inputs[0].default_value = diff
    L.new(E.outputs[0], M.inputs[1])
    L.new(D.outputs[0], M.inputs[2])
    L.new(M.outputs[0], nt.nodes["Material Output"].inputs[0])
    m.diffuse_color = (*color, 1)
    return m


def outline_mat():
    m = bpy.data.materials.get("EXT_outline_black")
    if m:
        return m
    m, nt = _nodes("EXT_outline_black")
    L = nt.links
    E = nt.nodes.new("ShaderNodeEmission")
    E.inputs[0].default_value = (0, 0, 0, 1)
    T = nt.nodes.new("ShaderNodeBsdfTransparent")
    G = nt.nodes.new("ShaderNodeNewGeometry")
    M = nt.nodes.new("ShaderNodeMixShader")
    L.new(G.outputs["Backfacing"], M.inputs[0])
    L.new(E.outputs[0], M.inputs[1])
    L.new(T.outputs[0], M.inputs[2])
    L.new(M.outputs[0], nt.nodes["Material Output"].inputs[0])
    return m


def add_outline(ob, thick=0.012):
    ob.data.materials.append(outline_mat())
    s = ob.modifiers.new("Outline", "SOLIDIFY")
    s.thickness = thick
    s.offset = 1.0
    s.use_flip_normals = True
    s.material_offset = len(ob.data.materials) - 1
    s.use_rim = False


def M():
    """Shared exterior material library (created once)."""
    d = {}
    d["brick"] = tex("EXT_brick_red", "red_brick_03", 0.55, tint=(1.0, 0.62, 0.48), tint_fac=0.35, hsv=(0.5, 1.25, 1.05), nor=0.8)
    d["brick_paint"] = tex("EXT_brick_painted", "painted_brick", 0.5, tint=(1.0, 0.95, 0.85), tint_fac=0.2, nor=0.7)
    d["asphalt"] = tex("EXT_asphalt", "asphalt_02", 0.25, tint=(0.75, 0.78, 0.86), tint_fac=0.25, rough_mul=0.9, nor=0.6)
    d["pavers"] = tex("EXT_pavers", "concrete_pavers", 0.5, tint=(1.0, 0.82, 0.66), tint_fac=0.3, hsv=(0.5, 1.15, 1.35), nor=0.9)
    d["pavement"] = tex("EXT_pavement", "pavement_02", 0.45, tint=(1.0, 0.94, 0.86), tint_fac=0.25, nor=0.8)
    d["concrete"] = tex("EXT_concrete", "concrete_floor_02", 0.6, tint=(1.0, 0.95, 0.88), tint_fac=0.2, nor=0.6)
    d["grass_ground"] = tex("EXT_grass_ground", "leafy_grass", 0.35, tint=(0.55, 1.0, 0.25), tint_fac=0.45, hsv=(0.5, 1.35, 1.1), nor=0.6)
    d["gravel"] = tex("EXT_gravel_path", "gravel_floor", 0.45, tint=(1.0, 0.85, 0.65), tint_fac=0.35, hsv=(0.5, 1.1, 1.15), nor=0.8)
    d["siding_white"] = tex("EXT_siding_white", "white_planks_clean", 0.5, hsv=(0.5, 0.12, 1.75), nor=0.8, coat=0.15)
    d["planks"] = tex("EXT_planks", "wood_planks", 0.5, tint=(1.0, 0.75, 0.5), tint_fac=0.3, hsv=(0.5, 1.15, 1.0), nor=0.7, coat=0.1)
    d["planks_brown"] = tex("EXT_planks_brown", "brown_planks_05", 0.5, tint=(1.0, 0.8, 0.6), tint_fac=0.2, hsv=(0.5, 1.2, 1.1), nor=0.8)
    d["planks_blue"] = tex("EXT_planks_blue", "blue_painted_planks", 0.5, hsv=(0.5, 1.15, 1.1), nor=0.8)
    d["planks_green"] = tex("EXT_planks_green", "green_rough_planks", 0.5, hsv=(0.5, 1.2, 1.1), nor=0.8)
    d["deck"] = tex("EXT_deck", "wood_floor_deck", 0.5, tint=(1.0, 0.85, 0.65), tint_fac=0.25, hsv=(0.5, 1.1, 1.05), nor=0.6, coat=0.15)
    d["roof"] = tex("EXT_roof_slate", "roof_slates_02", 0.5, tint=(0.75, 0.6, 0.55), tint_fac=0.3, nor=0.8)
    d["curb"] = tex("EXT_curb", "concrete_floor_02", 1.5, tint=(1.0, 0.97, 0.92), tint_fac=0.1, hsv=(0.5, 0.6, 1.2), nor=0.4)
    d["glass"] = mat_shop_glass()
    d["glass_dark"] = paint("EXT_window_dark", (0.05, 0.09, 0.14), 0.05, 0.8, **{"Specular IOR Level": 0.8})
    d["trim_white"] = paint("EXT_trim_white", (0.86, 0.85, 0.8), 0.3, 0.3)
    d["trim_cream"] = paint("EXT_trim_cream", (0.9, 0.82, 0.62), 0.35, 0.25)
    d["metal_black"] = paint("EXT_metal_black", (0.025, 0.028, 0.03), 0.3, 0.3, 0.9)
    d["metal_green"] = paint("EXT_metal_green", (0.03, 0.18, 0.12), 0.3, 0.5, 0.6)
    d["chrome"] = mat_simple("EXT_chrome", (0.85, 0.86, 0.88), 0.1, 1.0)
    d["brass"] = mat_simple("EXT_brass", (0.9, 0.62, 0.25), 0.2, 1.0)
    d["rubber"] = mat_simple("EXT_rubber", (0.02, 0.02, 0.02), 0.6)
    d["bark"] = mat_noise_color("EXT_bark", (0.16, 0.08, 0.035), (0.30, 0.17, 0.08), 8.0, 0.75, bump=0.6)
    d["leaf"] = mat_noise_color("EXT_leaf", (0.05, 0.25, 0.025), (0.28, 0.55, 0.05), 1.4, 0.42, coat=0.35, rand=0.18, sss=0.1, bump=0.25)
    d["leaf_dark"] = mat_noise_color("EXT_leaf_dark", (0.03, 0.16, 0.03), (0.12, 0.38, 0.05), 1.6, 0.45, coat=0.3, rand=0.15, bump=0.25)
    d["hedge"] = mat_noise_color("EXT_hedge", (0.03, 0.18, 0.03), (0.15, 0.42, 0.06), 4.0, 0.5, coat=0.2, rand=0.1, bump=0.5)
    d["soil"] = mat_noise_color("EXT_soil", (0.08, 0.04, 0.02), (0.18, 0.1, 0.05), 6.0, 0.9, bump=0.5)
    d["grass_blade"] = mat_blade("EXT_grass_blade", (0.03, 0.17, 0.02), (0.32, 0.62, 0.08), zmax=0.12)
    d["wheat"] = mat_blade("EXT_wheat_blade", (0.42, 0.28, 0.07), (0.95, 0.72, 0.28), rough=0.5, sss=0.1, rand=0.1, zmax=1.0)
    d["number_black"] = paint("EXT_number_black", (0.02, 0.02, 0.02), 0.3, 0.6)
    d["number_brass"] = d["brass"]
    d["bulb"] = mat_simple("EXT_bulb", (1, 0.9, 0.7), 0.3, **{"Emission Color": (1.0, 0.78, 0.48, 1), "Emission Strength": 6.0})
    d["interior_warm"] = mat_simple("EXT_interior_warm", (0.75, 0.55, 0.38), 0.8, **{"Emission Color": (1.0, 0.78, 0.55, 1), "Emission Strength": 0.4})
    d["shadow"] = mat_simple("EXT_interior_shadow", (0.08, 0.06, 0.05), 0.9)
    return d


# =========================================================== world + sun
def world_and_sun(setname, hdri="kloofendal_48d_partly_cloudy_puresky", cam_strength=1.0, light_strength=0.7, rot_z=0.0,
                  sun_energy=5.0, sun_rot=(50, 0, 30), sun_color=(1.0, 0.93, 0.8), sun_angle=2.0):
    """Sky HDRI (camera rays see it at cam_strength, lighting uses light_strength) + a warm sun lamp in LIGHTS_<set>."""
    sc = bpy.context.scene
    w = bpy.data.worlds.new("EXT_world_" + setname)
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    L = nt.links
    out = nt.nodes.new("ShaderNodeOutputWorld")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(rot_z))
    L.new(tc.outputs["Generated"], mp.inputs["Vector"])
    et = nt.nodes.new("ShaderNodeTexEnvironment")
    p = os.path.join(XH, hdri + ".hdr")
    et.image = bpy.data.images.load(p, check_existing=True)
    L.new(mp.outputs[0], et.inputs["Vector"])
    # saturate the sky a little for the warm/saturated stylised look
    hs = nt.nodes.new("ShaderNodeHueSaturation")
    hs.inputs["Saturation"].default_value = 1.25
    L.new(et.outputs["Color"], hs.inputs["Color"])
    bgc = nt.nodes.new("ShaderNodeBackground")
    bgc.inputs["Strength"].default_value = cam_strength
    bgl = nt.nodes.new("ShaderNodeBackground")
    bgl.inputs["Strength"].default_value = light_strength
    L.new(hs.outputs[0], bgc.inputs["Color"])
    L.new(hs.outputs[0], bgl.inputs["Color"])
    lp = nt.nodes.new("ShaderNodeLightPath")
    mx = nt.nodes.new("ShaderNodeMixShader")
    L.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
    L.new(bgl.outputs[0], mx.inputs[1])
    L.new(bgc.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs["Surface"])
    LC = coll("LIGHTS_" + setname)
    d = bpy.data.lights.new("EXT_sun_" + setname, "SUN")
    d.energy = sun_energy
    d.color = sun_color
    d.angle = math.radians(sun_angle)
    s = bpy.data.objects.new("EXT_sun_" + setname, d)
    LC.objects.link(s)
    s.rotation_euler = tuple(math.radians(a) for a in sun_rot)
    return [s.name]


def area_light(setname, name, energy, loc, aim, size=2.0, color=(1, 1, 1)):
    LC = coll("LIGHTS_" + setname)
    d = bpy.data.lights.new(name, "AREA")
    d.energy = energy
    d.size = size
    d.color = color
    o = bpy.data.objects.new(name, d)
    LC.objects.link(o)
    o.location = loc
    o.rotation_euler = (V(aim) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    return o.name


def cam(pos, look, fov):
    return {"pos": tuple(pos), "look": tuple(look), "fov_y_deg": fov}


# =========================================================== scatter (geometry nodes)
def scatter(emitter, src_coll, density, seed=0, scale=(0.8, 1.2), tilt=0.12, keep_base=False, align=False):
    """Instance the children of src_coll randomly over emitter's faces (cheap Cycles instances)."""
    ng = bpy.data.node_groups.new("EXT_scatter", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = ng.nodes, ng.links
    gi = N.new("NodeGroupInput")
    go = N.new("NodeGroupOutput")
    dp = N.new("GeometryNodeDistributePointsOnFaces")
    dp.inputs["Density"].default_value = density
    dp.inputs["Seed"].default_value = seed
    L.new(gi.outputs[0], dp.inputs["Mesh"])
    ci = N.new("GeometryNodeCollectionInfo")
    ci.inputs["Collection"].default_value = src_coll
    ci.inputs["Separate Children"].default_value = True
    ci.inputs["Reset Children"].default_value = True
    ip = N.new("GeometryNodeInstanceOnPoints")
    ip.inputs["Pick Instance"].default_value = True
    L.new(dp.outputs["Points"], ip.inputs["Points"])
    L.new(ci.outputs[0], ip.inputs["Instance"])
    rv = N.new("FunctionNodeRandomValue")
    rv.data_type = "FLOAT_VECTOR"
    rv.inputs[0].default_value = (-tilt, -tilt, 0)
    rv.inputs[1].default_value = (tilt, tilt, 6.283)
    rv.inputs["Seed"].default_value = seed + 1
    L.new(rv.outputs[0], ip.inputs["Rotation"])
    rs = N.new("FunctionNodeRandomValue")
    rs.data_type = "FLOAT"
    fl = [s for s in rs.inputs if s.name == "Min" and s.type == "VALUE"]
    fx = [s for s in rs.inputs if s.name == "Max" and s.type == "VALUE"]
    fl[0].default_value = scale[0]
    fx[0].default_value = scale[1]
    rs.inputs["Seed"].default_value = seed + 2
    so = [s for s in rs.outputs if s.type == "VALUE" and s.enabled]
    L.new(so[0], ip.inputs["Scale"])
    ri = N.new("FunctionNodeRandomValue")
    ri.data_type = "INT"
    ii = [s for s in ri.inputs if s.name == "Max" and s.type == "INT"]
    ii[0].default_value = 1000
    ri.inputs["Seed"].default_value = seed + 3
    io = [s for s in ri.outputs if s.type == "INT" and s.enabled]
    L.new(io[0], ip.inputs["Instance Index"])
    if keep_base:
        j = N.new("GeometryNodeJoinGeometry")
        L.new(gi.outputs[0], j.inputs[0])
        L.new(ip.outputs[0], j.inputs[0])
        L.new(j.outputs[0], go.inputs[0])
    else:
        L.new(ip.outputs[0], go.inputs[0])
    mod = emitter.modifiers.new("Scatter", "NODES")
    mod.node_group = ng
    return mod


def emitter_poly(name, pts, z, C, cuts=None):
    """Flat polygon used only as a scatter source (its own surface is replaced by instances)."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x, y, z) for x, y in pts], [], [list(range(len(pts)))])
    ob = _obj(name, me, C)
    return ob


def emitter_rect(name, x0, x1, y0, y1, z, C):
    return emitter_poly(name, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z, C)


# ---- scatter sources
def grass_tufts():
    C = bpy.data.collections.get("EXTSRC_grass")
    if C and C.objects:
        return C
    C = hidden_coll("EXTSRC_grass")
    m = M_["grass_blade"]
    r = random.Random(3)
    for t in range(4):
        bm = bmesh.new()
        for i in range(9 + t * 2):
            a = r.uniform(0, 6.283)
            h = r.uniform(0.06, 0.14)
            w = r.uniform(0.006, 0.01)
            lean = r.uniform(0.1, 0.5)
            ox, oy = r.uniform(-0.03, 0.03), r.uniform(-0.03, 0.03)
            d = V((math.cos(a), math.sin(a), 0))
            side = V((-d.y, d.x, 0))
            prev = None
            pts = []
            for k in range(4):
                f = k / 3
                c = V((ox, oy, 0)) + d * (lean * h * f * f) + V((0, 0, h * f))
                ww = w * (1 - f) + 0.0008
                pts.append((bm.verts.new(c - side * ww), bm.verts.new(c + side * ww)))
            for k in range(3):
                bm.faces.new((pts[k][0], pts[k][1], pts[k + 1][1], pts[k + 1][0]))
        me = bpy.data.meshes.new(f"EXT_grasstuft{t}")
        bm.to_mesh(me)
        bm.free()
        _smooth(me)
        ob = bpy.data.objects.new(f"EXT_grasstuft{t}", me)
        ob.data.materials.append(m)
        C.objects.link(ob)
    return C


def flower_sources(colors=None):
    C = bpy.data.collections.get("EXTSRC_flowers")
    if C and C.objects:
        return C
    C = hidden_coll("EXTSRC_flowers")
    colors = colors or [(0.95, 0.15, 0.25), (1.0, 0.75, 0.05), (0.95, 0.45, 0.7), (0.98, 0.95, 0.9), (0.5, 0.25, 0.9), (1.0, 0.4, 0.05)]
    stem = M_["leaf_dark"]
    centre = paint("EXT_flower_centre", (0.9, 0.6, 0.05), 0.5, 0.2)
    for i, c in enumerate(colors):
        pm = paint(f"EXT_petal_{i}", c, 0.4, 0.35, **{"Subsurface Weight": 0.15})
        mb = MB()
        h = 0.12 + 0.03 * (i % 3)
        mb.cyl(0.003, 0.003, h, loc=(0, 0, h / 2), segs=5, mi=0)
        for k in range(6):
            a = k / 6 * 6.283
            mb.sphere(0.011, loc=(math.cos(a) * 0.012, math.sin(a) * 0.012, h), scale=(1.0, 0.6, 0.35), segs=8, rings=5, mi=1)
        mb.sphere(0.007, loc=(0, 0, h + 0.003), segs=8, rings=5, mi=2)
        mb.sphere(0.018, loc=(0.012, 0, h * 0.4), scale=(1.0, 0.4, 0.15), segs=6, rings=4, mi=0)
        me_ob = mb.obj(f"EXT_flower{i}", C, [stem, pm, centre], smooth=True)
    return C


def wheat_sources():
    C = bpy.data.collections.get("EXTSRC_wheat")
    if C and C.objects:
        return C
    C = hidden_coll("EXTSRC_wheat")
    r = random.Random(5)
    m = M_["wheat"]
    for t in range(3):
        mb = MB()
        for i in range(5):
            ox, oy = r.uniform(-0.05, 0.05), r.uniform(-0.05, 0.05)
            h = r.uniform(0.75, 1.0)
            lean = V((r.uniform(-0.06, 0.06), r.uniform(-0.06, 0.06), 0))
            mb.cyl(0.004, 0.003, h, loc=(ox + lean.x / 2, oy + lean.y / 2, h / 2), rot=(-lean.y * 1.2, lean.x * 1.2, 0), segs=5)
            top = V((ox, oy, h)) + lean
            for k in range(7):
                z = top.z + 0.012 * k
                for s in (-1, 1):
                    mb.sphere(0.0065, loc=(top.x + s * 0.0055, top.y, z), scale=(0.7, 0.7, 1.4), segs=6, rings=4)
            mb.cyl(0.0006, 0.0006, 0.06, loc=(top.x, top.y, top.z + 0.11), segs=3)
        ob = mb.obj(f"EXT_wheat{t}", C, [m], smooth=True)
    return C


def grass_field(name, pts, C, density=900, z=0.0, seed=1, flowers=0.0, gscale=(0.6, 1.2)):
    e = emitter_poly(name, pts, z, C)
    scatter(e, grass_tufts(), density, seed, scale=gscale, tilt=0.25)
    if flowers:
        f = emitter_poly(name + "_flowers", pts, z, C)
        scatter(f, flower_sources(), flowers, seed + 9, scale=(0.8, 1.4), tilt=0.2)
    return e


def wheat_field(name, pts, C, density=110, z=0.0, seed=2):
    e = emitter_poly(name, pts, z, C)
    scatter(e, wheat_sources(), density, seed, scale=(0.85, 1.2), tilt=0.12)
    # golden ground under the stalks
    me = bpy.data.meshes.new(name + "_ground")
    me.from_pydata([(x, y, z - 0.01) for x, y in pts], [], [list(range(len(pts)))])
    g = _obj(name + "_ground", me, C)
    g.data.materials.append(mat_noise_color("EXT_wheat_ground", (0.45, 0.3, 0.08), (0.72, 0.52, 0.18), 0.5, 0.8))
    return e


# =========================================================== props / set dressing builders
def tree(name, C, loc, h=5.0, crown=1.8, seed=0, leaf=None, blobs=14, trunk_r=0.13):
    """Stylised game-look tree: tapered trunk + branches + clustered, displaced, glossy leaf blobs."""
    r = random.Random(seed)
    x, y, z = loc
    T = coll(name, C)
    trunk_h = h - crown * 1.1
    lathe(name + "_trunk", [(0.0, 0), (trunk_r * 1.5, 0), (trunk_r * 1.1, 0.25), (trunk_r, 0.6), (trunk_r * 0.75, trunk_h), (trunk_r * 0.5, trunk_h + 0.6), (0.0, trunk_h + 0.62)],
          T, [M_["bark"]], segs=14, loc=(x, y, z))
    top = V((x, y, z + trunk_h))
    cc = V((x, y, z + trunk_h + crown * 0.75))
    for b in range(4):
        a = b / 4 * 6.283 + r.uniform(-0.4, 0.4)
        end = cc + V((math.cos(a) * crown * 0.55, math.sin(a) * crown * 0.55, r.uniform(-0.2, 0.4)))
        tube(name + f"_branch{b}", smooth_path([top - V((0, 0, 0.4)), top.lerp(end, 0.5) + V((0, 0, 0.2)), end], 6), trunk_r * 0.35, T, M_["bark"], res=2)
    lm = leaf or M_["leaf"]
    tx = bpy.data.textures.get("EXT_leafnoise") or bpy.data.textures.new("EXT_leafnoise", "CLOUDS")
    tx.noise_scale = 0.35
    for i in range(blobs):
        u = r.uniform(0, 6.283)
        v = r.uniform(-0.6, 1.0)
        rr = crown * r.uniform(0.35, 0.58)
        p = cc + V((math.cos(u) * crown * 0.62 * math.sqrt(1 - min(0.95, v * v * 0.5)), math.sin(u) * crown * 0.62, v * crown * 0.45))
        if i == 0:
            p, rr = cc + V((0, 0, crown * 0.15)), crown * 0.72
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=rr, location=p)
        o = bpy.context.object
        o.name = name + f"_leaves{i}"
        o.scale = (1.0, 1.0, r.uniform(0.75, 0.95))
        dm = o.modifiers.new("d", "DISPLACE")
        dm.texture = tx
        dm.strength = rr * 0.35
        dm.texture_coords = "GLOBAL"
        o.modifiers.new("s", "SUBSURF").levels = 1
        _smooth(o.data)
        o.data.materials.append(lm)
        _link(o, T)
    return T


def shrub(name, C, loc, r=0.45, seed=0, mat=None, n=5, flat=0.75, flowers=None):
    rnd = random.Random(seed)
    tx = bpy.data.textures.get("EXT_shrubnoise") or bpy.data.textures.new("EXT_shrubnoise", "CLOUDS")
    tx.noise_scale = 0.12
    obs = []
    for i in range(n):
        p = V(loc) + V((rnd.uniform(-r, r) * 0.6, rnd.uniform(-r, r) * 0.6, r * 0.5 + rnd.uniform(0, r * 0.3)))
        rr = r * rnd.uniform(0.5, 0.75)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=rr, location=p)
        o = bpy.context.object
        o.name = name + f"_{i}"
        o.scale = (1, 1, flat)
        dm = o.modifiers.new("d", "DISPLACE")
        dm.texture = tx
        dm.strength = rr * 0.3
        dm.texture_coords = "GLOBAL"
        _smooth(o.data)
        o.data.materials.append(mat or M_["hedge"])
        _link(o, C)
        obs.append(o)
    if flowers:
        for i in range(int(r * 30)):
            u = rnd.uniform(0, 6.283)
            v = rnd.uniform(0.2, 1.0)
            p = V(loc) + V((math.cos(u) * r * 0.75 * v, math.sin(u) * r * 0.75 * v, r * (0.55 + 0.4 * (1 - v)) * flat + 0.1))
            sphere(name + f"_bloom{i}", 0.028, p, flowers[i % len(flowers)], C, scale=(1, 1, 0.6), segs=8, rings=5)
    return obs


def planter(name, C, loc, size=(0.9, 0.35, 0.42), wood=None, seed=0, flowers=True):
    """Wooden planter box with soil, shrub blobs and coloured blooms."""
    x, y, z = loc
    w, d, h = size
    wm = wood or M_["planks_brown"]
    box(name + "_box", (w, d, h), (x, y, z + h / 2), wm, C, bevel=0.012)
    box(name + "_rim", (w + 0.04, d + 0.04, 0.04), (x, y, z + h), wm, C, bevel=0.01)
    box(name + "_soil", (w - 0.04, d - 0.04, 0.02), (x, y, z + h - 0.01), M_["soil"], C, bevel=0)
    bl = [paint("EXT_bloom_red", (0.85, 0.05, 0.12), 0.4, 0.3), paint("EXT_bloom_yel", (1.0, 0.72, 0.03), 0.4, 0.3),
          paint("EXT_bloom_pink", (0.95, 0.4, 0.65), 0.4, 0.3), paint("EXT_bloom_white", (0.95, 0.93, 0.88), 0.4, 0.3)]
    nb = max(2, int(w / 0.28))
    for i in range(nb):
        px = x - w / 2 + (i + 0.5) * w / nb
        shrub(name + f"_shrub{i}", C, (px, y, z + h - 0.12), r=min(0.24, w / nb * 0.75), seed=seed + i, n=3, flowers=bl[i % 2::2] if flowers else None, mat=M_["leaf"])


def potted_plant(name, C, loc, seed=0, h=0.45, color=(0.75, 0.32, 0.14)):
    x, y, z = loc
    pm = paint(f"EXT_pot_{color}", color, 0.45, 0.3)
    lathe(name + "_pot", [(0, 0), (0.13, 0), (0.17, h), (0.19, h), (0.19, h + 0.04), (0.165, h + 0.04), (0.0, h + 0.02)], C, [pm], segs=28, loc=(x, y, z))
    shrub(name + "_leaf", C, (x, y, z + h - 0.05), r=0.32, seed=seed, n=4, mat=M_["leaf"], flat=0.95)


def lamp_post(name, C, loc, h=4.2, rot=0.0):
    """Classic black cast-iron street lamp (procedural)."""
    x, y, z = loc
    mb = M_["metal_black"]
    lathe(name + "_base", [(0, 0), (0.2, 0), (0.2, 0.08), (0.16, 0.12), (0.14, 0.5), (0.1, 0.6), (0.075, 0.75), (0.06, h - 0.5), (0.08, h - 0.45), (0.08, h - 0.4), (0.05, h - 0.35), (0.0, h - 0.35)], C, [mb], segs=16, loc=(x, y, z))
    for k in range(3):
        cyl(name + f"_ring{k}", 0.085, 0.035, (x, y, z + 0.9 + k * 0.05), mb, C, segs=16, bevel=0.008)
    # lantern head
    hz = z + h - 0.35
    lathe(name + "_head", [(0, 0), (0.07, 0), (0.1, 0.06), (0.2, 0.42), (0.23, 0.44), (0.23, 0.48), (0.08, 0.6), (0.03, 0.7), (0.0, 0.72)], C, [mb], segs=8, loc=(x, y, hz))
    lathe(name + "_glass", [(0, 0.06), (0.09, 0.07), (0.185, 0.42), (0.0, 0.42)], C, [paint("EXT_lamp_glass", (1.0, 0.92, 0.75), 0.15, 0.6, **{"Emission Color": (1.0, 0.8, 0.5, 1), "Emission Strength": 0.8})], segs=8, loc=(x, y, hz + 0.005))
    for k in range(4):
        a = k / 4 * 6.283 + math.pi / 4
        tube(name + f"_rib{k}", [(x + math.cos(a) * 0.1, y + math.sin(a) * 0.1, hz + 0.06), (x + math.cos(a) * 0.21, y + math.sin(a) * 0.21, hz + 0.44)], 0.008, C, mb, res=1)
    # scroll arms
    for s in (-1, 1):
        pts = [(x, y, z + h - 0.9)] + [(x + s * (0.1 + 0.12 * math.sin(t / 8 * math.pi)), y, z + h - 0.9 + 0.5 * t / 8) for t in range(1, 9)]
        tube(name + f"_scroll{s}", pts, 0.014, C, mb, res=2)
    return C


def bench(name, C, loc, rot_z=0.0, length=1.6, wood=None):
    """Park bench: cast-iron sides, painted wooden slats.  Seat top at z+0.45, origin at front-centre floor."""
    x, y, z = loc
    R = Matrix.Rotation(rot_z, 4, "Z")
    T = Matrix.Translation(loc) @ R
    wood = wood or paint("EXT_bench_wood", (0.55, 0.26, 0.09), 0.45, 0.35)
    iron = M_["metal_black"]
    objs = []
    for i in range(5):
        objs.append(lbox(name + f"_seat{i}", (length, 0.075, 0.035), (0, 0.04 + i * 0.085, 0.44), wood, C, bevel=0.012))
    for i in range(3):
        objs.append(lbox(name + f"_back{i}", (length, 0.03, 0.09), (0, 0.47 + i * 0.03, 0.6 + i * 0.12), wood, C, rot=(math.radians(-14), 0, 0), bevel=0.012))
    for s in (-1, 1):
        sx = s * (length / 2 - 0.12)
        objs.append(tube(name + f"_leg{s}", [(sx, -0.02, 0.0), (sx, 0.05, 0.2), (sx, 0.12, 0.42), (sx, 0.45, 0.42), (sx, 0.42, 0.2), (sx, 0.48, 0.0)], 0.022, C, iron, res=2))
        objs.append(tube(name + f"_backleg{s}", [(sx, 0.45, 0.42), (sx, 0.5, 0.6), (sx, 0.55, 0.88)], 0.02, C, iron, res=2))
        objs.append(tube(name + f"_arm{s}", smooth_path([(sx + s * 0.02, 0.45, 0.62), (sx + s * 0.03, 0.2, 0.65), (sx + s * 0.03, 0.0, 0.62), (sx + s * 0.03, 0.0, 0.44)], 5), 0.02, C, iron, res=2))
    for o in objs:
        o.matrix_basis = T @ o.matrix_basis
    return objs


def bicycle(name, C, loc, rot_z=0.0, color=(0.05, 0.45, 0.55)):
    """Parked city bike with basket (origin at ground between wheels), along local X."""
    fm = paint("EXT_bike_" + name, color, 0.25, 0.8)
    T = Matrix.Translation(loc) @ Matrix.Rotation(rot_z, 4, "Z")
    objs = []
    R = 0.34
    for i, wx in enumerate((-0.52, 0.52)):
        bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=0.022, major_segments=40, minor_segments=8, location=(wx, 0, R), rotation=(math.pi / 2, 0, 0))
        t = bpy.context.object
        t.name = name + f"_tyre{i}"
        t.data.materials.append(M_["rubber"])
        _smooth(t.data)
        _link(t, C)
        objs.append(t)
        bpy.ops.mesh.primitive_torus_add(major_radius=R - 0.03, minor_radius=0.008, major_segments=40, minor_segments=6, location=(wx, 0, R), rotation=(math.pi / 2, 0, 0))
        rim = bpy.context.object
        rim.name = name + f"_rim{i}"
        rim.data.materials.append(M_["chrome"])
        _link(rim, C)
        objs.append(rim)
        for k in range(12):
            a = k / 12 * 6.283
            objs.append(tube(name + f"_spoke{i}_{k}", [(wx, 0, R), (wx + math.cos(a) * (R - 0.03), 0, R + math.sin(a) * (R - 0.03))], 0.0018, C, M_["chrome"], res=0))
        objs.append(cyl(name + f"_hub{i}", 0.025, 0.07, (wx, 0, R), M_["chrome"], C, rot=(math.pi / 2, 0, 0)))
    P = {"bb": (-0.02, 0, 0.3), "seat": (-0.15, 0, 0.82), "head": (0.38, 0, 0.8), "rear": (-0.52, 0, R), "front": (0.52, 0, R)}
    for a, b in (("bb", "seat"), ("bb", "head"), ("seat", "rear"), ("bb", "rear"), ("head", "front")):
        objs.append(tube(name + f"_f_{a}{b}", [P[a], P[b]], 0.02, C, fm, res=2))
    objs.append(tube(name + "_seatpost", [P["seat"], (-0.17, 0, 0.92)], 0.012, C, M_["chrome"], res=1))
    objs.append(sphere(name + "_saddle", 0.1, (-0.19, 0, 0.94), paint("EXT_saddle", (0.35, 0.16, 0.06), 0.4, 0.3), C, scale=(1.3, 0.6, 0.3)))
    objs.append(tube(name + "_stem", [P["head"], (0.36, 0, 1.0)], 0.014, C, M_["chrome"], res=1))
    objs.append(tube(name + "_bars", smooth_path([(0.2, -0.28, 1.02), (0.34, -0.22, 1.0), (0.36, 0, 1.0), (0.34, 0.22, 1.0), (0.2, 0.28, 1.02)], 4), 0.012, C, M_["chrome"], res=1))
    for s in (-1, 1):
        objs.append(cyl(name + f"_grip{s}", 0.017, 0.1, (0.21, s * 0.25, 1.02), M_["rubber"], C, rot=(math.pi / 2, 0, 0)))
    # wicker basket
    bk = paint("EXT_basket", (0.6, 0.38, 0.15), 0.7, 0.1)
    objs.append(lbox(name + "_basket", (0.3, 0.36, 0.22), (0.5, 0, 0.98), bk, C, bevel=0.03))
    objs.append(tube(name + "_fender", [(0.52 + math.cos(a) * (R + 0.04), 0, R + math.sin(a) * (R + 0.04)) for a in [math.radians(d) for d in range(20, 160, 10)]], 0.03, C, fm, res=1))
    objs.append(sphere(name + "_bell", 0.025, (0.3, 0.18, 1.03), M_["chrome"], C))
    objs.append(tube(name + "_kick", [(-0.05, 0.04, 0.3), (-0.1, 0.18, 0.0)], 0.01, C, M_["chrome"], res=1))
    tilt = Matrix.Rotation(math.radians(-6), 4, "X")
    for o in objs:
        o.matrix_basis = T @ tilt @ o.matrix_basis
    return objs


def hydrant(name, C, loc, color=(0.8, 0.08, 0.05)):
    x, y, z = loc
    m = paint("EXT_hydrant", color, 0.3, 0.6)
    lathe(name, [(0, 0), (0.14, 0), (0.14, 0.05), (0.11, 0.06), (0.1, 0.5), (0.12, 0.52), (0.12, 0.56), (0.1, 0.58), (0.09, 0.66), (0.05, 0.72), (0.02, 0.76), (0.0, 0.77)], C, [m], segs=24, loc=(x, y, z))
    for s in (-1, 1):
        cyl(name + f"_nozzle{s}", 0.045, 0.1, (x + s * 0.13, y, z + 0.42), m, C, rot=(0, math.pi / 2, 0), bevel=0.01)
    cyl(name + "_front", 0.06, 0.1, (x, y - 0.13, z + 0.38), m, C, rot=(math.pi / 2, 0, 0), bevel=0.01)


def trash_can(name, C, loc):
    x, y, z = loc
    g = M_["metal_green"]
    lathe(name, [(0, 0.02), (0.24, 0.02), (0.26, 0.05), (0.26, 0.85), (0.28, 0.88), (0.28, 0.92), (0.0, 0.95)], C, [g], segs=28, loc=(x, y, z))
    for k in range(3):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.265, minor_radius=0.012, location=(x, y, z + 0.2 + k * 0.28))
        t = bpy.context.object
        t.data.materials.append(g)
        _link(t, C)


def awning(name, C, x0, x1, y_wall, z_top, depth=1.0, drop=0.55, c1=(0.85, 0.08, 0.08), c2=(0.95, 0.92, 0.85)):
    """Sloped striped canvas awning with scalloped valance and iron arms."""
    m = mat_stripes(f"EXT_awning_{name}", c1, c2, freq=1 / 0.25)
    me = bpy.data.meshes.new(name)
    yf = y_wall - depth
    zf = z_top - drop
    nx = max(2, int((x1 - x0) / 0.25))
    verts, faces = [], []
    for i in range(nx + 1):
        x = x0 + (x1 - x0) * i / nx
        for j in range(5):
            t = j / 4
            sag = 0.04 * math.sin(t * math.pi)
            verts.append((x, y_wall + (yf - y_wall) * t, z_top + (zf - z_top) * t - sag))
    for i in range(nx):
        for j in range(4):
            a = i * 5 + j
            faces.append((a, a + 5, a + 6, a + 1))
    me.from_pydata(verts, [], faces)
    ob = _obj(name, me, C)
    ob.data.materials.append(m)
    s = ob.modifiers.new("sol", "SOLIDIFY")
    s.thickness = 0.012
    ob.modifiers.new("sub", "SUBSURF").levels = 1
    _smooth(ob.data)
    # valance: scallops
    nsc = int((x1 - x0) / 0.25)
    for i in range(nsc):
        cx = x0 + (i + 0.5) * (x1 - x0) / nsc
        mb = MB()
        mb.cyl(0.125, 0.125, 0.01, loc=(0, 0, 0), rot=(math.pi / 2, 0, 0), segs=20)
        sc = mb.obj(name + f"_sc{i}", C, [m], loc=(cx, yf, zf - 0.04))
        sc.scale = (1, 1, 0.9)
        box(name + f"_scband{i}", ((x1 - x0) / nsc, 0.012, 0.12), (cx, yf, zf - 0.02), m, C, bevel=0.003)
        # cut lower half by making a half-disc: simple approach - squash below centre handled by band overlap
    for s in (x0 + 0.05, x1 - 0.05):
        tube(name + f"_arm{s:.2f}", [(s, y_wall, z_top - drop * 1.6), (s, yf + 0.02, zf - 0.01)], 0.012, C, M_["metal_black"], res=1)
    return ob


def shop_display(name, C, x0, x1, y0, z0, seed=0, kind=0):
    """Colourful display inside a shop window (no words): shelves + goods; kind 0 bakery cakes, 1 books/boxes, 2 plants/vases, 3 clothes."""
    r = random.Random(seed)
    w = x1 - x0
    cols = [(0.9, 0.2, 0.3), (0.98, 0.7, 0.1), (0.2, 0.55, 0.85), (0.3, 0.7, 0.35), (0.95, 0.5, 0.65), (0.6, 0.35, 0.85), (0.98, 0.95, 0.88), (1.0, 0.45, 0.1)]
    mats = [paint(f"EXT_goods_{i}", c, 0.35, 0.45) for i, c in enumerate(cols)]
    shelf = paint("EXT_shelf_wood", (0.55, 0.32, 0.15), 0.4, 0.3)
    # display podium + 2 shelves
    box(name + "_podium", (w - 0.1, 0.5, z0 + 0.0 - 0.0 + 0.05), ((x0 + x1) / 2, y0 + 0.3, z0 + 0.025), shelf, C, bevel=0.01)
    for k, sz in enumerate((0.55, 1.05)):
        box(name + f"_shelf{k}", (w - 0.2, 0.3, 0.03), ((x0 + x1) / 2, y0 + 0.65, z0 + sz), shelf, C, bevel=0.005)
    n = int(w / 0.22)
    for k, sz in enumerate((0.05, 0.57, 1.07)):
        yy = y0 + (0.3 if k == 0 else 0.65)
        for i in range(n - (1 if k else 0)):
            px = x0 + 0.15 + (i + r.uniform(-0.1, 0.1)) * (w - 0.3) / max(1, n - 1)
            m = mats[r.randrange(len(mats))]
            if kind == 0:  # cakes / pastries
                hh = r.uniform(0.08, 0.16)
                cyl(name + f"_cake{k}{i}", r.uniform(0.06, 0.09), hh, (px, yy, z0 + sz + hh / 2), m, C, segs=20, bevel=0.015)
                sphere(name + f"_cherry{k}{i}", 0.018, (px, yy, z0 + sz + hh + 0.015), mats[0], C, segs=10, rings=6)
            elif kind == 1:  # stacked boxes / books
                for j in range(r.randint(1, 3)):
                    bw, bh = r.uniform(0.1, 0.16), r.uniform(0.04, 0.09)
                    lbox(name + f"_bx{k}{i}{j}", (bw, 0.14, bh), (px, yy, z0 + sz + bh / 2 + j * 0.095), mats[(i + j + k) % len(mats)], C, rot=(0, 0, r.uniform(-0.3, 0.3)), bevel=0.008)
            elif kind == 2:  # vases with plants
                hh = r.uniform(0.12, 0.25)
                lathe(name + f"_vase{k}{i}", [(0, 0), (0.04, 0), (0.06, hh * 0.5), (0.03, hh), (0.035, hh + 0.01), (0, hh)], C, [m], segs=20, loc=(px, yy, z0 + sz))
                if r.random() < 0.6:
                    sphere(name + f"_vplant{k}{i}", 0.07, (px, yy, z0 + sz + hh + 0.05), M_["leaf"], C, segs=10, rings=6)
            else:  # folded clothes stacks + hats
                for j in range(r.randint(2, 4)):
                    lbox(name + f"_cl{k}{i}{j}", (0.16, 0.13, 0.03), (px, yy, z0 + sz + 0.015 + j * 0.032), mats[(i * 3 + j) % len(mats)], C, bevel=0.012)
    # a hanging pendant lamp
    for px in (x0 + w * 0.3, x0 + w * 0.7):
        sphere(name + f"_pend{px:.2f}", 0.06, (px, y0 + 0.7, z0 + 1.6), M_["bulb"], C, segs=12, rings=8)
        tube(name + f"_cord{px:.2f}", [(px, y0 + 0.7, z0 + 1.66), (px, y0 + 0.7, z0 + 2.2)], 0.004, C, M_["metal_black"], res=0)


def window_unit(name, C, cx, y, z0, w, h, frame, sill=True, curtain=None, box_flowers=False, shutters=None, mullions=(1, 1)):
    """Upper-floor window: deep frame, glass, mullions, sill, lintel, optional curtains/flower box/shutters. Face plane y."""
    ft = 0.07
    box(name + "_lintel", (w + 0.2, 0.12, 0.12), (cx, y - 0.03, z0 + h + 0.08), frame, C, bevel=0.01)
    for s in (-1, 1):
        box(name + f"_jamb{s}", (ft, 0.14, h), (cx + s * (w / 2 - ft / 2), y - 0.02, z0 + h / 2), frame, C, bevel=0.008)
    box(name + "_head", (w, 0.14, ft), (cx, y - 0.02, z0 + h - ft / 2), frame, C, bevel=0.008)
    box(name + "_bottom", (w, 0.14, ft), (cx, y - 0.02, z0 + ft / 2), frame, C, bevel=0.008)
    for i in range(1, mullions[0] + 1):
        box(name + f"_mv{i}", (0.035, 0.05, h), (cx - w / 2 + i * w / (mullions[0] + 1), y + 0.1, z0 + h / 2), frame, C, bevel=0.004)
    for i in range(1, mullions[1] + 1):
        box(name + f"_mh{i}", (w, 0.05, 0.035), (cx, y + 0.1, z0 + i * h / (mullions[1] + 1)), frame, C, bevel=0.004)
    for s in (-1, 1):
        box(name + f"_reveal{s}", (0.02, 0.3, h), (cx + s * (w / 2 + 0.005), y + 0.15, z0 + h / 2), frame, C, bevel=0)
    vplane(name + "_glass", cx - w / 2, cx + w / 2, z0, z0 + h, y + 0.12, M_["glass"], C)
    # room behind: dim interior + curtains
    vplane(name + "_room", cx - w / 2 - 0.1, cx + w / 2 + 0.1, z0 - 0.1, z0 + h + 0.1, y + 0.6, M_["shadow"], C)
    if curtain:
        cm = mat_fabric(f"EXT_curtain_{curtain}", curtain, 0.9, 0.5, 0.4, 6.0)
        for s in (-1, 1):
            cv = cyl(name + f"_curt{s}", 0.09, h * 0.95, (cx + s * (w / 2 - 0.12), y + 0.2, z0 + h * 0.5), cm, C, segs=12)
            cv.scale = (1.0, 0.5, 1.0)
    if sill:
        box(name + "_sill", (w + 0.16, 0.18, 0.05), (cx, y - 0.07, z0 - 0.02), frame, C, bevel=0.01)
    if box_flowers:
        planter(name + "_fbox", C, (cx, y - 0.2, z0 - 0.3), size=(w, 0.2, 0.26), seed=int(cx * 10) % 97)
    if shutters:
        for s in (-1, 1):
            sx = cx + s * (w / 2 + 0.22)
            box(name + f"_shut{s}", (0.36, 0.05, h + 0.05), (sx, y - 0.04, z0 + h / 2), shutters, C, bevel=0.008)
            for k in range(int(h / 0.08)):
                box(name + f"_slat{s}{k}", (0.3, 0.02, 0.012), (sx, y - 0.075, z0 + 0.06 + k * 0.08), shutters, C, rot=(math.radians(-30), 0, 0), bevel=0)


def shopfront(name, C, x0, x1, y, floors=2, wall=None, trim=None, awn=((0.85, 0.08, 0.08), (0.95, 0.92, 0.85)), seed=0, kind=0, door_side=1, floor_h=3.0, curtains=None, flowerboxes=True):
    """One shop building with its front face on plane y (facing -Y). Ground floor: shop window+door+sign board+awning."""
    r = random.Random(seed)
    wall = wall or M_["brick"]
    trim = trim or M_["trim_white"]
    w = x1 - x0
    H = floors * floor_h + 0.6
    cx = (x0 + x1) / 2
    # wall mass behind the facade + upper wall
    gh = 3.0
    box(name + "_massmid", (w, 6.0, 0.7), (cx, y + 3.0, gh + 0.35), wall, C, bevel=0.0)
    box(name + "_massg", (w, 4.0, gh), (cx, y + 3.7, gh / 2), wall, C, bevel=0.0)
    for s in (x0, x1):
        box(name + f"_side{s:.1f}", (0.06, 1.7, gh), (s, y + 0.85, gh / 2), wall, C, bevel=0.0)
    # ground floor frame (painted shopfront)
    pil = 0.28
    for s in (x0 + pil / 2, x1 - pil / 2):
        box(name + f"_pilaster{s:.1f}", (pil, 0.22, gh), (s, y - 0.1, gh / 2), trim, C, bevel=0.015)
        box(name + f"_pilcap{s:.1f}", (pil + 0.08, 0.28, 0.1), (s, y - 0.1, gh + 0.05), trim, C, bevel=0.01)
        box(name + f"_pilbase{s:.1f}", (pil + 0.06, 0.26, 0.25), (s, y - 0.1, 0.125), trim, C, bevel=0.01)
    # sign board (blank, framed) + cornice
    box(name + "_signboard", (w, 0.12, 0.62), (cx, y - 0.08, gh + 0.32), trim, C, bevel=0.01)
    sb = paint(f"EXT_signpanel_{name}", awn[0] if len(awn) else (0.1, 0.3, 0.4), 0.3, 0.6)
    box(name + "_signpanel", (w - 0.9, 0.04, 0.38), (cx, y - 0.15, gh + 0.32), sb, C, bevel=0.01)
    box(name + "_signcorn", (w + 0.1, 0.24, 0.08), (cx, y - 0.12, gh + 0.66), trim, C, bevel=0.01)
    # door + window layout
    dw = 1.0
    if door_side > 0:
        dx0, dx1 = x1 - pil - dw - 0.08, x1 - pil - 0.08
        wx0, wx1 = x0 + pil, dx0 - 0.1
    else:
        dx0, dx1 = x0 + pil + 0.08, x0 + pil + 0.08 + dw
        wx0, wx1 = dx1 + 0.1, x1 - pil
    # kick plate + display window
    box(name + "_kick", (wx1 - wx0, 0.16, 0.55), ((wx0 + wx1) / 2, y - 0.06, 0.275), trim, C, bevel=0.01)
    box(name + "_wsill", (wx1 - wx0 + 0.04, 0.22, 0.05), ((wx0 + wx1) / 2, y - 0.08, 0.57), trim, C, bevel=0.01)
    for xx in (wx0, wx1):
        box(name + f"_wpost{xx:.1f}", (0.08, 0.14, gh - 0.55), (xx, y - 0.04, 0.55 + (gh - 0.55) / 2), trim, C, bevel=0.008)
    box(name + "_transom", (wx1 - wx0, 0.14, 0.07), ((wx0 + wx1) / 2, y - 0.04, gh - 0.55), trim, C, bevel=0.006)
    nm = max(1, int((wx1 - wx0) / 1.1))
    for i in range(1, nm):
        box(name + f"_wmull{i}", (0.05, 0.1, gh - 1.1), (wx0 + i * (wx1 - wx0) / nm, y - 0.02, 0.57 + (gh - 1.12) / 2), trim, C, bevel=0.005)
    vplane(name + "_wglass", wx0, wx1, 0.57, gh, y, M_["glass"], C)
    # interior of the shop
    inner = paint(f"EXT_shopwall_{name}", tuple(min(1, c * 0.55 + 0.25) for c in awn[0]), 0.8, 0.0)
    box(name + "_inback", (w, 0.05, gh), (cx, y + 1.6, gh / 2), inner, C, bevel=0)
    box(name + "_infloor", (w, 1.6, 0.05), (cx, y + 0.8, 0.53), M_["planks"], C, bevel=0)
    box(name + "_inceil", (w, 1.6, 0.05), (cx, y + 0.8, gh), inner, C, bevel=0)
    shop_display(name + "_disp", C, wx0 + 0.05, wx1 - 0.05, y + 0.1, 0.55, seed=seed, kind=kind)
    # door: frame, glass door with push bar, transom light, step
    dm = paint(f"EXT_door_{name}", awn[0], 0.3, 0.6)
    box(name + "_doorframe_l", (0.08, 0.16, 2.5), (dx0 - 0.04, y - 0.04, 1.25), trim, C, bevel=0.008)
    box(name + "_doorframe_r", (0.08, 0.16, 2.5), (dx1 + 0.04, y - 0.04, 1.25), trim, C, bevel=0.008)
    box(name + "_doorhead", (dx1 - dx0 + 0.16, 0.16, 0.1), ((dx0 + dx1) / 2, y - 0.04, 2.5), trim, C, bevel=0.008)
    box(name + "_door_stile_l", (0.12, 0.06, 2.4), (dx0 + 0.06, y + 0.06, 1.2), dm, C, bevel=0.008)
    box(name + "_door_stile_r", (0.12, 0.06, 2.4), (dx1 - 0.06, y + 0.06, 1.2), dm, C, bevel=0.008)
    box(name + "_door_rail_b", (dx1 - dx0, 0.06, 0.4), ((dx0 + dx1) / 2, y + 0.06, 0.2), dm, C, bevel=0.008)
    box(name + "_door_rail_t", (dx1 - dx0, 0.06, 0.12), ((dx0 + dx1) / 2, y + 0.06, 2.34), dm, C, bevel=0.008)
    vplane(name + "_doorglass", dx0, dx1, 0.4, 2.3, y + 0.07, M_["glass"], C)
    tube(name + "_doorbar", [(dx0 + 0.15, y - 0.01, 1.05), (dx0 + 0.15, y - 0.06, 1.05), (dx1 - 0.2, y - 0.06, 1.05), (dx1 - 0.2, y - 0.01, 1.05)], 0.014, C, M_["brass"], res=2)
    vplane(name + "_transomglass", dx0, dx1, 2.55, gh - 0.05, y + 0.02, M_["glass"], C)
    box(name + "_step", (dx1 - dx0 + 0.3, 0.35, 0.06), ((dx0 + dx1) / 2, y - 0.17, 0.03), M_["concrete"], C, bevel=0.01)
    # awning
    if awn:
        awning(name + "_awning", C, x0 + 0.1, x1 - 0.1, y - 0.12, gh - 0.05, depth=1.15, drop=0.6, c1=awn[0], c2=awn[1])
    # upper floors: facade slab with real openings (piers + spandrels), rooms behind the glass
    zb = gh + 0.7
    fh = (H - zb) / max(1, floors - 1)
    nwin = max(1, int(w / 1.6))
    ww, wh = 0.95, 1.5
    box(name + "_upmass", (w, 6.0, H - zb), (cx, y + 0.75 + 3.0, zb + (H - zb) / 2), wall, C, bevel=0.0)
    for f in range(floors - 1):
        fz = zb + f * fh
        z0 = fz + 0.55
        box(name + f"_spand_lo{f}", (w, 0.3, z0 - fz), (cx, y + 0.15, fz + (z0 - fz) / 2), wall, C, bevel=0.0)
        box(name + f"_spand_hi{f}", (w, 0.3, fz + fh - z0 - wh), (cx, y + 0.15, (z0 + wh + fz + fh) / 2), wall, C, bevel=0.0)
        xs = [x0 + (i + 0.5) * w / nwin for i in range(nwin)]
        edges = [x0] + [v for wx in xs for v in (wx - ww / 2 - 0.0, wx + ww / 2)] + [x1]
        for k in range(0, len(edges), 2):
            a, b = edges[k], edges[k + 1]
            if b - a > 0.01:
                box(name + f"_pier{f}{k}", (b - a, 0.3, wh), ((a + b) / 2, y + 0.15, z0 + wh / 2), wall, C, bevel=0.0)
        for i, wx in enumerate(xs):
            window_unit(f"{name}_w{f}{i}", C, wx, y, z0, ww, wh, trim, curtain=curtains, box_flowers=flowerboxes and r.random() < 0.6, mullions=(1, 1))
        if f:
            box(name + f"_band{f}", (w, 0.1, 0.1), (cx, y - 0.04, fz), trim, C, bevel=0.01)
    # roof cornice with brackets
    box(name + "_cornice", (w + 0.16, 0.4, 0.22), (cx, y - 0.12, H + 0.05), trim, C, bevel=0.02)
    box(name + "_cornice2", (w + 0.06, 0.28, 0.12), (cx, y - 0.08, H - 0.12), trim, C, bevel=0.015)
    for i in range(int(w / 0.5) + 1):
        bx = x0 + 0.1 + i * (w - 0.2) / max(1, int(w / 0.5))
        box(name + f"_bracket{i}", (0.08, 0.26, 0.2), (bx, y - 0.1, H - 0.25), trim, C, bevel=0.01)
    return H


def blade_sign(name, C, x, y, z, kind=0, color=(0.9, 0.2, 0.3), yaw=0.0):
    """Projecting round shop sign on an iron bracket with a 3D emblem (no words): 0 cake, 1 book, 2 flower, 3 shirt.
    yaw (deg) turns the whole sign about its wall anchor so it can read from a camera looking straight at the facade."""
    before = set(C.objects)
    _blade_sign(name, C, x, y, z, kind, color)
    if yaw:
        bpy.context.view_layer.update()
        T = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Translation((-x, -y, 0))
        for o in C.objects:
            if o not in before:
                o.matrix_basis = T @ o.matrix_basis


def _blade_sign(name, C, x, y, z, kind=0, color=(0.9, 0.2, 0.3)):
    br = M_["metal_black"]
    tube(name + "_bracket", [(x, y, z + 0.5), (x, y - 0.75, z + 0.5)], 0.015, C, br, res=1)
    tube(name + "_brace", [(x, y, z + 0.15), (x, y - 0.45, z + 0.5)], 0.01, C, br, res=1)
    for s in (-0.55, -0.2):
        tube(name + f"_chain{s}", [(x, y + s - 0.0, z + 0.5), (x, y + s, z + 0.4)], 0.006, C, br, res=0)
    bm = paint(f"EXT_blade_{name}", color, 0.3, 0.6)
    disc = cyl(name + "_disc", 0.32, 0.05, (x, y - 0.38, z + 0.06), bm, C, segs=40, rot=(0, math.pi / 2, 0), bevel=0.012)
    rim = cyl(name + "_rim", 0.345, 0.035, (x, y - 0.38, z + 0.06), M_["brass"], C, segs=40, rot=(0, math.pi / 2, 0), bevel=0.008)
    wm = paint("EXT_emblem_cream", (0.98, 0.94, 0.85), 0.3, 0.5)
    for sx in (-1, 1):
        ex = x + sx * 0.03
        c = V((ex, y - 0.38, z + 0.06))
        if kind == 0:
            cyl(name + f"_cup{sx}", 0.1, 0.12, c + V((0, 0, -0.08)), wm, C, segs=16, r2=0.13, bevel=0.01)
            sphere(name + f"_icing{sx}", 0.13, c + V((0, 0, 0.04)), paint("EXT_icing", (0.98, 0.6, 0.75), 0.3, 0.6), C, scale=(1, 1, 0.7))
            sphere(name + f"_cherrytop{sx}", 0.035, c + V((0, 0, 0.15)), paint("EXT_cherry", (0.8, 0.02, 0.05), 0.2, 0.8), C)
        elif kind == 1:
            lbox(name + f"_book{sx}", (0.04, 0.3, 0.22), c, wm, C, rot=(0.15, 0, 0), bevel=0.01)
            lbox(name + f"_bookspine{sx}", (0.045, 0.04, 0.23), c + V((0, -0.14, 0)), paint("EXT_bookspine", (0.8, 0.2, 0.15), 0.3, 0.5), C, bevel=0.005)
        elif kind == 2:
            for k in range(5):
                a = k / 5 * 6.283
                sphere(name + f"_petal{sx}{k}", 0.065, c + V((0, math.cos(a) * 0.09, math.sin(a) * 0.09)), wm, C, scale=(0.4, 1, 1))
            sphere(name + f"_fc{sx}", 0.05, c, paint("EXT_flowercentre", (1.0, 0.7, 0.05), 0.3, 0.5), C, scale=(0.6, 1, 1))
        else:
            lbox(name + f"_shirt{sx}", (0.04, 0.22, 0.24), c + V((0, 0, -0.02)), wm, C, bevel=0.02)
            lbox(name + f"_sleeves{sx}", (0.04, 0.36, 0.08), c + V((0, 0, 0.07)), wm, C, bevel=0.02)


def hanging_basket(name, C, loc):
    x, y, z = loc
    lathe(name + "_bowl", [(0, 0), (0.12, 0.0), (0.2, 0.12), (0.21, 0.16), (0, 0.16)], C, [paint("EXT_basket_moss", (0.3, 0.2, 0.08), 0.8, 0.0)], segs=20, loc=(x, y, z))
    for k in range(3):
        a = k / 3 * 6.283
        tube(name + f"_wire{k}", [(x + math.cos(a) * 0.2, y + math.sin(a) * 0.2, z + 0.15), (x, y, z + 0.6)], 0.003, C, M_["metal_black"], res=0)
    bl = [paint("EXT_bloom_red", (0.85, 0.05, 0.12), 0.4, 0.3), paint("EXT_bloom_pink", (0.95, 0.4, 0.65), 0.4, 0.3), paint("EXT_bloom_white", (0.95, 0.93, 0.88), 0.4, 0.3)]
    shrub(name + "_plant", C, (x, y, z + 0.02), r=0.26, seed=int(x * 7) % 50, n=4, flowers=bl, mat=M_["leaf"], flat=0.9)
    pass


def far_buildings(name, C, x0, x1, y, seed=0, hmin=8, hmax=22, palette=None):
    r = random.Random(seed)
    palette = palette or [(0.85, 0.62, 0.45), (0.75, 0.45, 0.35), (0.92, 0.85, 0.7), (0.6, 0.7, 0.78), (0.85, 0.75, 0.55)]
    x = x0
    i = 0
    while x < x1:
        w = r.uniform(5, 10)
        h = r.uniform(hmin, hmax)
        c = palette[r.randrange(len(palette))]
        m = mat_far_windows(f"EXT_far_{name}_{i}", c, (0.25, 0.42, 0.55), scale=(0.7, 0.55))
        box(name + f"_{i}", (w, 6, h), (x + w / 2, y + r.uniform(0, 6), h / 2), m, C, bevel=0.05)
        box(name + f"_{i}_roof", (w + 0.3, 6.3, 0.4), (x + w / 2, y + 3, h), paint("EXT_far_roof", (0.55, 0.5, 0.48), 0.6, 0.1), C, bevel=0.05)
        x += w + r.uniform(0, 1.5)
        i += 1


def street_tree_pit(name, C, loc, h=5.5, seed=0):
    x, y, z = loc
    box(name + "_pit", (1.0, 1.0, 0.04), (x, y, z + 0.0), M_["soil"], C, bevel=0)
    for s in (-1, 1):
        box(name + f"_edge{s}x", (1.08, 0.06, 0.06), (x, y + s * 0.52, z + 0.02), M_["metal_black"], C, bevel=0.01)
        box(name + f"_edge{s}y", (0.06, 1.08, 0.06), (x + s * 0.52, y, z + 0.02), M_["metal_black"], C, bevel=0.01)
    tree(name, C, (x, y, z), h=h, crown=1.9, seed=seed)


def curb_street(C, x0, x1, y_curb, curb_h=0.15, street_w=9.0, sidewalk_to=4.0, stripes=True):
    """Sidewalk (top z=0) from y_curb..sidewalk_to, granite curb, asphalt street (z=-curb_h) toward -Y with lane markings."""
    box("EXT_sidewalk", (x1 - x0, sidewalk_to - y_curb, 0.2), ((x0 + x1) / 2, (y_curb + sidewalk_to) / 2, -0.1), M_["pavers"], C, bevel=0)
    box("EXT_curb", (x1 - x0, 0.22, curb_h + 0.2), ((x0 + x1) / 2, y_curb - 0.11, -(curb_h + 0.2) / 2 + 0.005), M_["curb"], C, bevel=0.02)
    box("EXT_street", (x1 - x0, street_w, 0.2), ((x0 + x1) / 2, y_curb - 0.22 - street_w / 2, -curb_h - 0.1), M_["asphalt"], C, bevel=0)
    box("EXT_gutter", (x1 - x0, 0.35, 0.01), ((x0 + x1) / 2, y_curb - 0.22 - 0.175, -curb_h + 0.003), M_["concrete"], C, bevel=0)
    if stripes:
        yel = paint("EXT_line_yellow", (0.95, 0.7, 0.05), 0.6, 0.0)
        wht = paint("EXT_line_white", (0.9, 0.9, 0.88), 0.6, 0.0)
        ym = y_curb - 0.22 - street_w / 2
        for s in (-0.08, 0.08):
            box(f"EXT_centre_line{s}", (x1 - x0, 0.1, 0.006), ((x0 + x1) / 2, ym + s, -curb_h + 0.002), yel, C, bevel=0)
        box("EXT_park_line", (x1 - x0, 0.1, 0.006), ((x0 + x1) / 2, y_curb - 2.4, -curb_h + 0.002), wht, C, bevel=0)


M_ = {}


def _mats():
    global M_
    try:
        stale = not M_ or any(m.name not in bpy.data.materials for m in M_.values())
    except ReferenceError:
        stale = True
    if stale:
        M_ = M()
    return M_


# =========================================================== SHOT 4: sunny sidewalk (side view)
def set_sidewalk():
    """Side view along a sunny shopping street. Camera in the street looking +Y at the sidewalk; shopfront facades at y=2.2.
    Sidewalk top z=0 (y -0.6..2.2), curb at y=-0.6, street z=-0.15."""
    _mats()
    C = coll("EXT_sidewalk")
    YF = 2.2
    curb_street(C, -14, 14, -0.6, street_w=10, sidewalk_to=YF + 0.5)
    shops = [  # x0, x1, wall, awning colours, kind, door side, curtains, trim
        (-11.0, -7.4, M_["brick_paint"], ((0.1, 0.45, 0.35), (0.95, 0.93, 0.86)), 2, 1, (0.9, 0.6, 0.2), M_["trim_white"]),
        (-7.4, -3.2, M_["brick"], ((0.05, 0.3, 0.6), (0.96, 0.95, 0.9)), 1, 1, (0.95, 0.85, 0.6), M_["trim_cream"]),
        (-3.2, 0.9, paint("EXT_stucco_mint", (0.45, 0.78, 0.66), 0.7, 0.05), ((0.92, 0.25, 0.35), (0.98, 0.95, 0.9)), 0, -1, (0.95, 0.5, 0.55), M_["trim_white"]),
        (0.9, 4.8, M_["brick"], ((0.95, 0.55, 0.05), (0.98, 0.95, 0.88)), 3, 1, (0.4, 0.6, 0.9), M_["trim_white"]),
        (4.8, 8.6, paint("EXT_stucco_peach", (0.95, 0.66, 0.48), 0.7, 0.05), ((0.55, 0.2, 0.6), (0.98, 0.95, 0.9)), 2, -1, (0.95, 0.9, 0.7), M_["trim_white"]),
        (8.6, 12.5, M_["brick_paint"], ((0.8, 0.08, 0.1), (0.98, 0.95, 0.9)), 0, 1, (0.9, 0.3, 0.3), M_["trim_cream"]),
    ]
    for i, (x0, x1, wall, aw, kind, ds, cur, trim) in enumerate(shops):
        shopfront(f"EXT_shop{i}", C, x0, x1, YF, floors=3, wall=wall, trim=trim, awn=aw, seed=i * 11 + 3, kind=kind, door_side=ds, curtains=cur)
        # downpipe between buildings
        cyl(f"EXT_downpipe{i}", 0.05, 9.4, (x1, YF - 0.12, 4.7), M_["metal_black"], C, segs=12)
    # street furniture on the sidewalk (kept out of the walking lane y 0.2..1.3)
    lamp_post("EXT_lamp", C, (1.55, -0.25, 0), h=4.4)
    street_tree_pit("EXT_tree_a", C, (-2.6, -0.05, 0.0), h=5.8, seed=2)
    street_tree_pit("EXT_tree_b", C, (4.2, -0.05, 0.0), h=5.5, seed=5)
    street_tree_pit("EXT_tree_c", C, (-8.5, -0.05, 0.0), h=5.6, seed=8)
    bench("EXT_bench", C, (2.6, YF - 0.75, 0), rot_z=0.0, length=1.5)
    bicycle("EXT_bike", C, (-1.6, YF - 0.45, 0), rot_z=math.radians(4))
    planter("EXT_planter_a", C, (-0.2, YF - 0.3, 0), size=(1.1, 0.4, 0.45), seed=4)
    planter("EXT_planter_b", C, (-4.3, YF - 0.3, 0), size=(1.2, 0.4, 0.45), seed=9)
    potted_plant("EXT_pot_a", C, (0.65, YF - 0.35, 0), seed=3, color=(0.85, 0.4, 0.15))
    potted_plant("EXT_pot_b", C, (-6.9, YF - 0.35, 0), seed=6, color=(0.2, 0.45, 0.6))
    hydrant("EXT_hydrant", C, (-1.1, -0.3, 0))
    trash_can("EXT_bin", C, (3.6, -0.25, 0))
    # blade signs with emblems (no words)
    for i, (x0, x1, wall, aw, kind, ds, cur, trim) in enumerate(shops):
        blade_sign(f"EXT_blade{i}", C, x0 + 0.2, YF - 0.12, 3.75, kind={0: 0, 1: 1, 2: 2, 3: 3}[kind], color=aw[0], yaw=55)
    hanging_basket("EXT_lampbasket", C, (1.55, -0.55, 2.7))
    tube("EXT_lampbasket_arm", [(1.55, -0.25, 3.35), (1.55, -0.55, 3.35)], 0.012, C, M_["metal_black"], res=1)
    # A-frame chalkboard (dark board in a wooden frame, blank)
    abm = paint("EXT_aframe_board", (0.06, 0.09, 0.08), 0.7, 0.0)
    abw = paint("EXT_aframe_wood", (0.6, 0.35, 0.15), 0.45, 0.3)
    for s in (-1, 1):
        lbox(f"EXT_aframe{s}", (0.5, 0.025, 0.75), (-1.0, YF - 0.9 + s * 0.155, 0.42), abm, C, rot=(s * math.radians(10), 0, 0), bevel=0.005)
        lbox(f"EXT_aframe_fr{s}", (0.58, 0.02, 0.85), (-1.0, YF - 0.9 + s * 0.14, 0.42), abw, C, rot=(s * math.radians(10), 0, 0), bevel=0.01)
    # doormats
    for i, (x0, x1, *_r) in enumerate(shops):
        pass
    # parked car silhouette far left/right in the street foreground is avoided (would cover the characters)
    # far side: a few blurred buildings behind camera are not visible; sky from HDRI
    lights = world_and_sun("sidewalk", cam_strength=1.0, light_strength=0.45, rot_z=0, sun_energy=9.0, sun_rot=(50, 0, -62), sun_color=(1.0, 0.86, 0.66))
    lights.append(area_light("sidewalk", "EXT_fill_sidewalk", 400, (0.5, -4.0, 3.5), (0, 0.8, 1.0), 4.0, (1.0, 0.95, 0.88)))
    return {
        "camera": cam((0.0, -6.4, 1.3), (0.0, 0.8, 1.95), 46.0),
        "marks": {"HERO_start": (-1.35, 0.75, 0.0, 90.0), "HERO_meet": (-0.4, 0.75, 0.0, 90.0), "STRANGER": (0.45, 0.8, 0.0, 270.0)},
        "lights": lights,
    }


# =========================================================== SHOT 5: park bench
def set_park_bench():
    """Green park bench (front edge y=0, centred x=0, facing the camera at -Y) on the edge of a gravel path.
    Seat top z=0.46. Grass + flower beds + trees behind, pond and distant town further back."""
    _mats()
    C = coll("EXT_park_bench")
    box("EXT_park_ground", (80, 80, 0.2), (0, 20, -0.1), M_["grass_ground"], C, bevel=0)
    # gravel path along X in front of the bench, with stone edging
    box("EXT_park_path", (30, 1.9, 0.04), (0, -1.0, 0.0), M_["gravel"], C, bevel=0)
    box("EXT_bench_pad", (2.3, 0.9, 0.05), (0, 0.35, 0.0), M_["pavement"], C, bevel=0.01)
    for yy in (-1.97, -0.03):
        for i in range(-15, 15):
            box(f"EXT_edging{yy}_{i}", (0.95, 0.09, 0.07), (i + 0.5, yy, 0.02), M_["concrete"], C, bevel=0.012)
    bench("EXT_park_bench_main", C, (0, 0.0, 0.025), 0.0, length=1.7, wood=paint("EXT_bench_green", (0.05, 0.32, 0.18), 0.35, 0.5))
    lamp_post("EXT_park_lamp", C, (1.45, 0.45, 0.0), h=3.8)
    hanging_basket("EXT_park_basket", C, (1.45, 0.15, 2.4))
    tube("EXT_park_basket_arm", [(1.45, 0.45, 3.0), (1.45, 0.15, 3.0)], 0.012, C, M_["metal_black"], res=1)
    trash_can("EXT_park_bin", C, (-1.35, 0.35, 0.0))
    # grass (behind and in front) + flower beds
    grass_field("EXT_park_grass_back", [(-9, 0.0), (-1.2, 0.0), (-1.2, 0.82), (1.2, 0.82), (1.2, 0.0), (9, 0.0), (9, 13), (-9, 13)], C, density=520, seed=3, flowers=2.0)
    grass_field("EXT_park_grass_front", [(-4, -4.5), (4, -4.5), (4, -2.0), (-4, -2.0)], C, density=600, seed=4)
    for i, (bx, by, br) in enumerate([(-1.9, 1.7, 1.0), (1.2, 2.2, 1.2), (3.6, 1.4, 0.8), (-4.0, 2.6, 1.1)]):
        pts = [(bx + math.cos(a / 16 * 6.283) * br * 1.4, by + math.sin(a / 16 * 6.283) * br * 0.6) for a in range(16)]
        bed = emitter_poly(f"EXT_bed{i}", pts, 0.02, C)
        scatter(bed, flower_sources(), 140, seed=20 + i, scale=(1.2, 2.2), tilt=0.2)
        soil = emitter_poly(f"EXT_bedsoil{i}", pts, 0.012, C)
        soil.data.materials.append(M_["soil"])
    # hedges + shrubs
    for i, x in enumerate(range(-7, 8, 2)):
        shrub(f"EXT_park_hedge{i}", C, (x + 0.3 * (i % 2), 3.4, 0.0), r=0.75, seed=30 + i, n=6, flat=0.8)
    # trees: a few near, many mid
    for i, (tx, ty, th) in enumerate([(-2.6, 4.5, 6.5), (2.8, 5.5, 7.0), (0.3, 8.5, 6.0), (-5.5, 7.0, 7.5), (6.0, 7.5, 6.5), (-1.5, 12.0, 7.0), (4.0, 13.5, 8.0), (-7.0, 14.0, 7.0), (9.0, 11.0, 7.5)]):
        tree(f"EXT_park_tree{i}", C, (tx, ty, 0), h=th, crown=2.2 + 0.2 * (i % 3), seed=40 + i, leaf=M_["leaf"] if i % 3 else M_["leaf_dark"])
    # pond with stone rim + reeds, then distant tree line and town
    pond = [(math.cos(a / 40 * 6.283) * 14, 24 + math.sin(a / 40 * 6.283) * 5) for a in range(40)]
    pm = emitter_poly("EXT_pond", pond, 0.03, C)
    pm.data.materials.append(mat_water())
    for i, (px, py) in enumerate(pond[::2]):
        sphere(f"EXT_pondstone{i}", 0.35, (px, py, 0.05), M_["concrete"], C, scale=(1.4, 1.0, 0.45), segs=10, rings=6)
    for i in range(14):
        tree(f"EXT_far_tree{i}", C, (-30 + i * 4.6, 36 + (i % 3) * 2.5, 0), h=8 + (i % 4), crown=2.8, seed=60 + i, blobs=8, leaf=M_["leaf_dark"] if i % 2 else M_["leaf"])
    far_buildings("EXT_park_town", C, -70, 70, 85, seed=3, hmin=8, hmax=24, palette=[(0.85, 0.78, 0.7), (0.78, 0.68, 0.62), (0.72, 0.78, 0.85), (0.9, 0.86, 0.76)])
    lights = world_and_sun("park_bench", hdri="kloofendal_48d_partly_cloudy_puresky", cam_strength=1.0, light_strength=0.45, rot_z=90,
                           sun_energy=9.0, sun_rot=(48, 0, -50), sun_color=(1.0, 0.86, 0.66))
    lights.append(area_light("park_bench", "EXT_fill_park", 250, (0.0, -3.5, 2.5), (0, 0.3, 0.8), 3.0, (1.0, 0.95, 0.88)))
    return {
        "camera": cam((0.0, -3.0, 1.05), (0.0, 0.3, 0.82), 40.0),
        "marks": {"HERO_seat": (0.0, 0.22, 0.46, 0.0)},
        "lights": lights,
    }


def transformed(C, T, fn, *a, **k):
    """Run a builder into collection C, then apply matrix T to every object it created (pivot = world origin)."""
    before = set(C.all_objects)
    res = fn(*a, **k)
    bpy.context.view_layer.update()
    for o in C.all_objects:
        if o not in before and o.parent is None:
            o.matrix_basis = T @ o.matrix_basis
    return res


def traffic_light(name, C, loc, rot_z=0.0, arm=2.2):
    """Pole + mast arm with a 3-lens signal head (green lit) + pedestrian box. Signal heads face -Y (rotated by rot_z)."""
    x, y, z = loc
    before = set(C.objects)
    pm = paint("EXT_signal_yellow", (0.85, 0.6, 0.05), 0.35, 0.5)
    pole = M_["metal_black"]
    lathe(name + "_pole", [(0, 0), (0.16, 0), (0.16, 0.12), (0.09, 0.2), (0.08, 4.6), (0.1, 4.65), (0.0, 4.7)], C, [pole], segs=16, loc=(0, 0, 0))
    tube(name + "_arm", [(0, 0, 4.3), (arm, 0, 4.4)], 0.05, C, pole, res=2)
    tube(name + "_brace", [(0, 0, 3.8), (arm * 0.5, 0, 4.35)], 0.025, C, pole, res=1)

    def head(hx, hz, hname, lit=2):
        lbox(hname, (0.34, 0.26, 0.95), (hx, 0, hz), pm, C, bevel=0.03)
        lbox(hname + "_back", (0.5, 0.03, 1.1), (hx, 0.15, hz), pole, C, bevel=0.01)
        cols = [(0.9, 0.05, 0.02), (1.0, 0.6, 0.02), (0.05, 0.9, 0.3)]
        for i, c in enumerate(cols):
            lz = hz + 0.3 - i * 0.3
            on = i == lit
            lm = paint(f"EXT_lens{i}{'on' if on else 'off'}", tuple(v * (1 if on else 0.25) for v in c), 0.1, 0.9,
                       **({"Emission Color": (*c, 1), "Emission Strength": 12.0} if on else {}))
            cyl(hname + f"_lens{i}", 0.1, 0.03, (hx, -0.13, lz), lm, C, segs=24, rot=(math.pi / 2, 0, 0))
            visor = lathe(hname + f"_visor{i}", [(0.125, 0), (0.13, 0.0), (0.13, 0.18), (0.12, 0.18)], C, [pole], segs=20, loc=(0, 0, 0))
            visor.rotation_euler = (math.pi / 2, 0, 0)
            visor.location = (hx, -0.13, lz)
    head(arm * 0.55, 3.75, name + "_h1")
    head(arm, 3.75, name + "_h2")
    head(0.0, 2.6, name + "_h3")
    lbox(name + "_ped", (0.32, 0.2, 0.32), (0.0, 0.0, 1.9), pm, C, rot=(0, 0, math.radians(90)), bevel=0.02)
    cyl(name + "_pedlamp", 0.11, 0.02, (0.11, 0.0, 1.9), paint("EXT_ped_white", (1.0, 0.9, 0.75), 0.2, 0.5, **{"Emission Color": (1.0, 0.85, 0.6, 1), "Emission Strength": 4.0}), C, segs=20, rot=(0, math.pi / 2, 0))
    lbox(name + "_button", (0.1, 0.06, 0.16), (0.0, -0.1, 1.15), pm, C, bevel=0.015)
    bpy.context.view_layer.update()
    T = Matrix.Translation(loc) @ Matrix.Rotation(rot_z, 4, "Z")
    for o in C.objects:
        if o not in before:
            o.matrix_basis = T @ o.matrix_basis


def crosswalk(name, C, x0, x1, y0, y1, z, bar=0.5, gap=0.5):
    wm = paint("EXT_crosswalk_white", (0.92, 0.91, 0.88), 0.55, 0.0)
    n = int((y1 - y0) / (bar + gap))
    for i in range(n):
        yy = y0 + gap / 2 + i * (bar + gap) + bar / 2
        box(f"{name}_{i}", (x1 - x0, bar, 0.008), ((x0 + x1) / 2, yy, z + 0.004), wm, C, bevel=0.0)
    box(name + "_stop", (6.0, 0.3, 0.008), ((x0 + x1) / 2 - 3.0 - 0.5, y0 - 0.6, z + 0.004), wm, C, bevel=0)


def parked_car(name, C, loc, rot_z=0.0, color=(0.85, 0.2, 0.1)):
    """Rounded toy-like car (stylised), origin at ground centre, length along local X."""
    before = set(C.objects)
    body = paint("EXT_car_" + name, color, 0.2, 1.0)
    win = M_["glass_dark"]
    lbox(name + "_body", (4.0, 1.8, 0.75), (0, 0, 0.62), body, C, bevel=0.22, segs=4)
    lbox(name + "_cab", (2.2, 1.6, 0.7), (-0.2, 0, 1.2), body, C, bevel=0.25, segs=4)
    lbox(name + "_glass", (2.05, 1.64, 0.5), (-0.2, 0, 1.22), win, C, bevel=0.18, segs=3)
    for sx in (-1.3, 1.3):
        for sy in (-0.82, 0.82):
            cyl(name + f"_tyre{sx}{sy}", 0.36, 0.26, (sx, sy, 0.36), M_["rubber"], C, segs=28, rot=(math.pi / 2, 0, 0), bevel=0.06)
            cyl(name + f"_hub{sx}{sy}", 0.2, 0.27, (sx, sy, 0.36), M_["chrome"], C, segs=20, rot=(math.pi / 2, 0, 0), bevel=0.03)
    for sy in (-0.6, 0.6):
        sphere(name + f"_head{sy}", 0.13, (2.0, sy, 0.72), M_["bulb"], C, scale=(0.4, 1, 0.8))
        sphere(name + f"_tail{sy}", 0.11, (-2.0, sy, 0.75), paint("EXT_taillight", (0.8, 0.02, 0.02), 0.2, 0.8), C, scale=(0.4, 1, 0.7))
    lbox(name + "_bumperf", (0.15, 1.85, 0.18), (2.02, 0, 0.42), M_["chrome"], C, bevel=0.06)
    lbox(name + "_bumperr", (0.15, 1.85, 0.18), (-2.02, 0, 0.42), M_["chrome"], C, bevel=0.06)
    bpy.context.view_layer.update()
    T = Matrix.Translation(loc) @ Matrix.Rotation(rot_z, 4, "Z")
    for o in C.objects:
        if o not in before:
            o.matrix_basis = T @ o.matrix_basis


# =========================================================== SHOT 7: street corner
def set_street_corner():
    """Looking +Y down a sidewalk (x -3.2..2.2, top z=0) to a corner at y=4.5; cross street (z=-0.15) y 4.7..13 with a
    zebra crosswalk; corner storefront on the left (facade x=-3.2 facing +X), shops across the cross street at y=13.6."""
    _mats()
    C = coll("EXT_street_corner")
    # ground: our sidewalk, side street on the right, cross street ahead, far sidewalk
    box("EXT_sc_sidewalk", (12, 14, 0.2), (-3.2 - 6 + 5.4, -2.5, -0.1), M_["pavers"], C, bevel=0)
    box("EXT_sc_curb_r", (0.22, 14.0, 0.35), (2.31, -2.5, -0.17), M_["curb"], C, bevel=0.02)
    box("EXT_sc_curb_f", (8.0, 0.22, 0.35), (-1.0, 4.61, -0.17), M_["curb"], C, bevel=0.02)
    box("EXT_sc_street_side", (12, 30, 0.2), (8.42, 0, -0.25), M_["asphalt"], C, bevel=0)
    box("EXT_sc_street_cross", (60, 8.6, 0.2), (0, 9.0, -0.25), M_["asphalt"], C, bevel=0)
    box("EXT_sc_far_sidewalk", (60, 6, 0.2), (0, 16.3, -0.1), M_["pavers"], C, bevel=0)
    box("EXT_sc_far_curb", (60, 0.22, 0.35), (0, 13.29, -0.17), M_["curb"], C, bevel=0.02)
    crosswalk("EXT_sc_zebra", C, -2.6, 1.6, 4.8, 13.2, -0.15)
    crosswalk("EXT_sc_zebra2", C, 2.6, 13.2, 4.8, 13.2, -0.15) if False else None
    yel = paint("EXT_line_yellow", (0.95, 0.7, 0.05), 0.6, 0.0)
    for s in (-0.08, 0.08):
        box(f"EXT_sc_cline{s}", (40, 0.1, 0.008), (22.5, 9.0 + s, -0.146), yel, C, bevel=0)
        box(f"EXT_sc_cline_side{s}", (0.1, 18, 0.008), (7.0 + s, -5.0, -0.146), yel, C, bevel=0)
    # left: corner storefront facing +X (built as a -Y facing shopfront, rotated +90 deg)
    L = coll("EXT_sc_left", C)
    T = Matrix.Rotation(math.radians(90), 4, "Z")
    transformed(L, T, shopfront, "EXT_sc_shopL1", L, -1.2, 4.6, 3.2, floors=3, wall=M_["brick"], trim=M_["trim_cream"],
                awn=((0.1, 0.45, 0.35), (0.96, 0.94, 0.88)), seed=21, kind=0, door_side=1, curtains=(0.95, 0.85, 0.6))
    transformed(L, T, shopfront, "EXT_sc_shopL2", L, -6.0, -1.2, 3.2, floors=3, wall=paint("EXT_stucco_butter", (0.95, 0.8, 0.45), 0.7, 0.05),
                trim=M_["trim_white"], awn=((0.85, 0.15, 0.2), (0.98, 0.95, 0.9)), seed=22, kind=3, door_side=-1, curtains=(0.9, 0.4, 0.4))
    transformed(L, T, shopfront, "EXT_sc_shopL3", L, -11.0, -6.0, 3.2, floors=3, wall=M_["brick_paint"], trim=M_["trim_white"],
                awn=((0.1, 0.3, 0.65), (0.96, 0.95, 0.9)), seed=23, kind=1, door_side=1)
    # right side across the side street: facades at x=11.5 facing -X
    R = coll("EXT_sc_right", C)
    T2 = Matrix.Rotation(math.radians(-90), 4, "Z")
    for i, (a, b, wall, aw, kind) in enumerate([(-4.6, 0.0, M_["brick"], ((0.95, 0.55, 0.05), (0.98, 0.95, 0.88)), 2),
                                               (0.0, 4.4, paint("EXT_stucco_sky", (0.55, 0.75, 0.9), 0.7, 0.05), ((0.9, 0.3, 0.4), (0.98, 0.95, 0.9)), 0),
                                               (4.4, 9.0, M_["brick_paint"], ((0.2, 0.5, 0.3), (0.96, 0.95, 0.9)), 1)]):
        transformed(R, T2, shopfront, f"EXT_sc_shopR{i}", R, a, b, 11.5, floors=3, wall=wall, awn=aw, seed=31 + i, kind=kind)
    # across the cross street: row of shops facing -Y at y=19
    F = coll("EXT_sc_far", C)
    for i, (a, b, wall, aw, kind) in enumerate([(-14, -9.8, M_["brick_paint"], ((0.6, 0.2, 0.6), (0.98, 0.95, 0.9)), 2),
                                               (-9.8, -5.6, M_["brick"], ((0.05, 0.35, 0.6), (0.96, 0.95, 0.9)), 1),
                                               (-5.6, -1.4, paint("EXT_stucco_peach", (0.95, 0.66, 0.48), 0.7, 0.05), ((0.9, 0.2, 0.25), (0.98, 0.95, 0.9)), 0),
                                               (-1.4, 2.8, M_["brick"], ((0.95, 0.55, 0.05), (0.98, 0.95, 0.88)), 3),
                                               (2.8, 7.0, paint("EXT_stucco_mint", (0.45, 0.78, 0.66), 0.7, 0.05), ((0.1, 0.45, 0.35), (0.96, 0.94, 0.88)), 2),
                                               (7.0, 11.2, M_["brick_paint"], ((0.8, 0.08, 0.1), (0.98, 0.95, 0.9)), 0),
                                               (11.2, 16.0, M_["brick"], ((0.1, 0.3, 0.6), (0.96, 0.95, 0.9)), 1)]):
        shopfront(f"EXT_sc_shopF{i}", F, a, b, 19.0, floors=3 + (i % 2), wall=wall, awn=aw, seed=41 + i, kind=kind)
    far_buildings("EXT_sc_town", C, -40, 40, 34, seed=7, hmin=14, hmax=30, palette=[(0.85, 0.78, 0.7), (0.78, 0.68, 0.62), (0.72, 0.78, 0.85), (0.9, 0.86, 0.76)])
    # street furniture
    traffic_light("EXT_sc_signal", C, (1.95, 4.2, 0.0), rot_z=0.0, arm=2.6)
    traffic_light("EXT_sc_signal_far", C, (-3.0, 13.8, 0.0), rot_z=math.radians(180), arm=2.4)
    lamp_post("EXT_sc_lamp1", C, (1.9, -1.5, 0), h=4.4)
    lamp_post("EXT_sc_lamp2", C, (12.0, 13.8, 0), h=4.4)
    lamp_post("EXT_sc_lamp3", C, (-8.0, 13.8, 0), h=4.4)
    hanging_basket("EXT_sc_basket", C, (1.9, -1.8, 2.7))
    tube("EXT_sc_basket_arm", [(1.9, -1.5, 3.35), (1.9, -1.8, 3.35)], 0.012, C, M_["metal_black"], res=1)
    street_tree_pit("EXT_sc_tree1", C, (1.75, 2.6, 0), h=5.8, seed=12)
    street_tree_pit("EXT_sc_tree2", C, (1.6, -6.0, 0), h=5.5, seed=13)
    tree("EXT_sc_tree3", C, (-6.0, 15.0, 0), h=6.0, crown=2.0, seed=14)
    tree("EXT_sc_tree4", C, (5.0, 15.2, 0), h=6.2, crown=2.0, seed=15)
    hydrant("EXT_sc_hydrant", C, (1.75, 3.6, 0))
    trash_can("EXT_sc_bin", C, (1.85, -3.2, 0))
    planter("EXT_sc_planter", C, (-2.85, -2.8, 0), size=(0.4, 1.2, 0.45), seed=14)
    bench("EXT_sc_bench", C, (-2.75, 0.6, 0), rot_z=math.radians(-90), length=1.4)
    bicycle("EXT_sc_bike", C, (-2.9, -5.0, 0), rot_z=math.radians(90), color=(0.85, 0.3, 0.1))
    parked_car("EXT_sc_car1", C, (3.6, -4.5, -0.15), rot_z=math.radians(90), color=(0.1, 0.5, 0.75))
    parked_car("EXT_sc_car2", C, (9.5, 10.5, -0.15), rot_z=math.radians(180), color=(0.95, 0.7, 0.1))
    parked_car("EXT_sc_car3", C, (-9.0, 7.0, -0.15), rot_z=0.0, color=(0.85, 0.15, 0.12))
    lights = world_and_sun("street_corner", cam_strength=1.0, light_strength=0.45, rot_z=40, sun_energy=9.0, sun_rot=(50, 0, -40), sun_color=(1.0, 0.86, 0.66))
    lights.append(area_light("street_corner", "EXT_fill_corner", 600, (0.0, -8.0, 4.0), (0, 2.0, 1.0), 6.0, (1.0, 0.95, 0.88)))
    return {
        "camera": cam((0.35, -6.0, 1.5), (-0.1, 4.0, 2.25), 50.0),
        "marks": {"S1": (-0.75, -1.0, 0.0, 0.0), "S2": (0.65, 0.6, 0.0, 0.0), "S3": (-0.4, 2.1, 0.0, 0.0), "HERO_back": (0.4, 3.9, 0.0, 0.0)},
        "lights": lights,
    }


# =========================================================== SHOT 8: brick building front steps (low angle)
def iron_railing(name, C, pts, h=0.9, spacing=0.12, scroll=True):
    """Wrought-iron railing following a polyline of (x, y, z) floor points: top rail, bottom rail, balusters, newel scroll."""
    m = M_["metal_black"]
    top = [(x, y, z + h) for x, y, z in pts]
    tube(name + "_top", top, 0.022, C, m, res=2)
    tube(name + "_bot", [(x, y, z + 0.1) for x, y, z in pts], 0.012, C, m, res=1)
    for (a, b) in zip(pts[:-1], pts[1:]):
        A, B = V(a), V(b)
        n = max(1, int((B - A).length / spacing))
        for i in range(n):
            P = A.lerp(B, i / n)
            tube(name + f"_bal{P.x:.2f}{P.y:.2f}", [(P.x, P.y, P.z + 0.1), (P.x, P.y, P.z + h)], 0.008, C, m, res=0)
            if i % 4 == 2:
                sphere(name + f"_knot{P.x:.2f}{P.y:.2f}", 0.018, (P.x, P.y, P.z + h * 0.55), m, C, segs=8, rings=6)
    x, y, z = pts[0]
    cyl(name + "_newel", 0.035, h + 0.1, (x, y, z + (h + 0.1) / 2), m, C, segs=12)
    sphere(name + "_finial", 0.05, (x, y, z + h + 0.14), m, C, segs=12, rings=8)
    if scroll:
        sp = [(x, y - 0.05 - 0.12 * math.sin(t / 10 * math.pi * 1.5) * (1 - t / 14), z + h - t / 10 * 0.6) for t in range(11)]
        tube(name + "_scroll", sp, 0.012, C, m, res=1)


def set_front_steps():
    """Brick apartment building (facade y=2.0, facing -Y) with a stoop: 6 risers of 0.17 m from y=-0.88 up to a landing
    (z=1.02, y 0.52..2.0), iron railings, front door with transom + house number '21', lanterns, planters.
    LOW camera on the sidewalk looking up."""
    _mats()
    C = coll("EXT_front_steps")
    YF = 2.0
    box("EXT_fs_sidewalk", (20, 12, 0.2), (0, -4.0, -0.1), M_["pavement"], C, bevel=0)
    box("EXT_fs_curb", (20, 0.22, 0.35), (0, -6.9, -0.17), M_["curb"], C, bevel=0.02)
    # facade with openings: build from brick pieces around door + windows
    W = 9.0
    box("EXT_fs_mass", (W, 8, 12), (0, YF + 4.6, 6), M_["brick"], C, bevel=0)
    # rusticated base (stone) up to 1.1 m, then brick
    box("EXT_fs_base", (W, 0.12, 1.1), (0, YF - 0.06, 0.55), M_["concrete"], C, bevel=0.01)
    door_w, door_h = 1.25, 2.45
    dz = 1.02
    # brick front skin with door opening and 4 windows (2 per floor each side) + upper floors
    def skin_with_holes(holes, z0, z1, nm):
        xs = sorted(set([-W / 2, W / 2] + [h[0] for h in holes] + [h[1] for h in holes]))
        for a, b in zip(xs[:-1], xs[1:]):
            cxm = (a + b) / 2
            inside = [h for h in holes if h[0] <= cxm <= h[1]]
            zs = [z0, z1]
            for h in inside:
                zs += [h[2], h[3]]
            zs = sorted(zs)
            for k in range(0, len(zs), 2):
                if zs[k + 1] - zs[k] > 0.005:
                    box(f"{nm}_{a:.2f}_{zs[k]:.2f}", (b - a, 0.3, zs[k + 1] - zs[k]), (cxm, YF + 0.15, (zs[k] + zs[k + 1]) / 2), M_["brick"], C, bevel=0)
    holes = [(-door_w / 2, door_w / 2, dz, dz + door_h + 0.65)]
    for wx in (-2.6, 2.6):
        holes.append((wx - 0.55, wx + 0.55, 1.75, 3.55))
    for wx in (-3.9, -1.4, 1.4, 3.9):
        holes.append((wx - 0.5, wx + 0.5, 5.0, 6.7))
        holes.append((wx - 0.5, wx + 0.5, 8.0, 9.7))
    holes_low = [h for h in holes if h[3] < 4.5]
    holes_up = [h for h in holes if h[2] > 4.5]
    skin_with_holes(holes_low, 1.1, 4.4, "EXT_fs_skinA")
    skin_with_holes(holes_up, 4.4, 12.0, "EXT_fs_skinB")
    box("EXT_fs_band", (W, 0.16, 0.18), (0, YF - 0.05, 4.4), M_["trim_cream"], C, bevel=0.01)
    box("EXT_fs_cornice", (W + 0.3, 0.5, 0.3), (0, YF - 0.15, 12.0), M_["trim_cream"], C, bevel=0.02)
    for wx in (-2.6, 2.6):
        window_unit(f"EXT_fs_win{wx}", C, wx, YF, 1.75, 1.1, 1.8, M_["trim_white"], curtain=(0.95, 0.85, 0.6), box_flowers=True, mullions=(1, 2))
        box(f"EXT_fs_lintel{wx}", (1.4, 0.16, 0.25), (wx, YF - 0.06, 3.75), M_["trim_cream"], C, bevel=0.015)
        # basement window with grille
        vplane(f"EXT_fs_basewin{wx}", wx - 0.45, wx + 0.45, 0.25, 0.85, YF - 0.11, M_["glass_dark"], C)
        for k in range(7):
            tube(f"EXT_fs_grille{wx}{k}", [(wx - 0.42 + k * 0.14, YF - 0.16, 0.22), (wx - 0.42 + k * 0.14, YF - 0.16, 0.88)], 0.01, C, M_["metal_black"], res=0)
    for wx in (-3.9, -1.4, 1.4, 3.9):
        for z0 in (5.0, 8.0):
            window_unit(f"EXT_fs_uw{wx}{z0}", C, wx, YF, z0, 1.0, 1.7, M_["trim_white"], curtain=(0.9, 0.5, 0.4) if wx < 0 else (0.5, 0.7, 0.9), box_flowers=(wx in (-1.4, 3.9)), mullions=(1, 2))
            box(f"EXT_fs_ulintel{wx}{z0}", (1.3, 0.16, 0.22), (wx, YF - 0.06, z0 + 1.86), M_["trim_cream"], C, bevel=0.015)
    # fire escape-free; ivy on the left
    for i in range(10):
        shrub(f"EXT_fs_ivy{i}", C, (-4.3 + (i % 3) * 0.3, YF - 0.25, 0.6 + i * 0.55), r=0.35, seed=70 + i, n=3, flat=0.5, mat=M_["leaf_dark"])
    # stoop
    sw = 1.9
    rise, tread = 0.17, 0.28
    y_land = YF - 1.48
    box("EXT_fs_landing", (sw + 0.1, YF - y_land + 0.02, dz), (0, (y_land + YF) / 2, dz / 2), M_["concrete"], C, bevel=0.015)
    for i in range(6):
        ztop = rise * (i + 1)
        y0 = y_land - tread * (6 - i)
        box(f"EXT_fs_step{i}", (sw, y_land - y0 + 0.02, ztop), (0, (y0 + y_land) / 2, ztop / 2), M_["concrete"], C, bevel=0.012)
        box(f"EXT_fs_nose{i}", (sw + 0.02, 0.05, 0.03), (0, y0 + 0.01, ztop - 0.015), M_["concrete"], C, bevel=0.01)
    y_bot = y_land - tread * 6
    for s in (-1, 1):
        # brick cheek walls along the stoop
        box(f"EXT_fs_cheek{s}", (0.3, YF - y_bot, 0.35), (s * (sw / 2 + 0.15), (y_bot + YF) / 2, 0.175), M_["brick"], C, bevel=0.01)
        box(f"EXT_fs_cheekland{s}", (0.3, YF - y_land, dz + 0.1), (s * (sw / 2 + 0.15), (y_land + YF) / 2, (dz + 0.1) / 2), M_["brick"], C, bevel=0.01)
        box(f"EXT_fs_pier{s}", (0.42, 0.42, 0.8), (s * (sw / 2 + 0.15), y_bot + 0.2, 0.4), M_["brick"], C, bevel=0.01)
        box(f"EXT_fs_piercap{s}", (0.5, 0.5, 0.08), (s * (sw / 2 + 0.15), y_bot + 0.2, 0.84), M_["concrete"], C, bevel=0.015)
        potted_plant(f"EXT_fs_pierpot{s}", C, (s * (sw / 2 + 0.15), y_bot + 0.2, 0.88), seed=80 + s, h=0.35, color=(0.78, 0.3, 0.12) if s < 0 else (0.15, 0.4, 0.55))
        rx = s * (sw / 2 - 0.06)
        pts = [(rx, y_bot + 0.45, rise)] + [(rx, y_land - tread * (6 - i) + tread * 0.5, rise * (i + 1)) for i in range(1, 6)] + [(rx, y_land, dz), (rx, YF - 0.25, dz)]
        iron_railing(f"EXT_fs_rail{s}", C, pts)
        # landing planters
        planter(f"EXT_fs_landplanter{s}", C, (s * 0.72, YF - 0.45, dz), size=(0.35, 0.3, 0.38), seed=90 + s)
    # door surround
    dm = paint("EXT_fs_door", (0.05, 0.28, 0.2), 0.25, 0.7)
    for s in (-1, 1):
        box(f"EXT_fs_pilaster{s}", (0.22, 0.2, door_h + 0.65), (s * (door_w / 2 + 0.11), YF - 0.08, dz + (door_h + 0.65) / 2), M_["trim_cream"], C, bevel=0.015)
        cyl(f"EXT_fs_lantern{s}", 0.11, 0.38, (s * (door_w / 2 + 0.48), YF - 0.25, dz + 2.0), paint("EXT_lantern_glass", (1, 0.9, 0.7), 0.2, 0.5, **{"Emission Color": (1.0, 0.75, 0.45, 1), "Emission Strength": 3.0}), C, segs=6)
        cyl(f"EXT_fs_lantcap{s}", 0.14, 0.08, (s * (door_w / 2 + 0.48), YF - 0.25, dz + 2.22), M_["metal_black"], C, segs=6, r2=0.04)
        cyl(f"EXT_fs_lantbase{s}", 0.12, 0.05, (s * (door_w / 2 + 0.48), YF - 0.25, dz + 1.79), M_["metal_black"], C, segs=6)
        tube(f"EXT_fs_lantarm{s}", [(s * (door_w / 2 + 0.48), YF - 0.25, dz + 2.26), (s * (door_w / 2 + 0.48), YF - 0.25, dz + 2.4), (s * (door_w / 2 + 0.48), YF, dz + 2.4)], 0.015, C, M_["metal_black"], res=1)
    box("EXT_fs_entab", (door_w + 0.7, 0.3, 0.25), (0, YF - 0.12, dz + door_h + 0.78), M_["trim_cream"], C, bevel=0.02)
    box("EXT_fs_entab2", (door_w + 0.85, 0.38, 0.08), (0, YF - 0.15, dz + door_h + 0.94), M_["trim_cream"], C, bevel=0.015)
    # door leaf with raised panels, glass transom, brass hardware
    box("EXT_fs_doorleaf", (door_w, 0.08, door_h), (0, YF + 0.1, dz + door_h / 2), dm, C, bevel=0.01)
    for px in (-0.3, 0.3):
        for pz, ph in ((0.35, 0.7), (1.35, 0.9)):
            box(f"EXT_fs_panel{px}{pz}", (0.42, 0.04, ph), (px, YF + 0.05, dz + pz + ph / 2 - 0.15), dm, C, bevel=0.025, segs=3)
    box("EXT_fs_transombar", (door_w, 0.12, 0.08), (0, YF + 0.05, dz + door_h + 0.04), M_["trim_white"], C, bevel=0.01)
    vplane("EXT_fs_transom", -door_w / 2, door_w / 2, dz + door_h + 0.08, dz + door_h + 0.65, YF + 0.12, M_["glass"], C)
    vplane("EXT_fs_transomroom", -door_w / 2 - 0.1, door_w / 2 + 0.1, dz + door_h, dz + door_h + 0.7, YF + 0.5, M_["interior_warm"], C)
    for k in range(5):
        a = math.radians(20 + k * 35)
        tube(f"EXT_fs_fan{k}", [(0, YF + 0.1, dz + door_h + 0.1), (math.cos(a) * 0.55, YF + 0.1, dz + door_h + 0.1 + math.sin(a) * 0.5)], 0.008, C, M_["trim_white"], res=0)
    sphere("EXT_fs_knob", 0.04, (0.45, YF + 0.0, dz + 1.05), M_["brass"], C)
    lbox("EXT_fs_kick", (door_w - 0.1, 0.01, 0.22), (0, YF + 0.055, dz + 0.13), M_["brass"], C, bevel=0.003)
    lbox("EXT_fs_mailslot", (0.32, 0.02, 0.07), (0, YF + 0.05, dz + 0.95), M_["brass"], C, bevel=0.01)
    # house number above the door (the only writing allowed)
    text_obj("EXT_fs_number", "21", C, M_["brass"], size=0.3, extrude=0.015, loc=(0, YF - 0.3, dz + door_h + 0.78))
    box("EXT_fs_doormat", (1.0, 0.6, 0.015), (0, YF - 0.5, dz + 0.008), paint("EXT_doormat", (0.45, 0.25, 0.1), 0.9, 0.0), C, bevel=0.005)
    # street dressing: tree, lamp, bike rack, neighbouring stoop
    street_tree_pit("EXT_fs_tree", C, (-3.2, -4.5, 0), h=6.5, seed=17)
    lamp_post("EXT_fs_lamp", C, (3.3, -5.5, 0), h=4.4)
    trash_can("EXT_fs_bin", C, (2.4, -0.8, 0))
    bicycle("EXT_fs_bike", C, (-3.2, -1.0, 0), rot_z=math.radians(10), color=(0.9, 0.75, 0.1))
    box("EXT_fs_neighbour", (6, 8, 13), (-7.5, YF + 4.5, 6.5), M_["brick_paint"], C, bevel=0)
    box("EXT_fs_neighbour2", (6, 8, 11), (7.5, YF + 4.5, 5.5), paint("EXT_stucco_peach", (0.95, 0.66, 0.48), 0.7, 0.05), C, bevel=0)
    lights = world_and_sun("front_steps", cam_strength=1.0, light_strength=0.45, rot_z=-30, sun_energy=9.0, sun_rot=(42, 0, -30), sun_color=(1.0, 0.86, 0.66))
    lights.append(area_light("front_steps", "EXT_fill_steps", 500, (1.0, -5.0, 1.5), (0, 1.0, 1.8), 5.0, (1.0, 0.95, 0.9)))
    return {
        "camera": cam((0.45, -4.4, 0.45), (0.0, 1.0, 2.05), 52.0),
        "marks": {"HERO_step": (-0.2, 1.25, dz, 0.0), "REPORTER": (0.75, -1.35, 0.0, 205.0), "CROWD": (0.1, -2.2, 0.85, 180.0)},
        "lights": lights,
        "crowd_region": {"center": (0.1, -2.2, 0.85), "size": (1.5, 0.5, 0.35)},
    }


def make_crowd_phones(n=7, center=(0.1, -2.2, 0.85), size=(1.5, 0.5, 0.35), seed=3, facing=(0, 1, 0)):
    """n raised forearms (flat 2D style: white skin, coloured sleeves, black outlines) holding 3D phones (backs toward -Y,
    screens toward +Y / the stoop). Arms come up from below the region. Returns the collection 'EXT_crowd_phones'."""
    _mats()
    C = coll("EXT_crowd_phones")
    r = random.Random(seed)
    skin = flat_char_mat("EXT_crowd_skin", (0.95, 0.95, 0.93))
    sleeves = [flat_char_mat(f"EXT_crowd_sleeve{i}", c) for i, c in enumerate([(0.1, 0.3, 0.7), (0.8, 0.2, 0.1), (0.15, 0.55, 0.3), (0.9, 0.65, 0.1), (0.5, 0.25, 0.6), (0.3, 0.3, 0.32), (0.95, 0.5, 0.6)])]
    cases = [paint(f"EXT_case{i}", c, 0.3, 0.6) for i, c in enumerate([(0.05, 0.05, 0.06), (0.85, 0.2, 0.3), (0.2, 0.5, 0.85), (0.95, 0.85, 0.7), (0.2, 0.6, 0.4), (0.9, 0.6, 0.1)])]
    screen = paint("EXT_phone_screen", (0.02, 0.03, 0.05), 0.05, 1.0, **{"Emission Color": (0.6, 0.8, 1.0, 1), "Emission Strength": 1.5})
    lens = mat_simple("EXT_phone_lens", (0.01, 0.01, 0.01), 0.05, **{"Coat Weight": 1.0})
    cx, cy, cz = center
    for i in range(n):
        f = (i + 0.5) / n
        hx = cx - size[0] / 2 + f * size[0] + r.uniform(-0.08, 0.08)
        hy = cy + r.uniform(-size[1] / 2, size[1] / 2)
        hz = cz + r.uniform(-size[2] / 2, size[2] / 2)
        hand = V((hx, hy, hz))
        elbow = hand + V((r.uniform(-0.12, 0.12) + (hx - cx) * 0.15, -0.12, -0.32))
        base = elbow + V(((hx - cx) * 0.1, -0.15, -0.6))
        sl = sleeves[i % len(sleeves)]
        arm = tube(f"EXT_crowd_forearm{i}", [tuple(elbow), tuple(hand - (hand - elbow).normalized() * 0.07)], 0.035, C, skin, res=3, to_mesh=True)
        add_outline(arm, 0.008)
        up = tube(f"EXT_crowd_sleeve{i}", [tuple(base), tuple(elbow.lerp(base, 0.0)), tuple(elbow + (hand - elbow) * 0.25)], 0.055, C, sl, res=3, to_mesh=True)
        add_outline(up, 0.009)
        # phone (portrait or landscape), back toward the camera, held from below by a mitten hand
        tilt = r.uniform(-0.25, 0.25)
        Rm = Euler((math.radians(r.uniform(-12, 5)), 0, tilt)).to_matrix()
        land = r.random() < 0.25
        pw, ph = (0.105, 0.21) if not land else (0.21, 0.105)
        pc = hand + Rm @ V((0, 0.0, ph * 0.38))
        body = lbox(f"EXT_crowd_phone{i}", (pw, 0.012, ph), tuple(pc), cases[i % len(cases)], C, bevel=0.012, segs=4)
        body.rotation_euler = Rm.to_euler()
        scr = lbox(f"EXT_crowd_screen{i}", (pw - 0.008, 0.001, ph - 0.008), (0, 0.0065, 0), screen, C, bevel=0.0)
        scr.parent = body
        bump = lbox(f"EXT_crowd_cambump{i}", (0.04, 0.005, 0.04), (-pw / 2 + 0.028, -0.007, ph / 2 - 0.028), cases[0] if i % len(cases) else cases[3], C, bevel=0.008)
        bump.parent = body
        for k, (lx, lz) in enumerate(((-0.008, 0.008), (0.008, -0.008))):
            ln = cyl(f"EXT_crowd_lens{i}{k}", 0.0068, 0.004, (-pw / 2 + 0.028 + lx, -0.0105, ph / 2 - 0.028 + lz), lens, C, segs=12, rot=(math.pi / 2, 0, 0))
            ln.parent = body
        palm = sphere(f"EXT_crowd_palm{i}", 0.05, tuple(hand + Rm @ V((0, -0.025, 0.0))), skin, C, scale=(1.0, 0.5, 1.0), segs=14, rings=10)
        palm.rotation_euler = Rm.to_euler()
        add_outline(palm, 0.007)
        for sx in (-1, 1):  # thumb on one side, fingertips on the other, both at the phone's edges
            th = sphere(f"EXT_crowd_grip{i}{sx}", 0.018, tuple(hand + Rm @ V((sx * (pw / 2 + 0.004), -0.004, ph * 0.3))), skin, C, scale=(0.8, 0.8, 1.5), segs=10, rings=8)
            th.rotation_euler = Rm.to_euler()
            add_outline(th, 0.005)
    return C


# =========================================================== prairie helpers
def western_store(name, C, x0, x1, yf, depth=7.0, h=4.2, front_h=6.0, wall=None, trim=None, porch=True, seed=0, awn=None):
    """Small-town false-front store facing -Y at y=yf (built like a shopfront, rotate with transformed())."""
    r = random.Random(seed)
    wall = wall or M_["planks_brown"]
    trim = trim or M_["trim_white"]
    w = x1 - x0
    cx = (x0 + x1) / 2
    box(name + "_mass", (w - 0.1, depth, h), (cx, yf + depth / 2, h / 2), wall, C, bevel=0.0)
    # gable roof behind the false front
    me = bpy.data.meshes.new(name + "_roof")
    rz = h + 1.2
    me.from_pydata([(x0, yf + 0.2, h), (x1, yf + 0.2, h), (x1, yf + depth, h), (x0, yf + depth, h), (cx, yf + 0.2, rz), (cx, yf + depth, rz)], [],
                   [(0, 4, 5, 3), (1, 2, 5, 4), (0, 1, 4), (3, 5, 2)])
    ro = _obj(name + "_roof", me, C)
    ro.data.materials.append(M_["roof"])
    ro.modifiers.new("s", "SOLIDIFY").thickness = 0.08
    # false front: stepped parapet
    box(name + "_front", (w, 0.2, front_h), (cx, yf - 0.1, front_h / 2), wall, C, bevel=0.0)
    box(name + "_fronttop", (w * 0.55, 0.2, 0.6), (cx, yf - 0.1, front_h + 0.3), wall, C, bevel=0.0)
    for zz, ww in ((front_h + 0.65, w * 0.6), (front_h + 0.05, w + 0.12)):
        box(name + f"_cap{zz:.1f}", (ww, 0.3, 0.12), (cx, yf - 0.12, zz), trim, C, bevel=0.015)
    for s in (x0 + 0.06, x1 - 0.06):
        box(name + f"_corner{s:.1f}", (0.14, 0.26, front_h), (s, yf - 0.12, front_h / 2), trim, C, bevel=0.01)
    # blank sign board with trim (no words) + painted emblem stripe
    sb = paint(f"EXT_wsign_{name}", (awn or ((0.7, 0.15, 0.1),))[0], 0.4, 0.4)
    box(name + "_signbg", (w * 0.75, 0.06, 0.9), (cx, yf - 0.24, h + 0.85), trim, C, bevel=0.015)
    box(name + "_sign", (w * 0.75 - 0.16, 0.05, 0.74), (cx, yf - 0.27, h + 0.85), sb, C, bevel=0.012)
    # ground floor: two windows + door, with window displays
    vplane(name + "_glassL", x0 + 0.35, cx - 0.65, 0.7, 2.7, yf - 0.19, M_["glass"], C)
    vplane(name + "_glassR", cx + 0.65, x1 - 0.35, 0.7, 2.7, yf - 0.19, M_["glass"], C)
    box(name + "_cut", (w - 0.2, 1.2, 2.9), (cx, yf + 0.6, 1.45), paint(f"EXT_wint_{name}", (0.75, 0.55, 0.35), 0.8, 0.0), C, bevel=0)
    for gx0, gx1 in ((x0 + 0.35, cx - 0.65), (cx + 0.65, x1 - 0.35)):
        for k in range(3):
            box(name + f"_mull{gx0:.1f}{k}", (0.05, 0.06, 2.0), (gx0 + (k + 1) * (gx1 - gx0) / 4, yf - 0.2, 1.7), trim, C, bevel=0.004)
        box(name + f"_wsill{gx0:.1f}", (gx1 - gx0 + 0.1, 0.2, 0.06), ((gx0 + gx1) / 2, yf - 0.25, 0.68), trim, C, bevel=0.01)
        box(name + f"_whead{gx0:.1f}", (gx1 - gx0 + 0.1, 0.12, 0.1), ((gx0 + gx1) / 2, yf - 0.22, 2.72), trim, C, bevel=0.01)
        for k in range(int((gx1 - gx0) / 0.3)):
            hh = r.uniform(0.15, 0.4)
            lbox(name + f"_goods{gx0:.1f}{k}", (0.18, 0.18, hh), (gx0 + 0.15 + k * 0.3, yf + 0.25, 0.75 + hh / 2), paint(f"EXT_goods_{k % 8}", [(0.9, 0.2, 0.3), (0.98, 0.7, 0.1), (0.2, 0.55, 0.85), (0.3, 0.7, 0.35), (0.95, 0.5, 0.65), (0.6, 0.35, 0.85), (0.98, 0.95, 0.88), (1.0, 0.45, 0.1)][k % 8], 0.35, 0.45), C, bevel=0.015)
    # front wall pieces around the openings (lower 3 m)
    dm = paint(f"EXT_wdoor_{name}", (0.45, 0.18, 0.08), 0.35, 0.5)
    box(name + "_doorleaf", (1.0, 0.06, 2.3), (cx, yf - 0.12, 1.15 + 0.3), dm, C, bevel=0.01)
    vplane(name + "_doorglass", cx - 0.35, cx + 0.35, 1.6, 2.4, yf - 0.16, M_["glass"], C)
    sphere(name + "_doorknob", 0.035, (cx + 0.38, yf - 0.18, 1.45), M_["brass"], C)
    box(name + "_doorframe", (1.2, 0.1, 2.5), (cx, yf - 0.08, 1.25 + 0.3), trim, C, bevel=0.01)
    box(name + "_kickL", (cx - 0.65 - x0 - 0.35, 0.1, 0.42), ((x0 + 0.35 + cx - 0.65) / 2, yf - 0.16, 0.51), trim, C, bevel=0.01)
    box(name + "_kickR", (x1 - 0.35 - cx - 0.65, 0.1, 0.42), ((x1 - 0.35 + cx + 0.65) / 2, yf - 0.16, 0.51), trim, C, bevel=0.01)
    # wooden boardwalk + porch roof on posts
    box(name + "_boardwalk", (w, 2.4, 0.3), (cx, yf - 1.2, 0.15), M_["deck"], C, bevel=0.01)
    if porch:
        box(name + "_porchroof", (w, 2.5, 0.1), (cx, yf - 1.25, 3.25), M_["planks"], C, rot=(math.radians(-6), 0, 0), bevel=0.01)
        box(name + "_fascia", (w, 0.06, 0.25), (cx, yf - 2.45, 3.0), trim, C, bevel=0.01)
        for px in (x0 + 0.15, cx, x1 - 0.15):
            box(name + f"_post{px:.1f}", (0.14, 0.14, 2.75), (px, yf - 2.3, 0.3 + 1.375), trim, C, bevel=0.015)
            box(name + f"_postcap{px:.1f}", (0.2, 0.2, 0.08), (px, yf - 2.3, 3.0), trim, C, bevel=0.01)
        # barrels, crates, a hitching rail
        if r.random() < 0.7:
            lathe(name + "_barrel", [(0, 0), (0.25, 0), (0.29, 0.35), (0.25, 0.7), (0, 0.7)], C, [M_["planks_brown"]], segs=20, loc=(x0 + 0.6, yf - 0.6, 0.3))
        if r.random() < 0.7:
            box(name + "_crate", (0.5, 0.5, 0.45), (x1 - 0.7, yf - 0.5, 0.525), M_["planks"], C, bevel=0.02)
    return h


def grain_silo(name, C, loc, r=2.6, h=12.0):
    x, y, z = loc
    m = mat_noise_color("EXT_silo_metal", (0.62, 0.64, 0.66), (0.78, 0.8, 0.82), 0.3, 0.3)
    nt = m.node_tree
    P = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    P.inputs["Metallic"].default_value = 0.8
    if not any(n.type == "TEX_WAVE" for n in nt.nodes):
        wv = nt.nodes.new("ShaderNodeTexWave")
        wv.wave_type = "BANDS"
        wv.bands_direction = "Z"
        wv.inputs["Scale"].default_value = 12
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = 0.3
        nt.links.new(wv.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs[0], P.inputs["Normal"])
    lathe(name, [(0, 0), (r, 0), (r, h), (r + 0.1, h), (0.4, h + r * 0.7), (0.4, h + r * 0.7 + 0.5), (0, h + r * 0.7 + 0.5)], C, [m], segs=48, loc=(x, y, z))
    for k in range(int(h / 1.5)):
        bpy.ops.mesh.primitive_torus_add(major_radius=r + 0.02, minor_radius=0.04, major_segments=48, location=(x, y, z + 0.8 + k * 1.5))
        t = bpy.context.object
        t.data.materials.append(m)
        _link(t, C)
    # ladder
    for s in (-0.2, 0.2):
        tube(name + f"_ladder{s}", [(x + s, y - r - 0.12, z), (x + s, y - r - 0.12, z + h)], 0.025, C, M_["chrome"], res=1)
    for k in range(int(h / 0.4)):
        tube(name + f"_rung{k}", [(x - 0.2, y - r - 0.12, z + 0.3 + k * 0.4), (x + 0.2, y - r - 0.12, z + 0.3 + k * 0.4)], 0.015, C, M_["chrome"], res=0)


def grain_elevator(name, C, loc, w=5.0, d=5.0, h=16.0):
    x, y, z = loc
    rm = paint("EXT_elevator_red", (0.65, 0.12, 0.08), 0.6, 0.1)
    box(name, (w, d, h), (x, y, z + h / 2), M_["planks_brown"] if False else rm, C, bevel=0.03)
    box(name + "_head", (w * 0.6, d * 0.8, 3.0), (x, y, z + h + 1.5), rm, C, bevel=0.03)
    me = bpy.data.meshes.new(name + "_cap")
    hz = z + h + 3.0
    me.from_pydata([(x - w * 0.35, y - d * 0.45, hz), (x + w * 0.35, y - d * 0.45, hz), (x + w * 0.35, y + d * 0.45, hz), (x - w * 0.35, y + d * 0.45, hz), (x, y - d * 0.45, hz + 1.4), (x, y + d * 0.45, hz + 1.4)], [], [(0, 4, 5, 3), (1, 2, 5, 4), (0, 1, 4), (3, 5, 2)])
    cap = _obj(name + "_cap", me, C)
    cap.data.materials.append(paint("EXT_elevator_roof", (0.75, 0.76, 0.78), 0.3, 0.2, 0.7))
    for k in range(int(h / 1.2)):
        box(name + f"_trim{k}", (w + 0.04, d + 0.04, 0.05), (x, y, z + 1 + k * 1.2), paint("EXT_elevator_trim", (0.55, 0.1, 0.06), 0.6, 0.1), C, bevel=0.0)
    box(name + "_door", (1.6, 0.1, 2.4), (x, y - d / 2 - 0.03, z + 1.2), M_["trim_white"], C, bevel=0.01)
    tube(name + "_chute", [(x + w / 2, y, z + h - 1), (x + w / 2 + 3.5, y, z + 3)], 0.25, C, paint("EXT_chute", (0.7, 0.7, 0.72), 0.3, 0.2, 0.7), res=3)


def water_tower(name, C, loc, r=3.0, h=14.0):
    x, y, z = loc
    tm = paint("EXT_tower_white", (0.92, 0.93, 0.95), 0.3, 0.4)
    lm = paint("EXT_tower_legs", (0.6, 0.62, 0.66), 0.4, 0.2, 0.6)
    lathe(name + "_tank", [(0, 0), (r * 0.6, 0.0), (r, r * 0.5), (r, r * 0.5 + 3.2), (r + 0.1, r * 0.5 + 3.3), (0.3, r * 0.5 + 5.0), (0.3, r * 0.5 + 5.4), (0, r * 0.5 + 5.5)], C, [tm], segs=48, loc=(x, y, z + h))
    band = paint("EXT_tower_band", (0.1, 0.35, 0.7), 0.3, 0.4)
    cyl(name + "_band", r + 0.03, 0.6, (x, y, z + h + r * 0.5 + 1.6), band, C, segs=48)
    for k in range(4):
        a = k / 4 * 6.283 + math.pi / 4
        top = (x + math.cos(a) * r * 0.85, y + math.sin(a) * r * 0.85, z + h + 1.2)
        bot = (x + math.cos(a) * r * 1.25, y + math.sin(a) * r * 1.25, z)
        tube(name + f"_leg{k}", [bot, top], 0.14, C, lm, res=2)
        b2 = (x + math.cos(a + 1.5708) * r * 1.25, y + math.sin(a + 1.5708) * r * 1.25, z)
        t2 = (x + math.cos(a + 1.5708) * r * 0.85, y + math.sin(a + 1.5708) * r * 0.85, z + h + 1.2)
        for f0, f1 in ((0.0, 0.5), (0.5, 1.0)):
            pa = V(bot).lerp(V(top), f0)
            pb = V(b2).lerp(V(t2), f1)
            tube(name + f"_x{k}{f0}", [tuple(pa), tuple(pb)], 0.04, C, lm, res=1)
            pa = V(bot).lerp(V(top), f1)
            pb = V(b2).lerp(V(t2), f0)
            tube(name + f"_y{k}{f0}", [tuple(pa), tuple(pb)], 0.04, C, lm, res=1)
    bpy.ops.mesh.primitive_torus_add(major_radius=r + 0.4, minor_radius=0.05, location=(x, y, z + h + r * 0.5 + 0.2))
    t = bpy.context.object
    t.data.materials.append(lm)
    _link(t, C)
    cyl(name + "_catwalk", r + 0.4, 0.06, (x, y, z + h + r * 0.5 - 0.6), lm, C, segs=48)


def telephone_poles(name, C, x, y0, y1, step=14.0):
    pm = M_["bark"]
    y = y0
    prev = None
    i = 0
    while y < y1:
        cyl(f"{name}{i}", 0.13, 9.0, (x, y, 4.5), pm, C, segs=10)
        lbox(f"{name}{i}_cross", (1.8, 0.12, 0.12), (x, y, 8.4), pm, C, bevel=0.01)
        if prev:
            for s in (-0.8, 0.8):
                pts = [(x + s, prev, 8.48), (x + s, (prev + y) / 2, 8.1), (x + s, y, 8.48)]
                tube(f"{name}{i}_wire{s}", smooth_path(pts, 6), 0.01, C, M_["rubber"], res=0)
        prev = y
        y += step
        i += 1


# =========================================================== SHOT 11: prairie main street (high angle)
def set_prairie_main_street():
    """Small-town main street running +Y (dirt-gold road x -4..4, plank boardwalks), false-front stores both sides,
    grain silos + elevator + water tower at the far end, wheat fields to the horizon. HIGH camera."""
    _mats()
    C = coll("EXT_prairie_main")
    road = mat_noise_color("EXT_dirt_road", (0.55, 0.38, 0.22), (0.72, 0.55, 0.35), 0.6, 0.85, bump=0.3)
    box("EXT_pm_road", (8.4, 90, 0.2), (0, 25, -0.1), road, C, bevel=0)
    box("EXT_pm_ground", (300, 300, 0.2), (0, 60, -0.12), mat_noise_color("EXT_prairie_ground", (0.4, 0.42, 0.12), (0.6, 0.55, 0.2), 0.08, 0.9), C, bevel=0)
    # tyre ruts
    for s in (-1.4, 1.4):
        box(f"EXT_pm_rut{s}", (0.5, 90, 0.01), (s, 25, 0.0), mat_noise_color("EXT_rut", (0.45, 0.3, 0.17), (0.58, 0.42, 0.26), 1.5, 0.9), C, bevel=0)
    # stores: left side faces +X (rotate +90), right side faces -X (rotate -90)
    pal = [(M_["planks_brown"], ((0.75, 0.15, 0.1),)), (M_["planks_blue"], ((0.95, 0.75, 0.2),)), (M_["brick"], ((0.1, 0.35, 0.55),)),
           (M_["siding_white"], ((0.2, 0.5, 0.3),)), (M_["planks_green"], ((0.85, 0.45, 0.1),)), (paint("EXT_mustard_wall", (0.9, 0.65, 0.18), 0.6, 0.1), ((0.55, 0.15, 0.4),))]
    Lc = coll("EXT_pm_left", C)
    Rc = coll("EXT_pm_right", C)
    TL = Matrix.Rotation(math.radians(90), 4, "Z")
    TR = Matrix.Rotation(math.radians(-90), 4, "Z")
    y = -12.0
    i = 0
    while y < 30:
        w = 5.5 + (i % 3) * 0.8
        wall, aw = pal[i % len(pal)]
        transformed(Lc, TL, western_store, f"EXT_pm_L{i}", Lc, y, y + w, 6.6, h=4.0 + (i % 2) * 0.6, front_h=5.4 + (i % 3) * 0.7, wall=wall, seed=i, awn=aw)
        wall2, aw2 = pal[(i + 3) % len(pal)]
        transformed(Rc, TR, western_store, f"EXT_pm_R{i}", Rc, -(y + w), -y, 6.6, h=4.0 + ((i + 1) % 2) * 0.6, front_h=5.4 + ((i + 1) % 3) * 0.7, wall=wall2, seed=i + 50, awn=aw2)
        y += w + 0.4
        i += 1
    # flower barrels + lamp posts along the boardwalk edge
    for k, yy in enumerate(range(-8, 30, 8)):
        for s in (-1, 1):
            lamp_post(f"EXT_pm_lamp{k}{s}", C, (s * 4.25, yy, 0.0), h=4.0)
            planter(f"EXT_pm_pl{k}{s}", C, (s * 4.3, yy + 3.0, 0.0), size=(0.5, 1.0, 0.4), seed=100 + k * 2 + (s > 0))
    # a pickup truck + bench for life
    parked_car("EXT_pm_truck", C, (-3.0, 12.0, 0.0), rot_z=math.radians(90), color=(0.15, 0.4, 0.75))
    parked_car("EXT_pm_car2", C, (3.0, 22.0, 0.0), rot_z=math.radians(-90), color=(0.9, 0.25, 0.12))
    # end of the street: grain silos, elevator, water tower, telephone poles, wheat to the horizon
    grain_silo("EXT_pm_silo1", C, (-14.0, 50.0, 0), r=2.8, h=13)
    grain_silo("EXT_pm_silo2", C, (-8.2, 51.0, 0), r=2.8, h=13)
    grain_silo("EXT_pm_silo3", C, (-11.0, 56.5, 0), r=2.4, h=11)
    grain_elevator("EXT_pm_elevator", C, (-19.5, 53.0, 0), h=17)
    box("EXT_pm_yard", (16, 14, 0.04), (-12, 53, 0.0), mat_noise_color("EXT_dirt_yard", (0.55, 0.38, 0.22), (0.72, 0.55, 0.35), 0.6, 0.85), C, bevel=0)
    water_tower("EXT_pm_tower", C, (13.0, 46.0, 0), r=3.2, h=15)
    telephone_poles("EXT_pm_pole", C, 9.5, -10, 80)
    wheat_field("EXT_pm_wheat_endL", [(-80, 34), (-17, 34), (-17, 160), (-80, 160)], C, density=45, seed=5)
    wheat_field("EXT_pm_wheat_endL2", [(-17, 60), (-4.5, 60), (-4.5, 160), (-17, 160)], C, density=45, seed=9)
    wheat_field("EXT_pm_wheat_endR", [(4.5, 34), (80, 34), (80, 160), (4.5, 160)], C, density=45, seed=8)
    box("EXT_pm_road_far", (8.4, 90, 0.2), (0, 115.0, -0.1), road, C, bevel=0)
    # bunting strung across the street between the false fronts
    flag_cols = [paint(f"EXT_flag{i}", c, 0.5, 0.1, **{"Sheen Weight": 0.4}) for i, c in enumerate([(0.9, 0.1, 0.1), (0.98, 0.75, 0.05), (0.1, 0.4, 0.85), (0.15, 0.65, 0.3), (0.95, 0.45, 0.65)])]
    for j, by in enumerate((-2.0, 8.0, 18.0)):
        pts = [(-6.4 + 12.8 * t / 20, by + 1.5 * t / 20, 5.0 - 0.9 * math.sin(math.pi * t / 20)) for t in range(21)]
        tube(f"EXT_pm_buntline{j}", pts, 0.008, C, M_["rubber"], res=0)
        for k in range(1, 20):
            px, py, pz = pts[k]
            mb = MB()
            bmv = mb.bm
            v1 = bmv.verts.new((-0.14, 0, 0)); v2 = bmv.verts.new((0.14, 0, 0)); v3 = bmv.verts.new((0, 0, -0.32))
            bmv.faces.new((v1, v2, v3))
            fo = mb.obj(f"EXT_pm_flag{j}_{k}", C, [flag_cols[(k + j) % 5]], loc=(px, py, pz), rot=(0, 0, math.atan2(1.5, 12.8)))
            fo.modifiers.new("s", "SOLIDIFY").thickness = 0.01
    # hay bales + water trough + wagon wheel
    hay = mat_noise_color("EXT_hay", (0.75, 0.55, 0.2), (0.95, 0.8, 0.4), 8.0, 0.8, bump=0.6)
    for k, (hx, hy) in enumerate([(-4.6, 27.5), (-4.6, 28.8), (4.7, 6.0), (-4.7, 0.5)]):
        cyl(f"EXT_pm_hay{k}", 0.6, 1.1, (hx, hy, 0.6), hay, C, segs=28, rot=(0, math.pi / 2, 0), bevel=0.15)
    box("EXT_pm_trough", (0.6, 2.0, 0.5), (4.6, 14.0, 0.25), M_["planks_brown"], C, bevel=0.03)
    box("EXT_pm_trough_water", (0.48, 1.88, 0.02), (4.6, 14.0, 0.46), mat_water(), C, bevel=0)
    wheat_field("EXT_pm_wheat_l", [(-60, -20), (-13, -20), (-13, 35), (-60, 35)], C, density=35, seed=6)
    wheat_field("EXT_pm_wheat_r", [(13, -20), (60, -20), (60, 35), (13, 35)], C, density=35, seed=7)
    for i, (tx, ty) in enumerate([(-16, 38), (18, 30), (-25, 70), (30, 75), (10, 95)]):
        tree(f"EXT_pm_tree{i}", C, (tx, ty, 0), h=8, crown=3.0, seed=120 + i, blobs=9)
    lights = world_and_sun("prairie_main_street", hdri="sunflowers_puresky", cam_strength=1.0, light_strength=0.5, rot_z=150, sun_energy=9.0, sun_rot=(45, 0, -35), sun_color=(1.0, 0.86, 0.66))
    return {
        "camera": cam((0.6, -11.0, 8.0), (0.0, 22.0, 2.2), 56.0),
        "marks": {"ITEM_LINE_start": (-3.2, 4.0, 1.5, 0.0), "ITEM_LINE_end": (3.2, 8.5, 1.5, 0.0), "HERO": (-3.0, 2.6, 0.0, 70.0),
                  "TOWN": (0.0, 21.0, 0.0, 0.0),
                  **{f"TOWN_{k}": (-2.8 + k * 0.8, 20.5 + (k % 2) * 0.9, 0.0, 0.0) for k in range(8)}},
        "lights": lights,
    }


# =========================================================== SHOT 12: white prairie farmhouse
def set_prairie_house():
    """White two-storey farmhouse, front wall y=8.0 facing -Y; full-width porch (floor z=0.62, y 5.6..8.0) with columns,
    railing and steps at x=0; picket fence at y=-1 with a gate gap x -0.9..0.9; mailbox; lawn; wheat behind + big sky."""
    _mats()
    C = coll("EXT_prairie_house")
    YH = 8.0
    W = 10.0
    box("EXT_ph_ground", (300, 300, 0.2), (0, 60, -0.1), M_["grass_ground"], C, bevel=0)
    road = mat_noise_color("EXT_dirt_road", (0.55, 0.38, 0.22), (0.72, 0.55, 0.35), 0.6, 0.85, bump=0.3)
    box("EXT_ph_road", (200, 6, 0.2), (0, -6.0, -0.08), road, C, bevel=0)
    # house body
    sid = M_["siding_white"]
    trim = M_["trim_white"]
    box("EXT_ph_body", (W, 7.0, 6.4), (0, YH + 3.5, 3.2), sid, C, bevel=0.02)
    box("EXT_ph_found", (W + 0.1, 7.1, 0.62), (0, YH + 3.5, 0.31), mat_noise_color("EXT_fieldstone", (0.45, 0.4, 0.36), (0.62, 0.56, 0.5), 4.0, 0.8, bump=0.8), C, bevel=0.02)
    # main gable roof (ridge along X) + front cross-gable
    rm = paint("EXT_ph_roof", (0.32, 0.12, 0.09), 0.5, 0.2)
    rmat = M_["roof"]
    def gable(nm, x0, x1, y0, y1, z0, ridge, axis="X"):
        me = bpy.data.meshes.new(nm)
        if axis == "X":
            ym = (y0 + y1) / 2
            v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, ym, ridge), (x1, ym, ridge)]
            f = [(0, 1, 5, 4), (3, 4, 5, 2)]
            gf = [(0, 4, 3), (1, 2, 5)]
        else:
            xm = (x0 + x1) / 2
            v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (xm, y0, ridge), (xm, y1, ridge)]
            f = [(0, 4, 5, 3), (1, 2, 5, 4)]
            gf = [(0, 1, 4), (3, 5, 2)]
        me.from_pydata(v, [], f)
        o = _obj(nm, me, C)
        o.data.materials.append(rmat)
        o.modifiers.new("s", "SOLIDIFY").thickness = 0.15
        me2 = bpy.data.meshes.new(nm + "_gable")
        me2.from_pydata(v, [], gf)
        g = _obj(nm + "_gable", me2, C)
        g.data.materials.append(sid)
        return o
    gable("EXT_ph_roof_main", -W / 2 - 0.4, W / 2 + 0.4, YH - 0.5, YH + 7.5, 6.4, 9.6, "X")
    gable("EXT_ph_roof_front", -2.2, 2.2, YH - 0.6, YH + 2.0, 6.0, 8.9, "Y")
    for s_ in (-1, 1):
        tube(f"EXT_ph_rake{s_}", [(s_ * 2.25, YH - 0.62, 5.95), (0, YH - 0.62, 8.95)], 0.07, C, trim, res=1)
    box("EXT_ph_frontgable_wall", (4.0, 0.2, 0.01), (0, YH - 0.1, 6.0), sid, C, bevel=0)
    me = bpy.data.meshes.new("EXT_ph_fg_tri")
    me.from_pydata([(-2.0, YH - 0.45, 6.0), (2.0, YH - 0.45, 6.0), (0, YH - 0.45, 8.65)], [], [(0, 1, 2)])
    tri = _obj("EXT_ph_fg_tri", me, C)
    tri.data.materials.append(sid)
    box("EXT_ph_fg_box", (4.0, 0.45, 0.01), (0, YH - 0.22, 6.0), sid, C, bevel=0)
    # gable round window
    cyl("EXT_ph_oculus", 0.45, 0.08, (0, YH - 0.5, 7.1), trim, C, segs=32, rot=(math.pi / 2, 0, 0))
    cyl("EXT_ph_oculus_glass", 0.36, 0.09, (0, YH - 0.5, 7.1), M_["glass_dark"], C, segs=32, rot=(math.pi / 2, 0, 0))
    # chimney
    box("EXT_ph_chimney", (0.8, 0.8, 3.0), (3.2, YH + 4.5, 9.0), M_["brick"], C, bevel=0.02)
    box("EXT_ph_chimcap", (0.95, 0.95, 0.12), (3.2, YH + 4.5, 10.5), M_["concrete"], C, bevel=0.01)
    # corner boards + fascia
    for s in (-1, 1):
        box(f"EXT_ph_corner{s}", (0.2, 0.2, 5.8), (s * W / 2, YH - 0.02, 3.5), trim, C, bevel=0.01)
    box("EXT_ph_fascia", (W + 0.8, 0.25, 0.25), (0, YH - 0.45, 6.35), trim, C, bevel=0.01)
    # windows with shutters (ground + upper)
    sh = paint("EXT_ph_shutter", (0.1, 0.32, 0.5), 0.35, 0.5)
    for wx in (-3.4, 3.4):
        window_unit(f"EXT_ph_gw{wx}", C, wx, YH - 0.02, 1.5, 1.1, 1.9, trim, curtain=(0.95, 0.9, 0.8), shutters=sh, mullions=(1, 2))
    for wx in (-3.4, -1.0, 1.0, 3.4):
        window_unit(f"EXT_ph_uw{wx}", C, wx, YH - 0.02 if abs(wx) > 2 else YH - 0.47, 3.9, 0.95, 1.6, trim, curtain=(0.95, 0.9, 0.8), shutters=sh if abs(wx) > 2 else None, mullions=(1, 2))
    # front door with sidelights, number 14
    dzf = 0.62
    dm = paint("EXT_ph_door", (0.6, 0.08, 0.06), 0.3, 0.7)
    box("EXT_ph_doorleaf", (1.0, 0.07, 2.2), (0, YH + 0.04, dzf + 1.1), dm, C, bevel=0.01)
    for px in (-0.24, 0.24):
        for pz, ph in ((0.3, 0.6), (1.1, 0.8)):
            box(f"EXT_ph_dpanel{px}{pz}", (0.34, 0.03, ph), (px, YH + 0.0, dzf + pz + ph / 2 - 0.1), dm, C, bevel=0.02, segs=3)
    sphere("EXT_ph_knob", 0.04, (0.38, YH - 0.03, dzf + 1.05), M_["brass"], C)
    for s in (-1, 1):
        vplane(f"EXT_ph_sidelight{s}", s * 0.6 - 0.15, s * 0.6 + 0.15, dzf + 0.5, dzf + 2.2, YH + 0.0, M_["glass"], C)
        box(f"EXT_ph_dframe{s}", (0.1, 0.12, 2.4), (s * 0.82, YH - 0.03, dzf + 1.2), trim, C, bevel=0.01)
        box(f"EXT_ph_dframe_in{s}", (0.06, 0.12, 2.3), (s * 0.5, YH - 0.03, dzf + 1.15), trim, C, bevel=0.01)
    box("EXT_ph_dhead", (1.9, 0.18, 0.2), (0, YH - 0.05, dzf + 2.4), trim, C, bevel=0.015)
    vplane("EXT_ph_sideroom", -1.0, 1.0, dzf, dzf + 2.4, YH + 0.3, M_["interior_warm"], C)
    # number plaque "14" right of the door (the only writing)
    lbox("EXT_ph_plaque", (0.4, 0.04, 0.3), (1.12, YH - 0.05, dzf + 1.7), paint("EXT_ph_plaque_bg", (0.08, 0.2, 0.35), 0.3, 0.5), C, bevel=0.015)
    text_obj("EXT_ph_number", "14", C, M_["brass"], size=0.24, extrude=0.012, loc=(1.12, YH - 0.08, dzf + 1.69))
    lamp = paint("EXT_ph_lamp", (1, 0.9, 0.7), 0.2, 0.5, **{"Emission Color": (1.0, 0.78, 0.5, 1), "Emission Strength": 2.0})
    cyl("EXT_ph_porchlamp", 0.09, 0.25, (-1.12, YH - 0.12, dzf + 1.9), lamp, C, segs=6)
    cyl("EXT_ph_porchlampcap", 0.12, 0.06, (-1.12, YH - 0.12, dzf + 2.05), M_["metal_black"], C, segs=6, r2=0.03)
    # porch: deck, columns, railing with balusters, roof, steps
    PY0 = YH - 2.4
    box("EXT_ph_porchdeck", (W - 0.4, YH - PY0, 0.12), (0, (PY0 + YH) / 2, dzf - 0.06), M_["deck"], C, bevel=0.01)
    box("EXT_ph_porchskirt", (W - 0.4, YH - PY0, dzf - 0.12), (0, (PY0 + YH) / 2, (dzf - 0.12) / 2), M_["trim_white"], C, bevel=0.01)
    for k in range(int((W - 0.4) / 0.25)):
        box(f"EXT_ph_lattice{k}", (0.05, 0.02, dzf - 0.2), (-(W - 0.4) / 2 + 0.12 + k * 0.25, PY0 - 0.01, (dzf - 0.12) / 2), paint("EXT_ph_lattice", (0.8, 0.8, 0.76), 0.5, 0.1), C, rot=(0, math.radians(30), 0), bevel=0)
    cols = [-4.6, -2.9, -1.35, 1.35, 2.9, 4.6]
    for cxx in cols:
        lathe(f"EXT_ph_col{cxx}", [(0, 0), (0.17, 0), (0.17, 0.12), (0.12, 0.2), (0.11, 2.45), (0.15, 2.52), (0.15, 2.6), (0, 2.6)], C, [trim], segs=24, loc=(cxx, PY0 + 0.2, dzf))
    box("EXT_ph_porchbeam", (W - 0.3, 0.3, 0.3), (0, PY0 + 0.2, dzf + 2.75), trim, C, bevel=0.015)
    box("EXT_ph_porchroof", (W - 0.1, YH - PY0 + 0.4, 0.12), (0, (PY0 + YH) / 2 - 0.1, dzf + 3.0), M_["roof"], C, rot=(math.radians(-8), 0, 0), bevel=0.01)
    box("EXT_ph_porchceiling", (W - 0.4, YH - PY0, 0.04), (0, (PY0 + YH) / 2, dzf + 2.6), paint("EXT_ph_ceiling", (0.6, 0.8, 0.85), 0.5, 0.1), C, bevel=0)
    for a, b in ((-4.6, -1.35), (1.35, 4.6)):
        box(f"EXT_ph_rail_top{a}", (b - a, 0.12, 0.07), ((a + b) / 2, PY0 + 0.2, dzf + 0.9), trim, C, bevel=0.01)
        box(f"EXT_ph_rail_bot{a}", (b - a, 0.1, 0.06), ((a + b) / 2, PY0 + 0.2, dzf + 0.12), trim, C, bevel=0.01)
        n = int((b - a) / 0.14)
        for k in range(1, n):
            box(f"EXT_ph_bal{a}{k}", (0.045, 0.045, 0.75), (a + k * (b - a) / n, PY0 + 0.2, dzf + 0.5), trim, C, bevel=0.008)
    for i in range(3):
        ztop = dzf - i * 0.2
        box(f"EXT_ph_step{i}", (1.9, 0.32 + i * 0.32, ztop), (0, PY0 - (i * 0.32 + 0.32) / 2, ztop / 2), M_["deck"], C, bevel=0.01)
    # porch furniture: rocking chair + potted plants + hanging fern
    for s in (-1, 1):
        potted_plant(f"EXT_ph_pot{s}", C, (s * 1.35, PY0 + 0.6, dzf), seed=140 + s, h=0.45, color=(0.8, 0.35, 0.15))
        shrub(f"EXT_ph_bush{s}", C, (s * 3.6, PY0 - 0.6, 0), r=0.7, seed=150 + s, n=6, flowers=[paint("EXT_bloom_pink", (0.95, 0.4, 0.65), 0.4, 0.3), paint("EXT_bloom_white", (0.95, 0.93, 0.88), 0.4, 0.3)])
        shrub(f"EXT_ph_bush2{s}", C, (s * 1.8, PY0 - 0.5, 0), r=0.5, seed=160 + s, n=4, flowers=[paint("EXT_bloom_yel", (1.0, 0.72, 0.03), 0.4, 0.3)])
        hanging_basket(f"EXT_ph_fern{s}", C, (s * 1.8, PY0 + 0.25, dzf + 2.0))
    rc = paint("EXT_ph_rocker", (0.55, 0.3, 0.12), 0.4, 0.4)
    for s in (-1, 1):
        rx = s * 3.3
        lbox(f"EXT_ph_rseat{s}", (0.55, 0.5, 0.05), (rx, YH - 0.9, dzf + 0.45), rc, C, bevel=0.01)
        lbox(f"EXT_ph_rback{s}", (0.55, 0.05, 0.7), (rx, YH - 0.62, dzf + 0.85), rc, C, rot=(math.radians(-12), 0, 0), bevel=0.01)
        for sx in (-0.25, 0.25):
            tube(f"EXT_ph_rrock{s}{sx}", [(rx + sx, YH - 1.25, dzf + 0.08), (rx + sx, YH - 0.9, dzf + 0.02), (rx + sx, YH - 0.55, dzf + 0.08)], 0.025, C, rc, res=1)
            tube(f"EXT_ph_rleg{s}{sx}", [(rx + sx, YH - 1.05, dzf + 0.04), (rx + sx, YH - 1.05, dzf + 0.45)], 0.02, C, rc, res=1)
    # front walk, picket fence, gate posts, mailbox
    box("EXT_ph_walk", (1.4, PY0 + 1.0, 0.04), (0, (PY0 - 1.0) / 2 - 0.4, 0.0), M_["pavement"], C, bevel=0.005)
    pk = M_["trim_white"]
    for a, b in ((-9.0, -0.95), (0.95, 9.0)):
        box(f"EXT_ph_fence_rail1{a}", (b - a, 0.04, 0.07), ((a + b) / 2, -1.0, 0.35), pk, C, bevel=0.008)
        box(f"EXT_ph_fence_rail2{a}", (b - a, 0.04, 0.07), ((a + b) / 2, -1.0, 0.8), pk, C, bevel=0.008)
        n = int((b - a) / 0.16)
        for k in range(n + 1):
            px = a + k * (b - a) / n
            mb = MB()
            mb.box((0.08, 0.025, 0.95), loc=(0, 0, 0.475))
            mb.cyl(0.04, 0.0, 0.09, loc=(0, 0, 0.99), segs=4, rot=(0, 0, math.pi / 4))
            o = mb.obj(f"EXT_ph_picket{a}{k}", C, [pk], loc=(px, -1.03, 0.0))
            o.scale = (1, 0.45, 1)
    for s in (-1, 1):
        box(f"EXT_ph_gatepost{s}", (0.14, 0.14, 1.15), (s * 0.95, -1.0, 0.575), pk, C, bevel=0.015)
        sphere(f"EXT_ph_gateball{s}", 0.08, (s * 0.95, -1.0, 1.22), pk, C)
    cyl("EXT_ph_mailpost", 0.05, 1.05, (-2.0, -1.55, 0.525), M_["planks_brown"], C, segs=8)
    mb = MB()
    mb.box((0.5, 0.22, 0.12), loc=(0, 0, 0.0))
    mb.cyl(0.11, 0.11, 0.5, loc=(0, 0, 0.06), rot=(0, math.pi / 2, 0), segs=24)
    mbox = mb.obj("EXT_ph_mailbox", C, [paint("EXT_mailbox", (0.15, 0.3, 0.6), 0.3, 0.6)], smooth=True, loc=(-2.0, -1.55, 1.1), rot=(0, 0, math.pi / 2))
    lbox("EXT_ph_mailflag", (0.02, 0.06, 0.25), (-1.87, -1.45, 1.25), paint("EXT_flag_red", (0.85, 0.05, 0.05), 0.3, 0.5), C, bevel=0.005)
    # lawn, flower beds along the porch, big tree, wheat around and behind, distant barn
    grass_field("EXT_ph_lawn_l", [(-14, -0.95), (-0.72, -0.95), (-0.72, PY0 - 1.0), (-14, PY0 - 1.0)], C, density=380, seed=11, flowers=1.0, gscale=(0.8, 1.5))
    grass_field("EXT_ph_lawn_r", [(0.72, -0.95), (14, -0.95), (14, PY0 - 1.0), (0.72, PY0 - 1.0)], C, density=380, seed=12, flowers=1.0, gscale=(0.8, 1.5))
    grass_field("EXT_ph_verge", [(-14, -3.0), (14, -3.0), (14, -1.1), (-14, -1.1)], C, density=420, seed=13, gscale=(0.8, 1.6))
    tree("EXT_ph_bigtree", C, (-7.0, 0.5, 0), h=9.5, crown=3.4, seed=170, blobs=18)
    tree("EXT_ph_tree2", C, (9.0, 12.0, 0), h=8.0, crown=2.8, seed=171)
    wheat_field("EXT_ph_wheat_back", [(-80, 16), (80, 16), (80, 140), (-80, 140)], C, density=40, seed=14)
    wheat_field("EXT_ph_wheat_l", [(-80, 1.5), (-6.5, 1.5), (-6.5, 16), (-80, 16)], C, density=60, seed=15)
    wheat_field("EXT_ph_wheat_r", [(5.6, 4.7), (80, 4.7), (80, 16), (5.6, 16)], C, density=70, seed=16)
    box("EXT_ph_barn", (8, 10, 6), (-22, 45, 3), paint("EXT_barn_red", (0.65, 0.1, 0.07), 0.6, 0.1), C, bevel=0.05)
    me = bpy.data.meshes.new("EXT_ph_barnroof")
    me.from_pydata([(-26.3, 39.8, 6), (-17.7, 39.8, 6), (-17.7, 50.2, 6), (-26.3, 50.2, 6), (-22, 39.8, 9), (-22, 50.2, 9)], [], [(0, 4, 5, 3), (1, 2, 5, 4), (0, 1, 4), (3, 5, 2)])
    br = _obj("EXT_ph_barnroof", me, C)
    br.data.materials.append(paint("EXT_barn_roof", (0.35, 0.35, 0.38), 0.4, 0.2, 0.5))
    grain_silo("EXT_ph_silo", C, (-15.5, 47, 0), r=2.0, h=9)
    telephone_poles("EXT_ph_pole", C, 0, 0, 0) if False else None
    lights = world_and_sun("prairie_house", hdri="sunflowers_puresky", cam_strength=1.0, light_strength=0.5, rot_z=200, sun_energy=9.0, sun_rot=(45, 0, -38), sun_color=(1.0, 0.86, 0.66))
    lights.append(area_light("prairie_house", "EXT_fill_house", 1500, (0.0, -6.0, 5.0), (0, 6.0, 1.8), 8.0, (1.0, 0.95, 0.9)))
    return {
        "camera": cam((3.4, -8.4, 1.45), (0.9, 6.0, 3.2), 56.0),
        "marks": {"HERO_porch": (0.0, YH - 1.2, dzf, 0.0), "A_lawn": (-0.55, -0.2, 0.0, 180.0), "B_lawn": (0.6, 0.5, 0.0, 180.0)},
        "lights": lights,
    }


# =========================================================== small props (each returns its root object, in collection EXT_PROPS)
def _props_coll():
    return coll("EXT_PROPS")


def _root(name, objs, C):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = 0.05
    C.objects.link(e)
    bpy.context.view_layer.update()
    for o in objs:
        if o.parent is None and o is not e:
            o.parent = e
    return e


def make_fish_pen():
    """Ballpoint pen shaped like a cartoon fish (~17 cm). Root at the pen's centre; tip points +X, fish side faces -Y."""
    _mats()
    C = _props_coll()
    body = paint("EXT_fishpen_orange", (1.0, 0.38, 0.03), 0.2, 0.8)
    belly = paint("EXT_fishpen_belly", (1.0, 0.85, 0.4), 0.25, 0.8)
    fin = paint("EXT_fishpen_fin", (0.05, 0.55, 0.7), 0.25, 0.8)
    objs = []
    objs.append(sphere("FISHPEN_body", 0.05, (0, 0, 0), body, C, scale=(1.55, 0.62, 0.72), segs=32, rings=20))
    objs.append(sphere("FISHPEN_belly", 0.045, (0.005, -0.004, -0.012), belly, C, scale=(1.45, 0.6, 0.55), segs=28, rings=16))
    # stripes
    for k, x in enumerate((-0.02, 0.015)):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.034 - abs(x) * 0.2, minor_radius=0.006, location=(x, 0, 0), rotation=(0, math.pi / 2, 0))
        t = bpy.context.object
        t.name = f"FISHPEN_stripe{k}"
        t.scale = (1.0, 0.95, 1.12)
        t.data.materials.append(paint("EXT_fishpen_white", (0.97, 0.95, 0.9), 0.2, 0.8))
        _smooth(t.data)
        _link(t, C)
        objs.append(t)
    # tail fin (two lobes) + dorsal fin + side fins
    for sz in (-1, 1):
        o = sphere(f"FISHPEN_tail{sz}", 0.03, (-0.085, 0, sz * 0.022), fin, C, scale=(1.2, 0.18, 0.55), segs=16, rings=10)
        o.rotation_euler = (0, sz * math.radians(35), 0)
        objs.append(o)
    o = sphere("FISHPEN_dorsal", 0.028, (-0.005, 0, 0.034), fin, C, scale=(1.4, 0.15, 0.6), segs=16, rings=10)
    o.rotation_euler = (0, math.radians(-15), 0)
    objs.append(o)
    for sy in (-1, 1):
        o = sphere(f"FISHPEN_pec{sy}", 0.016, (0.025, sy * 0.03, -0.012), fin, C, scale=(1.3, 0.2, 0.7), segs=12, rings=8)
        o.rotation_euler = (math.radians(sy * 25), math.radians(30), 0)
        objs.append(o)
    # big cartoon eyes
    for sy in (-1, 1):
        objs.append(sphere(f"FISHPEN_eye{sy}", 0.014, (0.045, sy * 0.022, 0.012), paint("EXT_eye_white", (0.97, 0.97, 0.97), 0.1, 1.0), C, segs=16, rings=10))
        objs.append(sphere(f"FISHPEN_pupil{sy}", 0.0075, (0.052, sy * 0.032, 0.013), paint("EXT_eye_black", (0.01, 0.01, 0.01), 0.05, 1.0), C, segs=12, rings=8))
    # mouth ring + chrome pen tip
    bpy.ops.mesh.primitive_torus_add(major_radius=0.009, minor_radius=0.004, location=(0.077, 0, -0.004), rotation=(0, math.pi / 2, 0))
    t = bpy.context.object
    t.name = "FISHPEN_lips"
    t.data.materials.append(paint("EXT_fishpen_lips", (0.95, 0.25, 0.35), 0.2, 0.8))
    _link(t, C)
    objs.append(t)
    cone = cyl("FISHPEN_tip", 0.007, 0.03, (0.09, 0, -0.004), M_["chrome"], C, segs=20, rot=(0, math.pi / 2, 0), r2=0.0015)
    objs.append(cone)
    objs.append(sphere("FISHPEN_ball", 0.0016, (0.105, 0, -0.004), M_["rubber"], C, segs=8, rings=6))
    # pocket clip on the back
    objs.append(tube("FISHPEN_clip", [(-0.04, 0.0, 0.045), (0.02, 0.0, 0.046), (0.025, 0.0, 0.04)], 0.0025, C, M_["chrome"], res=1))
    return _root("FISH_PEN", objs, C)


def make_brass_doorknob():
    """Polished brass doorknob with rose plate and square spindle. Root at the back of the rose; knob points -Y."""
    _mats()
    C = _props_coll()
    br = mat_simple("EXT_brass_polished", (0.95, 0.68, 0.28), 0.12, 1.0, **{"Coat Weight": 0.3})
    objs = []
    prof = [(0.0, 0.006), (0.016, 0.006), (0.011, 0.014), (0.009, 0.04), (0.012, 0.048), (0.026, 0.058), (0.03, 0.07), (0.027, 0.085), (0.016, 0.093), (0.0, 0.095)]
    k = lathe("DOORKNOB_knob", prof, C, [br], segs=48)
    k.rotation_euler = (math.radians(90), 0, 0)
    objs.append(k)
    objs.append(cyl("DOORKNOB_rose", 0.036, 0.007, (0, -0.0035, 0), br, C, segs=48, rot=(math.pi / 2, 0, 0), bevel=0.002))
    objs.append(cyl("DOORKNOB_rose_step", 0.024, 0.004, (0, -0.008, 0), br, C, segs=48, rot=(math.pi / 2, 0, 0), bevel=0.0015))
    objs.append(lbox("DOORKNOB_spindle", (0.008, 0.06, 0.008), (0, 0.03, 0), M_["chrome"], C, bevel=0.001))
    for i, a in enumerate((0, math.pi)):
        objs.append(cyl(f"DOORKNOB_screw{i}", 0.003, 0.003, (math.cos(a) * 0.021, -0.0045, math.sin(a) * 0.021 + 0.0), M_["chrome"], C, segs=10, rot=(math.pi / 2, 0, 0)))
    return _root("BRASS_DOORKNOB", objs, C)


def make_house_key():
    """Brass house key (~7 cm) on a small steel ring. Root at the key's centre; blade points +X, flat face toward -Y."""
    _mats()
    C = _props_coll()
    br = mat_simple("EXT_key_brass", (0.95, 0.7, 0.3), 0.15, 1.0)
    objs = []
    mb = MB()
    mb.cyl(0.016, 0.016, 0.003, loc=(-0.025, 0, 0), rot=(math.pi / 2, 0, 0), segs=32)
    k = mb.obj("KEY_bow", C, [br], smooth=True)
    _bevel(k, 0.0012, 2, 30)
    objs.append(k)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.0055, minor_radius=0.0012, location=(-0.032, -0.0018, 0), rotation=(math.pi / 2, 0, 0))
    hole = bpy.context.object
    hole.name = "KEY_hole_rim"
    hole.data.materials.append(M_["chrome"])
    _link(hole, C)
    objs.append(hole)
    objs.append(lbox("KEY_shoulder", (0.008, 0.003, 0.012), (-0.008, 0, 0), br, C, bevel=0.001))
    objs.append(lbox("KEY_blade", (0.045, 0.0025, 0.009), (0.018, 0, 0.0005), br, C, bevel=0.0008))
    for i, (x, h) in enumerate([(0.008, 0.004), (0.015, 0.006), (0.022, 0.003), (0.029, 0.005), (0.035, 0.0035)]):
        objs.append(lbox(f"KEY_tooth{i}", (0.005, 0.0025, h), (x, 0, -0.0045 - h / 2 + 0.001), br, C, rot=(0, math.radians(45 if i % 2 else 0), 0), bevel=0.0005))
    objs.append(lbox("KEY_groove", (0.04, 0.0006, 0.0015), (0.02, -0.0014, 0.001), mat_simple("EXT_key_dark", (0.35, 0.22, 0.08), 0.3, 1.0), C, bevel=0))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.012, minor_radius=0.0011, location=(-0.042, 0, 0), rotation=(0, 0, 0))
    ring = bpy.context.object
    ring.name = "KEY_ring"
    ring.data.materials.append(M_["chrome"])
    _link(ring, C)
    objs.append(ring)
    return _root("HOUSE_KEY", objs, C)


def _paper_image(name, w, h, draw):
    import numpy as np
    im = bpy.data.images.get(name)
    if im:
        return im
    a = np.ones((h, w, 4), dtype=np.float32)
    a[..., :3] = (0.96, 0.94, 0.88)
    draw(a, np)
    im = bpy.data.images.new(name, w, h, alpha=False)
    im.pixels.foreach_set(a.ravel())
    im.pack()
    return im


def _disc(a, np, cx, cy, r, col):
    H, W = a.shape[:2]
    yy, xx = np.ogrid[:H, :W]
    a[(xx - cx) ** 2 + (yy - cy) ** 2 <= r * r, :3] = col


def _rect(a, x0, y0, x1, y1, col):
    a[int(y0):int(y1), int(x0):int(x1), :3] = col


def make_film_contract():
    """A single sheet of paper (21 x 29.7 cm) with a hand-drawn film-strip doodle, a gold star seal and a signature
    squiggle line (no words). Root at the sheet centre; sheet lies in the XZ plane facing -Y (portrait)."""
    _mats()
    C = _props_coll()
    W, H = 420, 594

    def draw(a, np):
        ink = (0.08, 0.08, 0.1)
        # film strip band across the upper half (image row 0 = bottom)
        y0, y1 = 300, 470
        _rect(a, 40, y0, 380, y1, ink)
        for i in range(11):
            x = 52 + i * 30
            _rect(a, x, y0 + 10, x + 14, y0 + 26, (0.96, 0.94, 0.88))
            _rect(a, x, y1 - 26, x + 14, y1 - 10, (0.96, 0.94, 0.88))
        cols = [(0.95, 0.75, 0.2), (0.4, 0.7, 0.95), (0.95, 0.45, 0.5)]
        for i in range(3):
            fx = 58 + i * 108
            _rect(a, fx, y0 + 36, fx + 92, y1 - 36, cols[i])
        # simple pictures inside frames: sun, mountain, heart (shapes, not letters)
        _disc(a, np, 104, 385, 22, (1.0, 0.9, 0.4))
        yy, xx = np.ogrid[:H, :W]
        m = (yy > 345) & (yy < 345 + (60 - np.abs(xx - 212)))
        a[m & (xx > 170) & (xx < 254), :3] = (0.2, 0.45, 0.3)
        _disc(a, np, 308, 395, 16, (0.85, 0.1, 0.15)); _disc(a, np, 334, 395, 16, (0.85, 0.1, 0.15))
        m = (yy < 395) & (yy > 395 - (40 - np.abs(xx - 321) * 1.1)) & (xx > 290) & (xx < 352)
        a[m, :3] = (0.85, 0.1, 0.15)
        # gold star seal bottom right
        cx, cy, R = 320, 120, 48
        ang = np.arctan2(yy - cy, xx - cx)
        rr = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
        star = rr < R * (0.62 + 0.38 * np.cos(5 * (ang + np.pi / 2)) ** 8)
        a[star, :3] = (0.92, 0.68, 0.12)
        _disc(a, np, cx, cy, 18, (0.82, 0.12, 0.12))
        # signature line + squiggle
        _rect(a, 40, 80, 220, 84, ink)
        xs = np.arange(50, 210)
        ys = (110 + 14 * np.sin(xs / 9.0) * np.cos(xs / 23.0)).astype(int)
        for d in range(-2, 3):
            a[ys + d, xs, :3] = (0.1, 0.2, 0.6)
        # decorative border
        _rect(a, 20, 20, 400, 24, ink); _rect(a, 20, H - 24, 400, H - 20, ink)
        _rect(a, 20, 20, 24, H - 20, ink); _rect(a, W - 24, 20, W - 20, H - 20, ink)

    img = _paper_image("EXT_contract_img", W, H, draw)
    m, nt = _nodes("EXT_contract_paper")
    if nt:
        b = _bsdf(nt, rough=0.75)
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = img
        nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Subsurface Weight"].default_value = 0.08
    me = bpy.data.meshes.new("FILM_CONTRACT")
    bm = bmesh.new()
    nx, nz = 12, 16
    vs = {}
    for i in range(nx + 1):
        for j in range(nz + 1):
            x = -0.105 + 0.21 * i / nx
            z = -0.1485 + 0.297 * j / nz
            y = 0.012 * ((x / 0.105) ** 2) * 0.5 + 0.006 * math.sin(j / nz * math.pi)
            vs[i, j] = bm.verts.new((x, y, z))
    uv = bm.loops.layers.uv.new()
    for i in range(nx):
        for j in range(nz):
            f = bm.faces.new((vs[i, j], vs[i + 1, j], vs[i + 1, j + 1], vs[i, j + 1]))
            for l, (a_, b_) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                l[uv].uv = (a_ / nx, b_ / nz)
    bm.to_mesh(me)
    bm.free()
    _smooth(me)
    ob = _obj("FILM_CONTRACT_sheet", me, C)
    ob.data.materials.append(m)
    s = ob.modifiers.new("t", "SOLIDIFY")
    s.thickness = 0.0006
    return _root("FILM_CONTRACT", [ob], C)


def make_rent_envelope(number="1"):
    """Kraft rent envelope (23 x 11 cm) with a big red hand-written-style number on the front (the only writing).
    Root at the envelope centre; front faces -Y, long side along X."""
    _mats()
    C = _props_coll()
    kraft = mat_noise_color("EXT_env_kraft", (0.5, 0.33, 0.16), (0.58, 0.4, 0.21), 30.0, 0.8, bump=0.1)
    objs = []
    objs.append(lbox("ENVELOPE_body", (0.23, 0.004, 0.11), (0, 0, 0), kraft, C, bevel=0.0015))
    # flap on the back (+Y) and the fold seams as thin raised strips on the back
    me = bpy.data.meshes.new("ENVELOPE_flap")
    me.from_pydata([(-0.115, 0.0025, 0.055), (0.115, 0.0025, 0.055), (0.0, 0.0025, -0.01)], [], [(0, 1, 2)])
    fl = _obj("ENVELOPE_flap", me, C)
    fl.data.materials.append(mat_noise_color("EXT_env_flap", (0.45, 0.29, 0.14), (0.52, 0.35, 0.18), 30.0, 0.8))
    fl.modifiers.new("s", "SOLIDIFY").thickness = 0.001
    objs.append(fl)
    # red ink number on the front
    red = paint("EXT_env_ink_red", (0.8, 0.03, 0.03), 0.5, 0.0)
    if str(number) == "1":  # hand-lettered "1": stem + flag + foot (Bfont's 1 reads as a bar)
        objs.append(lbox("ENVELOPE_one_stem", (0.011, 0.0008, 0.07), (0.004, -0.0025, -0.002), red, C, rot=(0, math.radians(-4), 0), bevel=0.0))
        objs.append(lbox("ENVELOPE_one_flag", (0.024, 0.0008, 0.009), (-0.008, -0.0028, 0.024), red, C, rot=(0, math.radians(-38), 0), bevel=0.0))
        objs.append(lbox("ENVELOPE_one_foot", (0.032, 0.0008, 0.009), (0.002, -0.0031, -0.036), red, C, bevel=0.0))
    else:
        t = text_obj("ENVELOPE_number", str(number), C, red, size=0.085, extrude=0.0004, loc=(0.0, -0.0025, 0.0), bevel=0.0)
        t.data.offset = 0.003
        objs.append(t)
    # postage-stamp-like coloured square (no text) in the corner
    objs.append(lbox("ENVELOPE_stamp", (0.025, 0.0006, 0.03), (0.09, -0.0024, 0.032), paint("EXT_env_stamp", (0.2, 0.5, 0.8), 0.5, 0.0), C, bevel=0.0))
    return _root("RENT_ENVELOPE_" + str(number), objs, C)
