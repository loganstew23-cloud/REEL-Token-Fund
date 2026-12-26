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
