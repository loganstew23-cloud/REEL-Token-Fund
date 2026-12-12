"""shorts-video Blender toolkit: the DEFAULT look and build kit for every narrated cartoon Short (see ../BLENDER.md).

One import gives every builder:   sys.path.insert(0, <skill>/blender); import toolkit as T
Run with /opt/bpy/bin/python (bpy 5.x, Cycles CPU). Z up, metres, characters face -Y. First made for
out/the-mirror-that-gave-a-village-sunlight (the reference video for the DEFAULT look).

Sections (search for the ==== banners):
  CORE      scene/render, sky + sun + key light, camera, materials (toon, ink, pbr+snow+haze, glow), meshes, Toon characters,
            ground (any height field), far peaks, pine forest, houses/church/fountain, village + pastel town, mirror, animation
  LAND      rivers, stone bridge, roads, fences, pram, chalk board, tower door, breath, walk/act helpers, camera keys
  TOWN      cafe set, hats, helicopter, steel panel, car, suitcase, crib, rocking horse, spruces, snow puffs/flakes, lanes, roads
  FX        lens flares, sun sprite, light beams, light patches, gears, LEDs, joke sunglasses, children, true-elbow poses, dances
  SCENE     ground probe, glasses on faces, show/hide keys, cardboard box, cat, light stripe, snowfall, brook, footbridge, cane
"""
import bpy, bmesh, math, os, random, addon_utils
from mathutils import Vector, Matrix, Euler, noise

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.environ.get('SHORTS_ASSETS', os.path.join(HERE, 'assets'))     # Poly Haven CC0 textures/HDRIs (fetch_assets.py)
rad = math.radians

# ---------------------------------------------------------------- ground: any world is a height field z = f(x, y)
GROUND = [lambda x, y: 0.0]
def set_ground(fn):
    """Make fn(x, y) -> z the world's ground: terrain(), peaks(), forest, towns and props all sit on it."""
    GROUND[0] = fn; return fn
def height(x, y): return GROUND[0](x, y)

def lerp(a, b, x):
    """Numbers or vectors/tuples."""
    if isinstance(a, (int, float)): return a + (b - a) * x
    return Vector(a).lerp(Vector(b), x)

# ====================================================================================================
# CORE: scene, light, camera, materials, meshes, characters, land, towns, animation, render
# ====================================================================================================

EXPO = [0.0]

HAZE = [(0.62, 0.74, 0.92), 500.0, 7000.0, 0.6]   # colour, start m, full m, max mix

def gain(): return 2.0 ** (-EXPO[0])

# ---------------------------------------------------------------- scene
def reset(samples=96, w=1080, h=1920, exposure=0.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    addon_utils.enable('cycles', default_set=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.device = 'CPU'
    s.cycles.samples = samples
    s.cycles.use_denoising = True
    s.cycles.denoiser = 'OPENIMAGEDENOISE'
    s.cycles.max_bounces = 6
    s.cycles.transparent_max_bounces = 16
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100
    s.render.film_transparent = False
    s.view_settings.view_transform = 'Standard'
    try: s.view_settings.look = 'Medium Contrast'
    except Exception: pass
    s.view_settings.exposure = exposure; EXPO[0] = exposure; _M.clear()
    s.render.image_settings.file_format = 'JPEG'
    s.render.image_settings.quality = 93
    s.render.fps = 30
    return s

def world(hdri='snowy_hillside_02', strength=0.9, rot=0.0):
    w = bpy.data.worlds.new('World'); bpy.context.scene.world = w
    nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld'); bg = nt.nodes.new('ShaderNodeBackground')
    env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(os.path.join(A, hdri + '.hdr'))
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value[2] = rot
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
    nt.links.new(env.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = strength
    nt.links.new(bg.outputs['Background'], out.inputs['Surface'])
    return w

def sky(elev=25, azim=0, strength=0.25, air=1.0, dust=1.2):
    """Clear physical sky; the sun disc comes from the Sun lamp. Sun is in the south (-Y) for azim 0."""
    w = bpy.data.worlds.new('World'); bpy.context.scene.world = w
    nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld'); bg = nt.nodes.new('ShaderNodeBackground'); sk = nt.nodes.new('ShaderNodeTexSky')
    sk.sky_type = 'MULTIPLE_SCATTERING'; sk.sun_disc = False; sk.sun_elevation = rad(elev); sk.sun_rotation = rad(180 - azim)   # measured: 180 puts the glow in the south, matching sun()
    sk.air_density = air; sk.aerosol_density = dust; sk.altitude = 800
    nt.links.new(sk.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = strength
    nt.links.new(bg.outputs['Background'], out.inputs['Surface'])
    return w

def sun(elev=25, azim=0, energy=4.5, color=(1.0, 0.93, 0.82), angle=1.2):
    """Light travels north (+Y) and down; azim turns it around Z (degrees)."""
    d = bpy.data.lights.new('Sun', 'SUN'); d.energy = energy; d.color = color; d.angle = rad(angle)
    o = bpy.data.objects.new('Sun', d); bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = (rad(90 - elev), 0, rad(azim))
    return o

def camera(loc, look, lens=32, focus=None, fstop=2.8, name='Cam'):
    c = bpy.data.cameras.new(name); c.lens = lens; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36 * 16 / 9 / 1.0 * 0.5625 * 1.0
    c.sensor_width = 36; c.sensor_fit = 'AUTO'; c.clip_end = 20000; c.clip_start = 0.05
    o = bpy.data.objects.new(name, c); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera = o
    o.location = loc; aim(o, look)
    if focus is not None:
        c.dof.use_dof = True; c.dof.aperture_fstop = fstop
        if isinstance(focus, (int, float)): c.dof.focus_distance = focus
        else: c.dof.focus_distance = (Vector(focus) - Vector(loc)).length
    return o

def aim(o, target):
    d = Vector(target) - o.location
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

def link(o, col=None):
    (col or bpy.context.scene.collection).objects.link(o); return o

def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)

# ---------------------------------------------------------------- materials
_M = {}

def _nt(name):
    m = bpy.data.materials.new(name)
    try: m.use_nodes = True
    except Exception: pass
    return m, m.node_tree

def toon(name, rgb, emit=0.78):
    """Flat cel colour for characters: mostly emission + a little diffuse so they sit in the light."""
    key = ('toon', name)
    if key in _M: return _M[key]
    m, nt = _nt(name); nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); d = nt.nodes.new('ShaderNodeBsdfDiffuse')
    mx = nt.nodes.new('ShaderNodeMixShader')
    c = (*rgb, 1); e.inputs['Color'].default_value = c; e.inputs['Strength'].default_value = gain(); d.inputs['Color'].default_value = c
    mx.inputs['Fac'].default_value = 1 - emit
    nt.links.new(e.outputs[0], mx.inputs[1]); nt.links.new(d.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs['Surface'])
    m.diffuse_color = c; _M[key] = m; return m

def sash_toon(name, base, cols=((0.05, 0.5, 0.2), (0.96, 0.96, 0.94), (0.85, 0.08, 0.1)), width=0.045, ang=38, off=0.0, emit=0.78):
    """Flat suit colour with a diagonal three-colour sash band, computed in object space so it always sits on the body."""
    m, nt = _nt(name); nt.nodes.clear(); N, L = nt.nodes, nt.links
    o = N.new('ShaderNodeOutputMaterial'); tc = N.new('ShaderNodeTexCoord')
    dot = N.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
    a = rad(ang); dot.inputs[1].default_value = (math.cos(a), 0, math.sin(a))
    L.new(tc.outputs['Object'], dot.inputs[0])
    col = N.new('ShaderNodeRGB'); col.outputs[0].default_value = (*base, 1); cur = col.outputs[0]
    for k, c in enumerate(cols):
        lo, hi = off - 1.5 * width + k * width, off - 0.5 * width + k * width
        g1 = N.new('ShaderNodeMath'); g1.operation = 'GREATER_THAN'; g1.inputs[1].default_value = lo; L.new(dot.outputs['Value'], g1.inputs[0])
        g2 = N.new('ShaderNodeMath'); g2.operation = 'LESS_THAN'; g2.inputs[1].default_value = hi; L.new(dot.outputs['Value'], g2.inputs[0])
        both = N.new('ShaderNodeMath'); both.operation = 'MULTIPLY'; L.new(g1.outputs[0], both.inputs[0]); L.new(g2.outputs[0], both.inputs[1])
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(both.outputs[0], mx.inputs['Factor']); L.new(cur, mx.inputs[6]); mx.inputs[7].default_value = (*c, 1)
        cur = mx.outputs[2]
    e = N.new('ShaderNodeEmission'); e.inputs['Strength'].default_value = gain(); d = N.new('ShaderNodeBsdfDiffuse'); ms = N.new('ShaderNodeMixShader')
    L.new(cur, e.inputs['Color']); L.new(cur, d.inputs['Color']); ms.inputs['Fac'].default_value = 1 - emit
    L.new(e.outputs[0], ms.inputs[1]); L.new(d.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], o.inputs['Surface'])
    m.diffuse_color = (*base, 1); return m

def ink():
    """Inverted-hull outline: black on back faces, see-through on front faces."""
    if 'ink' in _M: return _M['ink']
    m, nt = _nt('Ink'); nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); g = nt.nodes.new('ShaderNodeNewGeometry'); t = nt.nodes.new('ShaderNodeBsdfTransparent')
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (0.01, 0.01, 0.012, 1)
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(g.outputs['Backfacing'], mx.inputs['Fac']); nt.links.new(e.outputs[0], mx.inputs[1]); nt.links.new(t.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], o.inputs['Surface'])
    _M['ink'] = m; return m

def pbr(name, tex=None, rgb=(0.8, 0.8, 0.8), scale=1.0, rough=0.7, metal=0.0, tint=None, bump=1.0, snow=0.0, snow_scale=1.0):
    """Textured PBR with box projection in object space (world-scale UVs so parts match). snow>0 adds white on up-facing faces."""
    key = ('pbr', name)
    if key in _M: return _M[key]
    m, nt = _nt(name); N, L = nt.nodes, nt.links
    p = N['Principled BSDF']; p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    p.inputs['Base Color'].default_value = (*rgb, 1)
    col_out = None
    if tex:
        tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / scale,) * 3
        L.new(tc.outputs['Object'], mp.inputs['Vector'])
        def img(kind, non_color=False):
            f = os.path.join(A, f'{tex}_{kind}.jpg')
            if not os.path.exists(f): return None
            n = N.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(f, check_existing=True); n.projection = 'BOX'; n.projection_blend = 0.25
            if non_color: n.image.colorspace_settings.name = 'Non-Color'
            L.new(mp.outputs['Vector'], n.inputs['Vector']); return n
        dif = img('diff'); nor = img('nor', True); ro = img('rough', True)
        if dif:
            col_out = dif.outputs['Color']
            if tint:
                mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
                L.new(col_out, mul.inputs[6]); mul.inputs[7].default_value = (*tint, 1); col_out = mul.outputs[2]
        if nor:
            nm = N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = bump
            L.new(nor.outputs['Color'], nm.inputs['Color']); L.new(nm.outputs['Normal'], p.inputs['Normal'])
        if ro: L.new(ro.outputs['Color'], p.inputs['Roughness'])
    if snow > 0:
        g = N.new('ShaderNodeNewGeometry'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Normal'], sep.inputs[0])
        nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.6 / snow_scale; nz.inputs['Detail'].default_value = 8.0; nz.inputs['Roughness'].default_value = 0.62
        tc2 = N.new('ShaderNodeTexCoord'); L.new(tc2.outputs['Object'], nz.inputs['Vector'])
        add = N.new('ShaderNodeMath'); add.operation = 'ADD'; L.new(sep.outputs['Z'], add.inputs[0])
        sc = N.new('ShaderNodeMath'); sc.operation = 'MULTIPLY'; L.new(nz.outputs['Fac'], sc.inputs[0]); sc.inputs[1].default_value = 0.35
        L.new(sc.outputs[0], add.inputs[1])
        ramp = N.new('ShaderNodeMapRange'); mid = 1.24 - snow * 0.525; ramp.inputs['From Min'].default_value = mid - 0.025; ramp.inputs['From Max'].default_value = mid + 0.025   # crisp snow edge (a wide blend read as grey fog)
        L.new(add.outputs[0], ramp.inputs['Value'])
        mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'
        L.new(ramp.outputs[0], mix.inputs['Factor'])
        if col_out: L.new(col_out, mix.inputs[6])
        else: mix.inputs[6].default_value = (*rgb, 1)
        sn = snow_tex(N, L, tc2)
        L.new(sn, mix.inputs[7]); col_out = mix.outputs[2]
    if col_out: L.new(col_out, p.inputs['Base Color'])
    add_haze(N, L, p)
    m.diffuse_color = (*rgb, 1); _M[key] = m; return m

def snow_tex(N, L, tc, scale=2.5):
    """Soft white snow with real texture (albedo ~0.82 so it never blows out)."""
    f = os.path.join(A, 'snow_02_diff.jpg')
    if not os.path.exists(f):
        rgb = N.new('ShaderNodeRGB'); rgb.outputs[0].default_value = (0.8, 0.83, 0.88, 1); return rgb.outputs[0]
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / scale,) * 3; L.new(tc.outputs['Object'], mp.inputs['Vector'])
    n = N.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(f, check_existing=True); n.projection = 'BOX'; n.projection_blend = 0.3
    L.new(mp.outputs['Vector'], n.inputs['Vector'])
    mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
    L.new(n.outputs['Color'], mul.inputs[6]); mul.inputs[7].default_value = (1.3, 1.34, 1.42, 1)
    return mul.outputs[2]

def add_haze(N, L, shader):
    """Aerial perspective: far surfaces fade towards the sky colour (cheap, no volumes)."""
    out = N['Material Output']
    cam = N.new('ShaderNodeCameraData'); mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'
    col, a, b, mx = HAZE
    mr.inputs['From Min'].default_value = a; mr.inputs['From Max'].default_value = b; mr.inputs['To Max'].default_value = mx
    L.new(cam.outputs['View Distance'], mr.inputs['Value'])
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*col, 1); em.inputs['Strength'].default_value = gain() * 0.9
    ms = N.new('ShaderNodeMixShader'); L.new(mr.outputs['Result'], ms.inputs['Fac'])
    L.new(shader.outputs[0], ms.inputs[1]); L.new(em.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], out.inputs['Surface'])

def glow(name, rgb, strength=3.0):
    key = ('glow', name)
    if key in _M: return _M[key]
    m, nt = _nt(name); nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = (*rgb, 1); e.inputs['Strength'].default_value = strength * gain(); nt.links.new(e.outputs[0], o.inputs['Surface'])
    _M[key] = m; return m

def steel_mirror():
    if 'mirror' in _M: return _M['mirror']
    m, nt = _nt('MirrorSteel'); p = nt.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (0.92, 0.93, 0.95, 1); p.inputs['Metallic'].default_value = 1.0; p.inputs['Roughness'].default_value = 0.03
    _M['mirror'] = m; return m

# ---------------------------------------------------------------- mesh helpers
def mesh_obj(name, bm, mat=None, smooth=False):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if smooth:
        for f in me.polygons: f.use_smooth = True
    o = bpy.data.objects.new(name, me); link(o)
    if mat: me.materials.append(mat)
    return o

def box(name, size, loc=(0, 0, 0), mat=None, bevel=0.0, rot=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    o = mesh_obj(name, bm, mat); o.location = loc; o.rotation_euler = rot
    if bevel:
        b = o.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = 2; b.limit_method = 'ANGLE'
    return o

def sphere(name, r, loc=(0, 0, 0), mat=None, scale=(1, 1, 1), seg=48, ring=32):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=r)
    o = mesh_obj(name, bm, mat, smooth=True); o.location = loc; o.scale = scale; return o

def cyl(name, r1, r2, depth, loc=(0, 0, 0), mat=None, seg=32, rot=(0, 0, 0), smooth=True):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=depth)
    o = mesh_obj(name, bm, mat, smooth=False); o.location = loc; o.rotation_euler = rot
    if smooth:
        for f in o.data.polygons: f.use_smooth = abs(f.normal.z) < 0.9
    return o

def outline(o, t=0.012):
    """Thick black ink line around a character part (inverted hull)."""
    if ink().name not in [m.name for m in o.data.materials if m]:
        o.data.materials.append(ink())
    s = o.modifiers.new('ink', 'SOLIDIFY'); s.thickness = t; s.offset = 1; s.use_flip_normals = True
    s.material_offset = len(o.data.materials) - 1; s.use_rim = False
    return o

def tube(name, pts, r, mat, parent=None):
    """A thin round stick through points (limbs, mouths, brows). Returns the curve object; pts can be re-set for posing."""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 4; cu.use_fill_caps = True
    sp = cu.splines.new('POLY' if len(pts) == 2 else 'NURBS'); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    if sp.type == 'NURBS': sp.use_endpoint_u = True; sp.order_u = min(3, len(pts))
    cu.materials.append(mat); o = bpy.data.objects.new(name, cu); link(o)
    if parent: o.parent = parent
    return o

def set_tube(o, pts):
    sp = o.data.splines[0]
    for p, q in zip(sp.points, pts): p.co = (*q, 1)

# ---------------------------------------------------------------- characters
BLACK = (0.015, 0.015, 0.018); WHITE = (0.97, 0.97, 0.96)

VILLAGER_COATS = [(0.36, 0.25, 0.16), (0.42, 0.42, 0.42), (0.33, 0.37, 0.2), (0.45, 0.32, 0.22), (0.3, 0.3, 0.33)]

class Toon:
    """A flat 2D-look stick figure: big round white head, dot eyes, simple mouth, flat-colour body, thin black limbs, thick ink.
    Root empty at the feet, facing -Y. pose() moves limbs; all parts are children of the root."""
    def __init__(self, name, h=1.7, body=(0.4, 0.4, 0.4), belly=1.0, ink_t=None, **look):
        self.name, self.h = name, h
        self.root = bpy.data.objects.new(name, None); link(self.root)
        self.r = r = 0.205 * h                                # head radius: head is ~1/2.4 of the height
        self.head_z = h - r
        t = ink_t or 0.02 * h
        self.head = sphere(name + '_head', r, (0, 0, self.head_z), toon(name + '_skin', WHITE), scale=(1, 0.93, 0.97))
        self.head.parent = self.root; outline(self.head, t)
        # torso: soft rounded block of clothes
        tw, td, th = 0.2 * h * belly, 0.15 * h * belly, 0.27 * h
        self.torso_top = self.head_z - r * 0.82; self.hip_z = self.torso_top - th
        bmat = sash_toon(name + '_body', body, width=0.03 * h) if look.get('sash') else toon(name + '_body', body)
        tor = box(name + '_torso', (tw, td, th), (0, 0, self.torso_top - th / 2), bmat, bevel=min(tw, td) * 0.42)
        tor.modifiers.new('sub', 'SUBSURF').levels = 2; tor.parent = self.root; outline(tor, t * 0.9); self.torso = tor
        self.tw, self.td = tw, td
        lr = 0.011 * h
        self.limb = {}
        for side, sx in (('L', 1), ('R', -1)):
            self.limb['leg' + side] = tube(f'{name}_leg{side}', [(sx * tw * 0.22, 0, self.hip_z + 0.02)] * 3, lr, toon('limb', BLACK), self.root)
            self.limb['arm' + side] = tube(f'{name}_arm{side}', [(sx * tw * 0.5, 0, self.torso_top - 0.04)] * 3, lr * 0.92, toon('limb', BLACK), self.root)
            self.limb['hand' + side] = sphere(f'{name}_hand{side}', lr * 2.3, (0, 0, 0), toon('limb', BLACK)); self.limb['hand' + side].parent = self.root
            sh = sphere(f'{name}_shoe{side}', lr * 3.2, (0, 0, 0), toon('limb', BLACK), scale=(1, 1.7, 0.7)); sh.parent = self.root
            self.limb['shoe' + side] = sh
        self.face = {}
        self._face(look)
        self._extras(look, t)
        self.pose()

    # -- face: features are placed on the head surface (never floating)
    def surf(self, u, v, out=0.0):
        """Point on the head surface: u = left/right (-1..1 of radius), v = up/down. Front is -Y."""
        r = self.r; x, z = u * r, v * r
        y = -math.sqrt(max(r * r - x * x - z * z, 0)) * 0.93
        n = Vector((x, y / 0.93, z)).normalized()
        return Vector((x, y, self.head_z + z * 0.97)) + n * out

    def _face(self, look):
        r = self.r; ink_m = toon('limb', BLACK)
        for side, u in (('L', 0.3), ('R', -0.3)):
            e = sphere(f'{self.name}_eye{side}', r * 0.095, self.surf(u, 0.12, r * 0.012), ink_m, scale=(1, 0.45, 1.25))
            e.parent = self.root; self.face['eye' + side] = e
            b = tube(f'{self.name}_brow{side}', [self.surf(u - 0.12, 0.34, 0.004), self.surf(u + 0.12, 0.34, 0.004)], r * 0.022, ink_m, self.root)
            self.face['brow' + side] = b
        self.face['mouth'] = tube(f'{self.name}_mouth', [self.surf(-0.18, -0.3, 0.004), self.surf(0, -0.36, 0.004), self.surf(0.18, -0.3, 0.004)], r * 0.032, ink_m, self.root)
        self.expr('neutral')

    def expr(self, kind='neutral'):
        """Mouth + brows: neutral, smile, grin, laugh, sad, worried, angry, proud, squint."""
        r = self.r; M = {
            'neutral': ((-0.17, -0.33), (0, -0.35), (0.17, -0.33), 0.0, 0.0),
            'smile':   ((-0.22, -0.26), (0, -0.4), (0.22, -0.26), 0.0, 0.02),
            'proud':   ((-0.2, -0.28), (0, -0.37), (0.2, -0.28), 0.0, 0.04),
            'grin':    ((-0.3, -0.22), (0, -0.42), (0.3, -0.22), -0.06, 0.0),
            'laugh':   ((-0.26, -0.22), (0, -0.5), (0.26, -0.22), 0.06, 0.05),
            'sad':     ((-0.18, -0.4), (0, -0.33), (0.18, -0.4), 0.08, -0.06),
            'worried': ((-0.16, -0.38), (0, -0.34), (0.16, -0.38), 0.1, -0.02),
            'angry':   ((-0.17, -0.36), (0, -0.33), (0.17, -0.36), -0.12, -0.04),
            'squint':  ((-0.17, -0.36), (0, -0.33), (0.17, -0.36), -0.04, -0.06),
        }[kind]
        a, b, c, tilt, lift = M
        set_tube(self.face['mouth'], [self.surf(*a, 0.004), self.surf(*b, 0.004), self.surf(*c, 0.004)])
        for side, u in (('L', 0.3), ('R', -0.3)):
            s = 1 if side == 'L' else -1
            inner, outer = u - s * 0.12, u + s * 0.12
            set_tube(self.face['brow' + side], [self.surf(inner, 0.34 + lift + tilt, 0.004), self.surf(outer, 0.34 + lift - tilt * 0.4, 0.004)])
        sq = kind == 'squint'
        for side in 'LR':
            self.face['eye' + side].scale = (1.4, 0.45, 0.25) if sq else (1, 0.45, 1.25)
        self.mood = kind

    def _extras(self, look, t):
        n, r = self.name, self.r
        if look.get('moustache'):
            # bushy handlebar moustache: one thick curved stroke on the face surface, tips curling up
            mm = toon(n + '_moustache', look['moustache'])
            pts = [self.surf(u, v, r * 0.03) for u, v in [(-0.36, -0.06), (-0.27, -0.19), (-0.12, -0.2), (0.0, -0.15), (0.12, -0.2), (0.27, -0.19), (0.36, -0.06)]]
            mu = tube(n + '_must', pts, r * 0.075, mm, self.root)
            mu.data.bevel_resolution = 6
        if look.get('hair'):
            hm = toon(n + '_hair', look['hair'])
            hr = sphere(n + '_hair', r * 1.04, (0, r * 0.12, self.head_z + r * 0.3), hm, scale=(1.0, 0.98, 0.75))   # covers the crown; hairline above the brows
            hr.rotation_euler = (rad(-14), 0, 0); hr.parent = self.root; outline(hr, t * 0.8)
        if look.get('chain'):
            cm = pbr(n + '_gold', rgb=look['chain'], rough=0.25, metal=1.0)
            bm = bmesh.new(); bmesh.ops.create_circle(bm, segments=40, radius=1)
            ch = tube(n + '_chain', [(math.sin(a) * self.tw * 0.36, -self.td * 0.52 - 0.004, self.torso_top - 0.02 - math.cos(a) * 0.12 * self.h)
                                     for a in [-1.3, -0.8, -0.3, 0.3, 0.8, 1.3]], 0.008 * self.h, cm, self.root)
            bm.free()
            md = cyl(n + '_medal', 0.03 * self.h, 0.03 * self.h, 0.01, (0, -self.td * 0.55, self.torso_top - 0.15 * self.h), cm, rot=(rad(90), 0, 0)); md.parent = self.root
        if look.get('hat'):
            hm = toon(n + '_hat', look['hat'])
            hat = sphere(n + '_hat', r * 1.04, (0, 0, self.head_z + r * 0.12), hm, scale=(1, 1, 0.72)); hat.parent = self.root; outline(hat, t * 0.8)
            bob = sphere(n + '_bob', r * 0.2, (0, 0, self.head_z + r * 0.86), hm); bob.parent = self.root
        if look.get('glasses'):
            gm = toon('limb', BLACK)
            for u in (0.3, -0.3):
                bm = bmesh.new(); bmesh.ops.create_circle(bm, segments=24, radius=r * 0.15)
                g = tube(f'{n}_gl{u}', [self.surf(u + r * 0 + 0.15 * math.cos(a), 0.12 + 0.15 * math.sin(a), 0.012) for a in [i * math.pi / 6 for i in range(13)]], r * 0.018, gm, self.root)
                bm.free()
        if look.get('scarf'):
            sm = toon(n + '_scarf', look['scarf'])
            sc = cyl(n + '_scarf', self.tw * 0.62, self.tw * 0.55, 0.05 * self.h, (0, 0, self.torso_top - 0.01), sm); sc.parent = self.root; outline(sc, t * 0.7)
        if look.get('beard'):
            bmat = toon(n + '_beard', look['beard'])
            bd = sphere(n + '_beard', r * 0.42, self.surf(0, -0.5, -r * 0.12), bmat, scale=(1.2, 0.6, 0.9)); bd.parent = self.root; outline(bd, t * 0.7)
            self.face['mouth'].hide_render = True

    def pose(self, armL=None, armR=None, legL=None, legR=None, lean=0.0):
        """Limbs from joint targets in root space. arm = (elbow, hand); leg = (knee, foot). None = relaxed default."""
        h, tw = self.h, self.tw
        sh = {'L': Vector((tw * 0.48, 0, self.torso_top - 0.035 * h)), 'R': Vector((-tw * 0.48, 0, self.torso_top - 0.035 * h))}
        hp = {'L': Vector((tw * 0.2, 0, self.hip_z + 0.03)), 'R': Vector((-tw * 0.2, 0, self.hip_z + 0.03))}
        dflt_arm = {s: (sh[s] + Vector((sx * 0.07 * h, 0, -0.14 * h)), sh[s] + Vector((sx * 0.1 * h, -0.02, -0.29 * h))) for s, sx in (('L', 1), ('R', -1))}
        dflt_leg = {s: (hp[s] + Vector((sx * 0.012 * h, 0, -self.hip_z / 2)), Vector((hp[s].x + sx * 0.03 * h, 0, 0.012 * h))) for s, sx in (('L', 1), ('R', -1))}
        for s, a, l in (('L', armL, legL), ('R', armR, legR)):
            e, hnd = [Vector(v) for v in (a or dflt_arm[s])]
            k, f = [Vector(v) for v in (l or dflt_leg[s])]
            set_tube(self.limb['arm' + s], [sh[s], e, hnd]); self.limb['hand' + s].location = hnd
            set_tube(self.limb['leg' + s], [hp[s], k, f + Vector((0, 0, 0.01 * h))])
            self.limb['shoe' + s].location = f + Vector((0, -0.02 * h, 0.012 * h * 0.7)); self.limb['shoe' + s].rotation_euler = (0, 0, 0)
        return self

    def key(self, frame):
        """Keyframe the current pose, face and placement at a frame (call after place/pose/expr)."""
        self.root.keyframe_insert('location', frame=frame); self.root.keyframe_insert('rotation_euler', frame=frame)
        for o in list(self.limb.values()) + list(self.face.values()):
            if o.type == 'CURVE':
                for i, p in enumerate(o.data.splines[0].points):
                    o.data.keyframe_insert(f'splines[0].points[{i}].co', frame=frame)
            else:
                o.keyframe_insert('location', frame=frame); o.keyframe_insert('scale', frame=frame)
        return self

    def place(self, loc, rot_z=0.0):
        self.root.location = loc; self.root.rotation_euler = (0, 0, rot_z); return self

LOOKS = [dict(hat=(0.7, 0.18, 0.15)), dict(glasses=True), dict(scarf=(0.75, 0.6, 0.2)), dict(beard=(0.4, 0.28, 0.18)), dict(hat=(0.2, 0.35, 0.6), scarf=(0.6, 0.1, 0.1))]

def villager(i, seed=0):
    rnd = random.Random(i * 31 + seed)
    look = LOOKS[i % len(LOOKS)]
    return Toon(f'villager{i}', h=rnd.uniform(1.45, 1.8), body=VILLAGER_COATS[i % len(VILLAGER_COATS)], **look)

def ridged(x, y, scale=1400, oct=5):
    v, amp, f, tot = 0.0, 1.0, 1.0, 0.0
    for k in range(oct):
        r = 1 - abs(noise.noise(Vector((x * f / scale, y * f / scale, 3.1 + k))))
        v += r * r * amp; tot += amp; amp *= 0.5; f *= 2.05
    return v / tot

# ---------------------------------------------------------------- world presets (height fields for set_ground); make new ones freely
def alpine_valley(K=0.36, floor=250.0):
    """The reference video's valley along X: flat floor |y|<floor, steep concave south wall (-Y), gentler north slope (+Y),
    ridged peaks beyond. K scales the whole world (0.36 = compact, readable cartoon valley)."""
    def raw(x, y):
        n = noise.fractal(Vector((x / 900, y / 900, 0.3)), 0.55, 2.1, 5) * 110
        if y < -floor:
            s = -y - floor; base = 1080 * min(s / 1300, 1.0) ** 1.3 + max(0.0, s - 1300) * 0.25
            base += max(0.0, min(1.0, (s - 900) / 1800)) * 1700 * ridged(x, y)
        elif y > floor:
            s = y - floor; base = 920 * (1 - math.exp(-s / 520)) ** 1.25
            base += max(0.0, min(1.0, (s - 1100) / 2000)) * 1900 * ridged(x, y)
        else:
            base = 0.0
        fade = min(1.0, abs(abs(y) - floor) / 300) if abs(y) > floor else 0.0
        small = noise.fractal(Vector((x / 60, y / 60, 1.7)), 0.5, 2.0, 3) * 4
        return base + n * fade + small * (0.3 + fade)
    return lambda x, y: K * raw(x / K, y / K)

def rolling_hills(amp=18.0, scale=160.0, flat_r=60.0, centre=(0.0, 0.0)):
    """Soft green-country hills with a flat town site of radius flat_r round centre."""
    def f(x, y):
        d = math.hypot(x - centre[0], y - centre[1]); w = min(1.0, max(0.0, (d - flat_r) / (flat_r * 1.5)))
        return w * amp * (noise.fractal(Vector((x / scale, y / scale, 2.0)), 0.5, 2.0, 4) + 0.6)
    return f

def coast(cliff_h=30.0, shore_y=0.0, slope=0.08, scale=120.0):
    """Land at y > shore_y rising inland, a sea cliff at the shore, sea floor below 0 (add a water plane at z=0)."""
    def f(x, y):
        wob = noise.noise(Vector((x / scale, 0.5, 7.0))) * 12
        s = y - shore_y - wob
        if s < 0: return -6.0 + s * 0.05
        return min(cliff_h, s * 3.0) + s * slope + noise.fractal(Vector((x / scale, y / scale, 4.0)), 0.5, 2.0, 3) * 2.5
    return f

def dunes(amp=9.0, wave=70.0, angle=0.6):
    """Wind-rippled desert dunes (use a sand pbr / snow=0 on terrain)."""
    ca, sa = math.cos(angle), math.sin(angle)
    def f(x, y):
        u = x * ca + y * sa; v = -x * sa + y * ca
        return amp * (0.5 + 0.5 * math.sin(u / wave * math.tau + noise.noise(Vector((u / 300, v / 300, 1.0))) * 3)) ** 1.6 \
            + noise.fractal(Vector((x / 400, y / 400, 9.0)), 0.5, 2.0, 3) * amp
    return f

# ---------------------------------------------------------------- characters: any cast from one Toon class
def character(name, h=1.7, body=(0.4, 0.4, 0.4), **look):
    """New character from scratch. h = height (m, head is ~0.41 h), body = torso rgb. look options:
    belly (1.0 = normal width), hair=rgb, hat=rgb, glasses=True, scarf=rgb, beard=rgb, moustache=rgb, chain=rgb (gold chain + medal),
    sash=True (tricolour sash), grin=True. Then .pose(...), .expr('smile'|'sad'|...), .place(loc, rot_z), .key(frame)."""
    return Toon(name, h=h, body=body, **look)

EXAMPLE_CAST = {    # the reference video's leads: copy the pattern (one silhouette detail + one colour each)
    'mayor': dict(h=1.55, body=(0.07, 0.11, 0.26), belly=1.25, moustache=(0.38, 0.38, 0.38), sash=True),
    'rival': dict(h=1.95, body=(0.98, 0.42, 0.04), belly=0.9, hair=(0.03, 0.03, 0.03), chain=(0.95, 0.72, 0.15), grin=True),
}


def terrain(size_x=4600, y0=-1300, y1=1500, step=8, mat=None, name='Terrain'):
    """Ground mesh of the active height field (set_ground) over x in +-size_x/2, y0..y1. Default: snowy rock."""
    nx, ny = int(size_x / step), int((y1 - y0) / step)
    bm = bmesh.new()
    vs = []
    for j in range(ny + 1):
        y = y0 + j * step
        row = []
        for i in range(nx + 1):
            x = -size_x / 2 + i * step
            row.append(bm.verts.new((x, y, height(x, y))))
        vs.append(row)
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    o = mesh_obj(name, bm, mat or pbr('ground', 'aerial_rocks_02', scale=12, rough=0.9, snow=0.75, snow_scale=25, tint=(0.75, 0.75, 0.8)), smooth=True)
    return o

def peaks(step=45, inner=(-2270, 2270, -1270, 1470), outer=(-7000, 7000, -5500, 7000), mat=None):
    """Far mountains all round the valley: a coarse ring of the same height field (sunk under the near terrain)."""
    bm = bmesh.new(); X0, X1, Y0, Y1 = outer
    nx, ny = int((X1 - X0) / step), int((Y1 - Y0) / step); vs = []
    for j in range(ny + 1):
        y = Y0 + j * step; row = []
        for i in range(nx + 1):
            x = X0 + i * step; z = height(x, y)
            if inner[0] < x < inner[1] and inner[2] < y < inner[3]: z -= 25     # sunk under the near terrain
            row.append(bm.verts.new((x, y, z)))
        vs.append(row)
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    return [mesh_obj('FarMountains', bm, mat or pbr('peak', 'rock_face_03', scale=60, rough=0.9, snow=1.3, snow_scale=80, tint=(0.8, 0.82, 0.9)), smooth=True)]

def pine_proto():
    """One stylised pine: stacked cones + snow caps. Hidden; used as a particle instance."""
    col = bpy.data.collections.new('PineProto'); bpy.context.scene.collection.children.link(col)
    lay = bpy.context.view_layer.layer_collection.children['PineProto']; lay.exclude = False
    needles = pbr('pine', rgb=(0.07, 0.2, 0.12), rough=0.85); snowm = pbr('snowcap', rgb=(0.93, 0.95, 1.0), rough=0.6)
    trunk = cyl('pine_trunk', 0.35, 0.25, 3, (0, 0, 1.5), pbr('bark', 'pine_bark' if os.path.exists(os.path.join(A, 'pine_bark_diff.jpg')) else None, rgb=(0.25, 0.16, 0.1)), seg=8)
    parts = [trunk]
    for i, (r, z) in enumerate([(3.2, 3), (2.6, 6), (2.0, 8.8), (1.3, 11.2)]):
        c = cyl(f'pine_c{i}', r, 0, 4.2, (0, 0, z + 2), needles, seg=10, smooth=False); parts.append(c)
        s = cyl(f'pine_s{i}', r * 0.5, 0, 1.6, (0, 0, z + 3.6), snowm, seg=10, smooth=False); parts.append(s)
    for p in parts:
        bpy.context.scene.collection.objects.unlink(p); col.objects.link(p)
        # whole-collection hair instances with rotation_mode GLOB_Z point local +X up: build the tree along +X so it stands
        # upright (particles ignore the object's own rotation, so turn the mesh itself)
        x, y, z = p.location; p.location = (z, y, -x); p.data.transform(Matrix.Rotation(math.pi / 2, 4, 'Y'))
    return col

def forest(terrain_obj, count=45000, seed=3, zmin=6, zmax=330, keep_out=()):
    """Scatter pines on the valley walls (not on the floor or the village), as particle instances."""
    col = pine_proto()
    me = terrain_obj.data
    vg = terrain_obj.vertex_groups.new(name='trees')
    rnd = random.Random(seed)
    w = []
    for v in me.vertices:
        z = v.co.z; nz = v.normal.z
        ok = zmin < z < zmax and nz > 0.55 and all((Vector((v.co.x, v.co.y)) - Vector(c)).length > r for c, r in keep_out)
        dens = noise.fractal(Vector((v.co.x / 300, v.co.y / 300, 4.2)), 0.5, 2, 3)
        if ok and dens > -0.1: vg.add([v.index], 1.0, 'REPLACE')
    ps = terrain_obj.modifiers.new('forest', 'PARTICLE_SYSTEM').particle_system
    st = ps.settings; st.type = 'HAIR'; st.use_advanced_hair = True; st.count = count; st.hair_length = 1.0
    st.render_type = 'COLLECTION'; st.instance_collection = col; st.use_whole_collection = True; st.use_collection_pick_random = False   # whole tree per particle (one part each read as confetti)
    st.particle_size = 1.5; st.size_random = 0.5; st.use_rotations = True; st.rotation_mode = 'GLOB_Z'; st.phase_factor_random = 2.0
    st.emit_from = 'FACE'; st.use_emit_random = True
    ps.vertex_group_density = 'trees'; ps.seed = seed
    for o in col.objects: o.hide_render = False
    # hide the prototype itself from render (it sits at the origin)
    bpy.context.view_layer.layer_collection.children['PineProto'].exclude = True
    return ps

# ---------------------------------------------------------------- village + town
def house(name, w, d, h, loc, rot, wall, roof, snowy=True, windows_lit=True, door_rgb=(0.35, 0.2, 0.1)):
    """Stone or plaster house with pitched roof, snow on the roof, chimney, windows and a door. Foundation sinks into the ground."""
    x, y, z = loc; parts = []
    base = box(name + '_walls', (w, d, h + 2), (0, 0, h / 2 - 1), wall); parts.append(base)
    pitch = 0.55 * w
    bm = bmesh.new()
    ov = 0.45
    pts = [(-w / 2 - ov, -d / 2 - ov, h), (w / 2 + ov, -d / 2 - ov, h), (0, -d / 2 - ov, h + pitch), (-w / 2 - ov, d / 2 + ov, h), (w / 2 + ov, d / 2 + ov, h), (0, d / 2 + ov, h + pitch)]
    vv = [bm.verts.new(p) for p in pts]
    for f in [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (0, 2, 5, 3)]: bm.faces.new([vv[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    r = mesh_obj(name + '_roof', bm, roof); sol = r.modifiers.new('t', 'SOLIDIFY'); sol.thickness = 0.25; parts.append(r)
    if snowy:
        bm = bmesh.new(); vv = [bm.verts.new((p[0] * 1.0, p[1], p[2] + 0.3)) for p in pts]
        for f in [(0, 3, 4, 1), (1, 4, 5, 2), (0, 2, 5, 3)]: bm.faces.new([vv[i] for i in f])
        s = mesh_obj(name + '_snow', bm, pbr('snowroof', rgb=(0.93, 0.95, 1.0), rough=0.55)); s.modifiers.new('t', 'SOLIDIFY').thickness = 0.28
        sub = s.modifiers.new('s', 'SUBSURF'); sub.levels = 1; parts.append(s)
    ch = box(name + '_chim', (0.7, 0.7, 2.2), (w * 0.25, d * 0.15, h + pitch * 0.6), wall); parts.append(ch)
    win = glow('window_lit', (1.0, 0.62, 0.25), 9.0) if windows_lit else pbr('window_dark', rgb=(0.05, 0.07, 0.1), rough=0.1)
    frame = pbr('frame', rgb=(0.25, 0.16, 0.1), rough=0.8)
    for fl in range(max(1, int(h / 3.2))):
        for k in range(max(1, int(w / 3))):
            wx = -w / 2 + (k + 0.5) * w / max(1, int(w / 3))
            if fl == 0 and k == 0 and w > 4: continue
            zz = 1.9 + fl * 3.0
            parts.append(box(f'{name}_w{fl}{k}', (0.9, 0.12, 1.2), (wx, -d / 2 - 0.02, zz), win))
            parts.append(box(f'{name}_wf{fl}{k}', (1.15, 0.1, 1.45), (wx, -d / 2 + 0.02, zz), frame))
            parts.append(box(f'{name}_ws{fl}{k}', (1.2, 0.35, 0.12), (wx, -d / 2 - 0.1, zz - 0.72), pbr('snowroof', rgb=(0.93, 0.95, 1.0))))
    parts.append(box(name + '_door', (1.1, 0.15, 2.1), (-w / 2 + 1.2 if w > 4 else 0, -d / 2 - 0.03, 1.05), pbr('door', 'coated_pine', rgb=door_rgb, scale=2, tint=door_rgb)))
    root = bpy.data.objects.new(name, None); link(root)
    for p in parts: p.parent = root
    root.location = (x, y, z); root.rotation_euler = (0, 0, rot)
    return root

def church(loc, rot=0.0):
    x, y, z = loc; stone = pbr('church_stone', 'old_stone_wall', scale=3, rough=0.85, tint=(0.95, 0.92, 0.88))
    slate = pbr('slate', 'grey_roof_tiles', scale=2.5, rough=0.7, tint=(0.75, 0.78, 0.85))
    root = house('church_nave', 9, 16, 8, loc, rot, stone, slate)
    tw = 4.6; th = 22
    parts = [box('tower', (tw, tw, th + 2), (0, 9.5, th / 2 - 1), stone)]
    for k, (dx, dy, rz) in enumerate([(0, -tw / 2, 0), (0, tw / 2, 0), (tw / 2, 0, math.pi / 2), (-tw / 2, 0, math.pi / 2)]):
        parts.append(box(f'belfry{k}', (1.4, 0.3, 2.6), (dx * 1.01, 9.5 + dy * 1.01, th - 3), pbr('belfry_dark', rgb=(0.04, 0.04, 0.05)), rot=(0, 0, rz)))
    bell = cyl('bell', 0.55, 0.35, 0.9, (0, 9.5, th - 3.2), pbr('bronze', rgb=(0.7, 0.45, 0.15), rough=0.3, metal=1.0)); parts.append(bell)
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=tw * 0.82, radius2=0, depth=6)
    sp = mesh_obj('spire', bm, slate); sp.location = (0, 9.5, th + 3); sp.rotation_euler = (0, 0, math.pi / 4); parts.append(sp)
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=tw * 0.86, radius2=0, depth=3.2)
    sps = mesh_obj('spire_snow', bm, pbr('snowroof', rgb=(0.93, 0.95, 1.0))); sps.location = (0, 9.5, th + 1.65); sps.rotation_euler = (0, 0, math.pi / 4); parts.append(sps)
    cl = cyl('clock', 1.0, 1.0, 0.1, (0, 9.5 - tw / 2 - 0.06, th - 7), pbr('clockface', rgb=(0.92, 0.9, 0.8), rough=0.4), rot=(rad(90), 0, 0)); parts.append(cl)
    for p in parts: p.parent = root
    return root

def fountain(loc):
    x, y, z = loc; st = pbr('fountain', 'castle_wall_slates', scale=1.2, rough=0.8)
    root = bpy.data.objects.new('fountain', None); link(root); root.location = loc
    a = cyl('f_basin', 2.4, 2.4, 0.9, (0, 0, 0.45), st, seg=24); b = cyl('f_in', 2.1, 2.1, 0.92, (0, 0, 0.5), pbr('ice', rgb=(0.75, 0.85, 0.95), rough=0.1), seg=24)
    c = cyl('f_col', 0.35, 0.3, 2.4, (0, 0, 1.2), st, seg=16); d = cyl('f_top', 0.9, 0.5, 0.35, (0, 0, 2.4), st, seg=16)
    for p in (a, b, c, d): p.parent = root
    for k in range(10):
        ang = k / 10 * math.tau
        ic = cyl(f'icicle{k}', 0.06, 0.0, 0.5, (math.cos(ang) * 0.85, math.sin(ang) * 0.85, 2.05), pbr('ice', rgb=(0.75, 0.85, 0.95)), seg=6, rot=(math.pi, 0, 0)); ic.parent = root
    return root

def village(center=(0.0, 0.0), seed=11, n=46):
    """The mayor's village on the valley floor at the foot of the south wall: houses round a cobbled square, church, fountain."""
    rnd = random.Random(seed); cx, cy = center
    walls = [pbr('stone_a', 'old_stone_wall', scale=3, rough=0.85), pbr('plaster_a', 'plastered_wall_02', scale=3, rough=0.9, tint=(0.95, 0.9, 0.8)),
             pbr('stone_b', 'castle_wall_slates', scale=2.5, rough=0.85, tint=(0.9, 0.88, 0.85))]
    slate = pbr('slate', 'grey_roof_tiles', scale=2.5, rough=0.7, tint=(0.75, 0.78, 0.85))
    sq = cyl('square', 24, 24, 0.4, (cx, cy, height(cx, cy) + 0.05), pbr('cobbles', 'cobblestone_floor_01', scale=2.0, rough=0.8, snow=0.25, snow_scale=1), seg=40)
    church((cx + 14, cy - 34, height(cx + 14, cy - 34) - 0.3), rot=0.0)
    fountain((cx, cy, height(cx, cy) + 0.25))
    placed = [(cx, cy, 30), (cx + 14, cy - 30, 16)]
    houses = []
    tries = 0
    while len(houses) < n and tries < 4000:
        tries += 1
        ang = rnd.uniform(0, math.tau); rr = rnd.uniform(30, 95)
        x, y = cx + math.cos(ang) * rr * 1.6, cy + math.sin(ang) * rr * 0.62
        w, d = rnd.uniform(6, 10), rnd.uniform(6, 9)
        if any((Vector((x, y)) - Vector((px, py))).length < (pr + max(w, d) * 0.7) for px, py, pr in placed): continue
        placed.append((x, y, max(w, d) * 0.6))
        face = math.atan2(cy - y, cx - x) + math.pi / 2 + rnd.uniform(-0.2, 0.2)   # front door towards the square
        zmin = min(height(x + dx, y + dy) for dx in (-w / 2, w / 2) for dy in (-d / 2, d / 2))
        houses.append(house(f'house{len(houses)}', w, d, rnd.choice([6, 6.5, 9, 9.5]), (x, y, zmin - 0.4), face, rnd.choice(walls), slate,
                            windows_lit=rnd.random() < 0.6))
    return houses

def sunny_town(center=(0.0, 0.0), seed=5, n=72):
    """The rival's bright town on the sunny north slope: big saturated pastel houses with terracotta roofs facing the valley,
    stepped up the slope, plus a tall bell tower with an orange roof. Readable from the mirror ledge (the 'city' across the valley)."""
    rnd = random.Random(seed); cx, cy = center
    pastel = [(1.0, 0.78, 0.45), (1.0, 0.6, 0.5), (0.98, 0.92, 0.6), (0.7, 0.9, 0.75), (1.0, 0.72, 0.75), (0.75, 0.85, 1.0)]
    terra = pbr('terracotta', 'clay_roof_tiles', scale=2.5, rough=0.7, tint=(1.0, 0.75, 0.6))
    out, placed = [], []
    tries = 0
    while len(out) < n and tries < 3000:
        tries += 1
        x = cx + rnd.uniform(-120, 120); y = cy + rnd.uniform(-20, 70)
        w, d = rnd.uniform(9, 14), rnd.uniform(8, 11)
        if any((Vector((x, y)) - Vector(p)).length < max(w, d) * 0.95 for p in placed): continue
        placed.append((x, y))
        zmin = min(height(x + dx, y + dy) for dx in (-w / 2, w / 2) for dy in (-d / 2, d / 2))
        k = len(out)
        out.append(house(f'thouse{k}', w, d, rnd.choice([8, 9.5, 12, 14]), (x, y, zmin - 0.4), rnd.uniform(-0.25, 0.25),
                         pbr(f'pastel{k % 6}', 'plastered_wall_02', scale=3, rough=0.9, tint=pastel[k % 6]), terra, snowy=False, windows_lit=False))
    # campanile: the rival town's landmark
    tx, ty = cx - 10, cy + 10; tz = height(tx, ty) - 1
    stone = pbr('campanile', 'plastered_wall_02', scale=3, rough=0.85, tint=(1.0, 0.86, 0.62))
    t = box('campanile', (7, 7, 40), (tx, ty, tz + 20), stone); out.append(t)
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=5.6, radius2=0, depth=9)
    r = mesh_obj('campanile_roof', bm, terra); r.location = (tx, ty, tz + 44.5); r.rotation_euler = (0, 0, math.pi / 4); out.append(r)
    for k, (dx, dy) in enumerate([(0, -3.52), (0, 3.52), (3.52, 0), (-3.52, 0)]):
        out.append(box(f'camp_open{k}', (2.2 if dy else 0.2, 0.2 if dy else 2.2, 4), (tx + dx, ty + dy, tz + 36), pbr('belfry_dark', rgb=(0.04, 0.04, 0.05))))
    return out

PIVOT_H = 5.6

def mirror(loc=(0.0, 0.0, 0.0), rot_z=math.pi, tilt=rad(20)):
    """One flat polished steel mirror, 8 m wide and 5 m tall, on a steel A-frame behind it, with a motor and a control box.
    Root at the slab centre; the mirror faces local -Y (north once rot_z=pi). tilt>0 turns the face down towards the village."""
    x, y, z = loc
    steel = pbr('frame_steel', 'metal_plate', scale=1.5, rough=0.45, metal=0.9, tint=(0.55, 0.57, 0.6))
    root = bpy.data.objects.new('Mirror', None); link(root); root.location = (x, y, z); root.rotation_euler = (0, 0, rot_z)
    pivot = bpy.data.objects.new('MirrorPivot', None); link(pivot); pivot.parent = root; pivot.location = (0, 0, PIVOT_H); pivot.rotation_euler = (tilt, 0, 0)
    panel = box('mirror_panel', (8, 0.08, 5), (0, -0.57, 0), steel_mirror()); panel.parent = pivot
    back = box('mirror_back', (8.3, 0.25, 5.3), (0, -0.39, 0), steel, bevel=0.05); back.parent = pivot
    for k, (sx, sz, lx, lz) in enumerate([(8.5, 0.32, 0, 2.6), (8.5, 0.32, 0, -2.6), (0.32, 5.5, 4.1, 0), (0.32, 5.5, -4.1, 0)]):
        b = box(f'mirror_border{k}', (sx, 0.34, sz), (lx, -0.59, lz), steel, bevel=0.04); b.parent = pivot
    for k in range(5):
        b = box(f'mirror_rib{k}', (0.18, 0.4, 5.2), (-3.6 + k * 1.8, -0.15, 0), steel); b.parent = pivot
    for k in range(3):
        b = box(f'mirror_rail{k}', (8.2, 0.4, 0.16), (0, -0.15, -2.3 + k * 2.3), steel); b.parent = pivot
    hub = cyl('hub', 0.3, 0.3, 2.0, (0, 0.05, 0), steel, seg=24, rot=(0, rad(90), 0)); hub.parent = pivot
    gl, glnt = _nt('MirrorGlint'); gl.blend_method = 'BLEND' if hasattr(gl, 'blend_method') else None
    glnt.nodes.clear(); go = glnt.nodes.new('ShaderNodeOutputMaterial'); gt = glnt.nodes.new('ShaderNodeBsdfTransparent'); ge = glnt.nodes.new('ShaderNodeEmission')
    ge.inputs['Color'].default_value = (1, 1, 1, 1); ge.inputs['Strength'].default_value = gain() * 1.2
    gm = glnt.nodes.new('ShaderNodeMixShader'); gm.inputs['Fac'].default_value = 0.035
    glnt.links.new(gt.outputs[0], gm.inputs[1]); glnt.links.new(ge.outputs[0], gm.inputs[2]); glnt.links.new(gm.outputs[0], go.inputs['Surface'])
    for k, (w, off) in enumerate([(0.35, -1.2), (0.14, -0.45)]):
        g = box(f'glint{k}', (w, 0.005, 6.2), (off, -0.62, 0), gl, rot=(0, rad(-32), 0)); g.parent = pivot
        g.visible_shadow = False
        bm_cut = g.modifiers.new('cut', 'BOOLEAN') if False else None
    parts = [cyl('axle', 0.16, 0.16, 3.2, (0, 0, PIVOT_H), steel, seg=20, rot=(0, rad(90), 0)),
             box('slab', (5.2, 6.0, 0.5), (0, 1.6, 0.0), pbr('concrete', 'brushed_concrete', scale=1.5))]
    # A-frame: two legs per side from the axle ends down and back to the slab (clear of the tilted panel)
    for sx in (-1, 1):
        for top_y, foot_y in ((0.1, 1.7), (0.0, 4.2)):
            a = Vector((sx * 1.5, top_y, PIVOT_H)); b = Vector((sx * 2.0, foot_y, 0.2)); v = b - a
            leg = box(f'leg{sx}{foot_y}', (0.26, 0.26, v.length), (a + b) / 2, steel, bevel=0.03)
            leg.rotation_euler = Vector((0, 0, 1)).rotation_difference(v.normalized()).to_euler(); parts.append(leg)
        parts.append(box(f'brace{sx}', (0.18, 2.7, 0.18), (sx * 1.9, 2.25, 1.7), steel))
    parts += [box('motor', (0.6, 0.7, 0.7), (1.95, 0.25, PIVOT_H), pbr('motor_grey', rgb=(0.35, 0.37, 0.4), rough=0.5, metal=0.6), bevel=0.05),
              box('ctrl_box', (0.9, 0.5, 1.2), (3.2, 2.6, 0.85), pbr('ctrl_grey', rgb=(0.55, 0.57, 0.6), rough=0.5, metal=0.3), bevel=0.04),
              box('ctrl_leg', (0.12, 0.12, 1.0), (3.2, 2.6, 0.2), steel)]
    led = sphere('ctrl_led', 0.06, (3.2, 2.34, 1.15), glow('led_green', (0.2, 1.0, 0.3), 6)); parts.append(led)
    parts.append(tube('motor_cable', [(1.95, 0.4, PIVOT_H - 0.35), (2.6, 1.6, 1.8), (3.2, 2.6, 1.45)], 0.03, pbr('cable', rgb=(0.05, 0.05, 0.05), rough=0.5)))
    for k, (dx, dy) in enumerate([(-2.3, -1.1), (2.3, -1.1), (-2.3, 4.3), (2.3, 4.3)]):
        parts.append(cyl(f'anchor{k}', 0.05, 0.05, 0.09, (dx, dy, 0.295), pbr('bolt_steel', rgb=(0.6, 0.62, 0.66), rough=0.3, metal=1.0), seg=6, smooth=False))
    for p in parts: p.parent = root
    # the steel sign with the number 40 on its own post at the front of the slab (the only writing allowed)
    parts2 = [box('sign_post', (0.08, 0.08, 1.0), (-1.0, -1.6, 0.5), steel),
              box('plate40', (1.1, 0.04, 0.55), (-1.0, -1.66, 1.05), pbr('plate', rgb=(0.75, 0.77, 0.8), rough=0.35, metal=0.8))]
    for p in parts2: p.parent = root
    txt = bpy.data.curves.new('num40', 'FONT'); txt.body = '40'; txt.align_x = 'CENTER'; txt.align_y = 'CENTER'; txt.size = 0.42; txt.extrude = 0.01
    t = bpy.data.objects.new('num40', txt); link(t); t.data.materials.append(toon('limb', BLACK)); t.parent = root
    t.location = (-1.0, -1.69, 1.05); t.rotation_euler = (rad(90), 0, 0)
    return root, pivot

def wrench(name='wrench'):
    m = pbr('wrench', rgb=(0.6, 0.62, 0.66), rough=0.3, metal=1.0)
    root = bpy.data.objects.new(name, None); link(root)
    h = box(name + '_h', (0.06, 0.03, 0.55), (0, 0, 0), m, bevel=0.01); h.parent = root
    j = cyl(name + '_j', 0.07, 0.07, 0.04, (0, 0, 0.3), m, rot=(rad(90), 0, 0)); j.parent = root
    return root

def village_shadow(sun_obj, centre=None, dist=150, size=420):
    """Shadow-only plane towards the sun from the village: invisible to camera, reflections and bounce light."""
    c = Vector((*(centre or (0.0, 0.0)), 0)); d = (sun_obj.rotation_euler.to_quaternion() @ Vector((0, 0, 1))).normalized()   # towards the sun
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=size / 2)
    o = mesh_obj("VillageShadow", bm); o.location = c + d * dist + Vector((0, 0, 25))
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    for a in ('visible_camera', 'visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_volume_scatter'):
        setattr(o, a, False)
    return o

def key_light(target, direction, dist=22, size=14, energy=14000, color=(1.0, 0.85, 0.66)):
    """Warm 'sun on the set' area light for the foreground (characters, ledge, props). It fades with distance,
    so the far valley keeps the physical sun's light and shadows."""
    d = bpy.data.lights.new('Key', 'AREA'); d.shape = 'DISK'; d.size = size; d.energy = energy * gain() ** 0 ; d.color = color
    o = bpy.data.objects.new('Key', d); link(o)
    o.location = Vector(target) + Vector(direction).normalized() * dist; aim(o, target)
    return o

def smooth_keys(ease='BEZIER'):
    """Eased motion everywhere (no linear pops)."""
    for a in bpy.data.actions:
        fcs = []
        for layer in getattr(a, 'layers', []):
            for st in layer.strips:
                for cb in getattr(st, 'channelbags', []): fcs += list(cb.fcurves)
        for fc in fcs:
            for k in fc.keyframe_points: k.interpolation = ease; k.easing = 'AUTO'

def anim_setup(frames, fps=12):
    """Keys and stills use 12 fps frame units (frames = round(len*12)); render_anim renders 24 real fps from them."""
    s = bpy.context.scene; s.render.fps = fps; s.frame_start = 1; s.frame_end = frames
    s.render.use_persistent_data = True
    return s

def stretch_keys(k=2):
    """Scale all keyframes, handles and frame-based F-curve modifiers in time by k (12 fps keys -> 24 fps)."""
    for a in bpy.data.actions:
        fcs = list(getattr(a, 'fcurves', []) or [])
        for layer in getattr(a, 'layers', []):
            for st in layer.strips:
                for cb in getattr(st, 'channelbags', []): fcs += list(cb.fcurves)
        for fc in fcs:
            for p in fc.keyframe_points:
                p.co.x *= k; p.handle_left.x *= k; p.handle_right.x *= k
            for m in fc.modifiers:
                if m.type == 'NOISE': m.scale *= k; m.offset *= k
                if hasattr(m, 'frame_start'): m.frame_start *= k; m.frame_end *= k
            fc.update()

def render_anim(outdir, prefix='f'):
    """Resumable: frames already on disk are skipped, and placeholders let several processes share one shot.
    Always writes f_####.jpg (what assemble.py reads). Lean light paths: toon shading needs few bounces."""
    s = bpy.context.scene; os.makedirs(outdir, exist_ok=True)
    s.render.filepath = os.path.join(outdir, 'f_')
    s.render.use_overwrite = False; s.render.use_placeholder = True
    s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('RTHREADS', '1'))
    if int(os.environ.get('FPS', '24')) == 24 and s.render.fps != 24:
        # 24 real fps: stretch every key (and handle) x2, so frame 2k = key frame k and every odd frame is a true in-between.
        # (Time remap frame_map_* is NOT honoured by animation renders in Blender 5.x.)
        stretch_keys(2); e = s.frame_end; s.render.fps = 24; s.frame_start = 2; s.frame_end = 2 * e + 1
    c = s.cycles; c.max_bounces = min(c.max_bounces, 4); c.diffuse_bounces = min(c.diffuse_bounces, 2); c.glossy_bounces = min(c.glossy_bounces, 2)
    c.transmission_bounces = min(c.transmission_bounces, 2); c.volume_bounces = 0; c.caustics_reflective = False; c.caustics_refractive = False
    c.use_adaptive_sampling = True; c.adaptive_threshold = max(c.adaptive_threshold, 0.04); c.adaptive_min_samples = 4
    bpy.ops.render.render(animation=True)


# ====================================================================================================
# LAND + MOTION A: rivers, bridges, roads, fences, small props, breath, walk/act helpers, camera keys
# ====================================================================================================

# ---------------------------------------------------------------- ground helpers
def ground_z(ter, x, y):
    """Exact terrain surface height (the mesh, not the analytic field) so feet and props sit on it."""
    ok, loc, n, i = ter.ray_cast(Vector((x, y, 3000)), Vector((0, 0, -1)))
    return loc.z if ok else height(x, y)

def carve_river(ter, y_c=56.0, depth=2.2, half=5.0):
    """Lower the terrain rows near y_c (call BEFORE lib.forest) to cut a shallow river bed along X."""
    for v in ter.data.vertices:
        d = abs(v.co.y - y_c)
        if d < half and abs(v.co.x) < 900:
            v.co.z -= depth * (1 - d / (half * 2.0))
    ter.data.update()

def water_mat():
    m, nt = _nt('RiverWater'); N, Ln = nt.nodes, nt.links
    p = N['Principled BSDF']; p.inputs['Base Color'].default_value = (0.03, 0.09, 0.12, 1)
    p.inputs['Roughness'].default_value = 0.04; p.inputs['IOR'].default_value = 1.33
    # broken ice sheets: noise mask mixes in white rough ice
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.09; nz.inputs['Detail'].default_value = 6
    Ln.new(tc.outputs['Object'], nz.inputs['Vector'])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.56; mr.inputs['From Max'].default_value = 0.6
    Ln.new(nz.outputs['Fac'], mr.inputs['Value'])
    mc = N.new('ShaderNodeMix'); mc.data_type = 'RGBA'; Ln.new(mr.outputs[0], mc.inputs['Factor'])
    mc.inputs[6].default_value = (0.03, 0.09, 0.12, 1); mc.inputs[7].default_value = (0.75, 0.82, 0.9, 1)
    Ln.new(mc.outputs[2], p.inputs['Base Color'])
    mrr = N.new('ShaderNodeMapRange'); mrr.inputs['To Min'].default_value = 0.03; mrr.inputs['To Max'].default_value = 0.5
    Ln.new(mr.outputs[0], mrr.inputs['Value']); Ln.new(mrr.outputs[0], p.inputs['Roughness'])
    wv = N.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 0.6; wv.inputs['Distortion'].default_value = 6
    Ln.new(tc.outputs['Object'], wv.inputs['Vector'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.08; Ln.new(wv.outputs['Fac'], bp.inputs['Height']); Ln.new(bp.outputs[0], p.inputs['Normal'])
    add_haze(N, Ln, p)
    return m

def river(y_c=56.0, width=17.0, z=-1.0, x0=-600, x1=600):
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=60, y_segments=4, size=0.5)
    bmesh.ops.scale(bm, vec=Vector((x1 - x0, width, 1)), verts=bm.verts)
    o = mesh_obj('river', bm, water_mat()); o.location = ((x0 + x1) / 2, y_c, z)
    return o

def bank_rocks(ter, y_c, half_w, x0, x1, n=70, seed=2):
    """Snow-capped boulders along both river banks (hide the water seam, add detail)."""
    rnd = random.Random(seed); rock = pbr('ledge_rock', 'rock_face_03', scale=6, rough=0.9, snow=1.1, snow_scale=3); out = []
    for k in range(n):
        side = rnd.choice((-1, 1)); x = rnd.uniform(x0, x1); y = y_c + side * (half_w + rnd.uniform(-1.2, 0.6))
        r = rnd.uniform(0.35, 1.0); z = ground_z(ter, x, y)
        o = sphere(f'brock{k}', r, (x, y, max(z, -1.0) - r * 0.3), rock, scale=(1.4, 1.0, 0.7), seg=12, ring=8)
        o.rotation_euler = (0, 0, rnd.uniform(0, 6.3)); o.modifiers.new('s', 'SUBSURF').levels = 1; out.append(o)
    return out

# ---------------------------------------------------------------- bridge + road_strip
class Bridge:
    """Humped stone road_strip bridge along Y over the river: one elliptical arch, stone parapets with snow caps."""
    def __init__(self, x=62.0, y_c=56.0, half_len=18.0, width=4.6, rise=1.5, base=0.14, arch_half=8.6, arch_crown=0.75, arch_spring=-2.4):
        self.x, self.y_c, self.hl, self.w, self.rise, self.base = x, y_c, half_len, width, rise, base
        self.ah, self.ac, self.asp = arch_half, arch_crown, arch_spring
        stone = pbr('bridge_stone', 'old_stone_wall', scale=2.2, rough=0.85, tint=(0.92, 0.9, 0.86))
        cobble = pbr('bridge_cobble', 'cobblestone_floor_01', scale=1.6, rough=0.8, snow=0.35, snow_scale=0.8)
        snowm = pbr('snowroof', rgb=(0.93, 0.95, 1.0), rough=0.55)
        n = 48; ys = [y_c - half_len + 2 * half_len * i / n for i in range(n + 1)]
        self.root = bpy.data.objects.new('bridge', None); link(self.root)
        body = self._strip('bridge_body', ys, -width / 2 - 0.5, width / 2 + 0.5, lambda y: self.deck(y) - 0.08, self.bottom, stone)
        top = self._strip('bridge_deck', ys, -width / 2, width / 2, lambda y: self.deck(y), lambda y: self.deck(y) - 0.1, cobble)
        for sx in (-1, 1):
            xa, xb = sorted((sx * (width / 2), sx * (width / 2 + 0.42)))
            self._strip(f'parapet{sx}', ys[3:-3], xa, xb, lambda y: self.deck(y) + 0.78, lambda y: self.deck(y) - 0.2, stone)
            self._strip(f'parapet_snow{sx}', ys[3:-3], xa - 0.03, xb + 0.03, lambda y: self.deck(y) + 0.9, lambda y: self.deck(y) + 0.78, snowm, sub=True)
        # end posts
        for sx in (-1, 1):
            for yy in (ys[3], ys[-4]):
                p = box(f'post{sx}{yy:.0f}', (0.6, 0.6, 2.2), (x + sx * (width / 2 + 0.21), yy, self.deck(yy) + 0.0), stone, bevel=0.04); p.parent = self.root
                c = box(f'postcap{sx}{yy:.0f}', (0.66, 0.66, 0.16), (x + sx * (width / 2 + 0.21), yy, self.deck(yy) + 1.16), snowm, bevel=0.06); c.parent = self.root
        # keystone ring round the arch (dressed voussoirs on both faces)
        for sx in (-1, 1):
            for k in range(15):
                t = -1 + 2 * k / 14; yy = y_c + t * arch_half * 0.985; zz = self.bottom(yy)
                v = box(f'vous{sx}{k}', (0.12, 0.7, 0.55), (x + sx * (width / 2 + 0.39), yy, zz + 0.2), pbr('vous', 'castle_wall_slates', scale=1.0, rough=0.8), bevel=0.02)
                ang = math.atan2(-(t) * (arch_crown - arch_spring) / max(1e-3, math.sqrt(max(1e-4, 1 - t * t))), arch_half)
                v.rotation_euler = (-ang, 0, 0); v.parent = self.root

    def deck(self, y):
        t = (y - self.y_c) / self.hl
        return self.base + self.rise * max(0.0, 1 - t * t)

    def bottom(self, y):
        t = (y - self.y_c) / self.ah
        if abs(t) < 1: return self.asp + (self.ac - self.asp) * math.sqrt(1 - t * t)
        return -2.8

    def _strip(self, name, ys, xa, xb, top, bot, mat, sub=False):
        bm = bmesh.new(); rows = []
        for y in ys:
            rows.append([bm.verts.new((self.x + xa, y, bot(y))), bm.verts.new((self.x + xb, y, bot(y))),
                         bm.verts.new((self.x + xb, y, top(y))), bm.verts.new((self.x + xa, y, top(y)))])
        for a, b in zip(rows, rows[1:]):
            for i in range(4):
                j = (i + 1) % 4; bm.faces.new((a[i], a[j], b[j], b[i]))
        bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        o = mesh_obj(name, bm, mat); o.parent = self.root
        if sub:
            s = o.modifiers.new('b', 'BEVEL'); s.width = 0.05; s.segments = 2
        return o

def road_strip(ter, pts, width=4.2, name='road_strip', lift=0.06):
    """Snowy cobbled road_strip ribbon draped on the terrain through pts [(x, y), ...]."""
    mat = pbr('road_cobble', 'cobblestone_floor_01', scale=1.6, rough=0.85, snow=0.3, snow_scale=0.7, tint=(0.85, 0.8, 0.75))
    bm = bmesh.new(); rows = []
    dense = []
    for a, b in zip(pts, pts[1:]):
        a, b = Vector(a), Vector(b); n = max(2, int((b - a).length / 1.5))
        for k in range(n): dense.append(a + (b - a) * k / n)
    dense.append(Vector(pts[-1]))
    for i, p in enumerate(dense):
        q = dense[min(i + 1, len(dense) - 1)] - dense[max(i - 1, 0)]; side = Vector((-q.y, q.x)).normalized()
        row = []
        for s in (-0.5, -0.25, 0, 0.25, 0.5):
            x, y = p + side * width * s
            row.append(bm.verts.new((x, y, ground_z(ter, x, y) + lift)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for i in range(4): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    o = mesh_obj(name, bm, mat, smooth=True); o.modifiers.new('t', 'SOLIDIFY').thickness = 0.12
    return o

def shadow_ridge(y_w, top=12.0, x0=-200, x1=220, seed=7):
    """Invisible shadow-only rock comb: casts the mountain's shadow edge exactly where the shot needs it
    (camera, reflections and bounce never see it). Its top is gently jagged so the edge reads as a ridge."""
    bm = bmesh.new(); n = 140; rnd = random.Random(seed)
    top_v, bot_v = [], []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        h = top + noise.noise(Vector((x / 9.0, 0.3, 1.7))) * 0.9 + noise.noise(Vector((x / 2.5, 1.3, 0.2))) * 0.25
        top_v.append(bm.verts.new((x, y_w, h))); bot_v.append(bm.verts.new((x, y_w, -6)))
    for i in range(n): bm.faces.new((bot_v[i], bot_v[i + 1], top_v[i + 1], top_v[i]))
    o = mesh_obj('shadow_ridge', bm)
    for a in ('visible_camera', 'visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_volume_scatter'):
        setattr(o, a, False)
    return o

def bank_trees(ter, spots):
    """Single snowy pines (instances of lib's pine prototype) at (x, y, scale); trunk base sunk into the ground."""
    col = bpy.data.collections.get('PineProto') or pine_proto(); out = []
    for k, (x, y, sc) in enumerate(spots):
        e = bpy.data.objects.new(f'btree{k}', None); e.instance_type = 'COLLECTION'; e.instance_collection = col; link(e)
        e.location = (x, y, ground_z(ter, x, y) - 0.3 * sc); e.scale = (sc, sc, sc * random.Random(k).uniform(0.9, 1.15)); e.rotation_euler = (0, 0, k * 1.7)
        out.append(e)
    return out

def fence(ter, pts, offset=0.0, step=1.6):
    """Old wooden post-and-rail fence following pts, posts dug into the snow."""
    wood = pbr('fence_wood', 'coated_pine', scale=0.8, rgb=(0.35, 0.24, 0.15), tint=(0.7, 0.5, 0.35)); out = []
    dense = []
    for a, b in zip(pts, pts[1:]):
        a, b = Vector(a), Vector(b); n = max(1, int((b - a).length / step))
        for k in range(n): dense.append(a + (b - a) * k / n)
    dense.append(Vector(pts[-1])); tops = []
    for i, p in enumerate(dense):
        z = ground_z(ter, p.x + offset, p.y)
        o = box(f'fpost{len(bpy.data.objects)}', (0.12, 0.12, 1.4), (p.x + offset, p.y, z + 0.45), wood); o.rotation_euler = (0, 0, 0.1 * i); out.append(o)
        tops.append(Vector((p.x + offset, p.y, z)))
    for h in (0.55, 0.95):
        for a, b in zip(tops, tops[1:]):
            m = (a + b) / 2 + Vector((0, 0, h)); v = b - a
            r = box(f'frail{len(bpy.data.objects)}', (0.06, v.length + 0.1, 0.09), m, wood); r.rotation_euler = (0, 0, math.atan2(-v.x, v.y)); out.append(r)
    return out

# ---------------------------------------------------------------- props
def pram(name='pram', body_rgb=(0.32, 0.12, 0.12)):
    """Old-fashioned pram: deep body, folding hood, handle bar, 4 spoked wheels. Root on the ground below the body
    centre; the handle is at local (0, +0.62, 0.98) (the pram rolls towards local -Y). Returns (root, wheels, baby_head)."""
    root = bpy.data.objects.new(name, None); link(root)
    bodym = pbr(name + '_body', 'coated_pine', scale=1.0, rgb=body_rgb, rough=0.45, tint=(body_rgb[0] * 2.2, body_rgb[1] * 2.2, body_rgb[2] * 2.2))
    chrome = pbr('chrome', rgb=(0.75, 0.76, 0.8), rough=0.2, metal=1.0)
    tyre = pbr('tyre', rgb=(0.03, 0.03, 0.03), rough=0.6)
    hoodm = pbr(name + '_hood', rgb=(0.12, 0.09, 0.08), rough=0.7)
    parts = []
    b = box(name + '_tub', (0.46, 0.78, 0.36), (0, 0, 0.62), bodym, bevel=0.08); b.modifiers.new('s', 'SUBSURF').levels = 1; parts.append(b)
    blanket = box(name + '_blanket', (0.4, 0.5, 0.05), (0, -0.08, 0.8), pbr('blanket', rgb=(0.85, 0.8, 0.62), rough=0.9), bevel=0.02); parts.append(blanket)
    # hood: half dome over the back end
    hd = sphere(name + '_hoodc', 0.27, (0, 0.2, 0.8), hoodm, scale=(0.9, 1.0, 1.0), seg=24, ring=12)
    bm = hd.data; parts.append(hd)
    cut = hd.modifiers.new('cut', 'BOOLEAN')
    cutter = box(name + '_cutter', (1, 1, 1), (0, 0.2, 0.3), None); cutter.hide_render = True; cutter.hide_viewport = True
    cut.object = cutter; cut.operation = 'DIFFERENCE'; parts.append(cutter)
    hd2 = box(name + '_hoodcut2', (1, 0.5, 1), (0, -0.25, 0.8), None); hd2.hide_render = True; hd2.hide_viewport = True
    c2 = hd.modifiers.new('cut2', 'BOOLEAN'); c2.object = hd2; c2.operation = 'DIFFERENCE'; parts.append(hd2)
    sol = hd.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.02
    # chassis springs + handle
    for sx in (-1, 1):
        parts.append(tube(f'{name}_rail{sx}', [(sx * 0.2, -0.32, 0.26), (sx * 0.2, 0.0, 0.42), (sx * 0.2, 0.32, 0.26)], 0.012, chrome))
        parts.append(tube(f'{name}_hbar{sx}', [(sx * 0.18, 0.3, 0.7), (sx * 0.18, 0.5, 0.86), (sx * 0.18, 0.62, 0.98)], 0.014, chrome))
    parts.append(cyl(name + '_handle', 0.025, 0.025, 0.44, (0, 0.62, 0.98), pbr('grip', rgb=(0.05, 0.04, 0.04), rough=0.5), rot=(0, rad(90), 0)))
    wheels = []
    for k, (sx, sy) in enumerate([(-1, -1), (1, -1), (-1, 1), (1, 1)]):
        w = bpy.data.objects.new(f'{name}_wheel{k}', None); link(w); w.location = (sx * 0.27, sy * 0.3, 0.21); w.rotation_euler = (0, rad(90), 0)
        t = cyl(f'{name}_tyre{k}', 0.21, 0.21, 0.04, (0, 0, 0), tyre, seg=28); t.parent = w
        hub = cyl(f'{name}_hub{k}', 0.04, 0.04, 0.06, (0, 0, 0), chrome, seg=12); hub.parent = w
        for s in range(8):
            a = s * math.pi / 8
            sp = box(f'{name}_spoke{k}{s}', (0.008, 0.36, 0.008), (0, 0, 0), chrome); sp.rotation_euler = (0, 0, a); sp.parent = w
        w.parent = root; wheels.append(w)
    for p in parts: p.parent = root
    # the baby: tiny round white toon head + dot eyes peeking over the blanket
    r = 0.085
    head = sphere(name + '_baby', r, (0, 0.02, 0.86), toon('baby_skin', WHITE)); head.parent = root; outline(head, 0.008)
    cap = sphere(name + '_babycap', r * 1.05, (0, 0.03, 0.885), toon('baby_cap', (0.95, 0.75, 0.8)), scale=(1, 1, 0.6)); cap.parent = root; outline(cap, 0.006)
    for u in (-0.032, 0.032):
        e = sphere(f'{name}_beye{u}', r * 0.12, (u, 0.02 - r * 0.93, 0.865), toon('limb', BLACK), scale=(1, 0.45, 1.3)); e.parent = root
    return root, wheels, head

def chalk_board(name='tally'):
    """Small wooden board on the wall: the number 83 in chalk above rows of tally strokes. Root = board centre, facing local -Y.
    Returns (root, new_stroke) where new_stroke is the last chalk line (animate its scale.z 0 -> 1)."""
    root = bpy.data.objects.new(name, None); link(root)
    wood = pbr('board_wood', 'coated_pine', scale=0.8, rgb=(0.4, 0.26, 0.14), tint=(0.85, 0.6, 0.4))
    slate = pbr('board_slate', rgb=(0.06, 0.07, 0.07), rough=0.85)
    chalk = toon('chalk', (0.92, 0.92, 0.88), emit=0.6)
    W, H = 0.7, 0.9
    fr = box(name + '_frame', (W + 0.08, 0.05, H + 0.08), (0, 0.01, 0), wood, bevel=0.015); fr.parent = root
    sl = box(name + '_slate', (W, 0.03, H), (0, -0.015, 0), slate); sl.parent = root
    nail = sphere(name + '_nail', 0.015, (0, -0.03, H / 2 + 0.06), pbr('bolt_steel', rgb=(0.6, 0.62, 0.66), rough=0.3, metal=1.0)); nail.parent = root
    twine = tube(name + '_twine', [(-W / 2 + 0.05, -0.02, H / 2 + 0.03), (0, -0.03, H / 2 + 0.07), (W / 2 - 0.05, -0.02, H / 2 + 0.03)], 0.004, wood); twine.parent = root
    txt = bpy.data.curves.new(name + '_83', 'FONT'); txt.body = '83'; txt.align_x = 'CENTER'; txt.align_y = 'CENTER'; txt.size = 0.34; txt.extrude = 0.002
    t = bpy.data.objects.new(name + '_83', txt); link(t); t.data.materials.append(chalk); t.parent = root
    t.location = (0, -0.035, 0.22); t.rotation_euler = (rad(90), 0, 0)
    # tally: groups of four upright strokes crossed by a fifth, three rows
    rnd = random.Random(8); strokes = []
    for row in range(3):
        for g in range(3):
            gx = -0.25 + g * 0.2; gz = -0.06 - row * 0.12
            for k in range(4):
                s = box(f'{name}_s{row}{g}{k}', (0.008, 0.004, 0.085), (gx + k * 0.028, -0.034, gz), chalk); s.rotation_euler = (0, rnd.uniform(-0.12, 0.12), 0); s.parent = root
            if not (row == 2 and g == 2):
                c = box(f'{name}_c{row}{g}', (0.13, 0.004, 0.008), (gx + 0.042, -0.034, gz), chalk); c.rotation_euler = (0, rad(-28), 0); c.parent = root
    # the stroke the mayor adds today: crosses the last group (scale x grows 0 -> 1 from its left end)
    piv = bpy.data.objects.new(name + '_newpiv', None); link(piv); piv.parent = root; piv.location = (0.15 - 0.016, -0.034, -0.3 - 0.03); piv.rotation_euler = (0, rad(-28), 0)
    new = box(name + '_new', (0.13, 0.004, 0.009), (0.065, 0, 0), chalk); new.parent = piv
    return root, piv

def chalk_stick():
    return cyl('chalk_stick', 0.012, 0.012, 0.08, (0, 0, 0), toon('chalk', (0.92, 0.92, 0.88), emit=0.6), seg=8)

def tower_door(church_xy=(14.0, -64.0), z=0.0):
    """Arched oak door with dressed-stone arch, iron straps, a step and a warm wall lamp in the north face of the church tower
    (facing the square). lib.church() puts the tower at (x, y+9.5), 4.6 m square; its north face is at y + 9.5 + 2.3; out = +Y."""
    x, y = church_xy; fy = y + 9.5 + 2.3
    oak = pbr('oak_door', 'coated_pine', scale=1.2, rgb=(0.3, 0.17, 0.08), tint=(0.62, 0.38, 0.2))
    stone = pbr('door_stone', 'castle_wall_slates', scale=1.0, rough=0.8, tint=(0.95, 0.93, 0.9))
    iron = pbr('iron', rgb=(0.06, 0.06, 0.07), rough=0.5, metal=0.8)
    out = [box('tdoor', (1.5, 0.1, 2.4), (x, fy + 0.04, z + 1.2), oak)]
    # half-round top of the door leaf (a flat disc whose lower half hides inside the leaf)
    out.append(cyl('tdoor_top', 0.75, 0.75, 0.08, (x, fy + 0.03, z + 2.4), oak, rot=(rad(90), 0, 0), seg=40))   # set back 1 cm: no coplanar faces
    for sx in (-1, 1):
        out.append(box(f'tjamb{sx}', (0.32, 0.3, 2.5), (x + sx * 0.91, fy + 0.1, z + 1.25), stone, bevel=0.03))
    for k in range(9):                                   # arch voussoirs round the half circle
        a = math.pi * k / 8; r = 0.91
        v = box(f'tvous{k}', (0.32, 0.3, 0.3), (x + math.cos(a) * r, fy + 0.1, z + 2.42 + math.sin(a) * r), stone, bevel=0.025)
        v.rotation_euler = (0, -a, 0); out.append(v)
    for k in (0.5, 1.4, 2.25):
        out.append(box(f'tstrap{k}', (1.3, 0.03, 0.07), (x - 0.05, fy + 0.105, z + k), iron))
    out.append(cyl('tring', 0.08, 0.08, 0.02, (x + 0.45, fy + 0.13, z + 1.15), iron, rot=(rad(90), 0, 0), seg=16))
    out.append(box('tstep', (2.4, 0.9, 0.22), (x, fy + 0.45, z + 0.06), stone, bevel=0.03))
    lx = x - 1.45
    out.append(sphere('tlamp', 0.13, (lx, fy + 0.4, z + 2.78), glow('window_lit', (1.0, 0.62, 0.25), 9.0)))
    out.append(box('tlamp_arm', (0.05, 0.42, 0.05), (lx, fy + 0.2, z + 3.0), iron))
    out.append(box('tlamp_cap', (0.3, 0.3, 0.06), (lx, fy + 0.4, z + 2.96), iron))
    out.append(box('tlamp_plate', (0.14, 0.04, 0.22), (lx, fy + 0.02, z + 3.0), iron))
    pl = bpy.data.lights.new('tlamp_light', 'POINT'); pl.energy = 45; pl.color = (1.0, 0.62, 0.3); pl.shadow_soft_size = 0.15
    pl.use_shadow = False   # grazing wall light: its shadows streaked a dark band across the door
    plo = bpy.data.objects.new('tlamp_light', pl); link(plo); plo.location = (lx, fy + 0.55, z + 2.6)
    return fy, out

def breath_mat():
    m, nt = _nt('Breath'); nt.nodes.clear(); N, Ln = nt.nodes, nt.links
    o = N.new('ShaderNodeOutputMaterial'); tr = N.new('ShaderNodeBsdfTransparent'); e = N.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = (0.92, 0.95, 1.0, 1); e.inputs['Strength'].default_value = gain() * 0.75
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.6
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 1.0
    mr.inputs['To Min'].default_value = 0.75; mr.inputs['To Max'].default_value = 1.0
    Ln.new(lw.outputs['Facing'], mr.inputs['Value'])
    mx = N.new('ShaderNodeMixShader'); Ln.new(mr.outputs[0], mx.inputs['Fac']); Ln.new(e.outputs[0], mx.inputs[1]); Ln.new(tr.outputs[0], mx.inputs[2])
    Ln.new(mx.outputs[0], o.inputs['Surface'])
    return m

def breath_puffs(name, times, size=0.05):
    """White breath clouds (a cluster of soft spheres per puff). Returns [(group_empty, start_frame)]; key them with key_puff."""
    mat = bpy.data.materials.get('Breath') or breath_mat(); out = []
    for k, t in enumerate(times):
        grp = bpy.data.objects.new(f'{name}{k}', None); link(grp)
        for j, (dx, dz, r) in enumerate([(0, 0, 1.0), (0.05, 0.03, 0.75), (-0.05, 0.02, 0.7), (0.02, 0.06, 0.6)]):
            sp = sphere(f'{name}{k}_{j}', size * r, (dx, 0, dz), mat, seg=16, ring=10); sp.parent = grp; sp.visible_shadow = False
        grp.scale = (0, 0, 0); out.append((grp, t))
    return out

def key_puff(grp, t, mouth, fwd, life=8, last=10 ** 6):
    """Puff leaves the mouth at frame t, drifts forward and up, swells and vanishes after `life` frames."""
    fwd = Vector(fwd).normalized()
    for f, age in ((t - 1, 0.0), (t, 0.0), (t + 1, 0.15), (t + life // 2, 0.55), (t + life - 1, 0.9), (t + life, 1.0)):
        if f < 1 or f > last: continue
        grp.location = Vector(mouth) + fwd * (0.06 + 0.4 * age) + Vector((0, 0, 0.1 * age))
        sc = 0.0 if f < t else (0.0 if age >= 1.0 else 0.45 + 1.4 * age)
        grp.scale = (sc, sc, sc)
        grp.keyframe_insert('location', frame=f); grp.keyframe_insert('scale', frame=f)

# ---------------------------------------------------------------- acting helpers (root space; front is -Y)
def shoulders(t):
    h, tw = t.h, t.tw
    return {'L': Vector((tw * 0.48, 0, t.torso_top - 0.035 * h)), 'R': Vector((-tw * 0.48, 0, t.torso_top - 0.035 * h))}

def hips(t):
    return {'L': Vector((t.tw * 0.2, 0, t.hip_z + 0.03)), 'R': Vector((-t.tw * 0.2, 0, t.hip_z + 0.03))}

def arm_to(t, side, hand, bend=(0, 0.0, -1)):
    """(elbow, hand) for a hand target: elbow sits between shoulder and hand, pushed along `bend` (root space)."""
    sh = shoulders(t)[side]; hand = Vector(hand); mid = (sh + hand) / 2
    L_arm = 0.3 * t.h; d = (hand - sh).length
    sag = math.sqrt(max(0.0, (L_arm / 2) ** 2 - (d / 2) ** 2))
    b = Vector(bend); b = (b - b.project(hand - sh)).normalized() if (hand - sh).length > 1e-4 else b.normalized()
    return (mid + b * sag, hand)

def walk_legs_stride(t, phase, L_half, lift=None):
    """Planted-foot walk: phase 0..1 per full cycle; left leg leads at phase 0. Returns legL, legR (knee, foot)."""
    lift = lift if lift is not None else 0.06 * t.h
    out = {}
    for side, sx, off in (('L', 1, 0.0), ('R', -1, 0.5)):
        p = (phase + off) % 1.0; hp = hips(t)[side]
        if p < 0.5:
            fy = -L_half + 4 * L_half * p; fz = 0.0
        else:
            q = (p - 0.5) / 0.5; fy = L_half - 2 * L_half * (0.5 - 0.5 * math.cos(math.pi * q)); fz = lift * math.sin(math.pi * q)
        foot = Vector((hp.x + sx * 0.02 * t.h, fy, 0.012 * t.h + fz))
        knee = (hp + foot) / 2 + Vector((sx * 0.01 * t.h, -0.05 * t.h - fz * 0.6, 0))
        out[side] = (knee, foot)
    return out['L'], out['R']

def stand_legs_spread(t, spread=0.03, knee_bend=0.0):
    out = {}
    for side, sx in (('L', 1), ('R', -1)):
        hp = hips(t)[side]; foot = Vector((hp.x + sx * spread * t.h, 0, 0.012 * t.h))
        knee = (hp + foot) / 2 + Vector((sx * 0.012 * t.h, -knee_bend * t.h, 0)); out[side] = (knee, foot)
    return out['L'], out['R']

def look(t, du=0.0, dv=0.0):
    """Move the eyes over the head surface (cartoon look direction): du left/right, dv up/down."""
    for side, u in (('L', 0.3), ('R', -0.3)):
        t.face['eye' + side].location = t.surf(u + du, 0.12 + dv, t.r * 0.012)
    # brows ride up with the eyes (call after expr) so a look upwards never pushes the eyes into the brows
    if dv > 0:
        for side in 'LR':
            sp = t.face['brow' + side].data.splines[0]
            for p in sp.points:
                u = p.co.x / t.r; v = (p.co.z - t.head_z) / (0.97 * t.r)
                p.co = (*t.surf(u, v + dv * 0.9, 0.004), 1)

def key_cam(cam, frame, loc, look_at, focus=None, lens=None):
    cam.location = Vector(loc); prev = cam.rotation_euler.copy()
    d = Vector(look_at) - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler('XYZ', prev)
    cam.keyframe_insert('location', frame=frame); cam.keyframe_insert('rotation_euler', frame=frame)
    if focus is not None:
        cam.data.dof.focus_distance = (Vector(focus) - Vector(loc)).length; cam.data.dof.keyframe_insert('focus_distance', frame=frame)
    if lens is not None:
        cam.data.lens = lens; cam.data.keyframe_insert('lens', frame=frame)


# ====================================================================================================
# TOWN + PROPS: cafe set, hats, vehicles, furniture, snow fx, lanes/roads, neck rig, poses
# ====================================================================================================

# ---------------------------------------------------------------- helpers
def clear_near(centre, r, prefixes=('thouse', 'house')):
    """Delete lib.village()/sunny_town() houses whose root lies within r metres (2D) of centre, so a set can stand there."""
    c = Vector(centre[:2]); gone = 0
    for nm in [o.name for o in bpy.data.objects]:
        o = bpy.data.objects.get(nm)
        if o is None or o.type != 'EMPTY' or o.parent is not None: continue
        if not any(o.name.startswith(p) and o.name[len(p):].isdigit() for p in prefixes): continue
        if (Vector(o.location[:2]) - c).length < r:
            for ch in list(o.children_recursive): bpy.data.objects.remove(ch, do_unlink=True)
            bpy.data.objects.remove(o, do_unlink=True); gone += 1
    return gone

def parent_keep(child, parent, local):
    child.parent = parent; child.matrix_parent_inverse = Matrix.Identity(4); child.location = local
    return child

def stripes(name, c1, c2, width=0.5, axis=0, rough=0.8, emit=0.0):
    """Fabric with straight stripes along an object axis (awnings, umbrellas)."""
    key = ('stripes', name)
    if key in _M: return _M[key]
    m, nt = _nt(name); N, Ln = nt.nodes, nt.links
    p = N['Principled BSDF']; p.inputs['Roughness'].default_value = rough
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); Ln.new(tc.outputs['Object'], sep.inputs[0])
    dv = N.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = width; Ln.new(sep.outputs[axis], dv.inputs[0])
    fr = N.new('ShaderNodeMath'); fr.operation = 'PINGPONG'; fr.inputs[1].default_value = 1.0; Ln.new(dv.outputs[0], fr.inputs[0])
    st = N.new('ShaderNodeMath'); st.operation = 'GREATER_THAN'; st.inputs[1].default_value = 0.5; Ln.new(fr.outputs[0], st.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; Ln.new(st.outputs[0], mx.inputs['Factor'])
    mx.inputs[6].default_value = (*c1, 1); mx.inputs[7].default_value = (*c2, 1)
    Ln.new(mx.outputs[2], p.inputs['Base Color'])
    if emit:
        Ln.new(mx.outputs[2], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = emit * gain()
    add_haze(N, Ln, p)
    m.diffuse_color = (*c1, 1); _M[key] = m; return m

def plain(name, rgb, rough=0.6, metal=0.0, emit=0.0):
    m = pbr(name, rgb=rgb, rough=rough, metal=metal)
    if emit:
        p = m.node_tree.nodes['Principled BSDF']; p.inputs['Emission Color'].default_value = (*rgb, 1)
        p.inputs['Emission Strength'].default_value = emit * gain()
    return m

def tri_obj(name, pts, faces, mat, parent=None, solid=0.0):
    bm = bmesh.new(); vv = [bm.verts.new(p) for p in pts]
    for f in faces: bm.faces.new([vv[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = mesh_obj(name, bm, mat)
    if solid: o.modifiers.new('t', 'SOLIDIFY').thickness = solid
    if parent: o.parent = parent
    return o

def cam_key(cam, f, loc, look, lens=None, focus=None, fstop=None):
    """Keyframe a moving camera (location, rotation without flips, lens, focus)."""
    cam.location = loc
    q = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y')
    prev = cam.rotation_euler.copy()
    cam.rotation_euler = q.to_euler('XYZ', prev)
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
    c = cam.data
    if lens is not None: c.lens = lens; c.keyframe_insert('lens', frame=f)
    if focus is not None:
        c.dof.use_dof = True
        c.dof.focus_distance = focus if isinstance(focus, (int, float)) else (Vector(focus) - Vector(loc)).length
        c.dof.keyframe_insert('focus_distance', frame=f)
    if fstop is not None: c.dof.aperture_fstop = fstop; c.dof.keyframe_insert('aperture_fstop', frame=f)

def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)

# ---------------------------------------------------------------- character helpers (never change the look)
TOWN_COATS = [(0.95, 0.55, 0.2), (0.25, 0.6, 0.85), (0.9, 0.35, 0.45), (0.35, 0.72, 0.45), (0.95, 0.8, 0.25), (0.6, 0.4, 0.8)]

def townsperson(i, seed=0):
    """Townspeople = villagers (same proportions and details) in brighter coats."""
    rnd = random.Random(i * 31 + seed + 7)
    return Toon(f'towns{i}', h=rnd.uniform(1.45, 1.8), body=TOWN_COATS[i % len(TOWN_COATS)], **LOOKS[(i + 1) % len(LOOKS)])

def happy_laugh(t, kind='laugh'):
    """lib's 'laugh' lifts the inner brows (reads worried); this keeps its open mouth but arches the brows happily."""
    t.expr(kind)
    for side, u in (('L', 0.3), ('R', -0.3)):
        sgn = 1 if side == 'L' else -1
        set_tube(t.face['brow' + side], [t.surf(u - sgn * 0.12, 0.38, 0.004), t.surf(u, 0.43, 0.004), t.surf(u + sgn * 0.12, 0.4, 0.004)][::2])
    return t

def airy(start=650.0, full=2800.0, mix=0.78):
    """Lighter aerial perspective (call BEFORE building anything): far mountains fade towards the haze blue instead of
    reading dark and heavy. Only changes this scene's materials (lib.HAZE is read when each material is made)."""
    HAZE[1], HAZE[2], HAZE[3] = start, full, mix

def rival_hair(t):
    """Make the rival's slicked-back hair read as hair. lib's hair cap stops below the top of the head, so from the front it
    reads as a black headband with white skull above it (lib bug, worked around here). Adds: a cap over the crown and back
    of the head (hairline just above the brows), comb grooves running back, gel shine strokes and a small widow's peak.
    All parts are named '<name>_hair*' so neck_rig() carries them with the head."""
    hair = bpy.data.objects.get(t.name + '_hair')
    if hair is None: return None
    r, hz = t.r, t.head_z
    black = toon(t.name + '_hair', (0.03, 0.03, 0.03))
    groove = toon(t.name + '_hair_groove', (0.2, 0.2, 0.24)); shine = toon(t.name + '_hair_shine', (0.62, 0.66, 0.78))
    rc = r * 1.0
    cap = sphere(t.name + '_haircap', rc, (0, 0.12 * r, hz + 0.1 * r), black, scale=(1.03, 1.0, 0.95))
    cap.parent = t.root; outline(cap, 0.02 * t.h * 0.8)
    out = [cap]
    def ell(o, rr):
        M = Matrix.Translation(o.location) @ o.rotation_euler.to_matrix().to_4x4() @ Matrix.Diagonal((*o.scale, 1.0))
        return M.inverted(), rr
    shells = [ell(hair, r * 1.03), ell(cap, rc)]
    def front(x, z, out=0.006):
        """First point on the hair (seen from the front) at (x, z), if the hair is in front of the face there."""
        hy = -math.sqrt(max(r * r - x * x - ((z - hz) / 0.97) ** 2, 0.0)) * 0.93
        for k in range(500):
            y = -r * 1.6 + k * r * 0.004
            if any((Mi @ Vector((x, y, z))).length <= rr for Mi, rr in shells):
                return Vector((x, y - out, z)) if y < hy - 0.004 else None
        return None
    for k, (u0, u1, v, w, bow) in enumerate(((-0.52, 0.12, 0.8, 0.032, 0.1), (0.24, 0.44, 0.76, 0.026, 0.05))):   # gel shine
        pts = []
        for i in range(15):
            u = u0 + (u1 - u0) * i / 14
            p = front(u * r, hz + (v + bow * math.sin(math.pi * i / 14)) * r, out=0.01)
            if p is not None: pts.append(p)
        if len(pts) > 4: out.append(tube(f'{t.name}_hairshine{k}', [tuple(p) for p in pts], r * w, shine, t.root))
    hl = None
    for v in [0.95 - i * 0.02 for i in range(45)]:
        if front(0, hz + v * r) is None: hl = v + 0.02; break
    if hl is not None:
        pk = sphere(t.name + '_hairpeak', r * 0.15, (0, 0, 0), black, scale=(1.0, 0.35, 1.2), seg=4, ring=2)
        pk.location = t.surf(0, hl - 0.05, r * 0.01); pk.parent = t.root; out.append(pk)
    return out

HEAD_PARTS = ('_head', '_eye', '_brow', '_mouth', '_must', '_hair', '_hat', '_bob', '_gl', '_beard')

def neck_rig(t):
    """Lets the head tilt (laugh = head thrown back, nod, look up) without touching lib: head + face + hair/hat/glasses
    are re-parented to a neck pivot. Local coordinates are unchanged, so toon.expr()/key() keep working."""
    if getattr(t, 'neck', None): return t.neck
    nz = t.torso_top
    piv = bpy.data.objects.new(t.name + '_neck', None); link(piv); parent_keep(piv, t.root, (0, 0, nz))
    off = bpy.data.objects.new(t.name + '_neckoff', None); link(off); parent_keep(off, piv, (0, 0, -nz))
    for o in list(t.root.children):
        n = o.name[len(t.name):]
        if any(n.startswith(p) for p in HEAD_PARTS) and o is not piv:
            o.parent = off; o.matrix_parent_inverse = Matrix.Identity(4)
    t.neck = piv; t.neck_off = off
    return piv

def key_head(t, f, back=0.0, turn=0.0, side=0.0):
    """Head tilt in degrees: back>0 throws the head back, turn>0 turns it to the character's left, side rolls it."""
    piv = neck_rig(t); piv.rotation_euler = (rad(-back), rad(side), rad(turn)); piv.keyframe_insert('rotation_euler', frame=f)

def root_matrix(t):
    return Matrix.Translation(t.root.location) @ t.root.rotation_euler.to_matrix().to_4x4()

def hand_world(t, local):
    return root_matrix(t) @ Vector(local)

def to_local(t, world):
    return root_matrix(t).inverted() @ Vector(world)

def seated_legs(t, seat_h=0.46, spread=1.0, fwd=1.0):
    """(legL, legR) for a character sitting on a seat seat_h above the floor; place the root at floor z + seat_h - hip_z."""
    h = t.h; fz = t.hip_z - seat_h
    out = []
    for sx in (1, -1):
        x = sx * t.tw * 0.24 * spread
        out.append(((x, -0.2 * h * fwd, t.hip_z + 0.02), (x * 1.1, -0.24 * h * fwd, fz)))
    return out

def sit_place(t, floor_pt, rot_z, seat_h=0.46):
    p = Vector(floor_pt); t.place((p.x, p.y, p.z + seat_h - t.hip_z), rot_z); return t

def stand_legs(t, wide=1.0):
    h = t.h; out = []
    for sx in (1, -1):
        x = sx * t.tw * 0.24 * wide
        out.append(((x * 1.05, 0.0, t.hip_z * 0.5), (x * 1.25, 0.0, 0.012 * h)))
    return out

def walk_legs(t, phase, stride=0.22):
    """Alternating legs for a walk cycle (phase in 0..1); the character walks towards -Y in root space."""
    h = t.h; out = []
    for sx, ph in ((1, 0.0), (-1, 0.5)):
        a = math.sin((phase + ph) * math.tau); lift = max(0.0, math.cos((phase + ph) * math.tau)) * 0.06 * h
        x = sx * t.tw * 0.24
        foot = (x * 1.1, -a * stride * h, 0.012 * h + lift)
        knee = (x * 1.05, -a * stride * h * 0.5 - 0.04 * h, t.hip_z * 0.52 + lift * 0.5)
        out.append((knee, foot))
    return out

# ---------------------------------------------------------------- props
def lamp(name='table_lamp'):
    """Small café table lamp (root at the bottom of its base): brass base and stem, cream cone shade, warm bulb."""
    root = bpy.data.objects.new(name, None); link(root)
    brass = pbr('brass', rgb=(0.85, 0.62, 0.25), rough=0.25, metal=1.0)
    shade = plain('lamp_shade', (0.98, 0.9, 0.72), rough=0.8, emit=0.25)
    parts = [cyl(name + '_base', 0.08, 0.09, 0.025, (0, 0, 0.0125), brass, seg=24),
             cyl(name + '_stem', 0.012, 0.012, 0.2, (0, 0, 0.12), brass, seg=10),
             cyl(name + '_shade', 0.1, 0.055, 0.12, (0, 0, 0.25), shade, seg=24),
             sphere(name + '_bulb', 0.03, (0, 0, 0.215), glow('bulb', (1.0, 0.8, 0.5), 6.0), seg=12, ring=8)]
    for p in parts: p.parent = root
    return root

def coffee_cup(name, loc, parent=None):
    por = pbr('porcelain', rgb=(0.95, 0.95, 0.93), rough=0.25)
    root = bpy.data.objects.new(name, None); link(root); root.location = loc
    a = cyl(name + '_saucer', 0.065, 0.06, 0.012, (0, 0, 0.006), por, seg=20)
    b = cyl(name + '_cup', 0.04, 0.032, 0.06, (0, 0, 0.042), por, seg=20)
    c = cyl(name + '_coffee', 0.036, 0.036, 0.005, (0, 0, 0.07), pbr('coffee', rgb=(0.15, 0.07, 0.03), rough=0.1), seg=16)
    for p in (a, b, c): p.parent = root
    if parent: parent_keep(root, parent, loc)
    return root

def bistro_table(name, loc, parent):
    marble = pbr('marble', rgb=(0.93, 0.92, 0.88), rough=0.2)
    iron = pbr('iron', rgb=(0.05, 0.06, 0.06), rough=0.4, metal=0.8)
    root = bpy.data.objects.new(name, None); link(root); parent_keep(root, parent, loc)
    for p in (cyl(name + '_top', 0.42, 0.42, 0.04, (0, 0, 0.74), marble, seg=36),
              cyl(name + '_rim', 0.43, 0.43, 0.02, (0, 0, 0.715), pbr('brass', rgb=(0.85, 0.62, 0.25), rough=0.25, metal=1.0), seg=36),
              cyl(name + '_pole', 0.03, 0.03, 0.72, (0, 0, 0.36), iron, seg=12),
              cyl(name + '_foot', 0.24, 0.26, 0.04, (0, 0, 0.02), iron, seg=24)):
        p.parent = root
    return root

def bistro_chair(name, loc, rot, parent, rgb=(0.12, 0.35, 0.22)):
    met = pbr('chair_' + str(rgb), rgb=rgb, rough=0.35, metal=0.6)
    cane = pbr('rattan', 'coated_pine', scale=0.5, rgb=(0.8, 0.6, 0.35), tint=(1.0, 0.8, 0.55))
    root = bpy.data.objects.new(name, None); link(root); parent_keep(root, parent, loc); root.rotation_euler = (0, 0, rot)
    parts = [box(name + '_seat', (0.42, 0.42, 0.04), (0, 0, 0.45), cane, bevel=0.01),
             box(name + '_back', (0.42, 0.03, 0.36), (0, 0.2, 0.7), cane, bevel=0.01, rot=(rad(-8), 0, 0))]
    for k, (x, y) in enumerate([(-0.18, -0.18), (0.18, -0.18), (-0.18, 0.18), (0.18, 0.18)]):
        parts.append(cyl(f'{name}_leg{k}', 0.014, 0.014, 0.45 if y < 0 else 0.88, (x, y, 0.225 if y < 0 else 0.44), met, seg=8))
    for p in parts: p.parent = root
    return root

def pot_plant(name, loc, parent, kind='lemon', s=1.0):
    terra = pbr('pot_terra', 'clay_roof_tiles', scale=0.4, rgb=(0.75, 0.35, 0.2), tint=(1.0, 0.6, 0.45))
    root = bpy.data.objects.new(name, None); link(root); parent_keep(root, parent, loc)
    parts = [cyl(name + '_pot', 0.32 * s, 0.24 * s, 0.55 * s, (0, 0, 0.275 * s), terra, seg=24),
             cyl(name + '_soil', 0.3 * s, 0.3 * s, 0.02, (0, 0, 0.53 * s), pbr('soil', rgb=(0.15, 0.09, 0.05), rough=1.0), seg=20)]
    rnd = random.Random(hash(name) % 1000)
    if kind == 'lemon':
        parts.append(cyl(name + '_trunk', 0.03 * s, 0.025 * s, 0.9 * s, (0, 0, 0.98 * s), pbr('bark', rgb=(0.3, 0.2, 0.12)), seg=8))
        leaf = pbr('leaf', rgb=(0.1, 0.38, 0.12), rough=0.6)
        for k in range(7):
            a = k / 7 * math.tau
            parts.append(sphere(f'{name}_can{k}', 0.32 * s, (math.cos(a) * 0.22 * s, math.sin(a) * 0.22 * s, 1.55 * s + rnd.uniform(-0.1, 0.15) * s), leaf, seg=14, ring=10))
        parts.append(sphere(name + '_cantop', 0.38 * s, (0, 0, 1.75 * s), leaf, seg=14, ring=10))
        lem = pbr('lemon', rgb=(1.0, 0.82, 0.08), rough=0.4)
        for k in range(12):
            a = rnd.uniform(0, math.tau); z = rnd.uniform(1.35, 1.95) * s; rr = 0.5 * s
            parts.append(sphere(f'{name}_lem{k}', 0.055 * s, (math.cos(a) * rr, math.sin(a) * rr, z), lem, scale=(1, 1, 1.25), seg=10, ring=8))
    else:   # geraniums
        leaf = pbr('gleaf', rgb=(0.12, 0.42, 0.15), rough=0.7); red = pbr('geranium', rgb=(0.95, 0.12, 0.15), rough=0.6)
        for k in range(9):
            a = rnd.uniform(0, math.tau); r = rnd.uniform(0, 0.22) * s
            parts.append(sphere(f'{name}_gl{k}', 0.12 * s, (math.cos(a) * r, math.sin(a) * r, 0.62 * s), leaf, seg=10, ring=8))
        for k in range(11):
            a = rnd.uniform(0, math.tau); r = rnd.uniform(0, 0.25) * s
            parts.append(sphere(f'{name}_fl{k}', 0.07 * s, (math.cos(a) * r, math.sin(a) * r, 0.72 * s + rnd.uniform(0, 0.12) * s), red, seg=10, ring=8))
    for p in parts: p.parent = root
    return root

def cafe(loc=(0.0, 0.0), rot=0.0, clear=True):
    """The rival's café terrace at the front (valley side) of the sunny town: a raised stone terrace with a balustrade looking
    south across the valley, a warm yellow café with a terracotta roof and a striped orange-and-white awning, marble bistro
    tables with green chairs, coffee cups, lemon trees and geraniums, string lights. Faces -Y (the valley) when rot=0.
    Returns dict: root, z (deck height, world), table (world table-top centres: 0 = rival's table, 1 = next table, 2, 3),
    seats (per table: list of (floor point, rot_z facing the table)), lamp (the table lamp on table 0, an object you can move),
    world(p) (local->world), front_y (local y of the balustrade)."""
    if clear: clear_near(loc, 26, ('thouse',))
    x, y = loc
    zs = [height(x + dx, y + dy) for dx in (-9, 0, 9) for dy in (-6, 0, 6)]
    z = max(zs) + 0.6          # deck stands proud of the slope everywhere; the retaining wall goes down into it
    root = bpy.data.objects.new('Cafe', None); link(root); root.location = (x, y, z); root.rotation_euler = (0, 0, rot)
    W, D = 18.0, 12.0; fy = -D / 2
    stone = pbr('terrace_stone', 'old_stone_wall', scale=2.5, rough=0.85, tint=(1.0, 0.9, 0.75))
    tiles = pbr('terrace_tiles', 'cobblestone_floor_01', scale=1.2, rough=0.6, tint=(1.0, 0.78, 0.6))
    cream = pbr('cream_stone', 'plastered_wall_02', scale=1.0, rough=0.7, tint=(1.0, 0.95, 0.85))
    parts = []
    parts.append(box('cafe_wall', (W + 0.6, D + 0.6, 40), (0, 0, -20.05), stone))                   # retaining block into the slope
    parts.append(box('cafe_deck', (W, D, 0.1), (0, 0, -0.05), tiles))
    parts.append(box('cafe_coping', (W + 0.9, 0.7, 0.18), (0, fy - 0.1, -0.02), cream, bevel=0.03))
    # balustrade: turned balusters, top rail, end piers
    for k in range(int(W / 0.42)):
        bx = -W / 2 + 0.35 + k * 0.42
        parts.append(cyl(f'bal{k}', 0.05, 0.075, 0.78, (bx, fy, 0.47), cream, seg=12))
        parts.append(sphere(f'balk{k}', 0.075, (bx, fy, 0.58), cream, scale=(1, 1, 0.7), seg=12, ring=8))
    parts.append(box('bal_rail', (W + 0.4, 0.3, 0.14), (0, fy, 0.93), cream, bevel=0.03))
    parts.append(box('bal_base', (W + 0.4, 0.32, 0.12), (0, fy, 0.06), cream, bevel=0.02))
    for sx in (-1, 1):
        parts.append(box(f'pier{sx}', (0.5, 0.5, 1.15), (sx * (W / 2 + 0.05), fy, 0.575), cream, bevel=0.03))
        parts.append(box(f'pier_cap{sx}', (0.62, 0.62, 0.1), (sx * (W / 2 + 0.05), fy, 1.2), cream, bevel=0.02))
        # side balustrades (low walls) so the deck reads as a terrace from any angle
        parts.append(box(f'side_wall{sx}', (0.3, D, 0.95), (sx * (W / 2 + 0.05), 0, 0.475), cream, bevel=0.03))
    for p in parts: parent_keep(p, root, p.location.copy())
    # the café building behind the terrace (house: windows + door on its -Y face)
    wall = pbr('cafe_plaster', 'plastered_wall_02', scale=3, rough=0.9, tint=(1.0, 0.82, 0.45))
    terra = pbr('terracotta', 'clay_roof_tiles', scale=2.5, rough=0.7, tint=(1.0, 0.75, 0.6))
    hb = house('cafe_house', 17, 8, 7.5, (0, 0, 0), 0.0, wall, terra, snowy=False, windows_lit=False, door_rgb=(0.1, 0.3, 0.2))
    parent_keep(hb, root, (0, D / 2 + 4.0, 0))
    # awning: striped orange/white, sloping out from the facade, with a scalloped valance and two arms
    aw = stripes('awning', (0.98, 0.42, 0.04), (0.98, 0.95, 0.9), width=0.55, axis=0)
    ay0, ay1, az0, az1, aw_w = D / 2 - 0.02, D / 2 - 3.6, 3.6, 2.75, 15.0
    a = tri_obj('awning', [(-aw_w / 2, ay0, az0), (aw_w / 2, ay0, az0), (aw_w / 2, ay1, az1), (-aw_w / 2, ay1, az1)], [(0, 1, 2, 3)], aw, root, solid=0.03)
    n_sc = 26
    for k in range(n_sc):
        sx = -aw_w / 2 + (k + 0.5) * aw_w / n_sc
        sc = cyl(f'scallop{k}', aw_w / n_sc / 2, aw_w / n_sc / 2, 0.02, (sx, ay1 - 0.01, az1 - 0.02), aw, seg=16, rot=(rad(90), 0, 0))
        parent_keep(sc, root, sc.location.copy())
    iron = pbr('iron', rgb=(0.05, 0.06, 0.06), rough=0.4, metal=0.8)
    for sx in (-1, 1):
        av = Vector((sx * aw_w * 0.45, ay1 + 0.1, az1)) - Vector((sx * aw_w * 0.45, ay0, az0 - 1.3))
        arm = box(f'aw_arm{sx}', (0.05, 0.05, av.length), (Vector((sx * aw_w * 0.45, ay0, az0 - 1.3)) + Vector((sx * aw_w * 0.45, ay1 + 0.1, az1))) / 2, iron)
        arm.rotation_euler = Vector((0, 0, 1)).rotation_difference(av.normalized()).to_euler(); parent_keep(arm, root, arm.location.copy())
    # string lights: two iron poles at the front corners, a sagging line of warm bulbs to the awning
    bulb = glow('string_bulb', (1.0, 0.78, 0.45), 5.0); wire = pbr('wire', rgb=(0.03, 0.03, 0.03), rough=0.5)
    for sx in (-1, 1):
        pole = cyl(f'lpole{sx}', 0.04, 0.04, 3.6, (sx * (W / 2 - 0.2), fy + 0.35, 1.8), iron, seg=10); parent_keep(pole, root, pole.location.copy())
        a0 = Vector((sx * (W / 2 - 0.2), fy + 0.35, 3.55)); a1 = Vector((sx * 1.0, ay1 + 0.05, az1 + 0.02))
        pts = [a0.lerp(a1, t) - Vector((0, 0, math.sin(t * math.pi) * 0.45)) for t in [i / 10 for i in range(11)]]
        wo = tube(f'lwire{sx}', [tuple(p) for p in pts], 0.008, wire, root)
        for i, p in enumerate(pts[1:-1]):
            b = sphere(f'lbulb{sx}{i}', 0.045, p - Vector((0, 0, 0.06)), bulb, seg=10, ring=6); parent_keep(b, root, b.location.copy())
    # tables + chairs (0 = the rival's table at the front, 1 = the townspeople's table next to it)
    T = [(-1.0, -2.2), (0.8, -4.55), (-5.6, -2.8), (5.8, 0.8), (-4.2, 2.6)]
    tables, seats = [], []
    for i, (tx, ty) in enumerate(T):
        bistro_table(f'ctable{i}', (tx, ty, 0), root)
        ss = []
        n = 3 if i != 0 else 2
        angs = [210, 270, 330] if i == 1 else [90 + k * 360 / n + i * 25 for k in range(n)]   # table 1: everyone faces north (the café)
        for k, angd in enumerate(angs):
            ang = rad(angd)
            cx, cy = tx + math.cos(ang) * 0.72, ty + math.sin(ang) * 0.72
            face = math.atan2(ty - cy, tx - cx) + math.pi / 2        # Toon faces -Y: rot_z so it faces the table
            bistro_chair(f'cchair{i}{k}', (cx, cy, 0), face, root)
            ss.append(((cx, cy, 0), face))
        tables.append((tx, ty, 0.76)); seats.append(ss)
        for k in range(2 if i else 1):
            a = rad(30 + 140 * k + i * 40)
            coffee_cup(f'cup{i}{k}', (tx + math.cos(a) * 0.22, ty + math.sin(a) * 0.22, 0.76), root)
        vz = cyl(f'vase{i}', 0.03, 0.04, 0.12, (tx - 0.12, ty + 0.15, 0.82), pbr('vase_glass', rgb=(0.6, 0.8, 0.9), rough=0.05), seg=12)
        parent_keep(vz, root, vz.location.copy())
        fl = sphere(f'vflower{i}', 0.045, (tx - 0.12, ty + 0.15, 0.93), pbr('geranium', rgb=(0.95, 0.12, 0.15), rough=0.6), seg=10, ring=8)
        parent_keep(fl, root, fl.location.copy())
    # an orange umbrella over the far table
    tx, ty = T[3]
    pole = cyl('umb_pole', 0.025, 0.025, 2.4, (tx, ty, 1.2), pbr('brass', rgb=(0.85, 0.62, 0.25), rough=0.25, metal=1.0), seg=10)
    parent_keep(pole, root, pole.location.copy())
    um = cyl('umbrella', 1.4, 0.05, 0.5, (tx, ty, 2.35), stripes('umb_stripes', (0.98, 0.42, 0.04), (0.98, 0.95, 0.9), width=0.35, axis=0), seg=16, smooth=False)
    parent_keep(um, root, um.location.copy())
    # plants
    for k, (px, py, kind, s) in enumerate([(-W / 2 + 0.7, fy + 0.8, 'lemon', 1.0), (W / 2 - 0.7, fy + 0.8, 'lemon', 1.05),
                                           (-W / 2 + 0.6, D / 2 - 0.8, 'geranium', 1.2), (W / 2 - 0.6, D / 2 - 0.8, 'geranium', 1.2),
                                           (-7.2, D / 2 - 0.6, 'lemon', 0.9), (7.4, D / 2 - 0.6, 'geranium', 1.0)]):
        pot_plant(f'plant{k}', (px, py, 0), root, kind, s)
    for k in range(9):    # geranium boxes on the balustrade rail
        bx = -W / 2 + 1.2 + k * (W - 2.4) / 8
        pb = box(f'fbox{k}', (0.7, 0.24, 0.18), (bx, fy, 1.09), pbr('pot_terra', 'clay_roof_tiles', scale=0.4, rgb=(0.75, 0.35, 0.2), tint=(1.0, 0.6, 0.45)), bevel=0.02)
        parent_keep(pb, root, pb.location.copy())
        for j in range(5):
            fl = sphere(f'fbf{k}{j}', 0.07, (bx - 0.26 + j * 0.13, fy + (0.04 if j % 2 else -0.04), 1.22 + (j % 2) * 0.04),
                          pbr('geranium', rgb=(0.95, 0.12, 0.15), rough=0.6) if j % 2 == 0 else pbr('gleaf', rgb=(0.12, 0.42, 0.15), rough=0.7), seg=10, ring=8)
            parent_keep(fl, root, fl.location.copy())
    # the table lamp on the rival's table
    lp = lamp('table_lamp'); tx, ty, tz = tables[0]
    bpy.context.view_layer.update()
    M = root.matrix_world.copy()
    world = lambda p: M @ Vector(p)
    lp.location = world((tx + 0.18, ty + 0.12, tz))
    return dict(root=root, z=z, table=[world(t) for t in tables], seats=[[(world(p), r + rot) for p, r in ss] for ss in seats],
                lamp=lp, world=world, front_y=fy, W=W, D=D)

def moon(direction, dist=9000.0, size_deg=3.2, rgb=(0.86, 0.89, 0.96), strength=1.0, alpha=0.82, sun_dir=None):
    """Pale daytime moon (bigger than life so it reads in a vertical frame); visible to the camera only. It is a gibbous
    moon lit from the sun's side with a soft terminator, so it never reads as a second sun."""
    d = Vector(direction).normalized(); r = dist * math.tan(rad(size_deg) / 2)
    S = Vector(sun_dir) if sun_dir else Vector((0, -math.cos(rad(34)), math.sin(rad(34))))
    side = (S - d * S.dot(d)); side = side.normalized() if side.length > 1e-4 else Vector((1, 0, 0))
    Ldir = (side * 0.8 - d * 0.45).normalized()
    m, nt = _nt('Moon'); nt.nodes.clear(); N, Ln = nt.nodes, nt.links
    o = N.new('ShaderNodeOutputMaterial'); e = N.new('ShaderNodeEmission'); tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.2; nz.inputs['Detail'].default_value = 4
    Ln.new(tc.outputs['Object'], nz.inputs['Vector'])
    cr = N.new('ShaderNodeMapRange'); cr.inputs['From Min'].default_value = 0.42; cr.inputs['From Max'].default_value = 0.6
    cr.inputs['To Min'].default_value = 0.6; cr.inputs['To Max'].default_value = 1.0; Ln.new(nz.outputs['Fac'], cr.inputs['Value'])
    cm = N.new('ShaderNodeMix'); cm.data_type = 'RGBA'; cm.blend_type = 'MULTIPLY'; cm.inputs['Factor'].default_value = 1.0
    cm.inputs[6].default_value = (*rgb, 1); Ln.new(cr.outputs[0], cm.inputs[7])
    Ln.new(cm.outputs[2], e.inputs['Color']); e.inputs['Strength'].default_value = strength * gain()
    g = N.new('ShaderNodeNewGeometry'); dt = N.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'
    dt.inputs[1].default_value = tuple(Ldir); Ln.new(g.outputs['Normal'], dt.inputs[0])
    lit = N.new('ShaderNodeMapRange'); lit.inputs['From Min'].default_value = -0.12; lit.inputs['From Max'].default_value = 0.12
    lit.inputs['To Max'].default_value = alpha; Ln.new(dt.outputs['Value'], lit.inputs['Value'])
    Ln.new(lit.outputs[0], mx.inputs['Fac']); Ln.new(tr.outputs[0], mx.inputs[1]); Ln.new(e.outputs[0], mx.inputs[2]); Ln.new(mx.outputs[0], o.inputs['Surface'])
    s = sphere('moon', r, tuple(d * dist), m, seg=32, ring=16)
    for a in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_volume_scatter', 'visible_shadow'):
        setattr(s, a, False)
    return s

def moon_from(origin, azim_deg, elev_deg, dist=9000.0, **kw):
    """Moon seen from origin at a compass azimuth (0 = south, +90 = east) and elevation."""
    a, e = rad(azim_deg), rad(elev_deg)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    o = moon(d, dist, **kw); o.location = Vector(origin) + d * dist; return o

def bare_frame(pivot):
    """Shot 4 continuity: the A-frame stands empty on the ledge (no panel, no backing, no ribs) until shot 7."""
    for o in pivot.children_recursive:
        o.hide_render = True
    return pivot

def hat(name='mayor_hat', rgb=(0.06, 0.09, 0.2), band=(0.45, 0.06, 0.08), size=1.0):
    """Felt hat (flat toon colour + ink) for the mayor to hold on in the rotor wind / hold in his hands.
    Root at the brim centre; crown up +Z."""
    root = bpy.data.objects.new(name, None); link(root)
    m = toon(name + '_felt', rgb); b = toon(name + '_band', band)
    s = size
    br = cyl(name + '_brim', 0.2 * s, 0.2 * s, 0.022 * s, (0, 0, 0.011 * s), m, seg=32); br.scale = (1, 1.12, 1)
    cr = cyl(name + '_crown', 0.125 * s, 0.11 * s, 0.13 * s, (0, 0, 0.085 * s), m, seg=32); cr.scale = (1, 1.1, 1)
    bd = cyl(name + '_hband', 0.128 * s, 0.124 * s, 0.035 * s, (0, 0, 0.04 * s), b, seg=32); bd.scale = (1, 1.1, 1)
    for p in (br, cr, bd): p.parent = root; outline(p, 0.008 * s)
    return root

def hat_on_head(t):
    """Local (root-space) position of a hat sitting on the top of a toon's head."""
    return Vector((0, 0, t.head_z + t.r * 0.86))

# ---------------------------------------------------------------- helicopter + panel
def helicopter(name='heli', rgb=(0.82, 0.06, 0.05)):
    """Red utility helicopter (about 11 m long). Root at the skids' bottom centre, nose to -Y. Returns dict with root, rotor
    (spin about Z), tail_rotor (spin about X), hook (local point under the belly for the cable)."""
    root = bpy.data.objects.new(name, None); link(root)
    red = pbr('heli_red', rgb=rgb, rough=0.25, metal=0.3); white = pbr('heli_white', rgb=(0.93, 0.93, 0.92), rough=0.3)
    glass = pbr('heli_glass', rgb=(0.05, 0.1, 0.16), rough=0.03, metal=0.5); dark = pbr('heli_dark', rgb=(0.06, 0.06, 0.07), rough=0.4, metal=0.6)
    P = []
    body = sphere(name + '_body', 1.0, (0, -0.2, 1.75), red, scale=(1.15, 2.2, 1.05)); P.append(body)
    P.append(sphere(name + '_glass', 1.0, (0, -1.05, 1.95), glass, scale=(1.0, 1.35, 0.8)))
    P.append(box(name + '_stripe', (2.36, 3.0, 0.18), (0, 0.2, 1.35), white, bevel=0.08))
    P.append(cyl(name + '_boom', 0.38, 0.14, 5.5, (0, 3.9, 2.05), red, seg=20, rot=(rad(-90 + 3), 0, 0)))
    P.append(box(name + '_fin', (0.1, 0.9, 1.5), (0, 6.6, 2.75), red, bevel=0.04, rot=(rad(-18), 0, 0)))
    P.append(box(name + '_hstab', (1.5, 0.45, 0.07), (0, 6.2, 2.15), red, bevel=0.02))
    P.append(cyl(name + '_engine', 0.55, 0.45, 1.6, (0, 0.6, 2.85), red, seg=20, rot=(rad(90), 0, 0)))
    P.append(cyl(name + '_mast', 0.1, 0.1, 0.6, (0, 0, 3.3), dark, seg=12))
    for sx in (-1, 1):
        P.append(cyl(f'{name}_skid{sx}', 0.07, 0.07, 4.2, (sx * 1.05, -0.2, 0.07), dark, seg=10, rot=(rad(90), 0, 0)))
        for yy in (-1.2, 0.8):
            st = box(f'{name}_strut{sx}{yy}', (0.08, 0.08, 1.1), (sx * 0.85, yy, 0.6), dark, rot=(0, rad(sx * 20), 0)); P.append(st)
    for p in P: p.parent = root
    rotor = bpy.data.objects.new(name + '_rotor', None); link(rotor); parent_keep(rotor, root, (0, 0, 3.62))
    for k in range(4):
        bl = box(f'{name}_blade{k}', (5.2, 0.28, 0.05), (2.6, 0, 0), dark, rot=(rad(4), 0, 0))
        piv = bpy.data.objects.new(f'{name}_bp{k}', None); link(piv); piv.parent = rotor; piv.rotation_euler = (0, 0, k * math.pi / 2)
        bl.parent = piv
    hub = cyl(name + '_hub', 0.22, 0.22, 0.2, (0, 0, 0), dark, seg=16); hub.parent = rotor
    # motion-blur disc so the spinning rotor reads at 12 fps
    dm, dnt = _nt('rotor_blur'); dnt.nodes.clear(); o = dnt.nodes.new('ShaderNodeOutputMaterial'); tr = dnt.nodes.new('ShaderNodeBsdfTransparent')
    df = dnt.nodes.new('ShaderNodeBsdfDiffuse'); df.inputs['Color'].default_value = (0.08, 0.08, 0.09, 1); mx = dnt.nodes.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = 0.1
    dnt.links.new(tr.outputs[0], mx.inputs[1]); dnt.links.new(df.outputs[0], mx.inputs[2]); dnt.links.new(mx.outputs[0], o.inputs['Surface'])
    disc = cyl(name + '_blur', 5.2, 5.2, 0.01, (0, 0, 0.02), dm, seg=48); disc.parent = rotor; disc.visible_shadow = False
    trot = bpy.data.objects.new(name + '_trotor', None); link(trot); parent_keep(trot, root, (0.18, 6.85, 2.95))
    for k in range(2):
        b = box(f'{name}_tb{k}', (0.03, 0.12, 1.3), (0, 0, 0), dark, rot=(k * math.pi / 2, 0, 0)); b.parent = trot
    hook = Vector((0, -0.2, 0.7))
    return dict(root=root, rotor=rotor, tail_rotor=trot, hook=hook)

def steel_panel(name='panel', w=4.0, h=2.5):
    """A mirror panel on its way up: polished steel face (+ glints) on a grey steel frame, with a 4-strap sling to one hook.
    Root at the sling's hook point; the panel hangs below it."""
    root = bpy.data.objects.new(name, None); link(root)
    steel = pbr('frame_steel', 'metal_plate', scale=1.5, rough=0.45, metal=0.9, tint=(0.55, 0.57, 0.6))
    drop = 2.2
    face = box(name + '_face', (w, 0.06, h), (0, -0.05, -drop - h / 2), steel_mirror()); face.parent = root
    back = box(name + '_back', (w + 0.2, 0.12, h + 0.2), (0, 0.04, -drop - h / 2), steel, bevel=0.03); back.parent = root
    strap = pbr('strap', rgb=(0.95, 0.75, 0.05), rough=0.6)
    for sx in (-1, 1):
        for sy in (-1, 1):
            tube(f'{name}_sling{sx}{sy}', [(0, 0, 0), (sx * (w / 2 - 0.15), sy * 0.06, -drop)], 0.025, strap, root)
    return root

# ---------------------------------------------------------------- cars + luggage
def car(name, rgb, seed=0):
    """Small two-box hatchback (about 3.6 m), nose to -Y, root at ground centre. Returns dict: root, wheels (spin about X),
    brake (material whose emission is keyed for brake lights), rack (local z of the roof rack top)."""
    root = bpy.data.objects.new(name, None); link(root)
    paint = pbr(name + '_paint', rgb=rgb, rough=0.2, metal=0.4)
    glass = pbr('car_glass', rgb=(0.08, 0.12, 0.16), rough=0.03, metal=0.4)
    chrome = pbr('chrome', rgb=(0.85, 0.86, 0.88), rough=0.12, metal=1.0); tyre = pbr('tyre', rgb=(0.03, 0.03, 0.03), rough=0.7)
    P = []
    lower = box(name + '_lower', (1.62, 3.5, 0.62), (0, 0, 0.62), paint, bevel=0.18); lower.modifiers.new('sub', 'SUBSURF').levels = 1; P.append(lower)
    # open cabin (roof + pillars + see-through glass) so the family inside shows through the windows
    P.append(box(name + '_roof', (1.42, 2.0, 0.1), (0, 0.3, 1.5), paint, bevel=0.05))
    for sx in (-1, 1):
        for yy, tilt in ((-0.72, -28), (1.28, 14)):
            P.append(box(f'{name}_pillar{sx}{yy}', (0.08, 0.1, 0.62), (sx * 0.66, yy + (0.12 if yy < 0 else -0.06), 1.2), paint, rot=(rad(tilt), 0, 0)))
        P.append(box(f'{name}_bpil{sx}', (0.07, 0.08, 0.56), (sx * 0.68, 0.3, 1.2), paint))
    gl, gnt = _nt('car_window'); gnt.nodes.clear(); go = gnt.nodes.new('ShaderNodeOutputMaterial')
    gt = gnt.nodes.new('ShaderNodeBsdfTransparent'); gg = gnt.nodes.new('ShaderNodeBsdfGlossy'); gg.inputs['Roughness'].default_value = 0.05
    gm = gnt.nodes.new('ShaderNodeMixShader'); gm.inputs['Fac'].default_value = 0.22
    gnt.links.new(gt.outputs[0], gm.inputs[1]); gnt.links.new(gg.outputs[0], gm.inputs[2]); gnt.links.new(gm.outputs[0], go.inputs['Surface'])
    for sx in (-1, 1):
        w = box(f'{name}_wins{sx}', (0.02, 1.9, 0.52), (sx * 0.69, 0.3, 1.2), gl); w.visible_shadow = False; P.append(w)
    w = box(name + '_win_front', (1.3, 0.02, 0.6), (0, -0.62, 1.2), gl, rot=(rad(-28), 0, 0)); w.visible_shadow = False; P.append(w)
    w = box(name + '_win_back', (1.3, 0.02, 0.56), (0, 1.25, 1.2), gl, rot=(rad(14), 0, 0)); w.visible_shadow = False; P.append(w)
    P.append(box(name + '_seatF', (1.3, 0.5, 0.12), (0, -0.15, 0.6), pbr('seat', rgb=(0.15, 0.13, 0.12), rough=0.8)))
    P.append(box(name + '_seatB', (1.3, 0.5, 0.12), (0, 0.8, 0.6), pbr('seat', rgb=(0.15, 0.13, 0.12), rough=0.8)))
    P.append(box(name + '_bumpF', (1.66, 0.14, 0.16), (0, -1.78, 0.38), chrome, bevel=0.05))
    P.append(box(name + '_bumpB', (1.66, 0.14, 0.16), (0, 1.78, 0.38), chrome, bevel=0.05))
    head = glow('headlight', (1.0, 0.95, 0.8), 2.0)
    for sx in (-1, 1):
        P.append(sphere(f'{name}_head{sx}', 0.13, (sx * 0.55, -1.74, 0.68), head, scale=(1, 0.5, 1), seg=16, ring=10))
    bm, bnt = _nt(name + '_brake'); p = bnt.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (0.5, 0.02, 0.02, 1)
    p.inputs['Emission Color'].default_value = (1.0, 0.05, 0.03, 1); p.inputs['Emission Strength'].default_value = 0.3 * gain()
    for sx in (-1, 1):
        P.append(box(f'{name}_tail{sx}', (0.3, 0.08, 0.2), (sx * 0.62, 1.76, 0.75), bm, bevel=0.03))
    wheels = []
    for k, (sx, sy) in enumerate([(-1, -1.15), (1, -1.15), (-1, 1.15), (1, 1.15)]):
        w = bpy.data.objects.new(f'{name}_wheel{k}', None); link(w); parent_keep(w, root, (sx * 0.74, sy, 0.31))
        t = cyl(f'{name}_tyre{k}', 0.31, 0.31, 0.22, (0, 0, 0), tyre, seg=24, rot=(0, rad(90), 0)); t.parent = w
        hc = cyl(f'{name}_hub{k}', 0.16, 0.16, 0.24, (0, 0, 0), chrome, seg=6, rot=(0, rad(90), 0), smooth=False); hc.parent = w
        wheels.append(w)
    for sx in (-1, 1):
        P.append(box(f'{name}_rack{sx}', (0.05, 1.9, 0.05), (sx * 0.55, 0.25, 1.53), chrome))
    for yy in (-0.5, 0.5, 1.0):
        P.append(box(f'{name}_rackx{yy}', (1.15, 0.05, 0.04), (0, 0.25 + yy * 0.9, 1.53), chrome))
    for p_ in P: p_.parent = root
    return dict(root=root, wheels=wheels, brake=p, rack=1.56)

def key_brake(c, f, on):
    c['brake'].inputs['Emission Strength'].default_value = (14.0 if on else 0.3) * gain()
    c['brake'].inputs['Emission Strength'].keyframe_insert('default_value', frame=f)

def suitcase(name, rgb, size=(0.55, 0.25, 0.4)):
    root = bpy.data.objects.new(name, None); link(root)
    b = box(name + '_body', size, (0, 0, size[2] / 2), pbr(name + '_mat', rgb=rgb, rough=0.45), bevel=0.04); b.parent = root
    h = box(name + '_handle', (0.16, 0.03, 0.05), (0, 0, size[2] + 0.03), pbr('tyre', rgb=(0.03, 0.03, 0.03), rough=0.7)); h.parent = root
    for sx in (-1, 1):
        s = box(f'{name}_strap{sx}', (0.04, size[1] + 0.01, size[2] + 0.01), (sx * size[0] * 0.3, 0, size[2] / 2), pbr('strap_brown', rgb=(0.3, 0.17, 0.08), rough=0.6)); s.parent = root
    return root

def crib(name='crib'):
    """Small wooden baby crib (1.0 x 0.55 x 0.7), root at the bottom centre."""
    root = bpy.data.objects.new(name, None); link(root)
    wood = pbr('crib_wood', 'coated_pine', scale=0.6, rgb=(0.9, 0.85, 0.75), tint=(1.0, 0.95, 0.85))
    P = [box(name + '_base', (1.0, 0.55, 0.06), (0, 0, 0.2), wood)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            P.append(box(f'{name}_post{sx}{sy}', (0.05, 0.05, 0.75), (sx * 0.48, sy * 0.25, 0.375), wood))
        P.append(box(f'{name}_end{sx}', (0.04, 0.55, 0.45), (sx * 0.48, 0, 0.45), wood))
    for sy in (-1, 1):
        P.append(box(f'{name}_rail{sy}', (1.0, 0.04, 0.04), (0, sy * 0.25, 0.7), wood))
        for k in range(9):
            P.append(box(f'{name}_slat{sy}{k}', (0.025, 0.025, 0.48), (-0.4 + k * 0.1, sy * 0.25, 0.46), wood))
    P.append(box(name + '_blanket', (0.9, 0.46, 0.08), (0, 0, 0.27), pbr('blanket', rgb=(0.55, 0.75, 0.95), rough=0.9), bevel=0.03))
    for p in P: p.parent = root
    return root

def rocking_horse(name='rhorse'):
    """Painted wooden rocking horse (about 0.9 m long), root at the bottom centre, facing -X."""
    root = bpy.data.objects.new(name, None); link(root)
    wood = pbr('rh_wood', 'coated_pine', scale=0.5, rgb=(0.95, 0.95, 0.92), tint=(1.0, 0.98, 0.95))
    red = pbr('rh_red', rgb=(0.8, 0.1, 0.08), rough=0.4); mane = pbr('rh_mane', rgb=(0.15, 0.08, 0.04), rough=0.8)
    P = [sphere(name + '_body', 0.2, (0, 0, 0.55), wood, scale=(1.8, 0.8, 0.9), seg=24, ring=16),
         sphere(name + '_neck', 0.1, (-0.32, 0, 0.7), wood, scale=(1, 0.8, 1.8), seg=16, ring=12),
         sphere(name + '_head', 0.1, (-0.42, 0, 0.85), wood, scale=(1.7, 0.75, 0.9), seg=16, ring=12),
         box(name + '_mane', (0.2, 0.05, 0.25), (-0.27, 0, 0.82), mane, bevel=0.02, rot=(0, rad(-30), 0)),
         box(name + '_saddle', (0.22, 0.34, 0.05), (0.02, 0, 0.72), red, bevel=0.02)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            P.append(cyl(f'{name}_leg{sx}{sy}', 0.03, 0.025, 0.42, (sx * 0.22, sy * 0.1, 0.3), wood, seg=10, rot=(sy * rad(8), sx * rad(-12), 0)))
    for sy in (-1, 1):   # rockers: shallow arcs
        pts = [(math.sin(a) * 0.55, sy * 0.13, 0.62 - math.cos(a) * 0.55) for a in [rad(v) for v in range(-45, 46, 15)]]
        P.append(tube(f'{name}_rocker{sy}', pts, 0.025, red))
    for p in P: p.parent = root
    return root

def puff_mat():
    key = ('puff',)
    if key in _M: return _M[key]
    m, nt = _nt('SnowPuff'); nt.nodes.clear(); N, Ln = nt.nodes, nt.links
    o = N.new('ShaderNodeOutputMaterial'); d = N.new('ShaderNodeBsdfDiffuse'); d.inputs['Color'].default_value = (0.88, 0.92, 1.0, 1)
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.45
    mr = N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.05; mr.inputs['To Max'].default_value = 0.8
    Ln.new(lw.outputs['Facing'], mr.inputs['Value']); Ln.new(mr.outputs[0], mx.inputs['Fac'])
    Ln.new(d.outputs[0], mx.inputs[1]); Ln.new(tr.outputs[0], mx.inputs[2]); Ln.new(mx.outputs[0], o.inputs['Surface'])
    _M[key] = m; return m

def spruce_mesh(name='spruce_mesh', up_y=False):
    """One snowy spruce (about 10 m): trunk, four needle tiers, a snow cap on each tier. up_y=True builds it along +Y,
    which is what lib's hair particles (rotation GLOB_Z) turn to world +Z (tested)."""
    if name in bpy.data.meshes: return bpy.data.meshes[name]
    bm = bmesh.new(); mats = []
    def cone(r1, r2, d, z, segs, mi):
        g = bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r1, radius2=r2, depth=d)
        bmesh.ops.translate(bm, vec=(0, 0, z), verts=g['verts'])
        for f in {f for v in g['verts'] for f in v.link_faces}: f.material_index = mi
    cone(0.3, 0.2, 2.4, 1.0, 8, 0)
    for r, z in [(2.5, 3.2), (2.0, 5.2), (1.4, 7.0), (0.75, 8.5)]:
        cone(r, 0.0, 3.2, z, 10, 1)
        cone(r * 0.62, 0.0, 1.3, z + 1.05, 10, 2)
    if up_y: bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(rad(-90), 3, 'X'))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(pbr('bark', rgb=(0.25, 0.16, 0.1)))
    me.materials.append(pbr('spruce', rgb=(0.06, 0.2, 0.12), rough=0.85))
    me.materials.append(pbr('snowcap', rgb=(0.93, 0.95, 1.0), rough=0.6))
    return me

def fix_forest(terrain_obj):
    """lib.forest() bug: its collection instancing picks ONE part per particle and lays it on its side, so the forest renders
    as scattered green shards. Re-point the same particle system (same density map, count, sizes) at a whole spruce built
    along +X so it stands upright."""
    mod = terrain_obj.modifiers.get('forest')
    if mod is None: return None
    st = mod.particle_system.settings
    proto = bpy.data.objects.new('spruce_proto', spruce_mesh('spruce_mesh_y', up_y=True)); link(proto)
    proto.location = (0, 0, -2000)
    st.render_type = 'OBJECT'; st.instance_object = proto; st.particle_size = 1.3; st.size_random = 0.45
    st.phase_factor_random = 0.0; st.rotation_factor_random = 0.0
    return st

def spruces(points, seed=1, name='spr'):
    """Upright snowy spruces at world (x, y[, scale]) points, sitting on the terrain (one shared mesh, linked copies).
    Use instead of lib.forest() near the camera: up close lib's particle pines read as flat green shards."""
    me = spruce_mesh()
    rnd = random.Random(seed); out = []
    for k, p in enumerate(points):
        sc = p[2] if len(p) > 2 else rnd.uniform(0.7, 1.4)
        o = bpy.data.objects.new(f'{name}{k}', me); link(o)
        o.location = (p[0], p[1], height(p[0], p[1]) - 0.3); o.scale = (sc, sc, sc * rnd.uniform(0.9, 1.2)); o.rotation_euler = (0, 0, rnd.uniform(0, 6.3))
        out.append(o)
    return out

def snow_flakes(name, centre, n=140, seed=3, r1=14.0, f0=6, f1=41, height=(0.1, 3.2), size=(0.025, 0.06)):
    """Fine snow whipped outwards by rotor wash: small flakes racing from centre past everything, tumbling up and down."""
    rnd = random.Random(seed); out = []
    mat = pbr('flake', rgb=(0.92, 0.95, 1.0), rough=0.7); c = Vector(centre)
    for k in range(n):
        a = rnd.uniform(0, math.tau); st = rnd.randint(f0, max(f0, f1 - 8)); life = rnd.randint(6, 14); en = min(f1, st + life)
        z0 = rnd.uniform(*height) * 0.3; z1 = rnd.uniform(*height)
        d0 = rnd.uniform(1.0, 4.0); d1 = d0 + rnd.uniform(0.5, 1.0) * r1
        o = sphere(f'{name}{k}', rnd.uniform(*size), c, mat, seg=8, ring=6); o.visible_shadow = False
        dv = Vector((math.cos(a), math.sin(a), 0))
        for f, p, sc in ((f0, c + dv * d0 + Vector((0, 0, z0)), 0.001), (st, c + dv * d0 + Vector((0, 0, z0)), 1.0),
                         (en, c + dv * d1 + Vector((0, 0, z1)), 1.0), (min(f1, en + 1), c + dv * d1 + Vector((0, 0, z1)), 0.001)):
            o.location = p; o.scale = (sc,) * 3; o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
        if st > f0:
            o.scale = (0.001,) * 3; o.keyframe_insert('scale', frame=st - 1)
        out.append(o)
    return out

def snow_puffs(name, centre, n=46, seed=2, r0=1.0, r1=11.0, f0=1, f1=40, rise=3.0, size=(0.4, 1.1)):
    """Rotor wash: snow puffs that blast outwards and up from centre between frames f0 and f1, growing then fading out."""
    rnd = random.Random(seed); out = []
    mat = puff_mat()
    tex = bpy.data.textures.get('puff_clouds') or bpy.data.textures.new('puff_clouds', 'CLOUDS')
    tex.noise_scale = 0.45
    c = Vector(centre)
    for k in range(n):
        a = rnd.uniform(0, math.tau); s = rnd.uniform(*size); d0 = rnd.uniform(0.6, 1.0) * r0; d1 = rnd.uniform(0.6, 1.0) * r1
        st = f0 + rnd.randint(0, max(1, (f1 - f0) // 3)); en = min(f1, st + rnd.randint((f1 - f0) // 2, f1 - f0))
        o = sphere(f'{name}{k}', 1.0, c, mat, seg=16, ring=10); o.visible_shadow = False
        dm = o.modifiers.new('lumpy', 'DISPLACE'); dm.texture = tex; dm.strength = 0.55; dm.texture_coords = 'LOCAL'
        o.rotation_euler = (rnd.uniform(0, 6), rnd.uniform(0, 6), rnd.uniform(0, 6))
        dirv = Vector((math.cos(a), math.sin(a), 0))
        o.location = c + dirv * d0; o.scale = (0.001,) * 3; o.keyframe_insert('location', frame=f0); o.keyframe_insert('scale', frame=f0)
        o.location = c + dirv * d0; o.scale = (0.001,) * 3; o.keyframe_insert('location', frame=st); o.keyframe_insert('scale', frame=st)
        mid = (st + en) // 2
        o.location = c + dirv * (d0 + d1) * 0.5 + Vector((0, 0, rise * 0.5)); o.scale = (s, s, s * 0.7); o.keyframe_insert('location', frame=mid); o.keyframe_insert('scale', frame=mid)
        o.location = c + dirv * d1 + Vector((0, 0, rise * rnd.uniform(0.6, 1.2))); o.scale = (0.001,) * 3; o.keyframe_insert('location', frame=en); o.keyframe_insert('scale', frame=en)
        out.append(o)
    return out

# ---------------------------------------------------------------- village lane + road out of the valley
def lane(start, length=46.0, width=5.0, seed=8, clear=True, bend=1, open_end=6.0):
    """A narrow cobbled village lane running north (+Y) from start, lined with old stone houses (lib.house) on both sides,
    ending in a bend (bend=+1 turns east, -1 west). Returns dict: z, pts (the centre line as world points, incl. the bend)."""
    x0, y0 = start; z0 = height(x0, y0)
    if clear: clear_near((x0, y0 + length / 2), length * 0.75 + 8, ('house',))
    rnd = random.Random(seed)
    walls = [pbr('stone_a', 'old_stone_wall', scale=3, rough=0.85), pbr('plaster_a', 'plastered_wall_02', scale=3, rough=0.9, tint=(0.95, 0.9, 0.8)),
             pbr('stone_b', 'castle_wall_slates', scale=2.5, rough=0.85, tint=(0.9, 0.88, 0.85))]
    slate = pbr('slate', 'grey_roof_tiles', scale=2.5, rough=0.7, tint=(0.75, 0.78, 0.85))
    cob = pbr('lane_cobbles', 'cobblestone_floor_01', scale=1.6, rough=0.8, snow=0.35, snow_scale=1)
    # cobbled strip (thick so it never floats on the noisy floor) + snow banks along the walls
    box('lane_road', (width, length + 4, 1.0), (x0, y0 + length / 2, z0 - 0.42), cob)
    snowm = pbr('snowbank', rgb=(0.9, 0.93, 1.0), rough=0.6)
    for sx in (-1, 1):
        for k in range(int(length / 3)):
            sb = sphere(f'bank{sx}{k}', 0.6, (x0 + sx * (width / 2 - 0.1), y0 + 1.5 + k * 3 + rnd.uniform(-0.6, 0.6), z0 + 0.05), snowm, scale=(0.9, 2.2, 0.45), seg=12, ring=8)
    # houses: gable-end rows, doors facing the lane
    y = y0 - 4
    k = 0
    while y < y0 + length - open_end:
        for sx in (-1, 1):
            w = rnd.uniform(6.5, 9); d = rnd.uniform(6.5, 8); h = rnd.choice([6, 6.5, 9, 9.5])
            hx = x0 + sx * (width / 2 + d / 2 + 0.3)
            zmin = min(height(hx + dx, y + w / 2 + dy) for dx in (-d / 2, d / 2) for dy in (-w / 2, w / 2))
            house(f'lhouse{k}', w, d, h, (hx, y + w / 2, zmin - 0.4), rad(90) * sx * -1 + (0 if sx < 0 else 0), rnd.choice(walls), slate,
                    windows_lit=rnd.random() < 0.7)
            k += 1
        y += rnd.uniform(7.0, 9.0)
    # the bend: the lane opens to the valley floor and turns towards the road out
    end = Vector((x0, y0 + length, z0))
    pts = [Vector((x0, y0 - 6, z0)), Vector((x0, y0 + length * 0.5, z0)), end,
           end + Vector((bend * 6, 7, 0)), end + Vector((bend * 16, 10, 0)), end + Vector((bend * 40, 14, 0))]
    return dict(z=z0, pts=pts, end=end)

def road(pts, width=4.4, name='road', step=2.0):
    """Asphalt-and-snow ribbon road following the terrain through the given XY points (smooth polyline)."""
    asphalt = pbr('asphalt', 'brushed_concrete', scale=2, rgb=(0.3, 0.3, 0.32), rough=0.85, tint=(0.45, 0.45, 0.5), snow=0.25, snow_scale=2)
    bm = bmesh.new(); prev = None; dense = []
    for a, b in zip(pts[:-1], pts[1:]):
        n = max(1, int((Vector(b[:2]) - Vector(a[:2])).length / step))
        for i in range(n): dense.append(Vector(a[:2]).lerp(Vector(b[:2]), i / n))
    dense.append(Vector(pts[-1][:2]))
    rows = []
    for i, p in enumerate(dense):
        q = dense[min(i + 1, len(dense) - 1)] - dense[max(i - 1, 0)]
        side = Vector((-q.y, q.x)).normalized() * width / 2
        row = []
        for s in (-1, 1):
            xy = p + side * s; row.append(bm.verts.new((xy.x, xy.y, height(xy.x, xy.y) + 0.12)))
        rows.append(row)
    for a, b in zip(rows[:-1], rows[1:]): bm.faces.new((a[0], a[1], b[1], b[0]))
    o = mesh_obj(name, bm, asphalt); o.modifiers.new('t', 'SOLIDIFY').thickness = 0.3
    return o

def path_pose(pts, u):
    """Point and heading (rot_z for a -Y-facing object) at fraction u along a polyline."""
    segs = [(a, b, (b - a).length) for a, b in zip(pts[:-1], pts[1:])]; tot = sum(s[2] for s in segs); d = max(0.0, min(1.0, u)) * tot
    for a, b, l in segs:
        if d <= l or (a, b, l) == segs[-1]:
            t = d / l if l else 0; p = a.lerp(b, min(t, 1.0)); v = (b - a).normalized()
            return p, math.atan2(v.x, -v.y)
        d -= l
    return pts[-1], 0.0


# ====================================================================================================
# FX + PEOPLE: flares, sun sprite, light beams, patches, gears, joke sunglasses, crowd, true-elbow poses, dances/runs
# ====================================================================================================

SUN_ELEV, SUN_AZIM = 34.0, 0.0

GOLD = (1.0, 0.8, 0.56)          # warm low-sun white-gold: the lit square must read as sunlit SNOW, not sand

def sun_dir():
    """Unit vector from the scene towards the sun."""
    e, a = rad(SUN_ELEV), rad(SUN_AZIM)
    return Vector((math.sin(a) * math.cos(e) * -1 * 0, -math.cos(e), math.sin(e))).normalized()

def camera_only(o):
    for a in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_volume_scatter', 'visible_shadow'):
        setattr(o, a, False)
    return o

# ---------------------------------------------------------------- glow sprites
def flare_mat(name, rgb, strength=6.0, star=0.6, core_pow=3.0):
    """Radial soft glow with a 4-point star, on a 2x2 plane (object coords -1..1). Transparent elsewhere.
    Its 'Strength' input (node 'E') and 'Fac' multiplier (node 'AMT') can be keyframed."""
    m, nt = _nt(name); nt.nodes.clear(); N, Ln = nt.nodes, nt.links
    out = N.new('ShaderNodeOutputMaterial'); tc = N.new('ShaderNodeTexCoord')
    sep = N.new('ShaderNodeSeparateXYZ'); Ln.new(tc.outputs['Object'], sep.inputs[0])
    ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; Ln.new(tc.outputs['Object'], ln.inputs[0])
    inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; Ln.new(ln.outputs['Value'], inv.inputs[1]); inv.use_clamp = True
    core = N.new('ShaderNodeMath'); core.operation = 'POWER'; Ln.new(inv.outputs[0], core.inputs[0]); core.inputs[1].default_value = core_pow
    # star: thin cross |x*y| small
    ax = N.new('ShaderNodeMath'); ax.operation = 'MULTIPLY'; Ln.new(sep.outputs['X'], ax.inputs[0]); Ln.new(sep.outputs['Y'], ax.inputs[1])
    ab = N.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; Ln.new(ax.outputs[0], ab.inputs[0])
    st = N.new('ShaderNodeMath'); st.operation = 'MULTIPLY_ADD'; Ln.new(ab.outputs[0], st.inputs[0]); st.inputs[1].default_value = -60.0; st.inputs[2].default_value = 1.0; st.use_clamp = True
    st2 = N.new('ShaderNodeMath'); st2.operation = 'MULTIPLY'; Ln.new(st.outputs[0], st2.inputs[0]); Ln.new(inv.outputs[0], st2.inputs[1])
    st3 = N.new('ShaderNodeMath'); st3.operation = 'MULTIPLY'; Ln.new(st2.outputs[0], st3.inputs[0]); st3.inputs[1].default_value = star
    add = N.new('ShaderNodeMath'); add.operation = 'ADD'; add.use_clamp = True; Ln.new(core.outputs[0], add.inputs[0]); Ln.new(st3.outputs[0], add.inputs[1])
    amt = N.new('ShaderNodeMath'); amt.name = 'AMT'; amt.operation = 'MULTIPLY'; amt.use_clamp = True; Ln.new(add.outputs[0], amt.inputs[0]); amt.inputs[1].default_value = 1.0
    e = N.new('ShaderNodeEmission'); e.name = 'E'; e.inputs['Color'].default_value = (*rgb, 1); e.inputs['Strength'].default_value = strength * gain()
    t = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    Ln.new(amt.outputs[0], mx.inputs['Fac']); Ln.new(t.outputs[0], mx.inputs[1]); Ln.new(e.outputs[0], mx.inputs[2]); Ln.new(mx.outputs[0], out.inputs['Surface'])
    return m

def flare(name, size, loc, rgb=(1.0, 0.92, 0.75), strength=6.0, star=0.6, cam=None, mat=None, core_pow=3.0):
    """Camera-facing glow sprite (plane of half-size `size`)."""
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1.0)
    o = mesh_obj(name, bm, mat or flare_mat(name + '_m', rgb, strength, star, core_pow)); o.location = loc; o.scale = (size,) * 3
    camera_only(o)
    if cam is not None:
        c = o.constraints.new('TRACK_TO'); c.target = cam; c.track_axis = 'TRACK_Z'; c.up_axis = 'UP_Y'
    return o

def sun_sprite(cam, dist=6000, radius=70, origin=None):
    """The visible sun disc + halo far along the sun direction (the sky's own disc is off). Camera-only."""
    o = Vector(origin or (0.0, 0.0, 0.0)) + sun_dir() * dist
    core = flare('SunCore', radius, o, (1.0, 0.95, 0.82), strength=40, star=0.0, cam=cam, core_pow=0.35)
    halo = flare('SunHalo', radius * 6, o + sun_dir() * 10, (1.0, 0.86, 0.6), strength=3.0, star=0.9, cam=cam, core_pow=4.0)
    return core, halo

# ---------------------------------------------------------------- the beam and the golden patch
def beam_mat(name='BeamHaze', rgb=GOLD, strength=1.6, alpha=0.4):
    """Soft shaft of light in winter haze for the beam ribbon (UV u across, v along): bell profile across, quick fade-in at
    the mirror, gentle fade-out at the ground, a little drifting haze noise. Node 'AMT' (multiply, input 1) keys it on/off."""
    m, nt = _nt(name); nt.nodes.clear(); N, Ln = nt.nodes, nt.links
    out = N.new('ShaderNodeOutputMaterial')
    uv = N.new('ShaderNodeUVMap'); sep = N.new('ShaderNodeSeparateXYZ'); Ln.new(uv.outputs['UV'], sep.inputs[0])
    c = N.new('ShaderNodeMath'); c.operation = 'MULTIPLY_ADD'; Ln.new(sep.outputs['X'], c.inputs[0]); c.inputs[1].default_value = 2.0; c.inputs[2].default_value = -1.0
    ab = N.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; Ln.new(c.outputs[0], ab.inputs[0])
    inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; Ln.new(ab.outputs[0], inv.inputs[1]); inv.use_clamp = True
    prof = N.new('ShaderNodeMath'); prof.operation = 'POWER'; Ln.new(inv.outputs[0], prof.inputs[0]); prof.inputs[1].default_value = 1.25
    a1 = N.new('ShaderNodeMapRange'); Ln.new(sep.outputs['Y'], a1.inputs['Value']); a1.inputs['From Min'].default_value = 0.0; a1.inputs['From Max'].default_value = 0.04
    a2 = N.new('ShaderNodeMapRange'); Ln.new(sep.outputs['Y'], a2.inputs['Value']); a2.inputs['From Min'].default_value = 1.0; a2.inputs['From Max'].default_value = 0.8
    ln = N.new('ShaderNodeMath'); ln.operation = 'MULTIPLY'; Ln.new(a1.outputs['Result'], ln.inputs[0]); Ln.new(a2.outputs['Result'], ln.inputs[1])
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.03; nz.inputs['Detail'].default_value = 2.0
    Ln.new(tc.outputs['Object'], nz.inputs['Vector'])
    nmr = N.new('ShaderNodeMapRange'); Ln.new(nz.outputs['Fac'], nmr.inputs['Value']); nmr.inputs['To Min'].default_value = 0.7; nmr.inputs['To Max'].default_value = 1.2
    f1 = N.new('ShaderNodeMath'); f1.operation = 'MULTIPLY'; Ln.new(prof.outputs[0], f1.inputs[0]); Ln.new(ln.outputs[0], f1.inputs[1])
    f2 = N.new('ShaderNodeMath'); f2.operation = 'MULTIPLY'; Ln.new(f1.outputs[0], f2.inputs[0]); Ln.new(nmr.outputs['Result'], f2.inputs[1])
    f3 = N.new('ShaderNodeMath'); f3.operation = 'MULTIPLY'; Ln.new(f2.outputs[0], f3.inputs[0]); f3.inputs[1].default_value = alpha
    amt = N.new('ShaderNodeMath'); amt.name = 'AMT'; amt.operation = 'MULTIPLY'; amt.use_clamp = True; Ln.new(f3.outputs[0], amt.inputs[0]); amt.inputs[1].default_value = 1.0
    e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*rgb, 1); e.inputs['Strength'].default_value = strength * gain()
    t = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    Ln.new(amt.outputs[0], mx.inputs['Fac']); Ln.new(t.outputs[0], mx.inputs[1]); Ln.new(e.outputs[0], mx.inputs[2]); Ln.new(mx.outputs[0], out.inputs['Surface'])
    return m

def beam(start, end, w0=(4.0, 2.4), r1=24.0, name='Beam', mat=None, rows=24, cam=None):
    """The shaft of light from the mirror face to the ground patch: a soft ribbon along the beam axis that always turns its face
    to the camera (Locked Track on the axis), so it shows the cone's true width with a soft profile from any off-axis view.
    Origin at `start`, local +Z towards `end`: scale Z 0..1 grows it down the valley."""
    start, end = Vector(start), Vector(end); v = end - start
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap'); grid = []
    for j in range(rows + 1):
        s_ = j / rows; w = w0[0] + (r1 - w0[0]) * s_
        grid.append([bm.verts.new((-w, 0, s_ * v.length)), bm.verts.new((w, 0, s_ * v.length))])
    for j in range(rows):
        f = bm.faces.new((grid[j][0], grid[j][1], grid[j + 1][1], grid[j + 1][0]))
        for lp, uvv in zip(f.loops, [(0, j / rows), (1, j / rows), (1, (j + 1) / rows), (0, (j + 1) / rows)]): lp[uvl].uv = uvv
    o = mesh_obj(name, bm, mat or beam_mat()); o.location = start
    o.rotation_euler = v.normalized().to_track_quat('Z', 'Y').to_euler()
    camera_only(o)
    if cam is not None: face_cam(o, cam)
    return o

def face_cam(o, cam):
    c = o.constraints.new('LOCKED_TRACK'); c.target = cam; c.track_axis = 'TRACK_NEGATIVE_Y'; c.lock_axis = 'LOCK_Z'
    return c

def patch_light(target, towards, elev=62.0, dist=95.0, radius=27.0, irr=5.2, rgb=GOLD, blend=0.45):
    """The golden patch of reflected sun on the square: a soft spot from the mirror's side, placed below the shadow plane.
    irr = target irradiance (W/m^2, the sun lamp is 5)."""
    tgt = Vector(target); mir = Vector(towards)          # lit spot (world) and the mirror / reflector it comes from
    h = Vector((mir.x - tgt.x, mir.y - tgt.y, 0)).normalized()
    d = (h * math.cos(rad(elev)) + Vector((0, 0, math.sin(rad(elev))))).normalized()
    li = bpy.data.lights.new('Patch', 'SPOT'); li.energy = irr * 4 * math.pi * dist * dist; li.color = rgb
    li.spot_size = 2 * math.atan(radius * math.sin(rad(elev)) / dist) + 0.0; li.spot_blend = blend; li.shadow_soft_size = 1.5
    o = bpy.data.objects.new('Patch', li); link(o); o.location = tgt + d * dist; aim(o, tgt)
    return o

def gold_film(centre, radius=(25.0, 28.0), albedo=(1.0, 0.85, 0.6), fac=0.5, name='GoldFilm'):
    """A soft golden film on the square under the patch: filters the cold sky light out of the lit cobbles so the patch reads
    gold, not pale pink-white. Elliptic soft disc 2 cm above the cobbles; no shadows. Node 'AMT' keys it with the light."""
    c = Vector(centre); c.z = height(c.x, c.y) + 0.05 + 0.2 + 0.02     # centre = (x, y) of a cobbled square (village())
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=64, radius=1.0)
    o = mesh_obj(name, bm); o.location = c; o.scale = (radius[0], radius[1], 1)
    m, nt = _nt(name + '_m'); nt.nodes.clear(); N, Ln = nt.nodes, nt.links
    out = N.new('ShaderNodeOutputMaterial'); tc = N.new('ShaderNodeTexCoord')
    ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; Ln.new(tc.outputs['Object'], ln.inputs[0])
    mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; Ln.new(ln.outputs['Value'], mr.inputs['Value'])
    mr.inputs['From Min'].default_value = 1.0; mr.inputs['From Max'].default_value = 0.55
    f = N.new('ShaderNodeMath'); f.operation = 'MULTIPLY'; Ln.new(mr.outputs['Result'], f.inputs[0]); f.inputs[1].default_value = fac
    amt = N.new('ShaderNodeMath'); amt.name = 'AMT'; amt.operation = 'MULTIPLY'; amt.use_clamp = True; Ln.new(f.outputs[0], amt.inputs[0]); amt.inputs[1].default_value = 1.0
    d = N.new('ShaderNodeBsdfDiffuse'); d.inputs['Color'].default_value = (*albedo, 1)
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    Ln.new(amt.outputs[0], mx.inputs['Fac']); Ln.new(tr.outputs[0], mx.inputs[1]); Ln.new(d.outputs[0], mx.inputs[2]); Ln.new(mx.outputs[0], out.inputs['Surface'])
    o.data.materials.append(m); o.visible_shadow = False
    return o

# ---------------------------------------------------------------- mirror machinery
def motor_gear(mroot):
    """A toothed gear on the motor's outer face (spins about the axle axis = root local X)."""
    m = pbr('gear_steel', rgb=(0.62, 0.64, 0.68), rough=0.35, metal=1.0)
    g = cyl('motor_gear', 0.3, 0.3, 0.08, (0, 0, 0), m, seg=24, rot=(0, rad(90), 0))
    holder = bpy.data.objects.new('gear_holder', None); link(holder); holder.parent = mroot
    holder.location = (2.29, 0.25, PIVOT_H)
    g.parent = holder; g.location = (0, 0, 0)
    for k in range(12):
        a = k / 12 * math.tau
        t = box(f'gear_tooth{k}', (0.08, 0.09, 0.09), (0, math.cos(a) * 0.33, math.sin(a) * 0.33), m); t.parent = holder
        t.rotation_euler = (a, 0, 0)
    sp = cyl('gear_spoke', 0.05, 0.05, 0.62, (0.045, 0, 0), pbr('gear_dark', rgb=(0.15, 0.15, 0.17), rough=0.5), seg=8, rot=(rad(90), 0, 0))
    sp.parent = holder
    return holder

def led_keys(frames, period=6, on=10.0, off=0.6):
    """Blink the control box LED (green) every `period` frames."""
    m = bpy.data.materials.get('led_green')
    if not m: return
    e = m.node_tree.nodes['Emission'].inputs['Strength']
    for f in range(1, frames + 1, period // 2):
        e.default_value = (on if (f // (period // 2)) % 2 == 0 else off) * gain()
        e.keyframe_insert('default_value', frame=f)
    constant(m.node_tree)

def constant(idb):
    ad = getattr(idb, 'animation_data', None)
    if not ad or not ad.action: return
    for fc in fcurves(ad.action):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

def fcurves(action):
    out = []
    for layer in getattr(action, 'layers', []):
        for st in layer.strips:
            for cb in getattr(st, 'channelbags', []): out += list(cb.fcurves)
    return out or list(getattr(action, 'fcurves', []))

# ---------------------------------------------------------------- joke sunglasses
def sunglasses(name='shades', s=1.0):
    """Joke party sunglasses: oversized star-shaped black lenses in a chunky gold frame. Built round an empty at the bridge,
    lenses in the XZ plane facing -Y (on a Toon of height 1.95; scale s for other heads)."""
    root = bpy.data.objects.new(name, None); link(root)
    frame = toon('shades_frame', (1.0, 0.78, 0.12)); lens = pbr('shades_lens', rgb=(0.02, 0.02, 0.03), rough=0.05, metal=0.3)
    for sx in (1, -1):
        for part, rr, mat, dy in (('f', 0.105, frame, 0.0), ('l', 0.082, lens, -0.012)):
            bm = bmesh.new(); vs = []
            for k in range(10):
                a = k / 10 * math.tau + math.pi / 2; r = rr if k % 2 == 0 else rr * 0.55
                vs.append(bm.verts.new((math.cos(a) * r, 0, math.sin(a) * r)))
            c = bm.verts.new((0, 0, 0))
            for k in range(10): bm.faces.new((c, vs[k], vs[(k + 1) % 10]))
            bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.02 if part == 'f' else 0.012)
            o = mesh_obj(f'{name}_{part}{sx}', bm, mat); o.parent = root; o.location = (sx * 0.12 * s, dy, 0); o.scale = (s, s, s)
            if part == 'f': outline(o, 0.008 * s)
    tube(name + '_bridge', [(0.05 * s, -0.005, 0.02 * s), (0, -0.012, 0.035 * s), (-0.05 * s, -0.005, 0.02 * s)], 0.011 * s, frame, root)
    for sx in (1, -1):
        tube(f'{name}_temple{sx}', [(sx * 0.2 * s, 0.01, 0.02 * s), (sx * 0.3 * s, 0.14 * s, 0.02 * s), (sx * 0.34 * s, 0.37 * s, 0.0)], 0.009 * s, frame, root)
    return root

def glasses_on_face(t):
    """Bridge location (root space) for glasses worn over a Toon's eyes."""
    p = t.surf(0, 0.12, 0.0); return Vector((0, p.y - 0.03 * t.h / 1.95, p.z))

def glasses_on_head(t):
    """Pushed up onto the head, in front of the hairline / hat / crown (clear of lib's fuller rival hair cap and its ink)."""
    return Vector((0, -t.r * 0.82, t.head_z + t.r * 0.75))

HEAD_ROT = (rad(-32), 0, 0)

# ---------------------------------------------------------------- extra people
BRIGHT = [(0.15, 0.55, 0.85), (0.9, 0.3, 0.45), (0.35, 0.75, 0.35), (0.95, 0.75, 0.15), (0.55, 0.35, 0.8)]

def child(i):
    rnd = random.Random(i * 13 + 2)
    looks = [dict(hat=(0.85, 0.25, 0.2)), dict(scarf=(0.2, 0.5, 0.8)), dict(hat=(0.3, 0.6, 0.3)), dict(scarf=(0.85, 0.7, 0.2))]
    return Toon(f'child{i}', h=rnd.uniform(1.0, 1.15), body=VILLAGER_COATS[(i + 1) % len(VILLAGER_COATS)], **looks[i % len(looks)])

# ---------------------------------------------------------------- pose helpers (root space, front = -Y)
def _sh(t, sx):
    return Vector((sx * t.tw * 0.48, 0, t.torso_top - 0.035 * t.h))

def _hp(t, sx):
    return Vector((sx * t.tw * 0.2, 0, t.hip_z + 0.03))

def arm_up(t, sx, lift=1.0, fwd=0.0, out=1.0):
    """Arm raised: lift 0 = hanging, 1 = straight up and out (cheer)."""
    h = t.h; sh = _sh(t, sx)
    hang_e = sh + Vector((sx * 0.07 * h, 0, -0.14 * h)); hang_h = sh + Vector((sx * 0.1 * h, -0.02, -0.29 * h))
    up_e = sh + Vector((sx * 0.15 * h * out, -0.02 - fwd * 0.08 * h, 0.12 * h)); up_h = sh + Vector((sx * 0.2 * h * out, -0.04 - fwd * 0.16 * h, 0.31 * h))
    return (hang_e.lerp(up_e, lift), hang_h.lerp(up_h, lift))

def leg(t, sx, knee_up=0.0, fwd=0.0, foot_z=None):
    """knee_up 0 = standing, 1 = knee high (dance / run). fwd moves the foot forward (-Y) or back (+Y) in metres."""
    h = t.h; hp = _hp(t, sx)
    k = hp + Vector((sx * 0.012 * h, -0.16 * h * knee_up + fwd * 0.5, -t.hip_z / 2 + 0.12 * h * knee_up))
    f = Vector((hp.x + sx * 0.03 * h, fwd, 0.012 * h + 0.16 * h * knee_up))
    if foot_z is not None: f.z = foot_z
    return (k, f)

def pose_true(t, armL=None, armR=None, legL=None, legR=None):
    """Toon.pose with REAL elbows/knees: lib limbs are 3-point NURBS (a quadratic curve) that only bends towards the middle
    point, so a raised arm can sink into the head. Convert each joint E to the control point 2E - (P0 + P2)/2 so the limb
    passes exactly through it."""
    def conv(j, p0):
        if j is None: return None
        e, end = Vector(j[0]), Vector(j[1]); return (2 * e - 0.5 * (p0 + end), end)
    t.pose(armL=conv(armL, _sh(t, 1)), armR=conv(armR, _sh(t, -1)), legL=conv(legL, _hp(t, 1)), legR=conv(legR, _hp(t, -1)))
    return t

def stand(t):
    t.pose(); return t

def dance_keys(t, f0, f1, base, rot=0.0, step=3, phase=0, style=0, hop=0.06):
    """Happy dance: alternate knees, arms pumping up, little hops and a side sway. Keys every `step` frames."""
    k = phase
    for f in range(f0, f1 + 1, step):
        a = 1 if k % 2 == 0 else -1
        up = 0.08 if True else 0
        t.root.location = Vector(base) + Vector((0, 0, hop if k % 2 == 0 else 0.0))
        t.root.rotation_euler = (0, a * rad(6), rot + a * rad(10))
        if style == 0:   # both arms up, alternating
            pose_true(t, armL=arm_up(t, 1, 1.0 if a > 0 else 0.7), armR=arm_up(t, -1, 0.7 if a > 0 else 1.0),
                   legL=leg(t, 1, 0.75 if a > 0 else 0.0), legR=leg(t, -1, 0.0 if a > 0 else 0.75))
        elif style == 1:  # arm waving over head
            pose_true(t, armL=arm_up(t, 1, 1.0, out=0.4 if a > 0 else 1.3), armR=arm_up(t, -1, 0.35),
                   legL=leg(t, 1, 0.5 if a > 0 else 0.0), legR=leg(t, -1, 0.0 if a > 0 else 0.5))
        else:             # face up to the light, arms wide open
            pose_true(t, armL=arm_up(t, 1, 0.75, out=1.4), armR=arm_up(t, -1, 0.75, out=1.4),
                   legL=leg(t, 1, 0.3 if a > 0 else 0.0), legR=leg(t, -1, 0.0 if a > 0 else 0.3))
        t.key(f); k += 1
    return t

def run_keys(t, f0, f1, path, step=2, phase=0, closed=False):
    """Run along a path of ground points (x, y, z): legs and arms swing, body leans into the run and faces travel direction."""
    n = (f1 - f0) // step + 1; pts = [Vector(p) for p in path]
    if closed: pts = pts + [pts[0]]
    seglen = [(pts[i + 1] - pts[i]).length for i in range(len(pts) - 1)]; tot = sum(seglen)
    for j in range(n):
        f = f0 + j * step; u = (j / max(1, n - 1)) * tot; i = 0
        while i < len(seglen) - 1 and u > seglen[i]: u -= seglen[i]; i += 1
        a, b = pts[i], pts[i + 1]; p = a.lerp(b, min(1, u / max(1e-6, seglen[i])))
        d = (b - a).normalized(); rz = math.atan2(d.x, -d.y)
        s = 1 if (j + phase) % 2 == 0 else -1
        t.root.location = p + Vector((0, 0, 0.04 if s > 0 else 0.0)); t.root.rotation_euler = (rad(8), 0, rz)
        h = t.h
        pose_true(t, armL=(_sh(t, 1) + Vector((0.06 * h, 0.08 * h * s, -0.12 * h)), _sh(t, 1) + Vector((0.08 * h, -0.1 * h * s, -0.2 * h))),
               armR=(_sh(t, -1) + Vector((-0.06 * h, -0.08 * h * s, -0.12 * h)), _sh(t, -1) + Vector((-0.08 * h, 0.1 * h * s, -0.2 * h))),
               legL=leg(t, 1, 0.8 if s > 0 else 0.0, fwd=-0.12 * h if s > 0 else 0.1 * h),
               legR=leg(t, -1, 0.0 if s > 0 else 0.8, fwd=0.1 * h if s > 0 else -0.12 * h))
        t.key(f)
    return t

# ---------------------------------------------------------------- camera rig
def cam_rig(loc, look, lens=30, fstop=4.0, focus=None):
    """Camera with a Track-To target empty (animate both for smooth drone moves) and an autofocus empty."""
    cam = camera(loc, look, lens=lens, focus=1.0, fstop=fstop)
    tgt = bpy.data.objects.new('CamTarget', None); link(tgt); tgt.location = look
    c = cam.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    fo = bpy.data.objects.new('CamFocus', None); link(fo); fo.location = focus if focus is not None else look
    cam.data.dof.focus_object = fo
    return cam, tgt, fo

def cam_key_rig(cam, tgt, f, loc, look, lens=None, fo=None, focus=None):
    cam.location = loc; cam.keyframe_insert('location', frame=f)
    tgt.location = look; tgt.keyframe_insert('location', frame=f)
    if lens is not None: cam.data.lens = lens; cam.data.keyframe_insert('lens', frame=f)
    if fo is not None and focus is not None: fo.location = focus; fo.keyframe_insert('location', frame=f)

def key_node(mat, node, inp, value, f):
    s = mat.node_tree.nodes[node].inputs[inp]; s.default_value = value; s.keyframe_insert('default_value', frame=f)

def smooth_all():
    """Bezier/auto easing on every action, including material and camera-data actions (lib.smooth_keys covers objects)."""
    smooth_keys()

def frame_for(mode, frames, b=None):
    return {'a': 1, 'b': b or (frames + 1) // 2, 'c': frames}[mode]

VIEW_F, VIEW_R = Vector((-0.819, 0.574, 0)), Vector((0.574, 0.819, 0))   # shot-12 camera: looking NW (forward), screen right

MAYOR_AT, MAYOR_ROT = (6.72, 11.03), rad(47)                    # the mayor has walked over to stand at his right

def arms_folded(t):
    h = t.h; sh = {sx: _sh(t, sx) for sx in (1, -1)}
    return dict(armL=(sh[1] + Vector((0.07 * h, -0.12 * h, -0.13 * h)), Vector((-t.tw * 0.22, -t.td * 0.72, t.torso_top - 0.15 * h))),
                armR=(sh[-1] + Vector((-0.07 * h, -0.12 * h, -0.13 * h)), Vector((t.tw * 0.22, -t.td * 0.76, t.torso_top - 0.12 * h))))

def shade_eyes(t, sx=-1):
    """One forearm flat over the brows like a visor (real joints: use with pose_true)."""
    h = t.h; sh = _sh(t, sx)
    return (Vector((sx * (t.r + 0.17 * h), -0.16 * h, t.head_z + 0.08 * h)), Vector((sx * 0.01 * h, -t.r * 1.22, t.head_z + t.r * 0.55)))


# ====================================================================================================
# SCENE helpers: ground probe, sunglasses on faces, show/hide keys, boxes, cat, light stripe, snowfall, brook, footbridge, cane, arm poses, paths, Track
# ====================================================================================================

SKIP = ('towns', 'rival', 'mayor', 'villager', 'shades', 'cat', 'snow', 'cane', 'Cam', 'Key', 'stripe')

def ground(x, y, top=400.0):
    """Highest surface under (x, y), skipping characters and loose props (feet and props sit exactly on it)."""
    dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene
    o = Vector((x, y, top))
    for _ in range(12):
        ok, loc, n, i, ob, m = sc.ray_cast(dg, o, Vector((0, 0, -1)))
        if not ok: return height(x, y)
        if ob.visible_camera and not ob.name.startswith(SKIP) and not ob.name.startswith('VillageShadow') and not ob.hide_render:
            return loc.z
        o = loc - Vector((0, 0, 0.001))
    return height(x, y)

def shades_on(sh, t, where='face'):
    """Parent a pair to the head (follows neck tilts): where = 'face' (over the eyes) or 'head' (pushed up)."""
    neck_rig(t)
    if where == 'face':
        p = glasses_on_face(t); rot = (0, 0, 0)
    else:
        p = glasses_on_head(t); rot = HEAD_ROT      # same spot as shot 12, in front of the fuller hair cap
    parent_keep(sh, t.neck_off, p); sh.rotation_euler = rot
    return sh

def vis_key(o, f, on):
    """Show/hide an object (and its children) from a frame on."""
    for ob in [o] + list(o.children_recursive):
        ob.hide_render = not on; ob.keyframe_insert('hide_render', frame=f)

def cardboard_box(name='shades_box', loc=(0, 0, 0), rot=0.0, size=(0.56, 0.42, 0.3), n_pairs=9):
    """Big open cardboard box brim-full of joke sunglasses (a few pairs spill over the rim)."""
    root = bpy.data.objects.new(name, None); link(root); root.location = loc; root.rotation_euler = (0, 0, rot)
    card = pbr('cardboard', 'coated_pine', scale=0.6, rgb=(0.62, 0.43, 0.24), rough=0.9, tint=(1.0, 0.72, 0.45), bump=0.3)
    inside = pbr('cardboard_in', rgb=(0.42, 0.28, 0.15), rough=0.95)
    w, d, h = size; th = 0.012; parts = []
    parts.append(box(name + '_floor', (w, d, th), (0, 0, th / 2), inside))
    for k, (sx, sy, lx, ly) in enumerate([(w, th, 0, -d / 2), (w, th, 0, d / 2), (th, d, -w / 2, 0), (th, d, w / 2, 0)]):
        parts.append(box(f'{name}_wall{k}', (sx, sy, h), (lx, ly, h / 2), card))
    # flaps folded open and down the outside
    for k, (sx, sy, lx, ly, rx, ry) in enumerate([(w, d * 0.48, 0, -d / 2 - d * 0.2, rad(-118), 0), (w, d * 0.48, 0, d / 2 + d * 0.2, rad(118), 0),
                                                  (w * 0.45, d, -w / 2 - w * 0.18, 0, 0, rad(118)), (w * 0.45, d, w / 2 + w * 0.18, 0, 0, rad(-118))]):
        fl = box(f'{name}_flap{k}', (sx, sy, th), (0, 0, 0), card)
        piv = bpy.data.objects.new(f'{name}_hinge{k}', None); link(piv)
        hx = (-w / 2 if lx < 0 else w / 2) if lx else 0; hy = (-d / 2 if ly < 0 else d / 2) if ly else 0
        piv.location = (hx, hy, h); piv.rotation_euler = (rx, ry, 0); piv.parent = root
        fl.parent = piv; fl.location = ((-sx / 2 if hx < 0 else sx / 2) if hx else 0, (-sy / 2 if hy < 0 else sy / 2) if hy else 0, 0)
    tape = pbr('tape', rgb=(0.75, 0.6, 0.4), rough=0.3)
    parts.append(box(name + '_tape', (0.06, d + 0.004, 0.08), (0, 0, h - 0.03), tape))
    for p in parts: p.parent = root
    # the pile of shades inside (heaped up above the rim)
    rnd = random.Random(7); pile = []
    for k in range(n_pairs):
        sh = sunglasses(f'{name}_pair{k}', s=0.62)
        sh.parent = root
        sh.location = (rnd.uniform(-w * 0.3, w * 0.3), rnd.uniform(-d * 0.28, d * 0.28), h * 0.55 + k * 0.022)
        sh.rotation_euler = (rad(rnd.uniform(60, 100)), rad(rnd.uniform(-20, 20)), rad(rnd.uniform(0, 360)))
        pile.append(sh)
    return root, pile

# ---------------------------------------------------------------- the cat
def cat(name='cat', fur=(0.52, 0.53, 0.58), chest=(0.95, 0.95, 0.93)):
    """Flat toon cat lying in a loaf, front = -Y, root at its belly. head pivot: rotate x>0 to rest the chin on its paws.
    Returns dict(root, head, eyes=[L, R], tail, ears)."""
    h = 0.5; t = 0.0085
    fm = toon(name + '_fur', fur); wm = toon(name + '_chest', chest); ink = toon('limb', BLACK)
    pink = toon(name + '_nose', (0.95, 0.5, 0.55))
    root = bpy.data.objects.new(name, None); link(root)
    body = sphere(name + '_body', 0.13, (0, 0.02, 0.1), fm, scale=(0.95, 1.55, 0.78)); body.parent = root; outline(body, t)
    bib = sphere(name + '_bib', 0.07, (0, -0.15, 0.1), wm, scale=(1, 0.6, 1.1)); bib.parent = root
    for sx in (1, -1):
        p = sphere(f'{name}_paw{sx}', 0.034, (sx * 0.05, -0.2, 0.025), wm, scale=(1, 1.5, 0.7)); p.parent = root; outline(p, t * 0.7)
    neck = bpy.data.objects.new(name + '_neck', None); link(neck); neck.parent = root; neck.location = (0, -0.14, 0.14)
    head = sphere(name + '_head', 0.085, (0, -0.06, 0.06), fm, scale=(1.08, 0.95, 0.9)); head.parent = neck; outline(head, t)
    muz = sphere(name + '_muzzle', 0.04, (0, -0.135, 0.035), wm, scale=(1.3, 0.7, 0.8)); muz.parent = neck
    nose = sphere(name + '_nosept', 0.012, (0, -0.163, 0.05), pink, scale=(1.3, 0.8, 0.8)); nose.parent = neck
    ears = []
    for sx in (1, -1):
        e = cyl(f'{name}_ear{sx}', 0.04, 0.0, 0.07, (sx * 0.05, -0.05, 0.135), fm, seg=4, smooth=False)
        e.rotation_euler = (rad(-8), sx * rad(-22), rad(45)); e.parent = neck; outline(e, t * 0.8); ears.append(e)
        ie = cyl(f'{name}_inear{sx}', 0.022, 0.0, 0.04, (sx * 0.05, -0.058, 0.125), pink, seg=4, smooth=False)
        ie.rotation_euler = e.rotation_euler; ie.parent = neck
    eyes = []
    for sx in (1, -1):
        ey = sphere(f'{name}_eye{sx}', 0.012, (sx * 0.034, -0.137, 0.08), ink, scale=(1, 0.5, 1.3)); ey.parent = neck; eyes.append(ey)
    for sx in (1, -1):
        for k, dz in enumerate((0.0, 0.012)):
            tube(f'{name}_wh{sx}{k}', [(sx * 0.03, -0.16, 0.035 + dz), (sx * 0.11, -0.15, 0.03 + dz * 2.2)], 0.0018, ink, neck)
    tail = tube(name + '_tail', [(0.1, 0.2, 0.06), (0.17, 0.05, 0.03), (0.14, -0.12, 0.03), (0.06, -0.2, 0.04)], 0.022, fm, root)
    return dict(root=root, head=neck, eyes=eyes, ears=ears, body=body)

def cat_key(c, f, head_down=0.0, turn=0.0, eyes=1.0, tilt=0.0):
    """head_down 0..1 (1 = chin on the paws, eyes shut), turn = head yaw in degrees, eyes = openness (1 normal, 1.5 wide)."""
    c['head'].location = (0, -0.14, 0.14 - 0.06 * head_down)
    c['head'].rotation_euler = (rad(28 * head_down - tilt), 0, rad(turn))
    c['head'].keyframe_insert('location', frame=f); c['head'].keyframe_insert('rotation_euler', frame=f)
    for e in c['eyes']:
        e.scale = (1.0 * max(eyes, 0.6), 0.5, 1.3 * eyes if eyes > 0.2 else 0.15)
        e.keyframe_insert('scale', frame=f)

# ---------------------------------------------------------------- the stripe of reflected sunlight
def stripe_light(name='stripe', cone=0.7, stretch=30.0, rgb=(1.0, 0.9, 0.72)):
    """A thin vertical blade of light: a hard-edged spot light squeezed into a sliver by non-uniform object scale
    (cone degrees wide, `stretch` times taller). Aim it with aim_stripe(); key .data.energy for the flicker."""
    d = bpy.data.lights.new(name, 'SPOT'); d.spot_size = rad(cone); d.spot_blend = 0.0; d.shadow_soft_size = 0.0
    d.color = rgb; d.energy = 0.0; d.show_cone = False
    o = bpy.data.objects.new(name, d); link(o); o.scale = (1.0, stretch, 1.0)
    return o

def aim_stripe(o, src, target):
    """Light at src emitting towards target, the long side kept vertical."""
    o.location = src; o.rotation_euler = (Vector(target) - Vector(src)).to_track_quat('-Z', 'Y').to_euler()

# ---------------------------------------------------------------- falling snow
def snowfall(centre, size=(40, 40, 30), n=2500, fall=6.0, seed=3, r=(0.018, 0.04), name='snow'):
    """Light snow: n flakes in a box above centre. Animate with key_snow(); the field drifts down `fall` m over the shot,
    the box is tall enough that it never empties."""
    rnd = random.Random(seed); bm = bmesh.new()
    sx, sy, sz = size
    for k in range(n):
        p = Vector((rnd.uniform(-sx / 2, sx / 2), rnd.uniform(-sy / 2, sy / 2), rnd.uniform(0, sz + fall)))
        rr = rnd.uniform(*r)
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rr, matrix=Matrix.Translation(p))
    m = glow('snowflake', (0.93, 0.96, 1.0), 0.9)
    o = mesh_obj(name, bm, m, smooth=True); o.location = centre
    for a in ('visible_shadow', 'visible_diffuse', 'visible_glossy'):
        setattr(o, a, False)
    return o

def key_snow(o, f0, f1, fall=6.0, drift=(0.8, 0.3)):
    base = o.location.copy()
    for f, u in ((f0, 0.0), (f1, 1.0)):
        o.location = base + Vector((drift[0] * u, drift[1] * u, -fall * u)); o.keyframe_insert('location', frame=f)
    o.location = base
    return o

# ---------------------------------------------------------------- frozen brook + stone footbridge
def brook(pts, width=3.2, depth=0.55, name='brook'):
    """A frozen brook: a sunken ice ribbon with snowy rock banks following a polyline (x, y)."""
    ice = pbr('brook_ice', rgb=(0.62, 0.76, 0.88), rough=0.08)
    rock = pbr('bank_rock', 'rock_face_03', scale=1.5, rough=0.9, snow=1.0, snow_scale=0.6)
    bm = bmesh.new(); left, right = [], []
    P = [Vector((p[0], p[1], 0)) for p in pts]
    dense = []
    for a, b in zip(P[:-1], P[1:]):
        k = max(2, int((b - a).length / 1.5))
        for i in range(k): dense.append(a.lerp(b, i / k))
    dense.append(P[-1])
    for i, p in enumerate(dense):
        q = dense[min(i + 1, len(dense) - 1)] - dense[max(i - 1, 0)]; nrm = Vector((-q.y, q.x, 0)).normalized()
        zl = ground(*(p + nrm * width / 2).xy, top=3.0) + 0.03; zr = ground(*(p - nrm * width / 2).xy, top=3.0) + 0.03
        left.append(bm.verts.new(p + nrm * width / 2 + Vector((0, 0, zl))))
        right.append(bm.verts.new(p - nrm * width / 2 + Vector((0, 0, zr))))
    for i in range(len(dense) - 1):
        bm.faces.new((left[i], right[i], right[i + 1], left[i + 1]))
    o = mesh_obj(name, bm, ice); o.modifiers.new('t', 'SOLIDIFY').thickness = 0.3
    # banks: a row of snowy stones each side, half buried, plus a snow lip
    rnd = random.Random(5); stones = []
    for i, p in enumerate(dense[::1]):
        q = dense[min(i + 1, len(dense) - 1)] - dense[max(i - 1, 0)]; nrm = Vector((-q.y, q.x, 0)).normalized()
        for s in (-1, 1):
            for j in range(2):
                c = p + nrm * s * (width / 2 + 0.15 + j * 0.5) + q.normalized() * rnd.uniform(-0.6, 0.6)
                rr = rnd.uniform(0.25, 0.5)
                st = sphere(f'{name}_st{i}{s}{j}', rr, (c.x, c.y, height(c.x, c.y) - rr * 0.25), rock,
                              scale=(1.3, 1.0, 0.65), seg=10, ring=7)
                stones.append(st)
    return o, dense

def footbridge(centre, rot=0.0, span=6.0, width=2.0, rise=0.7, name='footbridge'):
    """Small humped stone footbridge with low parapets; root at deck centre on the bank level. Walkway height: deck_z(u)."""
    stone = pbr('bridge_stone', 'castle_wall_slates', scale=1.2, rough=0.85, tint=(0.92, 0.9, 0.86))
    snow = pbr('snowroof', rgb=(0.93, 0.95, 1.0), rough=0.55)
    root = bpy.data.objects.new(name, None); link(root); root.location = centre; root.rotation_euler = (0, 0, rot)
    n = 12; bm = bmesh.new(); top, bot = [], []
    for i in range(n + 1):
        u = i / n; x = -span / 2 - 0.8 + u * (span + 1.6)
        zt = rise * math.sin(math.pi * u) ** 0.8 - 0.05
        zb = zt - 0.35 - (0.0 if 0.12 < u < 0.88 else 1.2)
        top.append((x, zt)); bot.append((x, zb))
    vs = {}
    for i in range(n + 1):
        for j, sy in enumerate((-width / 2, width / 2)):
            vs[(i, j, 0)] = bm.verts.new((top[i][0], sy, top[i][1])); vs[(i, j, 1)] = bm.verts.new((bot[i][0], sy, bot[i][1]))
    for i in range(n):
        bm.faces.new((vs[(i, 0, 0)], vs[(i + 1, 0, 0)], vs[(i + 1, 1, 0)], vs[(i, 1, 0)]))
        bm.faces.new((vs[(i, 0, 1)], vs[(i, 1, 1)], vs[(i + 1, 1, 1)], vs[(i + 1, 0, 1)]))
        for j in (0, 1):
            bm.faces.new((vs[(i, j, 0)], vs[(i, j, 1)], vs[(i + 1, j, 1)], vs[(i + 1, j, 0)]))
    for i in (0, n):
        bm.faces.new((vs[(i, 0, 0)], vs[(i, 1, 0)], vs[(i, 1, 1)], vs[(i, 0, 1)]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    deck = mesh_obj(name + '_deck', bm, stone); deck.parent = root
    # arch opening under the middle
    arch = cyl(name + '_archhole', 1.7, 1.7, width + 0.4, (0, 0, rise - 0.42 - 1.7), None, rot=(rad(90), 0, 0), seg=32)
    arch.hide_render = True; arch.hide_viewport = True; arch.parent = root
    b = deck.modifiers.new('arch', 'BOOLEAN'); b.object = arch; b.operation = 'DIFFERENCE'
    # parapets following the hump, snow on top
    for sy in (-width / 2 - 0.12, width / 2 + 0.12):
        for i in range(n):
            (x0, z0), (x1, z1) = top[i], top[i + 1]
            if i in (0, n - 1): continue
            seg = box(f'{name}_par{sy:.0f}{i}', (x1 - x0 + 0.02, 0.24, 0.5), ((x0 + x1) / 2, sy, (z0 + z1) / 2 + 0.25), stone,
                        rot=(0, -math.atan2(z1 - z0, x1 - x0), 0)); seg.parent = root
            sn = box(f'{name}_psnow{sy:.0f}{i}', (x1 - x0 + 0.02, 0.3, 0.07), ((x0 + x1) / 2, sy, (z0 + z1) / 2 + 0.53), snow,
                       rot=(0, -math.atan2(z1 - z0, x1 - x0), 0)); sn.parent = root
    for sx in (-1, 1):
        for sy in (-1, 1):
            po = box(f'{name}_post{sx}{sy}', (0.34, 0.34, 0.9), (sx * (span / 2 - 0.2), sy * (width / 2 + 0.12), top[1][1] + 0.4), stone, bevel=0.03)
            po.parent = root
            cap = sphere(f'{name}_cap{sx}{sy}', 0.2, (sx * (span / 2 - 0.2), sy * (width / 2 + 0.12), top[1][1] + 0.9), snow, scale=(1, 1, 0.55))
            cap.parent = root
    def deck_z(u):          # u = -1..1 along the span -> local walkway height
        x = u * span / 2; uu = (x + span / 2 + 0.8) / (span + 1.6)
        return rise * math.sin(math.pi * min(max(uu, 0), 1)) ** 0.8 - 0.05
    return root, deck_z

# ---------------------------------------------------------------- props
def cane(name='cane'):
    wood = pbr('cane_wood', rgb=(0.32, 0.18, 0.08), rough=0.5)
    root = bpy.data.objects.new(name, None); link(root)
    tube(name + '_shaft', [(0, 0, 0), (0, 0, 0.82)], 0.012, wood, root)
    tube(name + '_crook', [(0, 0, 0.8), (0, -0.02, 0.88), (0, -0.09, 0.86)], 0.013, wood, root)
    tip = cyl(name + '_tip', 0.016, 0.016, 0.03, (0, 0, 0.015), toon('limb', BLACK)); tip.parent = root
    return root

# ---------------------------------------------------------------- acting helpers (root space, front = -Y)
def rot_to(d):
    """rot_z so a Toon (front -Y) faces world direction d (x, y)."""
    return math.atan2(d[0], -d[1])

def to_local_dir(t, rot_z, wd):
    """World direction -> root-space direction for a Toon standing with rot_z (and no lean)."""
    return Matrix.Rotation(-rot_z, 3, 'Z') @ Vector(wd)

def point_arm(t, side, local_dir, reach=1.0):
    """Straight pointing arm along a root-space direction."""
    sh = shoulders(t)[side]; d = Vector(local_dir).normalized(); ln = 0.3 * t.h * reach
    return (sh + d * ln * 0.5 + Vector((0, 0, 0.01)), sh + d * ln)

def folded_arms(t):
    """Arms folded across the chest (forearms crossed in front of the torso)."""
    tt = t.torso_top; tw, td, h = t.tw, t.td, t.h
    zc = tt - 0.11 * h
    armL = ((tw * 0.62, -td * 0.35, zc - 0.035 * h), (-tw * 0.3, -td * 0.72, zc + 0.01 * h))
    armR = ((-tw * 0.62, -td * 0.35, zc - 0.02 * h), (tw * 0.3, -td * 0.78, zc + 0.03 * h))
    return armL, armR

def hand_on_hip(t, side):
    sx = 1 if side == 'L' else -1; tw, h = t.tw, t.h
    return ((sx * tw * 0.95, 0.02, t.hip_z + 0.17 * h), (sx * tw * 0.52, -0.02, t.hip_z + 0.06 * h))

def walk_arms(t, phase, swing=0.09):
    """Arms swinging opposite to the legs."""
    out = {}
    for side, sx, off in (('L', 1, 0.5), ('R', -1, 0.0)):
        s = math.sin((phase + off) * math.tau); sh = shoulders(t)[side]; h = t.h
        out[side] = (sh + Vector((sx * 0.06 * h, -s * swing * h * 0.5, -0.14 * h)), sh + Vector((sx * 0.08 * h, -s * swing * h, -0.28 * h)))
    return out['L'], out['R']

def path_at(pts, u):
    """Point and heading along a polyline at fraction u (0..1 of its length)."""
    P = [Vector((p[0], p[1], 0)) for p in pts]; segs = [(b - a).length for a, b in zip(P[:-1], P[1:])]
    d = max(0.0, min(1.0, u)) * sum(segs)
    for i, sl in enumerate(segs):
        if d <= sl or i == len(segs) - 1:
            a, b = P[i], P[i + 1]; return a.lerp(b, min(1.0, d / max(sl, 1e-6))), (b - a).normalized()
        d -= sl

def path_len(pts):
    P = [Vector(p) for p in pts]; return sum((b - a).length for a, b in zip(P[:-1], P[1:]))

# ---------------------------------------------------------------- per-frame acting tracks
class Track:
    """Pose schedule sampled every frame: add(f, key=value...) at story beats; get(f) eases numbers, vectors and
    (elbow, hand) pairs between beats (smoothstep) and holds strings (expressions) from their beat on."""
    def __init__(self): self.k = {}
    def add(self, f, **vals):
        for n, v in vals.items(): self.k.setdefault(n, []).append((f, v))
        return self
    def get(self, f):
        out = {}
        for n, ks in self.k.items():
            ks = sorted(ks, key=lambda a: a[0])
            if isinstance(ks[0][1], str) or ks[0][1] is None:
                out[n] = [v for ff, v in ks if ff <= f][-1] if any(ff <= f for ff, _ in ks) else ks[0][1]; continue
            if f <= ks[0][0]: out[n] = ks[0][1]; continue
            if f >= ks[-1][0]: out[n] = ks[-1][1]; continue
            for (fa, a), (fb, b) in zip(ks[:-1], ks[1:]):
                if fa <= f <= fb:
                    u = (f - fa) / max(fb - fa, 1e-6); u = u * u * (3 - 2 * u)
                    out[n] = _mix(a, b, u); break
        return out

def _mix(a, b, u):
    if isinstance(a, (int, float)): return a + (b - a) * u
    if isinstance(a, Vector): return a.lerp(b, u)
    if isinstance(a, (tuple, list)) and a and isinstance(a[0], (tuple, list, Vector)):
        return tuple(Vector(x).lerp(Vector(y), u) for x, y in zip(a, b))
    return tuple(Vector(a).lerp(Vector(b), u))

def root_mat(loc, rot_z, lean=0.0):
    from mathutils import Euler
    return Matrix.Translation(Vector(loc)) @ Euler((lean, 0.0, rot_z)).to_matrix().to_4x4()


# ====================================================================================================
# SNAPPY 24 FPS ACTING + FX (lifted from the glacier-blanket short, 2026-12-12)
#   snap/chain: pose-to-pose actions with anticipation, overshoot and hold (lerp factor / chained targets)
#   step_jumps: call after keying respawning objects so the x2 in-betweens never slide through a jump
#   hide_key/const_keys/key_arc: pop-in/out and ballistic props (drops, sweat, chips)
#   chip_burst/dust_puff: impact fx;  fix_hat: townsperson hats over the eyes (call before neck_rig)
# ====================================================================================================
def snap(f, f0, dur=5, ant=2, a_amt=0.12, over=0.1):
    """Action progress for pose-to-pose acting: 0 before, a small counter-move (anticipation, `ant` key frames before f0),
    a fast move over `dur` key frames that overshoots to 1 + over at ~70 %, settles, then holds at 1.
    Use it as a lerp factor between two poses (Vector.lerp extrapolates, so the anticipation and overshoot show)."""
    if f <= f0 - ant: return 0.0
    if f < f0: return -a_amt * math.sin((f - (f0 - ant)) / ant * math.pi / 2)
    u = (f - f0) / float(dur)
    if u >= 1.0: return 1.0
    if u < 0.7:
        w = u / 0.7; return -a_amt + (1 + over + a_amt) * (1 - (1 - w) ** 2)
    w = (u - 0.7) / 0.3; return 1 + over * (1 - ease(w))

def mixp(a, b, w):
    """Blend two (elbow, hand) / (knee, foot) joint pairs."""
    return (Vector(a[0]).lerp(Vector(b[0]), w), Vector(a[1]).lerp(Vector(b[1]), w))

def chain(f, v0, acts, ant=2, a_amt=0.12, over=0.1):
    """Chained snappy actions: v0, then each (f0, dur, target) in turn (start f0, `dur` key frames, anticipation + overshoot,
    hold). Works on numbers (angles in radians are fine if close), Vectors and (elbow, hand) pairs."""
    v = v0
    for a in acts:
        f0, dur, tgt = a[:3]; kw = a[3] if len(a) > 3 else {}
        w = snap(f, f0, dur, kw.get('ant', ant), kw.get('a_amt', a_amt), kw.get('over', over))
        if w == 0.0: continue
        if isinstance(v, tuple): v = mixp(v, tgt, w)
        elif isinstance(v, Vector): v = v.lerp(Vector(tgt), w)
        else: v = v + (tgt - v) * w
    return v

def step_jumps(objs, jump=0.25):
    """At 24 real fps render_anim inserts in-betweens between every key. Where an object respawns (a drop jumping back to
    its lip, a stitch or tourist popping in/out, a parked line jumping in), make that key CONSTANT so the in-between holds
    instead of sliding through the jump. Works on object and object-data (curve point) actions."""
    def fcs(idb):
        ad = getattr(idb, 'animation_data', None)
        if not ad or not ad.action: return []
        out = []
        for layer in getattr(ad.action, 'layers', []):
            for st in layer.strips:
                for cb in getattr(st, 'channelbags', []): out += list(cb.fcurves)
        return out
    for o in objs:
        for fc in fcs(o) + (fcs(o.data) if o.data is not None else []):
            kp = fc.keyframe_points
            for a, b in zip(kp[:-1], kp[1:]):
                d = b.co[1] - a.co[1]
                if fc.data_path == 'scale' and abs(d) > 0.3: a.interpolation = 'CONSTANT'
                elif fc.data_path == 'location' and abs(d) > jump and (fc.array_index != 2 or d > 0): a.interpolation = 'CONSTANT'
                elif 'points' in fc.data_path and abs(d) > 2.0: a.interpolation = 'CONSTANT'

def hide_key(o, f, hidden):
    for ob in [o] + list(o.children_recursive):
        ob.hide_render = hidden; ob.keyframe_insert('hide_render', frame=f)
        ob.hide_viewport = hidden; ob.keyframe_insert('hide_viewport', frame=f)

def const_keys(o):
    """Constant interpolation on an object's hide keys (so smooth_keys never fades a pop)."""
    ad = o.animation_data
    if not ad or not ad.action: return
    for layer in getattr(ad.action, 'layers', []):
        for st in layer.strips:
            for cb in getattr(st, 'channelbags', []):
                for fc in cb.fcurves:
                    if fc.data_path.startswith('hide'):
                        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

def key_arc(o, f0, f1, p0, v0, g=9.8, fps=12, hide_before=True, hide_after=True, step=1):
    """Ballistic flight from p0 with velocity v0 between f0 and f1 (visible only then)."""
    p0, v0 = Vector(p0), Vector(v0)
    for f in range(f0, f1 + 1, step):
        t = (f - f0) / fps; o.location = p0 + v0 * t + Vector((0, 0, -0.5 * g * t * t)); o.keyframe_insert('location', frame=f)
    if hide_before: hide_key(o, 1, True); hide_key(o, f0, False)
    if hide_after: hide_key(o, f1 + 1, True)

def chip_mat():
    return toon('ice_chip', (0.78, 0.92, 1.0))

def chip_burst(name, f0, origin, out_dir, n=10, seed=0, life=10, speed=(2.2, 4.2), fps=12.0, ground=None):
    """Chips of ice flying out of the strike point (ballistic, spinning), landing and fading. Keyed every frame."""
    rnd = random.Random(seed); m = chip_mat(); out = []
    od = Vector(out_dir).normalized(); side = Vector((-od.y, od.x, 0))
    for k in range(n):
        sz = rnd.uniform(0.035, 0.075)
        o = sphere(f'{name}_{k}', sz, origin, m, scale=(1.0, rnd.uniform(0.5, 0.9), rnd.uniform(0.6, 1.2)), seg=6, ring=4)
        outline(o, 0.008)
        v = od * rnd.uniform(*speed) + side * rnd.uniform(-1.6, 1.6) + Vector((0, 0, rnd.uniform(1.0, 3.2)))
        spin = Vector((rnd.uniform(-9, 9), rnd.uniform(-9, 9), rnd.uniform(-9, 9)))
        p = Vector(origin); vel = v.copy(); landed = False; gz = ground(p.x, p.y) if ground else origin[2] - 1.0
        o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=f0 - 1); o.location = origin; o.keyframe_insert('location', frame=f0 - 1)
        base = o.scale.copy()
        for j in range(life + 1):
            f = f0 + j; dt = 1.0 / fps
            if j > 0 and not landed:
                p = p + vel * dt; vel.z -= 9.8 * dt
                gz = ground(p.x, p.y) if ground else gz
                if p.z < gz + sz * 0.5: p.z = gz + sz * 0.5; landed = True
            o.location = p; o.rotation_euler = (spin * dt * min(j, 99)).to_tuple() if not landed else o.rotation_euler
            fade = 1.0 if j < life - 2 else max(0.0, (life - j) / 2.0)
            o.scale = (fade, fade * 0.7, fade * 0.9)
            o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f); o.keyframe_insert('scale', frame=f)
        o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=f0 + life + 1)
        out.append(o)
    return out

def dust_puff(name, f0, origin, out_dir, n=5, seed=0, life=7):
    """Small white frost puffs at the strike (expanding, drifting out, shrinking away)."""
    rnd = random.Random(seed + 99); m = toon('frost_puff', (0.93, 0.97, 1.0), emit=0.9); out = []
    od = Vector(out_dir).normalized()
    for k in range(n):
        o = sphere(f'{name}_p{k}', 0.07, origin, m, seg=10, ring=6)
        d = od * rnd.uniform(0.25, 0.6) + Vector((rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), rnd.uniform(0.0, 0.35)))
        o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=f0 - 1)
        for j in range(life + 1):
            u = j / life; o.location = Vector(origin) + d * (1 - (1 - u) ** 2)
            sc = (0.6 + 1.6 * u) * (1 - u ** 3); o.scale = (sc, sc, sc)
            o.keyframe_insert('location', frame=f0 + j); o.keyframe_insert('scale', frame=f0 + j)
        out.append(o)
    return out

def fix_hat(t):
    """Toolkit townsperson hats sit over the eyes: lift and flatten the knit hat (and its bobble) so brows and eyes show,
    like world.head_cap(). Call BEFORE neck_rig (parts keep their names, so the neck carries them)."""
    hat = bpy.data.objects.get(t.name + '_hat'); bob = bpy.data.objects.get(t.name + '_bob')
    if hat is None: return t
    hat.location.z = t.head_z + 0.56 * t.r; hat.scale = (1.0, 1.0, 0.6)
    if bob is not None: bob.location.z = t.head_z + 1.16 * t.r
    return t
