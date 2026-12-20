"""SHOT 09 (31.57-35.70 s): Then the shaking frees 7 circus elephants, who stampede down your street.
Night, still shaking. Camera low in the middle of the road (telephoto on the far end, zooming out). A red circus wagon at the
end of the street rattles, its doors bulge twice, then burst open: the padlock pings off and 7 grey elephants in red blankets
(1-7) squeeze out of the far-too-small wagon one after another like a clown car, trumpet, and stampede towards the camera:
ears flapping, Mervin's mailbox and a south-side mailbox fly, a leaf pile explodes, and elephant 1 thunders right past the lens.
Continuity: your car is crushed under the chimney (shot 8), Mervin's house only sways gently on its balls.
usage: /opt/bpy/bin/python shot09.py -- a|b|c|anim|check|<frame> [pct] [spp]"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy
from mathutils import Vector
import toolkit as T, lowpoly as LP
import kit_q3 as K
import prev_k1 as K1

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 50; KEYF = dict(a=1, b=24, c=FRAMES)
rad = math.radians

s = W.setup(spp, pct, 'night')
st = W.street()
K.south_row()
K1.fix_gables()
K.aftermath(st)
T.anim_setup(FRAMES)

# ---- the circus wagon at the far end of the street, open end towards us; rattles, bulges, bursts
WX = 13.0
wg = W.circus_wagon('Wagon', (WX, -9.0, 0), 162)                                  # angled a little: its barred side shows
K.wagon_dress(wg)
LP.box('WagonDark', (5.6, 2.7, 3.2), (0, 0, 2.75), LP.mat('WagonInside', '#1a0f14', floor=0.05), wg)     # dark inside (no empty void)
F_BULGE, F_BURST = 5, 10
K.wagon_burst(wg, F_BULGE, F_BURST, FRAMES)
K.padlock_fly(wg, F_BURST, to=Vector((-5.0, 2.5, 0.0)))
bpy.context.view_layer.update()
DOOR = wg.matrix_world @ Vector((3.1, 0, 0)); DOOR.z = 0.0
LP.point('WagonLamp', DOOR + Vector((-1.5, 0, 4.2)), 260, (1.0, 0.7, 0.4), 0.5)          # warm circus light on the doorway

# ---- 7 elephants: squeeze out of the doorway one by one (clown-car pop: small -> big), hop down, fan into lanes, stampede
#      lanes (y): 1 runs just beside the camera; 3 plows the north sidewalk (Mervin's mailbox, leaf pile); 5 the south verge
CAMX = -15.0
#        n  exit  lane    speed (m/frame)  size
HERD = [(1, 11, -7.1, 0.64, 1.0), (2, 14, -12.0, 0.56, 0.95), (3, 16, -5.6, 0.6, 1.0), (4, 18, -9.4, 0.56, 1.05),
        (5, 20, -12.9, 0.55, 0.9), (6, 22, -6.6, 0.54, 0.95), (7, 24, -10.4, 0.58, 1.0)]
E = {}
for n, fx, lane, v, sz in HERD:
    e = W.Elephant(f'Ele{n}', n, sz, (WX, -9.0, 0), 180)
    K.fix_elephant(e)                              # blanket really covers the back + flanks, trim on the hem, numbers on the cloth
    # path: inside the wagon (hidden) -> squeezes out of the door at fx (on the wagon floor) -> drops to the road -> lane -> on
    p_in = DOOR.lerp(Vector((WX, -9.0, 0)), 0.7) + Vector((0, 0, 1.15)); p_door = DOOR + Vector((-1.4 * sz, 0, 1.15))
    p_down = Vector((DOOR.x - 3.6 * sz, DOOR.y + (lane - DOOR.y) * 0.3, 0))
    p_lane = Vector((p_down.x - 4.0, lane, 0))
    f_down = fx + 3; f_lane = f_down + max(3, round(4.0 / v))
    run = [(1, p_in), (fx - 1, p_in), (fx, p_door), (f_down, p_down), (f_lane, p_lane)]
    f_end = FRAMES + 4
    run.append((f_end, p_lane + Vector((-v * (f_end - f_lane), 0, 0))))
    # elephant 1 veers a touch towards the lens at the end (passes 0.5 m from it)
    hop = [(fx, 0.25), (fx + 1, 0.55), (fx + 2, 0.4), (f_down, -0.12), (f_down + 1, 0.05)]
    K.elephant_run(e, run, fx, FRAMES, FRAMES, cycle=6.0 / sz, phase=n * 0.37, hop=hop, trumpet=[fx + 1] if n in (1, 4, 7) else None)
    # clown-car squeeze: invisible inside, pops out of the doorway squashed thin, springs to full size
    for f, sc in ((1, (0.001,) * 3), (fx - 1, (0.001,) * 3), (fx, (0.55, 0.45, 0.9)), (fx + 1, (1.15, 0.9, 1.08)), (fx + 2, (0.95, 1.05, 0.97)),
                  (fx + 3, (1.0, 1.0, 1.0))):
        e.root.scale = sc; e.root.keyframe_insert('scale', frame=f)
    E[n] = (e, run, lane, v)

def x_at(run, f):
    pts = sorted(run, key=lambda t: t[0])
    for (fa, pa), (fb, pb) in zip(pts, pts[1:]):
        if fa <= f <= fb: return pa.lerp(pb, (f - fa) / max(1e-6, fb - fa))
    return pts[-1][1]

def pass_frame(run, x):
    for f in range(1, FRAMES + 5):
        if x_at(run, f).x <= x: return f
    return None

# ---- things knocked flying: Mervin's purple mailbox (elephant 3), a south mailbox (elephant 5), leaf pile 2 explodes (elephant 3)
e3run = E[3][1]; e5run = E[5][1]
fm = pass_frame(e3run, W.MERVIN_HOUSE['x'] - 1.8 + 1.6)
if fm and fm <= FRAMES: K.fling([bpy.data.objects['MailMervin']], fm, Vector((-0.55, 0.12, 0.42)), (14, 9, 31), FRAMES, g=-0.06, land_z=0.15)
smb = min((o for o in bpy.data.objects if o.name.startswith('srMail') and o.parent is None), key=lambda o: abs(o.location.x - 0.0))
fs = pass_frame(e5run, smb.location.x + 1.5)
if fs and fs <= FRAMES: K.fling([smb], fs, Vector((-0.45, -0.15, 0.38)), (-18, 7, -25), FRAMES, g=-0.06, land_z=0.15)
fy_ = pass_frame(e3run, -9.2 + 1.6)                      # your own mailbox goes too, late, as the camera whips round
if fy_ and fy_ <= FRAMES:
    my = bpy.data.objects['MailYou']; my.animation_data_clear()
    K.fling([my], fy_, Vector((-0.5, 0.15, 0.45)), (-20, 12, 35), FRAMES, g=-0.06, land_z=0.15)
pile = bpy.data.objects['LeafPile2']; fp = pass_frame(e3run, pile.location.x + 1.8)
if fp and fp <= FRAMES:
    for f, sc in ((1, 1.0), (fp - 1, 1.0), (fp + 1, 0.15)): K.key_tf(pile, f, sc=sc)
    K.leaf_spray('PileBurst', pile.location + Vector((0, 0, 0.3)), fp, n=26, spread=3.5, up=2.8, life=12, frames=FRAMES)

# ---- quake: things rattle, Mervin's house only sways gently on its balls, leaves rain from the trees
amp = lambda f: 1.0
if not (fy_ and fy_ <= FRAMES): K.jitter(bpy.data.objects['MailYou'], FRAMES, lambda f: 0.025, seed=3, rot=6, hop=False)
for nm, sd in (('lamp0', 1), ('lamp1', 2), ('lamp2', 3)):
    o = bpy.data.objects[nm]
    for f in range(1, FRAMES + 1):
        o.rotation_euler = (rad(2.5 * math.sin(f * 1.9 + sd)), rad(2.5 * math.cos(f * 1.3 + sd)), 0); o.keyframe_insert('rotation_euler', frame=f)
K.house_jelly(st, [(1, 0.8, 0.2, 0), (7, -0.8, -0.2, 0), (13, 0.8, 0.2, 0), (19, -0.8, -0.2, 0), (25, 0.8, 0.2, 0), (31, -0.8, -0.2, 0),
                   (37, 0.8, 0.2, 0), (43, -0.8, -0.2, 0), (FRAMES, 0.6, 0.1, 0)], balls_squash=False)
K1.smoke_loop('smoke', st['mervin']['smoke_base'], FRAMES)
rr = random.Random(7)
for i in range(26):                                          # leaves shaken loose, raining through the frame
    p0 = Vector((rr.uniform(-10, 8), rr.uniform(-12.5, -5.0), rr.uniform(3.0, 7.0)))
    l = K.leaf(f'Rain{i}', p0, rr.uniform(0, 360), size=0.2, rgb=['#d9772b', '#e0a93a', '#b0482a'][i % 3])
    for f in range(1, FRAMES + 1, 5):
        u = (f - 1) / FRAMES
        K.key_tf(l, f, loc=p0 + Vector((-u * 2.0 + 0.3 * math.sin(f * 0.5 + i), 0.3 * math.sin(f * 0.3 + i), -u * 4.5)),
                 rot=(math.sin(f * 0.5 + i) * 1.2, math.cos(f * 0.4 + i) * 0.8, f * 0.15 + i))

# ---- dust kicked up behind the herd (puffs at each elephant's feet as it lands from the wagon)
for n, (e, run, lane, v) in E.items():
    fx = HERD[n - 1][1]
    K.dust_puff(f'HerdDust{n}', x_at(run, fx + 3) + Vector((0, 0, 0.3)), fx + 3, n=4, seed=n, r=0.5, spread=1.4, life=9, rgb='#7a7480')

# ---- camera: low in the middle of the road; telephoto on the wagon, zooming out as the herd charges; hard shake;
#      elephant 1 thunders past just left of the lens at the end
C0 = Vector((CAMX, -10.2, 0.8)); L0 = Vector((DOOR.x + 1.6, DOOR.y - 0.3, 4.0))
cam = LP.camera(C0, L0, 60)
LP.cam_key(cam, 1, C0, L0, lens=60)
LP.cam_key(cam, 12, C0 + Vector((0.3, 0, 0)), L0, lens=55)
LP.cam_key(cam, 28, C0 + Vector((0.5, 0.05, 0.05)), Vector((WX - 8.0, -8.8, 3.9)), lens=30)
LP.cam_key(cam, 36, C0 + Vector((0.55, 0.0, 0.0)), Vector((-2.0, -8.6, 3.0)), lens=22)
# whip-pan with elephant 1 as it thunders past on the left: we end on its flank (blanket number 1)
e1run = E[1][1]
for f in range(40, FRAMES + 1, 2):
    p1 = x_at(e1run, f) + Vector((0.4, 0, 2.3)); u = min(1.0, (f - 38) / 6.0)
    look = Vector((-2.0, -8.6, 3.0)).lerp(p1, u) if f < 44 else p1
    rise = min(1.0, max(0.0, (f - 40) / 6.0)) * 0.75             # crane up a little so the blanket number is at eye level
    LP.cam_key(cam, f, C0 + Vector((0.55, -0.1 * rise, rise)), look, lens=21 if f < 44 else 20)
K.shake(cam, FRAMES, lambda f: (0.025, 0.9 if f < 38 else 1.6), seed=12)

LP.finish()
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'check':
    pts = {'wagon': DOOR + Vector((0, 0, 2.5)), 'merv': (5.5, -3, 3), 'car': (-1.8, -3.4, 1)}
    for n, (e, run, lane, v) in E.items():
        pts[f'e{n}'] = (lambda e=e: e.root.matrix_world.translation + Vector((0, 0, 2.0)))
    K.screen(pts, [1, 12, 20, 28, 36, 42, 46, FRAMES])
    for n, (e, run, lane, v) in E.items():
        print(n, 'x@f', [(f, round(x_at(run, f).x, 1)) for f in (12, 24, 36, 44, 50)])
    print('fm', fm, 'fs', fs, 'fp', fp, 'fy', fy_, smb.name, tuple(smb.location))
elif mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
