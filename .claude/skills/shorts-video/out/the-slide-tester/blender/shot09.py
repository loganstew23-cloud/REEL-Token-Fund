"""SHOT 09 (27.17-30.58 s): For about two seconds, I'm pretty sure I left my body.
usage: /opt/bpy/bin/python shot09.py -- a|b|c|anim|<frame> [pct] [spp]
Me plunges down the near-vertical drop (arms crossed, screaming, accelerating). On "two seconds" his SOUL (see-through glowing
white copy) stays behind and floats up out of him while the body goes limp ('sleep' face, arms flopping) and keeps falling.
The soul hovers in front of the drop, looks left, right, then down at its body far below (shock), dives head-first down the
slide and snaps back into the body on "body" (pop), the body jolts awake screaming. Camera falls alongside, looks back up at
the soul, pulls wide to show soul + tiny body, then swoops down after the soul to the body at the bottom of the drop.
Track: s 3 -> 31 (ends just before drop_end 34.6; shot 10 continues from s 31)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector, Euler
import toolkit as T, blocky as B
import kit_q3 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 41; KEYF = dict(a=7, b=14, c=24)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
s.cycles.transparent_max_bounces = 8          # the see-through soul: a few layers are plenty
W.sky()
H = W.park(detail=0.5, kiddie=False, twisty=False)
T.anim_setup(FRAMES)

# ---- the body: accelerating fall s 3 -> 31 (v 0.35 -> 1.05 m per key frame)
S0, V0, A = 3.0, 0.35, 0.0175
sb = lambda f: S0 + V0 * (f - 1) + 0.5 * A * (f - 1) ** 2
me = W.hero()
track = K.ride_fn(me, 1, FRAMES, sb)
LIMP = dict(la=(15, 55), ra=(15, 55), le=25, re=25, ll=(0, 12), rl=(0, 12), head=(8, 0, 22))
K.rpose(me, 1, head=(-10, 0, 0)); me.face(1, 'scream')
K.rpose(me, 3, head=(-14, 0, 0), le=135, re=135)                          # clenched
K.rpose(me, 5, head=(-4, 0, 0))                                           # soul tugs out (jolt)
K.rpose(me, 7, LIMP, la=(35, 70), ra=(35, 70)); me.face(6, 'sleep')       # lights out: arms flop open (overshoot)
for i, f in enumerate(range(10, 33, 4)):                                   # limp, arms flapping in the wind
    w = 1 if i % 2 else -1
    K.rpose(me, f, LIMP, la=(15 + 10 * w, 55 - 8 * w), ra=(15 - 10 * w, 55 + 8 * w), head=(8, 6 * w, 22 - 6 * w))
K.rpose(me, 33, LIMP)
K.rpose(me, 35, head=(-25, 0, 0), le=140, re=140, ll=(0, 18), rl=(0, 18)); me.face(34, 'scream')   # SNAP back in: jolt
K.rpose(me, 37, head=(-12, 0, 0))
K.rpose(me, FRAMES, head=(-15, 0, 0)); me.face(39, 'shock')

# ---- the soul
so = K.soul()
def feet_root(f):           # body root (location, euler) at frame f
    e, feet, t, n = K.place_on_slide(so, sb(f))
    return so.root.location.copy(), e.copy()
L4, E4 = feet_root(4)
HOV = Vector((-1.3, 36.3, 22.2))                                          # hovering spot (feet) in front of the drop
def sk(f, loc, rot, pose=K.CROSS, expr=None, **over):
    so.root.location = loc; so.root.rotation_euler = rot
    so.root.keyframe_insert('location', frame=f); so.root.keyframe_insert('rotation_euler', frame=f)
    d = dict(pose); d.update(over); so.pose(**d); so.key(f, root=False)
    if expr: so.face(f, expr)
B.show(so.root, 1, False); B.show(so.root, 4, True)
sk(1, L4, E4, expr='scream'); sk(4, L4, E4, head=(-10, 0, 0))
sk(6, L4 + Vector((0, -0.7, 0.35)), E4.copy(), head=(-6, 0, 0))                 # peels off the body
sk(9, HOV + Vector((0, 0.3, 0.55)), Euler((rad(-8), 0, 0)), head=(6, 0, 0))      # floats up (overshoot)
sk(12, HOV, Euler((0, 0, 0)), expr='open', head=(0, 0, 0))                       # hangs there, confused
for f, hd, dz in ((14, (0, 50, 8), 0.06), (16, (0, 55, 8), 0.0), (18, (0, -50, -8), 0.06), (20, (0, -55, -8), 0.0)):
    sk(f, HOV + Vector((0, 0, dz)), Euler((0, 0, rad(hd[1] * 0.25))), head=hd)   # looks left ... looks right
sk(22, HOV + Vector((0, 0, 0.05)), Euler((rad(10), 0, 0)), head=(40, 0, 0), expr='shock')   # looks DOWN: my body!
sk(24, HOV + Vector((0, 0, 0.0)), Euler((rad(14), 0, 0)), pose=dict(la=(150, 30), ra=(150, 30), le=40, re=40, ll=(0, 10), rl=(0, 10)),
   head=(30, 0, 0), expr='scream')                                               # panic
sk(27, HOV + Vector((0, 0.15, 0.45)), Euler((rad(-12), 0, 0)), pose=dict(la=(175, 8), ra=(175, 8), le=0, re=0, ll=(0, 0), rl=(0, 0)),
   head=(-10, 0, 0), expr='determined')                                          # anticipation: arms up, rises
# dive head-first down the slide after the body
Lb33, Eb33 = feet_root(33)
d = (Lb33 - HOV).normalized()
dive = d.to_track_quat('Z', 'Y').to_euler()             # head (+Z) leads the dive
sk(29, HOV + d * 4.0, dive, pose=dict(la=(175, 8), ra=(175, 8), le=0, re=0), head=(-30, 0, 0), expr='yell')
sk(31, HOV.lerp(Lb33, 0.72), dive, pose=dict(la=(175, 8), ra=(175, 8), le=0, re=0), head=(-30, 0, 0))
sk(33, Lb33, Eb33.to_quaternion().to_euler('XYZ', dive), head=(-10, 0, 0))     # snaps in
B.show(so.root, 34, False)
K.puff('snap', track[34][0] - track[34][1] * 0.8 + track[34][2] * 0.35, 34, size=0.28)

# ---- camera: falls alongside -> looks back up at the soul -> wide (soul + tiny body) -> swoops down to the body
def tgt(f):
    p, t, n = W.at_s(sb(f) - 0.8); return p - 0.69 * n + n * 0.45
cam = B.cam((0, 0, 0), (0, 1, 0), lens=28)
T.cam_key(cam, 1, tgt(1) + Vector((1.2, -5.0, -0.5)), tgt(1), lens=28, focus=5.2, fstop=5)
T.cam_key(cam, 5, tgt(5) + Vector((1.3, -5.2, -0.4)), tgt(5), lens=28, focus=5.4, fstop=5)
T.cam_key(cam, 9, Vector((0.4, 32.6, 20.6)), HOV + Vector((0, 0.2, 0.9)), lens=30, focus=4.4, fstop=4)
T.cam_key(cam, 14, Vector((0.7, 31.4, 21.4)), HOV + Vector((0, 0, 0.9)), lens=32, focus=5.3, fstop=4)
T.cam_key(cam, 21, Vector((1.0, 31.0, 21.2)), HOV + Vector((0, 0, 0.8)), lens=32, focus=5.7, fstop=4)
T.cam_key(cam, 24, Vector((1.4, 30.2, 19.6)), Vector((-1.2, 36.6, 20.0)), lens=22, focus=6.8, fstop=5)   # tilt down: soul up top, body far below
T.cam_key(cam, 27, Vector((1.6, 29.9, 19.3)), Vector((-1.3, 36.6, 19.2)), lens=22, focus=6.8, fstop=5)
T.cam_key(cam, 30, Vector((3.0, 28.5, 13.5)), Vector((-1.4, 36.0, 11.0)), lens=24, focus=8.5, fstop=5)   # swoop down after the soul
T.cam_key(cam, 34, tgt(34) + Vector((3.2, -5.0, 2.0)), tgt(34), lens=26, focus=6.3, fstop=5)
T.cam_key(cam, 38, Vector((0.6, 30.0, 8.8)), tgt(38), lens=26, focus=4.9, fstop=5)                    # body shoots under the camera...
T.cam_key(cam, FRAMES, Vector((-1.1, 32.4, 7.4)), tgt(FRAMES) + Vector((0, -2.5, 0.6)), lens=26, focus=6.0, fstop=5)   # ...which turns to chase him (loop ahead)

B.finish()
B.shake(cam, 1, 8, amp=0.006, freq=6)
B.shake(cam, 33, 37, amp=0.012, freq=8, seed=3)

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
