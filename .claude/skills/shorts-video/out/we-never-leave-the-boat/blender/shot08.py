"""SHOT 08 (27.86-30.25 s): We sleep in shifts, next to the furnace.
usage: /opt/bpy/bin/python shot08.py -- a|b|c|anim|<frame> [pct] [spp]
A two-tier bunk squeezed beside the glowing furnace. A sooty worker wakes in the lower bunk, sits up, gets out and shuffles off
to his shift; Louis, swaying with exhaustion and yawning, crawls straight in and is asleep at once (shut eyes); the worker in the
upper bunk snores (mouth popping open, chest heaving). Furnace glow flickers on them. Camera pushes in to Louis asleep."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, kit_q2 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 29; KEYF = dict(a=1, b=14, c=FRAMES)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
H = W.boiler_room(lit=True)
K.fix_boiler(H, gauge_light=False)
tops = K.furnace_bunk(H)
BX, BY = -6.6, 5.15; PILLOW_X = -7.62
louis = W.louis(); w1 = W.worker(1, 'getup'); w3 = W.worker(3, 'upper')
T.anim_setup(FRAMES)
def feet(c, k): return (PILLOW_X + c.h + 0.05, BY, tops[k].z)

# upper bunk: sound asleep, snoring the whole shot
w3.lie_at(feet(w3, 1), 90, f=1, expr='sleep')
for f in range(1, FRAMES + 1, 4):
    w3.lie_at(feet(w3, 1), 90); w3.pelvis.location.z += 0.0; w3.P('lie', body=(0, 0, 0), lift=0.05 if (f // 4) % 2 else 0.0, head=(-8 if (f // 4) % 2 else 0, 0, 0))
    w3.key(f)
K.snore(w3, 1, FRAMES, period=8)

# lower bunk: the off-going worker wakes, sits up on the edge, stands and shuffles off to the fire
w1.lie_at(feet(w1, 0), 90, f=1, expr='sleep')
w1.lie_at(feet(w1, 0), 90, f=3, expr='tired')
w1.sit_at((-6.45, 4.55, tops[0].z), 0, 'sit', f=6, expr='tired', head=(20, 0, 8), body=(14, 0, 0), la=(10, 10), ra=(10, 10))
w1.at(9, (-6.2, 4.0, 0), -50, 'tired', 'frown')
B.walk(w1, 10, FRAMES, (-6.0, 3.75, 0), (-2.4, 3.05, 0), period=10)
w1.face(12, 'tired')

# Louis: waiting, swaying, yawns -> stumbles to the bunk -> crawls in -> instantly asleep (snore)
LW = (-4.55, 4.45, 0); RZW = -110
louis.at(1, LW, RZW, 'tired', 'tired')
louis.at(4, LW, RZW - 6, 'tired', None, body=(16, 0, 6), head=(30, 0, 10))
louis.at(6, LW, RZW, 'stand', None, la=(150, 30), ra=(150, 30), le=40, re=40, head=(-25, 0, 0), body=(-8, 0, 0))   # big yawn + stretch
louis.set_face('scream', 'eyes_shut', None, f=6)
louis.at(9, LW, RZW, 'tired', 'tired', body=(18, 0, -6))
louis.at(11, (-5.3, 4.35, 0), 150, 'tired', None, ll=(25, 0), lk=30, body=(20, 0, 0))
louis.at(13, (-5.85, 4.45, 0.05), 175, 'stand', None, la=(70, 0), ra=(70, 0), le=10, re=10, ll=(60, 0), lk=70, body=(55, 0, 0), head=(-30, 0, 0))
louis.at(15, (-6.0, 4.9, 0.3), 180, 'crawl_a', None)
def lie_side(c, f, **over):
    """Lie on the right side in the lower bunk, face towards the room (-Y), knees tucked."""
    p = feet(c, 0); c.lie_at(p, 90); c.root.rotation_euler = (rad(-90), rad(-90), rad(90))
    c.root.location.z += 0.42 * c.U
    d = dict(la=(40, 10), ra=(30, 10), le=60, re=50, ll=(30, 4), rl=(20, 4), lk=40, rk=30); d.update(over)
    c.P('lie', **d); c.key(f)
lie_side(louis, 17); louis.face(17, 'sleep')
for f in range(21, FRAMES + 1, 4):
    lie_side(louis, f, lift=0.03 if (f // 4) % 2 else 0.0, head=(-6 if (f // 4) % 2 else 0, 0, 0))
K.snore(louis, 21, FRAMES, period=8)
K.sweat(louis, 2, 12, every=4, seed=3, beads=2)

K.flame_flicker(H, 1, FRAMES, base=3000)
bpy.data.objects['BoilerFill'].data.energy *= 1.15
# warm furnace bounce on the bunk side so faces read
bl = bpy.data.lights.new('BunkGlow', 'AREA'); bl.energy = 150; bl.size = 2.0; bl.color = (1.0, 0.55, 0.25)
bo = bpy.data.objects.new('BunkGlow', bl); T.link(bo); bo.location = (-5.6, 2.8, 2.2); T.aim(bo, Vector((-6.6, 5.1, 0.9)))

# ---- camera: push in from beyond the coal pile, ending close on Louis asleep, the fire's glow on the right
cam = B.cam((-3.6, 0.9, 1.6), (-6.2, 4.9, 1.0), lens=24)
T.cam_key(cam, 1, Vector((-3.55, 0.85, 1.65)), Vector((-6.0, 4.9, 1.05)), lens=24, focus=4.6, fstop=4.5)
T.cam_key(cam, 12, Vector((-4.0, 1.6, 1.5)), Vector((-6.1, 4.9, 0.95)), lens=26, focus=3.9, fstop=4.5)
T.cam_key(cam, 20, Vector((-5.3, 2.1, 1.4)), Vector((-6.7, 5.1, 0.9)), lens=28, focus=3.3, fstop=4.0)
T.cam_key(cam, FRAMES, Vector((-6.3, 2.45, 1.25)), Vector((-7.0, 5.15, 0.95)), lens=28, focus=2.7, fstop=4.0)
B.finish()

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
