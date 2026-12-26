"""q2 helpers (shots 04-06): bending rubber neck, loose grin, living doorbell, turf with an eye, table dressing."""
import math, random
import bpy
import world as W, toolkit as T, lowpoly as LP
from world import *
from mathutils import Vector, Matrix, Euler, Quaternion

def k_(o, f, *paths):
    for p in paths: o.keyframe_insert(p, frame=f)

def eul(x=0, y=0, z=0): return Euler((rad(x), rad(y), rad(z)), 'XYZ').to_matrix()

def bez(a, b, c, d, t):
    s = 1 - t; return a * s ** 3 + b * 3 * s * s * t + c * 3 * s * t * t + d * t ** 3

class Neck:
    """Rubber neck that really BENDS (Guy.stretch only grows it straight). nk.to(f, head point, head rotation (3x3 world), k0, k1): after g.pose + g.sit/place, BEFORE g.key(f)."""
    def __init__(self, g, n=12, r0=.066, r1=.056):
        self.g, self.n = g, n; bpy.data.objects[g.name + '_neckm'].hide_render = True; self.seg = []; self.e = [None] * n
        for i in range(n):
            q = i / (n - 1); r = r0 + (r1 - r0) * q + .006 * (i % 2)
            self.seg.append(LP.loft(f'{g.name}_nk{i}', [(-.12, r * .93, r * .93), (0.1, r, r), (.9, r, r), (1.12, r * .93, r * .93)], g.m['skin'], seg=8))
    def to(self, f, p, rot, k0=.25, k1=.25, base_dir=None):
        g = self.g; bpy.context.view_layer.update(); N = g.neck.matrix_world; R = N.to_3x3().normalized()
        g.head.location = N.inverted() @ V(p); g.head.rotation_euler = (R.inverted() @ rot).to_euler('XYZ', g.head.rotation_euler)
        a = N.translation - R @ V((0, 0, .03)); d = V(p) + rot @ V((0, 0, .05)); b = a + (V(base_dir).normalized() if base_dir else R @ V((0, 0, 1))) * k0; c = d - rot @ V((0, 0, 1)) * k1
        P = [bez(a, b, c, d, i / self.n) for i in range(self.n + 1)]; up = R @ V((0, -1, 0))
        for i, s in enumerate(self.seg):
            z = P[i + 1] - P[i]; L = z.length; z.normalize(); y = (up - z * up.dot(z)).normalized(); up = y; M = Matrix((y.cross(z), y, z)).transposed()
            s.location = P[i]; e = M.to_euler('XYZ', self.e[i]) if self.e[i] else M.to_euler('XYZ'); s.rotation_euler = e; self.e[i] = e.copy(); s.scale = (1, 1, L); k_(s, f, 'location', 'rotation_euler', 'scale')

class Grin:
    """Dave's too-wide teeth as a loose thing. stick(f, v, roll, dy) = on the face, slid down to face angle v; free(f, loc, rot) = anywhere in the world."""
    def __init__(self, d):
        self.d = d; self.c = d.surf(0, d.mouth_v)[0].copy(); self.p = empty('GrinP'); self.p.scale = d.head.scale; self.e = None
        for o in d.mouths.pop('teeth'): o.parent = self.p; o.location = -self.c; o.hide_render = o.hide_viewport = False; LP.STEP.discard(o.name)
        back = LP.ball('GrinGum', .1, (0, .06, -.01), mat('Gum', '#a8323c', rough=.35, spec=.5), self.p, (1.5, .55, .42), 10, 6)
        back.scale = (1, 1, 1); self.gum = back
    def _set(self, f, loc, M):
        e = M.to_euler('XYZ', self.e) if self.e else M.to_euler('XYZ'); self.e = e.copy(); self.p.location = loc; self.p.rotation_euler = e; k_(self.p, f, 'location', 'rotation_euler')
    def stick(self, f, down=0.0, roll=0.0, out=0.0, x=0.0):
        """down = metres in head space below its place; past the chin it hangs."""
        bpy.context.view_layer.update(); H = self.d.head.matrix_world; q = self.c + V((x, -.008 - out, -down)); self._set(f, H @ q, H.to_3x3().normalized() @ eul(0, roll, 0))
    def free(self, f, loc, rot): self._set(f, V(loc), eul(*rot))

def table_dressing():
    z, _ = pizza(open_=172); z.location = (-.2, -.06, .43); z.rotation_euler = (0, 0, rad(186))
    cyl('Can', .045, .045, .15, (.42, -.05, .505), mat('CanR', '#19b8c9', rough=.3, metal=.3), 10); cyl('CanT', .038, .038, .005, (.42, -.05, .582), mat('CanS', '#d5d8e0', rough=.3), 10)

def eyeball(name, r, parent=None, loc=(0, 0, 0), iris='#d8301f', white='#fbf3dc', lid=None):
    """Eye that looks along -Y. dict(root, eye (rotate), lid (rotate x: -60 open .. 60 shut) or None)."""
    root = empty(name, loc, parent); e = empty(name + '_e', (0, 0, 0), root); ball(name + '_w', r, (0, 0, 0), mat('EyeW' + white, white, floor=.3, rough=.35, spec=.5), root, seg=14, ring=10)
    ball(name + '_i', r * .55, (0, -r * .72, 0), mat(name + '_iM', iris, floor=.3, rough=.3, spec=.5), e, (1, .52, 1), seg=12, ring=8); ball(name + '_p', r * .28, (0, -r * .97, 0), mat('Ink', '#2a1210', floor=.05), e, (1, .4, 1.2), seg=10, ring=6)
    ball(name + '_g', r * .11, (r * .2, -r * 1.05, r * .22), glow('Glint', '#ffffff', 1.6), e, seg=6, ring=4); l = None
    if lid:
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=10, radius=r * 1.12); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -1e-4], context='VERTS'); l = LP._obj(name + '_l', bm, mat(name + '_lM', lid), root); l.rotation_euler = (rad(-60), 0, 0)
    return dict(root=root, eye=e, lid=l)

def bell(name='Bell'):
    """Doorbell box = a brass mouth with a gum, teeth stubs, tongue and a uvula that swings; two dome bells are its eyes. Faces -Y, 0.6 wide.
    set(f, open 0..1, squash, tilt deg, uvula swing deg, lid deg -60 open .. 60 shut)."""
    r = empty(name); br = mat('BellBr', '#f2b134', rough=.35, metal=.25, spec=.5); red = mat('BellLip', '#d8374a', rough=.35, spec=.5, floor=.15); dk = mat('MouthD', '#3a0c12', floor=.1); pk = mat('Tongue', '#d8505a')
    b = empty(name + '_b', (0, 0, 0), r); LP.loft(name + '_bx', [(0, .30, .21), (.07, .30, .21), (.10, .27, .18)], br, b, (0, .05, 0), 12, rot=(rad(90), 0, 0))
    hole = LP.ball(name + '_h', .17, (0, -.05, -.02), dk, b, (1.1, .12, .8), 14, 8); up = empty(name + '_u', (0, -.07, -.02), b); lo = empty(name + '_l', (0, -.07, -.02), b); tg = LP.ball(name + '_t', .09, (0, -.062, -.105), pk, b, (1.25, .3, .5), 10, 6)
    for nm, e, sg in (('u', up, 1), ('l', lo, -1)):
        n = 9
        for i in range(n):
            a = math.pi * (i + .5) / n; LP.ball(f'{name}_{nm}{i}', .042, (.195 * math.cos(a), 0, sg * .10 * math.sin(a)), red, e, (1.05, .8, .85), 7, 5)
        for i in range(5): LP.box(f'{name}_{nm}t{i}', (.042, .02, .036), ((i - 2) * .052, .008, sg * (.072 - .009 * abs(i - 2))), mat('Tooth', '#f7f2df', floor=.3), e)
    uv = empty(name + '_uv', (0, -.075, .075), b); LP.loft(name + '_uvm', [(-.15, .012, .012), (-.145, .034, .030), (-.11, .036, .032), (-.07, .016, .016), (0, .020, .020)], pk, uv, seg=8)
    ey = [eyeball(f'{name}_e{sx}', .085, b, (sx * .155, -.05, .215), iris='#2f9fd6', white='#fff4d2', lid='#f2b134') for sx in (1, -1)]
    def set_(f, op, sq, tilt, sw, lid):
        r.scale = (1 / math.sqrt(sq), 1, sq); b.rotation_euler = (0, rad(tilt), 0); hole.scale = (1 - .1 * op, 1, .25 + .95 * op); up.scale = (1 - .08 * op, 1, .30 + .95 * op); lo.scale = (1 - .08 * op, 1, .30 + 1.0 * op); tg.scale = (1, 1, max(.05, op)); uv.scale = (1, 1, max(.05, min(1.1, op * 1.05))); uv.rotation_euler = (0, rad(sw), 0)
        k_(r, f, 'scale'); k_(b, f, 'rotation_euler'); k_(uv, f, 'scale', 'rotation_euler')
        for o in (hole, up, lo, tg): k_(o, f, 'scale')
        for i, e in enumerate(ey): e['lid'].rotation_euler = (rad(lid), 0, 0); e['eye'].rotation_euler = (rad(8), 0, rad((-10 if i else 10) + sw * .3)); k_(e['lid'], f, 'rotation_euler'); k_(e['eye'], f, 'rotation_euler')
    return dict(root=r, set=set_)

def arc_ring(name, m, r=.36, w=.03, a=52, n=7):
    """Flat sound-wave arc in the YZ plane, opens towards -Y side, bulges +Y."""
    pts = []; faces = []
    for i in range(n + 1):
        q = rad(-a + 2 * a * i / n); th = w * math.sin(math.pi * (.12 + .76 * i / n)); pts += [(0, (r - th) * math.cos(q) - r * .6, (r - th) * math.sin(q)), (0, (r + th) * math.cos(q) - r * .6, (r + th) * math.sin(q))]
    faces = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)]; return poly(name, pts, faces, m)

def turf(name='Turf'):
    """Lump of lawn: grass on +Z, earth below, one little sad eye, two worms. set(f, loc, rot deg, look, lid 0..1, hide, side)."""
    r = empty(name); gr = mat('TurfG', '#6fae35', LP.pix_noise('og', 16, .75, 1), 6); ob = [ball(name + '_g', .15, (0, 0, .03), gr, r, (1.1, 1.05, .42), ico=False, seg=10, ring=6), ball(name + '_d', .145, (0, 0, -.02), mat('Dirt', '#6a4028', LP.pix_noise('og', 16, .75, 1), 6), r, (1, .95, .7), seg=9, ring=6)]
    Q = random.Random(7); bd = [mat('Blade', '#8fd044', floor=.12), mat('Blade2', '#5f9a2c', floor=.12)]
    for i in range(46): a = Q.uniform(0, 6.28); k = .145 * math.sqrt(Q.random()); ob.append(cyl(f'{name}_b{i}', .014, .001, Q.uniform(.10, .17), (k * math.cos(a), k * math.sin(a), .065), bd[i % 2], 4, r, (rad(Q.uniform(-24, 24)), rad(Q.uniform(-24, 24)), 0), base=True))
    for i, (x, y) in enumerate(((.06, -.10), (-.08, -.07))): ob.append(cyl(f'{name}_w{i}', .012, .009, .10, (x, y, -.09), mat('Worm', '#e88a8a', rough=.4), 6, r, (rad(160), rad(20 - 40 * i), 0), base=True))
    e = eyeball(name + '_e', .062, r, (0, -.125, .0), iris='#3c8f2a', lid='#5f9a2c'); ey = [o for o in e['root'].children_recursive if o.type == 'MESH']
    def set_(f, loc, rot, look=(0, 0), lid=.3, hide=False, side=False):
        r.location = loc; r.rotation_euler = [rad(x) for x in rot]; k_(r, f, 'location', 'rotation_euler'); e['root'].rotation_euler = (0, 0, rad(-62) if not side else 0); e['root'].location = (-.115, -.05, .0) if not side else (0, -.125, 0); k_(e['root'], f, 'location', 'rotation_euler')
        e['eye'].rotation_euler = (rad(-look[1] * 28), 0, rad(look[0] * 30)); e['lid'].rotation_euler = (rad(-60 + 120 * lid), 0, 0); k_(e['eye'], f, 'rotation_euler'); k_(e['lid'], f, 'rotation_euler')
        for o in ob + ey: o.hide_render = hide; k_(o, f, 'hide_render')
    return dict(root=r, set=set_)

class Hose:
    """Bending rubber tube between two free points (long arms): to(f, a, dir at a, b, dir at b, k0, k1); hide(f, bool)."""
    def __init__(self, name, m, n=12, r0=.06, r1=.05):
        self.n = n; self.seg = []; self.e = [None] * n
        for i in range(n):
            r = r0 + (r1 - r0) * i / (n - 1); self.seg.append(LP.loft(f'{name}{i}', [(-.12, r * .93, r * .93), (.1, r, r), (.9, r, r), (1.12, r * .93, r * .93)], m, seg=7))
    def to(self, f, a, da, b, db, k0=.3, k1=.3):
        a, b = V(a), V(b); c0 = a + V(da).normalized() * k0; c1 = b - V(db).normalized() * k1; P = [bez(a, c0, c1, b, i / self.n) for i in range(self.n + 1)]; up = V((0, -1, 0))
        for i, s in enumerate(self.seg):
            z = P[i + 1] - P[i]; L = z.length; z.normalize(); y = (up - z * up.dot(z)).normalized(); up = y; M = Matrix((y.cross(z), y, z)).transposed()
            e = M.to_euler('XYZ', self.e[i]) if self.e[i] else M.to_euler('XYZ'); s.location = P[i]; s.rotation_euler = e; self.e[i] = e.copy(); s.scale = (1, 1, L); k_(s, f, 'location', 'rotation_euler', 'scale')
    def hide(self, f, h):
        for s in self.seg: s.hide_render = h; k_(s, f, 'hide_render')
