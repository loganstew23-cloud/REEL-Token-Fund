"""dave-xbox world: low-poly living room, cast and rig (shared by every shot; do not edit in a shot branch).
Metres, Z up. ROOM: x -2.7..2.7, y -2.3 (TV wall) .. 2.0 (couch wall), z 0..2.7. Dave's couch faces -Y, the TV faces +Y.
Characters face -Y at rot_z 0 (90 = faces +X, 180 = +Y, -90 = -X); their left = +X. Angles in degrees.
Keys in 12 fps units. LOOK: crisp faceted low-poly, pixel textures, teal + burnt orange, coloured light."""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'blender'))
import bpy, bmesh
from mathutils import Vector, Euler, Matrix
import toolkit as T, lowpoly as LP
rad = math.radians; V = Vector
mat, glow, box, cyl, ball, loft, empty, poly = LP.mat, LP.glow_mat, LP.box, LP.cyl, LP.ball, LP.loft, LP.empty, LP.poly

# ------------------------------------------------------------------ RENDER
def setup(spp=16, pct=100, ambient=(0.05, 0.04, 0.09)):
    LP.LORES = (1080, 1920); s = LP.reset(spp, pct); s.cycles.filter_width = 1.2
    s.cycles.max_bounces = 4; s.cycles.diffuse_bounces = 3; s.cycles.glossy_bounces = 2
    s.view_settings.look = 'Medium Contrast' if 'Medium Contrast' in [i.identifier for i in s.view_settings.bl_rna.properties['look'].enum_items] else 'None'
    LP.FOG[3] = 0.0; LP.FLOOR[0] = 0.07
    LP.sky([(0, '#ff5a2e'), (0.12, '#c02a3c'), (0.35, '#54194a'), (0.8, '#12081e')], ambient=ambient, stars=False)
    return s

def sky(kind):
    """evening | night"""
    if kind == 'night': LP.sky([(0, '#27406e'), (0.2, '#152350'), (0.8, '#070b22')], ambient=(0.02, 0.03, 0.07))
    else: LP.sky([(0, '#ff5a2e'), (0.12, '#c02a3c'), (0.35, '#54194a'), (0.8, '#12081e')], ambient=(0.05, 0.04, 0.09), stars=False)

def spot(name, loc, look, energy, rgb, ang=50, blend=0.4, r=0.1):
    d = bpy.data.lights.new(name, 'SPOT'); d.energy = energy; d.color = rgb; d.spot_size = rad(ang); d.spot_blend = blend; d.shadow_soft_size = r
    o = bpy.data.objects.new(name, d); T.link(o); o.location = loc; T.aim(o, V(look)); return o

def lights(kind='evening', tv='#59ff8a', tv_e=45):
    """evening: low sun through the window + orange floor lamp. night: moon-blue + only the TV. Returns {name: light}."""
    L = {}
    if kind == 'evening':
        L['sun'] = spot('SunIn', (-5.2, 7.2, 4.6), (0.4, -0.6, 0.2), 9000, (1.0, 0.25, 0.10), 40, 0.1, 0.12)
        L['lamp'] = LP.point('LampL', (2.2, 1.45, 1.75), 42, (1.0, 0.55, 0.2), 0.14)
        L['fill'] = LP.area('Fill', (0.5, -2.0, 2.4), (0, 1, 0.8), 20, (0.45, 0.9, 0.75), 2.2)
    else:
        L['moon'] = spot('MoonIn', (-4.6, 7.2, 5.0), (0.0, -0.4, 0.2), 1800, (0.4, 0.55, 1.0), 40, 0.1, 0.12)
        L['fill'] = LP.area('Fill', (0.5, -2.0, 2.5), (0, 1, 0.8), 14, (0.35, 0.45, 1.0), 2.2)
        L['rim'] = LP.area('Rim', (2.3, 1.6, 2.4), (0, 0.6, 0.8), 30, (0.75, 0.3, 1.0), 0.8)
    if tv_e: L['tv'] = LP.area('TVL', (0, -1.78, 1.12), (0, 1.0, 1.0), tv_e, LP.lin(tv), 1.2)
    return L

# ------------------------------------------------------------------ RIG
def _basis(a, b):
    a = a.normalized(); b = (b - a * b.dot(a)).normalized(); return Matrix((a, b, a.cross(b))).transposed()

def ik(la, lb, d, pole, fwd):
    """Two-bone solve: (3x3 rotation of the upper joint, bend in rad). d = target in the parent frame of the upper joint."""
    L = min(max(d.length, abs(la - lb) + 1e-3), (la + lb) * 0.999); d = d.normalized()
    bend = math.pi - math.acos(max(-1, min(1, (la * la + lb * lb - L * L) / (2 * la * lb))))
    h = V((0, -fwd * lb * math.sin(bend), -la - lb * math.cos(bend))); e = V((0, 0, -la))
    if abs(d.dot(pole.normalized())) > 0.98: pole = pole + V((0.3, 0.2, 0.1))
    return _basis(d, pole) @ _basis(h, e - h.normalized() * e.dot(h.normalized())).transposed(), bend

class Guy(LP.LPChar):
    """Big-headed low-poly person with heavy-lidded eyes, brows and swap mouths.
    g.pose(lean, side, twist, nod, turn, tilt, arms, legs) lean>0 forward, nod>0 chin down, turn>0 head to ITS left.
    arms['L']=(fwd,out,elbow,twist), legs['L']=(fwd,out,knee). g.reach('R', world_pt, pole) / g.step('L', world_pt) = IK after pose/place.
    g.expr(mouth, lid=, brow=, look=(x,z)): mouths teeth (too wide, creepy) line smile frown open yell grit o; lid 0 wide .. 1 shut; brow -1 angry .. 1 worried.
    g.stretch(.5) = rubber neck. g.walk(f0, f1, p0, p1, steps) = planted walk. g.key(f) keys everything."""
    def __init__(self, name, skin='#e8b08a', head=None, brow_c='#3b2417', eye_r=0.27, eye_u=19, eye_v=6, mouth_v=-28, nose=0.13, iris='#2a1a12', eye_w='#fbf7ea', rim=None, **kw):
        self.o = dict(skin=skin, brow=brow_c, eye_r=eye_r, nose=nose, iris=iris, eye_w=eye_w, rim=rim)
        kw.setdefault('mats', {})['skin'] = skin
        super().__init__(name, head_shape=head or HEADS['egg'], eye_u=eye_u, eye_v=eye_v, mouth_v=mouth_v, **kw)
        ts = kw.get('torso_shape'); z = self.torso * 0.80; lr = kw.get('limb_r', .06)     # shoulders sit on the real torso surface
        a, b = next((a, b) for a, b in zip(ts, ts[1:]) if a[0] <= z <= b[0]); rx = a[1] + (b[1] - a[1]) * (z - a[0]) / (b[0] - a[0])
        for sd, sx in (('L', 1), ('R', -1)):
            self.arm[sd][0].location = (sx * (rx + lr * .35), 0, z); ball(f'{name}_shb{sd}', lr * 1.32, (0, 0, 0), self.m['sleeve'], self.arm[sd][0], seg=8, ring=6)
            ball(f'{name}_elb{sd}', lr * 1.0, (0, 0, 0), self.m['fore'], self.arm[sd][1], seg=6, ring=4)

    def _strip(self, nm, outline, m, out=0.008):
        c = [sum(p[i] for p in outline) / len(outline) for i in (0, 1)]; dense = []
        for (a, b), (c2, d2) in zip(outline, outline[1:] + outline[:1]):
            for k in range(3): dense.append((a + (c2 - a) * k / 3, b + (d2 - b) * k / 3))
        n = len(dense); pts = [self.surf(*c, out)[0]] + [self.surf(c[0] + (u - c[0]) / 2, c[1] + (v - c[1]) / 2, out)[0] for u, v in dense] + [self.surf(u, v, out)[0] for u, v in dense]
        faces = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + i, 1 + n + i, 1 + n + (i + 1) % n, 1 + (i + 1) % n) for i in range(n)]
        o = poly(f'{self.name}_{nm}', pts, faces, m, self.head); LP.STEP.add(o.name); return o

    def _face(self):
        r = self.head_r; O = self.o; lidc = mat(self.name + '_lid', tuple(c * 0.86 for c in _hex(O['skin'])))
        white = mat('EyeW' + O['eye_w'], O['eye_w'], floor=0.30, rough=0.35, spec=0.5); rimm = mat(self.name + '_rim', O['rim']) if O['rim'] else lidc; er = O['eye_r'] * r
        self.eye = {}; self.lid = {}; self.brow = {}; self.brow0 = {}; self.teeth = None
        for s, sx in (('L', 1), ('R', -1)):
            p, n = self.surf(sx * self.eye_u, self.eye_v, 0)
            base = empty(f'{self.name}_eb{s}', p + V((0, er * 0.35, 0)), self.head, (0, 0, rad(sx * self.eye_u * 0.45)))
            ball(f'{self.name}_ew{s}', er, (0, 0, 0), white, base, (1, 0.92, 1.08), seg=12, ring=8)
            e = empty(f'{self.name}_eg{s}', (0, 0, 0), base); self.eye[s] = e
            ball(f'{self.name}_ir{s}', er * O.get('pup', .32), (0, -er * 0.86, 0), mat(self.name + '_iris', O['iris'], rough=0.3, spec=0.6), e, (1, 0.42, 1.05), seg=8, ring=6)
            ball(f'{self.name}_gl{s}', er * 0.13, (er * 0.2, -er * 1.0, er * 0.2), glow('Glint', '#ffffff', 1.6), e, seg=6, ring=4)
            for nm, up in (('lu', 1), ('ll', -1)):
                bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=er * 1.1)
                bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z * up < -1e-4], context='VERTS')
                bmesh.ops.scale(bm, vec=V((1.0, 0.95, 1.08)), verts=bm.verts)
                self.lid[nm + s] = LP._obj(f'{self.name}_{nm}{s}', bm, lidc if up > 0 else rimm, base)
            q, _ = self.surf(sx * self.eye_u, self.eye_v + 34, 0.0)
            b = box(f'{self.name}_br{s}', (r * 0.46, r * 0.13, r * 0.13), q + V((0, -r * 0.09, 0)), mat(self.name + '_brow', O['brow']), self.head)
            self.brow[s] = b; self.brow0[s] = b.location.copy()
        p, n = self.surf(0, self.eye_v - 15, 0)
        if O['nose']: loft(self.name + '_nose', [(-r * .16, r * O['nose'] * 1.1, r * O['nose'] * 1.1, 0, -r * .05), (0, r * O['nose'], r * O['nose'] * 1.2, 0, -r * .06), (r * .26, r * .05, r * .04)],
                           mat(self.name + '_noseM', tuple(min(1, a * b) for a, b in zip(_hex(O['skin']), (1.0, 0.86, 0.84)))), self.head, p, seg=5)
        mv = self.mouth_v; dark = mat('MouthD', '#3a0c12', floor=0.1); ink = mat('Ink', '#2a1210', floor=0.05); tooth = mat('Tooth', '#f7f2df', floor=0.3)
        ell = lambda a, b, dv=0, n=8: [(a * math.cos(2 * math.pi * i / n), mv + dv + b * math.sin(2 * math.pi * i / n)) for i in range(n)]
        arc = lambda w, h, t: [(-w + 2 * w * i / 4, mv - h * math.cos((i - 2) / 2 * math.pi / 2)) for i in range(5)] + [(w - 2 * w * i / 4, mv - (h + t) * math.cos((i - 2) / 2 * math.pi / 2) + (0 if 0 < i < 4 else 1)) for i in range(5)]
        q = lambda w, a, b: [(-w, mv + a), (w, mv + a), (w, mv + b), (-w, mv + b)]
        S = self._strip
        tw = [(-46, 12), (-30, 3), (-15, -1), (0, -2), (15, -1), (30, 3), (46, 12)]; lo = lambda u, d: -d * math.sqrt(max(0, 1 - (u / 47) ** 2)); at = lambda u: next(a[1] + (b[1] - a[1]) * (u - a[0]) / (b[0] - a[0]) for a, b in zip(tw, tw[1:]) if a[0] <= u <= b[0])
        grin = [S('mTeeth', [(u, mv + v + 2) for u, v in tw] + [(u, mv + v + lo(u, 17)) for u, v in tw[::-1]], dark)] + [S(f'mTooth{i}', [(u + .5, mv + at(u + .5) + (0 if k else lo(u, 8))), (u + 5, mv + at(u + 5) + (0 if k else lo(u + 5, 8))), (u + 5, mv + at(u + 5) + lo(u + 5, 7 if k else 15)), (u + .5, mv + at(u + .5) + lo(u, 7 if k else 15))], tooth, .013) for i, (u, k) in enumerate([(-41.5 + 5.5 * j, k) for j in range(15) for k in (1, 0)])]
        self.mouths = {'teeth': grin, 'line': [S('mLine', q(15, 1.5, -1.5), ink)], 'smile': [S('mSmile', arc(24, 6, 6), dark)], 'frown': [S('mFrown', arc(18, -9, -4), ink)],
                       'open': [S('mOpen', ell(13, 11), dark), S('mOpenT', [(-8, mv + 9), (8, mv + 9), (8, mv + 5), (-8, mv + 5)], tooth, 0.013)], 'o': [S('mO', ell(8, 9), dark)],
                       'yell': [S('mYell', ell(24, 19, -3), dark), S('mYellT', [(-15, mv + 13), (15, mv + 13), (17, mv + 6), (-17, mv + 6)], tooth, 0.013), S('mYellG', ell(12, 6, -14), mat('Tongue', '#d8505a'), 0.013)],
                       'grit': [S('mGrit', q(21, 8, -8), ink), S('mGritT', q(19, 6, -6), tooth, 0.013)] + [S(f'mGritL{i}', [(x - .7, mv + 6), (x + .7, mv + 6), (x + .7, mv - 6), (x - .7, mv - 6)], ink, 0.018) for i, x in enumerate((-12, -4, 4, 12))] + [S('mGritM', q(19, .8, -.8), ink, 0.018)]}

    def expr(self, mouth='line', lid=0.35, brow=0.0, look=(0, 0), raise_=0.0, wink=None):
        self.cur = mouth if mouth in self.mouths else 'line'
        for k, l in self.mouths.items():
            for o in l: o.hide_render = o.hide_viewport = k != self.cur
        for s, sx in (('L', 1), ('R', -1)):
            c = 1.0 if wink == s else lid; r = self.head_r
            self.lid['lu' + s].rotation_euler = (rad(-62 + 108 * c), rad(sx * brow * -10), 0)
            self.lid['ll' + s].rotation_euler = (rad(62 - 26 * c), 0, 0)
            gl = bpy.data.objects[f'{self.name}_gl{s}']; gl.hide_render = gl.hide_viewport = -62 + 108 * c > -6      # the glint pokes through a shut lid
            self.eye[s].rotation_euler = (rad(-look[1] * 28), 0, rad(look[0] * 30))
            self.brow[s].rotation_euler = (0, rad(sx * brow * 24), rad(sx * 12))
            self.brow[s].location = self.brow0[s] + V((0, 0, r * (0.10 * raise_ - 0.10 * abs(min(0, brow)) - 0.05 * max(0, lid - .3))))

    def pose(self, lean=0.0, side=0.0, twist=0.0, nod=0.0, turn=0.0, tilt=0.0, arms=None, legs=None):
        self.spine.rotation_euler = (rad(lean), rad(side), rad(twist)); self.head.rotation_euler = (rad(nod), rad(tilt), rad(turn))
        arms = arms or {}; legs = legs or {}
        for s, sx in (('L', 1), ('R', -1)):
            f, o, el, tw = (list(arms.get(s, (4, 10, 14, 0))) + [0] * 4)[:4]; sh, e, h = self.arm[s]
            sh.rotation_euler = Euler((rad(-f), rad(-o * sx), rad(tw * sx)), 'XYZ'); e.rotation_euler = (rad(-el), 0, 0); h.rotation_euler = (0, 0, 0)
            f, o, kn = (list(legs.get(s, (0, 3, 0))) + [0] * 3)[:3]; p, k, a = self.leg[s]
            p.rotation_euler = (rad(-f), rad(-o * sx), 0); k.rotation_euler = (rad(kn), 0, 0); a.rotation_euler = (rad(f - kn), 0, 0)

    def _solve(self, joints, tgt, pole, fwd):
        a, b, c = joints; bpy.context.view_layer.update()
        M = a.parent.matrix_world.inverted(); d = M @ V(tgt) - a.location
        R, bend = ik(b.location.length, c.location.length, d, M.to_3x3() @ V(pole), fwd)
        a.rotation_euler = R.to_euler('XYZ', a.rotation_euler); b.rotation_euler = (-fwd * bend, 0, 0)

    def reach(self, s, tgt, pole=None, hand=None):
        """Palm to a world point; pole = world direction the elbow points (default: down and out)."""
        out = self.root.matrix_world.to_3x3() @ V((0.6 if s == 'L' else -0.6, 0.25, -1.0))
        self._solve(self.arm[s], tgt, pole or out, 1)
        if hand: self.arm[s][2].rotation_euler = [rad(x) for x in hand]

    def step(self, s, tgt, pole=None, toe=0):
        """Ankle to a world point (sole is 0.07 below), foot flat; knee points forward."""
        fw = self.root.matrix_world.to_3x3() @ V((0.15 if s == 'L' else -0.15, -1, 0.2)); self._solve(self.leg[s], tgt, pole or fw, -1)
        bpy.context.view_layer.update(); a = self.leg[s][2]
        W = self.root.matrix_world.to_3x3() @ Euler((rad(toe), 0, 0)).to_matrix()
        a.rotation_euler = (a.parent.matrix_world.to_3x3().inverted() @ W).to_euler('XYZ', a.rotation_euler)

    def sit(self, loc, rot_z=0.0, seat=0.46, feet=0.34, spread=0.14):
        """Sit: loc = floor point under the hips. Call pose() first for the upper body, then sit(), then reach()."""
        self.place((loc[0], loc[1], 0), rot_z); self.hips.location.z = seat + 0.10; R = self.root.matrix_world
        bpy.context.view_layer.update()
        for s, sx in (('L', 1), ('R', -1)): self.step(s, self.root.matrix_world @ V((sx * spread, -feet, 0.07)))

    def stretch(self, extra=0.0):
        """Rubber neck: extra metres (0 = normal, .5 = creepy, 1.5 = giraffe). Call before key()."""
        nm = bpy.data.objects[self.name + '_neckm']; L = self.neck_l + .06
        self.head.location.z = self.neck_l + extra; nm.scale = (1, 1, (L + extra) / L); nm.location.z = (L + extra) / 2 - .03

    def walk(self, f0, f1, p0, p1, steps=4, swing=26, hand=None, **pose):
        """Walk p0 -> p1 (x, y) with PLANTED feet, facing the way of travel; keys every frame. pose = extra pose() arguments; hand(self) is called each frame for reach()."""
        a, b = V((*p0[:2], 0)), V((*p1[:2], 0)); d = b - a; rot = math.degrees(math.atan2(d.x, -d.y)); u = d.normalized(); side = V((-u.y, u.x, 0)); w = self.width * .25
        N = max(1, steps - 1); sl = d.length / N; P = lambda j: max(0, min(N, j)); sm = lambda q: q * q * (3 - 2 * q)      # N marks on the floor + one closing step
        if sl > self.hip * .75: print(f'WALK {self.name}: stride {sl:.2f} m is too long (max {self.hip * .75:.2f}): use more steps')
        for i in range(int(round(f1 - f0)) + 1):
            f = f0 + i; k = i / (f1 - f0) * (N + 1); n = min(int(k), N); q = k - n; e = sm(q); r = .5 * e if n == 0 else N - .5 + .5 * e if n == N else n - .5 + q
            c = math.cos(math.pi * k) * min(1, 2 * k, 2 * (N + 1 - k)); pp = dict(pose); arms = pp.pop('arms', {'L': (-swing * c, 8, 18), 'R': (swing * c, 8, 18)})
            self.pose(arms=arms, **pp); self.place(a + u * (r * sl), rot); self.hips.location.z = self.hip - .05 - .02 * math.cos(2 * math.pi * k)
            for s, sg, mv in (('L', 1, n % 2 == 0), ('R', -1, n % 2 == 1)):       # stance foot stays on mark n, the other goes n-1 -> n+1
                x = P(n - 1) + (P(n + 1) - P(n - 1)) * e if mv else P(n)
                self.step(s, a + u * (x * sl) + side * (sg * w) + V((0, 0, .07 + (.07 * math.sin(math.pi * q) if mv else 0))))
            if hand: hand(self)
            self.key(f)

    def key(self, f):
        self.root.keyframe_insert('location', frame=f); self.root.keyframe_insert('rotation_euler', frame=f); self.hips.keyframe_insert('location', frame=f)
        self.head.keyframe_insert('location', frame=f); nm = bpy.data.objects[self.name + '_neckm']; nm.keyframe_insert('scale', frame=f); nm.keyframe_insert('location', frame=f)
        for o in self.all_pivots()[1:]: o.keyframe_insert('rotation_euler', frame=f)
        for l in self.mouths.values():
            for o in l: o.keyframe_insert('hide_render', frame=f)
        for sd in 'LR': bpy.data.objects[f'{self.name}_gl{sd}'].keyframe_insert('hide_render', frame=f)
        for d in (self.lid, self.eye, self.brow):
            for o in d.values(): o.keyframe_insert('rotation_euler', frame=f)
        for o in self.brow.values(): o.keyframe_insert('location', frame=f)

def _hex(c): return tuple(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)) if isinstance(c, str) else c

# ------------------------------------------------------------------ CAST
HEADS = {'egg': [(0.0, .34, .36), (.22, .66, .64), (.6, .86, .80), (1.05, .90, .86), (1.5, .80, .80), (1.85, .56, .58), (2.02, .2, .22)],
         'brick': [(0.0, .62, .55), (.2, .86, .74), (.75, .94, .82), (1.3, .84, .80), (1.75, .74, .74), (1.95, .45, .45)],
         'pear': [(0.0, .45, .42), (.25, .86, .76), (.65, .98, .86), (1.1, .84, .82), (1.55, .7, .72), (1.9, .42, .45)],
         'round': [(0.0, .3, .32), (.2, .64, .62), (.55, .9, .84), (1.0, .98, .92), (1.5, .84, .84), (1.85, .5, .52), (2.0, .2, .2)]}

def tex_plaid(): return LP._img('plaid', 8, 8, lambda x, y: (.16, .28, .62) if (x < 2) != (y < 2) else ((.95, .9, .8) if x < 2 and y < 2 else (.24, .42, .80)))

def dave(name='Dave'):
    """Dave: tired big egg head, slightly bloodshot red eyes (user's ask, keep subtle), messy dark hair, stubble, cream T-shirt with a sauce stain, blue plaid pyjama pants, white socks."""
    skin = '#d9b49a'; pj = mat('DavePJ', (1, 1, 1), tex_plaid(), 5.0)
    g = Guy(name, skin, HEADS['egg'], '#33211a', eye_w='#d8301f', rim='#8e3a34', iris='#120606', hip=0.70, torso=0.60, neck=0.16, head_r=0.29, width=0.44, limb_r=0.052,
            torso_shape=[(-.04, .235, .19), (.08, .27, .235, 0, -.03), (.24, .265, .22, 0, -.02), (.42, .225, .165), (.54, .13, .11), (.57, .08, .08)],
            mats=dict(shirt=mat('DaveTee', '#f3e6c4', LP.pix_noise('tee', 16, .92, 1), 3.0), sleeve='#e8d8b0', fore=skin, pants=pj, thigh=pj, shin=pj, shoe='#f6f4ee'))
    r = g.head_r; hair = mat('DaveHair', '#3a241a', LP.pix_noise('hr', 8, .8, 1), 6.0)
    loft('DaveHairCap', [(1.22 * r, .93 * r, .90 * r, 0, .06 * r), (1.5 * r, .87 * r, .87 * r, 0, .05 * r), (1.88 * r, .62 * r, .64 * r), (2.08 * r, .26 * r, .28 * r)], hair, g.head, (0, 0, -.06 * r), seg=9)
    loft('DaveHairBack', [(.55 * r, .6 * r, .25 * r, 0, .55 * r), (1.0 * r, .82 * r, .4 * r, 0, .48 * r), (1.5 * r, .84 * r, .5 * r, 0, .36 * r)], hair, g.head, seg=8)
    R = random.Random(3)
    for i, (x, y, z, ax, ay, L) in enumerate([(0, -.45, 1.86, 60, 12, .5), (.35, -.5, 1.72, 70, 40, .42), (-.4, -.5, 1.72, 66, -42, .46), (.15, 0, 2.02, 10, 25, .5), (-.25, .1, 2.0, -15, -30, .55), (.6, .1, 1.7, 0, 62, .42), (-.62, .1, 1.7, 0, -60, .4), (0, .4, 1.9, -45, 5, .45)]):
        cyl(f'DaveTuft{i}', .17 * r, .02 * r, L * r, (x * r, y * r, z * r - .03), hair, seg=5, parent=g.head, rot=(rad(ax), rad(ay), R.random()), base=True)
    for s in (1, -1): ball(f'DaveEar{s}', .16 * r, (s * .9 * r, .02 * r, .95 * r), mat('DaveEar', '#dc9c78'), g.head, (.5, .9, 1.15), seg=6, ring=4)
    st = mat('Stubble', '#b98a70')
    for i, (u, v) in enumerate([(-34, -34), (-20, -46), (0, -50), (20, -46), (34, -34), (-10, -13.5), (10, -13.5)]): g.decal(f'stub{i}', u, v, .2 * r, .1 * r, st, seg=5, out=0.001, depth=0.006)
    ball('DaveStain', .045, (.07, -.235, .25), mat('Sauce', '#c23a1c'), g.spine, (1, .25, 1.3), seg=6, ring=4)
    ball('DaveStain2', .02, (.10, -.215, .16), mat('Sauce', '#c23a1c'), g.spine, (1, .3, 1.6), seg=5, ring=4)
    g.head.scale = (.90, .92, 1.34); g.expr('line', .42); return g

def gary(name='Gary'):
    """Gary: sunburnt brick head, white walrus moustache, white bucket hat, lime polo, khaki shorts, knee socks, sandals."""
    skin = '#ee8468'; sock = mat('GarySock', '#f7f4ea')
    g = Guy(name, skin, HEADS['brick'], '#efece2', eye_r=.2, eye_u=18, eye_v=8, mouth_v=-34, nose=.2, hip=1.20, torso=0.63, neck=0.42, head_r=0.29, width=0.5, limb_r=0.058, iris='#0c0c0c',
            torso_shape=[(-.05, .26, .21), (.06, .32, .30, 0, -.06), (.24, .33, .31, 0, -.06), (.46, .27, .2), (.6, .15, .13), (.63, .1, .1)],
            mats=dict(shirt='#a4dc3c', sleeve='#94cc30', fore=skin, pants='#c9a86a', thigh='#c9a86a', shin=sock, shoe='#7a4a26'))
    r = g.head_r; W_ = mat('GaryHat', '#f4efdf', LP.pix_noise('hat', 8, .9, 1), 5.0)
    loft('GaryHat', [(1.42 * r, 1.42 * r, 1.4 * r), (1.5 * r, 1.4 * r, 1.38 * r), (1.62 * r, .92 * r, .92 * r), (2.1 * r, .78 * r, .78 * r), (2.18 * r, .5 * r, .5 * r)], W_, g.head, seg=10)
    loft('GaryBand', [(1.6 * r, .95 * r, .95 * r), (1.76 * r, .91 * r, .91 * r)], mat('GaryBand', '#2f8f5a'), g.head, seg=10)
    m = mat('GaryStache', '#f2efe6', LP.pix_noise('st', 8, .85, 1), 8.0); p, _ = g.surf(0, -17, 0)
    for s in (1, -1):
        loft(f'GaryStache{s}', [(0, .12 * r, .12 * r), (.22 * r, .17 * r, .16 * r), (.55 * r, .1 * r, .09 * r), (.72 * r, .02 * r, .02 * r)], m, g.head, p + V((0, -.05 * r, .02 * r)), seg=6, rot=(rad(12), rad(s * 112), 0))
        ball(f'GaryEar{s}', .17 * r, (s * .95 * r, 0, .9 * r), mat('GaryEar', '#d96a50'), g.head, (.5, .9, 1.15), seg=6, ring=4)
    box('GaryPlacket', (.05, .02, .2), (0, -.235, .47), mat('GaryCol', '#e9f7c8'), g.spine, rot=(rad(-22), 0, 0))
    g.head.scale = (1, 1, 1.12); g.expr('teeth', 0, .3); return g

def mom(name='Mom'):
    """Mom: pear head, huge red-brown perm, pink cat-eye glasses, lilac cardigan, pearl necklace, phone at her ear."""
    skin = '#f3c4a2'
    g = Guy(name, skin, HEADS['pear'], '#6d2f1e', eye_r=.22, eye_u=19, eye_v=6, mouth_v=-27, nose=.11, iris='#2f5a4a', hip=0.6, torso=0.52, neck=0.10, head_r=0.29, width=0.42, limb_r=0.062,
            torso_shape=[(-.05, .27, .22), (.1, .28, .24, 0, -.02), (.3, .25, .2, 0, -.03), (.45, .19, .14), (.52, .09, .09)],
            mats=dict(shirt='#b79ae0', sleeve='#a888d6', fore='#a888d6', pants='#e8d7b8', shoe='#e06a8a'))
    r = g.head_r; h = mat('MomHair', '#8c3a22', LP.pix_noise('mh', 8, .72, 1), 7.0); R = random.Random(5)
    for i in range(46):
        a = R.uniform(0, 2 * math.pi); z = R.uniform(.55, 2.15) * r; k = math.sqrt(max(.05, 1 - ((z / r - 1.15) / 1.25) ** 2)) * 1.0 * r; x, y = k * math.cos(a), k * math.sin(a)
        if y < -.3 * r and z < 1.72 * r and abs(x) < .85 * r: continue
        ball(f'MomCurl{i}', R.uniform(.24, .36) * r, (x, y + .1 * r, z), h, g.head, ico=True, rot=(R.random() * 3, R.random() * 3, 0))
    for i, x in enumerate((-.6, -.3, 0, .3, .6)): ball(f'MomFringe{i}', .27 * r, (x * r, -.62 * r + abs(x) * .3 * r, 1.82 * r), h, g.head, ico=True)
    gl = mat('MomGlass', '#ff4f8b', rough=.3, spec=.5)
    for s in (1, -1):
        p, _ = g.surf(s * 19, 6, 0); c = p + V((0, -.24 * r, 0)); pts = []
        out = [(-.34, -.05), (-.22, -.27), (.12, -.3), (.36, -.1), (.52, .34), (.1, .27), (-.3, .2)]
        for x, z in out: pts += [c + V((s * x * r, 0, z * r)), c + V((s * x * .78 * r, 0, z * .78 * r))]
        n = len(out); poly(f'MomGl{s}', pts, [(2 * i, 2 * ((i + 1) % n), 2 * ((i + 1) % n) + 1, 2 * i + 1) for i in range(n)], gl, g.head, solid=.03 * r)
    for i in range(9):
        a = rad(-70 + 17.5 * i); ball(f'MomPearl{i}', .022, (.12 * math.sin(a), -.13 * math.cos(a) - .015, .465 - .03 * math.cos(a)), mat('Pearl', '#fff8ec', rough=.2, spec=.6), g.spine, seg=6, ring=4)
    g.head.scale = (1.3, 1.25, 1.3); g.expr('teeth', 0, .6); return g

def kid(name='Kid'):
    """The 12-year-old: small, round freckled head, ginger bowl cut, giant neon headset, oversized black hoodie."""
    skin = '#f7cfae'
    g = Guy(name, skin, HEADS['round'], '#c5571d', eye_r=.29, eye_u=20, eye_v=2, mouth_v=-30, nose=.09, iris='#2a6fb0', hip=0.44, torso=0.40, neck=0.02, head_r=0.29, width=0.34, limb_r=0.055,
            torso_shape=[(-.05, .22, .18), (.1, .225, .19), (.3, .18, .14), (.4, .1, .09)],
            mats=dict(shirt='#2b2b38', sleeve='#2b2b38', fore='#34344a', pants='#4a5a7a', shoe='#ff3d6e'))
    r = g.head_r; h = mat('KidHair', '#e0692a', LP.pix_noise('kh', 8, .82, 1), 7.0)
    loft('KidBowl', [(1.28 * r, 1.04 * r, 1.0 * r, 0, .02 * r), (1.5 * r, .98 * r, .97 * r), (1.86 * r, .66 * r, .68 * r), (2.06 * r, .25 * r, .28 * r)], h, g.head, seg=11)
    loft('KidBowlB', [(.7 * r, .8 * r, .4 * r, 0, .46 * r), (1.35 * r, .98 * r, .6 * r, 0, .38 * r)], h, g.head, seg=9)
    fr = mat('Freckle', '#d98a5c')
    for i, (u, v) in enumerate([(-34, -14), (-26, -18), (-40, -20), (34, -14), (26, -18), (40, -20)]): g.decal(f'fr{i}', u, v, .055 * r, .055 * r, fr, seg=5, out=.002, depth=.005)
    hs = mat('Headset', '#17171f', rough=.4, spec=.4); ng = glow('HeadNeon', '#19f0ff', 3.0)
    for s in (1, -1):
        cyl(f'KidCup{s}', .36 * r, .36 * r, .24 * r, (s * 1.05 * r, 0, 1.0 * r), hs, seg=9, parent=g.head, rot=(0, rad(90), 0)); cyl(f'KidRing{s}', .25 * r, .25 * r, .03 * r, (s * 1.18 * r, 0, 1.0 * r), ng, seg=9, parent=g.head, rot=(0, rad(90), 0))
    for i in range(9):
        a = rad(-80 + 20 * i); box(f'KidBand{i}', (.4 * r, .22 * r, .1 * r), (1.12 * r * math.sin(a), 0, 1.0 * r + 1.16 * r * math.cos(a)), hs, g.head, (0, a, 0))
    box('KidMic', (.05 * r, .72 * r, .05 * r), (.98 * r, -.5 * r, .55 * r), hs, g.head, (rad(16), 0, rad(-24))); ball('KidMicB', .1 * r, (.78 * r, -.86 * r, .45 * r), hs, g.head, seg=6, ring=4)
    g.head.scale = (1.35, 1.3, 1.2); g.expr('teeth', .1, -.8); return g

class Cat:
    """Fat grey-white cat with a flat unimpressed face. Faces -Y, ~0.45 tall sitting. root / body / head / tail pivots."""
    def __init__(self, name='Cat', s=1.0):
        self.name = name; f = mat('CatFur', '#8b8fa3', LP.pix_noise('cf', 8, .82, 1), 7.0); w = mat('CatWhite', '#f2eee6'); pk = mat('CatPink', '#f08a94')
        self.root = empty(name + '_root'); self.root.scale = (s,) * 3; self.body = empty(name + '_body', (0, 0, 0), self.root)
        loft(name + '_b', [(0, .2, .2, 0, .02), (.06, .235, .23, 0, .02), (.16, .215, .2, 0, .015), (.28, .14, .13, 0, -.02), (.34, .09, .09, 0, -.03)], f, self.body, seg=9)
        ball(name + '_bib', .12, (0, -.09, .17), w, self.body, (.85, .9, 1.15), seg=8, ring=6)
        for sx in (1, -1): ball(f'{name}_paw{sx}', .055, (sx * .075, -.185, .035), w, self.body, (.9, 1.3, .7), seg=7, ring=5)
        self.head = empty(name + '_head', (0, -.05, .50), self.body); loft(name + '_nk', [(-.22, .10, .10), (-.1, .062, .062), (.03, .075, .07)], f, self.head, seg=8)
        loft(name + '_h', [(0, .08, .07), (.04, .15, .115), (.12, .175, .13), (.2, .14, .11), (.245, .07, .06)], f, self.head, seg=10)
        ball(name + '_muz', .07, (0, -.105, .065), w, self.head, (1.25, .7, .75), seg=8, ring=5); ball(name + '_nose', .016, (0, -.158, .09), pk, self.head, (1.3, .8, .8), seg=5, ring=3)
        self.lid = {}; self.eye = {}
        for sx in (1, -1, 0):      # 0 = the third eye
            b = empty(f'{name}_eb{sx}', (sx * .068, -.098, .135) if sx else (0, -.082, .205), self.head, (0, 0, rad(sx * 14))); r = .042 if sx else .034
            ball(f'{name}_ew{sx}', r, (0, 0, 0), mat('CatEye', '#ffd21f', floor=.35, rough=.3, spec=.5), b, seg=10, ring=8)
            e = empty(f'{name}_eg{sx}', (0, 0, 0), b); self.eye[sx] = e; ball(f'{name}_pu{sx}', r * .5, (0, -r * .8, 0), mat('Ink', '#2a1210', floor=.05), e, (.5, .4, 1.25), seg=6, ring=5)
            bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=8, radius=r * 1.14); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -1e-4], context='VERTS')
            self.lid[sx] = LP._obj(f'{name}_lid{sx}', bm, mat('CatLid', '#767a90'), b)
            if not sx: continue
            cyl(f'{name}_ear{sx}', .055, .004, .1, (sx * .1, .0, .2), f, seg=4, parent=self.head, rot=(0, rad(sx * 18), rad(45)), base=True); cyl(f'{name}_eari{sx}', .032, .002, .07, (sx * .102, -.02, .205), pk, seg=4, parent=self.head, rot=(0, rad(sx * 18), rad(45)), base=True)
            for k in (-1, 0, 1): box(f'{name}_wh{sx}{k}', (.12, .003, .003), (sx * .13, -.13, .07 + k * .012), mat('Whisk', '#ffffff'), self.head, (0, rad(-sx * k * 10), rad(sx * 14)))
        self.tail = []; p = self.body
        for i in range(6):
            t = empty(f'{name}_t{i}', (.0, .17, .06) if i == 0 else (0, .075, 0), p); LP.box(f'{name}_tm{i}', (.055 - .004 * i, .085, .055 - .004 * i), (0, .04, 0), f if i < 5 else w, t); self.tail.append(t); p = t
        self.pose()
    def place(self, loc, rot_z=0.0): self.root.location = loc; self.root.rotation_euler = (0, 0, rad(rot_z))
    def pose(self, lean=0, nod=0, turn=0, tilt=0, lid=.5, look=(0, 0), tail=30, squash=1.0):
        """lid 0 wide .. 1 shut; tail = curl per joint (deg, sideways)."""
        self.body.rotation_euler = (rad(lean), 0, 0); self.body.scale = (1 / math.sqrt(squash), 1 / math.sqrt(squash), squash); self.head.rotation_euler = (rad(nod), rad(tilt), rad(turn))
        for sx in (1, -1, 0): self.lid[sx].rotation_euler = (rad(-60 + 120 * lid), 0, 0); self.eye[sx].rotation_euler = (rad(-look[1] * 28), 0, rad(look[0] * 28))
        for i, t in enumerate(self.tail): t.rotation_euler = (rad(4), 0, rad(tail if i else tail * .6))
    def key(self, f):
        for o in [self.root, self.body, self.head] + list(self.lid.values()) + list(self.eye.values()) + self.tail: o.keyframe_insert('rotation_euler', frame=f)
        self.root.keyframe_insert('location', frame=f); self.body.keyframe_insert('scale', frame=f)

# ------------------------------------------------------------------ PROPS (each returns an empty = pivot, unless noted)
def controller(name='Pad', parent=None, on=True):
    """Black gamepad, 0.2 wide (cartoon size): lies in the XY plane, top = +Z, front (triggers) = -Y."""
    e = empty(name, parent=parent); k = mat('PadBlack', '#25262c', rough=.45, spec=.4); g = mat('PadGrey', '#4b4d57')
    loft(name + '_b', [(-.022, .085, .05), (0, .1, .062), (.022, .085, .05)], k, e, seg=10)
    for s in (1, -1): loft(f'{name}_g{s}', [(0, .036, .032), (.07, .034, .03), (.1, .018, .016)], k, e, (s * .075, .02, 0), seg=7, rot=(rad(-100), 0, rad(s * -14)))
    for i, (x, y) in enumerate([(-.055, -.012), (.03, .022)]): cyl(f'{name}_s{i}', .017, .014, .025, (x, y, .03), g, seg=8, parent=e); cyl(f'{name}_st{i}', .02, .02, .008, (x, y, .044), k, seg=8, parent=e)
    for i, (x, y, c) in enumerate([(.055, -.03, '#ffd21f'), (.055, .0, '#3ddc5c'), (.04, -.015, '#3aa0ff'), (.07, -.015, '#ff4a3a')]): cyl(f'{name}_bt{i}', .009, .009, .014, (x, y, .026), glow('Btn' + c, c, 1.0), seg=7, parent=e)
    if on: cyl(name + '_home', .013, .013, .012, (0, -.03, .026), glow('PadHome', '#aaffc4', 4), seg=8, parent=e)
    return e

def pizza(name='Pizza', parent=None, slices=8, open_=105):
    """Open box (0.5 m) with a pizza; returns (pivot, lid pivot)."""
    e = empty(name, parent=parent); c = mat('Card', '#c79a62', LP.pix_noise('card', 16, .88, 1), 4.0); w = mat('CardIn', '#e9d6b0')
    box(name + '_base', (.52, .52, .02), (0, 0, .01), w, e)
    for x, y, sx, sy in ((.255, 0, .012, .52), (-.255, 0, .012, .52), (0, .255, .52, .012), (0, -.255, .52, .012)): box(f'{name}_w{x}{y}', (sx, sy, .06), (x, y, .03), c, e)
    lid = empty(name + '_lid', (0, .26, .06), e, (rad(-open_), 0, 0)); box(name + '_lidm', (.53, .53, .015), (0, -.265, 0), c, lid); box(name + '_lidr', (.3, .3, .017), (0, -.265, -.002), mat('PizRed', '#d63a28'), lid)
    crust = mat('Crust', '#d9913f'); ch = mat('Cheese', '#ffc83d', LP.pix_noise('che', 8, .85, 1), 8.0); pep = mat('Pep', '#c8321f')
    for i in range(slices):
        a0 = 2 * math.pi * i / 8; p = lambda r, a, z: (r * math.cos(a), r * math.sin(a), z); a1 = a0 + 2 * math.pi / 8 * .97; am = (a0 + a1) / 2
        poly(f'{name}_s{i}', [p(.005, am, .045), p(.2, a0, .045), p(.2, a1, .045), p(.005, am, .025), p(.2, a0, .025), p(.2, a1, .025)], [(0, 1, 2), (3, 5, 4), (0, 1, 4, 3), (0, 2, 5, 3), (1, 2, 5, 4)], ch, e)
        poly(f'{name}_c{i}', [p(.195, a0, .06), p(.23, a0, .05), p(.23, a1, .05), p(.195, a1, .06), p(.195, a0, .022), p(.23, a0, .022), p(.23, a1, .022), p(.195, a1, .022)], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (0, 3, 7, 4)], crust, e)
        for k, (r, da) in enumerate(((.15, .22), (.09, -.1))): cyl(f'{name}_p{i}{k}', .027, .027, .01, p(r, am + da, .05), pep, seg=7, parent=e)
    return e, lid

def fish(name='Fish', parent=None):
    """The singing fish on its plaque: faces -Y, 0.75 wide. Returns dict(root, head, tail, jaw) (rotate head/tail about Z to flap)."""
    r = empty(name, parent=parent); wd = mat('Plaque', '#6e3a1e', LP.pix_planks('plq', 16, 4), 3.0); g = mat('FishG', '#5f9a4a', LP.pix_noise('fg', 8, .75, 1), 9.0); b = mat('FishB', '#f3e3ae'); fin = mat('FishFin', '#d8602c')
    loft(name + '_pl', [(0, .40, .19), (.035, .40, .19), (.05, .36, .155)], wd, r, seg=12, rot=(rad(90), 0, 0))
    mid = empty(name + '_mid', (0, -.1, 0), r); loft(name + '_body', [(-.12, .1, .06), (0, .105, .07), (.12, .095, .06)], g, mid, seg=8, rot=(0, rad(90), 0)); box(name + '_belly', (.22, .1, .05), (0, -.012, -.075), b, mid)
    h = empty(name + '_head', (-.11, 0, 0), mid); loft(name + '_hm', [(0, .098, .062), (.1, .08, .06), (.17, .035, .045)], g, h, seg=8, rot=(0, rad(-90), 0))
    j = empty(name + '_jaw', (-.05, 0, -.045), h); box(name + '_jm', (.13, .08, .025), (-.06, 0, -.01), b, j); box(name + '_mo', (.11, .07, .02), (-.075, -.002, -.028), mat('MouthD', '#3a0c12'), h)
    for s in (-1,): ball(name + '_ey', .03, (-.07, -.055, .035), mat('EyeW', '#fbf7ea'), h, seg=8, ring=6); ball(name + '_eyp', .015, (-.072, -.08, .035), mat('Ink', '#2a1210'), h, seg=6, ring=4)
    t = empty(name + '_tail', (.11, 0, 0), mid); loft(name + '_tm', [(0, .09, .058), (.12, .04, .03)], g, t, seg=8, rot=(0, rad(90), 0)); poly(name + '_tf', [(.1, 0, 0), (.24, 0, .12), (.2, 0, 0), (.24, 0, -.12)], [(0, 1, 2), (0, 2, 3)], fin, t, solid=.012)
    poly(name + '_df', [(-.09, 0, .09), (-.03, 0, .17), (.1, 0, .13), (.12, 0, .08)], [(0, 1, 2, 3)], fin, mid, solid=.012); poly(name + '_pf', [(-.06, -.07, 0), (.05, -.11, -.05), (.02, -.1, .02)], [(0, 1, 2)], fin, mid, solid=.01)
    return dict(root=r, mid=mid, head=h, jaw=j, tail=t)

def router(name='Router', parent=None, col='#38ff7a'):
    """Black Wi-Fi box, 0.34 x 0.22, 4 antennas, 5 lights on its -Y face. Returns (pivot, light material) - key the emission strength."""
    e = empty(name, parent=parent); k = mat('RouterK', '#23242b', rough=.4, spec=.4); box(name + '_b', (.36, .24, .06), (0, 0, .03), k, e); box(name + '_t', (.28, .16, .02), (0, 0, .065), mat('RouterT', '#33353f'), e)
    m = glow('RouterL', col, 4.0)
    for i in range(5): box(f'{name}_l{i}', (.022, .01, .014), (-.1 + .05 * i, -.122, .03), m, e)
    for i, (x, a) in enumerate(((-.16, -16), (-.06, -5), (.06, 5), (.16, 16))): box(f'{name}_a{i}', (.022, .014, .26), (x, .11, .05), k, e, (rad(-6), rad(a), 0), origin=(0, 0, -1))
    return e, m

def remote(name='Remote', parent=None):
    e = empty(name, parent=parent); box(name + '_b', (.06, .2, .025), (0, 0, .0125), mat('RemK', '#2a2b33'), e)
    for i in range(9): box(f'{name}_k{i}', (.011, .011, .006), (-.017 + .017 * (i % 3), -.02 + .025 * (i // 3), .027), mat('RemG', '#9a9daa'), e)
    box(name + '_pw', (.014, .014, .007), (.015, .08, .027), mat('RemR', '#ff3b30'), e); return e

def battery(name='Batt', parent=None):
    """AA battery along Z, cartoon size 0.09."""
    e = empty(name, parent=parent); cyl(name + '_b', .016, .016, .062, (0, 0, .031), mat('BatK', '#22232a', rough=.35, spec=.4), e and 8, e); cyl(name + '_t', .0162, .0162, .024, (0, 0, .074), mat('BatC', '#e08a2e', rough=.3, metal=.3), 8, e); cyl(name + '_n', .006, .006, .01, (0, 0, .091), mat('BatN', '#c9ccd6'), 6, e); return e

def phone(name='Phone', parent=None, col='#ff9ecb'):
    """Smartphone, screen faces -Y, 0.11 x 0.2."""
    e = empty(name, parent=parent); box(name + '_b', (.115, .014, .21), (0, 0, 0), mat('PhK', '#1b1c22', rough=.3, spec=.4), e); box(name + '_s', (.1, .003, .19), (0, -.0085, 0), glow('PhS' + col, col, 1.6), e); return e

# ------------------------------------------------------------------ SET
GAZES = {'open': (0, 0, 1.0), 'left': (-2, 0, 1.0), 'right': (2, 0, 1.0), 'up': (0, 1, 1.0), 'down': (0, -1, 1.0), 'wide': (0, 0, 1.45), 'half': (0, 0, .5), 'shut': (0, 0, 0)}
def _eyes(st='open'):
    """Wallpaper: rows of little pixel eyes on stripes, all staring. st = key of GAZES."""
    px, py, op = GAZES[st]
    def f(x, y):
        X, Y = (x + (8 if y >= 16 else 0)) % 16 - 8, y % 16 - 8; bg = (.62, .75, .7) if (x // 4) % 2 else (.5, .62, .6)
        if op == 0: return (.25, .2, .25) if (abs(X) <= 6 and Y == (0 if abs(X) > 3 else -1)) or (Y == -2 and X in (-4, 0, 4)) else bg
        d = (X / 6.5) ** 2 + (Y / (3.6 * op)) ** 2; q = (X - px) ** 2 + (Y - py) ** 2
        if d < 1.05 or op >= 1:
            if q < 3.2: return (.12, .05, .05)
            if q < 8: return (.95, .22, .12)
        if d < 1: return (1, .97, .8)
        if d < 1.5: return (.25, .2, .25)
        return bg
    return LP._img('eyes_' + st, 32, 32, f)

_GAZE = {}
def paper_mat(states=('open',)):
    """Wallpaper material; with more than one state, W.gaze(f, state) switches all the wall eyes on key frame f."""
    m = mat('Paper', '#4f8a4a', _eyes(states[0]), 1.7); _GAZE.clear(); _GAZE[states[0]] = None
    if len(states) == 1: return m
    N, L = m.node_tree.nodes, m.node_tree.links; im = next(n for n in N if n.type == 'TEX_IMAGE'); mul = next(n for n in N if n.type == 'MIX'); prev = im.outputs['Color']
    for st in states[1:]:
        t = N.new('ShaderNodeTexImage'); t.image = _eyes(st); t.interpolation = 'Closest'; t.projection = 'BOX'; L.new(im.inputs['Vector'].links[0].from_socket, t.inputs['Vector'])
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.name = 'gz_' + st; fac = mx.inputs[0]; fac.default_value = 0
        A = [i for i in mx.inputs if i.type == 'RGBA']; L.new(prev, A[0]); L.new(t.outputs['Color'], A[1]); prev = next(o for o in mx.outputs if o.type == 'RGBA'); _GAZE[st] = fac
    L.new(prev, [i for i in mul.inputs if i.type == 'RGBA'][1]); return m

def gaze(f, state):
    """Key all wall eyes to a state from frame f on (room(eyes=(...)) must list it; also key one at f=1). Blink = 'half','shut','open' 1 frame apart."""
    for st, fac in _GAZE.items():
        if fac is None: continue
        fac.default_value = 1.0 if st == state else 0.0; fac.keyframe_insert('default_value', frame=f)

def moon_face(loc=(-7.5, 30, 9.5), r=3.2):
    """Pale moon with a tired human face, outside the back window."""
    e = empty('Moon', loc); m = glow('MoonM', '#ffe9b0', 1.1); k = glow('MoonK', '#5a2a30', .5); ball('MoonB', r, (0, 0, 0), m, e, (1, .3, 1), 14, 10)
    for s_ in (1, -1): ball(f'MoonE{s_}', .55, (s_ * 1.1, -.95, .6), k, e, (1, .3, .45), 8, 6)
    box('MoonN', (.35, .3, 1.1), (0, -1.0, -.2), k, e); ball('MoonMo', .9, (0, -.9, -1.5), k, e, (1, .25, .22), 8, 6); return e

WALL_Y, TV_Y = 2.0, -2.3
CLOCK = V((1.46, 1.955, 2.10)); FISH = V((0.62, 1.965, 2.14)); SEAT = V((0, 1.18, 0)); ROUTER = V((1.02, -1.92, .56)); CONSOLE = V((-.92, -1.88, .56)); DOOR_X = 2.7
def room(hide=(), fish_on=True, clock_on=True, table=True, hour=(6, 40), view='evening', eyes=('open',)):
    """The living room. hide: any of 'back','tv','left','right','ceil' (walls between camera and action). eyes: wallpaper states used by gaze().
    Returns dict: fish, clock, clock_pivot, lamp, tv (screen object), couch, table, router, router_mat, console_ring, door."""
    R = {}; paper = paper_mat(eyes); wood = mat('Panel', '#a05a2c', LP.pix_planks('pan', 16, 4, 5), 1.2)
    trim = mat('Trim', '#f0dcae'); base = mat('Rail', '#7a3f1e')
    carpet = mat('Carpet', '#e8dcc0', LP._img('chk', 16, 16, lambda x, y: (.10 if (x // 8 + y // 8) % 2 else .95) * (.93 + .07 * ((x * 7 + y * 13) % 5) / 4)), 1.0); box('Floor', (5.6, 4.5, .1), (0, -.15, -.05), carpet)
    loft('Rug', [(0, 1.5, 1.0), (.02, 1.48, .98)], mat('RugA', '#7c2740', LP.pix_noise('rug', 16, .85, 1), 3.0), None, (0, -.25, .001), seg=16); loft('Rug2', [(0, 1.1, .7), (.024, 1.08, .68)], mat('RugB', '#f0b04a', LP.pix_noise('rug', 16, .85, 1), 3.0), None, (0, -.25, .001), seg=16); loft('Rug3', [(0, .72, .42), (.028, .7, .4)], mat('RugC', '#2f7f8a'), None, (0, -.25, .001), seg=16)
    def wall(nm, along, at, a, b, z0=0, z1=2.7, inward=1):
        """along 'x' (wall at y=at) or 'y' (wall at x=at)."""
        for part, lo, hi, m in (('w', max(z0, 0), min(z1, .95), wood), ('p', max(z0, .95), z1, paper)):
            if hi <= lo: continue
            c = (a + b) / 2; L = b - a; sz = (L, .1, hi - lo) if along == 'x' else (.1, L, hi - lo); off = .05 * inward
            box(f'{nm}_{part}{a:.1f}{lo:.1f}', sz, (c, at + off, (lo + hi) / 2) if along == 'x' else (at + off, c, (lo + hi) / 2), m)
        if z0 <= .95 <= z1: box(f'{nm}_r{a:.1f}', (b - a, .03, .07) if along == 'x' else (.03, b - a, .07), ((a + b) / 2, at - .012 * inward, .95) if along == 'x' else (at - .012 * inward, (a + b) / 2, .95), base)
        if z0 == 0: box(f'{nm}_s{a:.1f}', (b - a, .03, .12) if along == 'x' else (.03, b - a, .12), ((a + b) / 2, at - .012 * inward, .06) if along == 'x' else (at - .012 * inward, (a + b) / 2, .06), base)
    if 'back' not in hide:
        wx0, wx1, wz0, wz1 = -2.1, -.75, 1.15, 2.35
        wall('WB', 'x', 2.0, -2.7, wx0); wall('WB2', 'x', 2.0, wx1, 2.7); wall('WB3', 'x', 2.0, wx0, wx1, 0, wz0); wall('WB4', 'x', 2.0, wx0, wx1, wz1, 2.7)
        for x in (wx0, (wx0 + wx1) / 2, wx1): box(f'WinV{x:.1f}', (.07, .16, wz1 - wz0 + .07), (x, 2.0, (wz0 + wz1) / 2), trim)
        for z in (wz0, (wz0 + wz1) / 2 + .1, wz1): box(f'WinH{z:.1f}', (wx1 - wx0 + .1, .16 if z != wz0 else .26, .07), ((wx0 + wx1) / 2, 2.0, z), trim)
        cur = mat('Curtain', '#e0503a', LP._img('cu', 8, 8, lambda x, y: .72 if x % 4 == 0 else 1.0), 2.4)
        for s, x in ((-1, wx0 - .1), (1, wx1 + .1)): loft(f'Curt{s}', [(0, .2, .06), (.5, .12, .05), (1.55, .17, .06)], cur, None, (x, 1.93, .95), seg=8)
        cyl('Rod', .02, .02, 1.95, ((wx0 + wx1) / 2, 1.92, 2.52), trim, 6, rot=(0, rad(90), 0))
    if 'tv' not in hide: wall('WT', 'x', TV_Y, -2.7, 2.7, inward=-1)
    if 'left' not in hide: wall('WL', 'y', -2.7, -2.3, 2.0, inward=-1)
    if 'right' not in hide:
        wall('WR', 'y', 2.7, -2.3, -1.45); wall('WR2', 'y', 2.7, -.45, 2.0); wall('WR3', 'y', 2.7, -1.45, -.45, 2.12, 2.7)
        for y in (-1.45, -.45): box(f'DoorJ{y}', (.18, .09, 2.16), (2.7, y, 1.08), trim)
        box('DoorT', (.18, 1.09, .09), (2.7, -.95, 2.14), trim)
        d = empty('Door', (2.68, -1.41, 0)); R['door'] = d; dm = mat('DoorR', '#c8342c'); box('DoorM', (.06, .92, 2.08), (0, .46, 1.05), dm, d)
        for z in (.6, 1.5): box(f'DoorP{z}', (.075, .6, .6), (0, .46, z), mat('DoorR2', '#a82822'), d)
        for x in (-.07, .07): ball(f'DoorK{x}', .045, (x, .84, 1.02), mat('Brass', '#ffcf4a', rough=.3, metal=.4), d, seg=8, ring=5)
    if 'ceil' not in hide: box('Ceil', (5.6, 4.5, .1), (0, -.15, 2.75), mat('CeilM', '#d9c8a0'))
    # couch
    c = empty('Couch', (0, 1.32, 0)); R['couch'] = c; o1 = mat('CouchA', '#e0662a', LP.pix_noise('cs', 16, .86, 1), 3.0); o2 = mat('CouchB', '#c4511f', LP.pix_noise('cs', 16, .86, 1), 3.0)
    box('CoBase', (1.9, .8, .28), (0, .02, .2), o2, c)
    for x in (-.46, .46): loft(f'CoCush{x}', [(0, .44, .38), (.03, .455, .4), (.13, .455, .4), (.17, .42, .36)], o1, c, (x, -.03, .32), seg=4, rot=(0, 0, 0)).scale = (1.42 * .72, 1.42 * .72, 1)
    for i, x in enumerate((-.46, .46)): b = box(f'CoBack{i}', (.9, .24, .62), (x, .33, .74), o1, c, (rad(-10), 0, 0)); bv(b, .06)
    for s in (1, -1): b = box(f'CoArm{s}', (.26, .86, .4), (s * 1.02, 0, .44), o2, c); bv(b, .05); cyl(f'CoRoll{s}', .15, .15, .87, (s * 1.02, 0, .64), o1, 8, c, (rad(90), 0, 0))
    for x in (-.85, .85): box(f'CoLeg{x}', (.08, .08, .08), (x, -.3, .04), base, c)
    if table:
        t = empty('Table', (0, .02, 0)); R['table'] = t; b = box('TabTop', (1.25, .6, .06), (0, 0, .40), wood, t); bv(b, .02)
        for x in (-.55, .55):
            for y in (-.23, .23): cyl(f'TabLeg{x}{y}', .025, .035, .38, (x, y, .19), base, 6, t)
    # TV wall
    st = mat('Stand', '#6e3a1e', LP.pix_planks('pan', 16, 4, 5), 2.0); bv(box('Stand', (2.5, .5, .44), (0, -1.95, .33), st), .02)
    for x in (-.8, 0, .8): box(f'StandD{x}', (.74, .02, .34), (x, -1.695, .33), wood); ball(f'StandK{x}', .02, (x, -1.675, .33), mat('Brass', '#ffcf4a', rough=.3, metal=.4), seg=6, ring=4)
    for x in (-1.1, 1.1): box(f'StandL{x}', (.07, .3, .12), (x, -1.95, .06), base)
    tk = mat('TVk', '#17181d', rough=.35, spec=.5); bv(box('TVBody', (1.5, .07, .9), (0, -2.05, 1.13), tk), .02); box('TVNeck', (.2, .1, .15), (0, -2.05, .62), tk); box('TVFoot', (.6, .26, .03), (0, -2.0, .565), tk)
    R['tv'] = screen('TVScreen', 1.42, .82, (0, -2.008, 1.13)); con = empty('Console', CONSOLE); R['console'] = con
    bv(box('ConB', (.2, .24, .34), (0, 0, .17), mat('ConK', '#1d1f25', rough=.4, spec=.5), con), .012); R['console_ring'] = cyl('ConRing', .05, .05, .008, (0, .122, .24), glow('ConG', '#45ff7d', 5), 10, con, (rad(90), 0, 0)); cyl('ConRingI', .036, .036, .012, (0, .122, .24), mat('ConK', '#1d1f25'), 10, con, (rad(90), 0, 0))
    r, rm = router(); r.location = ROUTER; r.rotation_euler = (0, 0, math.pi); R['router'], R['router_mat'] = r, rm
    # lamp, clock, fish, plant
    cyl('LampF', .16, .13, .04, (2.2, 1.5, .02), base, 8); cyl('LampP', .018, .018, 1.6, (2.2, 1.5, .8), mat('Brass', '#ffcf4a', rough=.3, metal=.4), 6); cyl('LampS', .26, .15, .32, (2.2, 1.5, 1.72), glow('Shade', '#ffb04d', 1.5 if view == 'evening' else .05), 9); bpy.data.objects['LampS'].visible_shadow = False
    if clock_on: k = wall_clock('Clock', None, CLOCK, .23, hour); R['clock'] = k
    if fish_on: R['fish'] = fish('Fish'); R['fish']['root'].location = FISH
    p = empty('Plant', (-2.3, 1.55, 0)); loft('Pot', [(0, .13, .13), (.26, .19, .19), (.3, .2, .2)], mat('Pot', '#efe0c0'), p, seg=8); Rn = random.Random(2); lf = mat('Leaf', '#3fa04e', LP.pix_noise('lf', 8, .75, 1), 6)
    for i in range(13):
        a = i * 2.4; L = Rn.uniform(.45, .85); b = empty(f'Lf{i}', (0, 0, .28), p, (rad(Rn.uniform(12, 48)), 0, a)); poly(f'LfM{i}', [(0, 0, 0), (.07, .0, L * .5), (0, -.05, L), (-.07, 0, L * .5), (0, .03, L * .5)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], lf, b)
    if 'back' not in hide: outside_back(); moon_face()
    return R

def bv(o, w):
    m = o.modifiers.new('b', 'BEVEL'); m.width = w; m.segments = 1; return o

def screen(name, w, h, loc, col='#0f3d22', e=1.0):
    """TV screen facing +Y: a glow plane; put content on it with things parented 1-2 cm in front (+Y)."""
    o = box(name, (w, .01, h), (0, 0, 0), glow(name + 'M', col, e)); o.location = loc; return o

def update_screen(tv, num='97', pct=.03):
    """Dark-green update page: a spinner of dots, the big number, a hopeless progress bar. Returns (bar pivot, spinner pivot)."""
    r = empty('Upd', (0, .012, 0), tv); g = glow('UpdG', '#63ff96', 3); n = LP.number('UpdN', num, .40, (0, 0, .06), glow('UpdW', '#ffffff', 2.6), r, (rad(90), 0, math.pi))
    box('UpdBack', (1.1, .004, .06), (0, 0, -.25), glow('UpdD', '#1c6b3c', 1), r); bar = empty('UpdBar', (.55, .005, -.25), r); box('UpdFill', (1.1, .006, .06), (-.55, 0, 0), g, bar); bar.scale = (pct, 1, 1)
    sp = empty('UpdSpin', (-.55, 0, .29), r)
    for i in range(8): a = i * math.pi / 4; box(f'UpdDot{i}', (.022, .006, .022), (.055 * math.cos(a), 0, .055 * math.sin(a)), glow(f'UpdS{i}', '#63ff96', .3 + .4 * i), sp)
    return bar, sp

def wall_clock(name, parent, loc, r, hm):
    """Red wall clock, faces -Y. dict(root, h, m) hand pivots (rotate about Y, clockwise = +)."""
    e = empty(name, loc, parent); cyl(name + '_rim', r, r, .06, (0, 0, 0), mat('ClkR', '#ffb52e', rough=.4), 14, e, (rad(90), 0, 0)); cyl(name + '_f', r * .86, r * .86, .02, (0, -.025, 0), mat('ClkF', '#fff6de', floor=.12), 14, e, (rad(90), 0, 0)); ink = mat('Ink', '#2a1210')
    for i in range(12): a = i * math.pi / 6; box(f'{name}_t{i}', (r * .05, .006, r * (.17 if i % 3 == 0 else .09)), (r * .7 * math.sin(a), -.038, r * .7 * math.cos(a)), ink, e, (0, a, 0))
    d = dict(root=e); h, m = hm
    for k, L, w, a in (('h', .42, .09, (h % 12 + m / 60) * 30), ('m', .64, .06, m * 6)): p = empty(f'{name}_{k}', (0, -.045, 0), e, (0, rad(a), 0)); box(f'{name}_{k}m', (w * r, .008, L * r), (0, 0, L * r / 2), ink, p); d[k] = p
    cyl(name + '_pin', r * .07, r * .07, .02, (0, -.05, 0), mat('ClkP', '#d63a28'), 8, e, (rad(90), 0, 0)); return d

def outside_back():
    box('OutG', (60, 40, .1), (0, 25, -.4), mat('OutGrass', '#7aa83c', LP.pix_noise('og', 16, .8, 1), .5))
    for i, (x, y, w, h, c) in enumerate([(-9, 17, 4.5, 3, '#e8c890'), (-2.5, 20, 5, 3.2, '#d98a6a'), (4, 18, 4.5, 3, '#9ab8c0')]):
        box(f'OutH{i}', (w, 4, h), (x, y, h / 2 - .4), mat(f'OutHM{i}', c)); LP.prism(f'OutR{i}', w, 4, 1.6, (x, y, h - .4), mat('OutRoof', '#7a3a34'), ridge='x', over=.3)
    for i, (x, y) in enumerate([(-6, 12), (-3.6, 14), (1, 13)]): cyl(f'OutT{i}', .15, .1, 1.4, (x, y, .3), mat('Trunk', '#6a4028'), 5); ball(f'OutTc{i}', 1.0, (x, y, 1.9), mat('Tree', '#4f8a3a', LP.pix_noise('tr', 8, .75, 1), 1.0), ico=True)

def cam_path(cam, F, path, focus=None):
    """Camera from path(u) -> (loc, look, roll), u = 0..1 over the shot, keyed every 2 frames; focus(u) -> point (optional)."""
    for f in list(range(1, F + 2, 2)) + [F + 1]:
        loc, look, roll = path((f - 1) / F); cam.location = V(loc); T.aim(cam, V(look)); e = (cam.rotation_euler.to_matrix() @ Matrix.Rotation(rad(roll), 3, 'Z')).to_euler('XYZ', cam_path.e if f > 1 else cam.rotation_euler)
        cam.rotation_euler = e; cam_path.e = e.copy(); cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
        if focus: cam.data.dof.focus_distance = (V(focus((f - 1) / F)) - V(loc)).length; cam.data.dof.keyframe_insert('focus_distance', frame=f)

_CUTS = []
def cuts(*pairs):
    """Hard cuts inside one shot: cuts((1, camA), (20, camB), ...) = camera from that WHOLE key frame on. Everything keyed at the frame before a cut holds
    until the cut (no smear), so key all actors on every frame and simply jump them at the cut."""
    s = bpy.context.scene; _CUTS[:] = [int(f) for f, _ in pairs if f > 1]; s.camera = pairs[0][1]
    for f, c in pairs: m = s.timeline_markers.new(f'cut{int(f)}', frame=int(f)); m.camera = c

def _hold_cuts():
    for a in bpy.data.actions:
        for fc in LP.fcurves(a):
            for k in fc.keyframe_points:
                if any(c - 1.01 <= k.co.x < c - .01 for c in _CUTS): k.interpolation = 'CONSTANT'

def lerp(a, b, u): return tuple(x + (y - x) * u for x, y in zip(a, b)) if isinstance(a, (tuple, list, Vector)) else a + (b - a) * u
def ease(u, a=0.0, b=1.0):
    """Smoothstep of u between a and b, 0..1."""
    q = max(0, min(1, (u - a) / (b - a))); return q * q * (3 - 2 * q)

def finish():
    LP.finish()
    for m in bpy.data.materials:                     # wallpaper eyes snap, never cross-fade
        ad = m.node_tree and m.node_tree.animation_data
        if ad and ad.action:
            for fc in LP.fcurves(ad.action):
                if 'gz_' in fc.data_path:
                    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

def begin(script):
    """(F, at) of shotNN.py from shots.json: F = last key frame, at(t) = key frame of voice second t."""
    import json
    s = json.load(open(os.path.join(HERE, '..', 'shots.json')))[int(os.path.basename(script)[4:6]) - 1]
    return round(s['len'] * 12), lambda t: 1 + (t - s['cut_in']) * 12

def args():
    """(mode, pct, spp) from the command line."""
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    return a[0] if a else 'a', int(a[1]) if len(a) > 1 else 40, int(a[2]) if len(a) > 2 else 10

def run(script, F, abc=None):
    """Last line of every shot. Modes: a|b|c = named stills, <frame> = one still, 1,8,15 = contact sheet of those frames (one process), anim."""
    mode = args()[0]; s = bpy.context.scene; nn = os.path.basename(script)[4:6]; D = os.path.join(HERE, '..', 'renders'); key = dict(zip('abc', abc or (1, F // 2, F)))
    finish(); _hold_cuts()
    for k, m in LP._M.items():                       # the faint self-light of plain materials is not a lamp: a good third faster
        if k[0] == 'm': m.cycles.emission_sampling = 'NONE'
    if mode == 'anim':
        for m in s.timeline_markers: m.frame = 2 * m.frame if m.frame > 1 else 1      # keys are stretched x2 by render_anim, markers are not
        return T.render_anim(os.path.join(D, 'tmp', 'shot' + nn))
    c = s.cycles; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.caustics_reflective = c.caustics_refractive = False      # same light paths as render_anim
    s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('RTHREADS', '2')); os.makedirs(os.path.join(D, 'tmp'), exist_ok=True)
    s.render.use_persistent_data = True; fs = [key.get(x) or float(x) for x in mode.split(',')]; out = []
    for f in fs:
        s.frame_set(int(f), subframe=f - int(f)); p = os.path.abspath(os.path.join(D, f'shot{nn}-{mode}.jpg' if mode in key else f'tmp/shot{nn}-f{f:05.1f}.jpg')); T.render(p); out.append(p)
    if len(out) > 1:
        from PIL import Image
        im = [Image.open(p) for p in out]; w, h = im[0].size; n = min(6, len(im)); S = Image.new('RGB', (w * n, h * -(-len(im) // n)))
        for i, x in enumerate(im): S.paste(x, (w * (i % n), h * (i // n)))
        p = os.path.abspath(os.path.join(D, f'tmp/sheet{nn}.jpg')); S.save(p, quality=90)
    print('wrote', p)
def camera(loc, look, lens=30, focus=None, fstop=2.0, roll=0):
    """roll = dutch tilt in degrees (the house is never level: 4-9)."""
    c = LP.camera(loc, look, lens); c.rotation_euler = (c.rotation_euler.to_matrix() @ Matrix.Rotation(rad(roll), 3, 'Z')).to_euler()
    if focus is not None: c.data.dof.use_dof = True; c.data.dof.aperture_fstop = fstop; c.data.dof.focus_distance = (V(focus) - V(loc)).length
    return c
