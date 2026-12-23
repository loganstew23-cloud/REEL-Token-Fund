"""SHOT 10 (F23): Everybody@4 looked@10 at@13 my@14 hand.@17
Daylight in the bucket. The whole crowd turns from the mailman to me @8-11; I look down at my raised left fist, the 100 sticks out of it. The camera pushes in to the fist and stops on kit_q3.FIST_CAM = first frame of 11.
usage: python shot10.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q3 as Q
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 23; KEYF = dict(a=3, b=12, c=23)
s = W.setup('bucket', spp, pct); T.anim_setup(F); c = Q.camp_cast(F, target=Q.MAIL); sp = Q.sunpool(); Q.pool(sp, None, (0, -1), 10.5)
# ---- the crowd: eyes, heads, bodies turn to me
fist = Vector((-.35, -5.1, 1.1))
for j, p in enumerate(c.near): Q.turn(p, 5 + (j * .61) % 2.6, fist, ('smile', 'flat', 'smile')[j % 3], dur=4.5)
Q.turn(c.mail, 6.2, fist, 'smile', dur=5); Q.head_look(c.lady, 5.5, fist, 4.5, 'smile'); Q.far_turn(c, 5.5, fist)
# ---- me: hand comes up, I look at them, then down at it
m = W.me(); Q.fingers(m, 'L'); n = Q.note(.60, F=F, amp=.12)
for f in range(1, F + 4):
    h = W.sm(3, 13, f); u = W.sm(9, 16, f); p = Q.fist_me(m, f, h, rz=Q.ME_RZ - 45 * (1 - W.sm(2, 12, f)), head=(-4 + 20 * u, -14 * (1 - u) + 34 * u, 0)); Q.nkey(n, f, p, (Q.NOTE_ROT[0] * h, Q.NOTE_ROT[1], Q.NOTE_ROT[2] - 45 * (1 - W.sm(2, 12, f)) * .4), 1, .27)
m.face(1, 'flat'); m.face(9, 'open'); m.face(15, 'flat'); m.gaze(1, 0, 0); m.gaze(12, 0, 0); m.gaze(15, .3, -.7); m.gaze(F + 3, .3, -.7)
Q.fist_lights()
L1, T1, le1 = Q.FIST_CAM
def path(f): t = W.sm(0, F, f); return Vector((-1.0, -10.2, 3.0)).lerp(L1, t), Vector((-.05, -2.6, 1.75)).lerp(T1, t), 25 + (le1 - 25) * t
cam = T.camera(*path(1)[:2], 25)
for f in range(1, F + 3): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
