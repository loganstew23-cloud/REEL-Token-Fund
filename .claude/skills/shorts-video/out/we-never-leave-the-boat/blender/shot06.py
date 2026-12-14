"""SHOT 06 (19.87-24.52 s): It's a hundred and twenty degrees down here. We shovel coal fourteen hours a day.
usage: /opt/bpy/bin/python shot06.py -- a|b|c|anim|<frame> [pct] [spp]
fr 1-12  close on the pressure/heat gauge: the needle swings hard into the red over the glowing '120°' sign.
fr 12-27 the camera drops to Louis: sweating, he fans his face with his free hand, shovel in the other, tired face.
fr 27-56 Louis and 3 workers shovel coal into the roaring furnace in rhythm (dig - heave - throw), coal lumps fly into the
         mouth with spark bursts; the camera swings round behind them to the '14 HRS' board over the fire ('fourteen hours')."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, kit_q2 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 56; KEYF = dict(a=1, b=22, c=FRAMES)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
H = W.boiler_room(lit=True)
K.fix_boiler(H); K.door_wide(H); K.board_lamp(H); K.furnace_bunk(H)
K.gauge_red(H)
MOUTH = H['furnace_mouth']; INTO = MOUTH + Vector((0, 0.9, -0.2))

# ---- the shovel line: an arc round the furnace mouth, each with a small coal heap in front
def spot(a, r):
    return Vector((math.sin(rad(a)) * r, MOUTH.y - math.cos(rad(a)) * r, 0))
cast = []
louis = W.louis(); cast.append((louis, -52, 2.55))
for i, (a, r) in enumerate([(-17, 2.45), (18, 2.5), (54, 2.6)]):
    cast.append((W.worker(i), a, r))
T.anim_setup(FRAMES)

def facing(p, q):
    """rot_z (deg) that makes a Blocky at p face q (Blocky faces -Y at 0)."""
    d = Vector(q) - Vector(p); return math.degrees(math.atan2(d.x, -d.y))

blades = []
for k, (c, a, r) in enumerate(cast):
    p = spot(a, r); rz = facing(p, MOUTH)
    K.coal_heap(f'heap{k}', spot(a, r - 1.05), n=12, r=0.45, seed=k + 3)
    sh, blade, ld = K.grip_shovel(c)
    blades.append((c, p, rz, blade, ld))

# ---- Louis, act 1: sweating, fans his face (turned to the camera), shovel resting
L, LP, LRZ, LB, LLD = blades[0]
toward_cam = facing(LP, (-3.9, -0.3, 0))
L.at(1, LP, toward_cam, 'tired', 'tired', ra=(8, 6), re=20)
L.at(12, LP, toward_cam, 'tired', 'tired', ra=(8, 6), re=20)
fan = dict(la=(100, -25, 0), le=115, ra=(8, 6), re=20, head=(8, 0, 6), body=(4, 0, 0))
for j, f in enumerate(range(14, 27, 2)):
    L.at(f, LP, toward_cam, 'stand', None, **dict(fan, la=(100 + (10 if j % 2 else -5), -22 - (28 if j % 2 else -8), 0)))
L.face(14, 'tired'); L.face(19, 'frown'); L.face(24, 'tired')
K.sweat(L, 3, 54, every=4, seed=5)

# ---- the rhythm (12-frame cycle): dig (scoop) -> heave (lift, anticipation) -> throw (release) -> follow-through
DIG = dict(la=(62, -8, 0), ra=(40, 0, 0), le=30, re=70, ll=(32, 0), rl=(-12, 0), lk=50, rk=22, body=(34, -12, 0), head=(-10, 0, 0), lift=-0.14)
HEAVE = dict(la=(48, -6, 0), ra=(18, 0, 0), le=60, re=95, ll=(20, 0), rl=(-14, 0), lk=35, rk=20, body=(12, -20, 0), head=(-6, 0, 0), lift=-0.08)
THROW = dict(la=(118, -6, 0), ra=(96, 0, 0), le=18, re=30, ll=(8, 0), rl=(-24, 0), lk=8, rk=18, body=(-6, 14, 0), head=(-16, 0, 0), lift=0.02)
FOLLOW = dict(la=(100, -6, 0), ra=(82, 0, 0), le=26, re=40, ll=(10, 0), rl=(-20, 0), lk=12, rk=16, body=(-2, 10, 0), head=(-10, 0, 0))
cycles = [29, 41, 53]
for k, (c, p, rz, blade, ld) in enumerate(blades):
    off = [0, 1, 0, 1][k]
    if k > 0:   # workers already at it from frame 1 (background of the Louis beat)
        for f0 in (-7, 5, 17):
            for df, P in ((0, DIG), (3, HEAVE), (6, THROW), (8, FOLLOW)):
                if 1 <= f0 + off + df <= FRAMES: c.at(f0 + off + df, p, rz, 'stand', None, **P)
        c.at(1, p, rz, 'stand', None, **HEAVE)
        c.face(1, ['tired', 'frown', 'tired'][k - 1]); c.face(20, ['frown', 'tired', 'frown'][k - 1])
    else:
        c.at(27, p, rz, 'stand', None, **HEAVE)       # turns back to the fire with a grunt
    for f0 in cycles:
        for df, P in ((0, DIG), (3, HEAVE), (6, THROW), (8, FOLLOW)):
            f = f0 + off + df
            if f <= FRAMES: c.at(f, p, rz, 'stand', None, **P)
    if k == 0: c.face(28, 'determined'); c.face(40, 'tired'); c.face(46, 'frown')
    else: c.face(30, 'determined' if k == 2 else 'tired'); c.face(44, 'tired' if k == 2 else 'frown')
    K.sweat(c, 2 + k, 54, every=6, seed=k * 3 + 1, beads=2) if k else None

# coal load on the blade from the scoop to the release; lumps fly from the blade into the mouth; sparks burst out
starts = [-7, 5, 17] + cycles
for k, (c, p, rz, blade, ld) in enumerate(blades):
    off = [0, 1, 0, 1][k]
    K.load(ld, 1, False)
    for n, f0 in enumerate(starts):
        if k == 0 and f0 < 27: continue
        fd, ft = f0 + off + 1, f0 + off + 6
        if ft < 1 or ft > FRAMES - 1: continue
        if fd >= 1: K.load(ld, fd, True)
        K.load(ld, ft, False)
        p0 = K.blade_world(blade, ft)
        K.fly_coal(f'fly{k}_{n}', p0, INTO + Vector((p.x * 0.12, 0, 0)), ft, min(FRAMES, ft + 4), n=3, arc=0.7, seed=k * 10 + n)
        if ft + 4 <= FRAMES: K.sparks(f'spk{k}_{n}', MOUTH + Vector((p.x * 0.15, -0.05, 0.1)), ft + 4, n=6, seed=k * 7 + n)

# ---- gauge: needle swings into the red (overshoot, settle, tremble); fire flickers
nd = H['gauge_needle']
for f, a in ((1, -62), (3, -66), (9, 74), (11, 63), (13, 70), (16, 66), (22, 69), (56, 67)):
    nd.rotation_euler = (0, rad(a), 0); nd.keyframe_insert('rotation_euler', frame=f)
K.flame_flicker(H, 1, FRAMES, base=2800)
bpy.data.objects['BoilerFill'].data.energy *= 1.3

# ---- camera: gauge close-up -> drop to Louis fanning -> swing round behind the line to the fire and the 14 HRS board
W.extras(W.BOILER_CROWD, 1, FRAMES)                  # more people (user 2026-12-14): the boiler room is packed
cam = B.cam((-6.1, 5.3, 4.3), (-6.5, 7.9, 4.2), lens=24)
cam.data.clip_start = 0.05
T.cam_key(cam, 1, Vector((-6.15, 5.35, 4.45)), Vector((-6.5, 7.9, 4.25)), lens=26, focus=2.6, fstop=4.0)
T.cam_key(cam, 9, Vector((-6.3, 5.75, 4.25)), Vector((-6.5, 7.9, 4.15)), lens=26, focus=2.2, fstop=4.0)
T.cam_key(cam, 17, Vector((-3.95, -0.05, 1.7)), Vector((-2.4, 1.85, 1.35)), lens=28, focus=2.4, fstop=4.0)
T.cam_key(cam, 26, Vector((-3.75, -0.45, 1.55)), Vector((-2.3, 1.75, 1.3)), lens=28, focus=2.6, fstop=4.0)
T.cam_key(cam, 40, Vector((-3.9, -2.3, 1.8)), Vector((0.6, 2.8, 1.7)), lens=22, focus=5.0, fstop=5.0)
T.cam_key(cam, FRAMES, Vector((-1.2, -4.6, 2.2)), Vector((2.6, 5.6, 2.9)), lens=18, focus=8.0, fstop=5.0)
B.finish()
B.shake(cam, 9, 15, amp=0.012, freq=6)

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
