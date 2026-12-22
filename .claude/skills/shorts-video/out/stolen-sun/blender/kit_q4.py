"""Helpers of quarter 4 (shots 12-15) of 'Stolen Sun'.   import kit_q4 as Q
moon(loc, R, cam)  the full Moon that hangs where the Sun was (shot 15)
Baby(h, seat)      the giant baby: W.giant('baby') with its own chubby two-bone arms, big wet eyes with lids, brows, wobbly mouth, toes.
                   b.body(f, ...) pose + key, b.hug(f, sun, ...) hands on the ball, b.arm(...) free arm, b.lids / b.brow / b.mouth / b.eyes_star(f, ...)
nursery(F, ...)    crib (rail top RAIL, bars, quilt), wallpaper wall, window, shelf, teddy, mobile, giant blocks.   tears(...)   splash(...)
finger_hand(...)   chubby hand with one stretched finger (shot 13).   shades(c, up), rope(c), sled(...)   MY tools from shot 11.
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Euler, noise
import world as W
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
rad = math.radians; M = B.mat

# ==================================================================================== MOON (shot 15)
def moon(loc, R, cam_loc, halo=3.4):
    """Cream full moon with soft real craters (vertex colours + relief), a cool halo turned to cam_loc. Same size and place as W.sun."""
    e = B.empty('TheMoon', loc); r = random.Random(12); cr = []
    f0 = (Vector(cam_loc) - Vector(loc)).normalized()
    for k in range(260):
        d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(); a = r.choice((.07, .09, .11, .15, .20, .27))
        if all(d.angle(q) > (a + b) * 1.12 for q, b in cr) and len(cr) < 46: cr.append((d, a))
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=6, radius=1.0); cl = bm.verts.layers.float_color.new('Col'); A_, B_, C_ = (Vector(B.lin(c)) for c in ('#fff4d2', '#dcc8a6', '#c0ab8c'))
    for v in bm.verts:
        d = v.co.normalized(); h = 0.0; sea = W.sm(.02, .30, noise.noise(d * 1.7 + Vector((3, 1, 7)))); col = A_.lerp(B_, .55 * sea)
        for q, a in cr:
            t = d.angle(q) / a
            if t < 1.25:
                h += (-.030 * (1 - t * t) if t < 1 else 0) * min(1, a / .15) +   .010 * math.exp(-((t - 1.0) / .13) ** 2); col = col.lerp(C_, .55 * W.sm(1.08, .45, t)); col = col.lerp(Vector((1, 1, .92)), .42 * math.exp(-((t - 1.04) / .13) ** 2))
        v.co = d * (1 + h); v[cl] = (*col, 1)
    g = W.mk('StarMoonBall'); at = g.N.new('ShaderNodeVertexColor'); at.layer_name = 'Col'; em = g.N.new('ShaderNodeEmission'); lw = g.N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .4
    n = g.xyz(g.g.outputs['Normal']); lit = g.rng(g.math('ADD', g.math('MULTIPLY', n['X'], -.45), g.math('MULTIPLY', n['Z'], .75)), -.9, .9, .74, 1.10)   # soft light from the upper left so the craters read
    c = g.mix(g.rng(lw.outputs['Facing'], .45, 1.0, 0, .55), at.outputs['Color'], '#9fb6ff'); g.L.new(c, em.inputs['Color']); g.L.new(g.math('MULTIPLY', lit, 1.0 * T.gain()), em.inputs['Strength']); g.L.new(em.outputs[0], g.N['Material Output'].inputs['Surface'])
    o = T.mesh_obj('MoonBall', bm, g.m, smooth=True); o.scale = (R,) * 3; o.parent = e; o.visible_shadow = False; o.rotation_euler = (0, 0, rad(20))
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=48, radius=1.0); h = T.mesh_obj('MoonHaloDisc', bm, W._halo_mat('StarMoonHalo', '#b4ccff', 1.0, 2.2)); h.scale = (R * halo,) * 3; h.parent = e; h.rotation_euler = f0.to_track_quat('Z', 'Y').to_euler(); h.location = -f0 * R * 1.7; T.camera_only(h); return e, o

# ==================================================================================== BABY
RAIL = 6.0; SEAT = (0, 60, 0.0); SR = 9.5          # rail top I stand on, baby's seat on the mattress, radius of the hugged Sun
def tubemesh(pts, r, seg=10, taper=.55):
    """Round stick through points as mesh data (verts, faces): same topology for the same number of points -> shape keys."""
    n = len(pts); P_ = [Vector(p) for p in pts]; V_ = []; Fc = []
    for i, p in enumerate(P_):
        d = (P_[min(n - 1, i + 1)] - P_[max(0, i - 1)]).normalized(); a = d.cross(Vector((0, 1, 0))).normalized(); b = d.cross(a); k = r * (taper + (1 - taper) * math.sin(math.pi * (i + .5) / n) ** .5)
        V_ += [p + (a * math.cos(q * math.tau / seg) + b * math.sin(q * math.tau / seg)) * k for q in range(seg)]
    for i in range(n - 1): Fc += [(i * seg + q, i * seg + (q + 1) % seg, (i + 1) * seg + (q + 1) % seg, (i + 1) * seg + q) for q in range(seg)]
    V_ += [P_[0], P_[-1]]; Fc += [(len(V_) - 2, (q + 1) % seg, q) for q in range(seg)] + [(len(V_) - 1, (n - 1) * seg + q, (n - 1) * seg + (q + 1) % seg) for q in range(seg)]
    return V_, Fc
def shaped(name, shapes, r, m, parent):
    """Stick object with shape keys. shapes = [(name, pts)], the first is the basis."""
    V_, Fc = tubemesh(shapes[0][1], r); me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V_], [], Fc); me.shade_smooth(); me.materials.append(m); o = bpy.data.objects.new(name, me); T.link(o); o.parent = parent; o.shape_key_add(name='Basis')
    for n, p in shapes[1:]:
        k = o.shape_key_add(name=n)
        for q, v in zip(k.data, tubemesh(p, r)[0]): q.co = v
    return o
def orient(o, a, b, f=None, up=Vector((0, 0, 1))):
    """Put a segment (built from its joint at 0 down -Z) between world points a -> b."""
    q = (Vector(a) - Vector(b)).normalized(); x = q.cross(up); x = Vector((1, 0, 0)) if x.length < 1e-3 else x.normalized(); y = q.cross(x); o.location = a; o.rotation_euler = Matrix((x, y, q)).transposed().to_euler('XYZ', o.rotation_euler)
    if f is not None: o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
def ik(a, b, l1, l2, pole):
    """Elbow point of a two-bone arm a -> b bent toward `pole` (direction)."""
    a, b = Vector(a), Vector(b); d = b - a; L = min(d.length, (l1 + l2) * .999); u = d.normalized(); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(0, l1 * l1 - x * x)); p = Vector(pole); p = (p - u * p.dot(u)).normalized(); return a + u * x + p * h
SKN = W.GIANT_SKIN
def _skin(): return M('GiantSkinBaby', '#b698ff', .55)
def _eye_mat():
    if 'GiantEye' in B._M: return B._M['GiantEye']
    g = W.mk('GiantEye'); p = g.p; q = g.xyz(g.tc.outputs['Object']); c = g.ramp(g.math('MULTIPLY_ADD', q['Z'], .5, .5), [(.02, '#9a5cff'), (.16, '#4a2496'), (.36, '#170c30'), (1.0, '#0d0720')]); g.L.new(c, p.inputs['Base Color']); g.L.new(c, p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = .55 * T.gain(); p.inputs['Roughness'].default_value = .5; p.inputs['Specular IOR Level'].default_value = .1; return g.m
def tear_mat():
    if 'GiantTear' in B._M: return B._M['GiantTear']
    g = W.mk('GiantTear'); p = g.p; lw = g.N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .35; c = g.mix(lw.outputs['Facing'], '#8fdcff', '#f4fdff'); g.L.new(c, p.inputs['Base Color']); g.L.new(c, p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = .38 * T.gain(); p.inputs['Roughness'].default_value = .05; p.inputs['Coat Weight'].default_value = 1.0; p.inputs['Alpha'].default_value = .86; return g.m
class Baby:
    HS = 1.45                                                           # head size
    def __init__(s, h=60.0, seat=SEAT):
        s.seat = seat; c = s.c = W.giant('baby', h, 'baby'); U = s.U = c.U; Sk = _skin()
        for k, v in list(c.faces.items()): [bpy.data.objects.remove(o) for o in list(v.children_recursive)]
        c.faces = {}; dead = [o for sd in 'LR' for o in c.sh[sd].children_recursive if o.type == 'MESH'] + [o for o in bpy.data.objects if o.name.startswith('babyck')]; [bpy.data.objects.remove(o) for o in dead]
        for o in [c.head, *c.kn['R'].children, *c.kn['L'].children]:
            if o.data and o.data.materials and o.data.materials[0].name.startswith(('skin', 'shoe')): o.data.materials[0] = Sk
        c.torso.modifiers['bev'].width = .42 * U; c.torso.modifiers['bev'].segments = 6
        for sd in 'LR':
            for o in list(c.hip[sd].children) + list(c.kn[sd].children):
                if o.type == 'MESH' and 'bev' in o.modifiers and '.uleg' in o.name or '.lleg' in o.name: o.modifiers['bev'].width = .26 * U; o.modifiers['bev'].segments = 5
        c.neck.scale = (s.HS * 1.10, s.HS, s.HS * .98); b = c.head.modifiers['bev']; b.width = .40 * U; b.segments = 8; hr = s.hr = c.hr
        [bpy.data.objects.remove(o) for o in [bpy.data.objects.get('babycurl')] if o]; Cu = M('GiantCurl', '#ffb84a', .7)
        for n, (x0, y0, R_, turns, r0, lean_, fl) in enumerate(((0, -.16, .25, 1.45, .070, 0, 1), (-.17, .02, .16, 1.2, .050, -.10, -1), (.16, .05, .15, 1.2, .048, .12, 1))):   # one big curl + two small ones, thick root to thin tip
            N_ = 26; pts = []
            for i in range(N_): u = i / (N_ - 1); an = -math.pi / 2 + u * turns * math.tau; q_ = R_ * (1 - .72 * u); pts.append(((x0 + lean_ * min(1, u * 3) + fl * (q_ * math.cos(an))) * U, (y0 - .10 * u) * U, (1.20 + R_ + q_ * math.sin(an) * 1.0) * U))
            cu_ = T.tube(f'bcurl{n}', pts, r0 * U, Cu, c.head)
            for i, sp_ in enumerate(cu_.data.splines[0].points): sp_.radius = 1.0 - .72 * i / N_
        for o in c.kn['R'].children:
            if '.shoe' in o.name: o.modifiers['bev'].width = .12 * U; o.modifiers['bev'].segments = 5
        # the sock foot: striped like the giant sock of shot 5, yellow toe and heel patch
        [bpy.data.objects.remove(o) for o in [bpy.data.objects.get('babyskfL')] if o]; g = W.mk('GiantSockF'); q = g.xyz(g.tc.outputs['Object']); yy = g.math('DIVIDE', q['Y'], U); g.L.new(g.ramp(g.math('ADD', yy, .65), [(0, '#ffd25a'), (.20, '#ff4f6d'), (.37, '#ffffff'), (.53, '#ff4f6d'), (.69, '#ffffff'), (.85, '#ff4f6d'), (1.02, '#ffd25a')], 'CONSTANT'), g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .95
        bp_ = g.N.new('ShaderNodeBump'); bp_.inputs['Strength'].default_value = .6; bp_.inputs['Distance'].default_value = .02 * U; g.L.new(g.math('SINE', g.math('MULTIPLY', q['X'], 34 / U)), bp_.inputs['Height']); g.L.new(bp_.outputs[0], g.p.inputs['Normal'])
        o = B.rbox('babysf', (1.10 * U, 1.30 * U, .36 * U), (0, -.12 * U, -.85 * U), g.m, c.kn['L'], .16 * U, seg=6)
        # toes + soft sole pads on the bare foot, round heel
        for k in range(5): q = T.sphere(f'btoe{k}', (.17 - .016 * k) * U, ((.36 - .175 * k) * U, (-.70 + .012 * k * k) * U, -.90 * U), Sk, (1, 1.05, .95), 20, 14); q.parent = c.kn['R']
        Pd = M('GiantPad', '#e6a4ee', .6)
        for x, y, r1, r2 in ((0, -.22, .33, .20), (0, .26, .24, .17)): q = T.sphere(f'bpad{y}', 1, (x * U, y * U, -.995 * U), Pd, (r1 * U, r2 * U, .035 * U), 24, 12); q.parent = c.kn['R']
        # ears, nose
        for sx in (-1, 1): q = T.sphere(f'bear{sx}', .17 * U, (sx * .665 * U, .02 * U, .52 * U), Sk, (.55, .8, 1.0), 20, 14); q.parent = c.head; q = T.sphere(f'beari{sx}', .10 * U, (sx * .72 * U, -.03 * U, .52 * U), Pd, (.5, .8, 1.0), 16, 10); q.parent = c.head
        q = T.sphere('bnose', .062 * U, s.fp(0, .455, .01), M('GiantNose', '#d489ea', .5), (1.25, .8, .9), 18, 12); q.parent = c.head
        s.Ch = M('GiantCheek', '#ff8fcf', .8)
        for sx in (-1, 1): q = B.empty(f'bcheek{sx}', s.fp(sx * 50, .36, -.03), c.head, (0, 0, rad(sx * 50))); o = T.sphere(f'bck{sx}', 1, (0, 0, 0), s.Ch, (.145 * U, .05 * U, .095 * U), 24, 14); o.parent = q
        # eyes: unit balls inside squashed empties, so lids turn like real lids
        s.eye, s.lid, s.pool, s.star, s.brw = {}, {}, {}, {}, {}; Wt = B.glow('GiantGlint', '#ffffff', 1.5); Go = B.glow('GiantGlintG', '#ffd98a', 1.1)
        for sd, sx in (('L', 1), ('R', -1)):
            e = B.empty(f'beye{sd}', s.fp(sx * 25, .585, -.012), c.head, (0, 0, rad(sx * 25))); e.scale = (.190 * U, .090 * U, .255 * U); s.eye[sd] = e; T.sphere(f'beb{sd}', 1, (0, 0, 0), _eye_mat(), seg=96, ring=64).parent = e
            for n, x, z, r_, mm in (('a', .24, .36, .27, Wt), ('b', -.36, -.20, .12, Wt), ('c', .10, -.62, .17, Go)): y = -math.sqrt(max(0, 1 - x * x - z * z)) * 1.0; q = T.sphere(f'begl{sd}{n}', r_, (x, y, z), mm, (1.12, .35, .88 if n != 'c' else .5), 36, 24); q.parent = e; K_ = q.scale.copy(); C_ = Vector((x, y, z)); q.location = (0, 0, 0); q.scale = (1, 1, 1); [setattr(v, 'co', (C_ + Vector((v.co.x * K_.x, v.co.y * K_.y, v.co.z * K_.z))).normalized() * 1.04) for v in q.data.vertices]      # glints lie ON the eyeball, under the lids (r 1.09)
            q = W.put(W.star_mesh(), (.0, -1.14, -.02), (0, 0, 0), .001, e); q.color = (*B.lin('#ffe07a'), 1); s.star[sd] = q
            bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=40, radius=1.09); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -.02], context='VERTS'); q = T.mesh_obj(f'blid{sd}', bm, Sk, smooth=True); q.visible_shadow = False; q.parent = e; s.lid[sd] = q
            q = T.sphere(f'bpool{sd}', 1, (0, -.60, -.76), tear_mat(), (.70, .55, .24), 20, 12); q.parent = e; s.pool[sd] = q
            bz = B.empty(f'bbrow{sd}', s.fp(sx * 25, .915, .012), c.head, (0, 0, rad(sx * 25))); shaped(f'bbr{sd}', [('b', [(x * .17 * U, 0, .035 * U * (1 - x * x)) for x in [q / 5 - 1 for q in range(11)]])], .036 * U, M('GiantBrow', '#6a3fb0', .7), bz); s.brw[sd] = bz
        # mouth: line with shape keys (pout -> smile, wobble) + an open crying mouth with one tooth
        def arc(w, k, wob=0.0): return [s.fp(math.degrees(x * w / .66), .265 + k * (1 - x * x) + wob * math.sin(x * 7.5), .004) for x in [q / 9 - 1 for q in range(19)]]
        In = M('GiantInk', '#43206e', .4); s.mth = shaped('bmouth', [('pout', arc(.155, .070)), ('smile', arc(.215, -.105)), ('wob', arc(.155, .055, .022)), ('flat', arc(.12, .0))], .026 * U, In, c.head)
        e = s.op = B.empty('bopen', s.fp(0, .245, -.012), c.head); q = T.sphere('bop', 1, (0, 0, 0), M('GiantMouth', '#5a1f4e', .5), (.150 * U, .045 * U, .115 * U), 32, 20); q.parent = e; q = T.sphere('bto', 1, (0, -.022 * U, -.050 * U), M('GiantTongue', '#ff7f9f', .5), (.095 * U, .034 * U, .055 * U), 24, 14); q.parent = e; q = B.rbox('btooth', (.060 * U, .030 * U, .050 * U), (.0, -.034 * U, .082 * U), M('GiantTooth', '#ffffff', .3), e, .012 * U)
        # arms: two world-space segments + cuff per side
        s.l1, s.l2 = 1.02 * U, 1.16 * U; s.seg = {}; Sl = M('baby_sleeve', '#7fd4ff'); wd = .74 * U; Cf = M('GiantCuffB', '#ffffff', .8)
        for sd in 'LR':
            up = B.rbox(f'barm{sd}', (wd * 1.04, wd * 1.04, s.l1 + wd), (0, 0, 0), Sl, None, .33 * U, seg=6); fo = B.rbox(f'bfore{sd}', (wd * .94, wd * .94, s.l2 + wd * .55), (0, 0, 0), Sl, None, .30 * U, seg=6)
            for o, l, x in ((up, s.l1, wd), (fo, s.l2, wd * .55)):
                for v in o.data.vertices: v.co.z += -l / 2 - (0 if o is up else (wd * .55 - .94 * wd) / 2 * 0)
            cu = B.rbox(f'bcuff{sd}', (wd * 1.04, wd * 1.04, .22 * U), (0, 0, -s.l2 * .93), Cf, fo, .10 * U, seg=4); s.seg[sd] = (up, fo)
        s.lids(None); s.brow(None); s.mouth(None)
    def fp(s, th, z, off=0.0):
        """Point on the face cylinder: angle (deg, + = its left), height and lift in body units."""
        r = .66 * s.U + off * s.U; return (r * math.sin(rad(th)), -r * math.cos(rad(th)), z * s.U)
    # ---- face keys
    def lids(s, f, a=-40, slant=16, pool=1.0, sq=1.0):
        """a = -60 wide open .. 60 shut; slant = sad outer corners."""
        for sd, sx in (('L', 1), ('R', -1)):
            aa = a if isinstance(a, (int, float)) else a[0 if sd == 'L' else 1]; l, p = s.lid[sd], s.pool[sd]; l.rotation_euler = (rad(aa), rad(sx * slant), 0); k = max(.001, pool); p.scale = (.70 * min(1, k + .1), .55 * k, .24 * k); p.location = (0, -.60, -.76)
            if f is not None: l.keyframe_insert('rotation_euler', frame=f); p.keyframe_insert('scale', frame=f)
    def brow(s, f, up=0.0, ang=20):
        """ang > 0 = inner ends UP (sad)."""
        for sd, sx in (('L', 1), ('R', -1)):
            b = s.brw[sd]; x, y, _ = s.fp(sx * 25, 0, .012); b.location = (x, y, (.915 + up) * s.U); b.rotation_euler = (0, rad(sx * ang), rad(sx * 25))
            if f is not None: b.keyframe_insert('location', frame=f); b.keyframe_insert('rotation_euler', frame=f)
    def mouth(s, f, smile=0.0, wob=0.0, flat=0.0, op=0.0, w=1.0):
        k = s.mth.data.shape_keys.key_blocks
        for n, v in (('smile', smile), ('wob', wob), ('flat', flat)):
            k[n].value = v
            if f is not None: k[n].keyframe_insert('value', frame=f)
        s.op.scale = (max(.001, w * min(1, op * 1.6)), max(.001, min(1, op * 3)), max(.001, op)); s.mth.scale = (1,) * 3 if op < .12 else (.001,) * 3
        if f is not None: s.op.keyframe_insert('scale', frame=f); s.mth.keyframe_insert('scale', frame=f)
    def eyes_star(s, f, k):
        for q in s.star.values(): q.scale = (max(.001, .46 * k),) * 3; q.scale.y = max(.001, .15 * k); q.keyframe_insert('scale', frame=f)
    # ---- body + arms
    def body(s, f, lean=12, twist=0, side=0, nod=8, turn=0, tilt=0, lift=0.0, seat=None, legs=(24, 24), kn=(8, 8)):
        c = s.c; c.sit_at(seat or s.seat, 0, 'sit', None, None, body=(lean, twist, side), head=(nod, turn, tilt), lift=lift, lk=kn[0], rk=kn[1])
        for sd, sx, o in (('L', 1, legs[0]), ('R', -1, legs[1])): c.hip[sd].rotation_euler = (rad(-90 - lean + 2), 0, rad(sx * o))
        c.root.location.z -= 0; c.key(f); bpy.context.view_layer.update()
    def shoulder(s, sd): sx = 1 if sd == 'L' else -1; return s.c.pelvis.matrix_world @ Vector((sx * 1.16 * s.U, -.08 * s.U, 1.56 * s.U))
    def arm(s, f, sd, wrist, pole, stretch=1.0):
        """stretch > 1 = longer arm segments (a reach toward the lens)."""
        for o in s.seg[sd]: o.scale = (1, 1, stretch)
        l1, l2 = s.l1 * stretch, s.l2 * stretch; a = s.shoulder(sd); e = ik(a, wrist, l1, l2, pole); d = Vector(wrist) - e; w = e + d.normalized() * l2; orient(s.seg[sd][0], a, e, f); orient(s.seg[sd][1], e, w, f); return e
    def hug_hands(s, R=SR, hs=None):
        """Two chubby hands lying on a ball of radius R (each root sits at the ball centre)."""
        s.R = R; s.hh = {}; hs = hs or .66 * s.U; Sk = _skin(); Na = M('GiantNailB', '#d3beff', .4)
        for sd, sx in (('L', 1), ('R', -1)):
            e = B.empty(f'bhug{sd}', (0, 0, 0)); t = .325 * hs
            B.rbox(f'bpalm{sd}', (.96 * hs, .46 * hs, 1.02 * hs), (sx * .06 * hs, -(R + .10 * hs), 0), Sk, e, .22 * hs, seg=6)
            for j in range(4):
                z = (j - 1.5) * .275 * hs; r_ = math.sqrt(R * R - z * z) + t * .40; a = .40 * hs / R; L_ = ((.27, .24, .20), (.31, .27, .22), (.31, .27, .22), (.25, .22, .18))[j]; q0 = B.empty(f'bfg{sd}{j}', (0, 0, 0), e, (0, rad(-sx * (j - 1.5) * 4), 0))
                for k, l in enumerate(L_):
                    l = l * hs; am = a + (l / 2) / R; o = B.rbox(f'bf{sd}{j}{k}', (l + t * .75, t * (1 - .05 * k), t * (1 - .05 * k)), (-sx * math.sin(am) * r_, -math.cos(am) * r_, z), Sk, q0, t * .42, rot=(0, 0, -sx * am), seg=5); a += l / R
                    if k == 2: B.rbox(f'bfn{sd}{j}', (t * .46, t * .14, t * .50), (-sx * math.sin(am + .10 * hs / R) * (r_ + t * .45), -math.cos(am + .10 * hs / R) * (r_ + t * .45), z), Na, q0, t * .08, rot=(0, 0, -sx * (am + .10 * hs / R)))
            for k in range(2):
                am = (.52 + .34 * k) * hs / R; o = B.rbox(f'bth{sd}{k}', (t * 1.12, t * 1.05, .34 * hs + t * .7), (-sx * (.10 + .05 * k) * hs, -math.cos(am) * (R + t * .42), math.sin(am) * (R + t * .42)), Sk, e, t * .45, rot=(-am, 0, 0), seg=5)
            s.hh[sd] = e
    def hug(s, f, sun, az=(66, 66), el=(30, 30), squeeze=0.0):
        """Hands on the ball at `sun` (root empty, already placed): az = how far to the side, el = how far below the middle."""
        for i, (sd, sx) in enumerate((('L', 1), ('R', -1))):
            e = s.hh[sd]; e.location = sun; e.rotation_euler = (rad(el[i]), 0, rad(sx * (az[i] - squeeze))); e.keyframe_insert('location', frame=f); e.keyframe_insert('rotation_euler', frame=f)
            a = rad(az[i] - squeeze + 36); w = Vector(sun) + Vector((sx * math.sin(a) * math.cos(rad(el[i])), -math.cos(a) * math.cos(rad(el[i])), -math.sin(rad(el[i])))) * (s.R + .20 * s.U); s.arm(f, sd, w, (sx * 1.0, .2, -.55))

# ==================================================================================== TEARS
def drop_mesh():
    if 'P_drop' not in W._P:
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=14, radius=1.0)
        for v in bm.verts:
            if v.co.z > 0: k = v.co.z; v.co.x *= 1 - .62 * k * k; v.co.y *= 1 - .62 * k * k; v.co.z *= 1.55
        me = bpy.data.meshes.new('drop'); bm.to_mesh(me); bm.free(); me.materials.append(tear_mat()); me.shade_smooth(); W._P['P_drop'] = me
    return W._P['P_drop']
def tears(b, jobs, floor=.6, F=60, size=.115, sun=None):
    """jobs = [(side, f0, f_roll)]: a tear swells under the eye at f0, rolls down the cheek for f_roll frames, drops off the chin and splashes. Call after the body keys are in."""
    sc = bpy.context.scene; U = b.U
    for n, (sd, f0, fr) in enumerate(jobs):
        sx = 1 if sd == 'L' else -1; o = W.put(drop_mesh(), (0, 0, -900), (0, 0, 0), .001); o.name = f'tear{n}'; p = None; f = f0
        def at(f, loc, k, st_=1.0): o.location = loc; o.scale = (k, k, k * st_); o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
        sc.frame_set(max(1, int(f0))); bpy.context.view_layer.update()
        def face(t): z = .40 - .335 * t; th = 27 + 9 * math.sin(t * 2.2); return b.c.head.matrix_world @ Vector(b.fp(sx * th, z, .035 - .10 * max(0, t - .86) / .14))
        at(f0 - 1, face(0), .001); at(f0 + 2, face(0), size * U * .8)
        for i in range(1, fr + 1):
            sc.frame_set(max(1, min(F, f0 + 2 + i))); bpy.context.view_layer.update(); t = (i / fr) ** 1.6; p = face(t); at(f0 + 2 + i, p, size * U * (.8 + .25 * t), 1.0 + .15 * t)
        f = f0 + 2 + fr; z0 = p.z; g = 55.0; i = 0                       # falls (giant things fall a little slow)
        while True:
            i += 1; tt = i / 12.0 * 1.25; z = z0 - .5 * g * tt * tt
            if sun and (Vector((p.x, p.y, z)) - Vector(sun)).length < SR + 1.2 or z < floor: break
            at(f + i, Vector((p.x, p.y - .3 * i, z)), size * U, 1.35)
            if i > 24: break
        at(f + i, Vector((p.x, p.y - .3 * i, max(floor, z))), .001); splash((p.x, p.y - .3 * i, max(floor, z + .6)), f + i, n)
def splash(loc, f, seed=0, n=9, v=13.0, s=.34):
    r = random.Random(seed * 7 + 1)
    for k in range(n):
        a = k * math.tau / n + r.uniform(-.3, .3); vx, vz = r.uniform(.35, .8) * v, r.uniform(.7, 1.2) * v; o = W.put(drop_mesh(), (0, 0, -900), (0, 0, 0), .001); o.name = f'spl{seed}_{k}'
        for i in range(0, 9):
            t = i / 12.0; q = (loc[0] + math.cos(a) * vx * t, loc[1] + math.sin(a) * vx * t - .5 * t, loc[2] + vz * t - 22 * t * t); kk = 0.001 if i in (0, 8) else s * r.uniform(.7, 1.3); o.location = q; o.scale = (kk,) * 3; o.keyframe_insert('location', frame=f + i); o.keyframe_insert('scale', frame=f + i)
        o.scale = (.001,) * 3; o.keyframe_insert('scale', frame=f - 1)

# ==================================================================================== NURSERY
PASTEL = ['#ff9db8', '#8fe0c8', '#ffe08a', '#9cc4ff', '#ffb98a', '#c9a8ff']
def block(loc, s=6.0, k=0, rz=0.0, rx=0.0):
    """Giant wooden toy block: pastel, cream frame, a raised star / moon / heart-free ring on each side. No letters."""
    c = PASTEL[k % 6]; e = B.empty(f'blk{len(bpy.data.objects)}', loc, None, (rad(rx), 0, rad(rz))); Fr = M('BlockFrame', '#fff0d6', .55); Mc = M('Block' + c, c, .55); D = M('BlockD' + PASTEL[(k + 2) % 6], PASTEL[(k + 2) % 6], .5)
    B.rbox('bk', (s, s, s), (0, 0, 0), Fr, e, s * .07, seg=4)
    for ax in range(3):
        for q in (-1, 1): z = [0, 0, 0]; z[ax] = q * s * .492; sz = [s * .78] * 3; sz[ax] = s * .04; B.rbox('bp', sz, z, Mc, e, s * .015)
    for q, rz_ in ((0, 0), (1, 90), (2, 180), (3, 270)):
        d = Matrix.Rotation(rad(rz_), 3, 'Z') @ Vector((0, -s * .515, 0))
        if (k + q) % 2 == 0: o = W.put(star_solid(), d, (0, 0, rad(rz_)), s * .30, e); o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = D
        else: o = T.tube('bring', [(math.cos(a) * s * .20, 0, math.sin(a) * s * .20) for a in [i * math.tau / 20 for i in range(21)]], s * .055, D, e); o.location = d; o.rotation_euler = (0, 0, rad(rz_))
    return e
def star_solid():
    if 'P_ssol' not in W._P: me = W.star_mesh().copy(); me.materials.clear(); me.materials.append(M('StarPlain', '#ffd45a', .5)); W._P['P_ssol'] = me
    return W._P['P_ssol']
def crescent(r=1.0, m=None, t=.18):
    """Flat crescent moon mesh in the XZ plane."""
    key = 'P_cres' + m.name
    if key not in W._P:
        n = 28; ph = rad(47.2); c2, r2 = .25 * r, .85 * r; bm = bmesh.new(); q0 = math.atan2(math.sin(ph) * r, math.cos(ph) * r - c2); rows = []
        for i in range(n + 1): u = i / n; a, b = ph + (math.tau - 2 * ph) * u, q0 + (math.tau - 2 * q0) * u; rows.append((bm.verts.new((math.cos(a) * r, -t / 2, math.sin(a) * r)), bm.verts.new((c2 + math.cos(b) * r2 * 1.0001, -t / 2, math.sin(b) * r2 * .999))))
        for p_, q_ in zip(rows, rows[1:]): bm.faces.new((p_[0], q_[0], q_[1], p_[1]))
        o = T.mesh_obj(key, bm, m); o.modifiers.new('s', 'SOLIDIFY').thickness = t; W._P[key] = W.join([o], key)
    return W._P[key]
def quilt_mat():
    if 'Quilt' in B._M: return B._M['Quilt']
    g = W.mk('Quilt'); p = g.p; q = g.xyz(g.g.outputs['Position']); i, j = g.math('FLOOR', g.math('DIVIDE', q['X'], 8.0)), g.math('FLOOR', g.math('DIVIDE', q['Y'], 8.0)); k = g.math('FLOORED_MODULO', g.math('ADD', i, j), 3.0); c = g.ramp(g.math('DIVIDE', g.math('ADD', k, .5), 3.0), [(0, '#8f83e6'), (.34, '#f6e9ff'), (.67, '#79c3f2')], 'CONSTANT'); c = g.mix(g.rng(g.noise(g.g.outputs['Position'], 2.6, 3), .3, .7, 0, .22), c, '#6a5ab8'); g.L.new(c, p.inputs['Base Color']); p.inputs['Roughness'].default_value = .95; T.add_haze(g.N, g.L, p); return g.m
def wall_mat():
    if 'NurWall' in B._M: return B._M['NurWall']
    g = W.mk('NurWall'); p = g.p; q = g.xyz(g.g.outputs['Position']); s_ = g.math('LESS_THAN', g.math('FRACT', g.math('DIVIDE', q['X'], 26.0)), .5); c = g.mix(s_, '#6a4fb4', '#7a5cc6'); c = g.mix(g.rng(q['X'], 10, 95), c, '#35246e'); g.L.new(c, p.inputs['Base Color']); p.inputs['Roughness'].default_value = .85; T.add_haze(g.N, g.L, p); return g.m
WALLY = 176.0
def nursery(F=60, front=True, wall_stars=True):
    """Crib as big as a square in town. Front rail along X at y = 0 (top z RAIL), quilt z 0, back bars y 90, wall y WALLY. Dark corner on the right (+X), window on the left."""
    Cr = W.two('CribWood', '#fff0d2', '#f3dcb4', .25, .45); Gd = M('CribGold', '#ffc84a', .3, .5); o_ = []
    # quilt with puffy squares, pressed down where the baby sits
    bm = bmesh.new(); nx, ny = 97, 118; rows = []
    for j in range(ny):
        y = 1.6 + j * .74; row = []
        for i in range(nx): x = -36 + i * .75; h = 1.15 * (abs(math.sin(math.pi * x / 8)) * abs(math.sin(math.pi * y / 8))) ** .42 - .9; d = math.hypot(x, (y - 60) * .8); row.append(bm.verts.new((x, y, h - .5 * W.sm(20, 6, d) + 1.2 * W.sm(24, 34, abs(x)))))
        rows.append(row)
    for j in range(ny - 1):
        for i in range(nx - 1): bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
    T.mesh_obj('quilt', bm, quilt_mat(), smooth=True)
    if front:
        B.rbox('railF', (90, 6.6, 3.0), (0, 0, RAIL - 1.5), Cr, None, .8, seg=6); T.box('railF2', (90, 2.4, 5.0), (0, .4, RAIL - 5.0), Cr)
    pt = [(0, 1.15), (3, 1.15), (4, 1.7), (5.5, 1.7), (6.5, 1.0), (10, 1.35), (26, 1.75), (42, 1.35), (45, 1.0), (46, 1.7), (47.5, 1.7), (48.5, 1.15), (52, 1.15)]
    bm = bmesh.new(); rg = [[bm.verts.new((r_ * math.cos(a), r_ * math.sin(a), z)) for a in [q * math.tau / 20 for q in range(20)]] for z, r_ in pt]
    for a in range(len(rg) - 1):
        for q in range(20): bm.faces.new((rg[a][q], rg[a][(q + 1) % 20], rg[a + 1][(q + 1) % 20], rg[a + 1][q]))
    bar = bpy.data.meshes.new('bar'); bm.to_mesh(bar); bm.free(); bar.materials.append(Cr); bar.shade_smooth()
    for k in range(9): W.put(bar, (-36 + k * 9, 90, -2))
    for sx in (-1, 1): [W.put(bar, (sx * 38, y, -2)) for y in range(8, 90, 9)]; B.rbox('railS', (4.4, 96, 4), (sx * 38, 44, 51), Cr, None, 1.4, seg=5); T.cyl('post', 2.6, 2.6, 62, (sx * 38, 90, 26), Cr, seg=28); T.sphere('pball', 4.2, (sx * 38, 90, 60), Gd, seg=28, ring=18)
    B.rbox('railB', (76, 4.4, 5), (0, 90, 51), Cr, None, 1.6, seg=6)
    # room: wall, skirting, floor, rug
    T.box('wall', (460, 2, 520), (0, WALLY + 1, 180), wall_mat()); T.box('wains', (420, 3, 44), (0, WALLY - 1, -48), M('NurWains', '#efe0ff', .6)); T.box('wainsT', (420, 5, 4), (0, WALLY - 2, -25), M('NurWains', '#efe0ff', .6)); T.box('floor', (420, 420, 2), (0, 0, -71), BT.tex_mat('NurFloor', '#b9794a', '#a96c42', '#7a4a2e', scale=.05, bw=2.4, rh=.4, msize=.01, offset=.5, rough=.4))
    r = random.Random(4); Ms = W.tint_glow('StarWall', .85, '#ffffff', .1); wm = W.star_mesh().copy(); wm.materials.clear(); wm.materials.append(Ms); W._P['P_wst'] = wm; W.H['wstars'] = []
    Mc = M('StarMoonW', '#ffe9b0', .6, emit=.35)
    for j in range(19):
        for i in range(17):
            x, z = -128 + i * 16 + (8 if j % 2 else 0), -8 + j * 15
            if (i + j) % 3: q = W.put(wm, (x, WALLY - .6, z), (0, rad(r.uniform(-14, 14)), 0), r.choice((2.0, 2.6, 3.2))); q.color = (*B.lin(r.choice(('#ffd45a', '#ffe9b0', '#ffb3dd', '#a8e6ff'))), 1); q.scale.y = .4; q.color = tuple(v * (1 - .72 * W.sm(14, 46, x)) for v in q.color[:3]) + (1,); W.H['wstars'].append(q)
            else: W.put(crescent(1.0, Mc), (x, WALLY - .6, z), (0, rad(-25), 0), 3.6)
    # window on the left with night + northern lights
    g = W.mk('NurSky'); q = g.xyz(g.tc.outputs['Generated']); em = g.N.new('ShaderNodeEmission'); ray = g.rng(g.noise(g.tc.outputs['Generated'], 5.0, 3, .5), .35, .7); c = g.mix(g.math('MULTIPLY', ray, g.rng(q['Z'], .25, .5)), g.mix(q['Z'], '#2a3fae', '#0e1450'), '#38e6b4'); g.L.new(c, em.inputs['Color']); em.inputs['Strength'].default_value = 1.0 * T.gain(); g.L.new(em.outputs[0], g.N['Material Output'].inputs['Surface'])
    wx, wz = -46, 62; T.box('win', (44, .6, 62), (wx, WALLY - .4, wz), g.m); Wf = M('NurWinF', '#fff6e8', .5)
    for sz, lc in (((50, 4, 5), (wx, WALLY - 2, wz + 32)), ((54, 7, 5), (wx, WALLY - 3, wz - 32)), ((5, 4, 66), (wx - 23, WALLY - 2, wz)), ((5, 4, 66), (wx + 23, WALLY - 2, wz)), ((2.4, 3, 62), (wx, WALLY - 1.5, wz)), ((44, 3, 2.4), (wx, WALLY - 1.5, wz + 4))): B.rbox('wf', sz, lc, Wf, None, 1.0)
    for sx in (-1, 1):                                                  # curtains in soft folds
        bm = bmesh.new(); rows = [[bm.verts.new((wx + sx * (33 - 12 * W.sm(.0, .55, v) * W.sm(1.0, .5, v) * 0 - 5 + u * 14), WALLY - 5 - 2.2 * math.sin(u * 22), wz + 38 - v * 84)) for u in [i / 40 for i in range(41)]] for v in [j / 12 for j in range(13)]]
        for a in range(12):
            for b in range(40): bm.faces.new((rows[a][b], rows[a][b + 1], rows[a + 1][b + 1], rows[a + 1][b]))
        T.mesh_obj('curt', bm, W.two('NurCurt', '#ff8fb8', '#e86fa4', .1, .9), smooth=True)
    # the dark corner: a tall wardrobe, door ajar, two round button eyes of a plush owl shine in the gap (what the baby is scared of)
    Wd = M('WardWood', '#4a2f86', .7); Wk_ = M('WardDark', '#0c0620', 1.0); B.rbox('wa', (44, 22, 190), (72, WALLY - 12, 22), Wd, None, 2.5); T.box('wagap', (17, 1, 150), (62, WALLY - 23.3, 24), Wk_); B.rbox('watop', (50, 27, 6), (72, WALLY - 13, 118), Wd, None, 2)
    d = B.empty('wadoor', (53, WALLY - 24, 24), None, (0, 0, rad(-62))); B.rbox('wad', (17, 1.8, 150), (8.5, 0, 0), Wd, d, .6); T.sphere('wadk', 1.6, (15, -1.6, 0), Gd).parent = d; B.rbox('wad2', (19, 1.8, 150), (82, WALLY - 24, 24), Wd, None, .6)
    for sx in (-1, 1): T.sphere('owl', 1.7, (63.5 + sx * 2.7, WALLY - 24.6, 62), B.glow('GiantOwl', '#ffe27a', .8), seg=20, ring=12); T.sphere('owlp', .8, (63.5 + sx * 2.7, WALLY - 26.1, 62), M('GiantInk2', '#3a2030', .3), seg=14, ring=10)
    # shelf + toys on the right, in the lilac dark
    B.rbox('shelf', (30, 14, 3), (34, WALLY - 8, 30), Cr, None, .8); xs = 22
    for k in range(5): w = r.uniform(3.2, 5.5); h = r.uniform(15, 23); B.rbox('book', (w, 10, h), (xs + w / 2, WALLY - 8, 31.5 + h / 2), M('Book' + PASTEL[k % 6], PASTEL[k % 6], .6), None, .5); B.rbox('bookb', (w * 1.02, 10.1, 1.6), (xs + w / 2, WALLY - 8, 31.5 + h * .78), M('CribGold', '#ffc84a', .3, .5), None, .3); xs += w + .3
    # teddy, a mountain of its own behind the crib
    Td, Tl = W.two('Teddy', '#c9834a', '#a9652f', .22, .95), M('TeddyL', '#f2c890', .9); te = B.empty('teddy', (-32, 122, 0))
    for n, r_, l, sc, m_ in (('b', 20, (0, 0, -6), (1, .9, 1.1), Td), ('h', 15, (0, -3, 25), (1.08, .95, .95), Td), ('e1', 5.4, (-11, 0, 37), (1, .6, 1), Td), ('e2', 5.4, (11, 0, 37), (1, .6, 1), Td), ('i1', 3.3, (-11, -2.6, 37), (1, .5, 1), Tl), ('i2', 3.3, (11, -2.6, 37), (1, .5, 1), Tl), ('s', 6.6, (0, -15, 21.5), (1.15, .75, .9), Tl), ('n', 2.0, (0, -20.2, 23.5), (1.3, .8, .9), M('GiantInk2', '#3a2030', .3)), ('y1', 1.7, (-5.6, -16.2, 28), (1, .6, 1.1), M('GiantInk2', '#3a2030', .3)), ('y2', 1.7, (5.6, -16.2, 28), (1, .6, 1.1), M('GiantInk2', '#3a2030', .3)), ('a1', 8, (-19, -8, 2), (.8, .8, 1.6), Td), ('a2', 8, (19, -8, 2), (.8, .8, 1.6), Td), ('t', 14, (0, -7, -5), (.95, .8, 1.0), Tl)): q = T.sphere('td' + n, r_, l, m_, sc, 32, 20); q.parent = te
    # mobile over the crib
    mb = B.empty('mobile', (2, 58, 69)); St = M('MobStr', '#fff6e8', .6); T.tube('mring', [(math.cos(a) * 17, math.sin(a) * 17, 8) for a in [k * math.tau / 28 for k in range(29)]], .55, Cr, mb); T.tube('mcr', [(-17, 0, 8), (17, 0, 8)], .5, Cr, mb); T.tube('mcr2', [(0, -17, 8), (0, 17, 8)], .5, Cr, mb); T.tube('mst', [(0, 0, 8), (0, 0, 120)], .22, St, mb); Wc = W.puff(0, M('CloudToy', '#ffffff', .9))
    for k in range(8):
        a = k * math.tau / 8; x, y = math.cos(a) * 17, math.sin(a) * 17; L_ = (7, 11, 8, 12)[k % 4]; T.tube('ms', [(x, y, 8), (x, y, 8 - L_)], .10, St, mb); z = 8 - L_ - 2.4
        if k % 2: q = W.put(Wc, (x, y, z), (0, 0, k), 1, mb); q.scale = (3.6, 2.6, 2.3)
        else: q = W.star((x, y, z), 2.7, W.STAR_C[k // 2 % 6], (0, 0, 0), mb)
    for f in (1, F + 3): mb.rotation_euler = (0, 0, rad(10 + f * .9)); mb.keyframe_insert('rotation_euler', frame=f)
    return mb

# ==================================================================================== MY TOOLS (from shot 11)
def shades(c, up=True):
    """Big mirror-gold sunglasses: up = pushed up on the hair, else on the nose. Returns the root (child of the head)."""
    U = c.U; e = B.empty(c.name + 'shd', (0, 0, (1.14 if up else .80) * U), c.head, (rad(-24 if up else 0), 0, 0)); Go = M('GiantMirror', '#ffc23a', .08, .85); K = M('GiantShadeF', '#2a1c4a', .3); y = -(.72 if up else .69) * U
    for s in (-1, 1): B.rbox(f'{c.name}sl{s}', (.58 * U, .09 * U, .42 * U), (s * .33 * U, y, 0), K, e, .12 * U); B.rbox(f'{c.name}sm{s}', (.48 * U, .06 * U, .32 * U), (s * .33 * U, y - .04 * U, 0), Go, e, .10 * U); B.rbox(f'{c.name}sa{s}', (.07 * U, .80 * U, .09 * U), (s * .66 * U, y + .38 * U, .06 * U), K, e, .02 * U)
    B.rbox(f'{c.name}sb', (.2 * U, .07 * U, .08 * U), (0, y, .06 * U), K, e, .03 * U); return e
def rope(c):
    """Coiled rope over the right shoulder, across the chest."""
    U = c.U; m = W.two('Rope', '#e8c07a', '#b98a48', 14, .9)
    loop = [(-.62, -.60, 2.02), (-.10, -.62, 1.45), (.45, -.62, .85), (.96, -.58, .34), (1.10, -.30, .20), (1.10, .30, .20), (.96, .58, .34), (.45, .62, .85), (-.10, .62, 1.45), (-.62, .60, 2.02), (-.74, .30, 2.12), (-.74, -.30, 2.12), (-.62, -.60, 2.02)]
    for k in range(4): d = (k - 1.5) * .115; T.tube(f'{c.name}rp{k}', [((x + d * .75) * U, y * (1 + .03 * (k % 2)) * U, (z + d * .65) * U) for x, y, z in loop], .064 * U, m, c.pelvis)
def sled(name='sled', s=1.0):
    """Small red wooden sled, front to -Y, runners on z 0. Returns the root."""
    e = B.empty(name); R_ = M('HoodSled', '#ff3b3b', .4); Wd = W.two('HoodSledW', '#e2a258', '#c4823c', 2.5, .6)
    for sx in (-1, 1): T.tube(f'{name}r{sx}', [(sx * .27, .62, .03), (sx * .27, 0, .03), (sx * .27, -.50, .03), (sx * .27, -.72, .12), (sx * .27, -.80, .30), (sx * .27, -.68, .38)], .032, R_, e); [T.box(f'{name}p{sx}{k}', (.05, .05, .20), (sx * .27, y, .13), R_).__setattr__('parent', e) for k, y in enumerate((-.42, .1, .5))]
    for k in range(4): B.rbox(f'{name}s{k}', (.155, 1.22, .035), ((k - 1.5) * .168, -.02, .245), Wd if k in (1, 2) else R_, e, .012)
    for y in (-.42, .5): B.rbox(f'{name}c{y}', (.66, .08, .04), (0, y, .215), R_, e, .01)
    T.tube(name + 'b', [(-.27, -.68, .38), (.27, -.68, .38)], .03, R_, e); e.scale = (s,) * 3; return e
def pacifier(loc, s=1.0, rz=0.0):
    """Giant dummy lying on its shield: mint shield, cream teat, pink ring standing up."""
    e = B.empty('dummy', loc, None, (0, 0, rad(rz))); a = B.rbox('dsh', (2.9, 1.9, .42), (0, 0, .22), M('BlockMint', '#7fe0c4', .4), e, .20, seg=5); [T.cyl('dh', .22, .22, .05, (sx * .95, 0, .44), M('BlockMintD', '#3fae94', .5), seg=20).__setattr__('parent', e) for sx in (-1, 1)]
    q = T.cyl('dk', .52, .42, .42, (0, 0, .60), M('BlockCream', '#fff3dc', .4), seg=28); q.parent = e; T.tube('dr', [(math.cos(k * math.tau / 24) * .80, 0, 1.42 + math.sin(k * math.tau / 24) * .80) for k in range(27)], .15, M('BlockPink', '#ff8fb8', .35), e); e.scale = (s,) * 3; return e
def cookie(loc, s=1.0, rz=0.0):
    """Star biscuit with a bite and crumbs, baby size."""
    m = W.two('BlockCookie', '#e0a052', '#c07c36', 3.0, .9); q = W.put(star_solid(), loc, (rad(90), 0, rad(rz)), s); q.scale.y = s * .55; q.material_slots[0].link = 'OBJECT'; q.material_slots[0].material = m; r = random.Random(3)
    for k in range(9): a = r.uniform(0, 6.3); d = s * r.uniform(1.0, 1.7); T.sphere('crumb', s * r.uniform(.03, .08), (loc[0] + math.cos(a) * d, loc[1] + math.sin(a) * d * .7, loc[2] - s * .1 + .02), m, (1, .8, .7), 8, 6)
    return q
class FingerHand:
    """The baby's left hand with one stretched pointing finger. Local frame: finger TIP at 0, finger points to -X, thumb up +Z, back of the hand to -Y."""
    def __init__(s, hs):
        s.hs = hs; e = s.root = B.empty('bpoint', (0, 0, 0)); Sk = _skin(); Na = M('GiantNailB', '#d3beff', .4); t = .30 * hs; x = 0; s.curl = []
        bz = 0.0
        for k, (l, w) in enumerate(((.25, .82), (.29, .92), (.33, 1.0))):                   # tip -> knuckle, a soft arch
            B.rbox(f'bpf{k}', ((l + .30 * w) * hs, t * w, t * w), ((x + l / 2 + (.13 * .82 if k == 0 else 0)) * hs, 0, bz * hs), Sk, e, t * w * .46, rot=(0, rad((-5, 0, 5)[k]), 0), seg=7); x += l; bz += (.018, .0, -.02)[k]
        B.rbox('bpn', (.20 * hs, t * .16, t * .38), (.17 * hs, -t * .385, .012 * hs), Na, e, t * .07, rot=(0, rad(-5), 0), seg=5)
        px = (x + .36) * hs; B.rbox('bpp', (.98 * hs, .50 * hs, 1.06 * hs), (px, .02 * hs, -.30 * hs), Sk, e, .23 * hs, seg=6)
        for j in range(3):                                                                    # the others curled away
            z = (-.29 - .27 * j) * hs; q = B.empty(f'bpc{j}', (px - .42 * hs, 0, z), e); s.curl.append(q)
            for (cx, cy, l, r_) in ((-.10, .02, .34, 0), (-.14, .22, .30, 78), (.06, .36, .26, 160)): B.rbox('bpcs', (l * hs, t * .98, t * .98), (cx * hs, cy * hs, 0), Sk, q, t * .44, rot=(0, 0, rad(-r_)), seg=6)
        for k, (cx, cz, l, r_) in enumerate(((-.06, .06, .44, 34), (-.33, .20, .36, 8))): B.rbox(f'bpt{k}', (l * hs, t * 1.02, t * 1.02), (px + cx * hs, .06 * hs, cz * hs), Sk, e, t * .45, rot=(0, rad(r_), 0), seg=6)
        s.wrist = Vector((px + .52 * hs, .02 * hs, -.22 * hs))
    def at(s, f, tip, rz=0.0, ry=0.0, rx=0.0):
        """rz turns the pointing direction (0 = to -X), ry > 0 dips the wrist."""
        s.root.location = tip; s.root.rotation_euler = (rad(rx), rad(ry), rad(rz)); s.root.keyframe_insert('location', frame=f); s.root.keyframe_insert('rotation_euler', frame=f); m = Matrix.Translation(Vector(tip)) @ s.root.rotation_euler.to_matrix().to_4x4(); return m @ s.wrist
def light_stars(pts, f0, F, c='#ffc94a', k=.62, face=None, name='LSt'):
    """Star-shaped patches of lamp light that bloom on the walls from f0. pts = [(loc, size)]."""
    if 'StarPatch' not in B._M:
        g = W.mk('StarPatch'); em = g.N.new('ShaderNodeEmission'); tr = g.N.new('ShaderNodeBsdfTransparent'); ad = g.N.new('ShaderNodeMixShader'); ad.inputs[0].default_value = k; em.inputs['Color'].default_value = (*B.lin(c), 1); em.inputs['Strength'].default_value = 1.15 * T.gain(); g.L.new(tr.outputs[0], ad.inputs[1]); g.L.new(em.outputs[0], ad.inputs[2]); g.L.new(ad.outputs[0], g.N['Material Output'].inputs['Surface'])
        bm = bmesh.new(); bm.faces.new([bm.verts.new((math.sin(i * math.pi / 5) * (1 if i % 2 == 0 else .52), 0, math.cos(i * math.pi / 5) * (1 if i % 2 == 0 else .52))) for i in range(10)]); me = bpy.data.meshes.new('patch'); bm.to_mesh(me); bm.free(); me.materials.append(g.m); W._P['P_patch'] = me
    r = random.Random(6)
    for n, (lc, sz) in enumerate(pts):
        o = W.put(W._P['P_patch'], lc, (0, 0, 0), .001); T.camera_only(o); a = r.uniform(-20, 20); f1 = f0 + r.uniform(0, 5)
        for f, v in ((1, .001), (f1, .001), (f1 + 4, 1.12), (f1 + 7, 1.0), (F + 4, 1.06)): o.scale = (max(.001, sz * v),) * 3; o.rotation_euler = (0, rad(a + (f - f1) * 1.1), 0); o.keyframe_insert('scale', frame=f); o.keyframe_insert('rotation_euler', frame=f)

# ==================================================================================== SHOT 14
def flying_scarf(c, F, col='#ff3f55', n=7, seg=.46, up=62):
    """Scarf tail that flies up and back in the wind (chain of cloth links). Child of the pelvis."""
    U = c.U; m = W.two('Scarf' + col, col, col, 9, .9); wm = M('ScarfW', '#fff3dc', .9); p = B.empty(c.name + 'fly', (.55 * U, .45 * U, 2.08 * U), c.pelvis, (rad(up), 0, rad(-62)))
    for k in range(n):
        q = B.empty(f'{c.name}fl{k}', (0, seg * U if k else 0, 0), p); B.rbox(f'{c.name}flb{k}', (.72 * U, (seg + .10) * U, .15 * U), (0, seg * U / 2, 0), wm if k in (n - 2,) else m, q, .05 * U)
        for f in range(1, F + 5, 2): q.rotation_euler = (rad((-6 if k else 0) + 17 * math.sin(f * 1.15 - k * .95)), 0, rad(9 * math.sin(f * .8 - k * .7))); q.keyframe_insert('rotation_euler', frame=f)
        p = q
def cheer_crowd(spots, f0, F, seed=1):
    """Many cheap jumping townspeople (warm coats, arms up). spots = [(x, y, z, rot_z)]; they start to jump at about f0."""
    r = random.Random(seed); cols, calm = [], []
    for kind, out in (('ch', cols), ('id', calm)):
        for i in range(9):
            c = W.folk(i, f'{kind}T{i}', warm=True)
            if kind == 'ch': c.P('cheer', la=((14, 160), (30, 140), (160, 10), (14, 150), (150, 24), (20, 166), (165, 6), (24, 146), (12, 158))[i], ra=((14, 152), (6, 8), (165, 8), (24, 160), (20, 160), (10, 150), (150, 20), (12, 162), (40, 130))[i], le=14, re=18, head=(-24, (0, 12, -10)[i % 3], 0)); c.set_face(*c.EXPR[('happy', 'open', 'grin')[i % 3]], key=False)
            else: c.P('idle', head=(-22, (0, 14, -12)[i % 3], 0), la=(8 + i * 3, 8), ra=(4, 10 + i)); c.set_face(*c.EXPR['open'], key=False)
            col = bpy.data.collections.new(f'{kind}C{i}')
            for o in [c.root] + list(c.root.children_recursive):
                for u in list(o.users_collection): u.objects.unlink(o)
                col.objects.link(o)
            out.append(col)
    for k, (x, y, z, rz) in enumerate(spots):
        n = r.randrange(9); a = f0 + r.uniform(-2, 5); h = r.uniform(.18, .42)
        def inst(col, nm): e = bpy.data.objects.new(f'{nm}{k}', None); e.instance_type = 'COLLECTION'; e.instance_collection = col; e.rotation_euler = (0, 0, rad(rz)); e.location = (x, y, z); T.link(e); return e
        e, q = inst(cols[n], 'ch'), inst(calm[n], 'id')
        for o, s0, s1 in ((e, .001, 1), (q, 1, .001)):
            for f, v in ((1, s0), (a - .4, s0), (a, s1)): o.scale = (v,) * 3; o.keyframe_insert('scale', frame=f)
        e.keyframe_insert('location', frame=1); e.keyframe_insert('location', frame=a); f = a
        while f < F + 4: f += 2.2; e.location = (x, y, z + h); e.keyframe_insert('location', frame=f); f += 2.4; e.location = (x, y, z); e.keyframe_insert('location', frame=f)
def confetti(box, f0, F, n=150, seed=2, s=.16):
    """Paper bits that flutter down through box = (x0, x1, y0, y1, z0, z1) from f0."""
    r = random.Random(seed); ms = [M('StarConf' + c, c, .5, emit=.25) for c in ('#ff4f8d', '#ffd23f', '#3fd0ff', '#6fe07a', '#b87bff', '#ff8a3d')]; me = []
    for m in ms: o = T.box('cf', (s, s * .55, s * .06), (0, 0, 0), m); me.append(W.join([o], 'conf' + m.name))
    for k in range(n):
        q = W.put(me[k % 6], (0, 0, -90)); x, y, z = r.uniform(*box[:2]), r.uniform(*box[2:4]), r.uniform(*box[4:]); a = f0 + r.uniform(0, 7); ph = r.uniform(0, 6)
        for f in (1, a - .5): q.scale = (.001,) * 3; q.keyframe_insert('scale', frame=f)
        q.scale = (1, 1, 1); q.keyframe_insert('scale', frame=a + 1)
        for f in range(int(a), F + 5, 2): t = (f - a) / 12; q.location = (x + .5 * math.sin(ph + t * 4), y, z - 3.4 * t); q.rotation_euler = (ph + t * 5, t * 4, ph + t * 3); q.keyframe_insert('location', frame=f); q.keyframe_insert('rotation_euler', frame=f)
def ice_falls(pts, F, seed=5):
    """Ice and snow lumps that let go and drop: pts = [(x, y, z, size, frame, 'ice' | 'snow')]."""
    r = random.Random(seed)
    for k, (x, y, z, s, f0, kind) in enumerate(pts):
        o = W.put(W.puff(k, M('IceSnowLump', '#f4fbff', .8)), (x, y, z)) if kind == 'snow' else T.cyl(f'icf{k}', s * .34, .01, s * 2.4, (x, y, z), W.ice_mat(), seg=7, rot=(math.pi, 0, r.uniform(0, 3)))
        if kind == 'snow': o.scale = (s * 1.3, s * 1.6, s * .55)
        a = 1 if x < 0 else -1; o.keyframe_insert('location', frame=1); rx = o.rotation_euler.copy(); o.keyframe_insert('rotation_euler', frame=1); o.keyframe_insert('location', frame=f0); o.keyframe_insert('rotation_euler', frame=f0); i = 0
        while True:
            i += 1; t = i * 1.5 / 12; zz = z - 13 * t * t; o.location = (x + a * 1.6 * t, y - .5 * t, max(-3, zz)); o.rotation_euler = (rx.x + .5 * t, rx.y + .8 * t, rx.z); o.keyframe_insert('location', frame=f0 + i * 1.5); o.keyframe_insert('rotation_euler', frame=f0 + i * 1.5)
            if zz < -2: break
def link_line(o, a, b, f):
    """Key a unit cylinder (along +Z, length 1) between two points."""
    a, b = Vector(a), Vector(b); d = b - a; o.location = (a + b) / 2; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler('XYZ', o.rotation_euler); o.scale = (1, 1, d.length); [o.keyframe_insert(n, frame=f) for n in ('location', 'rotation_euler', 'scale')]
