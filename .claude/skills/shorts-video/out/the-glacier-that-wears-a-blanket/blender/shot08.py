"""SHOT 8 (33.09-35.43 s, 28 frames, one punch beat): Then the 9-day heatwave hits.
The valley under a blazing white sun. Quick push-in on his hotel's front door. Beside the door a tear-off wall calendar flips
its pages to the number 9 and a red thermometer beside it shoots up. The rival steps out of the door, sweat flying off his
forehead, and fans himself with his hand.
usage: /opt/bpy/bin/python shot08.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import kit_q3 as K
import bpy
from mathutils import Vector
T = W.T
rad = math.radians

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 48
FRAMES = 28; KEYF = dict(a=1, b=14, c=FRAMES)

s = T.reset(samples=spp, exposure=-1.0); s.render.resolution_percentage = pct
s.render.threads_mode = 'FIXED'; s.render.threads = 1
H = W.build(sun_energy=5.6)
K.heatwave(H, 5.6)
T.anim_setup(FRAMES)
HR = H['his_hotel']; bpy.context.view_layer.update()
for o in bpy.data.objects:                                  # balcony posts block the close-up (cantilevered balcony here)
    if o.name.startswith('his_hotel_post'): o.hide_render = True
def HW(x, y, z): return HR.matrix_world @ Vector((x, y, z))       # hotel-local -> world (hotel faces -Y)
Z0 = HR.location.z

# a real door: recessed doorway + hinged door; stone doorstep under it
piv, dl = K.door_rig(HR)
DX = dl.x                                                    # door centre x (hotel-local), front wall at y = -5.5
tops = [W.surf_z(*HW(DX + dx, -5.5 + dy, 0).xy, names=('Terrain',)) for dx in (-0.8, 0, 0.8) for dy in (-1.3, -0.3)]
ZS = max(max(tops), Z0) + 0.06                               # doorstep top (world z)
step = T.box('his_doorstep', (1.7, 2.9, 0.5), (DX, -5.6, 0), T.pbr('doorstep', 'rock_face_03', scale=1.5, rough=0.85, tint=(0.8, 0.78, 0.75)), bevel=0.04)
step.parent = HR; step.location = (DX, -5.6, ZS - Z0 - 0.25)

# calendar (number 9) and thermometer on the wall right of the door, at his head height
cal, pages = K.calendar('calendar', HW(DX + 1.18, -5.53, 2.3), number='9')
th, colp, bulb, CL = K.thermometer('thermo', HW(DX + 1.86, -5.53, 1.2))

# ---- props animation
for k, pv in enumerate(pages):                               # tear-off pages flip up over the binding and fly off
    fs = 2 + k; base = pv.location.copy()
    pv.rotation_euler = (0, 0, 0); K.key_obj(pv, 1, loc=True, rot=True); K.key_obj(pv, fs, loc=True, rot=True)
    pv.rotation_euler = (rad(-178), 0, 0); K.key_obj(pv, fs + 2, loc=False, rot=True); pv.location = base; K.key_obj(pv, fs + 2, rot=False)
    pv.location = base + Vector((0.25 * (1 if k % 2 else -1), -0.35, 0.55)); pv.rotation_euler = (rad(-250), rad(30 * (1 if k % 2 else -1)), rad(25)); K.key_obj(pv, fs + 4)
    K.hide_key(pv, 1, False); K.hide_key(pv, fs + 5, True)
for f, fr in [(1, 0.14), (6, 0.14), (7, 0.1), (10, 0.62), (12, 1.05), (13, 0.96), (14, 1.0), (FRAMES, 1.0)]:   # the red column shoots up
    colp.scale = (1, 1, max(0.02, fr * CL)); colp.keyframe_insert('scale', frame=f)
for f, sc in [(1, 1.0), (6, 1.0), (7, 0.85), (11, 1.0), (12, 1.3), (13, 0.92), (14, 1.0)]:
    bulb.scale = (sc, sc, 1 / sc); bulb.keyframe_insert('scale', frame=f)
for f, a in [(1, 0), (9, 0), (11, -60), (13, -104), (15, -98), (FRAMES, -100)]:  # door swings out
    piv.rotation_euler = (0, 0, rad(a)); piv.keyframe_insert('rotation_euler', frame=f)

# ---- the rival steps out, sweating, and fans himself
r = W.rival(); pant_m = K.jaw_drop_mouth(r)                 # open panting mouth (shown from f15)
Yin, Yout = -5.5 + 0.7, -6.75
def riv_y(f):
    u = min(1.0, max(0.0, (f - 11) / 7.0)); return Yin + (Yout - Yin) * (1 - (1 - u) ** 2)   # quick steps, eases only into the stop
beads = []
for k, (u, v) in enumerate([(0.42, 0.42), (-0.38, 0.5)]):    # sweat beads on his forehead (ride with the head)
    b = K.sweat_drop(f'rival_hair_bead{k}', r=0.03); b.parent = r.root; b.location = r.surf(u, v, 0.02); beads.append(b)
T.neck_rig(r)                                                # after the beads, so they ride with the head
for f in range(1, FRAMES + 1):
    y = riv_y(f); x = DX + 0.42 * T.ease((f - 13) / 6.0)
    P = HW(x, y, 0); P.z = ZS
    r.place(P, rot_z=0.0); bpy.context.view_layer.update()
    h = r.h; sh = T.shoulders(r)
    moving = 11 < f <= 18
    if moving:
        PH = (Yin - y) / 1.25
        legL, legR = T.walk_legs_stride(r, PH % 1.0, 0.12 * h)
        aL, aR = T.walk_arms(r, PH % 1.0, swing=0.12)
    else:
        legL, legR = T.stand_legs_spread(r, 0.035); aL = aR = None
    if f >= 16:                                              # fanning: right hand flaps fast beside his face
        ph = 1 if (f // 2) % 2 == 0 else -1
        hand = Vector((-0.58 - 0.04 * ph, -0.3 - 0.1 * ph, r.head_z - 0.12 + 0.1 * ph)); armR = T.arm_to(r, 'R', hand, bend=(-1, 0.2, -1))
        armL = T.hand_on_hip(r, 'L')                         # other hand on the hip
    else:
        armR, armL = aR, aL
    T.pose_true(r, armL=armL, armR=armR, legL=legL, legR=legR)
    r.expr('worried'); T.look(r, 0.0, 0.08 if f >= 15 else 0.0)
    r.key(f)
    hot = f >= 15; sc = (1.0 + 0.25 * math.sin(f * 1.6)) if hot else 0.01        # panting: the open mouth pulses
    pant_m.scale = (0.75, 0.35, 1.0 * sc); pant_m.keyframe_insert('scale', frame=f)
    for ob, hid in ((pant_m, not hot), (r.face['mouth'], hot)):
        ob.hide_render = hid; ob.keyframe_insert('hide_render', frame=f)
    pant = 3 * math.sin(f * 1.6) if f >= 15 else 0
    T.key_head(r, f, back=4 + pant, side=-3 if f >= 16 else 0)

# sweat flying off his forehead (blue cartoon drops, ballistic, both sides)
for k in range(9):
    f0 = 14 + int(k * 1.5); side = 1 if k % 2 else -1
    y = riv_y(f0); P = HW(DX + 0.42 * T.ease((f0 - 13) / 6.0), y, 0); P.z = ZS
    head = P + Vector((side * 0.3 * r.r, -0.6 * r.r, r.head_z + 0.45 * r.r))
    d = K.sweat_drop(f'sweat{k}', r=0.04)
    K.key_arc(d, f0, min(FRAMES, f0 + 7), head, (side * (0.5 if side > 0 else 1.2) + 0.1 * (k % 3), -1.6, 2.3 + 0.2 * (k % 2)))   # +x side kept off the calendar

# camera: quick push-in on his front door, settles on the rival, calendar and thermometer
cam, tgt, fo = T.cam_rig(HW(DX + 2.0, -27.0, 5.0), HW(DX + 0.6, -5.5, 2.8), lens=28, fstop=5.6)
for f, cl, tl, lens in [(1, (DX + 2.6, -27.0, 5.2), (DX + 0.6, -5.5, 3.0), 28),
                        (11, (DX + 1.5, -13.2, 2.6), (DX + 0.78, -5.5, 1.85), 35),
                        (18, (DX + 0.85, -11.4, 1.85), (DX + 0.78, -5.6, 1.6), 30),
                        (FRAMES, (DX + 0.8, -10.9, 1.78), (DX + 0.78, -5.7, 1.6), 31)]:
    T.cam_key_rig(cam, tgt, f, HW(*cl), HW(*tl), lens=lens, fo=fo, focus=HW(DX + 0.4, -6.6, 1.6))

T.key_light(HW(DX + 0.6, -6.2, 1.5), (0.3, -1.0, 0.7), dist=14, size=8, energy=2400, color=(1.0, 0.88, 0.7))
T.smooth_keys()
for ob in bpy.data.objects: K.const_keys(ob)

D = os.path.dirname(HERE); NN = '08'
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
elif mode == 'probe':
    pass
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
