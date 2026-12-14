"""SHOT 09 (30.25-32.73 s): Way up top, the rich live on the sun deck.
usage: /opt/bpy/bin/python shot09.py -- a|b|c|anim|<frame> [pct] [spp]
Exterior, bright day. The camera starts low among the black, smoking stern stacks (the poor end), then rockets straight up
and forward over the whole pastel work city, and glides down onto the gleaming white sun-deck terrace at the bow: turquoise
pools, palms, glass towers, the gold dome - and tiny rich people lounging in the sun (envy)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, kit_q2 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 30; KEYF = dict(a=1, b=15, c=FRAMES)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
sun = B.sunny(elev=42, azim=-30, energy=3.4)
oc = W.ocean(1, FRAMES, flow=1.2)
H = W.ship_city(detail=0.6)
for o in [o for o in bpy.data.objects if o.name.startswith('shippalm') and o.parent and o.parent.name == 'Ship']:   # clear the landing view
    if (o.location.xy - Vector((-22, 80))).length < 13:
        for ch in list(o.children_recursive): bpy.data.objects.remove(ch, do_unlink=True)
        bpy.data.objects.remove(o, do_unlink=True)
for i, p in enumerate(H['stacks']): W.smoke(f'sm{i}', p, 1, FRAMES, n=6, rise=45, size=7, rgb='#5d5d64', seed=i)
W.spin(H['wheels'], 1, FRAMES, 0.25)
W.ship_crowd(H, n_deck=420, n_sun=260, exclude=[(-24, 98, 25)])   # more people (user 2026-12-14)
B.clouds(centre=(0, 0, 0), n=12, r=(350, 1400), z=(150, 300), size=(40, 80), seed=5)
T.anim_setup(FRAMES)

# ---- the rich on the sun deck (z 80.6) by the big pool (-22, 100): loungers, a floater, a waiter-free bar life
Z = H['sun_z']; rich = []
for k, x in enumerate((-31, -27, -23, -19)):
    W.lounger(f'deckL{k}', (x, 91.2, Z), 0, gold=(k % 2 == 0))
for k, (i, x, pose, ex) in enumerate([(0, -31, 'lounge', 'smirk'), (4, -27, 'lounge', 'happy'), (3, -23, 'lounge', 'smile'), (5, -19, 'lounge', 'smirk')]):
    c = W.rich(i, f'deckrich{k}'); c.sit_at((x, 90.85, Z + 0.55), 0, pose, f=1, expr=ex); rich.append(c)
    c.sit_at((x, 90.85, Z + 0.55), 0, pose, f=FRAMES, ra=(-10 + 30 * (k % 2), 50), re=120)
fl = W.floatie('deckFloat', (-20, 101, Z + 0.25), '#ff6fa5')
swim = W.rich(1, 'deckswim'); swim.sit_at((-20, 101, Z + 0.38), 30, 'lounge', f=1, expr='happy')
swim.sit_at((-19.6, 101.4, Z + 0.38), 50, 'lounge', f=FRAMES)
fl.keyframe_insert('location', frame=1); fl.location = (-19.6, 101.4, Z + 0.25); fl.keyframe_insert('location', frame=FRAMES)
for k, (x, y) in enumerate(((-34.6, 91.4), (-15.4, 91.4))):      # beside the loungers (the bigger pool takes the old spot)
    W.umbrella(f'deckU{k}', (x, y, Z), ['#ff6b6b', '#ffd166'][k])

# ---- camera: low among the stacks -> rockets up and forward over the city -> glides down onto the sun deck
cam = B.cam((14, -250, 44), (0, -205, 92), lens=22)
cam.data.clip_start = 0.5; cam.data.clip_end = 30000
T.cam_key(cam, 1, Vector((16, -252, 43)), Vector((2, -206, 96)), lens=22)
T.cam_key(cam, 7, Vector((12, -232, 88)), Vector((2, -150, 105)), lens=22)
T.cam_key(cam, 15, Vector((4, -120, 150)), Vector((-6, 40, 95)), lens=24)
T.cam_key(cam, 23, Vector((-16, 35, 112)), Vector((-22, 100, 82)), lens=26)
T.cam_key(cam, FRAMES, Vector((-22.5, 80, 87.5)), Vector((-24, 100, 82.3)), lens=28, focus=16.0, fstop=5.6)
B.finish()
W.embiggen(anchors=[((-24, 98, 80.6), 24, (0, -6.4, 0))])   # set keeps its gap to the (bigger) pool's near edge          # way bigger ship; the pool set keeps its size, moves with the deck

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
