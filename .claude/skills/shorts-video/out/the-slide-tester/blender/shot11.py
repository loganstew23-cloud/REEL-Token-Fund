"""SHOT 11 (31.79-33.53 s): Nobody told me about the loop.
usage: /opt/bpy/bin/python shot11.py -- a|b|c|anim|<frame> [pct] [spp]
Close-up on my face while riding: the camera rides just ahead of me, looking back at my face. Eyes wide ('shock'), on "Nobody"
the head lifts and the arms snap uncrossed in panic; flailing; on "loop" (fr 16) full 'scream', arms up. We are entering the
loop: the trough curves up under me and the world behind (drop, tower, sky) tilts as the camera rides the curve.
Track: s 38.6 -> 44.2 (continues shot 10; shot 12 continues from 44.2)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
import kit_q3 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 21; KEYF = dict(a=2, b=8, c=17)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.sky()
H = W.park(detail=0.5, kiddie=False, twisty=False)
T.anim_setup(FRAMES)

sb = K.curve([(1, 38.6), (11, 41.0), (FRAMES, 44.2)])
me = W.hero()
track = K.ride_fn(me, 1, FRAMES + 1, sb)
K.rpose(me, 1, head=(38, 0, 0)); me.face(1, 'shock')
K.rpose(me, 3, head=(46, 0, 0), le=140, re=140)                                       # "Nobody": head up, arms clench...
PA = dict(la=(150, 35), ra=(110, 55), le=30, re=50, ll=(10, 14), rl=(-5, 14), lk=20, rk=5, head=(40, -12, 0))
PB = dict(la=(110, 55), ra=(150, 35), le=50, re=30, ll=(-5, 14), rl=(10, 14), lk=5, rk=20, head=(40, 12, 0))
K.rpose(me, 5, PA, head=(42, -6, 0)); me.face(5, 'worried')                           # ...then fly apart in panic
K.rpose(me, 7, PB); K.rpose(me, 9, PA); K.rpose(me, 11, PB); K.rpose(me, 13, PA)
K.rpose(me, 16, dict(la=(165, 25), ra=(165, 25), le=10, re=10, ll=(0, 16), rl=(0, 16), head=(48, 0, 0))); me.face(15, 'scream')   # "the LOOP"
K.rpose(me, 18, dict(la=(158, 30), ra=(160, 28), le=16, re=14, ll=(0, 16), rl=(0, 16), head=(46, 4, 0)))
K.rpose(me, FRAMES, dict(la=(165, 25), ra=(162, 27), le=10, re=12, ll=(0, 16), rl=(0, 16), head=(48, -3, 0)))
K.spray('spray', track, 1, FRAMES, per=3, speed=1.0, life=3, size=0.07, seed=9)

# ---- camera rides just ahead of my feet, looking back at my face (rolls with the trough as it curves up into the loop)
cam = B.cam((0, 0, 0), (0, 1, 0), lens=40)
for f in range(1, FRAMES + 1):
    sx = sb(f)
    pc, tc, nc = W.at_s(sx - 0.15); eye = pc - 0.69 * nc + nc * 1.3
    ph, th, nh = W.at_s(sx - me.h + 0.3); face = ph - 0.69 * nh + nh * 0.42
    look = face - th * 0.35 + nh * 0.05
    T.cam_key(cam, f, eye, look, lens=30 - 3 * min(1, f / 21), focus=(face - eye).length, fstop=3.2)
B.finish()
B.shake(cam, 1, FRAMES, amp=0.006, freq=8)

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
