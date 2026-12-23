"""SHOT 11 (F29): It@4 took@6 me@8 until@9 sunset@14 to@20 open@22 it.@25
Starts on the last picture of 10. The day runs away: the round shadow of the bucket rim slides over me, sky and water turn from blue-white to orange, the lanterns light up, some people doze off @14. Then the fingers open one by one @19-23: the 100 lies on my palm.
usage: python shot11.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q3 as Q
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 29; KEYF = dict(a=2, b=12, c=28)
s = W.setup('bucket', spp, pct); T.anim_setup(F); fist = Vector((-.35, -5.1, 1.1)); c = Q.camp_cast(F, target=Q.MAIL); sp = Q.sunpool()
# ---- everybody already looks at me (end of 10); at sunset some heads sink, at open@22 they are awake again
for j, p in enumerate(c.near): Q.turn(p, -9, fist, ('smile', 'flat', 'smile')[j % 3], dur=4.5)
Q.turn(c.mail, -9, fist, 'smile', dur=4.5)
for j, p in enumerate(c.near + [c.mail]): Q.hold(p, 1); p.face(1, ('smile', 'flat', 'smile')[j % 3] if p is not c.mail else 'smile')      # camp_cast keys frame 1 looking at the mailman: overwrite, or heads jump at the cut from 10
Q.head_look(c.lady, -9, fist, 4.5, 'smile'); Q.far_turn(c, -9, fist)
for j, p in enumerate(c.near + [c.mail]):
    k = j * .5; yaw = p.hd[1]
    if j % 2 == 0: Q.hold(p, 9 + k, head=(0, yaw, 0)); Q.hold(p, 13 + k * .5, head=(20, yaw * .8, 8)); p.face(12 + k * .5, 'sleep'); Q.hold(p, 18.5 + k * .3, head=(20, yaw * .8, 8)); p.face(20 + k * .3, 'smile'); Q.hold(p, 21.5 + k * .3, head=(-3, yaw, 0))
    else: Q.hold(p, 10 + k, head=(0, yaw, 0)); Q.hold(p, 14 + k, head=(2, yaw * .9, -9)); p.face(12 + k, 'meh'); Q.hold(p, 20 + k * .3, head=(-2, yaw, 0)); p.face(20.5 + k * .3, 'smile')
for f in range(1, F + 4): v = W.sm(4, 15, f); W.state(f, night=v); W.sun(f, 44 - 30 * v, -34); Q.dusk(c, f, v); Q.lamp(c.lamps, f, W.sm(10, 15, f)); Q.pool(sp, f, (0 + 15 * W.sm(3, 14.5, f), -1 + 17 * W.sm(3, 14.5, f)), 10.5)
for f, v in ((-2, .06), (1, .06), (4.5, .6), (F + 4, .6)): sp.data.spot_blend = v; sp.data.keyframe_insert('spot_blend', frame=f)      # soft edge while it moves: a hard one crosses me in one frame = a light switch
# ---- me
m = W.me(); Q.fingers(m, 'L'); n = Q.note(.60, F=F, amp=.12)
from mathutils import Euler
r0, r1 = [Euler([math.radians(v) for v in q]).to_quaternion() for q in (Q.NOTE_ROT, Q.NOTE_FLAT)]
for f in [x / 2 for x in range(2, 2 * F + 7)]:
    o = W.sm(17.5, 22.5, f); p = Q.fist_me(m, f, 1 + .10 * o, head=(16 - 2 * o, 34 + 6 * o, 0), roll=1 - 1.5 * o, flex=40 * o, curl=1 - W.sm(18, 22.5, f), thumb=1 - .55 * W.sm(18, 22.5, f)); q = Q.palm_frame(m)[0]
    n.root.rotation_mode = 'QUATERNION'; n.root.rotation_quaternion = r0.slerp(r1, o); n.root.keyframe_insert('rotation_quaternion', frame=f); q = q + Vector(Q.NOTE_OFF) + Vector((0, .035, .10))      # up on the fingers, palm shows under it
    Q.nkey(n, f, p.lerp(q, o) + Vector((-.02, -.13, .07)) * math.sin(math.pi * W.sm(17.5, 23.5, f)) ** .7, None, 1 - W.sm(17.5, 23, f), .27 * (1 - o)); W.fkey(n.root, f, scale=(1 - .22 * o,) * 3)
m.face(1, 'flat'); m.face(6, 'meh'); m.face(18, 'flat'); m.face(24, 'smile'); m.gaze(1, .3, -.7); m.gaze(F + 3, .3, -.7)
Q.fist_lights()
L1, T1, le1 = Q.FIST_CAM
def path(f): t = W.sm(1, F + 4, f); return L1.lerp(L1 + Vector((-.02, .34, .20)), t), T1.lerp(T1 + Vector((0, 0, .02)), t), le1
cam = T.camera(*path(1)[:2], le1)
for f in range(1, F + 3): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
