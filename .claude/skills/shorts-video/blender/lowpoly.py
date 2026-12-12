"""Low-poly 'cheap retro game' kit (PS1 look) for Shorts, on top of toolkit.py.   import lowpoly as LP
First made for out/mervin-the-yodeling-neighbor. Reusable: any low-poly Short starts here (only the story changes).

Look recipe (keep): render 360x640 (LORES) with no pixel filter, then assemble with LOWRES=1 (5-bit colour + nearest x3 upscale
-> crunchy pixels and banding). Few-hundred-triangle models, flat shading, tiny pixel textures with Closest filtering,
distance fog to a flat horizon colour, a soft emission floor so nothing goes pitch black, warm practical lights at night.

Sections: RENDER (reset, sky, fog, moon), MATERIALS (lin, mat, pix textures), MESH (low-poly primitives, text numbers),
CHARACTER (LPChar segmented rig: pose/face/key), CREATURES (duck, duck tower, goose), SET (ground, pines, gable house,
window, door, lamp post, mailbox, thermometer, clock), ANIM (step keys, fcurves, finish).
Conventions: Z up, metres, characters face -Y (their left = +X). Keys in 12 fps units (T.anim_setup).
"""
import bpy, bmesh, math, random
from mathutils import Vector, Euler, Matrix, noise
import toolkit as T

rad = math.radians
LORES = (540, 960)                                  # x2 nearest upscale -> 1080x1920
FOG = [(0.11, 0.13, 0.24), 30.0, 140.0, 0.85]      # colour (linear), start m, full m, max mix
FLOOR = [0.16]                                      # emission floor: share of a material's own colour it always shows
STEP = set()                                        # object names whose keys are stepped (faces)
LINEAR = set()                                      # object names keyed at constant speed (snow, smoke)
_M = {}

# ==================================================================================== RENDER
def reset(spp=16, pct=100):
    s = T.reset(samples=spp, w=LORES[0], h=LORES[1], exposure=0.0)
    s.render.resolution_percentage = pct
    s.cycles.filter_width = 0.01                    # no anti-aliasing: hard jaggy edges
    s.cycles.max_bounces = 3; s.cycles.diffuse_bounces = 2; s.cycles.glossy_bounces = 1
    s.render.image_settings.quality = 96
    try: s.view_settings.look = 'None'
    except Exception: pass
    _M.clear(); STEP.clear(); LINEAR.clear()
    return s

def sky(stops=None, ambient=(0.06, 0.07, 0.14), amb_strength=1.0, stars=True):
    """Retro sky dome: smooth gradient through display-colour stops [(height 0..1, '#hex')], horizon = first stop (match FOG),
    pixel stars; lights the set with a flat ambient colour (camera sees the gradient, light sees `ambient`)."""
    stops = stops or [(0.0, '#3b3f6e'), (0.12, '#2c2c5c'), (0.3, '#1a1a44'), (0.6, '#0b0c26')]
    w = bpy.data.worlds.new('World'); bpy.context.scene.world = w; nt = w.node_tree; N, L = nt.nodes, nt.links; N.clear()
    out = N.new('ShaderNodeOutputWorld'); tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ')
    L.new(tc.outputs['Generated'], sep.inputs[0])
    ramp = N.new('ShaderNodeValToRGB'); cr = ramp.color_ramp; cr.interpolation = 'EASE'
    cr.elements[0].position = stops[0][0]; cr.elements[0].color = (*lin(stops[0][1]), 1)
    cr.elements[1].position = stops[-1][0]; cr.elements[1].color = (*lin(stops[-1][1]), 1)
    for pos, c in stops[1:-1]:
        e = cr.elements.new(pos); e.color = (*lin(c), 1)
    L.new(sep.outputs['Z'], ramp.inputs[0])
    col = ramp.outputs[0]
    if stars:
        vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 140
        L.new(tc.outputs['Generated'], vo.inputs['Vector'])
        lt = N.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.05
        L.new(vo.outputs['Distance'], lt.inputs[0])
        up = N.new('ShaderNodeMath'); up.operation = 'GREATER_THAN'; up.inputs[1].default_value = 0.15
        L.new(sep.outputs['Z'], up.inputs[0])
        m2 = N.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; L.new(lt.outputs[0], m2.inputs[0]); L.new(up.outputs[0], m2.inputs[1])
        mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; L.new(m2.outputs[0], mix.inputs['Factor'])
        L.new(col, mix.inputs['A']); mix.inputs['B'].default_value = (1.0, 0.95, 0.8, 1); col = mix.outputs['Result']
    bg_cam = N.new('ShaderNodeBackground'); L.new(col, bg_cam.inputs['Color'])
    bg_amb = N.new('ShaderNodeBackground'); bg_amb.inputs['Color'].default_value = (*ambient, 1); bg_amb.inputs['Strength'].default_value = amb_strength
    lp = N.new('ShaderNodeLightPath'); ms = N.new('ShaderNodeMixShader')
    L.new(lp.outputs['Is Camera Ray'], ms.inputs['Fac']); L.new(bg_amb.outputs[0], ms.inputs[1]); L.new(bg_cam.outputs[0], ms.inputs[2])
    L.new(ms.outputs[0], out.inputs['Surface'])
    return w

def clouds(n=9, seed=4, centre=(0, 0), r=(220, 380), z=(130, 190), rgb='#5a5a8e', rim='#b9b6e8'):
    """Low-poly cloud banks in the sky (fog-free so they read against it); lit edge from the moon via a brighter top."""
    rr = random.Random(seed); C = mat('Cloud', rgb, floor=0.55, fog=False); Rm = mat('CloudRim', rim, floor=0.7, fog=False)
    out = []
    for i in range(n):
        a = rr.uniform(0, 2 * math.pi); d = rr.uniform(*r); cx, cy = centre[0] + math.cos(a) * d, centre[1] + math.sin(a) * d
        cz = rr.uniform(*z); root = empty(f'cloud{i}', (cx, cy, cz), None, (0, 0, a))
        for k in range(rr.randint(4, 7)):
            sx = rr.uniform(10, 22); ball(f'cloud{i}_{k}', 1.0, (rr.uniform(-22, 22), rr.uniform(-6, 6), rr.uniform(-2, 3)), C, root,
                                          (sx * 2.6, sx * 1.1, sx * 0.28), ico=True)
            ball(f'cloud{i}_r{k}', 1.0, (rr.uniform(-18, 18), rr.uniform(-4, 4), rr.uniform(3, 6)), Rm, root, (sx * 0.6, sx * 0.4, sx * 0.25), ico=True)
        out.append(root)
    return out

def snowfall(name, centre, size=(14, 14, 10), n=500, frames=60, fall=None, seed=11, flake=(0.02, 0.04), avoid=(), avoid_r=2.2):
    """Falling low-poly flakes filling a box around centre for the whole shot (constant speed, slight drift)."""
    rr = random.Random(seed); m = glow_mat('Flake', '#eef2ff', 1.6, fog=True)
    fall = fall if fall is not None else frames * 0.12          # ~1.4 m/s at 12 fps keys
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=0, radius=1.0)
    proto = _obj(f'{name}_proto', bm, m); proto.hide_render = True
    out = []
    for i in range(n):
        o = proto.copy(); o.name = f'{name}{i}'; link_obj(o); o.hide_render = False; s = rr.uniform(*flake); o.scale = (s, s, s)
        x = centre[0] + rr.uniform(-size[0], size[0]) / 2; y = centre[1] + rr.uniform(-size[1], size[1]) / 2
        z = centre[2] + rr.uniform(-size[2] / 2, size[2] / 2 + fall)
        dx, dy = rr.uniform(-0.6, 0.6), rr.uniform(-0.3, 0.3)
        if any((Vector((x, y, z - fall * k)) - Vector(a)).length < avoid_r for a in avoid for k in (0, 0.25, 0.5, 0.75, 1)):
            bpy.data.objects.remove(o); continue
        o.location = (x, y, z); o.keyframe_insert('location', frame=1)
        o.location = (x + dx, y + dy, z - fall); o.keyframe_insert('location', frame=frames)
        LINEAR.add(o.name); out.append(o)
    return out

def link_obj(o): T.link(o); return o

def smoke(name, base, frames=60, n=12, rise=5.0, seed=5, rgb='#9a9cbc'):
    """Chimney smoke: low-poly puffs rising and growing, staggered so the column is always full."""
    rr = random.Random(seed); m = mat('Smoke', rgb, floor=0.45)
    out = []
    for i in range(n):
        o = ball(f'{name}{i}', 0.3, base, m, ico=True)
        ph = i / n; x0 = Vector(base)
        for f, u in ((1, ph), (frames, ph + frames / 48)):
            uu = u % 1.0 if f == 1 else u
            o.location = x0 + Vector((uu * 1.6 + rr.uniform(-0.15, 0.15), uu * 0.5, uu * rise)); sc = 0.35 + uu * 1.1
            o.scale = (sc, sc * 0.9, sc * 0.75); o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
        LINEAR.add(o.name); out.append(o)
    return out

def icicles(name, a, b, n=10, seed=6, parent=None, length=(0.15, 0.5)):
    """Row of icicles hanging from the edge a->b (world or parent space)."""
    rr = random.Random(seed); m = mat('Ice', '#cfe6ff', floor=0.5, spec=0.5, rough=0.2)
    a, b = Vector(a), Vector(b)
    for i in range(n):
        p = a.lerp(b, (i + rr.uniform(0.2, 0.8)) / n); L = rr.uniform(*length)
        cyl(f'{name}{i}', 0.045, 0.0, L, p - Vector((0, 0, L / 2)), m, seg=4, parent=parent, rot=(math.pi, 0, 0))

def moonlight(elev=35, azim=150, energy=0.9, color=(0.55, 0.65, 1.0)):
    return T.sun(elev=elev, azim=azim, energy=energy, color=color, angle=3)

def moon(cam_loc, direction, dist=400, r=38, rgb=(1.0, 0.95, 0.75), strength=3.0):
    """Big flat 10-gon moon disc facing the camera, far behind the subject (no light: camera-only)."""
    d = Vector(direction).normalized(); loc = Vector(cam_loc) + d * dist
    o = cyl('Moon', r, r, 0.1, loc, glow_mat('MoonGlow', rgb, strength), seg=10)
    o.rotation_euler = (-d).to_track_quat('Z', 'Y').to_euler()
    T.camera_only(o)
    halo = cyl('MoonHalo', r * 1.5, r * 1.5, 0.1, loc + d * 2, glow_mat('MoonHalo', (0.35, 0.4, 0.7), 0.9), seg=10)
    halo.rotation_euler = o.rotation_euler; T.camera_only(halo)
    return o

def point(name, loc, energy=60, rgb=(1.0, 0.75, 0.4), r=0.2):
    d = bpy.data.lights.new(name, 'POINT'); d.energy = energy; d.color = rgb; d.shadow_soft_size = r
    o = bpy.data.objects.new(name, d); T.link(o); o.location = loc; return o

def area(name, loc, look, energy=300, rgb=(1.0, 0.85, 0.7), size=4):
    d = bpy.data.lights.new(name, 'AREA'); d.energy = energy; d.color = rgb; d.size = size
    o = bpy.data.objects.new(name, d); T.link(o); o.location = loc; T.aim(o, look); return o

# ==================================================================================== MATERIALS
def lin(c):
    """Display sRGB (0-1 or '#rrggbb') -> linear, for node colours."""
    if isinstance(c, str): c = tuple(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

def _fog(N, L, shader, out):
    if FOG[3] <= 0: L.new(shader.outputs[0], out.inputs['Surface']); return
    cam = N.new('ShaderNodeCameraData'); mr = N.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = FOG[1]; mr.inputs['From Max'].default_value = FOG[2]; mr.inputs['To Max'].default_value = FOG[3]
    L.new(cam.outputs['View Distance'], mr.inputs['Value'])
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*FOG[0], 1)
    ms = N.new('ShaderNodeMixShader'); L.new(mr.outputs['Result'], ms.inputs['Fac'])
    L.new(shader.outputs[0], ms.inputs[1]); L.new(em.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], out.inputs['Surface'])

def mat(name, rgb, tex=None, tscale=1.0, rough=0.85, metal=0.0, floor=None, spec=0.15, fog=True):
    """Flat low-poly material. rgb is display sRGB; tex = image from pix_* (multiplied by rgb), box-projected in object
    space at tscale repeats per metre, Closest filtering (crunchy pixels)."""
    key = ('m', name)
    if key in _M: return _M[key]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    p = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); out = next(n for n in N if n.type == 'OUTPUT_MATERIAL')
    base = lin(rgb); p.inputs['Base Color'].default_value = (*base, 1); p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    for k in ('Specular IOR Level', 'Specular'):
        if k in p.inputs: p.inputs[k].default_value = spec; break
    col = None
    if tex is not None:
        tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (tscale,) * 3
        L.new(tc.outputs['Object'], mp.inputs['Vector'])
        im = N.new('ShaderNodeTexImage'); im.image = tex; im.interpolation = 'Closest'; im.projection = 'BOX'; im.projection_blend = 0.0
        L.new(mp.outputs['Vector'], im.inputs['Vector'])
        mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
        mul.inputs['A'].default_value = (*base, 1); L.new(im.outputs['Color'], mul.inputs['B'])
        col = mul.outputs['Result']; L.new(col, p.inputs['Base Color'])
    fl = FLOOR[0] if floor is None else floor
    if fl > 0:
        if col is not None: L.new(col, p.inputs['Emission Color'])
        else: p.inputs['Emission Color'].default_value = (*base, 1)
        p.inputs['Emission Strength'].default_value = fl
    if fog: _fog(N, L, p, out)
    else: L.new(p.outputs[0], out.inputs['Surface'])
    _M[key] = m; return m

def glow_mat(name, rgb, strength=3.0, fog=False):
    key = ('g', name)
    if key in _M: return _M[key]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial'); e = N.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = (*lin(rgb), 1); e.inputs['Strength'].default_value = strength
    if fog: _fog(N, L, e, out)
    else: L.new(e.outputs[0], out.inputs['Surface'])
    _M[key] = m; return m

def flat_black(name='FaceInk', rgb=(0.04, 0.03, 0.03)):
    return mat(name, rgb, floor=0.0, rough=1.0, spec=0.0)

# ---- tiny pixel textures (display-space values, multiplied by the material colour)
def _img(name, w, h, fn):
    key = ('i', name)
    if key in _M: return _M[key]
    img = bpy.data.images.new(name, w, h); px = []
    for y in range(h):
        for x in range(w):
            v = fn(x, y); v = (v, v, v) if isinstance(v, (int, float)) else v
            px += [min(1, max(0, c)) for c in v] + [1.0]
    img.pixels = px; img.update(); _M[key] = img; return img

def pix_noise(name='pn', n=16, lo=0.78, hi=1.0, seed=1):
    r = random.Random(seed); return _img(name, n, n, lambda x, y: lo + (hi - lo) * r.random())

def pix_planks(name='pp', n=16, rows=4, seed=2):
    r = random.Random(seed); shade = [0.75 + 0.25 * r.random() for _ in range(rows)]
    return _img(name, n, n, lambda x, y: 0.45 if y % (n // rows) == 0 else shade[y // (n // rows)] * (0.92 + 0.08 * r.random()))

def pix_bricks(name='pb', n=16, seed=3):
    r = random.Random(seed)
    def f(x, y):
        row = y // 4; off = 4 if row % 2 else 0
        if y % 4 == 0 or (x + off) % 8 == 0: return 0.55
        return 0.8 + 0.2 * r.random()
    return _img(name, n, n, f)

def pix_shingles(name='ps', n=16, seed=4):
    r = random.Random(seed)
    def f(x, y):
        row = y // 4; off = 2 if row % 2 else 0
        if y % 4 == 3 or (x + off) % 4 == 0: return 0.5
        return 0.78 + 0.22 * r.random()
    return _img(name, n, n, f)

def pix_stripes(name, c1, c2, n=8, axis=0, width=2):
    a, b = lin(c1), lin(c2)    # coloured texture: use with mat(rgb=(1,1,1))
    a = tuple(x ** (1 / 2.2) for x in a); b = tuple(x ** (1 / 2.2) for x in b)
    return _img(name, n, n, lambda x, y: a if ((x if axis == 0 else y) // width) % 2 == 0 else b)

def pix_knit(name='knit', base='#c8202a', motif='#f4f0e6', n=16):
    """Red sweater knit: V stitches + a white snowflake band."""
    B = lin(base); M = lin(motif); B = tuple(x ** (1 / 2.2) for x in B); M = tuple(x ** (1 / 2.2) for x in M)
    flake = {(7, 3), (7, 4), (7, 5), (7, 6), (7, 7), (7, 8), (7, 9), (7, 10), (7, 11), (3, 7), (4, 7), (5, 7), (6, 7), (8, 7), (9, 7), (10, 7), (11, 7),
             (5, 5), (9, 9), (5, 9), (9, 5), (4, 4), (10, 10), (4, 10), (10, 4)}
    def f(x, y):
        if (x, y) in flake: return M
        k = 0.85 if (x + (y % 2)) % 2 else 1.0
        if y in (0, 15): return M
        return tuple(c * k for c in B)
    return _img(name, n, n, f)

def pix_snow(name='psnow', n=16, seed=5):
    r = random.Random(seed); return _img(name, n, n, lambda x, y: (0.86 + 0.14 * r.random(), 0.9 + 0.1 * r.random(), 1.0))

# ==================================================================================== MESH
def _obj(name, bm, m=None, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = T.mesh_obj(name, bm, m, smooth=False); o.location = loc; o.rotation_euler = rot
    if parent: o.parent = parent
    return o

def box(name, size, loc=(0, 0, 0), m=None, parent=None, rot=(0, 0, 0), origin=(0, 0, 0)):
    """origin (-1..1 per axis) moves the pivot to a side, e.g. (0,0,-1) = bottom centre."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector([-o * s / 2 for o, s in zip(origin, size)]), verts=bm.verts)
    return _obj(name, bm, m, parent, loc, rot)

def cyl(name, r1, r2, depth, loc=(0, 0, 0), m=None, seg=6, parent=None, rot=(0, 0, 0), base=False):
    """Low-poly cylinder/cone along Z; base=True puts the pivot at the bottom (z 0 .. depth)."""
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=depth)
    if base: bmesh.ops.translate(bm, vec=Vector((0, 0, depth / 2)), verts=bm.verts)
    return _obj(name, bm, m, parent, loc, rot)

def limb(name, r1, r2, length, m, parent, seg=6):
    """Limb segment hanging down from its pivot: z 0 .. -length."""
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r2, radius2=r1, depth=length)
    bmesh.ops.translate(bm, vec=Vector((0, 0, -length / 2)), verts=bm.verts)
    return _obj(name, bm, m, parent)

def ball(name, r, loc=(0, 0, 0), m=None, parent=None, scale=(1, 1, 1), seg=8, ring=5, ico=False, rot=(0, 0, 0)):
    bm = bmesh.new()
    if ico: bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r)
    else: bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=r)
    bmesh.ops.scale(bm, vec=Vector(scale), verts=bm.verts)
    return _obj(name, bm, m, parent, loc, rot)

def poly(name, pts, faces, m=None, parent=None, loc=(0, 0, 0), solid=0.0):
    bm = bmesh.new(); vv = [bm.verts.new(p) for p in pts]
    for f in faces: bm.faces.new([vv[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = _obj(name, bm, m, parent, loc)
    if solid: s = o.modifiers.new('t', 'SOLIDIFY'); s.thickness = solid; s.offset = 0
    return o

def prism(name, w, d, h, loc=(0, 0, 0), m=None, parent=None, rot=(0, 0, 0), ridge='y', over=0.0, thick=0.16):
    """Gable roof: two sloped slabs (open ends, so the gable walls show), base w (x) by d (y) at z 0, ridge at z h along
    `ridge`; `over` = eave overhang; `thick` = slab thickness."""
    W, D = w / 2 + over, d / 2 + over
    if ridge == 'y':
        hh = h * W / (w / 2)                       # keep the slope when the eave overhangs
        pts = [(-W, -D, h - hh), (W, -D, h - hh), (W, D, h - hh), (-W, D, h - hh), (0, -D, h), (0, D, h)]
        faces = [(0, 4, 5, 3), (1, 2, 5, 4)]
    else:
        hh = h * D / (d / 2)
        pts = [(-W, -D, h - hh), (W, -D, h - hh), (W, D, h - hh), (-W, D, h - hh), (-W, 0, h), (W, 0, h)]
        faces = [(0, 1, 5, 4), (3, 4, 5, 2)]
    o = poly(name, pts, faces, m, parent, loc)
    sm = o.modifiers.new('slab', 'SOLIDIFY'); sm.thickness = thick; sm.offset = 1.0
    o.rotation_euler = rot
    return o

def _rot(o, rot): o.rotation_euler = rot; return o

def number(name, text, size, loc=(0, 0, 0), m=None, parent=None, rot=(rad(90), 0, 0), align='CENTER', extrude=0.0):
    """A number written on a prop (the only writing allowed). Default faces -Y, reads left-to-right from the front."""
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = text; cu.size = size; cu.align_x = align; cu.align_y = 'CENTER'
    cu.resolution_u = 2; cu.extrude = extrude; cu.fill_mode = 'BOTH'
    o = bpy.data.objects.new(name, cu); T.link(o); o.location = loc; o.rotation_euler = rot
    if parent: o.parent = parent
    cu.materials.append(m or flat_black('NumInk'))
    return o

def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); T.link(o); o.empty_display_size = 0.1; o.location = loc; o.rotation_euler = rot
    if parent: o.parent = parent
    return o

def copy(o, name, loc, rot=None, scale=None, parent=None):
    """Linked duplicate (shares the mesh): cheap instancing for trees, fences, ducks."""
    c = o.copy(); c.name = name; T.link(c); c.location = loc
    if rot is not None: c.rotation_euler = rot
    if scale is not None: c.scale = scale if hasattr(scale, '__len__') else (scale,) * 3
    if parent: c.parent = parent
    for ch in o.children:
        cc = copy(ch, name + '_' + ch.name.split('_')[-1], ch.location, ch.rotation_euler, ch.scale, c)
    return c

def join(name, objs):
    """Join static parts into one mesh (fewer objects = faster scene build)."""
    objs = [o for o in objs if o.type == 'MESH']
    with bpy.context.temp_override(active_object=objs[0], selected_editable_objects=objs, selected_objects=objs):
        bpy.ops.object.join()
    objs[0].name = name; return objs[0]

def loft(name, rings, m=None, parent=None, loc=(0, 0, 0), seg=8, cap=(True, True), rot=(0, 0, 0)):
    """Shaped low-poly solid from rings along Z: rings = [(z, rx, ry, cx, cy)] (cx/cy optional). Flat-shaded facets."""
    bm = bmesh.new(); loops = []
    for r_ in rings:
        z, rx, ry = r_[:3]; cx = r_[3] if len(r_) > 3 else 0.0; cy = r_[4] if len(r_) > 4 else 0.0
        loops.append([bm.verts.new((cx + rx * math.cos(2 * math.pi * k / seg + math.pi / seg), cy + ry * math.sin(2 * math.pi * k / seg + math.pi / seg), z))
                      for k in range(seg)])
    for a, b in zip(loops, loops[1:]):
        for k in range(seg): bm.faces.new([a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]])
    if cap[0]: bm.faces.new(list(reversed(loops[0])))
    if cap[1]: bm.faces.new(loops[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(name, bm, m, parent, loc, rot)

def limb_loft(name, length, prof, m, parent, seg=6):
    """Limb hanging down from its pivot (z 0 .. -length) with a radius profile [(t 0..1, r)] (puffs, cuffs, knobbly knees)."""
    return loft(name, [(-t * length, r, r) for t, r in prof], m, parent, seg=seg)

# ==================================================================================== CHARACTER
SKIN = ['#f2c29b', '#e0a57c', '#c98a5e', '#f6d2b0']

class LPChar:
    """Segmented low-poly figure (PS1 style): blocky ico head with painted face, tube limbs, mitten hands, block feet.
    Pivots are empties, so posing = rotations; key(f) keys everything. Faces -Y; root at the feet on the ground.
    look: skin, shirt, sleeve, forearm, pants, thigh, shin, shoe (display colours or materials), head_r, neck, torso,
    hip, width, belly (1 = straight, >1 round), arm (upper/fore lengths scale), face extras via callbacks."""
    def __init__(self, name, hip=0.8, torso=0.55, neck=0.08, head_r=0.21, width=0.32, belly=1.0, limb_r=0.055, mats=None, seg=6,
                 head_shape=None, torso_shape=None, googly=False, eye_v=10, eye_u=24, mouth_v=-24):
        """head_shape: loft rings (z, rx, ry, cx, cy) in head_r units, z 0 = bottom of the chin (head centre at z = head_r);
        torso_shape: loft rings in metres on the spine; googly: 3D eyeballs with pupils (comic) instead of painted dots."""
        self.googly, self.eye_v, self.eye_u, self.mouth_v = googly, eye_v, eye_u, mouth_v
        self.name = name; self.hip, self.torso, self.neck_l, self.head_r, self.width = hip, torso, neck, head_r, width
        M = {'skin': SKIN[0], 'shirt': '#dddddd', 'sleeve': None, 'fore': None, 'pants': '#555566', 'thigh': None, 'shin': None,
             'shoe': '#2b2420'}
        M.update(mats or {})
        def mm(k, fallback):
            v = M.get(k) or M[fallback]
            return v if isinstance(v, bpy.types.Material) else mat(f'{name}_{k}', v)
        self.m = {k: mm(k, f) for k, f in [('skin', 'skin'), ('shirt', 'shirt'), ('sleeve', 'shirt'), ('fore', 'skin'), ('pants', 'pants'),
                                           ('thigh', 'pants'), ('shin', 'pants'), ('shoe', 'shoe')]}
        self.ink = flat_black()
        self.root = empty(f'{name}_root')
        self.hips = empty(f'{name}_hips', (0, 0, hip), self.root)
        # pelvis block
        box(f'{name}_pelvis', (width * 0.95, width * 0.62 * max(1, belly * 0.8), 0.16), (0, 0, 0.02), self.m['thigh'], self.hips)
        self.spine = empty(f'{name}_spine', (0, 0, 0.06), self.hips)
        if torso_shape:
            loft(f'{name}_torso', torso_shape, self.m['shirt'], self.spine, seg=8)
        elif belly > 1.0:
            ball(f'{name}_torso', 0.5, (0, 0, torso * 0.48), self.m['shirt'], self.spine, (width * belly, width * belly * 0.85, torso * 1.08), seg=8, ring=6)
        else:
            t = cyl(f'{name}_torso', width * 0.42, width * 0.55, torso, (0, 0, torso / 2), self.m['shirt'], seg=seg, parent=self.spine)
            t.scale = (1, 0.68, 1)
        self.neck = empty(f'{name}_neck', (0, 0, torso * 0.96), self.spine)
        cyl(f'{name}_neckm', limb_r * 1.15, limb_r * 1.05, neck + 0.06, (0, 0, (neck + 0.06) / 2 - 0.03), self.m['skin'], seg=5, parent=self.neck)
        self.head = empty(f'{name}_head', (0, 0, neck), self.neck)
        if head_shape:
            self.headm = loft(f'{name}_headm', [(z * head_r, rx * head_r, ry * head_r, *(c * head_r for c in rest)) for z, rx, ry, *rest in head_shape],
                              self.m['skin'], self.head, (0, 0, -0.08 * head_r), seg=9)
            self.hc = Vector((0, 0, head_r * 0.92))
        else:
            self.headm = ball(f'{name}_headm', head_r, (0, 0, head_r * 0.92), self.m['skin'], self.head, (1.0, 0.95, 1.05), ico=True)
            self.hc = Vector((0, 0, head_r * 0.92))
        self.face_z = head_r * 0.98
        # arms
        sh = torso * 0.9; sw = width * (0.5 * max(1.0, belly * 0.9)) + limb_r
        ua, fa = (hip * 0.62 + torso * 0.25) * 0.5, (hip * 0.62 + torso * 0.25) * 0.47
        self.arm = {}
        for side, sx in (('L', 1), ('R', -1)):
            s = empty(f'{name}_sh{side}', (sx * sw, 0, sh), self.spine)
            limb(f'{name}_ua{side}', limb_r * 1.1, limb_r, ua, self.m['sleeve'], s)
            e = empty(f'{name}_el{side}', (0, 0, -ua), s)
            limb(f'{name}_fa{side}', limb_r, limb_r * 0.85, fa, self.m['fore'], e)
            h = empty(f'{name}_hand{side}', (0, 0, -fa), e)
            ball(f'{name}_mit{side}', limb_r * 1.55, (0, 0, -limb_r * 1.1), self.m['skin'], h, (0.9, 0.75, 1.15), seg=6, ring=4)
            self.arm[side] = (s, e, h)
        # legs (thigh + shin + foot = hip height)
        foot_h = 0.07; th = (hip - foot_h) * 0.5; sn = hip - foot_h - th
        self.leg = {}
        for side, sx in (('L', 1), ('R', -1)):
            p = empty(f'{name}_hp{side}', (sx * width * 0.25, 0, 0), self.hips)
            limb(f'{name}_th{side}', limb_r * 1.35, limb_r * 1.1, th, self.m['thigh'], p)
            k = empty(f'{name}_kn{side}', (0, 0, -th), p)
            limb(f'{name}_sn{side}', limb_r * 1.1, limb_r * 0.95, sn + 0.01, self.m['shin'], k)
            a = empty(f'{name}_an{side}', (0, 0, -sn), k)
            box(f'{name}_ft{side}', (limb_r * 2.6, limb_r * 4.6, foot_h), (0, -limb_r * 1.1, -foot_h / 2), self.m['shoe'], a)
            self.leg[side] = (p, k, a)
        self.mouths = {}; self.eyes = {}
        self._face()
        self.pose(); self.expr('neutral')

    # ---- face (painted-on: flat black shapes just off the head surface)
    def surf(self, u, v, out=0.004):
        """Point on the real head surface (ray cast onto the head mesh) and its normal, in head space.
        u = left/right angle (deg, + = character's left), v = up/down angle (deg)."""
        d = Vector((math.sin(rad(u)) * math.cos(rad(v)), -math.cos(rad(u)) * math.cos(rad(v)), math.sin(rad(v))))
        hm = self.headm; B = hm.matrix_basis; Bi = B.inverted(); R = B.to_3x3().inverted()
        o = Bi @ (self.hc + d * self.head_r * 3); dd = (R @ -d).normalized()
        me = hm.data
        if not hasattr(self, '_bvh'):
            from mathutils.bvhtree import BVHTree
            self._bvh = BVHTree.FromPolygons([v_.co.copy() for v_ in me.vertices], [tuple(p_.vertices) for p_ in me.polygons])
        hit, n, i, dist = self._bvh.ray_cast(o, dd)
        if hit is None:
            return self.hc + d * (self.head_r + out), d
        nw = (B.to_3x3() @ n).normalized()
        if nw.dot(d) < 0: nw = -nw
        return B @ hit + nw * out, nw

    def decal(self, name, u, v, w, h, m=None, seg=6, out=0.006, depth=0.01):
        p, d = self.surf(u, v, out)
        o = cyl(f'{self.name}_{name}', 0.5, 0.5, depth, p, m or self.ink, seg=seg, parent=self.head)
        o.scale = (w, h, 1); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); return o

    def _face(self):
        r = self.head_r; ev, eu, mv = self.eye_v, self.eye_u, self.mouth_v
        self.whites = {}; self.pupil_rest = {}
        for side, u in (('L', eu), ('R', -eu)):
            if self.googly:
                p, n = self.surf(u, ev, 0.0)
                w = ball(f'{self.name}_white{side}', r * 0.27, p + n * r * 0.12, mat('EyeWhite', '#f7f5ee', floor=0.55), self.head, seg=8, ring=6)
                w.rotation_euler = n.to_track_quat('Z', 'Y').to_euler(); w.scale = (1, 1.12, 0.8)
                pp = p + n * r * 0.36 + Vector((0, 0, -r * 0.02))
                e = ball(f'{self.name}_eye{side}', r * 0.12, pp, flat_black(), self.head, seg=6, ring=4)
                e.rotation_euler = w.rotation_euler; self.pupil_rest[side] = pp.copy()
                self.whites[side] = w; self.eyes[side] = e
            else:
                self.whites[side] = self.decal(f'white{side}', u, ev, r * 0.36, r * 0.42, m=mat('EyeWhite', '#f7f5ee', floor=0.55), seg=7, out=0.004)
                self.eyes[side] = self.decal(f'eye{side}', u - 2, ev - 2, r * 0.16, r * 0.2, out=0.012)
            STEP.add(self.eyes[side].name); STEP.add(self.whites[side].name)
        self.mouths['line'] = self.decal('m_line', 0, mv + 2, r * 0.34, r * 0.06, seg=4)
        self.mouths['smile'] = self._smile()
        self.mouths['open'] = self.decal('m_open', 0, mv - 2, r * 0.26, r * 0.28, m=mat('MouthDark', '#3a0d10', floor=0.2), seg=6)
        self.mouths['yell'] = self.decal('m_yell', 0, mv - 4, r * 0.5, r * 0.55, m=mat('MouthDark', '#3a0d10', floor=0.2), seg=7)
        tp, tn = self.surf(0, mv + 3, 0.012)
        self.teeth = box(f'{self.name}_teeth', (r * 0.3, 0.008, r * 0.09), tp, mat('Teeth', '#f6f3e8', floor=0.5), self.head)
        self.teeth.rotation_euler = tn.to_track_quat('-Y', 'Z').to_euler(); STEP.add(self.teeth.name)
        for o in self.mouths.values(): STEP.add(o.name)

    def _smile(self):
        r = self.head_r; pts = []; faces = []
        for i in range(5):
            u = -24 + i * 12; v = self.mouth_v + 4 - 7 * math.cos((i - 2) / 2 * math.pi / 2)
            p, d = self.surf(u, v, 0.006); q, _ = self.surf(u, v - 5, 0.006); pts += [p, q]
        for i in range(4): faces.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
        o = poly(f'{self.name}_m_smile', pts, faces, self.ink, self.head); STEP.add(o.name); return o

    def expr(self, kind='neutral', wink=None, eyes=None):
        """Faces: neutral, smile, grin, open (talk/yodel 'o'), yell, sleep, wide. wink='L'/'R' closes one eye."""
        mouth = {'neutral': 'line', 'smile': 'smile', 'grin': 'smile', 'open': 'open', 'yell': 'yell', 'sleep': 'line', 'wide': 'open',
                 'laugh': 'yell'}.get(kind, 'line')
        for k, o in self.mouths.items(): o.hide_render = k != mouth; o.hide_viewport = o.hide_render
        e = eyes or {'sleep': 'shut', 'laugh': 'shut', 'wide': 'wide'}.get(kind, 'open')
        self.teeth.hide_render = mouth != 'yell'
        r = self.head_r
        for side, o in self.eyes.items():
            st = 'shut' if wink == side else e
            if self.googly:
                self.whites[side].scale = {'open': (1, 1.12, 0.8), 'wide': (1.25, 1.4, 0.9), 'shut': (1.05, 0.14, 0.7)}[st]
                o.scale = {'open': (1, 1, 1), 'wide': (0.75, 0.75, 0.75), 'shut': (0.001, 0.001, 0.001)}[st]
            else:
                o.scale = {'open': (r * 0.17, r * 0.21, 1), 'wide': (r * 0.12, r * 0.15, 1), 'shut': (r * 0.34, r * 0.06, 1)}[st]
                self.whites[side].scale = {'open': (r * 0.36, r * 0.42, 1), 'wide': (r * 0.46, r * 0.52, 1), 'shut': (r * 0.001, r * 0.001, 1)}[st]

    def look_at(self, dx=0.0, dz=0.0):
        """Googly pupils roll: dx > 0 = towards its left, dz > 0 = up (fractions of the eyeball)."""
        if not self.googly: return
        for side, o in self.eyes.items():
            o.location = self.pupil_rest[side] + Vector((dx, 0, dz)) * self.head_r * 0.13

    # ---- body
    def pose(self, lean=0.0, twist=0.0, side=0.0, nod=0.0, turn=0.0, tilt=0.0, arms=None, legs=None):
        """Degrees. lean>0 = bend forward; nod>0 = head down; turn>0 = head to its left; arms/legs per side:
        arms['L'] = (fwd, out, elbow, twist): fwd>0 raises forward, out>0 raises sideways, elbow>0 bends forearm forward/up.
        legs['L'] = (fwd, out, knee): fwd>0 thigh forward, knee>0 shin back."""
        self.spine.rotation_euler = (rad(-lean), rad(side), rad(twist))
        self.head.rotation_euler = (rad(-nod), rad(tilt), rad(turn))
        arms = arms or {}; legs = legs or {}
        for s, sx in (('L', 1), ('R', -1)):
            fwd, out, el, tw = (list(arms.get(s, (0, 8, 10, 0))) + [0, 0, 0, 0])[:4]
            sh, e, h = self.arm[s]
            sh.rotation_euler = Euler((rad(-fwd), rad(-out * sx), rad(tw * sx)), 'ZYX'); e.rotation_euler = (rad(-el), 0, 0)
            fwd, out, kn = (list(legs.get(s, (0, 0, 0))) + [0, 0, 0])[:3]
            p, k, a = self.leg[s]
            p.rotation_euler = (rad(-fwd), rad(-out * sx), 0); k.rotation_euler = (rad(kn), 0, 0)
            a.rotation_euler = (rad(fwd - kn) * 0.6, 0, 0)       # keep soles roughly level

    def place(self, loc, rot_z=0.0, drop=0.0):
        """rot_z in degrees: 0 faces -Y. drop lowers the root (knees bent / sitting)."""
        self.root.location = Vector(loc) - Vector((0, 0, drop)); self.root.rotation_euler = (0, 0, rad(rot_z))

    def all_pivots(self):
        out = [self.root, self.hips, self.spine, self.neck, self.head]
        for s in 'LR': out += list(self.arm[s]) + list(self.leg[s])
        return out

    def key(self, f):
        self.root.keyframe_insert('location', frame=f); self.root.keyframe_insert('rotation_euler', frame=f)
        self.hips.keyframe_insert('location', frame=f)
        for o in self.all_pivots()[1:]: o.keyframe_insert('rotation_euler', frame=f)
        for o in list(self.mouths.values()) + [self.teeth]: o.keyframe_insert('hide_render', frame=f)
        for o in list(self.eyes.values()) + list(self.whites.values()): o.keyframe_insert('scale', frame=f)
        if self.googly:
            for o in self.eyes.values(): o.keyframe_insert('location', frame=f)

    def bob(self, dz):
        """Raise/lower the hips (squash, jump, crouch) relative to standing."""
        self.hips.location.z = self.hip + dz

    def walk(self, f0, f1, p0, p1, rot_z=None, step=6, arms_swing=25, leg_swing=28, extra=None):
        """Walk from p0 to p1 between key frames f0..f1, a step every `step` frames (12 fps units)."""
        p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
        rz = rot_z if rot_z is not None else math.degrees(math.atan2(-d.x, d.y)) + 180 if d.length > 1e-6 else 0
        n = max(1, round((f1 - f0) / step))
        for i in range(n + 1):
            f = f0 + (f1 - f0) * i / n; u = i / n; ph = 1 if i % 2 else -1
            if i in (0, n): ph = 0
            self.place(p0.lerp(p1, u), rz)
            self.pose(lean=4, arms={'L': (-arms_swing * ph, 8, 20), 'R': (arms_swing * ph, 8, 20)},
                      legs={'L': (leg_swing * ph, 0, 18 if ph < 0 else 4), 'R': (-leg_swing * ph, 0, 18 if ph > 0 else 4)})
            self.bob(-0.02 if ph else 0.0)
            if extra: extra(self, f)
            self.key(round(f))
            self.bob(0.0)

# ==================================================================================== CREATURES / PROPS
def duck(name, size=0.12, parent=None, loc=(0, 0, 0), rot_z=0.0):
    """Yellow rubber duck (about 60 tris). Pivot at its bottom; faces -Y."""
    y = mat('DuckYellow', '#ffd21a'); o = mat('DuckBeak', '#ff7a12')
    root = empty(name, loc, parent, (0, 0, rad(rot_z)))
    ball(f'{name}_b', size * 0.5, (0, size * 0.08, size * 0.32), y, root, (1.0, 1.25, 0.72), seg=8, ring=5)
    ball(f'{name}_tail', size * 0.18, (0, size * 0.62, size * 0.5), y, root, (1, 1, 1), seg=5, ring=3)
    ball(f'{name}_h', size * 0.3, (0, -size * 0.28, size * 0.78), y, root, seg=7, ring=5)
    beak = box(f'{name}_k', (size * 0.24, size * 0.2, size * 0.09), (0, -size * 0.6, size * 0.72), o, root)
    for sx in (1, -1):
        cyl(f'{name}_e{sx}', size * 0.05, size * 0.05, size * 0.02, (sx * size * 0.16, -size * 0.45, size * 0.86), flat_black(), seg=5,
            parent=root, rot=(rad(90), 0, rad(sx * 35)))
    return root

def duck_tower(name, parent, n=7, size=0.13, tag=True):
    """Wobbly stack of n rubber ducks worn as a hat. Each duck sits on a pivot so the stack can sway:
    returns the list of pivots (bottom first); rotate them a little for the wobble."""
    piv = []; par = parent
    for i in range(n):
        p = empty(f'{name}_p{i}', (0, 0, 0 if i == 0 else size * 0.72), par, (0, 0, 0))
        duck(f'{name}_d{i}', size, p, (0, 0, 0), rot_z=(-14 if i % 2 else 12) + (i * 7) % 11)
        piv.append(p); par = p
    if tag:
        t = box(f'{name}_tag', (size * 0.5, 0.004, size * 0.42), (size * 0.12, -size * 0.66, size * 0.3), mat('TagWhite', '#f4f1e8'), piv[0],
                rot=(0, 0, rad(-12)))
        number(f'{name}_7', str(n), size * 0.42, (0, -0.004, -size * 0.02), flat_black(), t, rot=(rad(90), 0, 0))
    return piv

class Goose:
    """Fat white low-poly goose with a green bow tie. Faces -Y; root on the ground. Pivots: body, neck, head, jaw, wings, legs."""
    def __init__(self, name='goose', s=1.0, tie='#1f9a3c'):
        W = mat('GooseWhite', '#f3f1ea'); O = mat('GooseOrange', '#ff8a1c'); G = mat('GooseTie', tie)
        self.name = name; self.s = s
        self.root = empty(f'{name}_root')
        self.body = empty(f'{name}_body', (0, 0, 0.36 * s), self.root)
        ball(f'{name}_bm', 0.25 * s, (0, 0.05 * s, 0), W, self.body, (0.85, 1.3, 0.8), seg=8, ring=5)
        poly(f'{name}_tail', [(-0.09 * s, 0.32 * s, 0.02 * s), (0.09 * s, 0.32 * s, 0.02 * s), (0, 0.46 * s, 0.14 * s)], [(0, 1, 2)], W, self.body, solid=0.03 * s)
        self.wing = {}
        for side, sx in (('L', 1), ('R', -1)):
            w = empty(f'{name}_w{side}', (sx * 0.18 * s, -0.02 * s, 0.07 * s), self.body)
            ball(f'{name}_wm{side}', 0.2 * s, (sx * 0.02 * s, 0.12 * s, -0.02 * s), mat('GooseWing', '#dcd8cf'), w, (0.25, 1.0, 0.55), seg=6, ring=4)
            self.wing[side] = w
        self.neck = empty(f'{name}_neck', (0, -0.22 * s, 0.1 * s), self.body, (rad(-10), 0, 0))
        cyl(f'{name}_n1', 0.075 * s, 0.06 * s, 0.3 * s, (0, 0, 0.15 * s), W, seg=6, parent=self.neck)
        self.head = empty(f'{name}_head', (0, 0, 0.3 * s), self.neck)
        ball(f'{name}_hm', 0.09 * s, (0, -0.02 * s, 0.03 * s), W, self.head, (0.9, 1.15, 0.95), seg=7, ring=5)
        cyl(f'{name}_beakU', 0.045 * s, 0.012 * s, 0.13 * s, (0, -0.15 * s, 0.025 * s), O, seg=4, parent=self.head, rot=(rad(90), 0, 0))
        self.jaw = empty(f'{name}_jaw', (0, -0.08 * s, 0.0), self.head)
        cyl(f'{name}_beakL', 0.035 * s, 0.01 * s, 0.11 * s, (0, -0.06 * s, 0.0), O, seg=4, parent=self.jaw, rot=(rad(90), 0, 0))
        for sx in (1, -1):
            cyl(f'{name}_eye{sx}', 0.015 * s, 0.015 * s, 0.01 * s, (sx * 0.072 * s, -0.06 * s, 0.06 * s), flat_black(), seg=5, parent=self.head,
                rot=(0, rad(90), 0))
        # bow tie at the neck base
        tie_c = empty(f'{name}_tie', (0, -0.075 * s, 0.05 * s), self.neck)
        for sx in (1, -1):
            poly(f'{name}_tie{sx}', [(0, 0, 0), (sx * 0.09 * s, 0, 0.045 * s), (sx * 0.09 * s, 0, -0.045 * s)], [(0, 1, 2)], G, tie_c, solid=0.02 * s)
        box(f'{name}_tieK', (0.03 * s, 0.025 * s, 0.035 * s), (0, 0, 0), G, tie_c)
        self.leg = {}
        for side, sx in (('L', 1), ('R', -1)):
            l = empty(f'{name}_l{side}', (sx * 0.09 * s, 0.04 * s, -0.12 * s), self.body)
            limb(f'{name}_lm{side}', 0.02 * s, 0.018 * s, 0.24 * s, O, l, seg=4)
            poly(f'{name}_ft{side}', [(0, 0.02 * s, -0.24 * s), (-0.07 * s, -0.1 * s, -0.24 * s), (0.07 * s, -0.1 * s, -0.24 * s)], [(0, 1, 2)], O, l, solid=0.012 * s)
            self.leg[side] = l

    def place(self, loc, rot_z=0.0):
        self.root.location = loc; self.root.rotation_euler = (0, 0, rad(rot_z))

    def pose(self, neck=-10, head=0, turn=0, beak=0, wings=0, lean=0, step=0):
        """neck/head pitch (deg, + = up/back), beak opening (deg), wings flap out (deg), lean forward, step = leg swing."""
        self.neck.rotation_euler = (rad(neck), 0, rad(turn * 0.4)); self.head.rotation_euler = (rad(head), 0, rad(turn * 0.6))
        self.jaw.rotation_euler = (rad(-beak), 0, 0); self.body.rotation_euler = (rad(-lean), 0, 0)
        self.wing['L'].rotation_euler = (0, rad(-wings), 0); self.wing['R'].rotation_euler = (0, rad(wings), 0)
        self.leg['L'].rotation_euler = (rad(step), 0, 0); self.leg['R'].rotation_euler = (rad(-step), 0, 0)

    def key(self, f):
        self.root.keyframe_insert('location', frame=f); self.root.keyframe_insert('rotation_euler', frame=f)
        for o in [self.body, self.neck, self.head, self.jaw, *self.wing.values(), *self.leg.values()]: o.keyframe_insert('rotation_euler', frame=f)

# ==================================================================================== SET PIECES
def ground(name='Ground', size=(220, 220), step=3.0, amp=0.25, flat=(), m=None, seed=7):
    """Snowy low-poly ground: a coarse grid with gentle random bumps, flat-shaded. flat = [((x, y), r)] kept at z 0."""
    m = m or mat('Snow', '#e9eef8', pix_snow(), 0.5)
    nx, ny = int(size[0] / step), int(size[1] / step); bm = bmesh.new(); vv = {}
    for i in range(nx + 1):
        for j in range(ny + 1):
            x = -size[0] / 2 + i * step; y = -size[1] / 2 + j * step
            z = amp * noise.noise(Vector((x * 0.13 + seed, y * 0.13, 0.0)))
            for (c, r) in flat:
                d = math.hypot(x - c[0], y - c[1]); z *= min(1.0, max(0.0, (d - r) / 4.0))
            vv[i, j] = bm.verts.new((x, y, z))
    for i in range(nx):
        for j in range(ny):
            bm.faces.new([vv[i, j], vv[i + 1, j], vv[i + 1, j + 1], vv[i, j + 1]])
    bmesh.ops.triangulate(bm, faces=bm.faces)
    return _obj(name, bm, m)

def pine_proto(name='PineProto', h=6.0, seg=6):
    """Low-poly snowy pine: 3 stacked cones + snow caps + trunk, one mesh."""
    G = mat('PineGreen', '#1f4a3a', pix_noise('pnp', 8, 0.75, 1.0), 0.6); S = mat('Snow', '#e9eef8', pix_snow(), 0.5)
    B = mat('Bark', '#4a3226')
    parts = [cyl(f'{name}_t', 0.18 * h / 6, 0.14 * h / 6, h * 0.25, (0, 0, h * 0.125), B, seg=5)]
    for i, (r, z0, hh) in enumerate([(0.42, 0.18, 0.4), (0.33, 0.42, 0.34), (0.22, 0.64, 0.33)]):
        parts.append(cyl(f'{name}_c{i}', r * h, 0.0, hh * h, (0, 0, (z0 + hh / 2) * h), G, seg=seg))
        parts.append(cyl(f'{name}_s{i}', r * h * 0.55, 0.0, hh * h * 0.45, (0, 0, (z0 + hh * 0.775) * h + 0.02), S, seg=seg))
    p = join(name, parts); p.rotation_euler = (0, 0, 0); return p

def pines(proto, spots, seed=3):
    r = random.Random(seed); out = []
    for i, (x, y) in enumerate(spots):
        s = 0.75 + 0.5 * r.random()
        out.append(copy(proto, f'pine{i}', (x, y, -0.1), (0, 0, r.random() * 6.28), s))
    return out

def window(name, w, h, parent, loc, rot=(0, 0, 0), lit=True, frame='#f4efe2', glass='#ffd772', strength=2.2, cross=True):
    """Window on a wall (faces local -Y): glowing pane + frame bars. Returns the pane."""
    F = mat(f'Frame_{frame}', frame)
    g = glow_mat(f'Glass_{glass}_{strength}', glass, strength, fog=True) if lit else mat('DarkGlass', '#1a2238', floor=0.1, spec=0.6, rough=0.2)
    root = empty(name, loc, parent, rot)
    box(f'{name}_g', (w, 0.04, h), (0, 0, 0), g, root)
    t = 0.07
    for (sx, sz, x, z) in [(w + 2 * t, t, 0, h / 2 + t / 2), (w + 2 * t, t, 0, -h / 2 - t / 2), (t, h, w / 2 + t / 2, 0), (t, h, -w / 2 - t / 2, 0)]:
        box(f'{name}_f', (sx, 0.09, sz), (x, -0.03, z), F, root)
    if cross:
        box(f'{name}_x1', (t * 0.6, 0.08, h), (0, -0.03, 0), F, root); box(f'{name}_x2', (w, 0.08, t * 0.6), (0, -0.03, 0), F, root)
    return root

def gable_house(name, w, d, h, roof_h, loc=(0, 0, 0), rot_z=0.0, wall=None, roof=None, ridge='y', skew=0.0, over=0.35, trim='#f4efe2', snow=True, ice=True):
    """Box walls (w x d x h, pivot at the ground centre) + gable roof + eave trim. skew shifts the top sideways (crooked).
    Returns dict(root, walls, roof, top_z)."""
    root = empty(name, loc, None, (0, 0, rad(rot_z)))
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=Vector((w, d, h)), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector((0, 0, h / 2)), verts=bm.verts)
    for v in bm.verts:
        if v.co.z > h * 0.5: v.co.x += skew
    walls = _obj(f'{name}_walls', bm, wall, root)
    rf = prism(f'{name}_roof', w, d, roof_h, (skew, 0, h), roof, root, ridge=ridge, over=over)
    if ridge == 'y':      # gable ends front/back: fill the triangle with wall
        poly(f'{name}_gable', [(-w / 2 + skew, -d / 2 + 0.01, h), (w / 2 + skew, -d / 2 + 0.01, h), (skew, -d / 2 + 0.01, h + roof_h)], [(0, 1, 2)], wall, root, solid=0.02)
        poly(f'{name}_gable2', [(-w / 2 + skew, d / 2 - 0.01, h), (w / 2 + skew, d / 2 - 0.01, h), (skew, d / 2 - 0.01, h + roof_h)], [(0, 1, 2)], wall, root, solid=0.02)
    if snow:      # snow blanket on the roof (thick, slightly short of the eaves so shingles show at the edge)
        sn = prism(f'{name}_snow', w, d, roof_h, (skew, 0, h + 0.17), mat('Snow', '#e9eef8', pix_snow(), 0.5), root, ridge=ridge,
                   over=over - 0.12, thick=0.14)
    if ice:
        rr = random.Random(len(name))
        if ridge == 'y':
            W = w / 2 + over; D = d / 2 + over; zz = h - roof_h * over / (w / 2)
            for sx in (1, -1): icicles(f'{name}_ice{sx}_', (skew + sx * W * 0.98, -D, zz), (skew + sx * W * 0.98, D, zz), int(d * 2.2), rr.randint(0, 99), root)
        else:
            W = w / 2 + over; D = d / 2 + over; zz = h - roof_h * over / (d / 2)
            for sy in (1, -1): icicles(f'{name}_ice{sy}_', (-W, sy * D * 0.98, zz), (W, sy * D * 0.98, zz), int(w * 2.2), rr.randint(0, 99), root)
    box(f'{name}_base', (w + 0.16, d + 0.16, 0.35), (0, 0, 0.1), mat('Foundation', '#6b6a70', pix_noise('fnd', 8, 0.7, 1.0), 1.5), root)
    return dict(root=root, walls=walls, roof=rf, top_z=h + roof_h)

def door(name, parent, loc, w=1.0, h=2.1, rgb='#7a3b2a', hinge='L'):
    """Door on a wall facing local -Y; pivot on its hinge so rotation_euler.z opens it. Returns the hinge empty."""
    sx = -1 if hinge == 'L' else 1
    hg = empty(name, Vector(loc) + Vector((sx * w / 2, -0.05, 0)), parent)
    d = box(f'{name}_m', (w, 0.08, h), (-sx * w / 2, 0, h / 2), mat(f'Door_{rgb}', rgb, pix_planks('dpl', 16, 4), 1.2), hg)
    cyl(f'{name}_knob', 0.05, 0.05, 0.06, (-sx * (w - 0.15), -0.07, h * 0.48), mat('Brass', '#d9a63a', metal=0.6, rough=0.4), seg=6,
        parent=hg, rot=(rad(90), 0, 0))
    frame = mat('Frame_#f4efe2', '#f4efe2')
    box(f'{name}_fl', (0.1, 0.12, h + 0.1), Vector(loc) + Vector((-w / 2 - 0.05, -0.04, h / 2)), frame, parent)
    box(f'{name}_fr', (0.1, 0.12, h + 0.1), Vector(loc) + Vector((w / 2 + 0.05, -0.04, h / 2)), frame, parent)
    box(f'{name}_ft', (w + 0.2, 0.12, 0.1), Vector(loc) + Vector((0, -0.04, h + 0.05)), frame, parent)
    return hg

def lamp_post(name, loc, h=4.2, light=True, energy=80):
    P = mat('LampPost', '#2a2d36', metal=0.3, rough=0.6)
    root = empty(name, loc)
    cyl(f'{name}_p', 0.08, 0.06, h, (0, 0, h / 2), P, seg=6, parent=root)
    box(f'{name}_arm', (0.08, 0.6, 0.08), (0, -0.25, h - 0.05), P, root)
    cyl(f'{name}_hd', 0.28, 0.14, 0.3, (0, -0.5, h - 0.15), P, seg=6, parent=root)
    cyl(f'{name}_bulb', 0.12, 0.12, 0.08, (0, -0.5, h - 0.33), glow_mat('LampGlow', '#ffd28a', 6.0), seg=6, parent=root)
    if light: point(f'{name}_L', Vector(loc) + Vector((0, -0.5, h - 0.6)), energy, (1.0, 0.72, 0.4), 0.3)
    return root

def mailbox(name, loc, rot_z=0.0, rgb='#2c4f8c'):
    root = empty(name, loc, None, (0, 0, rad(rot_z)))
    box(f'{name}_post', (0.1, 0.1, 1.0), (0, 0, 0.5), mat('Post', '#5a3e2c'), root)
    b = box(f'{name}_box', (0.3, 0.5, 0.28), (0, 0, 1.12), mat(f'Mail_{rgb}', rgb), root)
    cyl(f'{name}_top', 0.15, 0.15, 0.5, (0, 0, 1.26), mat(f'Mail_{rgb}', rgb), seg=6, parent=root, rot=(rad(90), 0, 0)).scale = (1, 0.6, 1)
    box(f'{name}_flag', (0.03, 0.2, 0.06), (0.17, 0.05, 1.2), mat('MailFlag', '#d3261e'), root)
    return root

def thermometer(name, parent, loc, h=0.7, rot=(0, 0, 0)):
    """Wall thermometer facing local -Y: white board, numbers 20 / 0 / -20 / -31, red liquid column whose top is keyed with
    set_temp(t, f). Returns (root, set_temp)."""
    root = empty(name, loc, parent, rot)
    box(f'{name}_bd', (0.22, 0.03, h), (0, 0, 0), mat('ThermoBoard', '#f2efe6'), root)
    cyl(f'{name}_bulb', 0.04, 0.04, 0.03, (0, -0.025, -h / 2 + 0.06), mat('ThermoRed', '#d01f1f', floor=0.5), seg=6, parent=root, rot=(rad(90), 0, 0))
    cyl(f'{name}_tube', 0.012, 0.012, 0.02, (0, -0.02, 0.0), mat('ThermoGlass', '#cfd8e6'), seg=4, parent=root, rot=(rad(90), 0, 0)).scale = (1, h * 40, 1)
    lo, hi = -40.0, 30.0; z0, z1 = -h / 2 + 0.08, h / 2 - 0.05
    zt = lambda t: z0 + (t - lo) / (hi - lo) * (z1 - z0)
    col = box(f'{name}_col', (0.022, 0.03, 1.0), (0, -0.03, z0), mat('ThermoRed', '#d01f1f', floor=0.5), root, origin=(0, 0, -1))
    for t in (20, 0, -20):
        number(f'{name}_n{t}', str(t), 0.045, (0.06, -0.02, zt(t)), parent=root, align='LEFT')
        box(f'{name}_tk{t}', (0.03, 0.01, 0.006), (0.03, -0.02, zt(t)), flat_black(), root)
    box(f'{name}_tk31', (0.05, 0.01, 0.008), (0.035, -0.022, zt(-31)), mat('ThermoRed', '#d01f1f', floor=0.5), root)
    n31 = number(f'{name}_n31', '-31', 0.06, (-0.055, -0.02, zt(-31)), mat('ThermoRed', '#d01f1f', floor=0.5), root, align='RIGHT')
    def set_temp(t, f=None):
        col.scale.z = max(0.001, zt(t) - z0)
        if f is not None: col.keyframe_insert('scale', frame=f)
    set_temp(-2)
    return root, set_temp

def clock(name, parent, loc, r=0.35, rot=(0, 0, 0), hour=3, minute=0, rim='#2a2a30', face='#f5f0de'):
    """Round 10-gon clock facing local -Y with 12/3/6/9 and hands. Returns root."""
    root = empty(name, loc, parent, rot)
    cyl(f'{name}_rim', r * 1.12, r * 1.12, 0.06, (0, 0.02, 0), mat(f'ClockRim{rim}', rim), seg=10, parent=root, rot=(rad(90), 0, 0))
    cyl(f'{name}_face', r, r, 0.06, (0, 0, 0), mat('ClockFace', face, floor=0.35), seg=10, parent=root, rot=(rad(90), 0, 0))
    for n, a in ((12, 90), (3, 0), (6, -90), (9, 180)):
        number(f'{name}_n{n}', str(n), r * 0.28, (math.cos(rad(a)) * r * 0.72, -0.04, math.sin(rad(a)) * r * 0.72), parent=root)
    ah = rad(90 - (hour % 12) * 30 - minute * 0.5); am = rad(90 - minute * 6)
    for nm, a, L, wd in (('h', ah, r * 0.5, 0.05), ('m', am, r * 0.78, 0.035)):
        hd = empty(f'{name}_{nm}', (0, -0.05, 0), root, (0, a - rad(90), 0))
        box(f'{name}_{nm}m', (wd, 0.02, L), (0, 0, -L / 2), flat_black(), hd, origin=(0, 0, 0)).location.z = L / 2
    cyl(f'{name}_pin', 0.035, 0.035, 0.03, (0, -0.07, 0), flat_black(), seg=6, parent=root, rot=(rad(90), 0, 0))
    return root

# ==================================================================================== ANIM
def fcurves(obj_or_action):
    a = obj_or_action.animation_data.action if hasattr(obj_or_action, 'animation_data') and obj_or_action.animation_data else obj_or_action
    if a is None or not hasattr(a, 'layers') and not hasattr(a, 'fcurves'): return []
    fcs = list(getattr(a, 'fcurves', []) or [])
    for layer in getattr(a, 'layers', []):
        for st in layer.strips:
            for cb in getattr(st, 'channelbags', []):
                fcs += list(cb.fcurves)
    return fcs

def finish(ease=True):
    """Call after all keys: faces (STEP objects) snap; everything else eases (Bezier, auto-clamped)."""
    for o in bpy.data.objects:
        ad = o.animation_data
        if not ad or not ad.action: continue
        step = o.name in STEP
        for fc in fcurves(o):
            if step and getattr(ad, 'action_slot', None) is not None and False: pass
            for k in fc.keyframe_points:
                if step or fc.data_path == 'hide_render': k.interpolation = 'CONSTANT'
                elif o.name in LINEAR: k.interpolation = 'LINEAR'
                elif ease: k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
            fc.update()

def cam_key(cam, f, loc, look, lens=None):
    T.cam_key(cam, f, loc, look, lens=lens)

def camera(loc, look, lens=30):
    c = T.camera(Vector(loc), Vector(look), lens=lens); c.data.dof.use_dof = False; c.data.clip_end = 2000; return c
