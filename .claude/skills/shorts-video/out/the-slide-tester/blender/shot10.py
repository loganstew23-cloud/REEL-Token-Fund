"""SHOT 10 (30.58-31.79 s): Then there's a loop.
usage: /opt/bpy/bin/python shot10.py -- a|b|c|anim|<frame> [pct] [spp]
POV over my feet: the camera rides just behind/above my head looking down the track. Water spray streaks off my feet. The LOOP
rises dead ahead and fills the frame fast (camera tilts up + widens on "loop", fr 10). My head lifts to look (arms still crossed).
Track: s 31 -> 38.6 (continues shot 09; shot 11 continues from 38.6)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
import kit_q3 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 15; KEYF = dict(a=3, b=10, c=FRAMES)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.sky()
H = W.park(detail=0.5, kiddie=False, twisty=False)
T.anim_setup(FRAMES)

sb = K.curve([(1, 31.0), (8, 35.7), (FRAMES, 38.6)])
me = W.hero()
track = K.ride_fn(me, 1, FRAMES + 1, sb)
K.rpose(me, 1, head=(20, 0, 0)); me.face(1, 'shock')
K.rpose(me, 5, head=(26, 0, 0))
K.rpose(me, 8, head=(38, 0, 0), ll=(0, 9), rl=(0, 9))         # lifts his head to look: a LOOP
K.rpose(me, 10, head=(44, 0, 0), le=135, re=135, ll=(0, 12), rl=(0, 12))
K.rpose(me, FRAMES, head=(42, 0, 0), le=135, re=135, ll=(0, 12), rl=(0, 12)); me.face(9, 'open')
K.spray('spray', track, 1, FRAMES, per=5, speed=1.4, life=4, size=0.085)

# ---- POV camera: behind/above my head, looking down the track; tilts up to the loop and widens on "loop"
cam = B.cam((0, 0, 0), (0, 1, 0), lens=24)
LOOPTOP = Vector((-0.2, 18.4, 13.0))
for f in range(1, FRAMES + 1):
    sx = sb(f); p, t, n = W.at_s(sx - me.h - 0.25); fl = p - 0.69 * n
    eye = fl + n * 1.15 - t * 0.15
    pf, tf, nf = W.at_s(sx + 7.0); ahead = pf - 0.69 * nf + nf * 0.6
    u = min(1.0, max(0.0, (f - 5) / 6.0)); u = u * u * (3 - 2 * u)        # tilt up between fr 5 and 11
    look = ahead.lerp(LOOPTOP, u * 0.6)
    T.cam_key(cam, f, eye, look, lens=24 - 5 * u, focus=(look - eye).length * 0.6 if f > 5 else 2.0, fstop=8)

B.finish()
B.shake(cam, 1, FRAMES, amp=0.008, freq=9)

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
