"""SHOT 14 (52.86-55.13 s, F27): Then the floor started shaking again.
usage: /opt/bpy/bin/python shot14.py -- a|b|c|anim|<frame> [pct] [spp]
Carpet level in the clearing, darker. Me in the near focus facing us (still looking up at the kid behind the camera, 'open').
THUD (f8): the tufts tremble, the town wreckage hops, the camera jolts; I flinch ('shock'), look over my shoulder (f10) and turn
round (f13, 'worried'); the townies turn too. THUD (f16), THUD (f22) closer + bigger. Rack focus f10-20 from me to the dark far end:
under the giant desk, against the moonlit window, a HUGE shape walks toward us: the giant dog's head over the carpet 'forest', its
eyes catching the light, each front paw landing on a thud."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import kit_q4 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 27; KEYF = dict(a=1, b=12, c=24)
rad = math.radians
Z0 = K.Z0
ME2 = K.ME + Vector((0.18, 0.75, 0))            # where shot 13 left me
THUDS = (8, 16, 22)
CAM0 = ME2 + Vector((-0.15, -2.8, 0.95))

s = W.setup('room', spp=spp, pct=pct)
S = K.floor_set(keep=[(CAM0.x, CAM0.y, 8.0), (K.rel(7, 24).x, K.rel(7, 24).y, 1.6), (K.rel(-2, 27).x, K.rel(-2, 27).y, 1.6)])

# ---------------------------------------------------------------- the giant dog walking in out of the dark (behind the desk)
d = W.dog('bigdog', 600, coat='#4a4038', harness=False); K.bigdog_extras(d); u = d['u']
dog = d['root']
T.anim_setup(FRAMES)
P0, P1 = Vector((300.0, 1180.0, Z0)), Vector((265.0, 850.0, Z0))
def dog_at(f):
    t = (f - 1) / (FRAMES - 1); return P0.lerp(P1, t)
# stalking: head low, body swaying, a front paw lands on each thud
legs = d['legs']
key_frames = [1, 4, 8, 12, 16, 19, 22, 25, 27]
for i, f in enumerate(key_frames):
    dog.location = dog_at(f); dog.rotation_euler = (0, 0, rad(4 * math.sin(f * 0.4)))
    dog.keyframe_insert('location', frame=f); dog.keyframe_insert('rotation_euler', frame=f)
    ph = math.sin((f - 8) / 8.0 * math.pi)                     # +1 = right front leg forward
    for k, hp in legs.items():
        front = k < 2; sx = -1 if k % 2 == 0 else 1
        sw = (ph if (sx > 0) == front else -ph) * (22 if front else 16)
        hp.rotation_euler = (rad(sw), 0, 0); hp.keyframe_insert('rotation_euler', frame=f)
    land = min(abs(f - th) for th in THUDS)
    d['body'].location = (0, 0, 1.0 * u - (8.0 if land == 0 else 0.0)); d['body'].keyframe_insert('location', frame=f)
    d['body'].rotation_euler = (rad(3), rad(2.5 * ph), 0); d['body'].keyframe_insert('rotation_euler', frame=f)
    d['head'].rotation_euler = (rad(14 + (3 if land == 0 else 0)), rad(-3 * ph), rad(4 * math.sin(f * 0.3))); d['head'].keyframe_insert('rotation_euler', frame=f)
    d['tail'].rotation_euler = (rad(-25), 0, rad(10 * ph)); d['tail'].keyframe_insert('rotation_euler', frame=f)
for sx in (-1, 1):
    e = bpy.data.objects[f'bigdog.ear{sx}']; e.rotation_euler = (rad(-10), sx * rad(14), 0)

# ---------------------------------------------------------------- me + townies
c = W.me()
A.plant(c, 1, ME2, 6, 'stand', 'open', head=(-34, -2, 0), body=(-8, 0, 0), la=(12, 20), ra=(12, 20))
A.plant(c, 7, ME2, 6, 'stand', None, head=(-36, 2, 0), body=(-9, 0, 0), la=(10, 18), ra=(10, 18))
A.plant(c, 8, ME2, 6, 'stand', 'shock', head=(-10, 0, 0), body=(10, 0, 0), la=(40, 50), ra=(40, 50), lk=25, rk=25, ll=(18, 6), rl=(18, 6))   # THUD: flinch
A.plant(c, 10, ME2, 0, 'stand', 'worried', head=(-4, 75, 0), body=(4, -10, 0), la=(25, 40), ra=(25, 40), lk=10, rk=10, ll=(6, 6), rl=(6, 6))  # looks over my shoulder
A.plant(c, 13, ME2 + Vector((0.05, 0.05, 0)), 120, 'stand', None, head=(-6, 40, 0), body=(0, 0, 0), la=(20, 30), ra=(20, 30))
A.plant(c, 15, ME2 + Vector((0.05, 0.08, 0)), 178, 'stand', None, head=(-12, 0, 0), body=(-4, 0, 0), la=(15, 25), ra=(15, 25))
A.plant(c, 16, ME2 + Vector((0.05, 0.08, 0)), 178, 'stand', None, head=(-4, 0, 0), body=(8, 0, 0), la=(40, 45), ra=(40, 45), lk=20, rk=20, ll=(14, 6), rl=(14, 6))
A.plant(c, 19, ME2 + Vector((0.05, 0.04, 0)), 180, 'stand', None, head=(-14, 0, 0), body=(-6, 0, 0), la=(25, 35), ra=(25, 35), ll=(-20, 4), lk=10)
A.plant(c, 22, ME2 + Vector((0.08, -0.1, 0)), 182, 'stand', None, head=(-8, 0, 0), body=(6, 0, 0), la=(50, 45), ra=(50, 45), lk=24, rk=24, ll=(10, 6), rl=(18, 6))  # THUD 3: steps back
A.plant(c, 27, ME2 + Vector((0.1, -0.22, 0)), 182, 'stand', None, head=(-16, 0, 0), body=(-6, 0, 0), la=(30, 40), ra=(30, 40), rl=(-18, 4), rk=12)
t1 = W.townie(1, 'tUp'); P1t = K.rel(7.0, 24.0)
A.plant(t1, 1, P1t, 16, 'stand', 'open', ground=Z0, head=(-40, -6, 0), body=(-8, 0, 0), la=(30, 40), ra=(30, 40))
A.plant(t1, 8, P1t, 16, 'stand', 'shock', ground=Z0, head=(-6, 0, 0), body=(10, 0, 0), la=(60, 50), ra=(60, 50), lk=20, rk=20, ll=(14, 4), rl=(14, 4))
A.plant(t1, 12, P1t, 100, 'stand', 'worried', ground=Z0, head=(-6, 30, 0), la=(30, 30), ra=(30, 30))
A.plant(t1, 15, P1t, 170, 'stand', None, ground=Z0, head=(-12, 0, 0), la=(30, 30), ra=(30, 30))
A.plant(t1, 22, P1t, 172, 'stand', 'scream', ground=Z0, head=(-14, 0, 0), body=(8, 0, 0), la=(60, 40), ra=(60, 40), lk=20, rk=20, ll=(12, 4), rl=(12, 4))
A.plant(t1, 27, P1t, 172, 'stand', None, ground=Z0, head=(-16, 0, 0), body=(-4, 0, 0), la=(40, 40), ra=(40, 40))
t2 = W.townie(4, 'tPoint'); P2t = K.rel(-2.0, 27.0)
A.plant(t2, 1, P2t, -18, 'stand', 'open', ground=Z0, head=(-46, 4, 0), body=(-8, 0, 0))
A.plant(t2, 8, P2t, -18, 'stand', 'shock', ground=Z0, head=(-8, 0, 0), body=(12, 0, 0), la=(50, 50), ra=(50, 50), lk=24, rk=24, ll=(14, 4), rl=(14, 4))
A.plant(t2, 11, P2t, -60, 'stand', 'worried', ground=Z0, head=(-4, -40, 0))
A.plant(t2, 14, P2t, -150, 'stand', None, ground=Z0, head=(-10, 0, 0))
A.plant(t2, 17, P2t, -160, 'point', None, ground=Z0, ra=(95, 4), re=0, head=(-14, 0, 0))
A.plant(t2, 27, P2t, -162, 'point', 'scream', ground=Z0, ra=(98, 4), re=0, head=(-16, 0, 0), body=(-6, 0, 0))

# ---------------------------------------------------------------- the floor shakes: wreckage hops, tufts tremble
hop = [v for k, v in S.items() if k.startswith('dh') or k in ('tree', 'lamp', 'top')] + [bpy.data.objects[f'DXTree_gift{k}'] for k in range(7)]
for i, o in enumerate(hop):
    z0 = o.location.z; r0 = tuple(o.rotation_euler)
    for th, amp in zip(THUDS, (0.35, 0.6, 0.9)):
        h = amp * (1.0 + 0.4 * ((i * 7) % 3)) * (2.5 if 'gift' in o.name else 1.0)
        A.key_obj(o, th - 1, loc=(o.location.x, o.location.y, z0)); o.rotation_euler = r0; o.keyframe_insert('rotation_euler', frame=th - 1)
        o.location.z = z0 + h; o.rotation_euler = (r0[0] + 0.03 * h * (1 if i % 2 else -1), r0[1], r0[2] + 0.02 * h); o.keyframe_insert('location', frame=th + 1); o.keyframe_insert('rotation_euler', frame=th + 1)
        o.location.z = z0; o.rotation_euler = r0; o.keyframe_insert('location', frame=th + 3); o.keyframe_insert('rotation_euler', frame=th + 3)
for o in S['shards']:
    for th in THUDS:
        r0 = tuple(o.rotation_euler); o.keyframe_insert('rotation_euler', frame=th)
        o.rotation_euler = (r0[0] + 0.12, r0[1] - 0.08, r0[2]); o.keyframe_insert('rotation_euler', frame=th + 1)
        o.rotation_euler = r0; o.keyframe_insert('rotation_euler', frame=th + 3)
for o in (S['stand'], S['flat']):
    K.tuft_set(o, 1, 0.04, 0.0)
    for th, amp in zip(THUDS, (0.35, 0.5, 0.7)):
        K.tuft_set(o, th - 1, 0.04); K.tuft_set(o, th, amp); K.tuft_set(o, th + 3, amp * 0.3)
    K.tuft_set(o, FRAMES, 0.08, FRAMES / 12.0 * 6.0)
    for fc in B._fcurves(o.modifiers['GN'].node_group.animation_data.action):
        if 'Time' in fc.data_path:
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
# dust / glitter kicked up off the carpet on each thud
dust = W.snow('Dust14', n=500, size=(0.012, 0.03), half=6.0, clip_r=1e6, floor=-1e6, parent=B.empty('DustE', tuple(ME2 + Vector((-0.3, 1.5, 1.6)))), seed=21)
off = Vector((0, 0, 0))
for f in range(1, FRAMES + 1):
    land = min([f - th for th in THUDS if f >= th] or [99])
    off += Vector((0.0, 0.0, (0.25 * math.exp(-land / 2.0) if land < 99 else 0.0) - 0.03))
    W.snow_set(dust, f, tuple(off), 0.8 + (1.5 if land < 4 else 0.0), f / 12 * 0.5)

# ---------------------------------------------------------------- lights: darker; moon pool behind the dog (silhouette), warm wreck glow on us
W.light('WreckGlow', tuple(K.rel(-3, 2, 5)), 3500, (1.0, 0.7, 0.42), 3.0)
W.face_light(ME2 + Vector((0, 0, 1.4)), ME2 + Vector((-2.5, -2.0, 2.2)), 40, 1.5)
rim = K.spot('DogRim', (330.0, 1290.0, 260.0), (275.0, 900.0, -150.0), 4.5e7, cone=24, soft=40)        # moon from behind: rims ears + back
pool = K.spot('MoonPool', (420.0, 1250.0, 500.0), (300.0, 1050.0, Z0), 1.2e7, cone=30, soft=60)          # a moonlight pool on the floor behind it

# ---------------------------------------------------------------- camera: low, rack focus me -> the shape; jolts on the thuds
LOOK = Vector((215.0, 900.0, -230.0))
cam = B.cam(tuple(CAM0), tuple(LOOK), lens=32, focus=2.8, fstop=1.8)
cam.data.clip_end = 60000
T.cam_key(cam, 1, CAM0, LOOK, lens=32, focus=2.8, fstop=1.8)
T.cam_key(cam, 8, CAM0 + Vector((0.02, 0.06, 0.0)), LOOK, lens=33, focus=2.8, fstop=1.8)
T.cam_key(cam, 10, CAM0 + Vector((0.03, 0.08, 0.0)), LOOK + Vector((0, 0, 5)), lens=33.5, focus=2.9, fstop=1.8)
T.cam_key(cam, 20, CAM0 + Vector((0.06, 0.25, -0.05)), LOOK + Vector((10, 0, 15)), lens=35, focus=1150.0, fstop=1.8)
T.cam_key(cam, 27, CAM0 + Vector((0.08, 0.35, -0.08)), LOOK + Vector((12, 0, 20)), lens=37, focus=1100.0, fstop=1.8)
B.finish()
for th, amp in zip(THUDS, (0.012, 0.018, 0.026)):
    B.shake(cam, th, min(FRAMES, th + 4), amp=amp, freq=8.0, seed=th)
A.lean_paths(s)
if os.environ.get('DRY'):
    K.report(s, cam, dict(me=lambda: c.neck.matrix_world.translation, doghead=lambda: d['head'].matrix_world.translation,
                          eye=lambda: bpy.data.objects['bigdog_glint1'].matrix_world.translation, t1=lambda: t1.neck.matrix_world.translation,
                          t2=lambda: t2.neck.matrix_world.translation, stump=lambda: Vector(S['stump'].location) + Vector((0, 0, 11))), (1, 8, 14, 20, 27))
    sys.exit()
A.render_block(s, mode, KEYF, __file__)
