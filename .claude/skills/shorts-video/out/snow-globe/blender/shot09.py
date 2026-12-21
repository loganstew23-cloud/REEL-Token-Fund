"""SHOT 09 (36.13-41.02 s, F59): The fog wasn't fog. It was a room. And something was looking in.
usage: /opt/bpy/bin/python shot09.py -- a|b|c|anim|<frame> [pct] [spp]
Inside the town at night, the cracked glass sky overhead. f8-30 the white fog melts away (W.fog_reveal) and the GIANT DARK BEDROOM
appears outside (north-east): moonlit window, bed, the desk the globe stands on. Me + 2 townies on the ring road look up, the
townie points, everyone steps back. f40-52 the GIANT KID's face rises from behind the desk edge and slides in from the right to
the glass, curious ('open'), lit from below by the town's warm glow. Camera: slow DOLLY-ZOOM back (moves back + down while the
lens goes 18 -> 30): the inner houses' rooftops and the people come into the foreground, the face grows: vertigo."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import kit_q3 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 59; KEYF = dict(a=1, b=31, c=56)
rad = math.radians
F_FOG0, F_FOG1, F_ROOM, F_KID0, F_KID1 = 8, 30, 31, 40, 52
AZ = 50.0                                           # the face's azimuth (north-east: window + moon behind him, glare bands to the left)

s = W.setup('globe', spp=spp, pct=pct)
W.globe(); W.town()
W.outside(room=True, kid=True); K.ceiling(); K.glare(0.35)
t = W.H['town']; G = W.H['giant']
K.crack('Crack', 1, 1, az0=232.0, az1=56.0)                              # shot 8's crack, already across the sky (same N-S line over the top)
fm = W.fog_mat(); next(n for n in fm.node_tree.nodes if n.type == 'EMISSION').inputs['Strength'].default_value = 0.42 * T.gain()   # = shot 8's dimmed fog
K.hide(['pine2'])                                   # stood right in the line of sight

# ---------------------------------------------------------------- the giant kid: face rises to the glass from behind the desk
FACE = K.az_pt(AZ, 24, 440.0)                      # between his eyes: the whole head (+ hair) fits over the town (lead review)
RIGHT = Vector((math.sin(rad(AZ)), -math.cos(rad(AZ)), 0))      # screen-right when looking out at AZ
OUT = Vector((math.cos(rad(AZ)), math.sin(rad(AZ)), 0))
KR = -(90 - AZ)                                     # root rot_z: he faces the globe centre
PEEK = dict(body=(10, 0, 0), head=(9, 0, 6), la=(10, 10), ra=(10, 10), le=20, re=20, ll=(70, 8), rl=(70, 8), lk=120, rk=120)
K.glossy_eyes(G)
LOW = FACE + RIGHT * 420 + OUT * 160 + Vector((0, 0, -520))
K.kid_peek(G, 1, LOW, 0, KR, expr='flat', **dict(PEEK, head=(-10, 35, 10)))
K.kid_peek(G, F_KID0 - 2, LOW, 0, KR, **dict(PEEK, head=(-10, 35, 10)))
K.kid_peek(G, F_KID0 + 5, FACE + RIGHT * 200 + OUT * 80 + Vector((0, 0, -210)), 0, KR, expr='open', **dict(PEEK, head=(-4, 24, 16)))
K.kid_peek(G, F_KID1 - 2, FACE - RIGHT * 14 - OUT * 10 + Vector((0, 0, 12)), 0, KR, **dict(PEEK, head=(6, -3, 6)))
K.kid_peek(G, F_KID1 + 2, FACE, 0, KR, **PEEK)
K.kid_peek(G, FRAMES, FACE - OUT * 15 + Vector((0, 0, -3)), 0, KR, **dict(PEEK, head=(7, 3, 9)))
K.kid_light(K.az_pt(AZ, 12, 25.0) + Vector((0, 0, 14)), 5.5e6)

# ---------------------------------------------------------------- me + 2 townies on the ring road, looking up at the NE sky
GZ = 0.04
ME_R = 180 - 58 + 4                                 # facing the face
c = W.me(); c.root.parent = t
ME0 = (8.7, 13.1, GZ); ME1 = (8.1, 12.4, GZ)
A.plant(c, 1, ME0, ME_R, 'stand', 'worried', head=(-34, 0, 0), body=(-6, 0, 0))
A.plant(c, 10, ME0, ME_R, 'stand', None, head=(-40, 6, 0), body=(-8, 0, 0))
A.plant(c, F_ROOM - 2, ME0, ME_R + 4, 'stand', 'shock', head=(-36, -8, 0), body=(-8, 0, 0), la=(20, 20), ra=(20, 20), le=30, re=30)
A.plant(c, F_ROOM + 2, ME0, ME_R + 4, 'stand', None, head=(-44, -14, 0), body=(-10, 0, 0), la=(30, 25), ra=(30, 25), le=40, re=40)
# 'something was looking in': a quick step back, arms up
A.plant(c, F_KID0 + 4, ME0, ME_R, 'stand', None, head=(-30, 0, 0), body=(-10, 0, 0), la=(40, 25), ra=(40, 25), le=60, re=60)
A.plant(c, F_KID0 + 7, (8.4, 12.75, GZ), ME_R, 'stand', 'open', head=(-42, 0, 0), body=(-14, 0, 0), la=(60, 30), ra=(60, 30), le=70, re=70,
        ll=(-25, 0), rl=(15, 0), lk=25)
A.plant(c, F_KID0 + 10, ME1, ME_R, 'stand', None, head=(-46, 0, 0), body=(-12, 0, 0), la=(55, 30), ra=(55, 30), le=75, re=75)
A.plant(c, FRAMES, ME1, ME_R, 'stand', None, head=(-48, 4, 0), body=(-12, 0, 0), la=(50, 30), ra=(50, 30), le=75, re=75)

ta = W.townie(5, 'tP'); ta.root.parent = t                 # points up at the fog, then turns to run, screaming
TA = (7.6, 14.6, GZ)
A.plant(ta, 1, TA, ME_R + 8, 'stand', 'worried', head=(-30, 10, 0))
A.plant(ta, 12, TA, ME_R + 8, 'point', None, ra=(150, 10), head=(-38, 0, 0), body=(-8, 0, 0))
A.plant(ta, F_ROOM, TA, ME_R + 4, 'point', 'shock', ra=(140, 14), head=(-36, 0, 0), body=(-8, 0, 0))
A.plant(ta, F_KID0 + 5, TA, ME_R + 2, 'stand', None, la=(80, 20), ra=(80, 20), le=90, re=90, head=(-40, 0, 0), body=(-14, 0, 0))
A.plant(ta, F_KID0 + 9, (7.4, 14.0, GZ), ME_R + 70, 'scream', 'scream', head=(-30, 0, 0), body=(-16, 0, 0))
A.plant(ta, FRAMES, (7.1, 13.3, GZ), ME_R + 150, 'scream', None, head=(-20, 0, 0), body=(-10, 0, 0))
tb = W.townie(8, 'tQ'); tb.root.parent = t                 # backs off, hands up
TB = (10.4, 14.3, GZ)
A.plant(tb, 1, TB, ME_R - 12, 'stand', 'open', head=(-28, -10, 0))
A.plant(tb, F_ROOM + 1, TB, ME_R - 12, 'stand', 'worried', head=(-40, -10, 0), la=(20, 10), ra=(30, 20), re=40)
A.plant(tb, F_KID0 + 6, (10.2, 13.9, GZ), ME_R - 14, 'stand', 'scream', head=(-44, -6, 0), body=(-16, 0, 0), la=(60, 40), ra=(60, 40), le=80, re=80)
A.plant(tb, FRAMES, (10.1, 13.7, GZ), ME_R - 14, 'stand', None, head=(-46, -6, 0), body=(-14, 0, 0), la=(65, 40), ra=(65, 40), le=80, re=80)
W.extras([(2, (16.5, 6.5, 0.0), 120, 'stand|idle', 'open'), (6, (3.5, 17.4, 0.0), 150, 'idle|stand', 'worried')], 1, FRAMES)

# ---------------------------------------------------------------- fog -> room
W.fog_reveal(1, 0.0); W.fog_reveal(F_FOG0, 0.0); W.fog_reveal(F_FOG1, 1.0)
fog = W.H['fog']; fog.rotation_euler = (0, 0, 0); fog.keyframe_insert('rotation_euler', frame=1)
fog.rotation_euler = (0, 0, rad(12)); fog.keyframe_insert('rotation_euler', frame=F_FOG1)

K.lamp_room_only()
T.anim_setup(FRAMES)
W.snow(n=14000, size=(0.05, 0.1))
W.snow('SnowNear', n=700, size=(0.02, 0.045), half=7.0, centre=(9.0, 12.0, 14 + 4.0), seed=9)
W.snow_fall(1, FRAMES, speed=0.7, swirl=1.6)
W.face_light(Vector(ME1) + Vector((0, 0, 1.5)), Vector((6.0, 7.5, 4.0)), 50, 2.5, color=(0.75, 0.82, 1.0), name='PeopleFill')

# ---------------------------------------------------------------- camera: dolly-zoom back along AZ (move back + down, lens 18 -> 30)
def P(r, z, da=0.0): return Vector((r * math.cos(rad(AZ + da)), r * math.sin(rad(AZ + da)), z))
LOOK0 = K.az_pt(AZ - 10, 40, 300.0)             # opens with the glowing crack in the top of frame
cam = B.cam(P(29.5, 17.0, 4), LOOK0, lens=18, focus=80, fstop=5.6)
cam.data.clip_end = 60000
K.cam_roll_key(cam, 1,  P(29.5, 17.0, 4), LOOK0, roll=-4, lens=15, focus=90, fstop=5.6)
K.cam_roll_key(cam, 20, P(24.5, 13.0, 5), K.az_pt(AZ, 24, 300.0), roll=-2.5, lens=16, focus=120, fstop=5.6)
K.cam_roll_key(cam, 38, P(17.0, 7.0, 7), K.az_pt(AZ, 16, 300.0), roll=-0.5, lens=18, focus=50, fstop=5.6)
KP = K.kid_pts(G, FRAMES); MID = KP['mid'].lerp(KP['mouth'], 0.3)
K.cam_roll_key(cam, 52, P(9.0, 5.4, 8), K.pitch_look(P(9.0, 5.4, 8), MID, -13), roll=1.5, lens=17.5, focus=7.0, fstop=5.6)
K.cam_roll_key(cam, FRAMES, P(8.5, 5.2, 8), K.pitch_look(P(8.5, 5.2, 8), MID, -14), roll=2, lens=18.5, focus=7.0, fstop=5.6)

B.finish()
B.shake(cam, F_KID1 - 1, F_KID1 + 4, amp=0.006, freq=6, seed=2)
A.lean_paths(s)
A.render_block(s, mode, KEYF, __file__)
