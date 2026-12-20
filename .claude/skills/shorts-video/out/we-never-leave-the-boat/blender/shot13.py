"""SHOT 13 (42.12-44.08 s): Up top, the rich are screaming.  usage: /opt/bpy/bin/python shot13.py -- a|b|c|anim|<frame> [pct] [spp]
Night sun deck in panic (the ship has stopped): the top-hat man screams with both arms up and flings his cocktail; a sun-hat
woman sprints past screaming and bumps a man into the pool (splash); the crown man crashes into a gold lounger and knocks it
over; a woman clutches her head. Hand-held camera rushes in low from the rail to the top-hat man's screaming face."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q3 as K
import bpy
from mathutils import Vector, Euler
import toolkit as T, blocky as B

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 24; KEYF = dict(a=1, b=12, c=FRAMES)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
B.night(moon_energy=0.5)
T.anim_setup(FRAMES)
H = W.sun_deck(night=True)
# warm key from the bar side so faces read at night
kl = bpy.data.lights.new('FaceKey', 'AREA'); kl.energy = 1400; kl.size = 6; kl.color = (1.0, 0.82, 0.62)
ko = bpy.data.objects.new('FaceKey', kl); T.link(ko); ko.location = (6, -12, 5.5); T.aim(ko, Vector((0, -6, 1.2)))

# ---- top-hat man (rich0): screams, arms up, flings his cocktail, stumbles back
R0 = W.rich(0); P0 = Vector((1.3, -6.4, 0))
R0.at(1, P0, -8, 'sip', 'shock', head=(0, -10, 0))
R0.at(3, P0, -8, 'sip', None, ra=(70, -10, 0), re=110, head=(-10, -5, 0), body=(-4, 0, 0))        # anticipation
R0.at(5, P0 + Vector((0, 0.15, 0)), -6, 'scream', 'scream', ra=(165, 30), re=10, la=(160, 30), le=40, lift=0.12)
R0.at(7, P0 + Vector((0.05, 0.3, 0)), -4, 'scream', None, lift=0.0)
R0.at(10, P0 + Vector((0.1, 0.42, 0)), 4, 'panic_a', None, head=(-18, 8, 0))
R0.at(13, P0 + Vector((0.1, 0.5, 0)), -6, 'panic_b', None, head=(-18, -8, 0))
R0.at(16, P0 + Vector((0.12, 0.55, 0)), 2, 'scream', None, lift=0.08)
R0.at(19, P0 + Vector((0.12, 0.58, 0)), -4, 'scream', None, la=(150, 40), ra=(160, 25), lift=0.0)
R0.at(22, P0 + Vector((0.12, 0.6, 0)), 3, 'scream', None, la=(158, 28), ra=(150, 38), head=(-20, 6, 0), lift=0.05)
R0.at(24, P0 + Vector((0.12, 0.6, 0)), 0, 'scream', None, lift=0.0)
glass = W.drink('FlyDrink', (0, 0, 0), c='#ff9f43')

# ---- sun-hat woman (rich1): sprints across screaming, bumps rich2 into the pool at f9
R1 = W.rich(1); y1 = -4.25
for i, f in enumerate(range(1, FRAMES + 1, 2)):
    x = 2.6 - 0.68 * (f - 1)
    R1.at(f, (x, y1 + 0.08 * (i % 2), 0.04 if i % 2 else 0.0), -90 + (8 if i % 2 else -8), 'panic_a' if i % 2 else 'panic_b', 'scream' if i == 0 else None,
          body=(18, 0, 0), lk=60 if i % 2 else 20, rk=20 if i % 2 else 60)

# ---- quiff man (rich2) at the pool edge: bumped (f9), windmills, falls backwards into the pool (f10-14), splash
R2 = W.rich(2); P2 = Vector((-3.2, -2.75, 0))
R2.at(1, P2, 20, 'stand', 'shock', la=(30, 30), ra=(30, 30), le=60, re=60, head=(-5, 20, 0))
R2.at(8, P2, 25, 'stand', None, la=(40, 35), ra=(40, 35), le=60, re=60, head=(-8, 30, 0))
R2.at(10, P2 + Vector((0.1, 0.35, 0.05)), 10, 'panic_a', 'scream', body=(-25, 0, 0))
R2.root.rotation_euler = (rad(-35), 0, rad(10)); R2.key(11)
R2.at(12, P2 + Vector((0.15, 1.2, 0.25)), None, 'panic_b', None, body=(-20, 0, 0)); R2.root.rotation_euler = (rad(-75), 0, rad(10)); R2.key(12)
R2.at(14, P2 + Vector((0.2, 2.3, -0.35)), None, 'panic_a', None, ll=(60, 10), rl=(80, 10)); R2.root.rotation_euler = (rad(-95), 0, rad(10)); R2.key(14)
R2.at(17, P2 + Vector((0.2, 2.6, -0.15)), None, 'panic_b', None, ll=(70, 10), rl=(60, 10)); R2.root.rotation_euler = (rad(-95), 0, rad(10)); R2.key(17)
R2.at(24, P2 + Vector((0.2, 2.7, -0.08)), None, 'panic_a', None, ll=(70, 10), rl=(60, 10)); R2.root.rotation_euler = (rad(-95), 0, rad(10)); R2.key(24)
rr = random.Random(4); sp0 = P2 + Vector((0.2, 2.4, 0.2))
Msp = B.mat('Splash', '#dff6ff', rough=0.2)
for i in range(16):
    a = rr.uniform(0, 2 * math.pi); d = rr.uniform(0.6, 1.8); hgt = rr.uniform(0.8, 2.2)
    o = T.sphere(f'Splash{i}', rr.uniform(0.07, 0.16), sp0, Msp, seg=10, ring=6)
    o.scale = (0.001,) * 3; o.keyframe_insert('scale', frame=13)
    o.scale = (1, 1, 1.3); o.keyframe_insert('scale', frame=14); o.keyframe_insert('location', frame=14)
    o.location = sp0 + Vector((math.cos(a) * d * 0.6, math.sin(a) * d * 0.6, hgt)); o.keyframe_insert('location', frame=17)
    o.location = sp0 + Vector((math.cos(a) * d, math.sin(a) * d, 0.0)); o.keyframe_insert('location', frame=21)
    o.scale = (0.001,) * 3; o.keyframe_insert('scale', frame=21)
ring = T.cyl('SplashRing', 0.4, 0.4, 0.04, sp0 + Vector((0, 0, -0.02)), Msp, seg=20)
ring.scale = (0.001, 0.001, 1); ring.keyframe_insert('scale', frame=13); ring.scale = (1, 1, 1); ring.keyframe_insert('scale', frame=14)
ring.scale = (4.5, 4.5, 1); ring.keyframe_insert('scale', frame=22); ring.scale = (0.001, 0.001, 1); ring.keyframe_insert('scale', frame=24)

# ---- crown man (rich4): runs for the rail, slams into gold lounger 2 and tips it over, stumbles
R4 = W.rich(4)
B.run(R4, 1, 7, (-0.9, -4.0, 0), (-1.45, -7.55, 0), period=4, expr='scream')
R4.at(8, (-1.5, -7.85, 0), 20, 'panic_a', None, body=(35, 0, 0), lift=-0.05)
R4.at(10, (-1.75, -8.3, 0), 35, 'panic_b', None, body=(45, 0, 0), lift=-0.15)
R4.at(13, (-1.85, -8.55, 0), 20, 'panic_a', None, body=(25, 0, 0))
R4.at(17, (-1.8, -8.6, 0), 10, 'scream', None)
R4.at(24, (-1.8, -8.6, 0), 14, 'scream', None, lift=0.04)
lg = bpy.data.objects['Lounger3']; piv = Vector((-2.4, -8.8, 0)); o0 = lg.location.copy()     # tips over sideways (to -X)
for f, th in ((1, 0), (8, 0), (9, -35), (11, -100), (13, -88), (24, -92)):
    R = Euler((0, rad(th), 0)).to_matrix(); lg.location = piv + R @ (o0 - piv); lg.rotation_euler = (0, rad(th), 0)
    lg.keyframe_insert('location', frame=f); lg.keyframe_insert('rotation_euler', frame=f)

# ---- bun woman (rich3): clutches her head, screams, her drink flies too
R3 = W.rich(3); P3 = Vector((3.7, -6.2, 0))
R3.at(1, P3, -25, 'sip', 'worried')
R3.at(4, P3, -25, 'stand', 'scream', la=(150, -15), ra=(150, -15), le=120, re=120, head=(-12, 0, 0), lift=0.06)
R3.at(8, P3 + Vector((0, 0.1, 0)), -20, 'stand', None, la=(150, -15), ra=(150, -15), le=125, re=125, head=(-15, 12, 0), body=(-5, 0, 0))
R3.at(13, P3 + Vector((0, 0.15, -0.0)), -30, 'stand', None, la=(145, -12), ra=(150, -15), le=120, re=128, head=(-10, -12, 0), lk=25, rk=25, lift=-0.1)
R3.at(18, P3 + Vector((0, 0.15, 0)), -22, 'stand', None, la=(150, -15), ra=(145, -12), le=125, re=120, head=(-15, 10, 0))
R3.at(24, P3 + Vector((0, 0.15, 0)), -26, 'stand', None, la=(150, -15), ra=(150, -15), le=120, re=120, head=(-12, -8, 0))
glass3 = W.drink('FlyDrink3', (0, 0, 0), c='#7fe0a0')

# drinks: in the hand, then flung in tumbling arcs (hand positions read back from the rig)
def fling(gl, c, side, f_hold, f_go, f_land, land, spin=3):
    for f in range(1, f_go + 1):
        s.frame_set(f); gl.location = c.hand_world(side) + Vector((0, 0, 0.05)); gl.rotation_euler = (0, 0, 0)
        gl.keyframe_insert('location', frame=f); gl.keyframe_insert('rotation_euler', frame=f)
    p0 = gl.location.copy(); p1 = Vector(land)
    for k, f in enumerate(range(f_go + 1, f_land + 1)):
        t = (k + 1) / (f_land - f_go); gl.location = p0.lerp(p1, t) + Vector((0, 0, 2.2 * math.sin(math.pi * t)))
        gl.rotation_euler = (spin * 2 * math.pi * t, spin * math.pi * t, 0); gl.keyframe_insert('location', frame=f); gl.keyframe_insert('rotation_euler', frame=f)
fling(glass, R0, 'R', 1, 4, 13, (3.2, -1.0, 0.18))
fling(glass3, R3, 'R', 1, 3, 12, (7.2, -3.0, 0.02))

# ---- camera: low from the rail, hand-held rush in to the top-hat man's screaming face
W.extras([('rich', 0, (-6, 8.5, 0), -180, 'stand', 'panic_a|panic_b', 'scream'), ('rich', 1, (-2.5, 10, 0), -133, 'stand', 'scream', 'shock'), ('rich', 2, (3, 9.2, 0), -86, 'stand', 'panic_b|panic_a', 'worried'), ('rich', 3, (7.5, 8, 0), -39, 'stand', 'facepalm', 'scream'), ('rich', 4, (11, 4, 0), 8, 'stand', 'panic_a|panic_b', 'shock'), ('rich', 5, (-11, 3, 0), 55, 'stand', 'scream', 'worried'), ('rich', 0, (-12.5, -3, 0), 102, 'stand', 'panic_b|panic_a', 'scream'), ('rich', 1, (12.5, -2, 0), 149, 'stand', 'facepalm', 'shock'), ('rich', 2, (9, 11.5, 0), -164, 'stand', 'panic_a|panic_b', 'worried'), ('rich', 3, (-9, 12, 0), -117, 'stand', 'scream', 'scream')], 1, FRAMES)   # more people (user 2026-12-14): the whole deck panics
cam = B.cam((0, -13.2, 1.5), (-0.5, -4.5, 1.3), lens=18)
T.cam_key(cam, 1, Vector((-0.2, -12.0, 1.0)), Vector((-0.9, -4.5, 1.45)), lens=17, focus=6.5, fstop=5)
T.cam_key(cam, 8, Vector((0.0, -11.0, 1.15)), Vector((-0.6, -5.0, 1.5)), lens=17.5, focus=4.5)
T.cam_key(cam, 15, Vector((0.35, -10.0, 1.35)), Vector((0.5, -5.5, 1.65)), lens=19, focus=4.3)
T.cam_key(cam, FRAMES, Vector((0.65, -9.0, 1.6)), Vector((1.3, -5.9, 1.85)), lens=24, focus=3.15)
B.finish()
B.shake(cam, 1, FRAMES, amp=0.007, freq=6)

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
