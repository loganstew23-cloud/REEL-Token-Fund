"""SHOT 13 (F50): Granny@4 said@8 he@10 won@12 by@14 one@18 vote@21 and@26 she'd@28 love@32 to@35 know@36 which@38 fool@42 did@45 it@47
Sunday table in golden light. Granny holds up the big paper: 501 against 500. She lowers it and looks at ME over her glasses; my fork stops half-way, eyes to the side, one slow guilty swallow.
usage: /opt/bpy/bin/python shot13.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q6 as J, kit_q3 as Z, bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
F = 50; KEYF = dict(a=3, b=20, c=48); KING = (88, 300, 74); KH = 84
def path(f):
    """One slow slide from the paper to my face."""
    t = W.sm(16, 42, f); d = W.sm(-4, F + 4, f); return Vector((.88, -.98, 1.60)).lerp(Vector((1.60, -1.30, 1.42)), .12 * d + .88 * t), Vector((.98, 1.40, 1.36)).lerp(Vector((1.56, .42, 1.36)), t), 28 + 1.5 * d + .5 * t
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
    s = W.setup('gold', spp, pct); T.anim_setup(F); J.yard(F, near=True); k, m_ = W.king_seat(KING, KH, 52); W.meadows([(-150, 420, 90, 46), (260, 560, 120, 60)]); Z.glints(k); k.live(F, blinks=(24,)); k.head_to(-2, 14, 0, 0); k.head_to(F + 4, 18, -6, 0); k.look(1, 0, -.5)
    J.my_plate()
    # ---- Granny and the paper
    g = W.granny(); Z.watch(g, 'L'); Z.brows(g, [(-2, .1), (28, .1), (36, .9), (F + 4, .9)]); G0 = (.90, 1.86, 0); n = J.news(); U = g.U
    def hold(f, z, tilt, pose, **o):
        """Paper centre height z in front of her, both hands on its side edges."""
        c = Vector((G0[0], G0[1] - .52, z)); n.location = c; n.rotation_euler = (math.radians(tilt), 0, 0); n.keyframe_insert('location', frame=f); n.keyframe_insert('rotation_euler', frame=f); g.root.location = G0; g.root.rotation_euler = (0, 0, 0)
        J.grips(g, (c + Vector((.45, .13, -.20)), c + Vector((-.45, .13, -.20))), f, pose, **o)
    hold(-2, 1.33, -4, 'stand', head=(6, 0, 0)); hold(5, 1.36, -4, 'stand', head=(2, 0, 0)); hold(9, 1.37, -3, 'stand', head=(0, 0, 0)); hold(12, 1.39, -4, 'stand', head=(6, 0, 2)); hold(25, 1.38, -4, 'stand', head=(4, 0, -2)); hold(33, .88, -20, 'stand', head=(0, 14, 0)); hold(37, .84, -24, 'stand', head=(6, 24, 0)); hold(42, .84, -24, 'stand', head=(9, 27, 4)); hold(F + 4, .84, -24, 'stand', head=(10, 27, 4))
    for f, e in ((-2, 'smile'), (4, 'open'), (6, 'flat'), (8, 'open'), (10, 'flat'), (12, 'open'), (14, 'smile'), (18, 'open'), (20, 'smile'), (28, 'smile'), (35, 'determined')): g.face(f, e)
    g.gaze(1, 0, -.6); g.gaze(24, 0, -.4); g.gaze(28, .9, 0); g.gaze(36, .6, .7); g.gaze(F, .6, .7)
    # ---- me: happily eating, then the fork stops half-way
    m = W.me(); fk = W.fork(); ck = J.cheeks(m); DO, UP = (1.16, .50, .98), None; X = J.eater(m, fk)
    X(-2, 'mid'); X(1, 'up'); X(4, 'up'); X(8, 'plate'); X(16, 'plate', (6, -12)); X(27, 'plate', (4, -6)); X(31, 'up'); X(33, 'up'); X(36.5, 'plate', (2, -14)); X(38, 'plate', (2, -14)); X(42, 'mid', (-4, -8)); X(44, 'mid', (-3, -4)); X(46, 'mid', (3, 0)); X(47.5, 'mid', (7, 0)); X(49, 'mid', (-7, 0)); X(F + 4, 'mid', (-6, 0))
    for f, e in ((-2, 'open'), (3, 'smile'), (7, 'flat'), (9, 'smile'), (11, 'flat'), (13, 'smile'), (16, 'flat'), (18, 'smile'), (20, 'flat'), (22, 'smile'), (24, 'flat'), (26, 'smile'), (30, 'open'), (32, 'smile'), (35, 'flat'), (37, 'smile'), (39, 'flat')): m.face(f, e)
    J.guilty(m, 41.5)
    for f, v in ((-2, .5), (3, .5), (4, 1), (24, .5), (28, .5), (31, .5), (32, 1.1), (46, 1.1), (48.5, .15), (F + 4, .15)): J.puff(ck, f, v)
    m.gaze(1, 0, -.6); m.gaze(36, 0, -.6); m.gaze(41, 0, -.3); m.gaze(42.5, -.7, .05); m.gaze(45.5, -.7, .05); m.gaze(47.5, .55, 0); m.gaze(F + 4, .55, 0)
    W.face_light((.9, -1.1, 2.1), 38)
    J.shoot(path, F, mode, KEYF, __file__, s)
