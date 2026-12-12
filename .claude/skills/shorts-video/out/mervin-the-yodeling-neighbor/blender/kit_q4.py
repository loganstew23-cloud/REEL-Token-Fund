"""Quarter-4 kit (shots 10-12) for 'Mervin, the yodeling neighbor' (low-poly).   import kit_q4 as K
Built only from lowpoly.py (LP) + world.py (W) pieces, never changes the cast's look.
Reusable bits: seg() pipe/stick between two points, half_pipe() cut-open pipe, Spray (keyed droplet jet along a moving
arc, freezes into an ice arc), flat_blob() growing puddle / ice sheet, drip_cycle() repeating tap drops with pressure puffs,
living_room() (couch, armchair, rug, fireplace with flicker light, curtains), punch_front() (window hole through a
house wall / the sweater shell so a camera can fly out), sit()/lie() helpers for LPChar."""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
import toolkit as T, lowpoly as LP

rad = math.radians

# ------------------------------------------------------------------------------------------- generic helpers
def seg(name, a, b, r, m, seg_n=6, parent=None, r2=None):
    """Low-poly cylinder from a to b (world or parent space)."""
    a, b = Vector(a), Vector(b); d = b - a
    o = LP.cyl(name, r, r if r2 is None else r2, d.length, (a + b) / 2, m, seg=seg_n, parent=parent)
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); return o

def hide(name_or_obj, recursive=True):
    o = bpy.data.objects[name_or_obj] if isinstance(name_or_obj, str) else name_or_obj
    o.hide_render = True; o.hide_viewport = True
    if recursive:
        for c in o.children: hide(c)

def set_interp(objs, kind='LINEAR'):
    for o in objs:
        for fc in LP.fcurves(o):
            for k in fc.keyframe_points: k.interpolation = kind
            fc.update()

def qbez(S, C, E, t):
    return S * (1 - t) ** 2 + C * 2 * t * (1 - t) + E * t * t

def water_mat():
    return LP.glow_mat('Water', '#9fd0ff', 1.2)

def ice_mat():
    return LP.mat('IceSheet', '#cfe6ff', floor=0.55, spec=0.6, rough=0.15)

def world_pos(o):
    return o.matrix_world.translation.copy()

# ------------------------------------------------------------------------------------------- SHOT 10: burst pipe
def frost_pipe(pts, n=26, seed=3):
    """Frost crust left over from shot 8: little white ice bits along the copper pipe."""
    rr = random.Random(seed); m = LP.mat('Frost', '#eef6ff', floor=0.6, spec=0.4, rough=0.3); out = []
    segs = list(zip(pts, pts[1:]))
    for i in range(n):
        a, b = segs[i % len(segs)]; p = a.lerp(b, rr.random())
        d = Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-1, 1))).normalized()
        out.append(LP.ball(f'Frost{i}', rr.uniform(0.012, 0.022), p + d * 0.04, m, ico=True))
    return out

def split_pipe(yk, u=0.22):
    """Replace the vertical pipe piece under the sink drain (pts[4] -> pts[5]) with two halves that burst apart.
    Returns dict(lo, hi pivots (rotate X/Y to bend), bulge (scale), petals (scale 0 -> 1 at the burst), src)."""
    pts = yk['pipe_pts']; a, b = pts[4], pts[5]; s = a.lerp(b, u)
    hide('YK_pipe4')
    Cu = LP.mat('Copper', '#c8763a', metal=0.55, rough=0.35)
    lo = LP.empty('PipeLo', a); hi = LP.empty('PipeHi', b)
    seg('PipeLoM', Vector((0, 0, 0)), s - a - (b - a).normalized() * 0.01, 0.04, Cu, parent=lo)
    seg('PipeHiM', Vector((0, 0, 0)), s - b + (b - a).normalized() * 0.01, 0.04, Cu, parent=hi)
    pet = []
    for piv, base, sgn in ((lo, s - a, -1), (hi, s - b, 1)):     # jagged peeled copper petals at each torn end
        for k in range(5):
            ang = k / 5 * 2 * math.pi
            r_ = Vector((math.cos(ang), math.sin(ang), 0))
            tip = base + r_ * 0.075 + Vector((0, 0, -sgn * 0.05))
            p = LP.poly(f'PipePetal{sgn}{k}', [base + r_ * 0.04 + Vector((0, 0, 0.012 * sgn)),
                                               base + Vector((math.cos(ang + 0.6), math.sin(ang + 0.6), 0)) * 0.04, tip], [(0, 1, 2)], Cu, piv, solid=0.01)
            pet.append(p)
    bulge = LP.ball('PipeBulge', 0.05, s, Cu, seg=6, ring=4)
    return dict(lo=lo, hi=hi, bulge=bulge, petals=pet, src=s.copy())

class Spray:
    """Jet of water: n low-poly droplets running along a quadratic arc from src to a target that can move every frame.
    key(f, target, arch, on) keys every droplet for frame f (call for each frame in order); freeze(f) builds an ice arc
    along the last path and hides the droplets."""
    def __init__(self, name, src, n=40, cycle=5.0, size=(0.035, 0.06), seed=8):
        rr = random.Random(seed); self.name, self.src, self.n, self.cycle = name, Vector(src), n, cycle
        self.d = []; m = water_mat()
        for i in range(n):
            s = rr.uniform(*size)
            o = LP.ball(f'{name}{i}', 1.0, self.src, m, ico=True); o.scale = (s, s, s)
            self.d.append((o, s, i / n, Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-1, 1))) * 0.05))
        self.last = None

    def path(self, tgt, arch):
        S, E = self.src, Vector(tgt); C = (S + E) / 2 + Vector((0, 0, arch * (E - S).length)); return S, C, E

    def key(self, f, tgt, arch=0.2, on=1.0):
        S, C, E = self.path(tgt, arch); self.last = (S, C, E)
        for o, s, ph, jit in self.d:
            t = ((f / self.cycle) + ph) % 1.0
            o.location = qbez(S, C, E, t) + jit * t * 2.0
            k = s * on * (0.6 + 0.8 * t)
            o.scale = (k, k, k * 1.3)
            o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)

    def freeze(self, f, n_seg=9, r=0.06):
        """Ice arc along the current path: grows in over 2 frames at f; droplets vanish."""
        S, C, E = self.last; m = ice_mat(); root = LP.empty(f'{self.name}_ice', S)
        pts = [qbez(S, C, E, i / n_seg) for i in range(n_seg + 1)]
        for i in range(n_seg):
            seg(f'{self.name}_ice{i}', pts[i] - S, pts[i + 1] - S, r * (1.15 - 0.4 * i / n_seg), m, 6, root, r2=r * (1.15 - 0.4 * (i + 1) / n_seg))
            LP.ball(f'{self.name}_iceJ{i}', r * (1.2 - 0.4 * (i + 1) / n_seg), pts[i + 1] - S, m, root, ico=True)
        LP.ball(f'{self.name}_iceFoot', r * 2.2, E - S, m, root, (1.4, 1.4, 0.45), ico=True)
        root.scale = (0.001,) * 3; root.keyframe_insert('scale', frame=f - 1)
        root.scale = (1, 1, 1); root.keyframe_insert('scale', frame=f + 1)
        for o, s, ph, jit in self.d:
            o.keyframe_insert('scale', frame=f)
            o.scale = (0.0001,) * 3; o.keyframe_insert('scale', frame=f + 1)
        return root

    def objects(self): return [o for o, *_ in self.d]

def flat_blob(name, centre, r, m, z=0.004, n=11, seed=1, thick=0.012):
    """Irregular flat low-poly disc lying on the floor (puddle / ice sheet). Scale it in XY to grow it."""
    rr = random.Random(seed); pts = [(0, 0, 0)]
    for i in range(n):
        a = i / n * 2 * math.pi; rad_ = r * rr.uniform(0.7, 1.15); pts.append((math.cos(a) * rad_, math.sin(a) * rad_, 0))
    faces = [(0, i + 1, (i + 1) % n + 1) for i in range(n)]
    o = LP.poly(name, pts, faces, m, None, Vector(centre) + Vector((0, 0, z)), solid=thick)
    return o

# ------------------------------------------------------------------------------------------- SHOT 11: drips + cutaway
def half_pipe(name, a, b, r, m_out, m_in, seg_n=8):
    """Cut-open pipe from a to b: only the back half (away from -Y) of a tube, with a darker inside, so water shows."""
    a, b = Vector(a), Vector(b); d = b - a; L = d.length
    root = LP.empty(name, (a + b) / 2); root.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    for nm, rr, m in ((f'{name}_o', r, m_out), (f'{name}_i', r * 0.86, m_in)):
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=seg_n * 2, radius1=rr, radius2=rr, depth=L)
        # keep the half whose local direction points to world +Y
        Rw = root.rotation_euler.to_matrix()
        kill = [v for v in bm.verts if (Rw @ Vector((v.co.x, v.co.y, 0))).y < -1e-4]
        bmesh.ops.delete(bm, geom=kill, context='VERTS')
        o = LP._obj(nm, bm, m, root)
        s = o.modifiers.new('t', 'SOLIDIFY'); s.thickness = 0.008
    return root

def drip_cycle(drop, f0, f1, period, offset, fall=0.17, puff=None):
    """Repeating tap drop: swell at the spout, let go, fall `fall` metres, splash; a pressure puff at each let-go.
    drop: the W drip object (rest location = at the spout)."""
    p0 = drop.location.copy(); s0 = Vector(drop.scale)
    f = f0 - period + offset
    while f <= f1 + period:
        a = f; b = f + period * 0.55; c = b + 2; d = c + 1
        for fr, loc, sc in ((a, p0, 0.1), (b, p0 + Vector((0, 0, -0.01)), 1.0), (c, p0 + Vector((0, 0, -fall)), 1.0), (d, p0 + Vector((0, 0, -fall)), 0.05)):
            if f0 - 4 <= fr <= f1 + 4:
                drop.location = loc; drop.scale = s0 * sc
                drop.keyframe_insert('location', frame=fr); drop.keyframe_insert('scale', frame=fr)
        if puff is not None and f0 - 4 <= b <= f1 + 4:
            po, pl = puff
            for fr, sc, dz in ((b - 0.5, 0.01, 0.0), (b + 1, 1.0, 0.04), (b + 3, 0.25, 0.1), (b + 4, 0.01, 0.12)):
                po.location = pl + Vector((0, 0, dz)); po.scale = (sc,) * 3
                po.keyframe_insert('location', frame=fr); po.keyframe_insert('scale', frame=fr)
        f += period

# ------------------------------------------------------------------------------------------- SHOT 12: living room
def punch_front(obj, x0, x1, z0, z1, eps=0.05):
    """Cut a rectangular hole (world x0..x1, z0..z1) into the -Y facing wall face of a box mesh (house walls / sweater
    shell). The face is rebuilt as a ring of 4 quads around the hole; texture stays (object-space projection)."""
    mw = obj.matrix_world; mi = mw.inverted()
    me = obj.data; bm = bmesh.new(); bm.from_mesh(me)
    R = mw.to_3x3()
    front = None
    for f in bm.faces:
        n = (R @ f.normal).normalized()
        if n.y < -0.9: front = f; break
    if front is None: raise RuntimeError('no front face on ' + obj.name)
    vw = [mw @ v.co for v in front.verts]; y = sum(v.y for v in vw) / len(vw)
    bl = min(vw, key=lambda v: (v.z, v.x)); br = max([v for v in vw if abs(v.z - bl.z) < 1e-3], key=lambda v: v.x)
    top = [v for v in vw if v.z > bl.z + 1e-3]; tl = min(top, key=lambda v: v.x); tr = max(top, key=lambda v: v.x)
    bm.faces.remove(front)
    L = lambda p: bm.verts.new(mi @ p)
    O = [L(bl), L(br), L(tr), L(tl)]
    H = [L(Vector((x0, y, z0))), L(Vector((x1, y, z0))), L(Vector((x1, y, z1))), L(Vector((x0, y, z1)))]
    # remap the old corner verts onto the new ones would need merging; simplest: weld by distance afterwards
    for i in range(4):
        j = (i + 1) % 4; bm.faces.new([O[i], O[j], H[j], H[i]])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free(); me.update()

def couch(name, loc, rot_z=0.0, length=2.2, rgb='#b8563a'):
    """Chunky low-poly couch facing local -Y: base, 3 seat cushions, back, two armrests. Returns dict(root, seat_z, arm_z, armL, armR)."""
    root = LP.empty(name, loc, None, (0, 0, rad(rot_z)))
    F = LP.mat(f'{name}_fab', rgb, LP.pix_noise(f'{name}n', 8, 0.82, 1.0), 4.0); D = LP.mat(f'{name}_dark', '#6e3424')
    LP.box(f'{name}_base', (length, 0.9, 0.3), (0, 0, 0.25), F, root)
    for k in range(4):
        LP.box(f'{name}_leg{k}', (0.08, 0.08, 0.1), ((k % 2 - 0.5) * (length - 0.2), (k // 2 - 0.5) * 0.7, 0.05), D, root)
    cw = (length - 0.5) / 3
    for k in range(3):
        LP.box(f'{name}_cush{k}', (cw - 0.03, 0.72, 0.16), ((k - 1) * cw, -0.06, 0.48), F, root)
    LP.box(f'{name}_back', (length, 0.24, 0.62), (0, 0.34, 0.66), F, root, rot=(rad(-8), 0, 0))
    arms = []
    for sx in (-1, 1):
        a = LP.box(f'{name}_arm{sx}', (0.26, 0.9, 0.34), (sx * (length / 2 - 0.13), 0, 0.57), F, root)
        LP.cyl(f'{name}_armroll{sx}', 0.15, 0.15, 0.9, (sx * (length / 2 - 0.13), 0, 0.72), F, seg=7, parent=root, rot=(rad(90), 0, 0)).scale = (1.0, 0.8, 1)
        arms.append(a)
    return dict(root=root, seat_z=0.56, arm_z=0.86, armL=arms[0], armR=arms[1], length=length)

def armchair(name, loc, rot_z=0.0, rgb='#3f7a5a'):
    root = LP.empty(name, loc, None, (0, 0, rad(rot_z)))
    F = LP.mat(f'{name}_fab', rgb, LP.pix_noise(f'{name}n', 8, 0.82, 1.0), 4.0); D = LP.mat(f'{name}_dark', '#2a3a2a')
    LP.box(f'{name}_base', (0.95, 0.85, 0.3), (0, 0, 0.25), F, root)
    LP.box(f'{name}_cush', (0.62, 0.7, 0.14), (0, -0.05, 0.47), F, root)
    LP.box(f'{name}_back', (0.95, 0.22, 0.95), (0, 0.33, 0.78), F, root, rot=(rad(-10), 0, 0))
    for sx in (-1, 1):
        LP.box(f'{name}_arm{sx}', (0.17, 0.85, 0.32), (sx * 0.39, 0, 0.56), F, root)
    for k in range(4):
        LP.box(f'{name}_leg{k}', (0.07, 0.07, 0.1), ((k % 2 - 0.5) * 0.8, (k // 2 - 0.5) * 0.7, 0.05), D, root)
    return dict(root=root, seat_z=0.54)

def fireplace(name, loc, rot_z=0.0):
    """Brick fireplace against a wall (faces local -Y) with low-poly flames (keyed flicker via flicker()) and a warm light."""
    root = LP.empty(name, loc, None, (0, 0, rad(rot_z)))
    B = LP.mat('Brick', '#9a4a3a', LP.pix_bricks('brk', 16), 2.0)
    LP.box(f'{name}_l', (0.3, 0.5, 1.1), (-0.65, 0, 0.55), B, root); LP.box(f'{name}_r', (0.3, 0.5, 1.1), (0.65, 0, 0.55), B, root)
    LP.box(f'{name}_t', (1.6, 0.5, 0.3), (0, 0, 1.25), B, root)
    LP.box(f'{name}_mantel', (1.85, 0.6, 0.1), (0, -0.04, 1.45), LP.mat('Mantel', '#5a3a22', LP.pix_planks('mnt', 16, 2), 1.5), root)
    LP.box(f'{name}_in', (1.0, 0.05, 1.0), (0, 0.22, 0.5), LP.mat('Soot', '#1c1614', floor=0.05), root)
    LP.box(f'{name}_hearth', (1.9, 0.5, 0.08), (0, -0.45, 0.04), B, root)
    LP.box(f'{name}_chim', (1.2, 0.4, 1.6), (0, 0.05, 2.25), B, root)
    for k in range(3):
        LP.cyl(f'{name}_log{k}', 0.07, 0.07, 0.75, (0, -0.02 + k * 0.05, 0.1 + (k == 2) * 0.1), LP.mat('Bark', '#4a3226'), seg=6, parent=root,
               rot=(0, rad(90), rad(-12 + k * 12)))
    flames = []
    for k, (x, h, c) in enumerate([(-0.18, 0.42, '#ff8a1c'), (0.05, 0.55, '#ffb020'), (0.22, 0.38, '#ff6a10'), (0.0, 0.28, '#ffe070')]):
        fl = LP.cyl(f'{name}_fl{k}', 0.13 if k < 3 else 0.08, 0.0, h, (x, -0.05 - (k == 3) * 0.08, 0.2 + h / 2), LP.glow_mat(f'Flame{c}', c, 4.0), seg=5, parent=root)
        flames.append(fl)
    light = LP.point(f'{name}_L', Vector(loc) + Euler((0, 0, rad(rot_z))).to_matrix() @ Vector((0, -0.7, 0.6)), 140, (1.0, 0.55, 0.22), 0.3)
    # the mantel: a little duck and a candle
    LP.duck(f'{name}_duck', 0.16, root, (-0.6, -0.05, 1.5), 15)
    return dict(root=root, flames=flames, light=light)

def flicker(fp, frames, seed=4, base=140):
    rr = random.Random(seed)
    for f in range(1, frames + 1, 2):
        fp['light'].data.energy = base * rr.uniform(0.7, 1.25); fp['light'].data.keyframe_insert('energy', frame=f)
        for k, fl in enumerate(fp['flames']):
            fl.scale = (rr.uniform(0.85, 1.15), rr.uniform(0.85, 1.15), rr.uniform(0.75, 1.3)); fl.keyframe_insert('scale', frame=f)

def rug(name, loc, size=(2.4, 1.6), rot_z=0.0):
    img = LP.pix_stripes('rugst', '#b8402a', '#e8c070', 8, 0, 2)
    return LP.box(name, (size[0], size[1], 0.02), Vector(loc) + Vector((0, 0, 0.01)), LP.mat('Rug', '#ffffff', img, 2.0), rot=(0, 0, rad(rot_z)))

def lie_matrix(head_dir_deg, roll_deg=0.0, pitch_deg=0.0):
    """Root rotation for an LPChar lying face-up: head towards azimuth head_dir_deg (0 = +X, 90 = +Y);
    roll turns the body (face) towards its left, pitch lifts the head end (reclined)."""
    Rx = Matrix.Rotation(rad(-90 + pitch_deg), 3, 'X')            # lie back, head end up by pitch
    Ry = Matrix.Rotation(rad(roll_deg), 3, 'Y')
    Rz = Matrix.Rotation(rad(head_dir_deg - 90), 3, 'Z')          # after Rx the head points +Y (azimuth 90)
    return (Rz @ Ry @ Rx).to_euler('XYZ')
