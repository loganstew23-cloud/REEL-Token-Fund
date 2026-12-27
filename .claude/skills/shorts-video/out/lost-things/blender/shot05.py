"""SHOT 05 (F49): Next@4 door@8 Mrs.@15 Cole@19 got@22 back@25 nine@29 umbrellas@32 and@40 a@41 husband@42
Night, Mrs. Cole's pink porch. Lost umbrellas slide off the porch roof into her arms, one by one; the ninth pops open over her @32. Her husband comes up from the lane into the light, lifts his hat @42 and waves;
she looks at him, not impressed, and hands him an umbrella. I watch from my own porch behind them.
usage: /opt/bpy/bin/python shot05.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q2 as Q
from mathutils import Vector, Matrix, Euler
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 49; KEYF = dict(a=12, b=33, c=47); sm = W.sm; rad = math.radians
s = W.setup('night', spp, pct); T.anim_setup(F)
W.lane(-32, 14, skip={(-1, 1)}, far=False, lights=False); Q.open_porch()
NOU = [k for k in W.BIG if k != 'umbrella']   # exactly nine umbrellas in this picture
W.scatter(130, (-3.7, 7.5, -22, 9.5), 7, kinds=NOU, keep=lambda x, y: not (x < -1.0 and y > 2.5) and not (abs(x) > 5.4 and y > -30))
for q, (x, y, R, h) in enumerate(((2.9, 1.5, 1.7, 1.5), (-3.3, -2.2, 1.0, .9), (3.2, -7, 2.2, 2.2), (-3.0, -12, 1.8, 1.8), (1.2, -19, 2.6, 2.6))): Q.heap((x, y), R, h, 60, 1.1, q + 2, [k for k in NOU if k not in ('bike', 'kite')])
for kd, x, y, z, rz, k, sc in (('mug', -4.5, 6.95, .12, 30, 4, 2), ('book', -4.95, 7.35, .12, 20, 6, 1.7), ('glove', -4.3, 5.2, .12, 70, 1, 2), ('teddy', -4.15, 8.55, .12, 150, 0, 1.5), ('ball', -5.0, 8.9, .12, 0, 1, 1.5), ('duck', -4.75, 9.35, .12, 120, 0, 1.9), ('boot', -4.45, 7.75, .12, 60, 3, 1.5), ('sock', -3.6, 8.2, .0, 30, 5, 2.2), ('clock', -3.3, 7.3, .0, 200, 1, 1.7), ('skate', -2.8, 8.4, 0, 70, 7, 1.2), ('cap', -4.95, 7.9, .12, 160, 5, 1.8), ('case', -2.6, 6.6, 0, 40, 5, 1.1), ('ball', -3.05, 9.2, 0, 0, 2, 1.4), ('toycar', -4.3, 9.45, .12, 25, 4, 2)): W.item(kd, (x, y, z), (0, 0, rz), sc, k)
def path(f): t = sm(0, 49, f); return Vector((-3.95, 11.1, 2.40)).lerp(Vector((-3.83, 10.2, 2.32)), t), Vector((-6.05, 5.0, 2.15)).lerp(Vector((-5.20, 5.0, 1.98)), t), 25

# ------------------------------------------------------------------ Mrs. Cole + nine umbrellas (all keyed in the space of her body)
c = W.cole(); U = c.U; AT = (-5.98, 6.55, .82); RZ = 146
G = Vector((.28, -.88, .50))                                             # where the bunch goes through her arms
LAND = {5: 6, 6: 12, 7: 18, 8: 24}; COLK = [0, 4, 1, 6, 2, 3, 7, 5]; GIVE = 4; POP = 32
def dip(f): return sum(math.exp(-((f - x - 1.2) / 1.3) ** 2) for x in list(LAND.values()) + [31])
def lerpk(f, ks):
    for (f0, v0), (f1, v1) in zip(ks, ks[1:]):
        if f <= f1: u = sm(f0, f1, f); return tuple(p + (q - p) * u for p, q in zip(v0, v1))
    return ks[-1][1]
HEAD = [(1, (-12, 4, 0)), (10, (-6, 4, 0)), (20, (-14, 4, 0)), (24, (-6, 4, 0)), (28, (-18, 4, 0)), (32, (4, 2, 0)), (35, (4, 0, 0)), (38, (6, -30, 0)), (49, (8, -34, 4))]
TW = [(1, (0,)), (35, (0,)), (40, (-8,)), (44, (-15,)), (49, (-16,))]
slot = {}
for i in range(8):
    an = (6, 16, 28, 42, 22, 10, 35, 50)[i]; slot[i] = (G + Vector((.012 * (i % 3 - 1) + (i - 3.5) * .06, -.10 + .13 * (i % 2) - .02 * i, .10 * ((i * 3) % 4) - .1)), Vector((math.sin(rad(an)), .10 - .10 * (i % 3), math.cos(rad(an)))))
def ulocal(i, f):
    """(point on the shaft at the arms, up direction) of closed umbrella i in her body space, units U."""
    p, up = slot[i]
    if i in LAND:
        t = LAND[i]
        if f < t: q = (t - f) / 7.0; return p + Vector((-2.2 * q - 1.0 * q * q, -1.2 * q, 2.2 * q + 8.5 * q * q)), (up + Vector((.55 * q, .3 * q, 0))).normalized()
        k = math.exp(-(f - t) / 1.6) * math.cos((f - t) * 1.7) * .10; return p + Vector((0, 0, k)), up
    return p, up
def give(f):
    """The yellow one she takes out of the bunch and holds out to him: 0 in the bunch, 1 held out."""
    return sm(39.5, 44.5, f)
um = {i: Q.brolly(COLK[i], 1.12) for i in range(8)}
par = W.N.umbrella(None, col='#ff4f6d', col2='#fff0d8', s=1.18); cano = [o for o in par.children if o.name.startswith('u') and not o.name.startswith(('us', 'ut'))][0]
def mat_up(p, up): return Q.look_m(p, up, (.3, -1, 0))
f = 1.0
while f <= F + 3:
    d = dip(f); hd = lerpk(f, HEAD); tw = lerpk(f, TW)[0]; g = give(f); breathe = .4 * math.sin(f * .4)
    hs = slot[GIVE][0] + slot[GIVE][1] * 1.0
    out = Vector((-2.02, -1.25, .42)); rh = Vector((-.48, -1.18, .80)).lerp(hs, sm(36, 39.5, f)).lerp(out, g) + Vector((0, -.55 * math.sin(math.pi * g), .25 * math.sin(math.pi * g)))
    Q.keyp(c, f, AT, RZ, 'stand', None, L=(.70, -1.22, .92 - .1 * d), R=tuple(rh), body=(-3 + 3.5 * d + 4 * g, tw, 0), head=(hd[0] + 3 * d, hd[1], hd[2]), lk=7 * d, rk=7 * d, ll=(4 * d, 2), rl=(4 * d, 2), prefL=(38, -4, 25, 80), prefR=(40, 0, 20, 70))
    P = Q.pel(c)
    for i, o in um.items():
        p, up = ulocal(i, f)
        if i == GIVE:
            dr = up.lerp(Vector((-.74, -.60, -.30)), g).normalized(); hp = Vector((rh.x, rh.y, rh.z)); p = p.lerp(hp - dr * 1.0 * (1 - g) - dr * .95 * g, sm(36, 39.5, f)); up = dr
        m = P @ mat_up(p * U, up); Q.key_mat(o, f, m)
    # the ninth: floats down shut, handle first, and pops open over her head
    t = max(0.0, (30 - f) / 8); hp = Vector((.66, -1.0, 1.0)) + Vector((-2.0 * t - t * t, -1.6 * t, 2.0 * t + 8 * t * t)); up = Vector((.34 + .4 * t, .50, 1.0)); jig = .05 * math.exp(-abs(f - 33) / 2) * math.sin(f * 2.4) if f > 31 else 0
    Q.key_mat(par, f, P @ Q.look_m(hp * U, up.cross(Vector((1, 0, 0))), up + Vector((jig, 0, 0))))
    k = 0 if f < POP - 1 else (1.14 if abs(f - POP) < .3 else .55 if f < POP else 1.05 if f < POP + 1.6 else .97 if f < POP + 2.6 else 1); cano.scale = (.13 + .87 * k, .13 + .87 * k, 2.1 - 1.1 * min(1, k)); cano.location.z = .72 - .28 * (1 - min(1, k)); cano.keyframe_insert('scale', frame=f); cano.keyframe_insert('location', frame=f)
    f += .5
for f_, e in ((1, 'meh'), (31.5, 'open'), (34, 'meh'), (39, 'flat'), (43, 'meh')): c.face(f_, e)
for f_, x, z in ((1, .1, 1), (8, 0, .2), (12, .1, 1), (26, .1, 1), (31, 0, .4), (35, -1, .1), (49, -.7, 0)): c.gaze(f_, x, z)

# ------------------------------------------------------------------ the husband
h = Q.husband(); Q.hold_case(h); Uh = h.U; S0, S1, S2 = Vector((-.6, 4.0, 0)), Vector((-3.7, 5.75, 0)), Vector((-4.62, 6.15, .12)); HRZ = 206 - 360
wv = dict(la=(4, 14), le=45)
A.walk(h, 24, 35, S0, S1, 9, expr='smile', over=lambda f: dict(la=(4, 14), le=45)); A.walk(h, 35, 38.5, S1, S2, 9, rot_z=None, over=lambda f: dict(la=(4, 14), le=45))
h_yaw0 = math.degrees(h.root.rotation_euler.z); HRZ = A.unwrap(HRZ, h_yaw0)
def rimside(): m = Q.head_w(h) @ Q.basis(h.hat_on); return m @ Vector((-.95 * Uh, -.45 * Uh, .06 * Uh))
Q.keyp(h, 39.3, S2, HRZ * .8 + h_yaw0 * .2, 'stand', 'grin', la=(4, 14), le=45, ra=(70, 20), re=70, head=(0, 8, 0))
h.root.location = S2; h.root.rotation_euler = (0, 0, rad(HRZ)); GRAB = 40.8
def hk(f, R, expr=None, **kw):
    d = dict(la=(4, 14), le=45); d.update(kw); Q.keyp(h, f, S2, HRZ, 'stand', expr, R=R, prefR=(120, 40, 0, 60), **d)
hk(GRAB, None, head=(4, 14, 0)); hk(GRAB, rimside, head=(4, 14, 0)); hw = Q.head_w(h) @ Q.basis(h.hat_on); h.hat_in.parent = h.el['R']; lm = Q.elbow_w(h, 'R').inverted() @ hw; h.hat_in.location = lm.translation; h.hat_in.rotation_euler = lm.to_euler()
Q.vis(h.hat_in, 1, False); Q.vis(h.hat_on, 1, True); Q.vis(h.hat_in, GRAB, True); Q.vis(h.hat_on, GRAB, False)
UP = Vector((-2.05, -.35, 3.15))
def lp(p): return tuple(p)
for f_, p, hd in ((42, (-1.95, -.5, 3.22), (8, 16, 5)), (43.5, (-2.35, -.5, 3.02), (4, 16, 7)), (45, (-1.75, -.5, 3.25), (2, 14, 2)), (46.5, (-2.35, -.5, 3.02), (4, 16, 6)), (48, (-1.8, -.5, 3.24), (2, 14, 2)), (49.5, (-2.3, -.5, 3.05), (4, 16, 5)), (51, (-1.85, -.5, 3.2), (2, 14, 3))): hk(f_, lp(p), 'grin' if f_ == 42 else None, head=hd, body=(3 if f_ == 42 else 0, 0, 0))
h.gaze(38, .4, .3); h.gaze(49, .3, .25)

# ------------------------------------------------------------------ me, on my own porch
m = W.me(); MP = (-6.42, .75, .82); RL = Vector((-6.05, 1.25, 1.74)); RR = Vector((-6.05, .3, 1.74))
for f_, e, hd, b, gz in ((1, 'flat', (-4, 40, 4), (12, 0, 0), (.5, .3)), (13, 'open', (-12, 44, 0), (14, 0, 0), (.5, .5)), (24, None, (-8, 42, 4), (14, 0, 0), (.5, .3)), (31, None, (-10, 42, 0), (12, 0, 0), (.5, .4)), (33, 'shock', (-8, 44, 0), (6, 0, 0), (.5, .3)), (39, None, (-6, 44, 0), (12, 6, 0), (.5, 0)), (43, 'open', (-6, 46, 6), (18, 8, 0), (.5, 0)), (51, None, (-6, 46, 8), (18, 8, 0), (.5, 0))):
    Q.keyp(m, f_, MP, 118, 'stand', e, L=RL, R=RR, head=hd, body=b, prefL=(60, 10, 0, 40), prefR=(60, 10, 0, 40)); m.gaze(f_, *gz)

W.face_light((-4.3, 8.3, 2.7), 75, '#ffd0a0', .5); W.light('PorchC', (-6.4, 6.3, 3.25), 60, '#ffc070', .25); W.light('PorchMe', (-6.2, 3.9, 2.9), 42, '#ffd9a0', .3); W.light('Moon', (5, 2, 14), 1700, '#9fb4ff', 3)
W.light('LaneW', (3.6, -4.2, 3.4), 260, '#ffb868', .6); W.light('LaneB', (-1.0, -12, 6), 420, '#b08aff', 1.2)
cam = T.camera(*path(1)[:2], 25)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); Q.render(s, mode, KEYF, __file__)
