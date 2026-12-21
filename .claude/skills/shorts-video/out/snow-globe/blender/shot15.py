"""SHOT 15 (55.13-58.56 s, F41): And this dog was not wearing a seatbelt.
usage: /opt/bpy/bin/python shot15.py -- a|b|c|anim|<frame> [pct] [spp]
The giant dog lies flat under the desk and pushes its head out of the dark over the wreck. f1-20: the head comes DOWN, the wet
black nose fills the sky above me, SNIFFING (nudges in/out, nostrils flare f6/f10/f14/f18, breath puffs on f12/f19 that shove me
back); I'm tiny at the bottom looking up ('shock' -> 'worried' -> 'scream'). On "seatbelt" (f26) the head rears up and the JAW
DROPS open right above us (teeth, tongue, lit by the wreck's Christmas glow, f28-31), then CHOMPS DOWN while the camera PUSHES INTO
THE MOUTH (f31-38, the glow dies as the jaws close); fully black for the last 4 frames (f38-41, black card)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector, Matrix
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import kit_q4 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 41; KEYF = dict(a=1, b=16, c=31)
rad = math.radians
Z0 = K.Z0
ME3 = K.ME + Vector((0.28, 0.53, 0))              # where shot 14 left me
CAM0 = ME3 + Vector((-0.7, -9.0, 1.0))

s = W.setup('room', spp=spp, pct=pct)
S = K.floor_set(keep=[(CAM0.x, CAM0.y, 4.0), (K.rel(0.5, 8).x, K.rel(0.5, 8).y, 1.6), (K.rel(6.5, 9).x, K.rel(6.5, 9).y, 1.2)])

for o in S['shards']:                 # no glass shard right in front of the lens (its glowing edge read as a white loop)
    if (Vector(o.location) - CAM0).length < 14.0:
        for x in [o] + list(o.children): x.hide_render = True
# ---------------------------------------------------------------- the giant dog: lying flat under the desk, head out over us
d = W.dog('bigdog', 600, coat='#4a4038', harness=False); K.bigdog_extras(d); u = d['u']
dog, body, head, jaw = d['root'], d['body'], d['head'], d['jaw']
T.anim_setup(FRAMES)
ROOT = Vector((ME3.x, ME3.y + 367.0, Z0))
dog.location = ROOT
body.location = (0, 0, 0.3 * u)
for k, hp in d['legs'].items():
    hp.rotation_euler = (rad(-88 if k < 2 else 80), 0, 0)
for sx in (-1, 1): bpy.data.objects[f'bigdog.ear{sx}'].rotation_euler = (rad(-25), sx * rad(20), 0)
def keyh(f, nod, turn=0.0, tilt=0.0, push=0.0, bodyp=0.0, fwd=0.0, up=0.0):
    head.rotation_euler = (rad(nod), rad(tilt), rad(turn)); head.location = (0, -0.7 * u - push, 0.32 * u + up)
    head.keyframe_insert('rotation_euler', frame=f); head.keyframe_insert('location', frame=f)
    body.rotation_euler = (rad(bodyp), 0, 0); body.location = (0, -fwd, 0.3 * u); body.keyframe_insert('rotation_euler', frame=f); body.keyframe_insert('location', frame=f)
# head comes down out of the dark (f1-10), sniff nudges (in/out) f10-22, then on "seatbelt" lifts + lunges with the jaw open
B0 = -50.0                     # f1-26 the body lies 50 m further back: the muzzle hangs ~60 m ahead of me, whole snout in frame
keyh(1, 36, 6, 3, up=120, fwd=B0); keyh(5, 42, 4, 2, up=55, fwd=B0); keyh(9, 47, 0, 0, push=6, up=12, fwd=B0)
keyh(11, 46, -1, -2, push=0, up=10, fwd=B0); keyh(13, 48, 1, 1, push=9, up=8, fwd=B0); keyh(15, 47, 2, 0, push=2, up=6, fwd=B0); keyh(17, 49, 0, -1, push=11, up=4, fwd=B0)
keyh(19, 48, -2, 0, push=4, up=3, fwd=B0); keyh(21, 49, 0, 2, push=13, up=2, fwd=B0); keyh(24, 50, 0, 0, push=16, fwd=B0)
keyh(26, 54, 0, 0, push=12, fwd=-30); keyh(28, 47, 0, 0, push=-5, up=30); keyh(31, 41, 0, 0, push=-8, up=50)          # "seatbelt": head rears, jaw drops
keyh(34, 44, 0, 0, push=4, up=30, bodyp=3, fwd=45); keyh(37, 47, 0, 0, push=10, up=8, bodyp=5, fwd=80); keyh(41, 47, 0, 0, push=12, bodyp=5, fwd=90)   # chomps down on us
for f, a in ((1, 0), (24, 0), (25, -3), (28, 36), (31, 44), (41, 46)):
    jaw.rotation_euler = (rad(a), 0, 0); jaw.keyframe_insert('rotation_euler', frame=f)
for o in d['nostrils']:
    o.keyframe_insert('scale', frame=1)
    for fs in (6, 10, 14, 18):
        sc0 = o.scale.copy(); o.keyframe_insert('scale', frame=fs - 1)
        o.scale = sc0 * 1.6; o.keyframe_insert('scale', frame=fs); o.scale = sc0; o.keyframe_insert('scale', frame=fs + 2)
d['tail'].rotation_euler = (rad(-60), 0, 0)

# ---------------------------------------------------------------- me
c = W.me()
A.plant(c, 1, ME3, 182, 'stand', 'shock', head=(-46, 0, 0), body=(-10, 0, 0), la=(20, 30), ra=(20, 30))
A.plant(c, 5, ME3 + Vector((0, -0.25, 0)), 182, 'stand', None, head=(-50, 0, 0), body=(-12, 0, 0), la=(25, 35), ra=(25, 35), rl=(-20, 4), rk=12)
A.plant(c, 9, ME3 + Vector((0, -0.35, 0)), 182, 'stand', 'worried', head=(-55, 0, 0), body=(-14, 0, 0), la=(30, 35), ra=(30, 35))
A.plant(c, 12, ME3 + Vector((0, -0.4, 0)), 182, 'stand', 'shock', head=(-35, 0, 0), body=(-20, 0, 0), la=(110, 30), ra=(110, 30), le=60, re=60, ll=(-18, 4), lk=14)   # breath blast
A.plant(c, 14, ME3 + Vector((0, -0.85, 0)), 182, 'stand', None, head=(-40, 0, 0), body=(-16, 0, 0), la=(95, 30), ra=(95, 30), le=50, re=50, rl=(-22, 4), rk=16)
A.plant(c, 18, ME3 + Vector((0, -0.9, 0)), 182, 'stand', 'worried', head=(-52, 0, 0), body=(-12, 0, 0), la=(30, 30), ra=(30, 30))
A.plant(c, 19, ME3 + Vector((0, -0.95, 0)), 182, 'stand', None, head=(-38, 0, 0), body=(-18, 0, 0), la=(100, 30), ra=(100, 30), le=60, re=60)
A.plant(c, 22, ME3 + Vector((0, -1.15, 0)), 182, 'stand', None, head=(-50, 0, 0), body=(-12, 0, 0), la=(30, 30), ra=(30, 30))
A.plant(c, 25, ME3 + Vector((0, -1.15, 0)), 182, 'stand', 'open', head=(-54, 0, 0), body=(-12, 0, 0), la=(20, 30), ra=(20, 30))
A.plant(c, 28, ME3 + Vector((0, -1.25, 0)), 182, 'stand', 'scream', head=(-58, 0, 0), body=(-16, 0, 0), la=(150, 30), ra=(150, 30), le=40, re=40)
A.plant(c, 41, ME3 + Vector((0, -1.3, 0)), 182, 'stand', None, head=(-60, 0, 0), body=(-16, 0, 0), la=(155, 30), ra=(155, 30), le=45, re=45)

# ---------------------------------------------------------------- breath puffs out of the nostrils (shove the snow + me)
s.frame_set(1)
def nose_world(f):
    s.frame_set(f); bpy.context.view_layer.update(); return head.matrix_world @ Vector((0, -0.8 * u, 0.12 * u))
# (no puff meshes: opaque puffs read as snowballs; the breath is the snow gust below + me shoved back)
# snow + glitter in the air, blown about by the breath
s.frame_set(1)
fe = B.empty('NearSnowE', tuple(ME3 + Vector((-1.0, -4.0, 3.0))))
near = W.snow('SnowNear15', n=600, size=(0.02, 0.05), half=6.0, clip_r=1e6, floor=-1e6, parent=fe, seed=15)
off = Vector((0, 0, 0))
for f in range(1, FRAMES + 1):
    blast = max(math.exp(-max(0, f - 12) / 2.0) if f >= 12 else 0, math.exp(-max(0, f - 19) / 2.0) if f >= 19 else 0)
    off += Vector((0.02, -0.05 - 0.6 * blast, -0.08 + 0.15 * blast)); W.snow_set(near, f, tuple(off), 1.0 + 3.0 * blast, f / 12 * 0.4)

# ---------------------------------------------------------------- lights: dark; warm wreck glow from below on the nose, cool moon kick
W.light('WreckGlow', tuple(K.rel(-3, 2, 6)), 1200, (1.0, 0.68, 0.4), 3.0)
up = K.spot('NoseUnder', tuple(ME3 + Vector((-6.0, -16.0, 4.0))), nose_world(16), 1.5e5, cone=26, color=(1.0, 0.7, 0.45), soft=1.5)   # warm Christmas glow from the wreck onto the nose
mk = K.spot('NoseMoon', (300.0, -300.0, 300.0), nose_world(16) + Vector((0, 50, 10)), 3e6, cone=14, soft=40)       # cool moon kick on the snout + nose sheen
W.face_light(ME3 + Vector((0, 0, 1.5)), ME3 + Vector((-2.0, -3.0, 1.2)), 25, 1.2)
s.frame_set(16); bpy.context.view_layer.update()
nl = K.spot('NoseKey', tuple(head.matrix_world @ Vector((-0.95 * u, -1.15 * u, 0.25 * u))), head.matrix_world @ Vector((0, -0.62 * u, 0.15 * u)),
            7e6, cone=38, color=(1.0, 0.74, 0.5), soft=40, blend=0.9)     # warm glow off the wreck's lights, follows the head
hl = BT.area('NoseSheen', tuple(nose_world(16) + Vector((70.0, -60.0, 60.0))), 2.2e5, 120.0, (0.75, 0.84, 1.0)); hl.data.shape = 'DISK'; T.aim(hl, nose_world(16))
hl.visible_diffuse = False                         # sheen only: a big soft reflection on the wet nose, no light on the set
mw = nl.matrix_world.copy(); nl.parent = head; nl.matrix_parent_inverse = head.matrix_world.inverted(); s.frame_set(1)

# ---------------------------------------------------------------- camera: low behind me looking up at the nose; then INTO the mouth
cam = B.cam(tuple(CAM0), tuple(ME3 + Vector((0, 40, 70))), lens=20, focus=40.0, fstop=2.8)
cam.data.clip_end = 60000; cam.data.clip_start = 0.02
def hw(f, p):
    s.frame_set(f); bpy.context.view_layer.update(); return head.matrix_world @ Vector(p)
NOSE = (0, -0.75 * u, 0.16 * u)
MEH = ME3 + Vector((0, 0, 1.5))
def frame_look(f, k=0.62):
    n = hw(f, (0, -0.62 * u, 0.2 * u)); return n.lerp(MEH, 1.0 - k)          # aim at the muzzle centre (nose + eyes), me at the bottom
def low_look(f, pos, lens, yme=0.09):
    """Look point: yawed at the muzzle, pitched so my head sits at frame height yme (tiny me at the bottom)."""
    m = hw(f, (0, -0.62 * u, 0.2 * u)); d = m - pos; yaw = math.atan2(d.y, d.x)
    em = math.atan2(MEH.z - pos.z, (MEH - pos).xy.length); pitch = em + math.atan((0.5 - yme) * 2 * 18.0 / lens)
    return pos + Vector((math.cos(yaw) * math.cos(pitch), math.sin(yaw) * math.cos(pitch), math.sin(pitch))) * 50.0
for f, dp, lens in ((1, (0, 0, 0), 18), (10, (0.1, 0.8, 0.2), 19), (20, (0.15, 1.8, 0.4), 21), (25, (0.2, 2.2, 0.5), 22)):
    pos = CAM0 + Vector(dp); T.cam_key(cam, f, pos, low_look(f, pos, lens), lens=lens, focus=(hw(f, NOSE) - pos).length)
MOUTH_IN = (0, -0.58 * u, -0.12 * u); THROAT = (0, -0.36 * u, -0.16 * u)
def above(p, h=1.0): return Vector((p.x, p.y, max(p.z, Z0 + h)))
A25 = CAM0 + Vector((0.2, 2.2, 0.5))
p28 = A25 + Vector((0, 0.2, 0.2)); T.cam_key(cam, 28, p28, hw(28, MOUTH_IN), lens=20, focus=(hw(28, MOUTH_IN) - p28).length)
p31 = A25 + Vector((0, 0.6, 0.6)); T.cam_key(cam, 31, p31, hw(31, MOUTH_IN), lens=19, focus=(hw(31, MOUTH_IN) - p31).length)
p34 = above(A25.lerp(hw(34, MOUTH_IN), 0.4), 2.0); T.cam_key(cam, 34, p34, hw(34, THROAT), lens=18, focus=(hw(34, MOUTH_IN) - p34).length)
p37 = A25.lerp(hw(37, MOUTH_IN), 0.88); T.cam_key(cam, 37, p37, hw(37, THROAT), lens=18, focus=(hw(37, THROAT) - p37).length)
p39 = hw(39, (0, -0.47 * u, -0.13 * u)); T.cam_key(cam, 39, p39, hw(39, THROAT), lens=18, focus=8.0)
mo = K.spot('MouthUp', tuple(ME3 + Vector((-5.0, -3.0, 3.0))), hw(31, MOUTH_IN), 1.4e6, cone=34, color=(1.0, 0.7, 0.45), soft=3.0)   # Christmas glow up into the jaws
def key_energy(lt, pts):
    e0 = lt.data.energy
    for f, k in pts: lt.data.energy = e0 * k; lt.data.keyframe_insert('energy', frame=f)
key_energy(nl, ((1, 0.15), (6, 0.5), (10, 1.0), (31, 1.0), (34, 0.3), (36, 0.0)))     # the head comes down INTO the glow; jaws close it off
key_energy(mo, ((1, 0.0), (25, 0.0), (28, 1.0), (32, 1.0), (34, 0.25), (36, 0.0)))
K.black_card(cam, 38)  # 38: f38 pokes into the tongue (pink flash)
B.finish()
B.shake(cam, 1, 24, amp=0.004, freq=3.0, seed=2)
B.shake(cam, 12, 16, amp=0.012, freq=7.0, seed=4); B.shake(cam, 26, 32, amp=0.015, freq=7.0, seed=6)
A.lean_paths(s)
if os.environ.get('DRY'):
    K.report(s, cam, dict(me=lambda: c.neck.matrix_world.translation, nose=lambda: head.matrix_world @ Vector(NOSE),
                          mouth=lambda: head.matrix_world @ Vector(MOUTH_IN), eye=lambda: bpy.data.objects['bigdog_glint1'].matrix_world.translation),
             (1, 10, 20, 26, 30, 34, 37, 39))
    for f in (1, 10, 20, 30):
        s.frame_set(f); print('nose z above floor', f, round((head.matrix_world @ Vector(NOSE)).z - Z0, 1), 'cam', tuple(round(x, 1) for x in cam.matrix_world.translation - ME3))
    sys.exit()
A.render_block(s, mode, KEYF, __file__)
