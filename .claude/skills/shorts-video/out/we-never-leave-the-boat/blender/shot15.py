"""SHOT 15 (46.86-49.34 s): A golden pool chair. From the sun deck.  usage: /opt/bpy/bin/python shot15.py -- a|b|c|anim|<frame> [pct] [spp]
Continues shot 14 in the SAME set: dead boiler room + kit_q3.hollow_chute, the gold 'JamLounger' wedged diagonally at t=0.31 with
its coal heap behind (same model, pose and coal as shot 14). Louis (torch in his LEFT hand, visible beam, as in 14) crawls the last
metres up the steep duct, rises on his knees and swings the beam onto the chair: glint + gold bounce on "golden" (f6). The camera
flies up behind him to the chair. Cut (marker, f18) to his face from the chair side: angry, a glance up the chute towards the sun
deck far above ("From the sun deck"), then a glare and a clenched fist.
Voice: "A golden pool chair" 0.11-1.32 s (f1-16), "From the sun deck" 1.49-2.32 s (f18-28)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy, bmesh, random
from mathutils import Vector, Euler
import toolkit as T, blocky as B
import kit_q3 as K3
import kit_q4 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 30; KEYF = dict(a=1, b=12, c=FRAMES)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
moon = B.night()
H = W.boiler_room(lit=False)
T.anim_setup(FRAMES)
LT = K3.BoilerLights(H); LT.key(1, 0.0)                    # furnace dead (as in shots 11-14)
s.view_settings.exposure = 0.1                             # same exposure as shot 14
C = K3.hollow_chute(H); P = C['P']; FL = C['floor']; duct = C['duct']; LC = C['L']
yt = lambda t: -LC / 2 + t * LC                            # duct-local y of axis fraction t (0 = top, 1 = furnace); up-slope = -Y
R3 = duct.matrix_world.to_3x3()

# ---- the jam: identical to shot 14
jam = W.lounger('JamLounger', (0, yt(0.31), FL + 0.55), 0, gold=True, parent=duct)
jam.rotation_euler = (rad(-38), rad(12), rad(62))
rr = random.Random(11)
for i in range(30):
    tt = rr.uniform(0.12, 0.27); x = rr.uniform(-0.75, 0.75); z = FL + rr.uniform(0.05, 0.9) * (0.27 - tt) / 0.15
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rr.uniform(0.12, 0.22))
    o = T.mesh_obj(f'JamCoal{i}', bm, B.mat('CoalLump', '#1c1b1d', rough=0.85)); o.parent = duct
    o.location = (x, yt(tt), z); o.rotation_euler = (rr.random() * 3, rr.random() * 3, rr.random() * 3)
r2 = random.Random(5)                                      # denser heap behind (fills the gaps; same coal material)
for i in range(70):
    tt = r2.uniform(0.04, 0.27); x = r2.uniform(-0.8, 0.8); z = FL + r2.uniform(0.05, 1.7) * min(1.0, (0.29 - tt) / 0.12)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r2.uniform(0.14, 0.24))
    o = T.mesh_obj(f'JamCoalB{i}', bm, B.mat('CoalLump', '#1c1b1d', rough=0.85)); o.parent = duct
    o.location = (x, yt(tt), z); o.rotation_euler = (r2.random() * 3, r2.random() * 3, r2.random() * 3)

# ---- Louis (parented to the duct: rot 0 = facing up-slope), torch in his left hand with the visible beam
L = W.louis(); L.root.parent = duct
TR = K3.flashlight(L, 'L', energy=160, spot_deg=38); K3.beam_cone(TR, 3.4, 0.9, 0.9)
KN = dict(ll=(0, 4), rl=(0, 4), lk=92, rk=92, ra=(10, 10), re=20, body=(8, 0, 0))     # kneeling up on the slope, torch arm free
K.gkey(L, 1, (-0.3, yt(0.565), FL), 0, 'crawl_a', 'determined', la=(150, 0), le=10, head=(-80, 0, 0))
K.gkey(L, 3, (-0.3, yt(0.535), FL), 0, 'crawl_b', None, la=(140, 0), le=10, head=(-70, 0, 0))
K.gkey(L, 5, (-0.3, yt(0.51), FL), 0, 'stand', None, **dict(KN, la=(60, 0), le=30, body=(25, 0, 0), head=(-15, 0, 0)))
K.gkey(L, 6, (-0.3, yt(0.5), FL), 0, 'stand', 'shock', **dict(KN, la=(100, 4), le=0, body=(-6, 0, 0), head=(-12, 0, 0), ra=(30, 30), re=40))
K.gkey(L, 8, (-0.3, yt(0.5), FL), 0, 'stand', None, **dict(KN, la=(94, 4), le=4, body=(-2, 0, 0), head=(-8, 0, 0), ra=(25, 25), re=35))
K.gkey(L, 12, (-0.3, yt(0.495), FL), 0, 'stand', 'angry', **dict(KN, la=(92, 4), le=6, body=(6, 0, 0), head=(-4, 0, 0), ra=(15, 15), re=60))
K.gkey(L, 17, (-0.3, yt(0.494), FL), 0, 'stand', None, **dict(KN, la=(90, 4), le=8, body=(8, 0, 0), head=(-2, 0, 4), ra=(15, 15), re=70))
K.gkey(L, 19, (-0.3, yt(0.494), FL), 0, 'stand', 'angry', **dict(KN, la=(35, 14), le=40, body=(2, 0, 0), head=(-6, 0, 0), ra=(40, 10), re=100))
K.gkey(L, 22, (-0.3, yt(0.494), FL), 0, 'stand', 'frown', **dict(KN, la=(35, 14), le=40, body=(-4, 0, 0), head=(-8, -10, 0), ra=(40, 10), re=110))   # glance up the chute
K.gkey(L, 25, (-0.3, yt(0.494), FL), 0, 'stand', None, **dict(KN, la=(35, 14), le=40, body=(-4, 0, 0), head=(-7, -12, 0), ra=(40, 10), re=110))
K.gkey(L, 27, (-0.3, yt(0.492), FL), 0, 'stand', 'angry', **dict(KN, la=(32, 14), le=42, body=(4, 0, 0), head=(-6, 0, 4), ra=(70, 5), re=125))  # glare + fist
K.gkey(L, 30, (-0.3, yt(0.49), FL), 0, 'stand', None, **dict(KN, la=(32, 14), le=42, body=(5, 0, 0), head=(-6, 0, 5), ra=(72, 5), re=128))

# warm bounce off the gold onto Louis once the beam hits it, a soft key on the chair
def dw(p): return duct.matrix_world @ Vector(p)
gb = K.point('GoldBounce', dw((0.1, yt(0.38), 0.3)), 0.0, (1.0, 0.75, 0.35), 0.5)
for f, e in ((1, 0.0), (5, 0.0), (7, 30.0), (30, 26.0)): gb.data.energy = e; gb.data.keyframe_insert('energy', frame=f)
ck = K.point('ChairKey', dw((0.6, yt(0.44), 0.8)), 0.0, (1.0, 0.92, 0.8), 0.2)
for f, e in ((1, 6.0), (5, 6.0), (7, 26.0), (30, 22.0)): ck.data.energy = e; ck.data.keyframe_insert('energy', frame=f)

# ---- camera A: behind and above him (as shot 14 ended), flies up over his right shoulder to the chair
camA = B.cam(P(0.72, 0.45, 0.45), P(0.31, 0.0, -0.2), lens=22); camA.name = 'CamChute'; camA.data.clip_start = 0.02
T.cam_key(camA, 1, P(0.84, 0.5, 0.6), P(0.31, 0.15, -0.2), lens=24, focus=4.2, fstop=4)
T.cam_key(camA, 6, P(0.80, 0.52, 0.64), P(0.31, 0.15, -0.25), lens=26, focus=3.9)
T.cam_key(camA, 11, P(0.74, 0.52, 0.66), P(0.31, 0.12, -0.3), lens=28, focus=3.3)
T.cam_key(camA, 17, P(0.66, 0.5, 0.66), P(0.31, 0.1, -0.3), lens=30, focus=2.6)
cf = K.point('CamFillA', (0.15, 0.25, 0.1), 0.0, (0.7, 0.75, 1.0), 0.3, camA)        # same rider fill as shot 14
for f, e in ((1, 45.0), (17, 45.0)): cf.data.energy = e; cf.data.keyframe_insert('energy', frame=f)
bpy.context.view_layer.update()
gp = jam.matrix_world @ Vector((0.4, -0.95, 0.45))
gl = T.flare('Glint', 0.32, gp, (1.0, 0.86, 0.45), strength=14, star=1.0, cam=camA)
for f, sc in ((1, 0.6), (4, 0.4), (6, 1.4), (8, 0.7), (12, 1.0), (14, 0.6), (17, 0.8), (18, 0.001)):
    gl.scale = (sc,) * 3; gl.keyframe_insert('scale', frame=f)

# ---- camera B: from the chair side, onto his face (offsets in duct space: -Y = up-slope)
def head_at(f):
    s.frame_set(f); bpy.context.view_layer.update()
    return L.head.matrix_world @ Vector((0, 0, L.hh * 0.45))
camB = B.cam(P(0.4, 0.5, 0.3), P(0.5, 0, 0), lens=28); camB.name = 'CamFace'; camB.data.clip_start = 0.02
camB.parent = duct                                          # keyed in duct space: 'up' = the duct's up, so he stands upright in frame
DI = duct.matrix_world.inverted()
for f, off, lens in ((18, (0.62, -1.55, 0.06), 27), (24, (0.55, -1.32, 0.05), 29), (30, (0.48, -1.12, 0.04), 31)):
    hp = DI @ head_at(f); cp = hp + Vector(off)
    T.cam_key(camB, f, cp, hp, lens=lens, focus=Vector(off).length - 0.18, fstop=2.8)
cfb = K.point('CamFillB', (0.1, 0.2, 0.05), 14.0, (1.0, 0.8, 0.5), 0.3, camB)        # gold-tinted bounce on his face
K.cuts([(1, camA), (18, camB)])
B.finish()
B.shake(camA, 1, 17, amp=0.006, freq=3)
B.shake(camB, 26, 30, amp=0.008, freq=5, seed=2)

DD = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    K.markers_for_anim(); T.render_anim(os.path.join(DD, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f); K.cam_at(s, f)
    out = os.path.join(DD, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
