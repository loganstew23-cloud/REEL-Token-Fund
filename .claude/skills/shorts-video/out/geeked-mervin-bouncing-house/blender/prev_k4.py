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
    return LP.mat('IceSheet', '#8ec3ec', LP.pix_noise('icen', 8, 0.85, 1.0), 1.5, floor=0.45, spec=0.8, rough=0.08)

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
    p0 = drop.location.copy(); s0 = Vector(drop.scale) * 1.7          # bigger than W's drop: must read on a phone
    f = f0 - period + offset
    while f <= f1 + period:
        a = f; b = f + period * 0.55; c = b + 2; d = c + 1
        for fr, loc, sc in ((a, p0, 0.1), (b, p0 + Vector((0, 0, -0.01)), 1.0), (c, p0 + Vector((0, 0, -fall)), 1.0), (d, p0 + Vector((0, 0, -fall)), 0.05)):
            if f0 - 4 <= fr <= f1 + 4:
                drop.location = loc; drop.scale = s0 * sc
                drop.keyframe_insert('location', frame=fr); drop.keyframe_insert('scale', frame=fr)
        if puff is not None and f0 - 4 <= b <= f1 + 4:
            po, pl = puff
            for fr, sc, dz in ((b - 0.5, 0.01, 0.0), (b + 1, 1.0, 0.05), (b + 2.5, 1.2, 0.12), (b + 4, 0.01, 0.18)):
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

def report(cam, pts, frames):
    """Debug: print where named world points land in the camera frame (x, y in 0..1; inside = both in 0..1)."""
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    for f in frames:
        sc.frame_set(f)
        row = []
        for nm, p in pts.items():
            p = p() if callable(p) else p
            v = world_to_camera_view(sc, cam, Vector(p))
            ok = 0 <= v.x <= 1 and 0 <= v.y <= 1 and v.z > 0
            row.append(f'{nm}=({v.x:.2f},{v.y:.2f}){"" if ok else "!OUT"}')
        print(f'[f{f}]', ' '.join(row))

def fridge(name, loc, h=1.55, rot_z=0.0):
    """Short retro fridge (faces local -Y) with two doors, chrome handles and a duck magnet."""
    root = LP.empty(name, loc, None, (0, 0, rad(rot_z)))
    Wh = LP.mat('FridgeWhite', '#e6e8e2', LP.pix_noise('frn', 8, 0.9, 1.0), 2.0); Ch = LP.mat('Chrome', '#c9ced6', metal=0.6, rough=0.3)
    LP.box(f'{name}_body', (0.78, 0.7, h), (0, 0, h / 2), Wh, root)
    LP.box(f'{name}_gap', (0.76, 0.02, 0.02), (0, -0.355, h * 0.68), LP.mat('FridgeGap', '#7a7f86'), root)
    for z, L in ((h * 0.84, 0.25), (h * 0.45, 0.4)):
        LP.box(f'{name}_hdl{z:.2f}', (0.04, 0.05, L), (-0.3, -0.38, z), Ch, root)
    LP.duck(f'{name}_mag', 0.12, root, (0.15, -0.36, h * 0.55), 0).scale = (1, 0.25, 1)
    return root

def kitchen_rug(name, loc, size=(1.6, 0.9)):
    img = LP.pix_stripes('krug', '#3f6fa8', '#d8d0b8', 8, 1, 2)
    return LP.box(name, (size[0], size[1], 0.015), Vector(loc) + Vector((0, 0, 0.0075)), LP.mat('KRug', '#ffffff', img, 2.5))

def cutaway_counter(o, x0=198.15, x1=201.75):
    """Replace Mervin's solid counter (MK_counter) with a carcass whose front is cut open between x0..x1 (world),
    dark inside, pale cut edges: an x-ray look at the pipe under the sink."""
    hide('MK_counter')
    CB = LP.mat('Cabinet', '#3f7a5a', LP.pix_planks('cab', 16, 2), 1.5)
    IN = LP.mat('CabInside', '#2a2236', LP.pix_noise('cin', 8, 0.8, 1.0), 2.0, floor=0.25)
    CUT = LP.mat('CutEdge', '#f2dca0', floor=0.5)
    X0, X1 = o.x - 3.1, o.x + 3.1
    LP.box('MKc_back', (6.2, 0.04, 0.9), (o.x, 2.43, 0.45), CB)
    LP.box('MKc_in', (x1 - x0, 0.02, 0.88), ((x0 + x1) / 2, 2.40, 0.45), IN)
    LP.box('MKc_floor', (x1 - x0, 0.74, 0.06), ((x0 + x1) / 2, 2.05, 0.05), IN)
    for x in (X0 + 0.02, X1 - 0.02):
        LP.box(f'MKc_end{x:.0f}', (0.04, 0.8, 0.9), (x, 2.05, 0.45), CB)
    LP.box('MKc_frontL', (x0 - X0, 0.04, 0.9), ((X0 + x0) / 2, 1.67, 0.45), CB)
    LP.box('MKc_frontR', (X1 - x1, 0.04, 0.9), ((X1 + x1) / 2, 1.67, 0.45), CB)
    LP.box('MKc_fillL', (x0 - X0 - 0.04, 0.74, 0.86), ((X0 + x0) / 2, 2.05, 0.45), CB)
    LP.box('MKc_fillR', (X1 - x1 - 0.04, 0.74, 0.86), ((X1 + x1) / 2, 2.05, 0.45), CB)
    for x in (x0, x1):        # pale cross-section faces where the cabinet is "cut"
        LP.box(f'MKc_cut{x:.0f}', (0.03, 0.8, 0.9), (x, 2.05, 0.45), CUT)
    LP.box('MKc_cutTop', (x1 - x0, 0.03, 0.05), ((x0 + x1) / 2, 1.66, 0.875), CUT)
    LP.box('MKc_cutBot', (x1 - x0, 0.03, 0.08), ((x0 + x1) / 2, 1.66, 0.04), CUT)
    # drawer knobs on the closed parts
    for x in (X0 + 0.65, X1 - 0.7):
        LP.box(f'MKc_knob{x:.0f}', (0.12, 0.04, 0.04), (x, 1.64, 0.75), LP.mat('Brass', '#d9a63a', metal=0.6, rough=0.4))

class Flow:
    """Blue water segments sliding along straight lanes inside the cut-open pipe (stepped per key frame, looping)."""
    def __init__(self, name, lanes, spacing=0.16, size=0.045, speed=0.035):
        self.items = []; m = LP.glow_mat('FlowWater', '#5fb0ff', 1.6); k = 0
        for a, b in lanes:
            a, b = Vector(a), Vector(b); L = (b - a).length; n = max(1, int(L / spacing))
            for i in range(n):
                o = LP.box(f'{name}{k}', (size, size, size * 2.2), a, m)
                o.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler(); self.items.append((o, a, b, L, i / n)); k += 1
                LP.STEP.add(o.name)
        self.speed = speed

    def key(self, frames):
        for f in range(1, frames + 1):
            for o, a, b, L, ph in self.items:
                u = (ph + f * self.speed / L) % 1.0
                o.location = a.lerp(b, u); o.keyframe_insert('location', frame=f)

def goose_asleep(g, loc, rot_z, frames, breath=12):
    """Goose sitting on a surface asleep: legs folded, head turned back and tucked on its back, eyes shut lines, slow breathing.
    loc = point on the surface under the goose."""
    root_z = loc.z - 0.17
    g.place(Vector((loc.x, loc.y, root_z)), rot_z)
    g.pose(neck=-78, head=0, wings=4, lean=-4)
    want = Matrix.Rotation(rad(180), 3, 'Z') @ Matrix.Rotation(rad(8), 3, 'X')   # head: beak pointing back, nose dipped onto the back
    g.head.rotation_euler = (g.neck.rotation_euler.to_matrix().inverted() @ want).to_euler('XYZ')
    for side in 'LR': g.leg[side].rotation_euler = (rad(-125), 0, 0)      # folded under the chest
    for sx in (1, -1):
        e = bpy.data.objects[f'{g.name}_eye{sx}']; e.scale = (0.25, 1.4, 1.0)
    f = 1; up = True
    while f <= frames + breath:
        g.body.rotation_euler = (rad(-4 if up else -1), 0, 0)
        g.root.location.z = root_z + (0.012 if up else 0.0)
        g.wing['L'].rotation_euler = (0, rad(-6 if up else -2), 0); g.wing['R'].rotation_euler = (0, rad(6 if up else 2), 0)
        g.key(f); f += breath // 2; up = not up

def mervin_living_room(win=(3.2, 4.2, 1.1, 2.3), floor_z=0.3):
    """Mervin's cozy living room built INSIDE his house (so a camera can pull straight out of the front window):
    room box, front wall with the window opening, window reveal through the house wall + sweater (rib rim),
    curtains, couch, armchair, rug, fireplace with flicker light, floor lamp, duck picture.
    Call after W.street(sweater=True). Returns dict of handles."""
    M = W.MERVIN_HOUSE; x0, x1, z0, z1 = win
    bpy.context.view_layer.update()
    punch_front(bpy.data.objects['MervinHouse_walls'], x0, x1, z0, z1)
    punch_front(bpy.data.objects['SweaterShell_walls'], x0, x1, z0, z1)
    for nm in ('MervinWin0_g', 'MervinWin0_x1', 'MervinWin0_x2'):      # open window: no glass, no cross bars
        hide(nm)
    Wall = LP.mat('LRWall', '#e0a458', LP.pix_stripes('lrw', '#e6ac60', '#c98a44', 8, 0, 2), 2.0)
    Flr = LP.mat('LRFloor', '#8a5a34', LP.pix_planks('lrf', 16, 4), 1.2)
    cx, cy, w, d, h = M['x'], 0.0, 5.4, 5.6, 2.9
    W.room('LR', w, d, h, Wall, Flr, (cx, cy, floor_z))
    fy = cy - d / 2 + 0.05
    # front wall with the opening
    for nm, a, b, za, zb in (('L', cx - w / 2, x0, floor_z, floor_z + h), ('R', x1, cx + w / 2, floor_z, floor_z + h),
                             ('B', x0, x1, floor_z, z0), ('T', x0, x1, z1, floor_z + h)):
        LP.box(f'LR_front{nm}', (b - a, 0.12, zb - za), ((a + b) / 2, fy, (za + zb) / 2), Wall)
    # window reveal (yellow, like the outside frames) from the sweater surface to the room wall + knit rib rim outside
    Fr = LP.mat('Frame_#f2e14a', '#f2e14a'); Rib = LP.mat('KnitRib', '#9e1520', LP.pix_stripes('rib', '#b81c26', '#8a121b', 8, 0, 1), 3)
    ya, yb = -M['d'] / 2 - 0.2, fy + 0.06; ym = (ya + yb) / 2; dl = yb - ya
    for nm, sz, loc in (('sill', (x1 - x0 + 0.16, dl, 0.08), ((x0 + x1) / 2, ym, z0 - 0.04)), ('head', (x1 - x0 + 0.16, dl, 0.08), ((x0 + x1) / 2, ym, z1 + 0.04)),
                        ('jl', (0.08, dl, z1 - z0), (x0 - 0.04, ym, (z0 + z1) / 2)), ('jr', (0.08, dl, z1 - z0), (x1 + 0.04, ym, (z0 + z1) / 2))):
        LP.box(f'LR_rev{nm}', sz, loc, Fr)
    yo = -M['d'] / 2 - 0.17
    for nm, sz, loc in (('b', (x1 - x0 + 0.6, 0.1, 0.22), ((x0 + x1) / 2, yo, z0 - 0.15)), ('t', (x1 - x0 + 0.6, 0.1, 0.22), ((x0 + x1) / 2, yo, z1 + 0.15)),
                        ('l', (0.22, 0.1, z1 - z0 + 0.08), (x0 - 0.19, yo, (z0 + z1) / 2)), ('r', (0.22, 0.1, z1 - z0 + 0.08), (x1 + 0.19, yo, (z0 + z1) / 2))):
        LP.box(f'LR_rib{nm}', sz, loc, Rib)
    # curtains inside, tied back
    Cur = LP.mat('Curtain', '#3f8a4a', LP.pix_stripes('cur', '#3f8a4a', '#2f6a38', 8, 0, 1), 4)
    for sx, x in ((-1, x0 - 0.22), (1, x1 + 0.22)):
        LP.cyl(f'LR_curtain{sx}', 0.17, 0.12, z1 - z0 + 0.5, (x, fy + 0.15, (z0 + z1) / 2 + 0.1), Cur, seg=6).scale = (1, 0.6, 1)
    LP.box('LR_rod', (x1 - x0 + 1.0, 0.04, 0.04), ((x0 + x1) / 2, fy + 0.12, z1 + 0.3), LP.mat('Rod', '#5a3a22'))
    # furniture
    out = {}
    out['couch'] = couch('Couch', (4.6, 1.85, floor_z), 0, 2.3)
    out['chair'] = armchair('Armchair', (6.05, 0.4, floor_z), -45)
    out['fire'] = fireplace('Fireplace', (6.95, cy + d / 2 - 0.3, floor_z), 0)
    rug('LR_rug', (5.2, 0.5, floor_z), (2.8, 1.8), 4)
    # floor lamp by the armchair
    LP.cyl('LR_lampPole', 0.03, 0.03, 1.5, (7.6, 1.75, floor_z + 0.75), LP.mat('LampPost', '#2a2d36', metal=0.3, rough=0.6), seg=6)
    LP.cyl('LR_lampBase', 0.18, 0.2, 0.05, (7.6, 1.75, floor_z + 0.025), LP.mat('LampPost', '#2a2d36', metal=0.3, rough=0.6), seg=6)
    LP.cyl('LR_lampShade', 0.17, 0.3, 0.3, (7.6, 1.75, floor_z + 1.55), LP.mat('LRShade', '#f2c86a', floor=0.9), seg=6)
    LP.point('LR_lampL', (7.5, 1.55, floor_z + 1.35), 60, (1.0, 0.75, 0.45), 0.3)
    # duck picture over the couch
    fr = LP.box('LR_pic', (0.9, 0.06, 0.7), (4.6, cy + d / 2 - 0.1, floor_z + 1.85), LP.mat('PicFrame', '#5a3a22'))
    LP.box('LR_picbg', (0.76, 0.02, 0.56), (0, -0.035, 0), LP.mat('PicBg', '#8ec5e8'), fr)
    LP.duck('LR_picduck', 0.34, fr, (0, -0.05, -0.2), 0).scale = (1, 0.15, 1)
    # warm room light (ceiling) + soft fill from the window side
    LP.point('LR_ceilL', (5.2, 0.6, floor_z + 2.1), 45, (1.0, 0.78, 0.5), 1.0)
    LP.area('LR_fill', (3.7, -2.2, floor_z + 2.0), (4.3, 1.8, floor_z + 0.8), 60, (1.0, 0.85, 0.7), 2.0)
    out['floor_z'] = floor_z; out['win_centre'] = Vector(((x0 + x1) / 2, -M['d'] / 2, (z0 + z1) / 2))
    return out

def needles(c, name='Needle'):
    """Two long knitting needles in Mervin's mitts + a little red knitted piece hanging from the left one."""
    Nm = LP.mat('NeedleSteel', '#c9ced6', metal=0.6, rough=0.3)
    out = []
    for side, sx in (('L', 1), ('R', -1)):
        hd = c.arm[side][2]
        n = LP.cyl(f'{name}{side}', 0.012, 0.006, 0.5, (0, -0.08, -0.08), Nm, seg=5, parent=hd, rot=(rad(-80), rad(sx * 35), 0))
        LP.ball(f'{name}{side}_knob', 0.022, (0, 0, -0.25), LP.mat('NeedleKnob', '#e0402a'), n, seg=5, ring=3)
        out.append(n)
    knit = LP.box(f'{name}_knit', (0.24, 0.03, 0.2), (0, -0.2, -0.14), LP.mat('Knit', '#ffffff', LP.pix_knit(), 1.6), c.arm['L'][2], rot=(rad(-10), 0, rad(-20)))
    return out, knit
