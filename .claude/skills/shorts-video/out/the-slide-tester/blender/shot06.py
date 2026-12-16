"""SHOT 06 (18.91-21.23 s): Greg is standing really far away.
usage: /opt/bpy/bin/python shot06.py -- a|b|c|anim|<frame> [pct] [spp]
Starts on shot 05's exact close-up of Greg (85 mm, thumbs up). The camera flies BACK very fast (dolly + zoom out) along +Y over
the park (snack bar, pool, loop) and lands at the FOOT OF THE STAIRS behind... in front of me: tiny Greg is still giving two
thumbs up by the far entrance gate (centre of frame); me, in the foreground, has been staring back at him, then turns his flat,
unimpressed face to us and holds the beat (slow blink)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
import kit_q2 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 28; KEYF = dict(a=1, b=11, c=25)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.sky()
H = W.park(detail=0.5, kiddie=False, twisty=False, props=True)
K.gate_greenery()
T.anim_setup(FRAMES)
K.entrance_walk(FRAMES)

# ---- Greg: exactly shot 05's last pose, then keeps the two thumbs up (little proud bounces)
g = W.greg(); P = K.GREG; R = K.GREG_ROT
cb = K.clip_under_arm(g, 'cb')
tL, tR = K.thumb(g, 'L'), K.thumb(g, 'R'); K.thumb_key(tL, 1); K.thumb_key(tR, 1)
tp = K.thumbs_pose
g.at(1, P, R, 'stand', 'grin', **tp(1.0, 0.5), head=(2, 0, 0), body=(2, 0, 0))
g.at(4, P, R, 'stand', None, **tp(1.05, 0.8), head=(-4, 0, 3), body=(4, 0, 0))
for k, f in enumerate(range(8, FRAMES + 1, 5)):
    g.at(f, P, R, 'stand', None, **tp(1.0, 0.8 if k % 2 else 0.3), head=(-5 if k % 2 else 3, 0, 3 if k % 2 else -2), body=(4 if k % 2 else 1, 0, 0),
         lift=0.03 if k % 2 else 0.0)

# ---- me at the foot of the stairs: staring back at tiny Greg, then turns to us, flat, and blinks
h = W.hero(); HP = (8.1, 37.3, 0)
h.at(1, HP, 98, 'stand', 'flat', la=(0, 4), ra=(0, 4), le=6, re=6, head=(-4, -78, 0))      # body sideways, head turned back to Greg
h.at(21, HP, 98, 'stand', None, la=(0, 4), ra=(0, 4), le=6, re=6, head=(-2, -80, 2))       # "away": still staring
h.at(22, HP, 108, 'stand', None, la=(2, 6), ra=(2, 6), le=8, re=8, head=(-2, -62, 0))       # anticipation
h.at(24, HP, 181, 'stand', None, la=(-6, 8), ra=(-6, 8), le=10, re=10, head=(2, 6, -3))     # snap round to us (overshoot)
h.at(25, HP, 175, 'stand', 'flat', la=(0, 5), ra=(0, 5), le=8, re=8, head=(4, 0, -4))
h.at(FRAMES, HP, 175, 'stand', None, la=(0, 5), ra=(0, 5), le=8, re=8, head=(5, 0, -5))
h.face(26, 'sleep'); h.face(27, 'flat')                                                     # slow, unimpressed blink

# ---- a little life round the pool (kept off the camera -> Greg sight line)
W.extras([('guest', 0, (-9.6, -3.0, 0), 90, 'idle', 'smile'), ('kid', 1, (-9.2, 4.5, 0), 70, 'cheer|stand', 'grin'),
          ('guest', 3, (13.0, -2.0, 0), -90, 'idle', 'smile'), ('kid', 5, (12.4, 2.0, 0), -100, 'wave_a|wave_b', 'grin'),
          ('guest', 2, (-4.0, -20.5, 0), 20, 'drink', 'smile')], 1, FRAMES)

# ---- camera: shot 05's close-up -> flies back +Y over the park (dolly + zoom out) -> lands at the stair foot
cam = B.cam(K.CAM05_END['loc'], K.CAM05_END['look'], lens=85, focus=5.0, fstop=2.0)
GL = K.GREG_LOOK; GF = P + Vector((0, 0, 1.0))
K.cam05_end_key(cam, 1)
def ck(f, loc, look, lens, fstop, focus=None):
    loc = Vector(loc); T.cam_key(cam, f, loc, look, lens=lens, focus=focus or (Vector(look) - loc).length, fstop=fstop)
ck(3, (5.55, -51.5, 1.95), GL, 72, 2.4)
ck(7, (5.8, -40.0, 4.2), GL, 42, 5.0)
ck(11, (6.2, -18.0, 7.6), GL + Vector((0, 0, -0.2)), 29, 11)
ck(15, (7.4, 12.0, 7.0), GF, 28, 16)
ck(18, (8.6, 31.0, 3.8), GF, 36, 16)
ck(21, (8.4, 40.9, 2.35), GF + Vector((0, 0, -8.0)), 45, 16, focus=3.6)
ck(FRAMES, (8.42, 41.1, 2.37), GF + Vector((0.02, 0, -8.2)), 46, 16, focus=3.8)

B.finish()

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
