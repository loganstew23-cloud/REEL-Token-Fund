"""SHOT 11 (43.91-45.82 s, F23): Then the sky shattered.
usage: /opt/bpy/bin/python shot11.py -- a|b|c|anim|<frame> [pct] [spp]
SLOW MOTION. f1-9: low by me, looking up: the giant kid's finger comes down at the glass sky and TAPS it (f9); white cracks race
out from the tap (f9-10), the globe jolts. On 'sky' (f10) the glass SHATTERS into ~110 curved shards: the ones at the tap rain down
into the town, the rest burst outward and tumble, sparkling; the snow blasts out. I'm thrown up off the ground ('scream' -> 'open'),
tumbling through falling shards; the camera goes into a FREEFALL ORBIT around me (180 deg, f9-23), the town, the giant face and the
dark room spinning behind."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import kit_q3 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 23; KEYF = dict(a=1, b=10, c=17)
rad = math.radians
F_TAP, F_BREAK, F_SHAT = 9, 10, 16
AZ = 50.0

s = W.setup('globe', spp=spp, pct=pct)
W.globe(fog=False); W.town()
W.outside(room=True, kid=True); K.ceiling(); K.glare(0.3)
t = W.H['town']; G = W.H['giant']; g = W.H['globe']
K.crack('Crack', 1, 1, az0=232.0, az1=56.0)
K.hide(['pine2'])

# ---------------------------------------------------------------- the giant kid (face where shot 10 ends) + his poking finger
OUT = Vector((math.cos(rad(AZ)), math.sin(rad(AZ)), 0)); KR = -(90 - AZ)
PEEK = dict(body=(28, 0, 0), head=(7, -3, 11), la=(10, 10), ra=(10, 10), le=20, re=20, ll=(70, 8), rl=(70, 8), lk=120, rk=120)
K.glossy_eyes(G)
FACE = K.az_pt(AZ, 30, 118.0) - OUT * 3
K.kid_peek(G, 1, FACE, 0, KR, expr='open', **PEEK)
K.kid_peek(G, F_TAP, FACE + OUT * 10, 0, KR, **dict(PEEK, head=(9, -6, 6)))
K.kid_peek(G, F_BREAK + 3, FACE + OUT * 40 + Vector((0, 0, 14)), 0, KR, **dict(PEEK, body=(18, 0, 0), head=(-6, 0, 4)))
G.face(F_BREAK + 1, 'shock')
K.kid_peek(G, FRAMES, FACE + OUT * 55 + Vector((0, 0, 20)), 0, KR, **dict(PEEK, body=(14, 0, 0), head=(-8, 4, 2)))

U_IMP = K._sph(rad(66), rad(58), 1.0)               # the tap, high in the NE sky (globe space direction)
IMP = Vector((0, 0, W.CZ)) + U_IMP * 48.0
ARM = (U_IMP + Vector((U_IMP.x, U_IMP.y, 0)).normalized() * 0.9).normalized()   # finger comes in from the side-top
fin = K.giant_finger('poke')
fin.rotation_euler = ARM.to_track_quat('Z', 'Y').to_euler()
for f, d in ((1, 260.0), (5, 120.0), (8, 12.0), (F_TAP, 0.6), (F_BREAK, 1.5), (F_BREAK + 4, 60.0), (FRAMES, 120.0)):
    fin.location = IMP + ARM * d; fin.keyframe_insert('location', frame=f)
K.kid_light(K.az_pt(AZ, 10, 20.0) + Vector((0, 0, 14)), 2.6e5)
pg = K.kid_light(Vector((6.5, 10.0, 6.0)), 1.6e4, name='PokeGlow', prefix='poke_')
for f, e in ((1, 1.0), (F_BREAK, 1.0), (F_BREAK + 1, 0.0)):              # only for the tap; off before the orbit flies past it
    pg.data.energy = 1.6e4 * T.gain() * e; pg.data.keyframe_insert('energy', frame=f)
K.star_crack('Tap', U_IMP, F_TAP, F_BREAK + 0.6, n=11)

# ---------------------------------------------------------------- the shatter
SH = K.shards(110, seed=7, thick=0.35, centre_dir=U_IMP)
K.key_shards(SH, F_BREAK, FRAMES, speed=(0.35, 1.1), spin=(40, 160), impact=U_IMP, fall=0.012)
glass = W.H['glass']; B.show(glass, 1, True); B.show(glass, F_BREAK, False)
for o in bpy.data.objects:
    if o.name.startswith('Crack') or o.name.startswith('Tap'):
        o.hide_render = False; o.keyframe_insert('hide_render', frame=1); o.hide_render = True; o.keyframe_insert('hide_render', frame=F_BREAK)
SB = K.burst_snow('SnowBurst', 1000)
K.burst_key(SB, 1, 1.0); K.burst_key(SB, F_BREAK, 1.0); K.burst_key(SB, FRAMES, 1.45)
for c_ in (g,):                                     # the tap jolts the whole globe down + a wobble
    for f, z, rx in ((1, W.CZ, 0), (F_TAP, W.CZ, 0), (F_BREAK, W.CZ - 0.7, -1.5), (F_BREAK + 3, W.CZ + 0.25, 0.8), (FRAMES, W.CZ, 0)):
        c_.location = (0, 0, z); c_.rotation_euler = (rad(rx), 0, 0)
        c_.keyframe_insert('location', frame=f); c_.keyframe_insert('rotation_euler', frame=f)

# ---------------------------------------------------------------- me: looking up, jolted, thrown up tumbling (slow motion)
GZ = 0.04; ME_R = 180 - 58 + 4; ME = Vector((7.7, 11.9, GZ))
c = W.me(); c.root.parent = t
A.plant(c, 1, ME, ME_R, 'stand', 'shock', head=(-54, -4, 0), body=(-16, 0, 0), la=(135, 18), ra=(135, 18), le=125, re=125)
A.plant(c, F_TAP, ME, ME_R, 'stand', None, head=(-56, -2, 0), body=(-16, 0, 0), la=(130, 18), ra=(130, 18), le=120, re=120)
A.plant(c, F_BREAK, ME, ME_R, 'stand', 'scream', head=(-30, 0, 0), body=(8, 0, 0), la=(60, 40), ra=(60, 40), le=40, re=40, lk=40, rk=40,
        ll=(30, 0), rl=(30, 0))
def me_air(f):
    u = (f - F_BREAK) / (FRAMES - F_BREAK)
    return ME + Vector((-0.8 * u, -1.4 * u, 0.3 + 7.5 * (1 - (1 - u) ** 1.6)))
SPREAD = dict(la=(40, 120), ra=(70, 135), le=35, re=20, ll=(35, 20), rl=(-20, 10), lk=60, rk=25, head=(-4, -6, 10))
for f in range(F_BREAK + 1, FRAMES + 1, 2):
    u = (f - F_BREAK) / (FRAMES - F_BREAK)
    c.root.location = me_air(f); c.root.rotation_euler = (rad(-70 * u), rad(25 * u), rad(ME_R + 60 * u))
    k = (f // 2) % 2
    c.pose(**dict(SPREAD, la=(40 + 20 * k, 120), ra=(70 - 15 * k, 135), ll=(35 - 15 * k, 20), rl=(-20 + 20 * k, 10), body=(-16, 6, -14)))
    c.key(f)
c.face(F_BREAK + 4, 'open')
x1 = W.townie(1, 'tA'); x1.root.parent = t
A.plant(x1, 1, (10.1, 13.7, GZ), ME_R - 30, 'stand', 'worried', head=(-52, -6, 0), la=(155, 30), ra=(150, 30), le=40, re=40)
A.plant(x1, F_BREAK, (10.1, 13.7, GZ), ME_R - 30, 'stand', 'scream', head=(-30, -6, 0), la=(60, 30), ra=(60, 30), le=40, re=40, lk=30, rk=30)
for f in range(F_BREAK + 1, FRAMES + 1, 3):
    u = (f - F_BREAK) / (FRAMES - F_BREAK)
    x1.root.location = Vector((10.1, 13.7, GZ)) + Vector((0.6 * u, 0.4 * u, 4.2 * (1 - (1 - u) ** 1.5)))
    x1.root.rotation_euler = (rad(40 * u), rad(-30 * u), rad(ME_R - 30 - 40 * u)); x1.P('panic_a' if (f // 3) % 2 else 'panic_b'); x1.key(f)

K.lamp_room_only()
bpy.data.objects['R_lampL'].data.energy *= 0.02    # even light-linked, the 7e7 W lamp lit the glass shards into blown white quads
for o in bpy.data.objects:          # the mirror-like shards reflected his lamp-lit skin as big blown-out quads next to me
    if o.name.startswith(('giant.', 'poke', 'R_')): o.visible_glossy = False     # (the lamp-blasted desk top mirrored as white quads)
T.anim_setup(FRAMES)
W.snow(n=7000, size=(0.05, 0.1))
W.snow('SnowNear', n=800, size=(0.02, 0.05), half=7.0, centre=(7.5, 11.5, 14 + 5.0), seed=9)
W.snow_fall(1, FRAMES, speed=lambda f: 0.7 if f < F_BREAK else -0.6, swirl=lambda f: 1.6 if f < F_BREAK else 4.0)
mk = W.face_light(ME + Vector((0, 0, 4)), ME + Vector((-3, -4, 2)), 60, 3, color=(0.8, 0.85, 1.0), name='MeKey')
mk = bpy.data.objects['MeKey']; mk.visible_glossy = False            # the glossy shards mirrored the area light as a big blob

# ---------------------------------------------------------------- camera: low looking up at the tap -> freefall orbit around me
cam = B.cam((5.6, 8.6, 1.0), IMP, lens=17, focus=4.0, fstop=4.5); cam.data.clip_end = 60000
C0 = Vector((5.6, 8.6, 1.0)); R0 = (C0.xy - ME.xy).length; TH0 = math.atan2(C0.y - ME.y, C0.x - ME.x)
def up_look(cp, tgt, mix): return cp.lerp(tgt, 1.0) * mix + (ME + Vector((0, 0, 1.2))) * (1 - mix)
K.cam_roll_key(cam, 1, C0, up_look(C0, IMP, 0.55), roll=4, lens=17, focus=5, fstop=4.5)
K.cam_roll_key(cam, 6, C0 + Vector((0.1, 0.1, -0.15)), up_look(C0, IMP, 0.62), roll=2, lens=17, focus=5, fstop=4.5)
K.cam_roll_key(cam, F_TAP, C0 + Vector((0.15, 0.15, -0.2)), up_look(C0, IMP, 0.6), roll=0, lens=17, focus=5, fstop=4.5)
for f in range(F_BREAK + 1, FRAMES + 1, 2):
    u = (f - F_BREAK) / (FRAMES - F_BREAK); e = u * u * (3 - 2 * u)
    th = TH0 + rad(180) * e; ctr = me_air(f) + Vector((0, 0, 0.9))
    cp = ctr + Vector((math.cos(th) * (R0 + 0.6 * e), math.sin(th) * (R0 + 0.6 * e), -1.0 - 0.6 * e))
    up = 0.6 * max(0.0, 1.0 - (f - F_BREAK) / 6.0) ** 2          # keep looking up at the burst, then settle on me
    lk = (ctr + Vector((0, 0, 0.6))) * (1 - up) + IMP * up
    K.cam_roll_key(cam, f, cp, lk, roll=-25 * math.sin(math.pi * u), lens=17 + 3 * e, focus=(ctr - cp).length, fstop=4.0)

B.finish()
A.linear([o for o, d in SH])
B.shake(cam, F_TAP, F_BREAK + 3, amp=0.012, freq=6, seed=4)
A.lean_paths(s)
s.cycles.transparent_max_bounces = 6          # stacked shard layers were the cost (149 s -> see report)
A.render_block(s, mode, KEYF, __file__)
