"""SHOT 10 (41.02-43.91 s, F35): An eye. Bigger than our whole town.
usage: /opt/bpy/bin/python shot10.py -- a|b|c|anim|<frame> [pct] [spp]
Same night, same spot as shot 9. Opens on shot 9's last frame (the WHOLE giant head over the town, warm-lit, 'open'), the camera
dips back a hair, then PUSHES past me, up over the roofs while he leans in: cheek + both eyes + hair fill the sky (f13-18), the
push lands on his RIGHT EYE (black oval, small white glint) with snowy roofs + Christmas lights under it for scale. BLINK f21-23
(eyes_shut), smile on 'town' (f28)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import kit_q3 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 35; KEYF = dict(a=1, b=16, c=32)   # c: after the blink (f21-23), on the smile
rad = math.radians
F_EYE, F_BIG, F_BLINK, F_TOWN = 7, 16, 20, 28
AZ = 50.0

s = W.setup('globe', spp=spp, pct=pct)
W.globe(fog=False); W.town()
W.outside(room=True, kid=True); K.ceiling(); K.glare(0.3)
t = W.H['town']; G = W.H['giant']
K.crack('Crack', 1, 1, az0=232.0, az1=56.0)
K.hide(['pine2'])
for o in bpy.data.objects:          # crack branches + the lower main line would cross his eye: they drop out at f11, inside the whip
    if o.name.startswith('Crack') and (not o.name.startswith('Crack0_') or int(o.name.split('_')[1]) >= 12):
        o.hide_render = False; o.keyframe_insert('hide_render', frame=1)
        o.hide_render = True; o.keyframe_insert('hide_render', frame=11)

# ---------------------------------------------------------------- the giant kid leans in (starts EXACTLY where shot 9 ends: whole head at r 440)
OUT = Vector((math.cos(rad(AZ)), math.sin(rad(AZ)), 0))
KR = -(90 - AZ)
PEEK = dict(body=(10, 0, 0), head=(9, 0, 6), la=(10, 10), ra=(10, 10), le=20, re=20, ll=(70, 8), rl=(70, 8), lk=120, rk=120)
K.glossy_eyes(G)
F9 = K.az_pt(AZ, 24, 440.0) - OUT * 15 + Vector((0, 0, -3))          # = shot 9 FRAMES key
K.kid_peek(G, 1, F9, 0, KR, expr='open', **dict(PEEK, head=(7, 3, 9)))
K.kid_peek(G, 5, F9 + OUT * 8, 0, KR, **dict(PEEK, head=(6, 3, 9)))  # tiny settle back (anticipation)
K.kid_peek(G, 13, K.az_pt(AZ, 22, 300.0), 0, KR, **dict(PEEK, body=(14, 0, 0), head=(3, 5, 7)))
K.kid_peek(G, 19, K.az_pt(AZ, 21, 205.0), 0, KR, **dict(PEEK, body=(12, 0, 0), head=(0, 9, 5)))
K.kid_peek(G, F_TOWN, K.az_pt(AZ, 20, 172.0), 0, KR, **dict(PEEK, body=(12, 0, 0), head=(-1, 20, 4)))
K.kid_peek(G, FRAMES, K.az_pt(AZ, 20, 165.0), 0, KR, **dict(PEEK, body=(12, 0, 0), head=(-1, 24, 4)))
G.set_face('open', 'eyes_wide', None, f=F_BLINK); G.set_face('open', 'eyes_shut', None, f=F_BLINK + 1)
G.set_face('open', 'eyes_wide', None, f=F_BLINK + 4); G.face(F_TOWN, 'smile')
G.set_face('smile', 'eyes_wide', None, f=F_TOWN)
KL = K.kid_light(K.az_pt(AZ, 12, 25.0) + Vector((0, 0, 14)), 5.5e6)   # shot 9's key; dimmed as the face comes closer (~d^2)
for f, e in ((1, 5.5e6), (5, 5.5e6), (13, 2.6e6), (19, 1.2e6), (F_TOWN, 8.5e5), (FRAMES, 8.0e5)):
    KL.data.energy = e * T.gain(); KL.data.keyframe_insert('energy', frame=f)

# ---------------------------------------------------------------- me (same spot as shot 9) + the 2 townies
GZ = 0.04; ME_R = 180 - 58 + 4
c = W.me(); c.root.parent = t
ME = (8.1, 12.4, GZ)
A.plant(c, 1, ME, ME_R, 'stand', 'open', head=(-48, 4, 0), body=(-12, 0, 0), la=(50, 30), ra=(50, 30), le=75, re=75)
A.plant(c, F_EYE, ME, ME_R, 'stand', None, head=(-52, 0, 0), body=(-14, 0, 0), la=(60, 30), ra=(60, 30), le=80, re=80)
A.plant(c, F_EYE + 3, (7.8, 12.0, GZ), ME_R, 'stand', 'shock', head=(-50, -4, 0), body=(-18, 0, 0), la=(130, 20), ra=(130, 20), le=120, re=120,
        ll=(-20, 0), rl=(10, 0), lk=20)                       # hands to his beanie
A.plant(c, FRAMES, (7.7, 11.9, GZ), ME_R, 'stand', None, head=(-54, -4, 0), body=(-16, 0, 0), la=(135, 18), ra=(135, 18), le=125, re=125)
ta = W.townie(5, 'tP'); ta.root.parent = t
A.plant(ta, 1, (7.1, 13.3, GZ), ME_R + 150, 'scream', 'scream', head=(-20, 0, 0), body=(-10, 0, 0))
B.run(ta, 2, FRAMES, (7.1, 13.3, GZ), (3.2, 8.6, GZ), period=6)
ta.face(2, 'scream')
tb = W.townie(8, 'tQ'); tb.root.parent = t
A.plant(tb, 1, (10.1, 13.7, GZ), ME_R - 14, 'stand', 'scream', head=(-46, -6, 0), body=(-14, 0, 0), la=(65, 40), ra=(65, 40), le=80, re=80)
A.plant(tb, F_BIG, (9.9, 13.4, GZ), ME_R - 30, 'stand', 'worried', head=(-50, -6, 0), body=(-16, 0, 0), la=(150, 30), ra=(150, 30), le=40, re=40)
A.plant(tb, FRAMES, (9.8, 13.2, GZ), ME_R - 30, 'stand', None, head=(-52, -6, 0), body=(-16, 0, 0), la=(155, 30), ra=(150, 30), le=40, re=40)

K.lamp_room_only()
T.anim_setup(FRAMES)
W.snow(n=14000, size=(0.05, 0.1))
W.snow('SnowNear', n=900, size=(0.02, 0.05), half=8.0, centre=(11.0, 16.0, 14 + 10.0), seed=9)
W.snow_fall(1, FRAMES, speed=0.7, swirl=1.6)
W.face_light(Vector(ME) + Vector((0, 0, 1.5)), Vector((4.5, 8.0, 3.5)), 50, 2.5, color=(0.75, 0.82, 1.0), name='PeopleFill')

# ---------------------------------------------------------------- camera: shot 9's end frame -> dip back -> push past me, up over
# the roofs to his RIGHT EYE (whole black oval + small glint; snowy roofs with lights under it for scale)
def P(r, z, da=0.0): return Vector((r * math.cos(rad(AZ + da)), r * math.sin(rad(AZ + da)), z))
def face_aim(f, w):
    p = K.kid_pts(G, f); m = p['mid'].lerp(p['mouth'], 0.3); return m.lerp(p['eyeR'], w)
MID1 = face_aim(1, 0.0)
cam = B.cam(P(8.5, 5.2, 8), MID1, lens=18.5, focus=7.0, fstop=5.6)
cam.data.clip_end = 60000
# push-zoom: the camera arcs east round the plaza (clear of the tower) and climbs while the lens zooms 18.5 -> 30, so his eye
# grows ~4x and the town compresses under it: roofs + lights end up small against the bottom of the eye.
K.cam_roll_key(cam, 1,  P(8.5, 5.2, 8), K.pitch_look(P(8.5, 5.2, 8), MID1, -14), roll=2, lens=18.5, focus=7.0, fstop=5.6)
K.cam_roll_key(cam, 5,  P(8.0, 4.8, 9), K.pitch_look(P(8.0, 4.8, 9), face_aim(5, 0.0), -14), roll=2.5, lens=18, focus=7.0, fstop=5.6)
K.cam_roll_key(cam, 13, P(12.0, 9.0, -50), K.pitch_look(P(12.0, 9.0, -50), face_aim(13, 0.1), -9), roll=0, lens=20, focus=280, fstop=5.6)
K.cam_roll_key(cam, 19, P(20.0, 13.0, -90), K.pitch_look(P(20.0, 13.0, -90), face_aim(19, 0.5), -6), roll=-2, lens=23, focus=220, fstop=5.6)
K.cam_roll_key(cam, 26, P(27.0, 15.0, -112), K.pitch_look(P(27.0, 15.0, -112), face_aim(26, 0.75), -5), roll=-2, lens=27, focus=185, fstop=5.6)
K.cam_roll_key(cam, FRAMES, P(30.0, 16.0, -120), K.pitch_look(P(30.0, 16.0, -120), face_aim(FRAMES, 0.8), -6), roll=-1, lens=30, focus=175, fstop=5.6)
for o in bpy.data.objects:                       # his lit face must not bounce orange light onto the snowy roofs
    if o.name.startswith('giant.') and not os.environ.get('DIFFON'): o.visible_diffuse = False

B.finish()
B.shake(cam, 13, 17, amp=0.006, freq=6, seed=3)
A.lean_paths(s)
A.render_block(s, mode, KEYF, __file__)
