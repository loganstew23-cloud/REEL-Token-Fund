"""SHOT 03 (9.62-13.38 s): Every night, the hand sinks 3 inches closer to the lava.
usage: /opt/bpy/bin/python shot03.py -- a|b|c|anim|<frame> [pct] [spp]
NIGHT. f1-14 ("Every night"): deep purple night, the giant's eyes glowing in the dark, the lava lighting everything orange
from below; a wide side view of the wrist and forearm over the lava with wrist folk standing at the edge. f14-30 ("the hand
sinks 3 inches"): the whole hand slowly sinks (a little lurch, the folk stagger), lava bubbles and laps; the camera glides in
close on the painted ruler on the wrist's side: the glowing lava creeps up and reaches the '3'. f30-45 ("closer to the
lava"): the camera tilts up the rock to Toby and the wrist folk leaning over the edge above, staring down, worried; a lantern
swings. Hand z: -6.5 -> -10 (see report: with the CONTRACT's -14 -> -17.5 the whole ruler is under the lava)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q1 as K
import bpy
from mathutils import Vector
import toolkit as T, blocky as B

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 45; KEYF = dict(a=1, b=29, c=FRAMES)
rad = math.radians
M = B.mat
Z0, Z1 = -6.5, -10.0

s = B.reset(spp=spp, pct=pct)
W.lava_night()
K.night_sky()                                   # deep purple-blue gradient, not flat navy (lead note)
K.stars()
T.anim_setup(FRAMES)
W.lava(1, FRAMES)
G = W.giant(); K.giant_neck(G)
H = W.hand(crowd_n=350)
R = H['root']
K.fill_skins(H)
K.retex('WristTop_fill', K.rock_mat())
K.retex('WristTop', K.dirt_mat())
K.ruler_panel(H)
K.fix_ruler(H, (-5.0, -8.0, -11.0))       # marks moved 2 m lower, onto the upright part of the rounded side (readable)
# slow sink with a small lurch on "sinks" (f15-18), linear drift otherwise
for f, z in ((1, Z0), (14, Z0 - 0.7), (18, Z0 - 1.6), (FRAMES, Z1)):
    K.key_hand(H, f, z)
K.keep_linear(R)
W.smoke_clouds(centre=(0, -400, 0))
K.moon_clouds()
_ce, _ct = Vector((-74.0, -38.9, -17.2)), Vector((-66.6, -38.9, -15.4))
K.drop_clouds_between([_ce], _ce + (_ct - _ce).normalized() * 4000, r=320)     # no cloud blob behind Toby's head in the end close-up
bpy.data.objects['LavaBounce'].data.energy = 4.0          # the lava glow lights the hand's underside
T.flare('Moon', 70, (-2600, -5200, 2600), (0.85, 0.9, 1.0), strength=6.0, star=0.0, core_pow=0.6)
W.bubbles('bub', (-118, -62), n=9, f0=1, f1=FRAMES, r=18, seed=6)
W.bubbles('bubw', (-60, -200), n=8, f0=1, f1=FRAMES, r=70, seed=9)
W.lava_splash('splW', (-80, -40, W.LAVA_Z + 0.5), 16, n=9, spread=(4, 5), rise=4, size=0.7, dur=8, seed=11)
W.lava_splash('splW2', (-79, -33, W.LAVA_Z + 0.5), 27, n=7, spread=(3, 4), rise=3, size=0.6, dur=8, seed=12)
K.lava_lap('LavaLap', (-77.2, -37.6, W.LAVA_Z + 0.35), f1=FRAMES)          # glowing molten rim right at the ruler: the '3' dips into it
# giant: heavy-lidded, glowing eyes in the dark, lids sag a little more
for lid in G['lids']:
    for f, a in ((1, -36), (20, -44), (FRAMES, -46)):
        lid.rotation_euler.x = rad(a); lid.keyframe_insert('rotation_euler', frame=f)

# ---------------------------------------------------------------- the folk at the edge above the ruler
K.clear_box(H, -70, -50, -52, -26, prefixes=('shack', 'line', 'cloth'))
K.clear_crowd(H, [(x, y) for x in range(-70, -52, 2) for y in range(-50, -28, 2)], r=1.8)
toby = W.toby(); toby.root.parent = R
fa = W.folk(0, 'fa'); fa.root.parent = R
fb = W.folk(3, 'fb'); fb.root.parent = R
fc = W.folk(4, 'fc'); fc.root.parent = R
EDGE = -66.6
TP = (EDGE, -38.6, 0.4); AP = (EDGE + 0.2, -41.6, 0.4); BP = (EDGE - 0.1, -35.6, 0.4); CP = (EDGE + 2.6, -39.9, 0.4)
look_down = dict(head=(30, 0, 0), body=(14, 0, 0))
toby.at(1, TP, -90, 'stand', 'flat', **look_down)
toby.at(14, TP, -90, 'stand', 'flat', **look_down)
toby.at(16, TP, -90, 'stand', 'shock', la=(30, 70), ra=(30, 70), le=20, re=20, head=(10, 0, 0), body=(-6, 0, 0))     # lurch: arms out
toby.at(19, TP, -90, 'stand', 'worried', la=(20, 40), ra=(20, 40), le=30, re=30, head=(26, 0, 0), body=(10, 0, 0))
toby.at(28, TP, -90, 'stand', 'worried', head=(38, 0, 0), body=(22, 0, 0), la=(10, 10), ra=(60, -10), re=100, lift=-0.05)   # leans over, peers at the '3'
toby.at(32, TP, -90, 'stand', 'worried', head=(42, 0, 4), body=(26, 0, 0), la=(10, 10), ra=(70, -20), re=110, lift=-0.08)
toby.at(38, TP, -90, 'stand', 'worried', head=(34, -6, 0), body=(22, 0, 0), la=(10, 10), ra=(60, -10), re=100, lift=-0.05)  # gulp
toby.at(FRAMES, TP, -90, 'stand', 'worried', head=(40, 0, -4), body=(24, 0, 0), la=(10, 10), ra=(65, -15), re=105, lift=-0.06)
fa.at(1, AP, -80, 'stand', 'flat', **look_down)
fa.at(14, AP, -80, 'stand', 'flat', **look_down)
fa.at(16, AP, -80, 'scream', 'scream', head=(5, 0, 0))
fa.at(20, AP, -80, 'stand', 'worried', head=(30, 0, 0), body=(12, 0, 0), ra=(80, 0), re=0)
fa.at(30, AP, -80, 'point', 'shock', head=(36, 0, 0), body=(18, 0, 0), ra=(115, 0), re=0)      # points down at the ruler
fa.at(36, AP, -80, 'point', 'worried', head=(36, 0, 0), body=(18, 0, 0), ra=(105, 0), re=0)
fa.at(FRAMES, AP, -80, 'point', 'worried', head=(34, 0, 0), body=(18, 0, 0), ra=(112, 0), re=0)
fb.at(1, BP, -100, 'stand', 'flat', **look_down)
fb.at(14, BP, -100, 'stand', 'flat', **look_down)
fb.at(16, BP, -100, 'panic_a', 'scream')
fb.at(20, BP, -100, 'stand', 'worried', head=(30, 0, 0), body=(10, 0, 0), la=(60, -20), ra=(60, -20), le=120, re=120)   # hands to her face
fb.at(32, BP, -100, 'stand', 'worried', head=(36, 10, 0), body=(14, 0, 0), la=(70, -25), ra=(70, -25), le=130, re=130)
fb.at(FRAMES, BP, -100, 'stand', 'worried', head=(34, 8, 0), body=(14, 0, 0), la=(65, -22), ra=(65, -22), le=125, re=125)
fc.at(1, CP, -70, 'stand', 'flat', la=(40, 8), le=70, head=(20, 0, 0))
fc.at(14, CP, -70, 'stand', 'flat', la=(40, 8), le=70, head=(20, 0, 0))
fc.at(16, CP, -70, 'stand', 'shock', la=(60, 30), le=50, ra=(30, 60), head=(0, 0, 0))
fc.at(22, CP, -70, 'stand', 'worried', la=(55, 8), le=60, head=(25, 0, 0))
fc.at(FRAMES, CP, -70, 'stand', 'worried', la=(55, 8), le=60, head=(28, -6, 0))
lan = B.empty('lantern', (0, 0, -0.95 * fc.U), fc.el['L'])
T.cyl('lanternBody', 0.11, 0.11, 0.22, (0, 0, -0.12), B.glow('LanternGlow', '#ffc061', 6.0), seg=10).parent = lan
T.cyl('lanternTop', 0.13, 0.06, 0.06, (0, 0, 0.01), M('LanternMetal', '#2b2b2b', metal=0.6), seg=10).parent = lan
ll = bpy.data.lights.new('LanternLight', 'POINT'); ll.energy = 60; ll.color = (1.0, 0.72, 0.4); ll.shadow_soft_size = 0.2
lo = bpy.data.objects.new('LanternLight', ll); T.link(lo); lo.parent = lan; lo.location = (0, 0, -0.12)

K.lava_light('LavaUnderGlow', (-76, -38.7, -24.5), energy=1800.0, size=10.0)
fl = bpy.data.lights.new('FaceFill', 'AREA'); fl.energy = 2500; fl.color = (1.0, 0.55, 0.25); fl.size = 5.0
flo = bpy.data.objects.new('FaceFill', fl); T.link(flo); flo.location = (-75.5, -38.8, -21.5); T.aim(flo, Vector((-66.6, -38.7, -14.5)))   # warm lava-side fill on the worried faces
# ---------------------------------------------------------------- camera (world space: the hand sinks past it)
cam = B.cam((-160, 40, 30), (8, -209, 20), lens=16); cam.data.clip_start = 0.1; cam.data.clip_end = 30000
T.cam_key(cam, 1, Vector((-160, 40, 30)), Vector((8, -209, 20)), lens=16, focus=200, fstop=5)
T.cam_key(cam, 12, Vector((-140, 0, 2)), Vector((-60, -80, -14)), lens=22, focus=110)
T.cam_key(cam, 20, Vector((-93, -37.2, -19.8)), Vector((-74, -37.6, -22.4)), lens=34, focus=19)
T.cam_key(cam, 29, Vector((-89.0, -37.0, -21.2)), Vector((-74, -36.9, -22.5)), lens=40, focus=15.0)
T.cam_key(cam, 36, Vector((-80.0, -38.6, -18.6)), Vector((-67, -38.6, -15.0)), lens=24, focus=13)
T.cam_key(cam, FRAMES, Vector((-74.0, -38.9, -17.2)), Vector((-66.6, -38.9, -15.4)), lens=32, focus=7.6)
B.finish()
K.relinear()
B.shake(cam, 15, 20, amp=0.01, freq=6)

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
