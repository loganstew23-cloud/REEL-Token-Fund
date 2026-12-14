"""SHOT 15 (46.86-49.34 s): A golden pool chair. From the sun deck.  usage: /opt/bpy/bin/python shot15.py -- a|b|c|anim|<frame> [pct] [spp]
Inside the dark coal chute: Louis crawls up with his torch, rises on his knees and swings the beam up - it hits a GOLD pool lounger
jammed across the duct with coal piled behind it (glint on "golden", f6). Camera flies over his shoulder to the chair. Cut (marker, f18)
to his face from the chair side: angry, he glances up the chute towards the sun deck ("From the sun deck"), then glares.
Voice: "A golden pool chair" 0.11-1.32 s (f1-16), "From the sun deck" 1.49-2.32 s (f18-28)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy, random
from mathutils import Vector, Euler
import toolkit as T, blocky as B
import kit_q4 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 30; KEYF = dict(a=1, b=12, c=FRAMES)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
moon = B.night(); moon.data.energy = 0.0                                  # sealed duct: no moonlight
bg = s.world.node_tree.nodes['Background']; bg.inputs['Strength'].default_value = 0.08
T.HAZE[:] = [B.lin('#0c0806'), 6.0, 16.0, 0.6]                           # far duct fades to black
D = K.Duct((0, 0, 0), slope=24, y0=-5, y1=11)

# ---- the jam: gold lounger wedged diagonally across the duct, coal heaped behind it
chair = W.lounger('JamChair', (0, 0, 0), 0, gold=True, parent=D.root)
chair.location = (0.0, 3.35, 0.62)
chair.rotation_euler = (Euler((rad(-35), 0, 0)).to_matrix() @ Euler((rad(30), 0, rad(90))).to_matrix()).to_euler()
coal = K.coal_plug(D.root, 3.75, 7.5, n=150, seed=4, mat=K.coal_mat(), mass=True)
for i, (x, z) in enumerate(((-0.55, 0.2), (0.6, 0.3), (-0.2, 0.15), (0.35, 1.5), (-0.6, 1.3))):   # lumps caught in the chair frame
    o = K.coal_plug(D.root, 3.55, 3.7, n=1, seed=20 + i, name=f'caught{i}', mat=K.coal_mat())[0]; o.location = (x, 3.6, z)

# ---- Louis + torch
L = W.louis(); L.root.parent = D.root
torch, beam = K.flashlight(L, 'R', energy=650, spot=32)
KN = dict(ll=(0, 4), rl=(0, 4), lk=92, rk=92, la=(10, 10), le=20, body=(8, 0, 0))     # kneeling up, torch arm free
K.gkey(L, 1, (-0.35, -0.1, 0), 180, 'crawl_a', 'determined', ra=(118, 0), re=20)
K.gkey(L, 3, (-0.35, 0.3, 0), 180, 'crawl_b', None, ra=(110, 0), re=20)
K.gkey(L, 5, (-0.35, 0.6, 0), 180, 'stand', None, **dict(KN, ra=(60, 0), re=30, body=(25, 0, 0), head=(-15, 0, 0)))
K.gkey(L, 6, (-0.35, 0.7, 0), 180, 'stand', 'shock', **dict(KN, ra=(100, 4), re=0, body=(-6, 0, 0), head=(-12, 0, 0), la=(30, 30), le=40))
K.gkey(L, 8, (-0.35, 0.7, 0), 180, 'stand', None, **dict(KN, ra=(94, 4), re=4, body=(-2, 0, 0), head=(-8, 0, 0), la=(25, 25), le=35))
K.gkey(L, 12, (-0.35, 0.75, 0), 180, 'stand', 'angry', **dict(KN, ra=(92, 4), re=6, body=(6, 0, 0), head=(-4, 0, 0), la=(15, 15), le=60))
K.gkey(L, 17, (-0.35, 0.77, 0), 180, 'stand', None, **dict(KN, ra=(90, 4), re=8, body=(8, 0, 0), head=(-2, 0, 4), la=(15, 15), le=70))
K.gkey(L, 19, (-0.35, 0.77, 0), 180, 'stand', 'angry', **dict(KN, ra=(35, 14), re=40, body=(2, 0, 0), head=(-6, 0, 0), la=(40, 10), le=100))
K.gkey(L, 22, (-0.35, 0.77, 0), 180, 'stand', 'frown', **dict(KN, ra=(35, 14), re=40, body=(-4, 0, 0), head=(-12, 6, 0), la=(40, 10), le=110))   # glance up the chute
K.gkey(L, 25, (-0.35, 0.77, 0), 180, 'stand', None, **dict(KN, ra=(35, 14), re=40, body=(-4, 0, 0), head=(-11, 8, 0), la=(40, 10), le=110))
K.gkey(L, 27, (-0.35, 0.79, 0), 180, 'stand', 'angry', **dict(KN, ra=(32, 14), re=42, body=(4, 0, 0), head=(-6, 0, -4), la=(60, 5), le=120))  # glare + fist
K.gkey(L, 30, (-0.35, 0.81, 0), 180, 'stand', None, **dict(KN, ra=(32, 14), re=42, body=(5, 0, 0), head=(-6, 0, -5), la=(62, 5), le=122))

K.glint('chairGlint', D.w((0.25, 3.15, 1.05)), 6, size=0.45)
K.glint('chairGlint2', D.w((-0.45, 3.05, 0.45)), 13, size=0.28)
# warm bounce off the gold onto Louis, faint glow from the hatch far below, a whisper of fill
K.point('GoldBounce', D.w((0.1, 2.5, 1.2)), 0.0)
gb = bpy.data.objects['GoldBounce']; gb.data.color = (1.0, 0.75, 0.35); gb.data.shadow_soft_size = 0.5
for f, e in ((1, 0.0), (5, 0.0), (7, 30.0), (30, 26.0)): gb.data.energy = e; gb.data.keyframe_insert('energy', frame=f)
K.point('HatchGlow', D.w((0.2, -1.6, 0.35)), 160.0, (1.0, 0.55, 0.25), 0.6)
K.point('ChairKey', D.w((0.7, 1.6, 1.75)), 0.0, (1.0, 0.92, 0.8), 0.2)
ck = bpy.data.objects['ChairKey']
for f, e in ((1, 0.0), (5, 0.0), (7, 28.0), (30, 24.0)): ck.data.energy = e; ck.data.keyframe_insert('energy', frame=f)

T.anim_setup(FRAMES)
# ---- camera A: low behind Louis, flies over his right shoulder to the chair; camera B: from the chair side onto his face
camA = B.cam(D.w((0.5, -1.9, 1.25)), D.w((0, 3.2, 0.8)), lens=22, focus=4.0, fstop=4)
T.cam_key(camA, 1, D.w((0.55, -2.9, 1.15)), D.w((0.0, 3.2, 0.6)), lens=24, focus=6.1, fstop=4)
T.cam_key(camA, 6, D.w((0.55, -2.5, 1.45)), D.w((0.0, 3.3, 0.75)), lens=26, focus=5.8)
T.cam_key(camA, 11, D.w((0.55, -1.7, 1.6)), D.w((0.0, 3.35, 0.75)), lens=28, focus=5.0)
T.cam_key(camA, 17, D.w((0.5, -0.2, 1.62)), D.w((0.0, 3.4, 0.7)), lens=30, focus=3.5)
def head_at(f):
    s.frame_set(f); bpy.context.view_layer.update()
    return D.root.matrix_world.inverted() @ (L.head.matrix_world @ Vector((0, 0, L.hh * 0.45)))
camB = B.cam(D.w((0.45, 2.35, 1.3)), D.w((-0.35, 0.78, 1.2)), lens=28, focus=1.5, fstop=2.8); camB.name = 'CamB'
for f, off, lens in ((18, (0.7, 1.6, -0.12), 27), (24, (0.6, 1.36, -0.13), 29), (30, (0.5, 1.15, -0.14), 31)):
    hp = head_at(f); cp = hp + Vector(off)
    T.cam_key(camB, f, D.w(cp), D.w(hp), lens=lens, focus=(Vector(off)).length - 0.18, fstop=2.8)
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
