"""SHOT 10 (33.16-36.24 s): "Yes, Mom, I'm extremely fucking busy." through gritted teeth, steam, frozen horrible smile.
usage: /opt/bpy/bin/python shot10.py -- a|b|c|<frame>|1,8,15,...|anim [pct] [spp]"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, bpy
from world import *
import kit_q4 as K
mode, pct, spp = args(); s = W.setup(spp, pct); F, at = begin(__file__); W.sky('night')

# ---- set
R = room(hide=('tv',), clock_on=False, table=False, eyes=('open', 'left', 'half', 'wide', 'shut')); L = lights('night', tv_e=16); K.clock_patch(); K.dead_fish(R['fish'])
for o in bpy.data.objects:
    if o.name.startswith(('TV', 'Stand', 'Con', 'Router')): o.hide_render = True
d = dave(); K.wide_grits(d); pad = controller(); ph = phone(); ph.scale = (1.5, 1.5, 1.5)
cu = K.curl('CurlA', 6); tail = K.curl('CurlT', 3, .030, .015, taper=True); K.curl('CurlP', 2, .022, .013, taper=True); K.curl('CurlQ', 2, .02, .012, taper=True); cp, cq = bpy.data.objects['CurlP'], bpy.data.objects['CurlQ']
root = empty('CurlRoot', (0, -.03, 0), ph)
for i, (x, y, z, r) in enumerate([(0, 0, -.02, .05), (.035, 0, .04, .038), (-.03, 0, .035, .04), (.03, -.0, -.07, .036), (-.025, 0, -.075, .034)]): ball(f'CurlB{i}', r, (x, y, z), K.mom_hair(), root, ico=True)
v1 = K.vein(d, 'VeinA', [(38, 24), (44, 14), (39, 7), (47, -3), (44, -12)]); v2 = K.vein(d, 'VeinB', [(-40, 22), (-46, 12), (-41, 5), (-49, -5)])
nk = bpy.data.objects['Dave_neckm']; R0 = random.Random(2)
nv = [K.tube(f'NeckV{i}', [(x + .012 * math.sin(k * 2.1 + i), y, -.09 + .045 * k) for k in range(5)], [.008] * 5, mat('VeinM', '#7a2550'), nk, 5) for i, (x, y) in enumerate(((.032, -.058), (-.036, -.054)))]
LP.area('KeyW', (1.1, -.5, 2.2), (0, 1.0, 1.75), 26, (1, .62, .38), .6)            # warm lamp side
face = LP.area('KeyF', (-.55, -.7, 1.55), (0, 1.0, 1.7), 9, (.55, .85, 1), .5)
st = K.Steam(3)

# ---- acting
T.anim_setup(F); YES, MOM, IM, EX, FU, BU = (at(t) for t in (33.30, 33.72, 34.24, 34.36, 35.24, 35.60))
bz = round(BU); SK = [n for n in ('Dave_skin', 'Dave_fore', 'Dave_noseM', 'DaveEar', 'Dave_lid', 'Dave_neck', 'Stubble') if ('m', n) in LP._M]
say = {}                                                                           # mouth per frame: syllables pull the lips off the teeth
for a, b, m in ((YES, 3, 'gritB'), (MOM, 3, 'gritB'), (IM, 1, 'gritB'), (EX, 2, 'gritB'), (at(34.62), 3, 'gritB'), (at(34.96), 2, 'gritB'), (FU, 2, 'gritB')):
    for k in range(b): say[round(a) + k] = m
for f in range(1, F + 3):
    t = (f - 1) / 12; g = ease(f, 1, FU); ex = ease(f, EX, EX + 9); fu = ease(f, FU - 1, FU + 2); fz = ease(f, bz - 1, bz + 1); live = 1 - fz
    ov = math.exp(-(max(0, f - bz)) * .55) * math.cos((f - bz) * 1.7) * fz                       # the smile lands with an overshoot
    ye = max(0, 1 - abs(f - YES - 1) / 2.5); mo = max(0, 1 - abs(f - MOM - 1) / 2.5)
    sh = (.8 + 2.6 * ex + 3 * fu) * live; j = lambda k: sh * math.sin(f * 2.4 + k) * (1 if f % 2 else -.8)
    d.pose(lean=4 + 5 * g - 3 * fz, side=.4 * j(1), nod=-3 + 7 * ye + 8 * mo + 5 * ex * live + 5 * fu * live - 7 * fz + 5 * ov, tilt=-5 - 5 * mo + 5 * g + .8 * j(0) + 13 * fz + 5 * ov, turn=-10 * mo * live + 1.1 * j(2) + 3 * fz)
    d.stretch(.02 + .06 * ex + .10 * ease(f, EX + 6, FU) + .12 * fu + .05 * ov + .005 * j(3)); d.sit((0, 1.16), seat=.5, feet=.42, spread=.2)
    pp = V((.10 + .002 * j(1), .70, 1.06 + .05 * g + .004 * j(4))); pad.location = pp; pad.rotation_euler = (rad(52), rad(2 * j(1)), rad(14)); K.key(pad, f); d.reach('L', pp + V((.095, .035, -.03)))
    bpy.context.view_layer.update(); H = d.head.matrix_world; r = d.head_r; HR = H.to_3x3().normalized()
    ear = H @ V((-.98 * r, -.06 * r, .80 * r)); ph.location = ear + HR @ V((-.055, -.03, 0)); ph.rotation_euler = (HR @ Euler((rad(8), 0, rad(62))).to_matrix()).to_euler('XYZ', ph.rotation_euler); K.key(ph, f)
    bpy.context.view_layer.update(); P = ph.matrix_world
    hand = V((-.27 - .01 * g, .80, 1.15 + .02 * g + .006 * j(2) - .05 * fu)); d.reach('R', hand)
    a = P @ V((0, -.02, -.10)); K.spring_to(cu, a, hand + V((0, -.02, .03)), f)
    sw = math.sin(t * 7); K.spring_to(tail, hand + V((0, -.02, .02)), hand + V((.05 * sw, -.05, -.20 - .02 * math.cos(t * 9))), f)
    K.spring_to(cp, P @ V((.03, -.03, .06)), P @ V((.10 + .02 * sw, -.05, .20 + .02 * sw)), f); K.spring_to(cq, P @ V((-.02, -.03, .05)), P @ V((-.05 + .03 * sw, -.04, .22)), f)
    # face
    tw = (f % 5 in (0, 1)) and f > IM; tw2 = f % 7 in (2, 3) and f > EX
    m = 'teeth' if f >= bz else say.get(f, 'gritA' if f % 6 < 3 or ex > .5 else 'grit')
    lid = .44 - .24 * ex + .12 * ye - .18 * fz; look = (-.75 * mo, 0) if f < IM else (.05 * j(0) * live, .1 * live)
    d.expr(m, lid, -1.0 + 1.7 * fz, look, .5 * fu + .8 * fz)
    if f < bz:
        d.lid['luL'].rotation_euler.x += rad(46 if tw else 0); d.lid['llL'].rotation_euler.x -= rad(16 if tw else 0); d.lid['luR'].rotation_euler.x += rad(34 if tw2 else 0); d.brow['L'].rotation_euler.y += rad(-12 if tw else 0)
    elif f in (bz + 4, bz + 5): d.lid['luL'].rotation_euler.x += rad(60)                    # one eye twitches in the frozen smile
    d.key(f); K.glints(d, f)
    K.flush(SK, f, .10 + .30 * ex + .32 * fu - .12 * fz)
    pu = (.35 + .9 * ex + .5 * fu) * (1 + .22 * math.sin(f * 2.1))
    for o in nv: o.scale = (max(.05, ex * 1.1), .05 + ex * (1 + .25 * math.sin(f * 2.1)), 1); K.key(o, f, 'scale')
    # steam from the ears
    rate = 2 if FU <= f < bz else 3
    if f >= EX - 1 and f % rate == 0 and f < bz + 1 or f in (round(YES) + 1, round(MOM) + 1):
        big = 1.0 if f < EX else 1.25 + .5 * fu
        for sx in (1, -1): st.emit(f, H @ V((sx * 1.02 * r, .05 * r, (1.02 if sx > 0 else 1.32) * r)), HR @ V((sx * (.24 + .16 * fu), -.02, .10)), .052 * big, 9, F)
    elif f in (bz + 3, bz + 6):                                                          # last little toots
        st.emit(f, H @ V((1.02 * r, .05 * r, 1.02 * r)), HR @ V((.16, -.02, .08)), .04, 7, F)
gaze(1, 'open'); gaze(round(MOM), 'left'); gaze(round(EX), 'half'); gaze(round(FU), 'wide')
# ---- camera
cam = camera((.1, -.35, 1.6), (0, 1.0, 1.7), 30, (0, .8, 1.7), 3.0)
def path(u):
    e = ease(u, 0, .72); z = ease(u, .66, .84); q = .006 * math.sin(u * 61) * (1 - z) * ease(u, .35, .6)
    return lerp((.16, -.62, 1.55), (.02, -.44, 1.70), e), lerp((-.05, 1.0, 1.60), (-.03, 1.0, 1.79), max(e, z)), -5 + 11 * e + 60 * q
cam_path(cam, F, path, lambda u: (0, .82, 1.75))
W.run(__file__, F, (5, 27, F - 3))
