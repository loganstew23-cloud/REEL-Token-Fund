"""SHOT 14 (F29): Over@3 the@6 fence@8 the@16 goat@18 waved@21 at@24 me@26
Same table. Behind me the goat pops up over the white fence with an ice cream, licks it, waves happily, points at me and winks. I sink lower and lower at the edge of the frame. King on his meadow in the golden sky.
usage: /opt/bpy/bin/python shot14.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q6 as J, kit_q3 as Z, bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
F = 29; KEYF = dict(a=3, b=21, c=27); KING = (250, 158, 40); KH = 100; G = (J.FX + .60, .38, 0)
def path(f):
    """One slow push past my shoulder towards the goat."""
    t = W.sm(-5, F + 7, f); return Vector((-.25, -1.25, 1.60)).lerp(Vector((.34, -1.02, 1.56)), t), Vector((3.5, 1.02, 1.42)).lerp(Vector((3.7, .93, 1.44)), t), 27 + 3 * t
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
    s = W.setup('gold', spp, pct); T.anim_setup(F); J.yard(F, near=True); W.sun(None, 34, -48); J.my_plate()
    k, m_ = W.king_seat(KING, KH, 64); k.root.rotation_euler = (0, 0, math.radians(-58)); W.meadows([(420, 30, 95, 50), (700, 420, 150, 90)]); Z.glints(k); k.live(F, blinks=(12,)); k.head_to(-2, 12, 0, 0); k.head_to(F + 4, 16, 4, 3); k.look(1, 0, -.6)
    for o in bpy.data.objects:
        if 'palm' in o.name.lower() and abs(o.location.x - 9.6) < .1: [setattr(q, 'hide_render', True) for q in [o, *o.children_recursive]]
    # ---- the goat: up over the fence @8, lick @13, wave 18-24, points at me + wink @25
    g = W.goat(); ic = W.cone(s=.95); BT.hold(g, ic, 'L', (0, -.28, -.86), (math.radians(90), 0, 0)); RZ = -70
    I_ = dict(la=(62, 16), le=62)
    def gt(f, z, e=None, **o): d = dict(I_, ra=(10, 10), re=20); d.update(o); g.root.location = (G[0], G[1], z); g.root.rotation_euler = (0, 0, math.radians(RZ)); g.P('stand', **d); g.key(f); e and g.face(f, e); J.point_prop(g, ic, f, 'L', (-.12, -.10, 1))
    def lick(f, z, e, hd, hz): gt(f, z, e, head=hd); J.grips(g, (g.root.matrix_basis @ Vector((.20, -.50, hz)), None), f, 'stand', ra=(10, 10), re=20, head=hd); bpy.context.view_layer.update(); J.point_prop(g, ic, f, 'L', g.neck.matrix_world @ Vector((0, -1.15 * g.U, .55 * g.U)) - g.hand_world('L') + Vector((0, 0, .10)))
    gt(-2, -1.75, 'smile'); gt(5.5, -1.75); gt(9, .20, 'open'); gt(11, .02); gt(12.5, .06, 'smile'); lick(14, .05, 'open', (6, 4, 0), 1.10); lick(16, .05, None, (-10, 4, 0), 1.14); gt(18.5, .05)
    for i, f in enumerate((19.5, 21, 22.5, 24)): gt(f, .05 + .05 * (i % 2), None, ra=(158, 50 if i % 2 == 0 else 14), re=22, head=(-4, 0, -6 + 8 * (i % 2)), body=(0, 0, 4 * (-1) ** i))
    [g.set_face('scream', 'eyes_wide', 'brow_high', f=q) for q in (18, 20, 22.5)]
    P_ = dict(ra=(84, 4), re=4, head=(2, 6, -8), body=(6, -8, 0)); gt(26, .05, 'smile', **P_); gt(27, .05, None, **P_); gt(F + 4, .05, None, **P_)
    J.wink(g, -2, on=False); J.wink(g, 25.5, on=False); J.wink(g, 26, on=True); J.wink(g, F + 4, on=True); B.FACE.add(g.wk.name)
    g.gaze(1, 0, 0); g.gaze(14, .2, -.5); g.gaze(18, .2, 0); g.gaze(F, .4, -.2)
    # ---- me: freeze, eyes slide back, sink lower and lower
    m = W.me()
    def me(f, v, hd, e=None):
        """v 0 = upright, 1 = slid down in the chair (hips forward, back rounded, chin in)."""
        x, y, q = J.SEAT; d = .24 * v; L_ = -27 * v; m.sit_at((x - .79 * d, y - .62 * d, q - .10 * v), J.RZ, lift=0, la=(26 - 14 * v, 10), ra=(26 - 14 * v, 10), le=40, re=40, head=(hd[0] + 20 * v, hd[1], 0), body=(L_, 0, 0), ll=(90 + L_ + 14 * v, 6), rl=(90 + L_ + 14 * v, 6), lk=90 + 14 * v, rk=90 + 14 * v); m.key(f)
    me(-2, 0, (0, -4)); me(8, 0, (0, -4)); me(10, -.08, (-6, -6)); me(12, 0, (0, -6)); me(17, .08, (4, -6)); me(20, .40, (4, -4)); me(22, .42, (2, -4)); me(26, .92, (0, -5)); me(F + 4, 1.05, (0, -5))
    J.guilty(m, -2); m.set_face('frown', 'eyes_wide', 'brow_worried', f=19); m.gaze(1, .1, 0); m.gaze(8, 0, 0); m.gaze(10, .75, 0); m.gaze(17, .75, 0); m.gaze(20, 0, -.2); m.gaze(F + 4, 0, 0)
    W.face_light((.9, -.6, 2.0), 32); W.face_light((J.FX - 1.2, -.2, 2.3), 40)
    J.shoot(path, F, mode, KEYF, __file__, s)
