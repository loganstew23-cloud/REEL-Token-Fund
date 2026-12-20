"""Quarter-4 props + helpers for 'We Never Leave the Boat' (shots 15-18).   import kit_q4 as K
- coal-chute interior (duct) at its own origin, gold jam + coal plug, flashlight with a beam
- grounding key helper (feet/knees/hands exactly on the floor in any parent space)
- camera cuts with timeline markers that survive the 24 fps stretch of T.render_anim
- floor holes (boolean) + dark shaft + open grate lid, star glint, confetti, balloons, trophy, party stage
"""
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix, Euler
import toolkit as T, blocky as B
import world as W

rad = math.radians
M = B.mat

# ==================================================================================== KEYS / CAMERA CUTS
def lowest(c, ref=None):
    bpy.context.view_layer.update()
    inv = ref.matrix_world.inverted() if ref else Matrix.Identity(4)
    m = 1e9
    for o in c.parts:
        mw = o.matrix_world
        for v in o.bound_box:
            m = min(m, (inv @ (mw @ Vector(v))).z)
    return m

def gkey(c, f, loc, rot_z=None, pose='stand', expr=None, floor=None, **over):
    """Key a pose with the lowest body part exactly on the floor (floor z = loc[2] unless given), in the root's parent space."""
    c.root.location = loc
    if rot_z is not None: c.root.rotation_euler = (0, 0, rad(rot_z))
    c.P(pose, **over)
    fz = loc[2] if floor is None else floor
    c.root.location.z += fz - lowest(c, c.root.parent); c.key(f)
    if expr: c.face(f, expr)
    return c

def cuts(pairs):
    """Camera switches: [(frame, cam), ...] as timeline markers (12 fps key units)."""
    s = bpy.context.scene
    for f, cam in pairs:
        m = s.timeline_markers.new(f'cut{f}', frame=f); m.camera = cam
    s.camera = pairs[0][1]

def markers_for_anim():
    """T.render_anim stretches keys x2 for 24 fps but not markers: move them with the keys (call right before render_anim)."""
    s = bpy.context.scene
    if int(os.environ.get('FPS', '24')) == 24 and s.render.fps != 24:
        for m in s.timeline_markers: m.frame = m.frame * 2

def cam_at(s, f):
    """Make the marker camera active for a still at key frame f."""
    best = None
    for m in s.timeline_markers:
        if m.frame <= f and (best is None or m.frame > best.frame): best = m
    if best: s.camera = best.camera

def linear(o):
    if o.animation_data and o.animation_data.action:
        for fc in B._fcurves(o.animation_data.action):
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'

# ==================================================================================== CHUTE INTERIOR
class Duct:
    """Inside of the coal chute: a square steel tunnel, local +Y = up-slope, floor z = 0, x -0.95..0.95, roof z 1.9.
    Built at `origin`, pitched up by `slope` degrees. Use .w(local) for world points (cameras), parent things to .root."""
    def __init__(self, origin=(0, 0, 0), slope=24.0, y0=-6.0, y1=12.0, name='Duct'):
        self.root = B.empty(name, origin, None, (rad(slope), 0, 0)); r = random.Random(11)
        Mst = M('DuctSteel', '#4a433d', rough=0.55, metal=0.45); Mseam = M('DuctSeam', '#2e2925', rough=0.6, metal=0.4)
        Msoot = M('DuctSoot', '#1a1614', rough=0.95); Mriv = M('DuctRivet', '#6e6258', rough=0.4, metal=0.6)
        L = y1 - y0; yc = (y0 + y1) / 2
        for nm, sz, p in (('floor', (2.1, L, 0.1), (0, yc, -0.05)), ('roof', (2.1, L, 0.1), (0, yc, 1.95)),
                          ('wl', (0.1, L, 2.1), (-1.0, yc, 0.95)), ('wr', (0.1, L, 2.1), (1.0, yc, 0.95))):
            T.box(f'{name}_{nm}', sz, p, Mst).parent = self.root
        y = y0 + 0.6
        while y < y1:                 # seam rings with rivets
            for nm, sz, p in (('f', (1.9, 0.12, 0.04), (0, y, 0.02)), ('r', (1.9, 0.12, 0.04), (0, y, 1.88)),
                              ('l', (0.04, 0.12, 1.9), (-0.93, y, 0.95)), ('rr', (0.04, 0.12, 1.9), (0.93, y, 0.95))):
                T.box(f'{name}_seam{nm}{y:.1f}', sz, p, Mseam).parent = self.root
            for z in (0.3, 0.95, 1.6):
                for x in (-0.91, 0.91): T.sphere(f'{name}_riv{x}{y:.1f}{z}', 0.035, (x, y + 0.12, z), Mriv, seg=8, ring=6).parent = self.root
            y += 1.3
        for i in range(26):           # soot streaks + coal dust on the floor
            x = r.uniform(-0.8, 0.8); yy = r.uniform(y0, y1)
            T.box(f'{name}_dust{i}', (r.uniform(0.1, 0.35), r.uniform(0.2, 0.8), 0.015), (x, yy, 0.008), Msoot, rot=(0, 0, r.uniform(0, 3))).parent = self.root
        for i in range(14):
            bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r.uniform(0.04, 0.09))
            o = T.mesh_obj(f'{name}_crumb{i}', bm, M('CoalLump', '#1c1b1d', rough=0.85)); o.parent = self.root
            o.location = (r.uniform(-0.8, 0.8), r.uniform(y0, y1 - 6), 0.04)
        # far bottom end: a warm dim glow (the open hatch / boiler room below)
        T.box(f'{name}_endglow', (1.9, 0.05, 1.9), (0, y0 + 0.05, 0.95), B.glow('DuctEnd', '#ff8a3a', 0.6)).parent = self.root
        T.box(f'{name}_endcap', (2.1, 0.1, 2.1), (0, y1, 0.95), Msoot).parent = self.root
        self.mw = self.root.matrix_world.copy()

    def w(self, p):
        bpy.context.view_layer.update(); return self.root.matrix_world @ Vector(p)

def coal_mat():
    return M('CoalQ4', '#0c0b0d', rough=0.38)

def coal_plug(parent, y0, y1, n=60, seed=3, name='plug', mat=None, mass=False):
    """Coal lumps heaped in the duct from y0 to y1 (local), resting on the floor and against the jam. Returns objects."""
    r = random.Random(seed); out = []; Mc = mat or coal_mat()
    for i in range(n):
        t = r.random(); y = y0 + t * (y1 - y0)
        hmax = 0.5 + 1.3 * min(1.0, t * 2.5)
        rr = r.uniform(0.14, 0.26)
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rr)
        o = T.mesh_obj(f'{name}{i}', bm, Mc); o.parent = parent
        o.location = (r.uniform(-0.78, 0.78), y, r.uniform(rr, max(rr, hmax - rr)))
        o.rotation_euler = (r.random() * 3, r.random() * 3, r.random() * 3); out.append(o)
    if not mass: return out
    bk = T.box(f'{name}_mass', (1.9, 2.0, 1.9), (0, y1 + 1.0, 0.95), Mc); bk.parent = parent     # solid coal behind the loose lumps
    return out

def flashlight(c, side='R', energy=180.0, spot=34.0, name='torch'):
    """Torch in the hand, beam = spot light along the forearm. Returns (torch empty, light object)."""
    U = c.U; e = c.el[side]
    root = B.empty(name, (0, 0, -0.86 * U), e)
    T.cyl(name + '_body', 0.05, 0.05, 0.32, (0, 0, -0.05), M('TorchBody', '#d23a2a', rough=0.4), seg=12).parent = root
    T.cyl(name + '_head', 0.075, 0.055, 0.1, (0, 0, -0.24), M('TorchMetal', '#b8bcc2', rough=0.3, metal=0.8), seg=12).parent = root
    T.cyl(name + '_lens', 0.066, 0.066, 0.01, (0, 0, -0.295), B.glow('TorchLens', '#fff4d6', 8.0), seg=12).parent = root
    ld = bpy.data.lights.new(name + '_beam', 'SPOT'); ld.energy = energy; ld.spot_size = rad(spot); ld.spot_blend = 0.35
    ld.color = (1.0, 0.95, 0.82); ld.shadow_soft_size = 0.03
    lo = bpy.data.objects.new(name + '_beam', ld); T.link(lo); lo.parent = root; lo.location = (0, 0, -0.31)
    return root, lo

def point(name, loc, energy, color=(1, 0.8, 0.5), size=0.3, parent=None):
    ld = bpy.data.lights.new(name, 'POINT'); ld.energy = energy; ld.color = color; ld.shadow_soft_size = size
    o = bpy.data.objects.new(name, ld); T.link(o); o.location = loc
    if parent: o.parent = parent
    return o

def area(name, loc, look, energy, size=2.0, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.size = size; ld.color = color
    o = bpy.data.objects.new(name, ld); T.link(o); o.location = loc; T.aim(o, Vector(look)); return o

def glint(name, loc, f, size=0.25, parent=None, c='#fff6d0', hold=2):
    """Cartoon 4-point star sparkle that pops at frame f (scale 0 -> 1 -> 0, quarter spin)."""
    root = B.empty(name, loc, parent); Mg = B.glow('Glint', c, 14.0)
    for k, (sx, sz) in enumerate(((1.0, 0.07), (0.07, 1.0))):
        bm = bmesh.new()
        pts = [(-sx, 0, 0), (0, 0, sz * 0.12 + 0.07), (sx, 0, 0), (0, 0, -(sz * 0.12 + 0.07))] if k == 0 else [(0, 0, -sz), (0.07, 0, 0), (0, 0, sz), (-0.07, 0, 0)]
        vv = [bm.verts.new(p) for p in pts]; bm.faces.new(vv)
        o = T.mesh_obj(f'{name}_{k}', bm, Mg); o.parent = root; o.visible_shadow = False
    for ff, s, r in ((f - 2, 0.001, 0), (f, size, 30), (f + hold, size * 0.8, 60), (f + hold + 2, 0.001, 90)):
        root.scale = (s, s, s); root.rotation_euler = (0, rad(r), 0)
        root.keyframe_insert('scale', frame=ff); root.keyframe_insert('rotation_euler', frame=ff)
    return root

def key_glow(mat, f, strength):
    for n in mat.node_tree.nodes:
        if n.type == 'EMISSION':
            n.inputs['Strength'].default_value = strength * T.gain(); n.inputs['Strength'].keyframe_insert('default_value', frame=f)
            return

# ==================================================================================== DECK HOLES / HATCHES
def cut_hole(floor_obj, center, size, depth=3.0, name='Hole', shaft_mat=None):
    """Boolean a rectangular hole into a floor slab (world xy center, size (x, y)) and line it with a dark shaft."""
    cutter = T.box(name + '_cutter', (size[0], size[1], 2.0), (center[0], center[1], 0.0)); cutter.hide_render = True; cutter.hide_viewport = True
    b = floor_obj.modifiers.new('hole', 'BOOLEAN'); b.object = cutter; b.operation = 'DIFFERENCE'; b.solver = 'EXACT'
    Ms = shaft_mat or M('ShaftDark', '#17130f', rough=0.9)
    x, y = center; sx, sy = size; t = 0.08; z = -depth / 2 - 0.001
    # walls sit just INSIDE the cut (inner faces in front of the slab's cut faces, top flush with the deck) so no tile face shows
    for nm, sz, p in (('n', (sx, t, depth), (x, y + sy / 2 - t / 2 - 0.005, z)), ('s', (sx, t, depth), (x, y - sy / 2 + t / 2 + 0.005, z)),
                      ('e', (t, sy, depth), (x + sx / 2 - t / 2 - 0.005, y, z)), ('w', (t, sy, depth), (x - sx / 2 + t / 2 + 0.005, y, z)),
                      ('b', (sx, sy, t), (x, y, -depth))):
        T.box(f'{name}_{nm}', sz, p, Ms)
    return cutter

def frame_rim(center, size, m, name='Rim', w=0.09, h=0.04):
    x, y = center; sx, sy = size
    for nm, sz, p in (('n', (sx + 2 * w, w, h), (x, y + sy / 2 + w / 2, h / 2)), ('s', (sx + 2 * w, w, h), (x, y - sy / 2 - w / 2, h / 2)),
                      ('e', (w, sy, h), (x + sx / 2 + w / 2, y, h / 2)), ('w', (w, sy, h), (x - sx / 2 - w / 2, y, h / 2))):
        T.box(f'{name}_{nm}', sz, p, m)

def grate_lid(center, size, hinge_side=1, open_deg=170, m=None, name='Grate'):
    """Bar grate lid hinged on the +X (hinge_side=1) or -X edge, flipped open onto the deck."""
    x, y = center; sx, sy = size; m = m or M('GrateIron', '#3a3836', rough=0.5, metal=0.6)
    hinge = B.empty(name, (x + hinge_side * sx / 2, y, 0.02), None, (0, rad(-hinge_side * open_deg), 0))
    T.box(name + '_fr1', (sx, 0.06, 0.04), (-hinge_side * sx / 2, sy / 2 - 0.03, 0), m).parent = hinge
    T.box(name + '_fr2', (sx, 0.06, 0.04), (-hinge_side * sx / 2, -sy / 2 + 0.03, 0), m).parent = hinge
    n = int(sx / 0.16)
    for i in range(n + 1):
        T.box(f'{name}_bar{i}', (0.04, sy, 0.04), (-hinge_side * (0.02 + i * (sx - 0.04) / n), 0, 0), m).parent = hinge
    return hinge

# ==================================================================================== PARTY PROPS
def trophy(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), s=1.0):
    """Gold cup: base, stem, bowl, two handles. Origin at the stem middle (where a hand grips it); up = +Z."""
    root = B.empty(name, loc, parent, rot); Mg = M('Gold', '#e0b23a', rough=0.25, metal=0.9)
    T.cyl(name + '_base', 0.13 * s, 0.15 * s, 0.07 * s, (0, 0, -0.16 * s), M('TrophyBase', '#3a2a1e', rough=0.5), seg=16).parent = root
    T.cyl(name + '_stem', 0.035 * s, 0.05 * s, 0.24 * s, (0, 0, -0.01 * s), Mg, seg=12).parent = root
    T.cyl(name + '_bowl', 0.2 * s, 0.07 * s, 0.26 * s, (0, 0, 0.24 * s), Mg, seg=20).parent = root
    for sx in (1, -1):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.08 * s, minor_radius=0.018 * s, major_segments=14, minor_segments=6,
                                         location=(sx * 0.2 * s, 0, 0.25 * s), rotation=(rad(90), 0, 0))
        h = bpy.context.active_object; h.name = f'{name}_h{sx}'; h.data.materials.append(Mg); h.parent = root
    return root

def balloon(name, loc, c, f0, f1, seed=1, string=1.4):
    """Balloon on a string tied at loc (string bottom), bobbing gently. Returns root."""
    r = random.Random(seed); root = B.empty(name, loc)
    Mb = M(f'Balloon{c}', c, rough=0.25)
    T.sphere(name + '_b', 0.28, (0, 0, string + 0.3), Mb, (1, 1, 1.2), seg=16, ring=10).parent = root
    T.cyl(name + '_k', 0.04, 0.0, 0.07, (0, 0, string - 0.03), Mb, seg=8, rot=(rad(180), 0, 0)).parent = root
    T.tube(name + '_s', [(0, 0, 0), (0.03, 0.02, string * 0.5), (0, 0, string - 0.05)], 0.006, M('String', '#f4f4f4'), root)
    ph = r.uniform(0, 6.28); f = f0
    while f <= f1 + 6:
        root.rotation_euler = (rad(5 * math.sin(ph + f * 0.35)), rad(5 * math.cos(ph + f * 0.27)), 0)
        root.keyframe_insert('rotation_euler', frame=f); f += 6
    return root

def confetti(n, x, y, z, f0, f1, seed=5, name='conf'):
    """Paper confetti raining over a box area (x=(a,b), y=(a,b), z=(top, bottom)) from f0 to f1, fluttering."""
    r = random.Random(seed); cols = ['#ff4d6d', '#ffd166', '#06d6a0', '#4cc9f0', '#f72585', '#ffffff', '#e0b23a', '#9b5de5']
    mats = [M(f'Conf{c}', c, rough=0.5) for c in cols]; out = []
    me = None
    for i in range(n):
        o = T.box(f'{name}{i}', (0.09, 0.06, 0.004), (0, 0, 0), mats[i % len(mats)]); o.visible_shadow = False
        px, py = r.uniform(*x), r.uniform(*y); delay = r.uniform(0, (f1 - f0) * 0.35); fall = (z[0] - z[1])
        fa = f0 + delay; fb = f1 + 4
        zs = z[0] + r.uniform(-1.0, 1.0)
        for ff in (f0, fa, fb):
            t = 0 if ff <= fa else 1
            zz = zs if t == 0 else max(z[1] + 0.01, zs - fall * r.uniform(0.85, 1.1) * (fb - fa) / max(1, (f1 - f0)))
            o.location = (px + (r.uniform(-0.6, 0.6) if t else 0), py + (r.uniform(-0.6, 0.6) if t else 0), zz)
            o.rotation_euler = (r.uniform(0, 12) * t + i, r.uniform(0, 12) * t + i * 0.7, r.uniform(0, 6))
            o.keyframe_insert('location', frame=ff); o.keyframe_insert('rotation_euler', frame=ff)
        linear(o); out.append(o)
    return out

def stage(name, center, size=(5.6, 2.8, 0.45)):
    x, y = center; Mp = M('StageRed', '#c8323c', rough=0.6); Mg = M('Gold', '#e0b23a', rough=0.25, metal=0.9)
    B.rbox(name, size, (x, y, size[2] / 2), M('StageWhite', '#f8f4ec', rough=0.45), None, 0.05)
    T.box(name + '_carpet', (size[0] - 0.3, size[1] - 0.3, 0.02), (x, y, size[2] + 0.01), Mp)
    T.box(name + '_trim', (size[0] + 0.04, 0.06, 0.08), (x, y - size[1] / 2 - 0.01, size[2] - 0.05), Mg)
    for i in range(3):     # steps at the front
        T.box(f'{name}_step{i}', (1.6, 0.35, size[2] * (i + 1) / 4), (x, y - size[1] / 2 - 0.175 - (2 - i) * 0.35, size[2] * (i + 1) / 8), M('StageWhite', '#f8f4ec'))
    # arch of balloons behind
    cols = ['#ff4d6d', '#ffd166', '#4cc9f0', '#f72585', '#ffffff', '#06d6a0']
    for i in range(15):
        a = math.pi * i / 14
        T.sphere(f'{name}_arch{i}', 0.32, (x + math.cos(a) * (size[0] / 2 + 0.1), y + size[1] / 2 - 0.2, size[2] + math.sin(a) * 3.2), M(f'Balloon{cols[i % 6]}', cols[i % 6], rough=0.25), (1, 0.9, 1.15), seg=14, ring=9)
    return Vector((x, y, size[2]))
