"""SHOT 07 (20.33-24.45 s): Month three, six three, and suddenly everybody wants a picture with me.
usage: /opt/bpy/bin/python shot07.py -- a|b|c|anim|<frame> [pct] [spp]
SCHOOL front lawn, by the steps. Me (m3, 1.925 m: a head over everyone) stand still, 'pockets', 'chill'. Students around the lawn
(girls, townies AND the three friends) all snap their heads to me on "suddenly" (fr 23), rush in and crowd round me with phones up:
selfies (backs to me) and photos (facing me), white flash pops staggered on "wants a picture with me" (fr 35-47). TYLER squeezes in
right beside me for a selfie on tiptoe. Camera: orbits round the crowd and ends high on my calm face over everyone's heads."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
import kit_q2 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 49; KEYF = dict(a=12, b=29, c=44)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
if os.environ.get("NOBLUR"): s.render.use_motion_blur = False
W.sky()
W.town(downtown_on=False, school_on=True, x0=-175, x1=-75)
T.anim_setup(FRAMES)
_scr = W.phone('_scrmat'); bpy.data.objects.remove(bpy.data.objects['_scrmat_scr']); bpy.data.objects.remove(_scr)
K.boost_emit('PhoneScreen', 2.4)

HX, HY, PZ = -123.0, 25.2, 0.04                 # me on the school path (path top z 0.04, x -126..-120)
def gz(x): return PZ if abs(x - HX) < 2.95 else 0.0
me = W.hero(3)
ME = (HX, HY, PZ)
me.at(1, ME, 0, 'pockets', 'meh')
me.at(10, ME, 2, 'pockets', None, head=(-4, 4, 5))
me.at(22, ME, 0, 'pockets', None, head=(-6, -4, 6))
me.at(26, ME, 0, 'pockets', 'chill', head=(-3, 0, 4))                  # the crowd arrives: not bothered
me.at(36, ME, -2, 'pockets', None, head=(-10, -6, 7), body=(-2, 0, 0))   # chin up for the pictures
me.at(42, ME, 0, 'pockets', None, head=(-9, 5, 6), body=(-2, 0, 0))
me.at(FRAMES, ME, 0, 'pockets', None, head=(-8, 0, 5), body=(-2, 0, 0))

# ---- the crowd: (maker, idx, spot dx/dy from me, mode 'selfie' (back to me) | 'photo' (facing me), wait spot far away, react frame)
CROWD = [
    ('girl', 0,   (-0.95, -0.8), 'photo',  (-5.5, 2.0), 21),
    ('townie', 3, (1.25, -1.2),   'photo',  (5.8, 1.9), 22),
    ('friend', 1, (-1.1, -1.75),  'photo',  (-7.6, -1.2), 21),      # JAY in front
    ('girl', 1,   (-2.25, -0.35), 'selfie', (-8.4, 0.9), 22),
    ('girl', 2,   (1.6, -0.15),   'selfie', (7.6, 0.4), 21),
    ('friend', 2, (0.95, 0.35),   'selfie', (4.0, 1.95), 23),       # MARCUS
    ('townie', 2, (-2.0, 0.75),   'selfie', (-3.9, 1.95), 22),
    ('townie', 7, (2.05, -1.5),   'photo',  (8.6, -2.6), 23),
    ('townie', 4, (-2.3, -1.35),  'photo',  (-8.8, -3.2), 22),
]
mk = dict(girl=W.girl, townie=W.townie, friend=W.friend)
POPS = [35, 37, 38, 40, 41, 43, 44, 46, 47]
flashes = []
for k, (kind, i, (dx, dy), how, (wx, wy), fr) in enumerate(CROWD):
    c = mk[kind](i, f'crowd{k}_{kind}{i}')
    spot = (HX + dx, HY + dy); wait = (HX + wx, HY + wy)
    face_me_wait = K.face_to(wait, (HX, HY))
    # idle far away (chatting / phone down), head snap on "suddenly", then run in
    c.at(1, (*wait, gz(wait[0])), face_me_wait + 70 * (1 if k % 2 else -1), 'idle', 'smile')
    c.at(fr - 2, (*wait, gz(wait[0])), face_me_wait + 60 * (1 if k % 2 else -1), 'idle', None, head=(4, 0, 0))
    c.at(fr, (*wait, gz(wait[0])), face_me_wait + 10, 'stand', 'open', head=(-8, 0, 0), la=(10, 20), ra=(10, 20))     # snap: it's HIM
    t0 = fr + 1; t1 = fr + 8 + (k % 3)
    B.run(c, t0, t1, (*wait, gz(wait[0])), (*spot, gz(spot[0])), period=6, expr='grin')
    rz = K.face_to(spot, (HX, HY)) if how == 'photo' else K.face_to((HX, HY), spot) + (25 if dx < 0 else -25)
    loc = (*spot, gz(spot[0]))
    c.at(t1 + 1, loc, rz, 'stand', None, la=(0, 8), ra=(40, 10), re=60, body=(-6, 0, 0))                 # brake
    ARM = dict(ra=(148, 22, 0), re=16) if how == 'selfie' else dict(ra=(140, 8, 0), re=22)   # phones held UP over the crowd
    c.at(t1 + 3, loc, rz, 'selfie', 'grin' if how == 'selfie' else 'smile', **ARM,
         head=(-8, -10, -8) if how == 'selfie' else (-14, 0, 0))                                          # phone UP (overshoot)
    ph = K.phone_upright(c, f'phone{k}'); PS = 2.2
    ph.scale = (0.001,) * 3; ph.keyframe_insert('scale', frame=1); ph.keyframe_insert('scale', frame=t1)
    ph.scale = (PS,) * 3; ph.keyframe_insert('scale', frame=t1 + 2); K.snap_obj(ph)
    for f in range(t1 + 5, FRAMES + 1, 4):                                                                # jostle, phone held up
        j = math.sin(f * 0.9 + k)
        A2 = dict(ARM, ra=(ARM['ra'][0] - 4 + 4 * j, ARM['ra'][1], 0))
        c.at(f, loc, rz + 3 * j, 'selfie', None, **A2, body=(2 * j, 0, 2 * j),
             head=(-8, -10, -8) if how == 'selfie' else (-12, 3 * j, 0))
    c.face(t1 + 8, 'happy' if how == 'selfie' else 'grin')
    flashes.append(K.flash(ph, f'flash{k}', [POPS[k]]))

# ---- TYLER squeezes in beside me (my right) for a selfie on tiptoe
ty = W.friend(0)
TW = (HX - 6.2, HY - 1.6); TS = (HX - 1.38, HY + 0.08)        # shoulder to shoulder with me (arms touching, not inside me)
ty.at(1, (*TW, 0), 120, 'idle', 'smile')
ty.at(22, (*TW, 0), 100, 'stand', 'open', head=(-6, 0, 0))
B.run(ty, 23, 29, (*TW, 0), (*TS, PZ), period=6, expr='grin')
ty.at(31, (*TS, PZ), -8, 'stand', 'grin', ra=(40, 10), re=50, body=(0, 0, 8), head=(0, 10, 10))       # shoulder squeeze in
TIP = dict(ll=(8, 2), rl=(8, 2), lk=30, rk=30, ra=(158, 18, 0), re=20, body=(0, 0, 9), head=(-12, 12, 14))
ty.P('selfie', **TIP); ty.root.location = (*TS, PZ); ty.root.rotation_euler = (0, 0, rad(-6)); K.plant(ty, PZ); ty.key(34)
ty.face(34, 'happy')
tph = K.phone_upright(ty, 'phone_ty')
tph.scale = (0.001,) * 3; tph.keyframe_insert('scale', frame=1); tph.keyframe_insert('scale', frame=31)
tph.scale = (2.2,) * 3; tph.keyframe_insert('scale', frame=33); K.snap_obj(tph)
for f, j in [(38, 1), (42, -1), (46, 1), (FRAMES, 0)]:
    ty.P('selfie', **dict(TIP, ra=(158 + 3 * j, 18, 0), head=(-12, 12 + 2 * j, 14)))
    ty.root.location = (*TS, PZ); ty.root.rotation_euler = (0, 0, rad(-6)); K.plant(ty, PZ); ty.key(f)
ty.face(42, 'grin')
K.flash(tph, 'flash_ty', [39, 45])
K.flash_light('flashlight', (HX, HY - 1.2, 2.1), sorted(POPS + [39, 45]), energy=25.0)

# ---- camera: orbit round the crowd, ending high on my calm face over their heads
cam = B.cam((0, 0, 0), (0, 0, -1), lens=24)
for f, phi, r, z, lz, lens, fo in [(1, -42, 7.2, 1.5, 1.25, 24, 7.0), (14, -32, 6.6, 1.55, 1.3, 24, 6.4), (26, -16, 5.8, 1.7, 1.35, 25, 5.6),
                                   (36, 4, 5.6, 2.7, 1.5, 30, 5.5), (FRAMES, 20, 5.3, 3.3, 1.62, 42, 5.5)]:
    a = rad(phi); T.cam_key(cam, f, Vector((HX + r * math.sin(a), HY - r * math.cos(a), z)), Vector((HX, HY, lz)), lens=lens, focus=fo, fstop=5.6)

B.finish()
K.render_block(s, mode, KEYF, __file__)
