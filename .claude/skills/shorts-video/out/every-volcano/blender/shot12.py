"""SHOT 12 (43.24-46.36 s, F37): Those were never volcanoes. They were engines.
Low over the curved ground: leaning glowing mountains, our balloon city drifting between them. One long pull-back to the whole Earth: the mountains sit on ONE side; the jets light in a wave and roar @30; Earth starts to move left.
usage: /opt/bpy/bin/python shot12.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, space as S, kit_q4 as Q
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 37; KEYF = dict(a=6, b=24, c=35); rad = math.radians
s = S.setup('space', spp, pct); T.anim_setup(F); R = 100.0; st = S.stars(3400, 9000, (4, 13)); Q.better_cones(); e = S.earth(R, 74); bpy.data.objects['EarthB'].rotation_euler = (rad(-30), 0, 0); Q.earth_detail(); Q.atmo_key([(1, .10), (11, .12), (19, 1)])
# ---- camera path first: the hero cones are placed through the opening frame
lerp = Q.lerp; U0 = Vector((.15, -.70, .70)).normalized(); AL = 8.6; C0 = U0 * (R + AL); L0 = 21; FW = (Vector((.05, 1, 0)) - U0 * Vector((.05, 1, 0)).dot(U0)).normalized(); RT = FW.cross(U0); T0 = C0 + (FW * .95 - U0 * .335) * 40
gd = lambda s_, l_: (U0 + FW * (s_ / R) + RT * (l_ / R)).normalized()                       # ground direction: s ahead of the lens, l to the right
C1 = Vector((146, -540, 112)); L1 = 29
def path(f):
    v = Q.track([(1, 0), (6, .11), (12, .33), (18, .57), (24, .79), (30, .93), (39, 1.0)], f); al = AL * ((C1.length - R) / AL) ** v; w = (al - AL) / (C1.length - R - AL)
    dr = U0.lerp(C1.normalized(), T.ease(v)).normalized(); T1 = Vector((lerp(0, 36, T.ease((f - 21) / 13)), 0, -4)); return dr * (R + al), T0.lerp(T1, T.ease(min(1, w * 2.6)) ** .7), lerp(L0, L1, v)
c0, t0, l0 = path(1); Q.clear_globe(e, gd(0, 0), .26); Q.clear_globe(e, gd(26, 1), .27); Q.clear_globe(e, gd(48, 3), .24)
HV = [(12.0, -4.4, 5.0, 0, 0), (17, 4.9, 6.6, 1, 1), (26, -7.0, 8.0, 2, 1), (33, 9.5, 9.5, 0, 1), (43, -2.5, 10.5, 1, 0), (52, 17, 12.0, 2, 0), (44, -23, 11.0, 0, 0), (33, 28, 9.5, 1, 0), (64, 5, 12.5, 0, 0)]
for k, (s_, l_, h) in enumerate(((-3, -11, 5), (-7, 10, 6), (-18, -5, 6.5), (-22, 14, 8), (-24, -20, 7), (2, 17, 6), (4, -20, 6), (-34, 2, 8), (-38, 22, 9), (15, 21, 6.5), (20, -25, 7))): Q.mini(e, gd(s_, l_), h, 200 + k)
rp = random.Random(2); [bpy.data.objects.remove(o) for o in list(e['spin'].children) if o.data and o.data.name.startswith('P_puff') and o.location.x > 10 and rp.random() < .6]
V = [Q.hero_cone(e, gd(s_, l_), h, k, look, bool(lg), ((1, .42), (10, .50), (24, 1.0)), .24, F) for k, (s_, l_, h, look, lg) in enumerate(HV)]
r = random.Random(8); RK = [W.K.rock_mesh(k) for k in range(6)]
for k in range(230):                                                                        # boulders + small ember vents: the ground is never bare
    s_ = r.uniform(4, 62); d = gd(s_, r.gauss(0, 15)); q = r.uniform(.12, .42) * (1 if r.random() > .12 else 2.0) * min(1, .22 + s_ / 28); W.put(RK[k % 6], d * (R + .02), (k, k * 2, 0), q, e['spin'])
VN = B.glow('Vent', '#ff9a1c', 1.3)
for k in range(46): d = gd(r.uniform(5, 60), r.gauss(0, 14)); o = T.sphere(f'vn{k}', r.uniform(.10, .30), d * (R + .03), VN, (1, 1, 1), seg=8, ring=6); o.parent = e['spin']; T.camera_only(o)
# ---- our balloon city: small lit houses between the mountains, one near the lens
r = random.Random(4); W.H['mode'] = 'above'
for k, (sx, sy, D, sc) in enumerate(((-.62, -.62, 9, .10), (.40, .42, 26, .13), (-.45, .50, 34, .13), (-.05, .36, 44, .13), (.70, .62, 40, .13), (-.78, .30, 24, .10), (.12, -.62, 17, .09), (.86, .34, 30, .10), (.20, .58, 60, .15), (-.15, .66, 52, .15))):
    p = c0 + Q.ray_dir(c0, t0, l0, sx, sy) * D; o = W.float_house(k, p, sc, r.uniform(-30, 30), e['spin'], f'city{k}'); A.key_obj(o, 1, p); A.key_obj(o, 13, p + Vector((.25, 0, .35))); A.key_obj(o, 26, p + Vector((.1, 0, -.1)))
mo = S.moon((140, 330, 262), 40); [A.key_obj(mo, f, rot=(0, 0, z)) for f, z in ((1, 0), (F + 2, 12))]
Q.fire(e, 22, 28, F, .95, 1.9, 30)
for f, x in ((1, 0), (29, 0), (33, -5), (F + 2, -20)): A.key_obj(e['root'], f, (x, 0, 0))
S.drift(st, F + 2, 5)
W.finish(); 

cam = T.camera(C0, T0, L0)
for f in range(1, F + 3, 2): loc, tg, le = path(f); T.cam_key(cam, f, loc, tg, lens=le)
B.finish()
for q in mode.split(','): A.render_block(s, q, KEYF, __file__)
