"""SHOT 09 (F45): But one hole went deeper. You could drop Mount Everest in it.
Camera glides from behind me up over my head and tilts down into the trench; Everest falls in and its peak stays far under the rim.
usage: /opt/bpy/bin/python shot09.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, deep as D, kit_q3 as K
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
FRAMES = 45; KEYF = dict(a=1, b=24, c=45); rad = math.radians
def H_SUN():
    """Sun from behind the camera (this shot looks south): lights the far wall and the mountain."""
    o = W.H['sun']; d = Vector((.0, -.50, -.80)); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); o.data.energy = 4.6
s = D.setup('deep', spp, pct); K.prints(); D.ground(); D.walls((-2600, -150)); H_SUN(); K.trench(); K.spur()
tip = K.spine(.955); sz = K.spz
ME = (tip.x - .35, tip.y + .55)
K.garden(120, lambda r: (lambda t: (K.spine(t).x + r.choice((-1, 1)) * K.sp_w(t) * r.uniform(.55, .9), K.spine(t).y))(r.uniform(.1, .93)), sz, 3, (.16, .55), .3)
T.anim_setup(FRAMES)
# ---- cast
m = W.me(); P = lambda c, f, x, y, rz, pose='stand', e=None, **o: A.plant(c, f, (x, y, sz(x, y)), rz, pose, e, **o)
x, y = ME
P(m, 1, x, y, 0, 'stand', 'open', head=(10, 0, 0)); P(m, 8, x, y, 0, 'stand', None, head=(30, 0, 0), la=(-12, 26), ra=(-12, 26), body=(9, 0, 0), ll=(-9, 0), rl=(-9, 0))
P(m, 15, x, y, 0, 'stand', None, head=(34, 14, 0), la=(-20, 40), ra=(-20, 40), body=(12, 0, 0), ll=(-12, 0), rl=(-12, 0)); P(m, 21, x, y, 0, 'stand', 'shock', head=(26, -16, 0), la=(-12, 34), ra=(-12, 34), body=(8, 0, 0), ll=(-8, 0), rl=(-8, 0))
P(m, 26, x, y, 0, 'stand', None, head=(-36, 0, 0), la=(20, 40), ra=(20, 40), le=40, re=40); P(m, 31, x, y, 0, 'stand', None, head=(-8, 0, 0), la=(60, 60), ra=(60, 60), le=60, re=60)
P(m, 35, x, y, 0, 'stand', None, head=(32, 0, 0), la=(30, 70), ra=(30, 70), le=30, re=30); P(m, 40, x, y, 0, 'cheer', None, head=(28, 0, 0)); P(m, 45, x, y, 0, 'cheer', None, head=(30, 0, 6), la=(20, 140), ra=(20, 140))
k = W.beach_folk(2); kx, ky = x + 1.45, y + 1.5
P(k, 1, kx, ky, -20, 'stand', 'open', head=(14, 0, 0), ra=(60, 40)); P(k, 10, kx, ky, -20, 'point', None, ra=(55, 5), head=(28, 0, 0)); P(k, 22, kx, ky, -20, 'point', None, ra=(48, -5), head=(32, 0, 0)); P(k, 27, kx, ky, -14, 'stand', None, head=(-34, 0, 0), la=(30, 30), ra=(30, 30))
P(k, 35, kx, ky, -14, 'panic_a', 'scream'); P(k, 40, kx, ky, -14, 'panic_b', None); P(k, 45, kx, ky, -14, 'panic_a', None)
g = W.beach_folk(5); gx, gy = x - 1.5, y + 3.4
P(g, 1, gx, gy, 12, 'idle', 'worried'); P(g, 14, gx, gy, 12, 'idle', None, head=(18, -20, 0)); P(g, 27, gx, gy, 8, 'stand', None, head=(-32, 0, 0), la=(140, 20), le=100); P(g, 36, gx, gy, 8, 'facepalm', None); P(g, 45, gx, gy, 8, 'facepalm', None, head=(24, 0, 0))
K.lantern('lan', g, 'R', 25)
# ---- Everest
EV = (tip.x + 34, D.TR_Y - 460); ev = K.everest(); L0 = -K.TD
ev.location = (*EV, 2600)
for f, z in ((1, 2600), (23, 2600), (25, 700), (27, 90), (29, -300), (31, -700), (33, -1150), (35, L0)): A.key_obj(ev, f, (*EV, z))
A.key_obj(ev, 36.5, (*EV, L0 + 18)); A.key_obj(ev, 38, (*EV, L0)); K.snow_burst(ev, 35)
cam = T.camera((0, -6, 2), (0, 3, 1.5), 24)
def path(f):
    t = min(1, (f - 1) / 43.0); u = .35 * t + .65 * T.ease(t); v = T.ease(min(1, t * 1.25))
    loc = Vector((tip.x + 1.0 + 5.2 * u, tip.y + 7.0 + 5.6 * u, tip.z + 2.1 + 11.5 * u)); el = rad(-7 - 34.5 * v); az = rad(2 - 10 * u); d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    return loc, loc + d * 50, 24 - 4 * v
for f in range(1, FRAMES + 1, 2):
    loc, tgt, le = path(f); T.cam_key(cam, f, loc, tgt, lens=le)
B.finish(); A.linear([ev]); K.quiet(s)
A.render_block(s, mode, KEYF, __file__)
