"""SHOT 03 (7.47-10.10 s): Mom makes my pancakes in a wheelbarrow now.
usage: /opt/bpy/bin/python shot03.py -- a|b|c|anim|<frame> [pct] [spp]
BACK YARD, DAY. I (12 m) sit on the back lawn, knees up, facing the house. "Mom makes my pancakes": Mom pushes the green
wheelbarrow with a 16-pancake tower (butter, syrup) across the lawn to my right foot, head down, puffing ('tired'), stops and
straightens, wiping her brow. I lean down, and on "wheelbarrow" (f20) pinch the WHOLE tower off the tray between finger and thumb,
lift it to my mouth (f20-25), one bite (top pancakes gone, f26), chew, 'chill'. Camera: low by the back wall, tracking Mom side-on (she was hiding the wheelbarrow from straight behind), then tilts
up with the pancakes to my face."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world2 as W2
import bpy
from mathutils import Vector, Matrix
W = W2.W; T, B = W2.T, W2.B
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # world2 puts Part 1's folder (its own kit_q1) first
import kit_q1 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 32; KEYF = dict(a=8, b=20, c=27)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.sky()
H = W.town(detail=1.0, downtown_on=False, school_on=False, houses=True, cars=False, x0=-40, x1=40)
W2.mountains(); K.hide_breather_eyes(); K.far_ground()
K.fix_lamps(); K.clear_backyard(); K.back_door()

me = W2.giant(12); U = me.U
mom = W.mom()
wb = W2.wheelbarrow('wb', (0, 0, 0), 0)
pc = W2.pancakes('pc', 16, None, 0.0)
T.anim_setup(FRAMES)

SEAT = (0.4, 37.4, 0.0)
LEGS = dict(ll=(118, 22), rl=(118, 22), lk=100, rk=100)
def sit(f, expr=None, **over):
    d = dict(LEGS, la=(10, 14), ra=(10, 14), le=30, re=30); d.update(over)
    me.sit_at(SEAT, 0, 'sit', f, expr, **d)

# ---- solve the arm poses first: pinch point beside my right foot, then the bite point at my mouth
TRAY_Z = 0.38 + 0.03                         # tray floor (wheelbarrow local)
TOP = pc['top']                             # tower height
PT = (0, -0.62, -0.98)                      # front of my fist (elbow space, U): the tower is held here
P_BODY = dict(LEGS, body=(26, -8, -4), head=(30, -14, 0), la=(30, 20), le=40)
me.sit_at(SEAT, 0, 'sit', **P_BODY); bpy.context.view_layer.update()
PIN_T = Vector((-4.2, 33.2, TRAY_Z + TOP * 0.5))
miss, PRA, PRE = K.solve_arm(me, 'R', PT, PIN_T, P_BODY)
PINCH = dict(P_BODY, ra=PRA, re=PRE); print('PINCH miss', round(miss, 3), PRA, PRE)
PIN_T = me.el['R'].matrix_world @ (Vector(PT) * U)           # snap the stop to where the fist really is (no gap)
print('PIN_T', PIN_T, 'tray z wants', TRAY_Z + TOP * 0.5)
L_BODY = dict(LEGS, body=(4, -4, 0), head=(4, -6, 0), la=(15, 16), le=36)
me.sit_at(SEAT, 0, 'sit', **L_BODY); bpy.context.view_layer.update()
MOUTH = me.neck.matrix_world @ Vector((0, -me.hr, 0.42 * U))
BITE_T = MOUTH + Vector((-0.35, -0.75, -TOP * 0.5 + 0.12))
miss, LRA, LRE = K.solve_arm(me, 'R', PT, BITE_T, L_BODY)
LIFT = dict(L_BODY, ra=LRA, re=LRE); print('LIFT miss', round(miss, 3), LRA, LRE)
RZ = -112.0                                 # travel direction (wheel first), from the east
R = Matrix.Rotation(rad(RZ), 3, 'Z')
STOP = Vector((PIN_T.x, PIN_T.y, 0)) - R @ Vector((0, -0.05, 0))
HANDLE = 1.75                               # Mom stands this far behind the root (local +Y)
START = STOP + R @ Vector((0, 4.6, 0))

# ---------------------------------------------------------------- wheelbarrow + Mom pushing
for f, t in ((1, 0.0), (12, 1.0), (13, 1.0)):
    wb.location = START.lerp(STOP, t); wb.rotation_euler = (0, 0, rad(RZ)); wb.keyframe_insert('location', frame=f)
    wb.keyframe_insert('rotation_euler', frame=f)
wb.rotation_euler.x = rad(-3); wb.keyframe_insert('rotation_euler', frame=12)       # handles dip as it stops
wb.rotation_euler.x = rad(0); wb.keyframe_insert('rotation_euler', frame=14)
PUSH = dict(la=(52, 4), ra=(52, 4), le=12, re=12, body=(22, 0, 0), head=(18, 0, 0))
def mom_at(t): return START.lerp(STOP, t) + R @ Vector((0, HANDLE, 0))
K.walk(mom, 1, 12, mom_at(0.0), mom_at(1.0), period=6, rot_z=RZ, sw=26, over=PUSH, up=0.02)
mom.face(1, 'tired')
MP = mom_at(1.0)
K.plant(mom, 14, MP, RZ, 'stand', None, la=(40, 4), ra=(40, 4), le=20, re=20, body=(10, 0, 0), head=(4, 0, 0))
K.plant(mom, 17, MP + R @ Vector((0, 0.15, 0)), RZ + 20, 'stand', 'happy', la=(0, 6), ra=(120, -20, 0), re=120, head=(-14, 10, -6))   # wipes her brow
K.plant(mom, 21, MP + R @ Vector((0, 0.35, 0)), RZ + 40, 'stand', 'open', la=(10, 25), ra=(10, 25), le=40, re=40, head=(-40, 0, 0), body=(-8, 0, 0))
K.plant(mom, 26, MP + R @ Vector((0, 0.4, 0)), RZ + 40, 'stand', 'shock', la=(20, 40), ra=(20, 40), le=70, re=70, head=(-46, 0, 0), body=(-10, 0, 0))
K.plant(mom, FRAMES, MP + R @ Vector((0, 0.4, 0)), RZ + 40, 'stand', None, la=(20, 40), ra=(20, 40), le=70, re=70, head=(-44, 0, 3), body=(-10, 0, 0))

# ---------------------------------------------------------------- me
sit(1, 'chill', head=(18, -12, 0))
sit(8, None, head=(22, -16, 2))
sit(12, None, head=(26, -18, 0))
def mix(A, Bd, t):
    out = {}
    for k in A:
        va, vb = A[k], Bd.get(k, A[k])
        out[k] = tuple(x + (y - x) * t for x, y in zip(va, vb)) if isinstance(va, tuple) else va + (vb - va) * t
    return out
sit(15, None, **mix(PINCH, dict(PINCH, ra=(PRA[0] - 25, PRA[1], 0), re=PRE + 30, body=(16, -4, -2)), 1.0))     # anticipation
sit(18, None, **dict(PINCH, ra=(PRA[0] - 6, PRA[1], 0)))
sit(20, None, **PINCH)                                                                                # "wheelbarrow": pinch
sit(22, None, **mix(PINCH, LIFT, 0.55))
sit(24, 'open', **LIFT)
sit(26, 'flat', **dict(LIFT, head=(0, -6, 0)))                                                       # BITE
sit(28, 'smirk', **dict(LIFT, ra=(LRA[0] - 8, LRA[1], 0), head=(-2, -6, 4)))
sit(30, 'flat', **dict(LIFT, ra=(LRA[0] - 10, LRA[1], 0), head=(0, -6, 2)))
sit(FRAMES, 'chill', **dict(LIFT, ra=(LRA[0] - 11, LRA[1], 0), head=(-2, -6, 5)))

# ---------------------------------------------------------------- camera: low behind Mom, tracking, then tilts up with the pancakes
cam = B.cam((0, 0, 0), (0, 0, -1), lens=20)
T.cam_key(cam, 1, Vector((0.6, 28.2, 0.8)), mom_at(0.0) + Vector((-1.2, 0.8, 1.5)), lens=20, focus=4.0, fstop=8)
T.cam_key(cam, 12, Vector((-1.6, 28.3, 0.85)), STOP + Vector((0.6, 0.4, 1.6)), lens=20, focus=6.0, fstop=10)
T.cam_key(cam, 20, Vector((-1.7, 28.35, 0.95)), STOP + Vector((0.3, 0.6, 2.8)), lens=20, focus=6.4, fstop=10)
T.cam_key(cam, 25, Vector((-1.6, 28.4, 1.15)), BITE_T + Vector((0.0, 0, 0.6)), lens=20, focus=8.5, fstop=8)
T.cam_key(cam, FRAMES, Vector((-1.5, 28.45, 1.2)), BITE_T + Vector((0.0, 0, 0.8)), lens=21, focus=8.5, fstop=8)

B.finish()

# ---------------------------------------------------------------- pancakes: on the tray until the pinch, then in my fingers (baked)
def tray_m(f):
    return wb.matrix_world @ Matrix.Translation((0, -0.05, TRAY_Z))
def hand_m(f):
    hm = me.el['R'].matrix_world
    p = hm @ Vector((0, -0.62 * U, -0.98 * U))           # the tower sits at the front of my fist (between finger and thumb)
    return Matrix.Translation(p - Vector((0, 0, TOP * 0.5))) @ Matrix.Rotation(rad(RZ), 4, 'Z')
off = None
def tgt(f):
    global off
    if f < 20: return tray_m(f)
    if off is None:
        bpy.context.scene.frame_set(20); off = hand_m(20).inverted() @ tray_m(20)
    k = min(1.0, max(0.0, (f - 20) / 4.0))
    return hand_m(f) @ Matrix.Translation(off.translation.lerp(Vector((0, 0, 0)), k)) @ Matrix.Rotation(0, 4, 'Z')
K.bake_follow(pc, range(1, FRAMES + 1), tgt)
# the bite: top 3 pancakes, syrup, butter, drips vanish at f26
gone = [bpy.data.objects[f'pc_{k}'] for k in (13, 14, 15)] + [o for o in bpy.data.objects if o.name.startswith(('pc_syrup', 'pc_butter', 'pc_drip'))]
for o in gone:
    o.scale = (1, 1, 1); o.keyframe_insert('scale', frame=1); o.keyframe_insert('scale', frame=25)
    o.scale = (0.001,) * 3; o.keyframe_insert('scale', frame=26); B.FACE.add(o.name)
    for fc in B._fcurves(o.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
bpy.context.scene.frame_set(24); bpy.context.view_layer.update()
mouth = me.neck.matrix_world @ Vector((0, -me.hr, 0.42 * U))
print('MOUTH', mouth, 'TOWER TOP f24', pc.matrix_world @ Vector((0, 0, TOP)), 'OFF', off.translation if off else None)
K.render_block(s, mode, KEYF, __file__)
