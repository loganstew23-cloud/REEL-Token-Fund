"""SHOT 03 (7.75-10.97 s, F39): figured@6 home@13 dinner@19 cooked@29 two@34
Kitchen, day turns to night, the clock races. I put the second fork straight, look at the door, my chin sinks on my fist; on 'two' I push the second plate to the empty chair and sigh.
usage: /opt/bpy/bin/python shot03.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A, kit_q1 as Q
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 39; KEYF = dict(a=8, b=24, c=38); rad = math.radians
s = W.setup('dinner', spp, pct); T.anim_setup(F); k_ = Q.kitchen(F); Z = Q.TB_Z
W.H['sun'].rotation_euler = (rad(61), 0, rad(-28))                                             # low sun from behind the camera: on the town, and a patch on the floor
def path(f): t = .4 * (f - 1) / (F - 1) + .6 * W.sm(1, F, f); return Vector((.18, -3.55, 1.86)).lerp(Vector((.13, -2.30, 1.62)), t), Vector((.05, .3, 1.06)).lerp(Vector((.13, .3, 1.10)), t), 25
# ---- day -> night, the clock from 6 to 10
for f in (1, 8, 12, 16, 20, 24, 28, 30): n = W.sm(8, 30, f); W.state(f, night=n, lit=W.sm(10, 27, f))
def lit(o, f, e): o.data.energy = e; o.data.keyframe_insert('energy', frame=f)
for f in (1, 8, 14, 20, 25, 30): n = W.sm(8, 30, f); lit(k_['lamp'], f, 16 + 34 * n); lit(k_['win'], f, (75 - 60 * n) * T.gain()); lit(k_['fill'], f, (88 - 40 * n) * T.gain())
for f in range(-1, F + 4):
    h = 6.0 + .02 * min(f, 8) / 8 + 4.0 * W.sm(7, 31, f) + .004 * f; k_['hh'].rotation_euler = (0, rad(h * 30), 0); k_['mh'].rotation_euler = (0, rad((h % 24) * 360), 0); [k_[q].keyframe_insert('rotation_euler', frame=f) for q in ('hh', 'mh')]
# ---- two plates, two forks, two chairs
ME = Vector((-.55, .44, .47)); RZ = 40; Q.chair((ME.x, ME.y, 0), RZ, '#ff7a9a'); Q.chair((.80, .18, 0), -70, '#33c6c0'); Q.basket(-.50, -.80); W.potplant(.98, -.80, .02, 1.0, 1)
P2 = Vector((.055, .03, Z)); P3 = Vector((.30, -.02, Z)); p1 = Q.spaghetti((-.28, .05, Z), 1); p2 = Q.spaghetti(P2, 2); Q.fork((-.43, -.10, Z + .006), 24); fk = Q.fork((.01, .205, .006), 0, p2)
for f, r, z in ((-1, -30, .17), (3, -36, .19), (6, -30, .02), (7, -28, 0), (8.5, -8, 0), (10, -14, 0), (12, 0, 0), (42, 0, 0)): A.key_obj(fk, f, (.055, .20, .006 + z), (18 if z > .1 else 0, 0, r - 62))
for f, u in ((-1, 0), (32.5, 0), (34, .22), (36, .72), (38, .97), (39, 1), (42, 1)): A.key_obj(p2, f, P2.lerp(P3, u))
for k in range(2): T.cyl('gls', .032, .026, .10, (-.12 + k * .30, -.20 - .08 * k, Z + .05), B.mat('Juice', '#ff9a2e', .15), seg=18)
CX_ = (.05, -.34); T.cyl('cnd', .022, .022, .13, (*CX_, Z + .065), B.mat('Candle', '#fff4dc', .6), seg=14); fl = T.sphere('flm', .016, (*CX_, Z + .155), B.glow('Flame', '#ffb83a', 2.6), (1, 1, 1.9), 12, 9)
for f in range(-1, F + 4): A.key_obj(fl, f, scale=(1 + .12 * math.sin(f * 2.1), 1, 1.9 + .3 * math.sin(f * 2.9)))
Q.steam((-.28, .05, Z + .11), 1, 14, seed=1); Q.steam(P2 + Vector((0, 0, .11)), 1, 14, seed=2); Q.steam((-1.10, 1.9, 1.18), 1, 16, 6, .06, .5, 18, 3)
# ---- me: left hand = fork and plate, right fist = chin
m = W.me(coat=False); W.no_shadow(m)
def sit(f, lean, head, rh=None, lh=None, chin=False, tw=0, expr=None, rp=(-.7, .2, -.7), lp=(.9, .6, -.35)):
    """rh / lh = world point for the fist (centre)."""
    m.sit_at(ME, RZ, 'sit', body=(lean, tw, 0), ll=(90 + lean, 5), rl=(90 + lean, 5), lk=92, rk=92, head=head)
    for sd, w, p in (('R', rh, rp), ('L', lh, lp)):
        if w is not None: q = Q.pelvis_pt(m, w); d = Q.ik(m, sd, q, p); d > 1.62 and print(f'f{f} {sd} short by {(d - 1.6) * m.U:.3f}')
    if chin: Q.ik(m, 'R', Q.head_pt(m, (-.18, -.62, -.26)), (-.5, -.9, -1))
    m.key(f); expr and m.face(f, expr)
def fkw(f):
    s.frame_set(int(f), subframe=f % 1); bpy.context.view_layer.update(); return fk.matrix_world @ Vector((-.01, -.15, .05))
rest = Vector((-.07, .36, Z + .075)); rr = Vector((-.58, -.02, Z + .075))
for f in (-1, 3, 4.5, 6, 7, 8.5, 10, 11): sit(f, 22, (4, 10, 0), rr, fkw(f), tw=-8, expr='smile' if f < 0 else None)
sit(13, 10, (-4, 6, 0), rr, rest); m.face(13, 'smile'); m.gaze(1, .6, -.3); m.gaze(6, .5, -.6); m.gaze(11, .5, -.5); m.gaze(12.5, .9, .2)
sit(17, 10, (-3, 10, 0), rr, rest); m.face(17.5, 'flat'); sit(21, 16, (3, 0, -5), None, rest, chin=True); sit(24, 21, (4, -4, -9), None, rest, chin=True); m.face(22, 'meh'); m.gaze(20, .9, .2); m.gaze(26, .9, .1); m.gaze(28.5, .4, -.7)
sit(28, 22, (5, -4, -10), None, rest, chin=True); m.face(28.5, 'frown')
def push(u): p = P2.lerp(P3, u); return Vector((p.x - .10, p.y + .215, Z + .075))
sit(31.5, 23, (5, 4, -8), None, push(-.12), chin=True, tw=-6); sit(32.5, 24, (5, 6, -8), None, push(0), chin=True, tw=-8); sit(34.5, 26, (3, 8, -8), None, push(.36), chin=True, tw=-13)
sit(37, 21, (7, 0, -12), None, push(.22), chin=True, tw=-6); sit(41, 22, (9, -2, -13), None, push(.18), chin=True, tw=-6); m.gaze(33, .8, -.6); m.gaze(36, .9, 0); m.face(33.5, 'frown'); m.face(38.5, 'frown')
W.face_light((.0, -1.25, 1.55), 22, '#ffdcb4', .35)
cam = T.camera(*path(1)[:2], 25)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
