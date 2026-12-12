"""SHOT 1 (0.00-5.04 s, 60 frames): A hotel owner wrapped a melting glacier in white blankets the size of 3 football fields.
The owner walks down the glacier towards the camera dragging the last white strip's edge over her shoulders; it lays out behind her over bare ice.
Camera starts low and close in front of her, then rises and pulls back like a drone to reveal the huge white patch (her half)
against the bare blue ice (his half), the hotels tiny below. A wooden sign with the number 3 stands at the strip's top corner.
usage: /opt/bpy/bin/python shot01.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bmesh
import bpy
from mathutils import Vector
T = W.T

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 48
FRAMES = 60; KEYF = dict(a=1, b=30, c=FRAMES)

s = T.reset(samples=spp, exposure=-1.0); s.render.resolution_percentage = pct
XA, XB = -24.0, -19.5                    # the last strip (one 4.5 m roll wide, on her seam grid)
H = W.build(fleece_on=False)
W.fleece(x1=XA, name='Fleece_L'); W.fleece(x0=XB, name='Fleece_R')
W.sandbags([(W.SEAM_X - 0.5, y) for y in (2, 9, 16, 24, 33, 44, 56, 70, 86)] + [(x, W.SNOUT_Y - 3.1) for x in (-45, -38, -31, -11, -5)], 'sb')
strip = W.fleece(x0=XA, x1=XB, y0=W.SNOUT_Y - 3.6, y1=95.0, name='LaidStrip', lump=0.3)
T.anim_setup(FRAMES)

# she walks from y=62 down to y=38 (towards the camera), dragging the strip's front edge over her shoulders
Y0, Y1 = 62.0, 38.0; XC = (XA + XB) / 2
cutter = T.box('strip_cut', (6.0, 120.0, 80.0), (XC, Y0 - 60.0, 0), None); cutter.hide_render = True; cutter.display_type = 'WIRE'
b = strip.modifiers.new('unroll', 'BOOLEAN'); b.operation = 'DIFFERENCE'; b.object = cutter; b.solver = 'FLOAT'

def tug(f):
    """Snappy tug beats (24 fps standard): 2-frame anticipation (dip, lean back, hands drop), a quick yank forward-up with a
    small overshoot, then settle. Returns (dip m, lean deg, hand lift m)."""
    for f0 in (7, 23):
        k = f - f0
        if 0 <= k <= 7:
            return [(-0.04, -5, -0.05), (-0.06, -7, -0.07), (0.03, 12, 0.1), (0.02, 14, 0.12), (0.0, 11, 0.07), (0.0, 9, 0.02), (0.0, 9, 0.0), (0.0, 9, 0.0)][k]
    return (0.0, 9, 0.0)

def her_y(f):
    u = (f - 1) / (FRAMES - 1); u = 0.12 * u + 0.88 * T.ease(u)
    return Y0 + (Y1 - Y0) * u

# exact surfaces from the evaluated meshes (cutter off while sampling): bare ice in front, the fresh strip behind her
b.show_viewport = False; bpy.context.view_layer.update()
_c = {}
def top(x, y, names):
    k = (round(x, 2), round(y, 2), names)
    if k not in _c: _c[k] = W.surf_z(x, y, names=names)
    return _c[k]
def strip_top(x, y): return top(x, y, ('LaidStrip',))
def ice_top(x, y): return top(x, y, ('Glacier',))
o = W.owner(); T.neck_rig(o)
sign = W.num_sign('sign3', '3', (XA - 1.3, Y0 + 3.0, W.surf_z(XA - 1.3, Y0 + 3.0) - 0.15), rot_z=math.radians(-18), size=1.1)
# draped lip: the blanket's front edge lifted in her hands, falling back to the ice behind her (built in a slope frame)
HAND_Z = o.torso_top + 0.06; LIP_L = 1.4
bm = bmesh.new(); NU, NV = 36, 10; vs = []
for j in range(NV + 1):
    v = j / NV; row = []
    for i in range(NU + 1):
        uu = (i / NU - 0.5) * 4.45
        hx = HAND_Z * math.exp(-(uu / 0.8) ** 2) + 0.06
        fall = 1 - (3 * v * v - 2 * v ** 3)
        row.append(bm.verts.new((uu, v * LIP_L, (hx - 0.06) * fall + 0.06 + 0.04 * math.sin(uu * 3.1 + v * 2))))
    vs.append(row)
for j in range(NV):
    for i in range(NU): bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
lip = T.mesh_obj('Lip', bm, bpy.data.materials['LaidStrip_mat'], smooth=True); lip.modifiers.new('t', 'SOLIDIFY').thickness = 0.05
lpiv = bpy.data.objects.new('lip_piv', None); T.link(lpiv); lip.parent = lpiv

for f in range(1, FRAMES + 1):
    y = her_y(f); px = XC + 0.05
    dip, lean, lift = tug(f)
    pz = ice_top(px, y) + 0.005 + min(0.0, dip)
    o.place((px, y, pz), rot_z=0.0); o.root.rotation_euler = (math.radians(lean), 0, 0)
    bpy.context.view_layer.update()
    PH = (Y0 - y) / 1.1                                    # one stride cycle per 1.1 m
    legL, legR = T.walk_legs_stride(o, PH % 1.0, 0.11 * o.h)
    sh = T.shoulders(o); bob = 0.02 * math.sin(PH * math.tau * 2)
    armL = (sh['L'] + Vector((0.17, -0.04, 0.02)), Vector((0.3, 0.2, HAND_Z + 0.04 + bob + lift)))
    armR = (sh['R'] + Vector((-0.17, -0.04, 0.02)), Vector((-0.3, 0.2, HAND_Z + 0.04 + bob + lift)))
    T.pose_true(o, armL=armL, armR=armR, legL=legL, legR=legR)
    o.expr('proud' if f < 44 else 'smile'); T.look(o, 0.0, 0.02)
    o.key(f); T.key_head(o, f, back=-6 + 2 * math.sin(PH * math.tau))
    # the lip rides with her hands; the laid strip starts where the lip touches down
    ly = y + 0.24; lz = (ice_top(XC, ly) + strip_top(XC, ly + LIP_L)) / 2
    pitch = math.atan2(strip_top(XC, ly + LIP_L) - ice_top(XC, ly), LIP_L)
    lpiv.location = (XC, ly, ice_top(XC, ly) + 0.03 + lift + min(0.0, dip)); lpiv.rotation_euler = (pitch, 0, 0)
    lpiv.keyframe_insert('location', frame=f); lpiv.keyframe_insert('rotation_euler', frame=f)
    cutter.location = (XC, ly + LIP_L - 60.0 - 0.15, 0); cutter.keyframe_insert('location', frame=f)

# camera: close and low in front of her -> drone rise and pull back to the reveal of the whole white half
P1 = Vector((XC, her_y(1), ice_top(XC, her_y(1))))
T.key_light(P1 + Vector((0, 0, 1.2)), (0.25, -1.0, 0.55), dist=16, size=10, energy=1800)
cam, tgt, fo = T.cam_rig(P1 + Vector((1.9, -3.8, 1.4)), P1 + Vector((0, 0.6, 1.15)), lens=28, fstop=3.2)
for f in (1, 18, 38, FRAMES):
    y = her_y(f); P = Vector((XC, y, ice_top(XC, y)))
    if f == 1:    loc, look, lens = P + Vector((1.25, -3.7, 1.2)), P + Vector((-0.35, 1.0, 1.35)), 26
    elif f == 18: loc, look, lens = P + Vector((3.6, -7.2, 3.6)), P + Vector((-0.4, 1.6, 1.0)), 26
    elif f == 38: loc, look, lens = P + Vector((12.0, -26.0, 18.0)), P + Vector((-6.0, 6.0, -1.0)), 22
    else:         loc, look, lens = Vector((-6.0, -128.0, 92.0)), Vector((-12.0, 40.0, 2.0)), 20
    T.cam_key_rig(cam, tgt, f, loc, look, lens=lens, fo=fo, focus=P + Vector((0, 0.2, 1.0)))
cam.data.dof.aperture_fstop = 3.2; cam.data.dof.keyframe_insert('aperture_fstop', frame=1)
cam.data.dof.aperture_fstop = 9.0; cam.data.dof.keyframe_insert('aperture_fstop', frame=FRAMES)
T.smooth_keys()
b.show_viewport = True

D = os.path.dirname(HERE); NN = '01'
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
