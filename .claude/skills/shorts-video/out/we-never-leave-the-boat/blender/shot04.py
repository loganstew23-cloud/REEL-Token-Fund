"""SHOT 04 (12.22-16.69 s): If the ship ever stops, they catch us. So the whole city works to keep it moving.
usage: /opt/bpy/bin/python shot04.py -- a|b|c|anim|<frame> [pct] [spp]
fr 1-26 (what-if): close on the starboard stern paddle wheel: its paddles slow to a stop, the spray dies, the water stops
streaming, and right behind the stern a megalodon's nose rises out of the sea, jaws open, and SNAPS on "catch us".
fr 26-54 (hard cut inside the shot): up on deck a row of giant hamster-wheel treadmills geared to the paddle shaft; a worker,
a chef, a doctor and a mail carrier sprint inside them, the drums spin, the shaft and gears turn. Low tracking camera alongside."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy, random
from mathutils import Vector
import toolkit as T, blocky as B
import kit_q1 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 54; CUT = 26; KEYF = dict(a=8, b=23, c=40)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
sun = B.sunny(elev=36, azim=-60, energy=3.4)
T.anim_setup(FRAMES)

# ================================================================ A: the what-if (exterior, ship slowing)
oc = W.ocean(1, FRAMES, flow=0.0, res=9, rep=14, scale=2.6, chop=1.4); K.keep_linear(oc)
y0 = oc.location.y        # water streams aft fast, then slows to a stop (the ship stops)
for f, dy in ((1, 0.0), (8, -1.4 * 7), (16, -1.4 * 7 - 0.8 * 8), (22, -1.4 * 7 - 0.8 * 8 - 0.2 * 6), (FRAMES, -1.4 * 7 - 0.8 * 8 - 0.2 * 6)):
    oc.location.y = y0 + dy; oc.keyframe_insert('location', index=1, frame=f)
H = W.ship_city(detail=0.6)
W.ship_crowd(H)
sm = K.smoke_all(H, 1, CUT, n=5)
wheel = K.open_wheel(H, 2)                                   # starboard stern wheel with its paddles showing
K.spin_var(wheel, [(1, 0), (8, 70), (14, 110), (19, 126), (22, 129), (FRAMES, 129)])   # slowing ... stopped
others = [w for i, w in enumerate(H['wheels']) if i != 2]
K.spin_var(others[0], [(1, 0), (22, 100), (FRAMES, 100)]); K.spin_var(others[1], [(1, 0), (22, 100), (FRAMES, 100)]); K.spin_var(others[2], [(1, 0), (22, 100), (FRAMES, 100)])
spl = K.splash('paddle', (63, -108, 0.5), 1, 14, n=12, spread=(8, 10), rise=4.5, size=1.7, seed=4)   # where the paddles leave the water
for o in spl:                                              # spray dies as the wheel stops
    o.keyframe_insert('scale', frame=15); o.scale = (0.001,) * 3; o.keyframe_insert('scale', frame=18)
B.clouds(centre=(0, -600, 0), n=10, r=(300, 1400), z=(150, 300), size=(45, 95), seed=11)
SH = W.shark('sharkW', 140, (44, -330, -24), rot_z=182)
W.swim(SH, 1, CUT + 4, period=16, amp=8)
r0 = SH['root']
for f, y, z, rx in ((1, -330, -26, 0), (8, -308, -13, -4), (15, -284, -4, -12), (20, -268, 9, -26), (23, -262, 13, -30), (CUT, -260, 11, -27)):
    r0.location = (44, y, z); r0.rotation_euler = (rad(rx), 0, rad(182)); r0.keyframe_insert('location', frame=f); r0.keyframe_insert('rotation_euler', frame=f)
j = SH['jaw']
for f, a in ((1, 0), (15, 0), (20, 34), (23, 42), (24, -2), (25, 0)):     # +x opens; SNAP on "catch us"
    j.rotation_euler = (rad(a), 0, 0); j.keyframe_insert('rotation_euler', frame=f)
K.splash('sharkspray', (44, -272, 0), 15, CUT, n=10, spread=(30, 14), rise=12, size=3.5, seed=6)

# ================================================================ B: the treadmill deck (own set far from the ship)
SET_A = set(bpy.data.objects.keys())
X0, Z0 = 4000.0, 36.7
Mdeck = B.mat('Deck', '#b9a58a', rough=0.8)
T.box('TDeck', (90, 70, 1.0), (X0, 8, Z0 - 0.5), Mdeck)
for i in range(-40, 41, 4): T.box(f'TPlank{i}', (0.06, 70, 0.02), (X0 + i, 8, Z0 + 0.005), B.mat('Seam', '#9c8a71'))
cols = ['#f2c6a0', '#a9d6e5', '#f6e3a1', '#c9e4b4', '#f4b6b6', '#d8c8f0', '#f7f1e3', '#ffd59e']
rr = random.Random(12)
for i in range(16):                                       # pastel city blocks behind the treadmills
    x = X0 - 30 + i * 4.2 + rr.uniform(-0.5, 0.5); h = rr.uniform(8, 22); y = 13 + rr.uniform(0, 6)
    b = B.rbox(f'TBld{i}', (3.9, 6, h), (x, y, Z0 + h / 2), B.mat(f'TB{i % 8}', cols[i % 8], rough=0.7), None, 0.3)
    for r_ in range(int(h / 3)):
        for c_ in range(2):
            T.box(f'TWin{i}_{r_}_{c_}', (1.0, 0.15, 1.1), (x - 0.9 + c_ * 1.8, y - 3.05, Z0 + 2 + r_ * 3), B.mat('Window', '#9fd3f0', rough=0.15))
for i in range(5):                                        # far tall blocks + a crane, so the city goes on
    h = rr.uniform(26, 40); T.box(f'TFar{i}', (8, 8, h), (X0 - 24 + i * 12, 34, Z0 + h / 2), B.mat(f'TB{(i + 3) % 8}', cols[(i + 3) % 8]))
T.box('TCrane', (1.2, 1.2, 40), (X0 + 14, 26, Z0 + 20), B.mat('Crane', '#f0b52a')); T.box('TCraneJ', (24, 1.2, 1.2), (X0 + 8, 26, Z0 + 39), B.mat('Crane', '#f0b52a'))
R, WD = 2.4, 2.0; CZ = Z0 + R + 0.38; FEET = CZ - R + 0.03
XS = [X0 - 9.0, X0 - 3.0, X0 + 3.0, X0 + 9.0]
drums = []
for i, (x, col) in enumerate(zip(XS, ['#e8b13a', '#e06b4f', '#5fb2d9', '#7cc46a'])):
    drums.append(K.hamster_wheel(f'HW{i}', (x, 0, CZ), R, WD, col))
Mds = B.mat('DarkSteel', '#3a3d44', rough=0.5, metal=0.3); gears = []
for i, x in enumerate(XS):                                # each drum: axle stub -> gear box -> chain down through the deck to the paddle shaft
    gx = x + WD / 2 + 1.3
    T.cyl(f'Stub{i}', 0.18, 0.18, 1.4, (x + WD / 2 + 0.7, 0, CZ), Mds, seg=10, rot=(0, rad(90), 0))
    gears.append(K.gear(f'GearA{i}', (gx, 0, CZ), r=0.7, teeth=12))
    gears.append(K.gear(f'GearB{i}', (gx, 0, Z0 + 0.55), r=0.95, teeth=14, col='#b0883a'))
    T.box(f'Chain{i}', (0.12, 0.12, CZ - Z0 - 0.55), (gx + 0.3, 0.75, (CZ + Z0 + 0.55) / 2), Mds)
    T.box(f'Chain{i}b', (0.12, 0.12, CZ - Z0 - 0.55), (gx + 0.3, -0.75, (CZ + Z0 + 0.55) / 2), Mds)
    T.box(f'GearSlot{i}', (0.8, 2.2, 0.03), (gx, 0, Z0 + 0.01), B.mat('Soot2', '#120c0a'))
    T.box(f'GearPost{i}', (0.3, 0.3, CZ - Z0), (gx + 0.55, 0, (CZ + Z0) / 2), Mds)
# runners: worker (hard hat), chef (white hat + apron), doctor (white coat), mail carrier (blue cap + bag)
wk = W.worker(0, 'runWorker')
chef = B.Blocky('chef', 1.78, shirt='#fbfbf8', pants='#3b3b3b', skin=B.SKINS[1], shoes='#2b2b2b', hat=('top', '#ffffff'), apron='#ffffff', hair='#2a1d14')
doc = B.Blocky('doctor', 1.82, shirt='#ffffff', sleeves='#ffffff', pants='#7fb3d5', skin=B.SKINS[3], shoes='#2b2b2b', hair='#9a9a9a', hair_style='short', glasses='plain', tie='#4a7fbf')
mail = B.Blocky('mail', 1.7, shirt='#3a5fa8', pants='#2d3e63', skin=B.SKINS[4], shoes='#2b2b2b', hat=('cap', '#3a5fa8'), hair='#7a4a2a')
B.rbox('mailbag', (0.55, 0.22, 0.45), (0.1, 0.5 * mail.U + 0.11, 0.85 * mail.U), B.mat('MailBag', '#8b5a2b', rough=0.8), mail.pelvis, 0.05)   # bag on the back
T.tube('mailstrap', [(-0.32, -0.5 * mail.U - 0.02, 1.9 * mail.U), (0.0, -0.5 * mail.U - 0.03, 1.2 * mail.U), (0.3, -0.5 * mail.U - 0.02, 0.6 * mail.U)], 0.03, B.mat('MailBag', '#8b5a2b'), mail.pelvis)
T.box('stetho', (0.04, 0.04, 0.5), (0.25, -doc.U * 0.53, 1.4 * doc.U), B.mat('Steth', '#2b2b2b')).parent = doc.pelvis
runners = [wk, chef, doc, mail]
for i, (c, x) in enumerate(zip(runners, XS)):
    c.root.location = (x, 0.15, FEET)
    B.run(c, CUT, FRAMES + 2, (x, 0.15, FEET), (x, 0.15, FEET), period=6 if i % 2 else 7, expr=['determined', 'grin', 'yell', 'determined'][i])
    c.face(CUT, ['determined', 'grin', 'yell', 'determined'][i]); c.face(CUT + 14, ['yell', 'determined', 'determined', 'yell'][i])
for i, d in enumerate(drums):                              # drums turn (bottom slides backwards under the feet), shaft gears
    K.spin_var(d, [(CUT, 0), (FRAMES + 2, 10 * (FRAMES + 2 - CUT))])
for k, g in enumerate(gears):
    K.spin_var(g, [(CUT, 0), (FRAMES + 2, (1 if k % 2 == 0 else -0.74) * 10 * (FRAMES + 2 - CUT))])
B.clouds(centre=(X0, 300, 0), n=8, r=(200, 700), z=(120, 220), size=(40, 80), seed=13)

SET_B = set(bpy.data.objects.keys()) - SET_A
# render cost: each half only renders its own set (hide_render keyed, constant)
for nm in SET_A:
    o = bpy.data.objects[nm]
    if o.type == 'LIGHT': continue          # keep the sun
    o.hide_render = False; o.keyframe_insert('hide_render', frame=1); o.hide_render = True; o.keyframe_insert('hide_render', frame=CUT + 0.25)
for nm in SET_B:
    o = bpy.data.objects[nm]
    if o.type == 'LIGHT': continue
    o.hide_render = True; o.keyframe_insert('hide_render', frame=1); o.hide_render = False; o.keyframe_insert('hide_render', frame=CUT + 0.25)
# ================================================================ camera: A (push towards the stern + shark) | cut | B (low track)
cam = B.cam((102, -68, 9), (63, -98, 6), lens=24, focus=150, fstop=11)
cam.data.clip_start = 0.3; cam.data.clip_end = 30000
T.cam_key(cam, 1, Vector((104, -66, 9)), Vector((63, -100, 5)), lens=24, focus=150, fstop=11)       # close on the slowing paddles
T.cam_key(cam, 11, Vector((101, -80, 11)), Vector((62, -112, 7)), lens=24, focus=150, fstop=11)
T.cam_key(cam, 17, Vector((93, -150, 21)), Vector((36, -282, 12)), lens=26, focus=150, fstop=11)    # whip aft: the shark rises
T.cam_key(cam, CUT, Vector((88, -170, 24)), Vector((34, -280, 15)), lens=28, focus=150, fstop=11)
CB = CUT + 0.25                     # hard cut lands between real 24 fps frames -> no motion-blur smear across it
def track(f, x, z=1.3):             # low, beside the row, looking 3/4 into each drum's open face as it slides past
    T.cam_key(cam, f, Vector((x, -5.5, Z0 + z)), Vector((x + 5.2, 0.15, Z0 + 1.6)), lens=28, focus=7.4, fstop=5.6)
track(CB, XS[0] - 5.8, 0.6); track(40, XS[1] - 5.2, 0.85); track(FRAMES, XS[2] - 4.8, 0.7)

B.finish()
K.relinear()
for ad in (cam.animation_data, cam.data.animation_data, cam.data.dof.id_data.animation_data if False else None):
    if not ad or not ad.action: continue
    for fc in B._fcurves(ad.action):
        for k in fc.keyframe_points:
            if abs(k.co.x - CUT) < 1e-3: k.interpolation = 'CONSTANT'
B.shake(cam, 22, CUT, amp=0.01, freq=7)                    # the jaws snap
B.shake(cam, CUT + 1, FRAMES, amp=0.004, freq=5)           # hand-held run alongside
W.embiggen()                                               # way bigger ship + sharks (part A only; set B is >3 km away)

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
