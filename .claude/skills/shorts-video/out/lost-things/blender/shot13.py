"""SHOT 13 (F48): I@3 could@5 have@6 waited@8 on@12 the@13 porch@14 again.@18 I@27 ran,@29 in@37 one@40 shoe.@43
On my porch step, one hand on the post, I look back at the empty lit bench for one long beat; my face sets, I jump off the step and run up the dark lane after Biscuit, gown flying, one red shoe, one sock, toward the glowing mountain and the first pink light.
usage: /opt/bpy/bin/python shot13.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q5 as Q, bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 48; KEYF = dict(a=11, b=24, c=45); sm = W.sm
s = W.setup('night', spp, pct); T.anim_setup(F)
Q.street(); W.scatter(22, (-3.4, 3.4, 1, 14), 4, kinds=[k for k in W.BIG if k != 'bike'], keep=lambda x, y: abs(x + .5) > 1.7 and not (1.1 < x < 3.4 and 4.0 < y < 7.2))
for o in Q.houses(): Q.tint(o, None, (0, 1 if abs(o.location.y) < 1 and o.location.x < 0 else 0, 1))
for o in Q.lamps(): Q.tint(o, None, (1, 1, 1) if o.location.y < 13 else (.06, .06, .10))
for n in ('LaneL1', 'LaneL2'): bpy.data.objects[n].data.energy *= .5
m = W.me(); P0 = Vector((-5.62, -1.78, .74)); L = Vector((-4.30, -1.35, 0))
def stand(f, rz, expr=None, far=0, **k): A.plant(m, f, P0, rz, 'stand', expr, la=(40, 66) if far else (-28, 70), le=0 if far else 34, ra=(0, 7), re=10, **k)   # arm angles solved so the left hand lies on the porch post
stand(1, 104, 'flat', head=(2, -10, 0)); stand(3.5, 106, None, head=(3, -2, 0))
stand(7.5, 126, 'worried', far=1, head=(3, 54, 3), body=(0, 6, 0)); stand(14, 126, None, far=1, head=(4, 56, 5), body=(1, 6, 0)); stand(18, 126, None, far=1, head=(10, 54, 5), body=(2, 6, 0))
stand(21.5, 100, 'flat', head=(0, -22, 0)); m.face(22, 'angry'); stand(22.8, 98, None, head=(5, -24, 0))
A.plant(m, 24.6, P0, 98, 'stand', None, la=(-34, 14), ra=(-34, 14), le=30, re=30, ll=(48, 0), rl=(48, 0), lk=84, rk=84, body=(24, 0, 0), head=(-20, -8, 0))
J = P0.lerp(L, .5); J.z = .86
m.root.location = J; m.root.rotation_euler = (0, 0, math.radians(112)); m.P('stand', la=(70, 40), ra=(70, 40), le=40, re=40, ll=(44, 0), rl=(-22, 0), lk=60, rk=50, body=(8, 0, 0), head=(-8, -10, 0)); m.key(26.2)
A.plant(m, 27.8, L, 134, 'stand', 'open', la=(20, 26), ra=(-20, 26), le=60, re=60, ll=(40, 0), rl=(30, 0), lk=72, rk=66, body=(20, 0, 0), head=(-12, 0, 0))
R1, R2 = Vector((-1.75, 2.0, 0)), Vector((-.45, 10.2, 0))
B.run(m, 28.6, 36, L, R1, period=7); B.run(m, 36, 51, R1, R2, period=7); Q.flap(Q.gown_tails(m), 26, 52)
d = W.Dog('biscuit', (0, 24, 0), 180, 1.12); Q.gallop(d, 1, F + 3, (.7, 19, 0), (.4, 40, 0), 4.8, z=lambda x, y: W.lz(y)); d.wag(1, F + 3, 46, 2.5, 26)
Q.halo('#ffb060', '#ff6a9a', k=2.0); [Q.halo_key(f, v) for f, v in ((1, .85), (24, .95), (50, 1.25))]
bs = Q.back_sun('#ff9a70'); [Q.power(bs, f, e) for f, e in ((1, 2.0), (24, 2.2), (50, 3.0))]
W.light('Porch', (-6.6, 1.6, 3.0), 110, '#ffe0a0', .35); fl = W.face_light((-3.5, -2.6, 2.6), 55, '#ffd0a0', .5); W.light('Moon', (6, 6, 16), 1500, '#a8c0ff', 3)
def path(f):
    """Slow push toward the bench over my shoulder, then the camera sets off with me: heading 45 deg left -> straight up the lane."""
    y = -4.05 + .014 * f + sum(.60 * sm(27, 42, f * k / 60) * f / 60 for k in range(1, 61)); u = sm(21.5, 39.5, f); x = -2.5 + 2.8 * sm(20, 46, f); z = 2.4 - 1.5 * sm(22, 47, f)
    h, p = math.radians(47.5 - 43.5 * u), math.radians(-7 + 18 * sm(20, 45, f)); return Vector((x, y, z)), Vector((x - math.sin(h) * math.cos(p) * 9, y + math.cos(h) * math.cos(p) * 9, z + math.sin(p) * 9)), 26 - 3 * sm(16, 46, f)
cam = T.camera(*path(1)[:2], 26)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
