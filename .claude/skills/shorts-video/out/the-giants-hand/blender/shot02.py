"""SHOT 02 (5.40-9.62 s): The rich live up on his fingertips, and Toby's family lives down by the wrist.
usage: /opt/bpy/bin/python shot02.py -- a|b|c|anim|<frame> [pct] [spp]
f1-22 ("The rich live up on his fingertips"): close on a gold-rimmed pool party on the middle finger: rich folk lounge on
loungers and raise their drinks, one bobs on a pool ring, one laughs; the Mayor's house, gold tower 37 and gold mansions shine
behind. f10-40: the camera pulls back and rises, then drops down the whole length of the palm city (people, apartments,
smoke) toward the wrist slums. f38-51 ("and Toby's family lives down by the wrist"): it cranes down past the tin roofs and
lands on Toby outside his crooked shack, facing us and waving big; dad waves, mum hangs washing, his little sister hops;
the lava glows just past the wrist and the whole city rises behind them."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q1 as K
import bpy
from mathutils import Vector
import toolkit as T, blocky as B

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 51; KEYF = dict(a=1, b=26, c=FRAMES)
rad = math.radians
M = B.mat

s = B.reset(spp=spp, pct=pct)
s.render.motion_blur_shutter = 0.3           # long fly-over: keep the city readable
W.lava_sky()
T.anim_setup(FRAMES)
W.lava(1, FRAMES)
G = W.giant(); K.giant_neck(G)
H = W.hand(crowd_n=500)
R = H['root']
K.key_hand(H, 1, 0.0); K.key_hand(H, FRAMES, 0.0)
W.smoke_clouds(centre=(0, -400, 0))
W.bubbles('bub', (90, -90), n=8, f0=1, f1=FRAMES, r=60, seed=3)
K.town_smoke(H, 1, FRAMES, [(28, 66, 24, 3.5), (-52, 118, 24, 3.8), (-8, 150, 22, 3.5), (44, -18, 5, 2.2)], n=8)

# ---------------------------------------------------------------- the rich pool deck on the middle finger
P = K.pool_deck(H, 22.0, 212.0)
K.clear_crowd(H, [(x, y) for x in range(10, 36, 2) for y in range(195, 230, 2)], r=1.6)
for i in range(4): K.retex(f'FingerTop{i}', K.tile_mat('FingerTileQ1', '#f3ead6', '#e4d3b2', '#b89f78', 0.3))
# deck life: towels, potted palms, a gold drinks bar with bottles, more rich guests
for k, (x, y, c) in enumerate(((12.6, 222.0, '#ff6f91'), (31.4, 203.0, '#7cd1f0'), (12.4, 214.5, '#ffd166'))):
    T.box(f'towel{k}', (1.0, 1.9, 0.04), (x, y, 0.62), M(f'Towel{c}', c, rough=0.9), rot=(0, 0, rad(8 * (k - 1)))).parent = R
for k, (x, y) in enumerate(((11.6, 197.6), (32.4, 197.6), (11.6, 226.0))):
    T.cyl(f'pot{k}', 0.55, 0.42, 0.8, (x, y, 1.0), M('PotTerracotta', '#c9673c', rough=0.8), seg=12).parent = R
    W.BW.palm(f'potpalm{k}', (x, y, 1.4), 3.2, R)
Mg = M('Gold', '#e0b23a', rough=0.25, metal=0.9)
B.rbox('BarCounter', (5.0, 1.2, 1.1), (30.0, 225.2, 1.15), Mg, R, 0.08)
B.rbox('BarTop', (5.3, 1.5, 0.12), (30.0, 225.2, 1.76), M('BarMarble', '#fbf6ec', rough=0.2), R, 0.03)
for k in range(6):
    T.cyl(f'bottle{k}', 0.09, 0.09, 0.42, (28.2 + k * 0.7, 225.4, 2.03), M(f'Bottle{k % 3}', ['#2e8b57', '#f2c14e', '#d94f70'][k % 3], rough=0.1), seg=10).parent = R
XR = W.BW.extras([('rich', 5, (20.0, 199.6, 0.6), -10, 'stand', 'cheer', 'grin'), ('rich', 1, (24.3, 199.8, 0.6), 12, 'stand', 'clap_a|clap_b', 'happy'),
                  ('rich', 3, (29.0, 223.6, 0.6), 180, 'stand', 'drink', 'smile'), ('rich', 0, (31.0, 223.4, 0.6), 200, 'stand', 'sip', 'smile'),
                  ('rich', 2, (13.0, 224.0, 0.6), -150, 'stand', 'point', 'grin'), ('rich', 4, (33.0, 210.0, 0.6), 90, 'stand', 'idle', 'smirk')], 1, FRAMES, seed=7)
for c in XR: c.root.parent = R
def seat(x, y): return (x, y - 0.35, 1.15)                    # lounger cushion top (hand space)
r0 = W.rich(0, 'r0'); r0.root.parent = R                       # top hat + gold chain: lounges, then raises his glass high
r1 = W.rich(1, 'r1'); r1.root.parent = R                       # sun hat: lounges, sips
r2 = W.rich(2, 'r2'); r2.root.parent = R                       # quiff: stands by the pool, laughing with a drink
r4 = W.rich(4, 'r4'); r4.root.parent = R                       # crown: bobs on a pool ring
r3 = W.rich(3, 'r3'); r3.root.parent = R                       # bun: lounges on the far side, waves a hand
for c, side in ((r0, 'R'), (r1, 'L'), (r2, 'R')):
    W.BW.drink(f'{c.name}_drink', (0, 0, -0.8 * c.U), c.el[side], c=('#ff9f43' if side == 'R' else '#ff4d6d')).rotation_euler = (rad(180), 0, 0)
r0.sit_at(seat(15.1, 206), -12, 'lounge', f=1, expr='smile')
r0.sit_at(seat(15.1, 206), -12, 'lounge', f=5)
r0.sit_at(seat(15.1, 206), -12, 'lounge', f=7, ra=(150, 25), re=15, head=(5, 0, 0)); r0.face(7, 'grin')       # glass up!
r0.sit_at(seat(15.1, 206), -12, 'lounge', f=9, ra=(165, 30), re=5, head=(0, 0, 0))
r0.sit_at(seat(15.1, 206), -12, 'lounge', f=13, ra=(150, 25), re=15)
r0.sit_at(seat(15.1, 206), -12, 'lounge', f=17, ra=(60, -10), re=125, head=(-15, 0, 0)); r0.face(17, 'smile')  # sip
r0.sit_at(seat(15.1, 206), -12, 'lounge', f=FRAMES, ra=(60, -10), re=125, head=(-10, 0, 0))
r1.sit_at(seat(28.9, 212), 15, 'lounge', f=1, expr='smile', la=(55, -15), le=120)
r1.sit_at(seat(28.9, 212), 15, 'lounge', f=4, la=(62, -12), le=130, head=(-20, 0, 0))
r1.sit_at(seat(28.9, 212), 15, 'lounge', f=8, la=(55, -15), le=120, head=(10, -10, 0)); r1.face(8, 'happy')
r1.sit_at(seat(28.9, 212), 15, 'lounge', f=14, la=(62, -12), le=130, head=(-20, 0, 0))
r1.sit_at(seat(28.9, 212), 15, 'lounge', f=FRAMES, la=(55, -15), le=120, head=(10, -10, 0))
r3.sit_at(seat(28.9, 218), 8, 'lounge', f=1, expr='smile')
for f, ra in ((3, (10, 150)), (6, (10, 120)), (9, (10, 150)), (12, (10, 120)), (FRAMES, (10, 130))):
    r3.sit_at(seat(28.9, 218), 8, 'lounge', f=f, ra=ra, re=30)
for f, (pose, body, hd) in ((1, ('drink', (0, 0, 0), (-25, 0, 0))), (4, ('stand', (-12, 0, 0), (-25, 0, 0))), (6, ('stand', (-6, 0, 4), (-20, 10, 0))),
                            (8, ('stand', (-12, 0, -4), (-25, -10, 0))), (10, ('stand', (-6, 0, 4), (-20, 10, 0))), (13, ('drink', (0, 0, 0), (-25, 0, 0))), (FRAMES, ('sip', (0, 0, 0), (-5, 0, 0)))):
    over = dict(body=body, head=hd)
    if pose == 'stand': over.update(ra=(70, -15), re=110, la=(20, 30), le=60)
    r2.at(f, (18.4, 202.4, 0.6), 25, pose, 'happy' if 4 <= f <= 10 else 'grin', **over)
fl = bpy.data.objects['floatQ1a_t']
for f, dz, rz in ((1, 0, 0), (6, 0.18, 8), (12, 0, 16), (18, 0.18, 24), (24, 0, 32), (FRAMES, 0.15, 60)):
    fl.location = (20.5, 215, 0.95 + dz); fl.rotation_euler = (0, 0, rad(rz)); fl.keyframe_insert('location', frame=f); fl.keyframe_insert('rotation_euler', frame=f)
    r4.sit_at((20.5, 215.2, 1.0 + dz), -10 + rz * 0.5, 'sit', f=f, la=(30, 60), ra=(30, 60), le=40, re=40, ll=(60, 10), rl=(60, 10), lk=40, rk=40,
              head=(-10 + (8 if f in (6, 18) else 0), 0, 0))
r4.face(1, 'happy'); r4.face(12, 'grin')

# ---------------------------------------------------------------- Toby's family at the shack (wrist)
sx, sy = W.toby_shack()
K.clear_box(H, -2, 15, -44, -24, prefixes=('shack', 'hcrowd', 'line', 'cloth'))
K.clear_crowd(H, [(x, y) for x in range(-2, 16, 2) for y in range(-44, -25, 2)], r=1.8)
# washing line from the shack's corner to a post; packed-dirt street, slum clutter, neighbours behind
K.retex('WristTop', K.dirt_mat())
K.slum_clutter(H, [(2.6, -31.4, 'crate', 10), (2.2, -32.5, 'crate', -15), (9.6, -31.0, 'barrel', 0), (10.5, -31.5, 'barrel', 0), (8.3, -36.4, 'bucket', 0),
                   (4.4, -37.4, 'sack', 0), (2.4, -38.3, 'cart', 32), (11.2, -37.2, 'crate', 30), (10.2, -38.2, 'sack', 0)])
XF = W.BW.extras([('worker', 2, (-1.5, -26.5, 0.4), 160, 'stand', 'idle', 'smile'), ('worker', 4, (13.5, -26.0, 0.4), 200, 'stand', 'wave_a|wave_b', 'grin'),
                  ('worker', 0, (0.8, -23.5, 0.4), 175, 'stand', 'hold', 'flat'), ('worker', 5, (15.5, -30.5, 0.4), -120, 'stand', 'idle', 'smile'),
                  ('worker', 1, (-3.0, -31.5, 0.4), 120, 'stand', 'shrug', 'smile')], 1, FRAMES, seed=9)
for c in XF: c.root.parent = R
post = T.cyl('WashPost', 0.12, 0.12, 2.3, (11.0, -34.2, 1.55), M('GateWood', '#6b4a2f'), seg=8); post.parent = R
rope = T.tube('WashRope', [(8.6, -32.6, 2.55), (9.8, -33.4, 2.42), (11.0, -34.2, 2.65)], 0.03, M('Rope', '#d8cfb8'), R)
for k, (x, y, c) in enumerate(((9.2, -33.0, '#c94f4f'), (10.4, -33.8, '#4f7fc9'))):
    T.box(f'wash{k}', (0.7, 0.05, 0.8), (x, y, 2.05), M(f'Cloth{k}', c, rough=0.9), rot=(0, 0, rad(-34))).parent = R
toby = W.toby(); toby.root.parent = R
dad = W.folk(1, 'dad'); dad.root.parent = R
mum = W.folk(3, 'mum'); mum.root.parent = R
sis = W.folk(5, 'sis'); sis.root.parent = R; sis.root.scale = (0.68,) * 3
TP = (6.5, -34.9, 0.4)
toby.at(1, TP, 0, 'stand', 'smile')
toby.at(36, TP, 0, 'stand', 'smile')
for f, p in ((39, 'wave_a'), (41, 'wave_b'), (43, 'wave_a'), (45, 'wave_b'), (47, 'wave_a'), (49, 'wave_b'), (FRAMES, 'wave_a')):
    toby.at(f, TP, 0, p, 'grin', ra=(10, 165 if p == 'wave_a' else 135), lift=0.06 if p == 'wave_a' else 0.0)
toby.at(38, TP, 0, 'stand', 'grin', lift=0.1, ra=(10, 120), re=40)                        # anticipation hop into the wave
dad.at(1, (4.0, -34.2, 0.4), 12, 'idle', 'smile')
dad.at(40, None, None, 'idle', 'smile')
for f, p in ((42, 'wave_a'), (45, 'wave_b'), (48, 'wave_a'), (FRAMES, 'wave_b')): dad.at(f, None, None, p, 'grin')
for f, (ra, la) in ((1, ((160, 10), (20, 20))), (40, ((160, 10), (20, 20))), (43, ((175, -5), (150, 10))), (46, ((160, 10), (20, 20))), (49, ((175, -5), (150, 10))), (FRAMES, ((165, 5), (60, 10)))):
    mum.at(f, (8.9, -33.9, 0.4), -35, 'stand', 'smile', ra=ra, la=la, re=10, le=20, head=(-15, -10, 0))
mum.face(47, 'grin')
for f, lift, pose in ((1, 0, 'stand'), (40, 0, 'stand'), (42, 0.35, 'cheer'), (44, 0, 'stand'), (46, 0.35, 'cheer'), (48, 0, 'stand'), (FRAMES, 0.3, 'cheer')):
    sis.at(f, (5.2, -35.9, 0.4 + lift), -8, pose, 'grin' if f >= 42 else 'smile')

# ---------------------------------------------------------------- camera: pool party -> pull back + rise -> drop down the palm -> crane down onto Toby
cam = B.cam((0, 0, 0), (0, 1, 0), lens=24); cam.data.clip_start = 0.1; cam.data.clip_end = 30000
def ck(f, p, l, lens, focus=None, fstop=None):
    pw, lw = K.hw(H, p), K.hw(H, l)
    T.cam_key(cam, f, pw, lw, lens=lens, focus=(focus if focus is not None else (lw - pw).length), fstop=fstop)
ck(1, (22.0, 193.5, 6.5), (22.0, 212.0, 2.6), 19, fstop=4.5)
ck(9, (22.0, 188.0, 13.0), (22.0, 214.0, 1.5), 19)
ck(17, (18.0, 152.0, 38.0), (20.0, 242.0, 12.0), 22, focus=95)
ck(24, (13.0, 104.0, 46.0), (15.0, 196.0, 10.0), 22, focus=100)
ck(30, (10.0, 74.0, 47.0), (12.0, 168.0, 9.0), 22, focus=100)              # slow glide over the palm city (key image)
ck(38, (6.0, -6.0, 24.0), (6.0, 40.0, 2.0), 23, focus=50)
ck(45, (6.4, -45.0, 1.6), (6.5, -33.6, 3.1), 25)
ck(FRAMES, (6.4, -43.5, 1.3), (6.5, -33.6, 3.0), 26)
B.finish()
K.relinear()

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
