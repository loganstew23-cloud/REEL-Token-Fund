"""Blocky 'Roblox-style' character + sunny low-poly world kit for Shorts, on top of toolkit.py.   import blocky as B
First made for out/we-never-leave-the-boat (look matched to the user's reference: blocky toy people with decal faces,
soft sunny Blender sets, puffy low-poly clouds, strong motion blur, fast drone camera). Reusable: only the story changes.

Look recipe (keep): Principled plastic (rough 0.5) on everything, flat shading on sets, physical sky + warm sun with soft
shadows, Filmic-free 'Standard' view, motion blur on (shutter 0.5), DOF on close shots. No outlines (the reference has none).

Rig: B.Blocky(name, h, shirt, pants, skin, ...) -> empties: root > pelvis > (torso, neck>head, shL/shR>elbow, hipL/hipR>knee).
Faces -Y (its left = +X). Pose with degrees:  c.pose(la=(fwd, out, twist), ra=..., le=bend, re=bend, ll=(fwd, out), rl=...,
lk=bend, rk=bend, head=(nod, turn, tilt), body=(lean, twist, side), lift=metres)  then c.key(f). Faces: c.face(f, 'smile').
Expressions: smile, grin, open, scream, frown, flat, worried, angry, sleep, smirk. Presets: B.POSES; cycles: B.run / B.walk.
Keys in 12 fps units (T.anim_setup). Call B.finish() last (eases limbs, snaps faces).
"""
import bpy, bmesh, math, os, random, sys
from mathutils import Vector, Euler
import toolkit as T
import blocky_look as LK

rad = math.radians
_M = {}
FACE = set()          # objects whose keys snap (expression toggles)
LOOK = int(os.environ.get('BLOCKY_LOOK', '2'))   # 2 = human faces, stitched outfits, planted walk (blocky_look.py); 1 = the look of all videos before 2026-12-23
CAST = []             # every Blocky of this scene (blinks + breathing are added in finish())
NO_FACE = False       # True = blank Roblox heads: no eyes, mouth or brows (expressions become no-ops)

def lin(c):
    """'#rrggbb' or sRGB tuple -> linear."""
    if isinstance(c, str): c = tuple(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

def mat(name, c, rough=0.5, metal=0.0, emit=0.0, haze=True):
    """Toy-plastic material from a display colour (cached by name)."""
    if name in _M: return _M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']
    rgb = lin(c); p.inputs['Base Color'].default_value = (*rgb, 1); p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    try: p.inputs['Specular IOR Level'].default_value = 0.35
    except Exception: pass
    if emit:
        p.inputs['Emission Color'].default_value = (*rgb, 1); p.inputs['Emission Strength'].default_value = emit * T.gain()
    if haze: T.add_haze(nt.nodes, nt.links, p)
    m.diffuse_color = (*rgb, 1); _M[name] = m; return m

def glow(name, c, strength=4.0):
    if name in _M: return _M[name]
    m = T.glow(name, lin(c), strength); _M[name] = m; return m

def water_mat(name='Water', deep='#1f6fa8', shallow='#3fb7d6', rough=0.08):
    """Glossy cartoon water: blue that turns lighter at grazing angles, mild reflection."""
    if name in _M: return _M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    p = N['Principled BSDF']; p.inputs['Roughness'].default_value = rough
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (*lin(deep), 1); mx.inputs[7].default_value = (*lin(shallow), 1)
    L.new(lw.outputs['Facing'], mx.inputs['Factor']); L.new(mx.outputs[2], p.inputs['Base Color'])
    try: p.inputs['Specular IOR Level'].default_value = 0.4
    except Exception: pass
    T.add_haze(N, L, p); _M[name] = m; return m

# ==================================================================================== SCENE
def reset(spp=16, pct=100, blur=True, exposure=-1.0):
    s = T.reset(samples=spp, exposure=exposure); s.render.resolution_percentage = pct
    s.render.use_motion_blur = blur; s.render.motion_blur_shutter = 0.5
    try: s.view_settings.look = 'Medium High Contrast'
    except Exception: pass
    _M.clear(); FACE.clear(); CAST.clear()
    T.HAZE[:] = [(0.70, 0.82, 0.95), 400.0, 9000.0, 0.75]
    return s

def sunny(elev=38, azim=-35, energy=3.2, top='#4f93d8', mid='#8cc0ea', horizon='#d6ebf8', amb=0.9, sun_color=(1.0, 0.94, 0.84), amb_color='#9cc4ec'):
    """Bright stylised midday: gradient sky dome (what the camera sees) + soft blue ambient + warm sun with soft shadows."""
    w = bpy.data.worlds.new('Sunny'); bpy.context.scene.world = w; nt = w.node_tree; nt.nodes.clear(); N, L = nt.nodes, nt.links
    o = N.new('ShaderNodeOutputWorld'); bg = N.new('ShaderNodeBackground'); amb_bg = N.new('ShaderNodeBackground')
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sep.inputs[0])
    nrm = N.new('ShaderNodeVectorMath'); nrm.operation = 'NORMALIZE'; L.new(tc.outputs['Generated'], nrm.inputs[0])
    sep2 = N.new('ShaderNodeSeparateXYZ'); L.new(nrm.outputs[0], sep2.inputs[0])
    ramp = N.new('ShaderNodeValToRGB'); cr = ramp.color_ramp
    cr.elements[0].position = 0.0; cr.elements[0].color = (*lin(horizon), 1)
    cr.elements[1].position = 0.55; cr.elements[1].color = (*lin(top), 1)
    e = cr.elements.new(0.16); e.color = (*lin(mid), 1)
    L.new(sep2.outputs['Z'], ramp.inputs['Fac'])
    # sun glow + faint high cirrus streaks (user 2026-12-14: 'make the sky and clouds look good')
    se, sa = math.radians(elev), math.radians(azim)
    sd = N.new('ShaderNodeVectorMath'); sd.operation = 'DOT_PRODUCT'; L.new(nrm.outputs[0], sd.inputs[0])
    sd.inputs[1].default_value = (math.cos(se) * math.sin(sa), -math.cos(se) * math.cos(sa), math.sin(se))
    def mth(op, a, b):
        n = N.new('ShaderNodeMath'); n.operation = op
        for i, x in enumerate((a, b)):
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: L.new(x, n.inputs[i])
        return n.outputs[0]
    dpos = mth('MAXIMUM', sd.outputs['Value'], 0.0)
    halo = mth('ADD', mth('MULTIPLY', mth('POWER', dpos, 12.0), 0.35), mth('MULTIPLY', mth('POWER', dpos, 300.0), 1.6))
    glowc = N.new('ShaderNodeMix'); glowc.data_type = 'RGBA'; glowc.blend_type = 'ADD'; L.new(halo, glowc.inputs['Factor'])
    L.new(ramp.outputs['Color'], glowc.inputs[6]); glowc.inputs[7].default_value = (1.0, 0.93, 0.78, 1)
    st = N.new('ShaderNodeMapping'); st.inputs['Scale'].default_value = (0.7, 0.7, 6.0); L.new(nrm.outputs[0], st.inputs['Vector'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 3.0; L.new(st.outputs[0], nz.inputs['Vector'])
    band = N.new('ShaderNodeMapRange'); band.interpolation_type = 'SMOOTHSTEP'; L.new(nz.outputs['Fac'], band.inputs['Value'])
    band.inputs['From Min'].default_value = 0.52; band.inputs['From Max'].default_value = 0.72
    up = N.new('ShaderNodeMapRange'); up.interpolation_type = 'SMOOTHSTEP'; L.new(sep2.outputs['Z'], up.inputs['Value'])
    up.inputs['From Min'].default_value = 0.06; up.inputs['From Max'].default_value = 0.35
    cir = N.new('ShaderNodeMix'); cir.data_type = 'RGBA'; L.new(mth('MULTIPLY', mth('MULTIPLY', band.outputs[0], up.outputs[0]), 0.35), cir.inputs['Factor'])
    L.new(glowc.outputs[2], cir.inputs[6]); cir.inputs[7].default_value = (1, 1, 1, 1)
    L.new(cir.outputs[2], bg.inputs['Color']); bg.inputs['Strength'].default_value = T.gain() * 0.85
    amb_bg.inputs['Color'].default_value = (*lin(amb_color), 1); amb_bg.inputs['Strength'].default_value = amb
    lp = N.new('ShaderNodeLightPath'); mx = N.new('ShaderNodeMixShader')
    L.new(lp.outputs['Is Camera Ray'], mx.inputs['Fac']); L.new(amb_bg.outputs[0], mx.inputs[1]); L.new(bg.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], o.inputs['Surface'])
    T.HAZE[:] = [lin(horizon), 600.0, 12000.0, 0.7]
    return T.sun(elev=elev, azim=azim, energy=energy, color=sun_color, angle=3.0)

def night(moon_energy=0.35):
    """Deep blue night sky lit by a cool moon."""
    w = bpy.data.worlds.new('Night'); bpy.context.scene.world = w; nt = w.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputWorld'); bg = nt.nodes.new('ShaderNodeBackground')
    bg.inputs['Color'].default_value = (*lin('#0d1838'), 1); bg.inputs['Strength'].default_value = 0.9
    nt.links.new(bg.outputs[0], o.inputs[0])
    T.HAZE[:] = [lin('#14224a'), 150.0, 3500.0, 0.85]
    return T.sun(elev=30, azim=150, energy=moon_energy, color=(0.62, 0.72, 1.0), angle=2.0)

def cloud_mat():
    """Soft cumulus shading (user 2026-12-14 'make the sky and clouds look good'): bright white tops, cool blue-grey
    undersides (per-puff Generated Z), a little self-glow so they never go grey, no haze."""
    if 'CloudSoft' in _M: return _M['CloudSoft']
    m = bpy.data.materials.new('CloudSoft'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    p = N['Principled BSDF']; p.inputs['Roughness'].default_value = 1.0
    try: p.inputs['Specular IOR Level'].default_value = 0.0
    except Exception: pass
    tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0])
    mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; L.new(sp.outputs['Z'], mr.inputs['Value'])
    mr.inputs['From Min'].default_value = 0.08; mr.inputs['From Max'].default_value = 0.6
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(mr.outputs[0], mx.inputs['Factor'])
    mx.inputs[6].default_value = (*lin('#b9cbe3'), 1); mx.inputs[7].default_value = (*lin('#ffffff'), 1)
    L.new(mx.outputs[2], p.inputs['Base Color'])
    p.inputs['Emission Color'].default_value = (*lin('#eef5ff'), 1); p.inputs['Emission Strength'].default_value = 0.22 * T.gain()
    _M['CloudSoft'] = m; m.diffuse_color = (1, 1, 1, 1); return m

def cloud(name, loc, size=40.0, seed=1, n=12):
    """Fluffy cumulus: a dome of smooth puffs (big in the middle, small at the edges) on a flat base."""
    r = random.Random(seed); C = cloud_mat()
    root = bpy.data.objects.new(name, None); T.link(root); root.location = loc
    for k in range(n):
        x = r.uniform(-1, 1) * size * 0.85; y = r.uniform(-0.35, 0.35) * size
        mid = 1.0 - min(1.0, abs(x) / (size * 0.95))                     # 1 in the middle -> 0 at the ends
        s = size * (0.22 + 0.38 * mid) * r.uniform(0.8, 1.15); z = s * 0.15 + mid * size * r.uniform(0.05, 0.25)
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
        for v in bm.verts:
            v.co += v.co * (0.06 * math.sin(v.co.x * 5 + k) * math.cos(v.co.y * 4 + seed))   # lumpy
            v.co.z = max(v.co.z, -0.3)
        o = T.mesh_obj(f'{name}_{k}', bm, C, smooth=True); o.parent = root; o.location = (x, y, z); o.scale = (s, s * 0.85, s * 0.72)
        o.visible_shadow = False
    return root

def clouds(centre=(0, 0, 0), n=14, r=(400, 1600), z=(160, 320), size=(40, 90), seed=3):
    rr = random.Random(seed); out = []
    for i in range(n):
        a = rr.uniform(0, 2 * math.pi); d = rr.uniform(*r)
        out.append(cloud(f'cloud{i}', (centre[0] + math.cos(a) * d, centre[1] + math.sin(a) * d, centre[2] + rr.uniform(*z)), rr.uniform(*size), seed=seed * 31 + i))
    return out

# ==================================================================================== MESH
def rbox(name, size, loc=(0, 0, 0), m=None, parent=None, bevel=0.06, rot=(0, 0, 0), seg=3):
    """Rounded toy block (bevelled box). size = full (x, y, z)."""
    o = T.box(name, size, loc, m, rot=rot)
    if bevel:
        b = o.modifiers.new('bev', 'BEVEL'); b.width = min(bevel, min(size) * 0.45); b.segments = seg; b.limit_method = 'NONE'
        for f in o.data.polygons: f.use_smooth = True
        o.data.shade_smooth() if hasattr(o.data, 'shade_smooth') else None
    if parent: o.parent = parent
    return o

def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); T.link(e); e.empty_display_size = 0.2
    if parent: e.parent = parent
    e.location = loc; e.rotation_euler = rot; return e

def arc_pts(w, depth, z0, n=7, y=0.0, up=True):
    """Points of a smile/frown arc in the x-z plane."""
    out = []
    for i in range(n):
        t = i / (n - 1); x = (t - 0.5) * w; zz = z0 - depth * math.sin(math.pi * t) * (1 if up else -1)
        out.append((x, y, zz))
    return out

# ==================================================================================== CHARACTER
SKINS = ['#f2d3a8', '#e8b98c', '#c98f62', '#8d5a3b', '#f5dcc0', '#d9d9d9']
INK = '#1b1714'

class Blocky:
    """A Roblox-style block person. Height h (m) to the top of the head. All parts are children of joint empties."""
    def __init__(self, name, h=1.8, shirt='#d33f3f', pants='#3e5aa8', skin='#f2d3a8', shoes='#2b2b2b', sleeves=None,
                 hair=None, hair_style='short', hat=None, glasses=None, bandana=None, soot=0.0, chain=None, tie=None,
                 straps=None, belly=0.0, apron=None, outfit='tee', accent=None, eyes=None):
        self.name = name; U = h / 5.15; self.U = U; self.h = h; self.look = LOOK; self.B = sys.modules[__name__]; self._log = []; CAST.append(self)
        new = LOOK >= 2; self.show_ears = hair_style != 'long' or not hair; self.long_lash = bool(hair) and hair_style in ('long', 'bun')
        S = lambda k, c, **kw: mat(f'{name}_{k}', c, **kw)
        if new: S = lambda k, c, **kw: LK.cloth(self.B, f'{name}_{k}', c, U) if c != skin else mat(f'skin{skin}', skin)
        Msh, Mp, Msk, Mshoe = S('shirt', shirt), S('pants', pants), mat(f'skin{skin}', skin), mat(f'shoe{shoes}', shoes)
        Msl = S('sleeve', sleeves) if sleeves else Msk
        self.root = empty(name, (0, 0, 0))
        self.pelvis = empty(f'{name}.pelvis', (0, 0, 2.0 * U), self.root)
        bw = 2.0 + belly
        self.torso = rbox(f'{name}.torso', (bw * U, (1.0 + belly * 0.6) * U, 2.0 * U), (0, 0, 1.0 * U), Msh, self.pelvis, 0.09 * U)
        # neck / head (classic cylinder head with rounded rims)
        self.neck = empty(f'{name}.neck', (0, 0, 2.0 * U), self.pelvis)
        hr = 0.66 * U; hh = 1.2 * U; self.hr, self.hh = hr, hh
        hd = T.cyl(f'{name}.head', hr, hr, hh, (0, 0, 0), Msk, seg=56 if new else 28)
        for v in hd.data.vertices: v.co.z += hh / 2 + 0.04 * U     # origin AT THE NECK: face/hair/hats/glasses are placed in neck space
        b = hd.modifiers.new('bev', 'BEVEL'); b.width = 0.22 * U; b.segments = 4; b.limit_method = 'ANGLE'; b.angle_limit = rad(50)
        for f in hd.data.polygons: f.use_smooth = True
        hd.parent = self.neck; self.head = hd
        self.parts = [self.torso, hd]
        LK.face(self, self.B, skin, hair, eyes) if new else self._face(Msk)
        # arms: shoulder pivot 0.25U below torso top; upper 1.0U, lower 1.0U (hand 0.3U of skin)
        self.sh, self.el = {}, {}
        for sd, sx in (('L', 1), ('R', -1)):
            p = empty(f'{name}.sh{sd}', (sx * (bw / 2 + 0.5) * U, 0, 1.75 * U), self.pelvis)
            up = rbox(f'{name}.uarm{sd}', (0.96 * U, 0.96 * U, 1.05 * U), (0, 0, -0.27 * U), Msh, p, 0.08 * U)
            e = empty(f'{name}.el{sd}', (0, 0, -0.75 * U), p)
            lo = rbox(f'{name}.larm{sd}', (0.92 * U, 0.92 * U, 0.72 * U), (0, 0, -0.33 * U), Msl, e, 0.08 * U)
            hand = rbox(f'{name}.hand{sd}', (0.9 * U, 0.9 * U, 0.42 * U), (0, 0, -0.86 * U), Msk, e, 0.12 * U)
            self.sh[sd], self.el[sd] = p, e; self.parts += [up, lo, hand]
        # legs: hip pivots at pelvis; upper 1.0U, lower 1.0U (shoe 0.25U)
        self.hip, self.kn = {}, {}
        for sd, sx in (('L', 1), ('R', -1)):
            p = empty(f'{name}.hip{sd}', (sx * 0.5 * U, 0, 0), self.pelvis)
            up = rbox(f'{name}.uleg{sd}', (0.98 * U, 0.98 * U, 1.04 * U), (0, 0, -0.48 * U), Mp, p, 0.07 * U)
            k = empty(f'{name}.kn{sd}', (0, 0, -1.0 * U), p)
            lo = rbox(f'{name}.lleg{sd}', (0.96 * U, 0.96 * U, 0.8 * U), (0, 0, -0.4 * U), Mp, k, 0.07 * U)
            sh = rbox(f'{name}.shoe{sd}', (0.98 * U, 1.12 * U, 0.26 * U), (0, -0.06 * U, -0.87 * U), Mshoe, k, 0.08 * U)
            self.hip[sd], self.kn[sd] = p, k; self.parts += [up, lo, sh]
        if new: LK.outfit(self, self.B, outfit, shirt, pants, skin, shoes, sleeves, belly, accent); self.set_face('smile', 'eyes', None, key=False)
        # looks
        if hair: self._hair(hair, hair_style, under_hat=bool(hat))
        if hat: self._hat(*hat) if isinstance(hat, tuple) else self._hat(hat)
        if glasses: self._glasses(glasses)
        if bandana: self._bandana(bandana)
        if chain: self._chain(chain)
        if tie: rbox(f'{name}.tie', (0.3 * U, 0.08 * U, 1.3 * U), (0, -(0.5 + belly * 0.3) * U - 0.03 * U, 1.25 * U), mat(f'{name}_tie', tie), self.pelvis, 0.05 * U)
        if straps:
            Ms = mat(f'{name}_straps', straps)
            for sx in (1, -1):
                rbox(f'{name}.strap{sx}', (0.28 * U, 1.06 * U, 2.02 * U), (sx * 0.55 * U, 0, 1.0 * U), Ms, self.pelvis, 0.05 * U)
            rbox(f'{name}.bib', (1.3 * U, 0.1 * U, 0.9 * U), (0, -0.52 * U, 0.48 * U), Ms, self.pelvis, 0.04 * U)
        if apron: rbox(f'{name}.apron', (1.7 * U, 0.08 * U, 2.2 * U), (0, -0.54 * U, 0.65 * U), mat(f'{name}_apron', apron), self.pelvis, 0.04 * U)
        if soot: self._soot(soot)
        self.pose(); self.expr = 'smile'

    # ---------------------------------------------------------------- face
    def _face(self, Msk):
        U, hr, hh = self.U, self.hr, self.hh; n = self.name
        K = mat('FaceInk', INK, rough=0.35, haze=False); W = mat('FaceWhite', '#ffffff', rough=0.4, haze=False)
        R = mat('MouthRed', '#7a1f22', rough=0.5, haze=False)
        zc = hh / 2 + 0.04 * U; ys = lambda x: -math.sqrt(max(hr * hr - x * x, 0)) - 0.012 * U
        self.faces = {}
        def grp(key):
            g = empty(f'{n}.f_{key}', (0, 0, 0), self.head); FACE.add(g.name); self.faces[key] = g; return g
        def eye(g, x, z, sx=0.13, sz=0.23, name='e'):
            o = T.sphere(f'{g.name}_{name}{x:+.2f}', 1.0, (x, ys(x) + 0.03 * U, z), K, (sx * U, 0.06 * U, sz * U), seg=16, ring=10); o.parent = g; return o
        ez = zc + 0.16 * U; ex = 0.26 * U
        # eyes (open) / eyes (closed lines) / wide eyes
        g = grp('eyes');   [eye(g, s * ex, ez) for s in (1, -1)]
        g = grp('eyes_wide')    # Roblox 'scared': bigger black ovals with a white glint
        for s in (1, -1):
            eye(g, s * ex, ez + 0.03 * U, 0.17, 0.29, 'p')
            o = T.sphere(f'{g.name}_g{s}', 1.0, (s * ex + 0.05 * U, ys(s * ex + 0.05 * U) - 0.005 * U, ez + 0.12 * U), W, (0.05 * U, 0.03 * U, 0.06 * U), seg=10, ring=6); o.parent = g
        g = grp('eyes_shut')
        for s in (1, -1):
            o = T.tube(f'{g.name}_l{s}', [(s * ex - 0.12 * U, ys(s * ex) + 0.02 * U, ez), (s * ex, ys(s * ex), ez - 0.06 * U), (s * ex + 0.12 * U, ys(s * ex) + 0.02 * U, ez)], 0.03 * U, K, g)
        # half-lidded 'chill' eyes (nonchalant / unbothered): short low ovals under a flat heavy lid
        g = grp('eyes_chill')
        for s in (1, -1):
            eye(g, s * ex, ez - 0.05 * U, 0.14, 0.12, 'c')
            x0, x1 = s * ex - 0.16 * U, s * ex + 0.16 * U
            T.tube(f'{g.name}_lid{s}', [(x0, ys(x0) + 0.015 * U, ez + 0.05 * U), (x1, ys(x1) + 0.015 * U, ez + 0.05 * U)], 0.045 * U, K, g)
        # brows (angry / worried)
        for key, tilt in (('brow_angry', -1), ('brow_worried', 1)):      # inner ends DOWN = angry, UP = worried (was swapped until 2026-12-22)
            g = grp(key)
            for s in (1, -1):
                x = s * ex; z = ez + (0.40 if key == 'brow_worried' else 0.3) * U
                T.tube(f'{g.name}_{s}', [(x - 0.14 * U, ys(x) + 0.01 * U, z + s * tilt * 0.06 * U), (x + 0.14 * U, ys(x) + 0.01 * U, z - s * tilt * 0.06 * U)], 0.035 * U, K, g)
        mz = zc - 0.22 * U; y0 = ys(0) + 0.01 * U
        def mouth_arc(key, w, d, up=True, r=0.035):
            g = grp(key); T.tube(f'{g.name}_m', arc_pts(w * U, d * U, mz, y=y0, up=up), r * U, K, g); return g
        mouth_arc('smile', 0.62, 0.16); mouth_arc('frown', 0.46, 0.1, up=False); mouth_arc('smirk', 0.4, 0.07)
        g = grp('flat'); T.tube(f'{g.name}_m', [(-0.2 * U, y0, mz), (0.2 * U, y0, mz)], 0.035 * U, K, g)
        def mouth_open(key, w, h, z=mz, col=R):
            g = grp(key)
            o = T.sphere(f'{g.name}_m', 1.0, (0, y0 + 0.02 * U, z), K, (w * U, 0.05 * U, h * U), seg=20, ring=12); o.parent = g
            # (Roblox mouths are plain black: no tongue disc)
            return g
        mouth_open('open', 0.17, 0.17); mouth_open('scream', 0.24, 0.3, mz - 0.04 * U)
        g = grp('grin')   # big D smile: dark half-disc with white teeth strip
        bm = bmesh.new(); pts = [(math.cos(a) * 0.3 * U, 0, -math.sin(a) * 0.24 * U) for a in [math.pi * i / 12 for i in range(13)]]
        vv = [bm.verts.new(p) for p in pts]; bm.faces.new(vv)
        o = T.mesh_obj(f'{g.name}_m', bm, K); o.parent = g; o.location = (0, y0 - 0.02 * U, mz + 0.06 * U)
        o.modifiers.new('s', 'SOLIDIFY').thickness = 0.03 * U
        t = T.box(f'{g.name}_t', (0.5 * U, 0.02 * U, 0.06 * U), (0, y0 - 0.045 * U, mz + 0.03 * U), W); t.parent = g
        self.set_face('smile', 'eyes', None, key=False)

    EXPR = dict(smile=('smile', 'eyes', None), grin=('grin', 'eyes', None), open=('open', 'eyes_wide', None),
                scream=('scream', 'eyes_wide', 'brow_worried'), frown=('frown', 'eyes', 'brow_worried'), flat=('flat', 'eyes', None),
                worried=('frown', 'eyes_wide', 'brow_worried'), angry=('frown', 'eyes', 'brow_angry'), sleep=('flat', 'eyes_shut', None),
                smirk=('smirk', 'eyes', 'brow_angry'), tired=('flat', 'eyes_shut', 'brow_worried'), shock=('open', 'eyes_wide', 'brow_worried'),
                determined=('flat', 'eyes', 'brow_angry'), yell=('scream', 'eyes', 'brow_angry'), happy=('grin', 'eyes_shut', None),
                chill=('smirk', 'eyes_chill', None), meh=('flat', 'eyes_chill', None),
                ah=('open', 'eyes_chill', 'brow_worried'), achoo=('scream', 'eyes_shut', 'brow_worried'),   # 2026-12-20 sneeze build-up / blast
                strain=('flat', 'eyes_shut', 'brow_angry'))

    def set_face(self, mouth, eyes, brow, f=None, key=True):
        if self.look >= 2:
            if eyes == 'eyes_shut' and mouth == 'grin': eyes = 'eyes_happy'
            brow = ('brow_smirk' if (mouth, eyes, brow) == ('smirk', 'eyes', 'brow_angry') else brow) or ('brow_high' if eyes in ('eyes_wide', 'eyes_happy') else 'brow_neutral')
            if key and f is not None: self._log.append((f, eyes))
        on = set() if NO_FACE else ({mouth, eyes} | ({brow} if brow else set()))
        for k, g in self.faces.items():
            g.scale = (1, 1, 1) if k in on else (0.001, 0.001, 0.001)
            if key and f is not None: g.keyframe_insert('scale', frame=f)

    def face(self, f, expr):
        """Key an expression at frame f (snaps; see EXPR)."""
        self.expr = expr; self.set_face(*self.EXPR[expr], f=f)

    def gaze(self, f, x=0.0, z=0.0): return LK.gaze(self, f, x, z)
    def act(self, f, pose='stand', expr=None, **kw): return LK.act(self, f, pose, expr, **kw)

    # ---------------------------------------------------------------- looks
    def _hair(self, c, style, under_hat=False):
        U, hr, hh = self.U, self.hr, self.hh; new = self.look >= 2; M = LK.hair_mat(self.B, c, U) if new else mat(f'hair{c}', c, rough=0.7); z = hh + (0.10 if new else 0.04) * U
        if style == 'bald': return
        if under_hat:      # only what shows below a hat: the back, plus long hair (a full cap pokes through the crown)
            rbox(f'{self.name}.hairb', (2.06 * hr, 0.8 * U, 0.85 * U), (0, 0.32 * U, z - 0.5 * U), M, self.head, 0.15 * U)
            if style == 'long': rbox(f'{self.name}.hairl', (2.1 * hr, 0.7 * U, 1.6 * U), (0, 0.35 * U, z - 0.85 * U), M, self.head, 0.18 * U)
            return
        cap = rbox(f'{self.name}.hair', (2.08 * hr, 2.08 * hr, 0.42 * U), (0, 0.03 * U, z - 0.05 * U), M, self.head, 0.18 * U)
        back = rbox(f'{self.name}.hairb', (2.06 * hr, 0.8 * U, 0.85 * U), (0, 0.32 * U, z - 0.45 * U), M, self.head, 0.15 * U)
        if style in ('messy', 'spiky'):
            r = random.Random(len(self.name))
            for i in range(7 if style == 'messy' else 9):
                x = r.uniform(-0.8, 0.8) * hr; y = r.uniform(-0.7, 0.6) * hr
                o = rbox(f'{self.name}.tuft{i}', (0.36 * U, 0.36 * U, 0.42 * U), (x, y, z + 0.12 * U), M, self.head, 0.1 * U,
                         rot=(r.uniform(-.5, .5), r.uniform(-.5, .5), r.uniform(0, 3)))
            rbox(f'{self.name}.fringe', (1.5 * hr, 0.3 * U, 0.3 * U), (0.1 * U, -0.85 * hr, z - (0.07 if new else 0.12) * U), M, self.head, 0.1 * U, rot=(0, rad(-5 if new else -8), 0))
        elif new and style in ('short', 'long', 'bun'):      # a swept fringe: two locks with a parting
            sd = 1 if LK.seed_of(self.name) % 2 else -1
            rbox(f'{self.name}.lock0', (1.30 * hr, 0.34 * U, 0.27 * U), (-sd * 0.20 * U, -0.86 * hr, z - 0.13 * U), M, self.head, 0.11 * U, rot=(0, rad(sd * 7), 0))
            rbox(f'{self.name}.lock1', (0.74 * hr, 0.32 * U, 0.25 * U), (sd * 0.42 * U, -0.76 * hr, z - 0.13 * U), M, self.head, 0.11 * U, rot=(0, rad(-sd * 9), rad(sd * 22)))
        if style in ('messy', 'spiky'): pass
        elif style == 'long':
            rbox(f'{self.name}.hairl', (2.1 * hr, 0.7 * U, 1.6 * U), (0, 0.35 * U, z - 0.85 * U), M, self.head, 0.18 * U)
        elif style == 'bun':
            T.sphere(f'{self.name}.bun', 0.32 * U, (0, 0.35 * U, z + 0.25 * U), M).parent = self.head
        elif style == 'quiff':
            rbox(f'{self.name}.quiff', (1.3 * hr, 0.8 * U, 0.42 * U), (0, -0.3 * U, z + 0.18 * U), M, self.head, 0.18 * U, rot=(rad(-15), 0, 0))

    def _hat(self, kind, c='#222222', c2=None):
        U, hr, hh = self.U, self.hr, self.hh; z = hh + 0.04 * U; n = self.name; M = mat(f'{n}_hat', c, rough=0.55)
        if kind == 'top':
            T.cyl(f'{n}.hatb', hr * 1.45, hr * 1.45, 0.08 * U, (0, 0, z - 0.02 * U), M).parent = self.head
            T.cyl(f'{n}.hatt', hr * 0.95, hr * 0.95, 1.1 * U, (0, 0, z + 0.55 * U), M).parent = self.head
            if c2: T.cyl(f'{n}.hatband', hr * 0.97, hr * 0.97, 0.2 * U, (0, 0, z + 0.12 * U), mat(f'{n}_hat2', c2)).parent = self.head
        elif kind == 'cap':
            T.cyl(f'{n}.cap', hr * 1.03, hr * 0.95, 0.45 * U, (0, 0, z), M).parent = self.head
            rbox(f'{n}.brim', (1.4 * hr, 1.0 * hr, 0.07 * U), (0, -1.15 * hr, z - 0.17 * U), M, self.head, 0.04 * U)
        elif kind == 'captain':
            Mw = mat(f'{n}_hatw', '#f4f4f4'); Mg = mat('Gold', '#e0b23a', rough=0.3, metal=0.8)
            T.cyl(f'{n}.cap', hr * 1.12, hr * 1.0, 0.5 * U, (0, 0, z + 0.05 * U), Mw).parent = self.head
            T.cyl(f'{n}.band', hr * 1.03, hr * 1.03, 0.18 * U, (0, 0, z - 0.1 * U), M).parent = self.head
            rbox(f'{n}.brim', (1.5 * hr, 0.8 * hr, 0.07 * U), (0, -1.1 * hr, z - 0.2 * U), M, self.head, 0.04 * U)
            rbox(f'{n}.badge', (0.4 * U, 0.06 * U, 0.25 * U), (0, -1.08 * hr, z + 0.08 * U), Mg, self.head, 0.03 * U)
        elif kind == 'sun':      # wide straw sun hat
            T.cyl(f'{n}.hatb', hr * 2.0, hr * 2.0, 0.07 * U, (0, 0, z - 0.04 * U), M).parent = self.head
            T.cyl(f'{n}.hatt', hr * 0.95, hr * 0.85, 0.5 * U, (0, 0, z + 0.22 * U), M).parent = self.head
            if c2: T.cyl(f'{n}.hatband', hr * 0.97, hr * 0.97, 0.14 * U, (0, 0, z + 0.05 * U), mat(f'{n}_hat2', c2)).parent = self.head
        elif kind == 'beanie':
            T.cyl(f'{n}.cap', hr * 1.06, hr * 0.8, 0.6 * U, (0, 0, z - 0.02 * U), M).parent = self.head
        elif kind == 'hardhat':
            T.sphere(f'{n}.hh', hr * 1.08, (0, 0, z - 0.1 * U), M, (1, 1, 0.62)).parent = self.head
            T.cyl(f'{n}.hhb', hr * 1.3, hr * 1.3, 0.06 * U, (0, 0, z - 0.12 * U), M).parent = self.head
        elif kind == 'crown':
            Mg = mat('Gold', '#e0b23a', rough=0.3, metal=0.8)
            T.cyl(f'{n}.crown', hr * 0.8, hr * 0.85, 0.35 * U, (0, 0, z + 0.12 * U), Mg, seg=8).parent = self.head

    def _glasses(self, kind):
        U, hr = self.U, self.hr; n = self.name; zc = self.hh / 2 + 0.04 * U + 0.16 * U
        K = mat('Shades', '#101010', rough=0.15, metal=0.3); y = -hr - 0.06 * U
        for s in (1, -1):
            rbox(f'{n}.lens{s}', (0.46 * U, 0.08 * U, 0.3 * U), (s * 0.28 * U, y, zc), K, self.head, 0.06 * U)
        rbox(f'{n}.bridge', (0.2 * U, 0.05 * U, 0.06 * U), (0, y, zc + 0.06 * U), K, self.head, 0.0)
        if kind == 'gold':
            rbox(f'{n}.gframe', (1.1 * U, 0.05 * U, 0.06 * U), (0, y - 0.01 * U, zc + 0.15 * U), mat('Gold', '#e0b23a', rough=0.3, metal=0.8), self.head, 0.0)
        for s in (1, -1):   # arms to the ears
            rbox(f'{n}.garm{s}', (0.05 * U, hr * 1.1, 0.05 * U), (s * hr * 0.98, y + hr * 0.55, zc + 0.08 * U), K, self.head, 0.0)

    def _bandana(self, c):
        U = self.U; M = mat(f'{self.name}_band', c, rough=0.7)
        T.cyl(f'{self.name}.band', 0.62 * U, 0.66 * U, 0.26 * U, (0, 0, 2.05 * U), M, seg=16).parent = self.pelvis
        T.tri_obj(f'{self.name}.bandtri', [(-0.4 * U, -0.62 * U, 2.0 * U), (0.4 * U, -0.62 * U, 2.0 * U), (0.0, -0.58 * U, 1.55 * U)], [(0, 1, 2)], M, self.pelvis, solid=0.04 * U)

    def _chain(self, c):
        U = self.U; M = mat('Gold', c, rough=0.25, metal=0.9)
        pts = [(math.sin(a) * 0.7 * U, -0.51 * U - 0.02 * U * math.cos(a), 2.0 * U - math.cos(a) * 0.55 * U) for a in [rad(-70 + 14 * i) for i in range(11)]]
        T.tube(f'{self.name}.chain', pts, 0.06 * U, M, self.pelvis)
        T.sphere(f'{self.name}.medal', 0.16 * U, (0, -0.58 * U, 1.42 * U), M, (1, 0.4, 1)).parent = self.pelvis

    def _soot(self, amt):
        """Dark smudges on the face and shirt (poor district workers)."""
        U, hr = self.U, self.hr; K = mat('Soot', '#2a2522', rough=0.9, haze=False); r = random.Random(len(self.name) * 7)
        zc = self.hh / 2 + 0.04 * U
        for i in range(0):      # no face smudges: on a Roblox face any dark dot reads as an extra eye or mouth
            x = r.choice((-1, 1)) * r.uniform(0.3, 0.55) * hr; z = zc + r.uniform(-0.42, -0.12) * U; y = -math.sqrt(max(hr * hr - x * x, 0)) - 0.005 * U
            o = T.sphere(f'{self.name}.soot{i}', 1.0, (x, y, z), K, (r.uniform(.08, .16) * U, 0.02 * U, r.uniform(.05, .1) * U), seg=12, ring=6); o.parent = self.head
        for i in range(int(3 + amt * 4)):
            x = r.uniform(-0.8, 0.8) * U; z = r.uniform(0.2, 1.8) * U
            o = T.sphere(f'{self.name}.soott{i}', 1.0, (x, -0.51 * U, z), K, (r.uniform(.1, .25) * U, 0.02 * U, r.uniform(.06, .14) * U), seg=12, ring=6); o.parent = self.pelvis

    # ---------------------------------------------------------------- pose + keys
    def place(self, loc, rot_z=0.0):
        """Feet on loc (x, y, ground z); rot_z in degrees (0 = facing -Y)."""
        self.root.location = loc; self.root.rotation_euler = (0, 0, rad(rot_z)); return self

    def pose(self, la=(0, 0, 0), ra=(0, 0, 0), le=0, re=0, ll=(0, 0), rl=(0, 0), lk=0, rk=0, head=(0, 0, 0), body=(0, 0, 0), lift=0.0, **_):
        U = self.U
        def arm(p, a, sx):
            a = tuple(a) + (0,) * (3 - len(a)); p.rotation_euler = (rad(-a[0]), rad(-sx * a[1]), rad(sx * a[2]))
        arm(self.sh['L'], la, 1); arm(self.sh['R'], ra, -1)
        self.el['L'].rotation_euler = (rad(-le), 0, 0); self.el['R'].rotation_euler = (rad(-re), 0, 0)
        def leg(p, a, sx):
            a = tuple(a) + (0,) * (2 - len(a)); p.rotation_euler = (rad(-a[0]), rad(-sx * a[1]), 0)
        leg(self.hip['L'], ll, 1); leg(self.hip['R'], rl, -1)
        self.kn['L'].rotation_euler = (rad(lk), 0, 0); self.kn['R'].rotation_euler = (rad(rk), 0, 0)
        h = tuple(head) + (0,) * (3 - len(head)); self.neck.rotation_euler = (rad(h[0]), rad(h[2]), rad(h[1]))
        b = tuple(body) + (0,) * (3 - len(body)); self.pelvis.rotation_euler = (rad(b[0]), rad(b[2]), rad(b[1]))
        self.pelvis.location = (0, 0, 2.0 * U + lift)
        return self

    def P(self, name, **over):
        """Pose from a preset in POSES, with overrides."""
        d = dict(POSES[name]); d.update(over); return self.pose(**d)

    def key(self, f, root=True):
        objs = [self.pelvis, self.neck] + list(self.sh.values()) + list(self.el.values()) + list(self.hip.values()) + list(self.kn.values())
        for o in objs: o.keyframe_insert('rotation_euler', frame=f)
        self.pelvis.keyframe_insert('location', frame=f)
        if root: self.root.keyframe_insert('location', frame=f); self.root.keyframe_insert('rotation_euler', frame=f)
        return self

    def at(self, f, loc=None, rot_z=None, pose='stand', expr=None, **over):
        """One call = one key: place (optional), preset pose + overrides, expression (optional)."""
        if loc is not None: self.root.location = loc
        if rot_z is not None: self.root.rotation_euler = (0, 0, rad(rot_z))
        self.P(pose, **over); self.key(f)
        if expr: self.face(f, expr)
        return self

    def sit_at(self, seat, rot_z=0.0, pose='sit', f=None, expr=None, **over):
        """Seat the pelvis on a surface: seat = (x, y, seat-top z). Works for 'sit' and 'lounge' (body reclines back).
        Root z is solved so the thighs rest ON the seat (never floating above or sunk in)."""
        d = dict(POSES[pose]); d.update(over); lift = d.get('lift', 0.0)
        self.root.location = (seat[0], seat[1], seat[2] + 0.49 * self.U - 2.0 * self.U - lift)
        self.root.rotation_euler = (0, 0, rad(rot_z)); self.pose(**d)
        if f is not None:
            self.key(f)
            if expr: self.face(f, expr)
        return self

    def lie_at(self, bed, rot_z=0.0, f=None, expr='sleep', side=False):
        """Lie on the back on a bed top: bed = the FEET end (x, y, z); head points +Y (before rot_z), face up."""
        U = self.U
        self.root.location = (bed[0], bed[1], bed[2] + 0.5 * U); self.root.rotation_euler = (rad(-90), 0, rad(rot_z))
        self.root.location = (bed[0], bed[1] - 0 * U, bed[2] + 0.5 * U)
        self.P('lie')
        if side: self.root.rotation_euler = (rad(-90), rad(90), rad(rot_z))
        if f is not None:
            self.key(f)
            if expr: self.face(f, expr)
        return self

    def hand_world(self, side='R'):
        bpy.context.view_layer.update()
        return self.el[side].matrix_world @ Vector((0, 0, -0.9 * self.U))


# Poses (degrees). Arms: (forward, out, twist); legs: (forward, out); elbows/knees: bend; head: (nod, turn, tilt); body: (lean, twist, side)
POSES = {
    'stand':    dict(la=(0, 6), ra=(0, 6), le=8, re=8),
    'idle':     dict(la=(4, 8), ra=(-4, 8), le=14, re=10, head=(-3, 0, 2)),
    'wave_a':   dict(la=(0, 6), ra=(10, 150, 0), re=30, head=(0, 0, -6), body=(0, 0, 3)),
    'wave_b':   dict(la=(0, 6), ra=(10, 120, 0), re=60, head=(0, 0, -6), body=(0, 0, 3)),
    'cheer':    dict(la=(20, 155), ra=(20, 155), le=10, re=10, head=(-12, 0, 0), lift=0.05),
    'scream':   dict(la=(150, 30), ra=(150, 30), le=70, re=70, head=(-15, 0, 0), body=(-6, 0, 0)),
    'panic_a':  dict(la=(160, 20), ra=(120, 40), le=20, re=30, ll=(25, 0), rl=(-15, 0), lk=30, rk=10, head=(-12, 20, 0)),
    'panic_b':  dict(la=(120, 40), ra=(160, 20), le=30, re=20, ll=(-15, 0), rl=(25, 0), lk=10, rk=30, head=(-12, -20, 0)),
    'point':    dict(la=(0, 6), ra=(85, 5), re=0, head=(0, 0, 0), body=(0, -10, 0)),
    'shrug':    dict(la=(10, 40), ra=(10, 40), le=90, re=90, head=(0, 0, 10)),
    'facepalm': dict(la=(0, 6), ra=(60, -20), re=125, head=(18, 0, 0)),
    'sit':      dict(la=(20, 8), ra=(20, 8), le=30, re=30, ll=(90, 6), rl=(90, 6), lk=90, rk=90, lift=-0.0),
    'lounge':   dict(la=(-10, 50), ra=(-10, 50), le=120, re=120, ll=(70, 8), rl=(80, 8), lk=10, rk=25, body=(-50, 0, 0), head=(20, 0, 0)),
    'lie':      dict(la=(0, 12), ra=(0, 12), le=10, re=10, ll=(0, 4), rl=(0, 4)),
    'drink':    dict(la=(0, 6), ra=(60, -10, 0), re=130, head=(-28, 0, 0)),
    'sip':      dict(la=(0, 6), ra=(55, -15, 0), re=120, head=(-8, 0, 0)),
    'hold':     dict(la=(40, 5), ra=(40, 5), le=60, re=60),
    'shovel_dig':   dict(la=(55, 0, 0), ra=(30, 0, 0), le=20, re=60, ll=(30, 0), rl=(-10, 0), lk=45, rk=20, body=(30, -15, 0), head=(-15, 0, 0), lift=-0.12),
    'shovel_throw': dict(la=(110, 0, 0), ra=(80, 0, 0), le=20, re=50, ll=(10, 0), rl=(-20, 0), lk=10, rk=15, body=(-8, 25, 0), head=(-15, 10, 0)),
    'crawl_a':  dict(la=(160, 0), ra=(120, 0), le=10, re=40, ll=(80, 0), rl=(40, 0), lk=110, rk=80, body=(88, 0, 0), head=(-70, 0, 0), lift=-0.55),
    'crawl_b':  dict(la=(120, 0), ra=(160, 0), le=40, re=10, ll=(40, 0), rl=(80, 0), lk=80, rk=110, body=(88, 0, 0), head=(-70, 0, 0), lift=-0.55),
    'pull_a':   dict(la=(70, 0), ra=(70, 0), le=20, re=20, ll=(30, 0), rl=(-15, 0), lk=40, rk=10, body=(15, 0, 0), lift=-0.1),
    'pull_b':   dict(la=(40, 0), ra=(40, 0), le=70, re=70, ll=(10, 0), rl=(-35, 0), lk=20, rk=10, body=(-25, 0, 0), head=(-15, 0, 0)),
    'tired':    dict(la=(5, 3), ra=(5, 3), le=5, re=5, head=(25, 0, 8), body=(12, 0, 0), lift=-0.03),
    'clap_a':   dict(la=(70, -18), ra=(70, -18), le=60, re=60),
    'clap_b':   dict(la=(70, 8), ra=(70, 8), le=60, re=60),
    'bow':      dict(la=(0, 5), ra=(60, -30), re=100, body=(35, 0, 0), head=(10, 0, 0)),
    'push':     dict(la=(80, 5), ra=(80, 5), le=10, re=10, ll=(30, 0), rl=(-30, 0), lk=20, rk=5, body=(20, 0, 0)),
    'swim':     dict(la=(150, 20), ra=(20, 20), le=20, re=20, ll=(-10, 0), rl=(10, 0), body=(80, 0, 0)),
    # 2026-12-17 (Taller Every Month): cool / everyday poses
    'pockets':  dict(la=(-6, 3), ra=(-6, 3), le=6, re=6, head=(-6, 0, 6)),                      # relaxed arms, chin up (nonchalant)
    'cool':     dict(la=(-6, 3), ra=(-6, 3), le=6, re=6, body=(-3, 0, 4), head=(-10, 14, 8), rl=(-6, 8), rk=6),   # leaned back, head turned, unbothered
    'duck':     dict(la=(10, 10), ra=(10, 10), le=20, re=20, ll=(20, 0), rl=(20, 0), lk=30, rk=30, body=(40, 0, 0), head=(-8, 0, 0)),  # + lift=-0.033*h
    'selfie':   dict(la=(0, 6), ra=(115, 25, 0), re=25, head=(-6, -10, -8)),                  # right arm up-front holding a phone at face height
    'nod':      dict(la=(-6, 3), ra=(-6, 3), le=6, re=6, head=(14, 0, 0)),
    'phone':    dict(la=(0, 6), ra=(90, -15, 0), re=160, head=(4, 0, -16)),                   # right hand (phone) at the right ear, head tilted into it
    'armrest':  dict(la=(0, 6), ra=(55, -40, 0), re=95, body=(0, 0, -6), head=(0, 0, -8)),      # right forearm out flat (leaning on something)
    # 2026-12-20 (Sneeze Town): sneeze cycle. 'ah' = head + chest back, shoulders up; 'achoo' = whip forward, arms jolt, knees dip
    'ah':       dict(la=(-10, 14), ra=(-10, 14), le=25, re=25, head=(-28, 0, 0), body=(-12, 0, 0), lift=0.02),
    'achoo':    dict(la=(25, 22), ra=(25, 22), le=40, re=40, head=(30, 0, 0), body=(24, 0, 0), lk=14, rk=14, ll=(8, 0), rl=(8, 0), lift=-0.04),
    'hold_nose': dict(la=(0, 6), ra=(70, -25, 0), re=150, head=(6, 0, 0), body=(4, 0, 0)),     # right finger under the nose (holding a sneeze in)
}

def cycle(c, f0, f1, a, b, kind='run', period=8, rot_z=None, expr=None, arms=True, bob=None):
    """Walk/run from point a to b (feet z from a/b) over frames f0..f1 (12 fps units). period = frames per full stride."""
    if c.look >= 2: return LK.gait(c, f0, f1, a, b, kind, period, rot_z, expr, 1.0 if arms else 0.2, 1.0 if bob is None else min(1.5, bob / (0.08 if kind == 'run' else 0.04)))
    a, b = Vector(a), Vector(b)
    if rot_z is None:
        d = b - a; rot_z = math.degrees(math.atan2(d.x, -d.y)) if d.length > 1e-6 else 0.0
    sw, kn, el, lean, up = (50, 80, 85, 12, 0.08) if kind == 'run' else (28, 45, 20, 3, 0.04)
    if bob is not None: up = bob
    q = max(1, period // 4); f = f0; i = 0
    while f <= f1:
        t = (f - f0) / max(1, f1 - f0); ph = (i % 4)
        s = [1, 0, -1, 0][ph]
        c.root.location = a.lerp(b, t); c.root.rotation_euler = (0, 0, rad(rot_z))
        c.pose(la=(-s * sw * (1 if arms else 0.2), 8), ra=(s * sw * (1 if arms else 0.2), 8), le=el, re=el,
               ll=(s * sw * 0.9, 0), rl=(-s * sw * 0.9, 0), lk=kn * (0.25 if s > 0 else (1 if s < 0 else 0.7)), rk=kn * (0.25 if s < 0 else (1 if s > 0 else 0.7)),
               body=(lean, s * 6, 0), lift=(up if s == 0 else -up * 0.4), head=(-lean * 0.5, 0, 0))
        c.key(f)
        if expr and i == 0: c.face(f, expr)
        f += q; i += 1
    return c

def run(c, f0, f1, a, b, **kw): return cycle(c, f0, f1, a, b, 'run', **kw)
def walk(c, f0, f1, a, b, **kw): kw.setdefault('period', 12); return cycle(c, f0, f1, a, b, 'walk', **kw)

def finish():
    """Ease every key (auto-clamped Bezier) and snap expression toggles. Look 2: adds blinks, breathing and head drift first."""
    for c in CAST:
        if c.look >= 2 and not getattr(c, '_alive', False):
            c._alive = True
            try: LK.shorts_fix(c); LK.alive(c, bpy.context.scene.frame_end)
            except ReferenceError: pass                              # the script deleted this one
    for o in bpy.data.objects:
        ad = o.animation_data
        if not ad or not ad.action: continue
        snap = o.name in FACE
        for fc in _fcurves(ad.action):
            for k in fc.keyframe_points:
                if snap or fc.data_path == 'hide_render': k.interpolation = 'CONSTANT'
                else: k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
            fc.update()

def _fcurves(a):
    fcs = list(getattr(a, 'fcurves', []) or [])
    for layer in getattr(a, 'layers', []):
        for st in layer.strips:
            for cb in getattr(st, 'channelbags', []): fcs += list(cb.fcurves)
    return fcs

def person(i, name=None, h=None, **kw): return LK.person(sys.modules[__name__], i, name, h, **kw)

def show(o, f, on=True):
    """Key visibility (render) of an object and its children at frame f."""
    for x in [o] + list(o.children_recursive):
        x.hide_render = not on; x.keyframe_insert('hide_render', frame=f)

def cam(loc, look, lens=30, focus=None, fstop=2.8):
    return T.camera(Vector(loc), Vector(look), lens=lens, focus=focus, fstop=fstop)

def shake(cam_obj, f0, f1, amp=0.03, freq=6.0, seed=1):
    """Hand-held / impact shake as Noise modifiers on rotation (low frequency, no ghosting)."""
    ad = cam_obj.animation_data
    if not ad or not ad.action: cam_obj.keyframe_insert('rotation_euler', frame=f0)
    for fc in _fcurves(cam_obj.animation_data.action):
        if fc.data_path == 'rotation_euler':
            m = fc.modifiers.new('NOISE'); m.scale = 12.0 / freq; m.strength = amp; m.phase = seed * 7 + fc.array_index * 13
            m.use_restricted_range = True; m.frame_start = f0; m.frame_end = f1; m.blend_in = 2; m.blend_out = 2


# ==================================================================================== SNEEZE / GROW FX (2026-12-20, Sneeze Town)
def mouth_world(c, f):
    """World point just in front of c's mouth at frame f (after c's keys are in)."""
    sc = bpy.context.scene; sc.frame_set(int(f)); bpy.context.view_layer.update()
    U = c.U; zc = c.hh / 2 + 0.04 * U
    return c.neck.matrix_world @ Vector((0, -c.hr - 0.08 * U, zc - 0.22 * U))

def facing(c, f):
    """Unit vector c's face points along at frame f (head included)."""
    sc = bpy.context.scene; sc.frame_set(int(f)); bpy.context.view_layer.update()
    m = c.neck.matrix_world.to_3x3(); v = m @ Vector((0, -1, 0)); return v.normalized()

def puff_mat():
    if 'SneezePuff' in _M: return _M['SneezePuff']
    m = bpy.data.materials.new('SneezePuff'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (0.93, 0.97, 1.0, 1); p.inputs['Roughness'].default_value = 1.0
    p.inputs['Emission Color'].default_value = (0.9, 0.95, 1.0, 1); p.inputs['Emission Strength'].default_value = 0.35 * T.gain()
    try: p.inputs['Alpha'].default_value = 0.82
    except Exception: pass
    _M['SneezePuff'] = m; return m

def puff(name, origin, direction, f, reach=1.6, size=0.12, n=16, life=7, seed=1, spread=0.35):
    """Cartoon sneeze blast: n soft white puffs + droplets burst from origin along direction at frame f, spread in a cone,
    grow, slow down and shrink away over `life` frames. Origin/direction in world space (see mouth_world/facing)."""
    r = random.Random(seed); d = Vector(direction).normalized(); o0 = Vector(origin)
    side = d.cross(Vector((0, 0, 1))); side = side.normalized() if side.length > 1e-4 else Vector((1, 0, 0)); up = side.cross(d).normalized()
    root = empty(name, (0, 0, 0)); out = []
    for k in range(n):
        drop = k >= n * 0.7
        rr = size * (0.25 if drop else r.uniform(0.7, 1.3))
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
        o = T.mesh_obj(f'{name}_{k}', bm, puff_mat(), smooth=True); o.parent = root; o.visible_shadow = False
        dirk = (d + side * r.uniform(-spread, spread) + up * r.uniform(-spread * 0.6, spread * 0.8)).normalized()
        dist = reach * r.uniform(0.55, 1.15) * (1.3 if drop else 1.0)
        f0 = f + r.uniform(0, 1.2)
        for ff, t, s in ((1, 0, 0.0), (f0 - 0.01, 0, 0.0), (f0, 0.05, 0.4), (f0 + 1.5, 0.55, 1.0), (f0 + life * 0.6, 0.88, 1.15), (f0 + life, 1.0, 0.0)):
            if ff < 1: continue
            o.location = o0 + dirk * dist * t; sc = max(s * rr, 0.0005); o.scale = (sc, sc, sc)
            o.keyframe_insert('location', frame=ff); o.keyframe_insert('scale', frame=ff)
        out.append(o)
    return root

def grow(o, f, factor=10.0, n=(1.5, 4, 7), anticip=0.9, base=None):
    """Sneeze growth pop on object o (origin at its base): small squash at f, overshoot to factor*1.18, settle to factor.
    Keys scale only; o keeps its base scale before f."""
    b = Vector(base) if base is not None else o.scale.copy()
    for ff, k in ((max(1, f - 1), 1.0), (f, anticip), (f + n[0], factor * 1.18), (f + n[1], factor * 0.93), (f + n[2], factor)):
        o.scale = b * k; o.keyframe_insert('scale', frame=ff)
    o.scale = b

def ring(name, loc, f, r1=30.0, life=8, thick=0.25, z_up=True):
    """Expanding shock ring (soft white torus) from loc at frame f to radius r1 over `life` frames, thinning out."""
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.06, major_segments=64, minor_segments=8, location=loc)
    o = bpy.context.active_object; o.name = name; o.data.materials.append(puff_mat()); o.visible_shadow = False
    for p in o.data.polygons: p.use_smooth = True
    if not z_up: o.rotation_euler = (rad(90), 0, 0)
    for ff, s, t in ((1, 0.001, 1), (f, 0.2, 1), (f + life * 0.5, r1 * 0.7, 0.8), (f + life, r1, 0.001)):
        o.scale = (s, s, max(t * thick / 0.06, 0.001) * (1 if s > 0.01 else 0.01)); o.keyframe_insert('scale', frame=ff)
    return o

def sneeze(c, f, loc=None, rot_z=None, pose_after='stand', expr_after='shock', build=6, puff_kw=None, seed=1, **over):
    """Full sneeze on c landing at frame f: 'ah' build-up from f-build (head back, eyes heavy), 'achoo' snap at f + puff,
    recover by f+5. Returns (origin, direction) of the blast. Any pose overrides go to the 'achoo' key."""
    c.at(f - build, loc, rot_z, 'stand', 'flat')
    c.at(f - build * 0.55, loc, rot_z, 'ah', 'ah')
    c.at(f - 1, loc, rot_z, 'ah', 'ah', head=(-34, 0, 0), body=(-15, 0, 0))
    c.at(f, loc, rot_z, 'achoo', 'achoo', **over)
    c.at(f + 2, loc, rot_z, 'achoo', None, head=(20, 0, 0), body=(14, 0, 0))
    c.at(f + 5, loc, rot_z, pose_after, expr_after)
    o, d = mouth_world(c, f), facing(c, f)
    kw = dict(reach=1.4 * c.h / 1.8, size=0.11 * c.h / 1.8); kw.update(puff_kw or {})
    puff(f'{c.name}_puff{f}', o, d, f, seed=seed, **kw)
    return o, d
