"""SHOT 05 (16.95-18.91 s): Greg says it's totally safe.
usage: /opt/bpy/bin/python shot05.py -- a|b|c|anim|<frame> [pct] [spp]
Tight 85 mm close-up of Greg, very shallow DOF (soft green/blue background). Big grin, clipboard tucked under his left arm.
"Greg says" he talks and pops up two thumbs; "totally" he pumps them at us; "safe" a firm nod. Slow push in, slight arc.
(He is really standing by the ENTRANCE GATE far south, y -58: shot 06 starts on this exact framing and flies back.)"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
import kit_q2 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 24; KEYF = dict(a=7, b=13, c=19)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.sky()
H = W.park(detail=0.5, kiddie=False, twisty=False, props=False)
K.gate_greenery()
T.anim_setup(FRAMES)

# ---- Greg: talks, two thumbs up (pop), pump on "totally" (f12), firm nod on "safe" (f18)
g = W.greg(); P = K.GREG; R = K.GREG_ROT
cb = K.clip_under_arm(g, 'cb')
tL, tR = K.thumb(g, 'L'), K.thumb(g, 'R')
tp = K.thumbs_pose
g.at(1, P, R, 'stand', 'grin', la=(8, 4), ra=(10, 8), le=22, re=26, head=(-3, 4, 2))
g.at(3, P, R, 'stand', 'open', la=(4, 4), ra=(-6, 10), le=30, re=36, head=(-6, 2, 0), body=(-2, 0, 0), lift=-0.02)   # "Greg says" (anticipation)
g.at(5, P, R, 'stand', 'grin', **tp(1.15), head=(-8, 0, -4), body=(-5, 0, 0))                                         # POP: thumbs up (overshoot)
K.thumb_key(tL, 5); K.thumb_key(tR, 5)
g.at(7, P, R, 'stand', None, **tp(1.0), head=(-2, 0, -2), body=(-2, 0, 0))
g.at(9, P, R, 'stand', 'open', **tp(1.0), head=(-4, -3, 0), body=(-2, 0, 0))                                         # talking
g.at(10, P, R, 'stand', 'grin', **tp(1.0), head=(-3, -2, 0), body=(-2, 0, 0))
g.at(11, P, R, 'stand', None, **tp(0.9, -0.3), head=(-6, 0, 0), body=(-4, 0, 0))                                    # wind-up
g.at(13, P, R, 'stand', 'grin', **tp(1.05, 1.0), head=(4, 0, 3), body=(7, 0, 0))                                    # "totally": pump at us
g.at(15, P, R, 'stand', None, **tp(1.0, 0.5), head=(0, 0, 2), body=(3, 0, 0))
g.at(17, P, R, 'stand', None, **tp(1.0, 0.4), head=(-12, 0, 0), body=(1, 0, 0))                                     # chin up ...
g.at(19, P, R, 'stand', 'grin', **tp(1.0, 0.6), head=(20, 0, 0), body=(5, 0, 0))                                   # "safe": firm nod
g.at(21, P, R, 'stand', 'grin', **tp(1.0, 0.5), head=(-3, 0, 0), body=(2, 0, 0))
g.at(23, P, R, 'stand', None, **tp(1.0, 0.5), head=(6, 0, 0), body=(2, 0, 0))
g.at(FRAMES, P, R, 'stand', None, **tp(1.0, 0.5), head=(2, 0, 0), body=(2, 0, 0))

# ---- camera: slow push in with a slight arc, 85 mm, very shallow DOF
c = K.CAM05_END
cam = B.cam(c['loc'], c['look'], lens=80, focus=4.0, fstop=c['fstop'])
L0 = c['loc'] + Vector((0.5, 0.7, 0.05))
T.cam_key(cam, 1, L0, c['look'] + Vector((0, 0, 0.02)), lens=80, focus=(c['look'] - L0).length, fstop=c['fstop'])
K.cam05_end_key(cam, FRAMES)

B.finish()

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
