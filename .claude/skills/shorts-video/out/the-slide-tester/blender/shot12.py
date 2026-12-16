"""SHOT 12 (33.53-37.58 s): I go upside down, lose a flip-flop, and fly out the bottom way too fast.
usage: /opt/bpy/bin/python shot12.py -- a|b|c|anim|<frame> [pct] [spp]
Me rides the LOOP (camera flies inside the loop with him: the world turns over). Screaming up the far side, upside down at the
top (~fr 10-15, slows: hang). On "lose a flip-flop": his right leg kicks, POP, the RIGHT yellow flip-flop flies off his foot,
spinning, right past the camera, and drops to the deck (hero.flip['R'] + 'hero.ffsR' hidden from fr 16 on). He looks at his
bare foot (worried), screams down the far side, braces on the runout and LAUNCHES off the lip (fr 36) way too fast, flat on his
back, arms and legs out, high over the main pool (ends airborne at about (1.5, -1.4, 1.9), heading -Y ~11 m/s, falling).
Camera: chase inside the loop -> swings out beside the runout -> pans with the launch over the pool (moving -Y, like shot 13).
Track: s 44.2 -> lip 86.0 (continues shot 11)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector, Matrix, Euler
import toolkit as T, blocky as B
import kit_q3 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 49; KEYF = dict(a=12, b=17, c=46)
LIP = 36; POP = 16
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.sky()
H = W.park(detail=0.5, kiddie=False, twisty=False)
T.anim_setup(FRAMES)

sb = K.curve([(1, 44.2), (6, 51.5), (11, 57.6), (14, 59.6), (17, 61.8), (23, 70.0), (29, 77.5), (LIP, 86.0)])
me = W.hero()
track = K.ride_fn(me, 1, LIP, sb)
# ---- acting on the slide
UP = dict(la=(165, 25), ra=(160, 30), le=12, re=16, ll=(0, 16), rl=(0, 16), head=(45, 0, 0))
PA = dict(la=(150, 35), ra=(110, 55), le=30, re=50, ll=(10, 14), rl=(-5, 14), lk=20, rk=5, head=(40, -12, 0))
PB = dict(la=(110, 55), ra=(150, 35), le=50, re=30, ll=(-5, 14), rl=(10, 14), lk=5, rk=20, head=(40, 12, 0))
STIFF = dict(la=(90, 70), ra=(90, 70), le=5, re=5, ll=(0, 14), rl=(0, 14), head=(30, 0, 0))
K.rpose(me, 1, UP); me.face(1, 'scream')
K.rpose(me, 4, PA); K.rpose(me, 7, PB)
K.rpose(me, 10, STIFF); me.face(10, 'shock')                                  # upside down: frozen stiff
K.rpose(me, 13, STIFF, la=(95, 75), ra=(85, 68))
K.rpose(me, 14, STIFF, rl=(-12, 10), rk=40)                                   # anticipation: knee bends...
K.rpose(me, POP, STIFF, rl=(38, 12), rk=0)                                    # ...KICK: the flip-flop pops off
K.rpose(me, 18, STIFF, rl=(10, 14), head=(52, -20, 0)); me.face(18, 'worried')   # looks at his bare foot
K.rpose(me, 21, STIFF, rl=(5, 14), head=(52, -24, 0))
K.rpose(me, 23, PA); me.face(23, 'scream')
K.rpose(me, 25, PB); K.rpose(me, 27, PA)
K.rpose(me, 30, K.CROSS, head=(30, 0, 0), le=140, re=140)                     # braces on the runout
K.rpose(me, 34, K.CROSS, head=(34, 0, 0), le=140, re=140)
# ---- the launch: free flight off the lip (ballistic, body levels out flat on the back, arms + legs out)
bpy.context.view_layer.update()
r0 = me.root.location.copy(); e0 = me.root.rotation_euler.copy()             # (LIP pose, keyed by ride_fn)
_, t_lip, n_lip = W.at_s(86.0)
v = Vector((0, -11.0, 0)) + Vector((0, 0, 4.6))
Zf = Vector((0, 1, 0.12)).normalized(); Yf = Vector((0, 0, -1)); Xf = Yf.cross(Zf); Yf = Zf.cross(Xf)
E_flat = Matrix((Xf, Yf, Zf)).transposed().to_euler('XYZ', e0)
for f in range(LIP + 1, FRAMES + 1):
    tt = (f - LIP) / 12.0
    me.root.location = r0 + v * tt + Vector((0, 0, -4.9 * tt * tt))
    u = min(1.0, (f - LIP) / 5.0); u = u * u * (3 - 2 * u)
    q = e0.to_quaternion().slerp(E_flat.to_quaternion(), u)
    wob = Euler((0, rad(4 * math.sin(f * 0.9)), 0)).to_quaternion()
    me.root.rotation_euler = (q @ wob).to_euler('XYZ', me.root.rotation_euler)
    me.root.keyframe_insert('location', frame=f); me.root.keyframe_insert('rotation_euler', frame=f)
FLY = dict(la=(15, 88), ra=(15, 88), le=8, re=8, ll=(0, 28), rl=(0, 28), head=(35, 0, 0))
K.rpose(me, LIP, K.CROSS, head=(40, 0, 0), le=140, re=140); me.face(LIP, 'scream')
K.rpose(me, LIP + 2, FLY, la=(25, 100), ra=(25, 100), ll=(0, 34), rl=(0, 34))   # arms + legs fly open (overshoot)
K.rpose(me, LIP + 5, FLY)
K.rpose(me, LIP + 9, FLY, la=(10, 84), ra=(18, 92), head=(30, 6, 0))
K.rpose(me, FRAMES, FLY, la=(18, 90), ra=(10, 86), head=(32, -4, 0)); me.face(LIP + 6, 'shock')

# ---- spray: off the feet on the runout + a sheet off the lip
K.spray('spray', track, 27, LIP - 1, per=3, speed=1.0, life=3, size=0.07, seed=4)
K.spray('lipspray', {f: track[LIP] for f in range(LIP - 1, LIP + 2)}, LIP, LIP + 1, per=10, speed=1.6, life=6, size=0.1, seed=8)

# ---- the flip-flop: hide the right sole + strap at POP, a free copy flies off spinning, past the camera, onto the deck
for o in (me.flip['R'], bpy.data.objects['hero.ffsR']):
    B.show(o, 1, True); B.show(o, POP, False)
s.frame_set(POP); bpy.context.view_layer.update()
mw = me.flip['R'].matrix_world.copy()
ff = B.empty('flyflop', mw.translation)
for src in (me.flip['R'], bpy.data.objects['hero.ffsR']):
    cp = src.copy(); cp.data = src.data.copy(); T.link(cp); cp.animation_data_clear()
    cp.parent = ff; cp.matrix_parent_inverse = Matrix.Identity(4)
    cp.matrix_basis = Matrix.Translation(-mw.translation) @ src.matrix_world.copy()
    cp.hide_render = False
B.show(ff, 1, False); B.show(ff, POP, True)
_, tp, npp = W.at_s(sb(POP))
p0 = mw.translation.copy()
def mid(f):
    p, t, n = W.at_s(sb(f) - 0.85); return p - 0.69 * n + n * 0.3, t, n
def chase(f):           # chase-camera position inside the loop (offset toward the loop centre and to +X)
    c, t, n = mid(f); w = min(1.0, max(0.0, (f - 1) / 6.0))
    h = math.sin(math.pi * min(1.0, max(0.0, (f - 9) / 14.0)))      # over the top: drop toward the loop centre, less side offset
    return c, c + n * (3.3 + 0.4 * (1 - w) + 0.9 * h) + Vector((2.6 + 1.2 * (1 - w) - 1.0 * h, 0, 0)) - t * 0.8, n
vf = Vector((3.4, 0, 0)) + npp * 1.6 + tp * 8.0                 # pops out over the trough's +X rim into open sky
land = None
for f in range(1, FRAMES + 1):
    tt = max(0, f - POP) / 12.0
    p = p0 + vf * tt + Vector((0, 0, -4.9 * tt * tt))
    if land is None and p.z < 0.03: land = (f, p.copy())
    k = f if land is None else land[0]
    ff.rotation_euler = Euler((rad(30 * max(0, k - POP)), rad(-16 * max(0, k - POP)), rad(9 * max(0, k - POP))))
    if land is not None:                    # lies flat on the deck where it fell
        p = Vector((land[1].x, land[1].y, 0.03)); ff.rotation_euler = Euler((0, 0, rad(12 * (k - POP))))
    ff.location = p
    ff.keyframe_insert('location', frame=f); ff.keyframe_insert('rotation_euler', frame=f)
print('FLIPFLOP lands', land)
K.puff('pop', p0, POP, size=0.16, n=7)

# ---- camera: chase inside the loop (offset toward the centre and to +X) -> out beside the runout -> pan with the launch
cam = B.cam((0, 0, 0), (0, 1, 0), lens=22)
for f in range(1, 27):
    c, cp_, n = chase(f)
    T.cam_key(cam, f, cp_, c + n * 0.2, lens=20, focus=(cp_ - c).length, fstop=4)
c30, _, _ = mid(30)
T.cam_key(cam, 30, Vector((5.2, 16.4, 5.4)), c30, lens=22, focus=(Vector((5.2, 16.4, 5.4)) - c30).length, fstop=5)
T.cam_key(cam, 34, Vector((4.4, 7.6, 6.0)), Vector((1.5, 12.6, 2.7)), lens=24, focus=6.6, fstop=5)     # in front, high: he comes at us
bpy.context.view_layer.update()
for f in range(LIP + 2, FRAMES + 1, 2) if (FRAMES - LIP) % 2 == 0 else list(range(LIP + 2, FRAMES, 2)) + [FRAMES]:
    s.frame_set(f); bpy.context.view_layer.update()
    body = me.pelvis.matrix_world.translation.copy()
    cpos = Vector((5.4 + 0.06 * (f - LIP), body.y + 2.4 - 0.1 * (f - LIP), 3.8))
    T.cam_key(cam, f, cpos, body + Vector((0, 0.2, 0.1)), lens=26, focus=(cpos - body).length, fstop=5)

B.finish()
K.linear([ff])
B.shake(cam, POP, POP + 3, amp=0.01, freq=8, seed=2)
B.shake(cam, LIP, LIP + 4, amp=0.012, freq=8, seed=5)

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
