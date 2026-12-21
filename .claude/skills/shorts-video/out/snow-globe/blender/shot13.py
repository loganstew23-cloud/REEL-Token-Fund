"""SHOT 13 (48.73-52.86 s, F50): Above us, a giant kid was holding what was left of our sky.
usage: /opt/bpy/bin/python shot13.py -- a|b|c|anim|<frame> [pct] [spp]
WORM'S-EYE. Night bedroom floor, the flattened clearing in the giant carpet where the town landed (debris around). Me (back to us,
3/4) looks UP on "Above us" (f4), steps back twice (f8-14), freezes ('shock' on "giant kid"); a townie gets up off the carpet, another
points up. Camera at carpet level behind me TILTS UP slowly (f1-35) along the kneeling giant kid: knees, pyjamas, arms, the broken
globe BASE (jagged glass rim, one tall shard) in both hands; he looks down at it ('frown' -> 'worried'). On "what was left of our sky"
(f30-44) he turns the base toward us: clumps of snow pour out and fall 500 m to the carpet; big flakes drift past the lens (f36-50)
and I hold out a hand to catch one."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import kit_q4 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 50; KEYF = dict(a=1, b=24, c=46)
rad = math.radians
ME, Z0 = K.ME, K.Z0

s = W.setup('room', spp=spp, pct=pct)
S = K.floor_set(keep=[(ME.x + 0.6, ME.y + 4.0, 8.0), (K.rel(0.5, 8).x, K.rel(0.5, 8).y, 1.6), (K.rel(6.5, 9).x, K.rel(6.5, 9).y, 1.2)])

# ---------------------------------------------------------------- the giant kid + the broken base
kid = W.giant_kid(); U = kid.U
base = K.broken_base()
piv = B.empty('BasePivot', (0, 0, 0))
base.parent = piv; base.location = (0, 0, -14.0 * K.BASE_S)
BC = Vector((K.KID.x, K.KID.y + 0.95 * U, Z0 + 1.38 * U))          # grip centre over his lap
SIDE = (W.RG0 + 4.0) * K.BASE_S + 0.3 * U
piv.location = BC
T.anim_setup(FRAMES)
mL, mR, KD = K.kid_pose(kid, 1, BC, SIDE, expr='frown', head=(30, 0, 0))
for f, hd, ex in ((14, (31, -3, 2), None), (26, (29, 4, -2), None), (34, (35, 0, 0), 'worried'), (44, (38, 2, 3), None), (50, (37, 0, 2), None)):
    K.kid_key(kid, f, KD, head=hd, expr=ex)
print('kid hand miss', round(mL, 1), round(mR, 1))
# base turns toward us (about the axis through both hands): anticipation, the turn, settle
for f, ax, az in ((1, -22, 0), (28, -24, 0), (31, -14, 0), (38, -82, 6), (43, -104, 4), (50, -98, 0)):
    A.key_obj(piv, f, rot=(ax, 0, az))

# ---------------------------------------------------------------- me + townies
c = W.me()
A.plant(c, 1, ME, 0, 'idle', 'worried', head=(8, 20, 0))
A.plant(c, 3, ME, 0, 'idle', None, head=(12, 6, 0), body=(4, 0, 0))                 # anticipation: dips
A.plant(c, 5, ME, 0, 'stand', 'open', head=(-40, 0, 0), body=(-8, 0, 0), la=(10, 20), ra=(10, 20))   # "Above us": snaps up
A.plant(c, 8, ME + Vector((0.1, 0.32, 0)), 4, 'stand', None, head=(-42, 0, 0), body=(-10, 0, 0), ll=(-22, 4), rl=(12, 4), lk=20, la=(25, 30), ra=(20, 30))
A.plant(c, 11, ME + Vector((0.15, 0.62, 0)), 6, 'stand', None, head=(-44, 3, 0), body=(-11, 0, 0), ll=(12, 4), rl=(-22, 4), rk=20, la=(30, 35), ra=(30, 35))
A.plant(c, 14, ME + Vector((0.18, 0.75, 0)), 6, 'stand', None, head=(-46, 2, 0), body=(-12, 0, 0), la=(18, 28), ra=(18, 28))
A.plant(c, 22, ME + Vector((0.18, 0.75, 0)), 6, 'stand', 'shock', head=(-50, -3, 0), body=(-13, 0, 0), la=(14, 24), ra=(14, 24))
A.plant(c, 32, ME + Vector((0.18, 0.75, 0)), 6, 'stand', None, head=(-52, 2, 0), body=(-13, 0, 0), la=(10, 22), ra=(10, 22))
A.plant(c, 36, ME + Vector((0.18, 0.75, 0)), 6, 'stand', 'worried', head=(-50, 0, 0), body=(-12, 0, 0), la=(10, 20), ra=(30, 25), re=40)
A.plant(c, 41, ME + Vector((0.18, 0.75, 0)), 6, 'stand', None, head=(-44, -8, 0), body=(-10, 0, 0), la=(10, 20), ra=(75, 20, -60), re=35)   # hand out: catching
A.plant(c, 50, ME + Vector((0.18, 0.75, 0)), 6, 'stand', 'open', head=(-40, -10, 0), body=(-9, 0, 0), la=(10, 20), ra=(78, 22, -60), re=32)
# townie getting up off the carpet (crawl -> kneel -> stand, looks up)
t1 = W.townie(1, 'tUp'); P1 = K.rel(0.5, 8)
A.plant(t1, 1, P1, 30, 'crawl_a', 'worried', ground=Z0)
A.plant(t1, 6, P1, 30, 'crawl_b', None, ground=Z0)
A.plant(t1, 11, P1, 30, 'duck', None, ground=Z0, lift=-0.05 * t1.h, head=(-20, 0, 0))
A.plant(t1, 16, P1, 20, 'stand', 'open', ground=Z0, head=(-40, 0, 0), body=(-6, 0, 0))
A.plant(t1, 50, P1, 16, 'stand', None, ground=Z0, head=(-44, -6, 0), body=(-8, 0, 0), la=(30, 40), ra=(30, 40))
# townie pointing up at the kid
t2 = W.townie(4, 'tPoint'); P2 = K.rel(6.5, 9)
A.plant(t2, 1, P2, -20, 'stand', 'shock', ground=Z0, head=(-30, 0, 0))
A.plant(t2, 18, P2, -20, 'point', None, ground=Z0, ra=(150, 5), re=0, head=(-45, 0, 0), body=(-6, 0, 0))
A.plant(t2, 22, P2, -20, 'point', 'scream', ground=Z0, ra=(160, 8), re=0, head=(-48, 0, 0), body=(-8, 0, 0))
A.plant(t2, 50, P2, -18, 'point', None, ground=Z0, ra=(155, 8), re=0, head=(-50, 4, 0), body=(-8, 0, 0))

# ---------------------------------------------------------------- snow tipped out of the base + flakes past the lens
def pour(f):
    s.frame_set(f); bpy.context.view_layer.update()
    return piv.matrix_world @ Vector((0, 50.0 * K.BASE_S, 14.0 * K.BASE_S))       # the rim edge that tips toward us
s.frame_set(1)
clumps = K.clump_fall('Clump', pour, 34, FRAMES, n=110, seed=5, spread=60, size=(1.6, 4.5), g=6.0)
s.frame_set(1)
CAMC = ME + Vector((0.6, 3.1, 1.2))
fe = B.empty('NearSnowE', tuple(CAMC))
near = W.snow('SnowNear13', n=700, size=(0.018, 0.045), half=4.0, clip_r=1e6, floor=-1e6, parent=fe, seed=13)
off = Vector((0, 0, 0))
for f in range(1, FRAMES + 1):
    off += Vector((0.05, -0.04, -0.12)); W.snow_set(near, f, tuple(off), 1.2, f / 12 * 0.4)
B.show(near, 1, False); B.show(near, 37, True)

# ---------------------------------------------------------------- lights: warm practicals from the wreck, cool moon kick on the kid
W.light('WreckGlow', tuple(K.rel(-8, 2, 6)), 2500, (1.0, 0.7, 0.42), 3.0)
W.light('WreckGlow2', tuple(K.rel(10, -4, 8)), 1500, (1.0, 0.75, 0.5), 3.0)
kk = BT.area('KidMoon', (520.0, -420.0, 900.0), 2.6e7, 500.0, (0.6, 0.72, 1.0)); T.aim(kk, (0.0, -820.0, 200.0))
ugd = bpy.data.lights.new('WreckUpGlow', 'SPOT'); ugd.energy = 2.2e7 * T.gain(); ugd.color = (1.0, 0.62, 0.36); ugd.spot_size = rad(26); ugd.spot_blend = 0.8; ugd.shadow_soft_size = 30
ug = bpy.data.objects.new('WreckUpGlow', ugd); T.link(ug); ug.location = tuple(K.rel(0, -40, 1)); T.aim(ug, (0.0, -640.0, 80.0))   # Christmas-light glow from the wreck, up onto the base + his chin
kf = BT.area('KidLampFill', (-500.0, -250.0, 100.0), 1.2e7, 400.0, (1.0, 0.72, 0.45)); T.aim(kf, (0.0, -700.0, 150.0))

# ---------------------------------------------------------------- camera: worm's-eye behind me, slow tilt up the giant
cam = B.cam(tuple(ME + Vector((0.4, 2.6, 0.45))), (ME.x - 2, ME.y - 300, Z0 + 55), lens=18, focus=2.6, fstop=2.8)
cam.data.clip_end = 60000; cam.data.clip_start = 0.05
CK = [(1,  (0.4, 2.6, 0.45), (0, -300, 55),   18, 2.6),
      (8,  (0.45, 2.7, 0.43), (0, -360, 120),  18, 3.0),
      (16, (0.5, 2.85, 0.40), (-2, -420, 260),  17.5, 300.0),
      (24, (0.55, 3.0, 0.36), (-3, -470, 400), 17, 560.0),
      (32, (0.6, 3.1, 0.33), (-3, -480, 520), 16.5, 600.0),
      (40, (0.65, 3.2, 0.31), (-2, -470, 560), 16, 600.0),
      (50, (0.7, 3.3, 0.30), (-2, -460, 570), 16, 600.0)]
for f, lo, lk, lens, fo in CK:
    T.cam_key(cam, f, ME + Vector(lo) + Vector((0, 0, 0.45)), Vector((ME.x + lk[0], ME.y + lk[1], Z0 + lk[2])), lens=lens, focus=fo, fstop=2.8)
for f, rl in ((1, -4), (8, -3), (16, -1), (24, 1), (32, 2.5), (40, 3), (50, 3.5)):
    s.frame_set(f); K.cam_roll(cam, f, rl)

# tufts sway a little in the draft of the falling snow
for o in (S['stand'], S['flat']):
    K.tuft_set(o, 1, 0.05, 0.0); K.tuft_set(o, FRAMES, 0.12, 2.0)
B.finish()
A.linear(clumps)
A.lean_paths(s)
if os.environ.get('DRY'):
    K.report(s, cam, dict(me=lambda: c.neck.matrix_world.translation, kidface=lambda: kid.neck.matrix_world @ Vector((0, -kid.hr, 0.7 * U)),
                          knee=lambda: kid.kn['L'].matrix_world.translation, base=lambda: piv.matrix_world.translation,
                          handL=lambda: kid.hand_world('L'), t1=lambda: t1.neck.matrix_world.translation), (1, 12, 24, 35, 46))
    if os.environ.get('RAY'):
        f = int(os.environ['RAY']); s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        from bpy_extras.view3d_utils import region_2d_to_vector_3d
        fr = cam.data.view_frame(scene=s); mw = cam.matrix_world
        for u, v in ((0.1, 0.12), (0.15, 0.2), (0.5, 0.45), (0.65, 0.25), (0.9, 0.9)):
            p = fr[2].lerp(fr[1], u).lerp(fr[3].lerp(fr[0], u), v)   # bottom-left..top-right
            d = (mw @ p - mw.translation).normalized()
            hit = s.ray_cast(dg, mw.translation, d)
            print('RAY', u, v, hit[0], hit[4].name if hit[0] else None, round((hit[1] - mw.translation).length, 1) if hit[0] else None)
    sys.exit()
A.render_block(s, mode, KEYF, __file__)
