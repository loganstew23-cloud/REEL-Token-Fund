"""Shared Blender builders for The Mirror That Gave a Village Sunlight (all 4 render agents use these; see CONTRACT.md).

Run with /opt/bpy/bin/python (bpy 5.3). World: Z up, metres. Valley runs along X; south wall at -Y (village in its shadow),
north slope at +Y (rival's sunny town). Sun comes from the south, 25 degrees high.
"""
import bpy, bmesh, math, os, random, addon_utils
from mathutils import Vector, Matrix, noise

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, 'assets')
rad = math.radians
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
CAST = {
    # height, torso rgb, identifying details
    'mayor': dict(h=1.55, body=(0.07, 0.11, 0.26), belly=1.25, moustache=(0.38, 0.38, 0.38), sash=True),
    'rival': dict(h=1.95, body=(0.98, 0.42, 0.04), belly=0.9, hair=(0.03, 0.03, 0.03), chain=(0.95, 0.72, 0.15), grin=True),
}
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

def mayor(): return Toon('mayor', **CAST['mayor'])
def rival(): return Toon('rival', **CAST['rival'])
LOOKS = [dict(hat=(0.7, 0.18, 0.15)), dict(glasses=True), dict(scarf=(0.75, 0.6, 0.2)), dict(beard=(0.4, 0.28, 0.18)), dict(hat=(0.2, 0.35, 0.6), scarf=(0.6, 0.1, 0.1))]
def villager(i, seed=0):
    rnd = random.Random(i * 31 + seed)
    look = LOOKS[i % len(LOOKS)]
    return Toon(f'villager{i}', h=rnd.uniform(1.45, 1.8), body=VILLAGER_COATS[i % len(VILLAGER_COATS)], **look)

# ---------------------------------------------------------------- terrain + valley
FLOOR = 250.0
def ridged(x, y, scale=1400, oct=5):
    v, amp, f, tot = 0.0, 1.0, 1.0, 0.0
    for k in range(oct):
        r = 1 - abs(noise.noise(Vector((x * f / scale, y * f / scale, 3.1 + k))))
        v += r * r * amp; tot += amp; amp *= 0.5; f *= 2.05
    return v / tot

K = 0.36   # world scale: a compact, readable cartoon valley (the real one is ~3x bigger)
def height(x, y):
    return K * _raw_height(x / K, y / K)

def _raw_height(x, y):
    """Valley along X: flat floor |y|<FLOOR, steep south wall (village side), gentler sunny north slope, ridged peaks beyond."""
    n = noise.fractal(Vector((x / 900, y / 900, 0.3)), 0.55, 2.1, 5) * 110
    if y < -FLOOR:
        s = -y - FLOOR; base = 1080 * min(s / 1300, 1.0) ** 1.3 + max(0.0, s - 1300) * 0.25   # concave: the ledge can see the floor
        base += max(0.0, min(1.0, (s - 900) / 1800)) * 1700 * ridged(x, y)
    elif y > FLOOR:
        s = y - FLOOR; base = 920 * (1 - math.exp(-s / 520)) ** 1.25
        base += max(0.0, min(1.0, (s - 1100) / 2000)) * 1900 * ridged(x, y)
    else:
        base = 0.0
    fade = min(1.0, abs(abs(y) - FLOOR) / 300) if abs(y) > FLOOR else 0.0
    small = noise.fractal(Vector((x / 60, y / 60, 1.7)), 0.5, 2.0, 3) * 4
    return base + n * fade + small * (0.3 + fade)

def terrain(size_x=4600, y0=-1300, y1=1500, step=8):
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
    o = mesh_obj('Terrain', bm, pbr('ground', 'aerial_rocks_02', scale=12, rough=0.9, snow=0.75, snow_scale=25, tint=(0.75, 0.75, 0.8)), smooth=True)
    return o

def peaks(step=45):
    """Far mountains all round the valley: a coarse ring of the same height field (sunk under the near terrain)."""
    bm = bmesh.new(); X0, X1, Y0, Y1 = -7000, 7000, -5500, 7000
    nx, ny = int((X1 - X0) / step), int((Y1 - Y0) / step); vs = []
    for j in range(ny + 1):
        y = Y0 + j * step; row = []
        for i in range(nx + 1):
            x = X0 + i * step; z = height(x, y)
            if -2270 < x < 2270 and -1270 < y < 1470: z -= 25
            row.append(bm.verts.new((x, y, z)))
        vs.append(row)
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    return [mesh_obj('FarMountains', bm, pbr('peak', 'rock_face_03', scale=60, rough=0.9, snow=1.3, snow_scale=80, tint=(0.8, 0.82, 0.9)), smooth=True)]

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

VILLAGE_C = (0.0, -30.0)
def village(seed=11, n=46):
    """The mayor's village on the valley floor at the foot of the south wall: houses round a cobbled square, church, fountain."""
    rnd = random.Random(seed); cx, cy = VILLAGE_C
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
        face = math.atan2(cy - y, cx - x) - math.pi / 2 + rnd.uniform(-0.2, 0.2)
        zmin = min(height(x + dx, y + dy) for dx in (-w / 2, w / 2) for dy in (-d / 2, d / 2))
        houses.append(house(f'house{len(houses)}', w, d, rnd.choice([6, 6.5, 9, 9.5]), (x, y, zmin - 0.4), face, rnd.choice(walls), slate,
                            windows_lit=rnd.random() < 0.6))
    return houses

TOWN_C = (45.0, 385.0)
def sunny_town(seed=5, n=72):
    """The rival's bright town on the sunny north slope: big saturated pastel houses with terracotta roofs facing the valley,
    stepped up the slope, plus a tall bell tower with an orange roof. Readable from the mirror ledge (the 'city' across the valley)."""
    rnd = random.Random(seed); cx, cy = TOWN_C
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

# ---------------------------------------------------------------- the mirror
LEDGE = (25.0, -360.0)
def ledge_z(): return height(*LEDGE) + 10.0
def ledge():
    """Flat snowy rock shelf jutting from the south wall; its foot reaches well below the slope so nothing floats."""
    x, y = LEDGE; z = ledge_z()
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector((46, 34, 70)), verts=bm.verts)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=10, use_grid_fill=True)
    for v in bm.verts:
        top = v.co.z > 34.9
        if not top:
            hv = Vector((v.co.x, v.co.y, 0)).normalized()
            v.co += hv * noise.fractal(v.co / 9, 0.55, 2, 4) * 5.5      # bulge sideways only
            v.co.x *= 1 - (0.5 - v.co.z / 70) * 0.25
            v.co.z = min(v.co.z, 34.4)                                    # never pokes above the shelf top
        else:
            v.co.z += noise.fractal(v.co / 6, 0.5, 2, 3) * 0.35
    o = mesh_obj('ledge', bm, pbr('ledge_rock', 'rock_face_03', scale=6, rough=0.9, snow=1.1, snow_scale=3), smooth=True)
    o.location = (x, y, z - 35); o.modifiers.new('s', 'SUBSURF').levels = 1
    return o

MIRROR_Y = LEDGE[1] + 12.0      # near the ledge's north edge so it can see down into the valley
PIVOT_H = 5.6
def mirror(rot_z=math.pi, tilt=rad(20)):
    """One flat polished steel mirror, 8 m wide and 5 m tall, on a steel A-frame behind it, with a motor and a control box.
    Root at the slab centre; the mirror faces local -Y (north once rot_z=pi). tilt>0 turns the face down towards the village."""
    x = LEDGE[0]; z = ledge_z()
    steel = pbr('frame_steel', 'metal_plate', scale=1.5, rough=0.45, metal=0.9, tint=(0.55, 0.57, 0.6))
    root = bpy.data.objects.new('Mirror', None); link(root); root.location = (x, MIRROR_Y, z); root.rotation_euler = (0, 0, rot_z)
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

def slab_front(): return Vector((LEDGE[0], MIRROR_Y + 1.1, ledge_z()))   # world point at the slab's north edge centre (root rot pi)

def wrench(name='wrench'):
    m = pbr('wrench', rgb=(0.6, 0.62, 0.66), rough=0.3, metal=1.0)
    root = bpy.data.objects.new(name, None); link(root)
    h = box(name + '_h', (0.06, 0.03, 0.55), (0, 0, 0), m, bevel=0.01); h.parent = root
    j = cyl(name + '_j', 0.07, 0.07, 0.04, (0, 0, 0.3), m, rot=(rad(90), 0, 0)); j.parent = root
    return root

def ledge_props(F):
    """Work clutter on the ledge so it never reads as an empty white plate: toolbox, cable drum, crate, rocks, railing."""
    z = ledge_z(); out = []
    red = pbr('toolbox_red', rgb=(0.75, 0.08, 0.06), rough=0.35, metal=0.2)
    tb = box('toolbox', (0.7, 0.35, 0.35), (F.x + 2.9, F.y + 2.4, z + 0.17), red, bevel=0.03, rot=(0, 0, 0.4)); out.append(tb)
    out.append(box('toolbox_lid', (0.72, 0.37, 0.06), (F.x + 2.9, F.y + 2.4, z + 0.37), pbr('toolbox_lid', rgb=(0.6, 0.06, 0.05), rough=0.35), bevel=0.02, rot=(0, 0, 0.4)))
    out.append(cyl('drum', 0.55, 0.55, 0.6, (F.x - 3.2, F.y + 2.8, z + 0.55), pbr('drum_wood', 'coated_pine', scale=1, rgb=(0.5, 0.35, 0.2), tint=(0.85, 0.65, 0.45)), rot=(rad(90), 0, 0.3)))
    out.append(cyl('drum_cable', 0.42, 0.42, 0.5, (F.x - 3.2, F.y + 2.8, z + 0.55), pbr('cable', rgb=(0.05, 0.05, 0.05), rough=0.5), rot=(rad(90), 0, 0.3)))
    out.append(box('crate', (1.2, 0.9, 0.8), (F.x - 4.6, F.y + 0.6, z + 0.4), pbr('crate_wood', 'coated_pine', scale=1, tint=(0.9, 0.7, 0.5)), bevel=0.03, rot=(0, 0, -0.2)))
    rnd = random.Random(4)
    rock = pbr('ledge_rock', 'rock_face_03', scale=6, rough=0.9, snow=1.1, snow_scale=3)
    for k in range(9):
        a = rnd.uniform(0, math.tau); r = rnd.uniform(6, 15)
        x, y = F.x + math.cos(a) * r, F.y + 3 + math.sin(a) * r * 0.7
        rr = rnd.uniform(0.3, 1.1)
        o = sphere(f'rock{k}', rr, (x, y, z - rr * 0.35), rock, scale=(1.3, 1, 0.7), seg=12, ring=8)
        o.modifiers.new('d', 'SUBSURF').levels = 1; out.append(o)
    return out

def village_shadow(sun_obj, centre=None, dist=150, size=420):
    """Shadow-only plane towards the sun from the village: invisible to camera, reflections and bounce light."""
    c = Vector((*(centre or VILLAGE_C), 0)); d = (sun_obj.rotation_euler.to_quaternion() @ Vector((0, 0, 1))).normalized()   # towards the sun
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
