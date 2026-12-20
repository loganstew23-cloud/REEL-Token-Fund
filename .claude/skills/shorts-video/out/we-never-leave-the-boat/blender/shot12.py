"""SHOT 12 (39.12-42.12 s): The ship slows. And the sharks start closing in.  usage: /opt/bpy/bin/python shot12.py -- a|b|c|anim|<frame> [pct] [spp]
Night exterior. f1-14 ("The ship slows"): close on the starboard paddle wheel churning, then grinding to a stop; the stacks'
smoke cuts off and drifts away; the water stops streaming, the wake fades. f14-36 ("the sharks start closing in"): the camera
whips round the stern and looks back over the dead-calm moonlit sea: three dorsal fins race in and grow huge, backs rising."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q3 as K
import bpy
from mathutils import Vector
import toolkit as T, blocky as B

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 36; KEYF = dict(a=1, b=10, c=FRAMES)

s = B.reset(spp=spp, pct=pct)
moon = B.night(moon_energy=0.45)
T.anim_setup(FRAMES)
# a low moon behind the sharks: back-lights the fins and lays a glitter path on the water towards the camera
ml = bpy.data.lights.new('MoonBack', 'SUN'); ml.energy = 0.9; ml.color = (0.66, 0.76, 1.0); ml.angle = math.radians(1.5)
mo = bpy.data.objects.new('MoonBack', ml); T.link(mo); mo.location = (0, -2000, 400)
mo.rotation_euler = Vector((0.12, 1.0, -0.33)).to_track_quat('-Z', 'Y').to_euler()

oc = W.ocean(1, FRAMES, flow=0.0, rep=12)
K.ocean_slow(oc, 1, 16, FRAMES, v0=1.3, v1=0.06)
H = W.ship_city(detail=1.0, night=True)
W.ship_crowd(H, n_deck=700, n_sun=200)
K.wake_fade(3, 26)
K.open_wheel_housings(1)
for i, p in enumerate(H['stacks']): K.smoke_stop(f'sm{i}', p, 1, 9, FRAMES, n=6, seed=i)
K.ease_spin(H['wheels'], 1, 15, FRAMES, w0=0.03)

# ---- sharks: fins only at first, racing in from far astern; backs breach as they arrive (swim faster as they come)
SH = []
for i, (L_, x0, y0, x1, y1, f_in) in enumerate(((150, -15, -980, -4, -300, 0), (130, 70, -1080, 38, -375, 2), (140, -80, -1050, -46, -352, 4))):
    sh = W.shark(f'shark{i}', L_, (x0, y0, -0.115 * L_ - 3), rot_z=180); W.swim(sh, 1, FRAMES, period=10, amp=9, phase=i)
    r = sh['root']
    r.keyframe_insert('location', frame=1)
    r.location = (x0 + (x1 - x0) * 0.12, y0 + (y1 - y0) * 0.12, -0.115 * L_ - 2.5); r.keyframe_insert('location', frame=13 + f_in)
    r.location = (x1, y1, -0.115 * L_ + 3.5); r.keyframe_insert('location', frame=FRAMES)
    SH.append(sh)

# ---- camera: close on the slowing wheel -> along the hull past the dead stacks -> whip round the stern, looking back at the fins
cam = B.cam((104, -40, 18), (63, -95, 12), lens=24)
cam.data.clip_start = 0.5; cam.data.clip_end = 20000
fx = T.flare('Moon', 60, (-420, -3200, 560), (0.85, 0.9, 1.0), strength=6.0, star=0.0, core_pow=0.6, cam=cam)
fx2 = T.flare('MoonHalo', 300, (-420, -3210, 560), (0.45, 0.55, 0.9), strength=1.2, star=0.0, core_pow=3.0, cam=cam)
T.cam_key(cam, 1, Vector((104, -48, 17)), Vector((62, -92, 13)), lens=24)
T.cam_key(cam, 11, Vector((109, -76, 21)), Vector((60, -108, 15)), lens=23)
T.cam_key(cam, 18, Vector((62, -256, 46)), Vector((5, -470, 5)), lens=22)
T.cam_key(cam, 26, Vector((28, -264, 28)), Vector((0, -450, 5)), lens=24)
T.cam_key(cam, FRAMES, Vector((14, -254, 7)), Vector((-4, -400, 16)), lens=25)
B.finish()
for o in bpy.data.objects:            # finish() eases every object: keep the slowing water/wheels/smoke curves as keyed
    if o is oc or o.name.startswith('wheel') or o.name.startswith('sm'):
        for fc in B._fcurves(o.animation_data.action) if o.animation_data and o.animation_data.action else []:
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'
B.shake(cam, 17, 24, amp=0.008, freq=5)
W.embiggen()                                           # way bigger ship + sharks (user 2026-12-14)

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
