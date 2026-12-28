"""PIGEON 02 shared set (barbershop, gutter with the nest, street at night). Everything is a function of t (seconds inside the shot): no keyframes.
  import world as W; from world import *
  def draw(t): ...   def cam(t): aim(loc, at, lens, focus, fstop)
  W.run(NN, draw, cam, place='shop'|'roof'|'roofnight'|'street', props=lambda: ...)
Command line: shotNN.py -- still 40 8 0.1,1.2,2.4  |  shotNN.py -- anim 75 16      (see ../../pigeon-01/blender/world.py, whose helpers all live here too:
  wave snap pop blend blink ease · at rod model aim · Fig person bird phone · foot step). The kits of pigeon-01 import fine: kit_q1 (feather, on_screen), kit_q2 (grip, glow, bird3), kit_q4 (gutter, chick, burst), kit_q6 (feathers).
People: person(who, x, y, h, ..., mid=, over=, style=)  mid(F, r) draws between body and front arm (apron, cape), over(F, r) on top of all. r['body'] = hip frame (figure units, y down, shoulders y -30), r['head'] = head frame.
  barber() unc() client() afro() boy() kid() towel() = ready looks · SIT = pose of a man in the chair · hand(...) = arm IK to a world point."""
import os, sys
_P1 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../pigeon-01/blender'); sys.path.append(_P1)
exec(compile(open(os.path.join(_P1, 'world.py')).read(), 'world_p1', 'exec'), globals())
import lp2d
# ---------------------------------------------------------------- places
PLACE.clear(); PLACE.update(
 shop=dict(hdri='comfy_cafe_8k', yaw=200, sun=(1.5, 62, -38), strength=1.0, ground=.75, fade=(5, 9)),
 roof=dict(hdri='urban_street_01_8k', yaw=240, sun=(4.0, 40, -50), strength=1.6, ground=.7),
 roofnight=dict(hdri='cobblestone_street_night_8k', yaw=270, sun=(.5, 45, -40), strength=1.6, ground=.7),
 street=dict(hdri='cobblestone_street_night_8k', yaw=290, sun=(.35, 50, -40), strength=1.1, ground=.7))
_run, _world = run, Q.world
def lamp(name, loc, at_, watt, size=.6, col=(1, .86, .68)):
    """soft area lamp that looks at a point"""
    d = bpy.data.lights.new(name, 'AREA'); d.energy = watt; d.size = size; d.color = col; o = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = (Q.Vector(at_) - Q.Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def _lit(hdri, *a, **k):
    W_YAW = a[0] if a else k.get('yaw', 0); s = _world(hdri, *a, **k); l = bpy.data.lights['sun']
    if hdri.startswith('comfy'):                                           # paint out the exit sign of the photo: inside a small circle show the wall next to it
        N, L = s.world.node_tree.nodes, s.world.node_tree.links; tc = next(n for n in N if n.type == 'TEX_COORD'); mp = next(n for n in N if n.type == 'MAPPING'); q = Q.Matrix.Rotation(math.radians(200 - W_YAW), 3, 'Z')
        D = N.new('ShaderNodeVectorMath'); D.operation = 'DISTANCE'; D.inputs[1].default_value = q @ Q.Vector((0.0232, 0.9643, 0.2638)); lt = N.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = .024; sc = N.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; sc.inputs[0].default_value = q @ Q.Vector((0.0499, -0.0011, -0.0052)); ad = N.new('ShaderNodeVectorMath')
        L.new(tc.outputs['Generated'], D.inputs[0]); L.new(D.outputs['Value'], lt.inputs[0]); L.new(lt.outputs[0], sc.inputs['Scale']); L.new(tc.outputs['Generated'], ad.inputs[0]); L.new(sc.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], mp.inputs[0])
        l.angle = .35; l.color = (1, .95, .88); lamp('key', (-1.2, 1.2, 3.0), (CHAIR[0], CHAIR[1], 1.2), 55, 1.0, (1, .93, .82))
    if 'night' in hdri: l.angle = .1; l.color = (.55, .66, 1)
    return s
Q.world = _lit
def run(nn, draw, cam, place='shop', **k): _run(nn, draw, cam, place=place, **k)
# ---------------------------------------------------------------- solid props
def mat(name, col, rough=.5, metal=0, emit=0):
    n = f'{name}{col}{emit}'; m = bpy.data.materials.get(n)
    if m: return m
    m = bpy.data.materials.new(n); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; c = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in rgb(col)]
    p.inputs['Base Color'].default_value = (*c, 1); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    if emit: p.inputs['Emission Color'].default_value = (*c, 1); p.inputs['Emission Strength'].default_value = emit
    return m
def box(name, loc, size, col, rot=(0, 0, 0), bev=.02, rough=.5, metal=0, emit=0):
    """bevelled box, loc = middle, rot in degrees"""
    x, y, z = (v / 2 for v in size); me = bpy.data.meshes.new(name); me.from_pydata([(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = [math.radians(v) for v in rot]; me.materials.append(mat(name, col, rough, metal, emit))
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 2
    return o
def cyl(name, loc, r, h, col, rot=(0, 0, 0), n=20, rough=.3, metal=0, r2=None):
    bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=r, radius2=r if r2 is None else r2, depth=h, location=loc, rotation=[math.radians(v) for v in rot]); o = bpy.context.object; o.name = name; o.data.materials.append(mat(name, col, rough, metal)); return o
CHAIR = (.42, 3.35)                                                     # middle of the seat; the client faces right (+x)
def chair(x=None, y=None, back=14, col='#b3202c'):
    """barber chair. back = degrees the backrest leans (14 upright, 62 laid flat). Seat top z .66"""
    x = CHAIR[0] if x is None else x; y = CHAIR[1] if y is None else y; C = dict(col='#c9ced6', rough=.18, metal=1)
    cyl('ch_base', (x, y, .03), .33, .06, n=32, **C); cyl('ch_col', (x, y, .28), .065, .46, **C); box('ch_seat', (x + .02, y, .58), (.56, .54, .17), col, bev=.05, rough=.35); box('ch_pan', (x + .02, y, .475), (.5, .48, .05), **C)
    a = math.radians(back); px, pz = x - .25, .60; u = (-math.sin(a), math.cos(a)); P = lambda d, o=0: (px + u[0] * d - u[1] * o, y, pz + u[1] * d + u[0] * o)
    box('ch_back', P(.33, .05), (.13, .52, .60), col, (0, -back, 0), .05, .35); box('ch_head', P(.75, .05), (.10, .27, .17), col, (0, -back, 0), .04, .35); rod2('ch_neck', P(.55, .05), P(.72, .05), .014)
    for s in (1, -1):
        yy = y + s * .30; box('ch_arm', (x - .02, yy, .84), (.42, .07, .055), '#2a2226', bev=.02); rod2('ch_p1', (x + .14, yy, .58), (x + .14, yy, .82), .016); rod2('ch_p2', (x - .16, yy, .58), (x - .16, yy, .82), .016)
    rod2('ch_f1', (x + .27, y - .14, .48), (x + .56, y - .14, .20), .016); rod2('ch_f2', (x + .27, y + .14, .48), (x + .56, y + .14, .20), .016); box('ch_foot', (x + .56, y, .19), (.24, .40, .035), rot=(0, 12, 0), bev=.01, **C)
def rod2(name, a, b, r, col='#c9ced6'): o = Q.rod(name, a, b, r, (.6, .62, .66)); o.data.materials.clear(); o.data.materials.append(mat('chrome', col, .18, 1)); return o
def counter(x=.55, y=4.55, w=2.6):
    """long shelf with mirrors, bulbs and bottles, behind the chair"""
    box('ct_top', (x, y, .92), (w, .46, .06), '#7a4a2c', rough=.35); box('ct_body', (x, y + .06, .47), (w - .08, .36, .84), '#1f3b46', rough=.55)
    for j in range(4): box('ct_door', (x - w / 2 + w * (j + .5) / 4, y - .13, .47), (w / 4 - .05, .03, .74), '#2b5563', rough=.5); box('ct_knob', (x - w / 2 + w * (j + .5) / 4 + .2, y - .155, .62), (.03, .03, .12), '#d9b04a', rough=.25, metal=1, bev=.008)
    for j in (-1, 1):
        mx = x + j * w * .25; box('mi_frame', (mx, y + .2, 1.62), (.94, .05, 1.16), '#e8b23a', rough=.4, bev=.03); box('mi_glass', (mx, y + .17, 1.62), (.82, .02, 1.04), '#dfe8ee', rough=.03, metal=1, bev=0)
    rr = np.random.RandomState(3); cs = '#29b6c9 #ff5a3c #f4c430 #7d47cf #35b26b #f2efe8 #ff3d8b'.split()
    for j in range(15): h = rr.uniform(.12, .24); r = rr.uniform(.026, .042); bx = x - w / 2 + .14 + (w - .28) * j / 14; by = y + rr.uniform(-.1, .1); cyl('bo%d' % (j % 7), (bx, by, .95 + h / 2), r, h, cs[j % 7], n=12); cyl('bocap', (bx, by, .95 + h + .02), r * .5, .05, '#1c1a20', n=10)
def sill(y=1.18, z=.86, w=3.0, post=None):
    """window sill in front (the pigeon's seat), post = x of an upright window frame, or None"""
    box('sill', (0, y, z - .035), (w, .34, .07), '#e9e2d2', rough=.6, bev=.015); box('sill2', (0, y - .02, z - .60), (w, .26, 1.06), '#a5503a', rough=.85, bev=.01)
    if post is not None: box('post', (post, y, z + 1.2), (.09, .12, 2.4), '#e9e2d2', rough=.6, bev=.015)
def pole(x, y, z, t, h=.75, r=.085, speed=.5):
    """turning red, white and blue pole (rebuild every frame inside draw); z = its foot"""
    n, m = 28, 48; V = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), h * j / m) for j in range(m + 1) for i in range(n)]; f, c = [], []; C = [(.75, .03, .04), (.9, .9, .88), (.03, .09, .5), (.9, .9, .88)]
    for j in range(m):
        for i in range(n): a, b = j * n + i, j * n + (i + 1) % n; f.append((a, b, b + n, a + n)); c += [(*C[int(((i / n + j / m * 1.9 - t * speed) % 1) * 4) % 4], 1)] * 4
    me = bpy.data.meshes.new('pole'); me.from_pydata(V, [], f); me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', np.array(c, 'f').ravel()); me.materials.append(Q.paint()); o = bpy.data.objects.new('pole', me); bpy.context.scene.collection.objects.link(o); o.location = (x, y, z)
    for k, q in ((-.03, 1.25), (h + .03, 1.25)): cyl('pcap', (x, y, z + k), r * q, .08, '#c9ced6', rough=.18, metal=1)
    cyl('pball', (x, y, z + h + .1), r * .9, .09, '#c9ced6', rough=.18, metal=1, r2=r * .3)
def shop(back=14, post=None, sill_=True, chair_=True):
    """props=lambda: shop() ... the whole barbershop"""
    counter()
    if chair_: chair(back=back)
    if sill_: sill(post=post)
# ---------------------------------------------------------------- people
FK.STYLE['kid'] = dict(hs=1.62, tw=1.0, th=.92, ls=1.0, lw=1.0, aw=.95, face=1)
FK.HAIR.update(
 afro=[(-5.4, -3.6), (-11, -6), (-14.4, -12), (-14, -20), (-9.6, -26.6), (-2, -29.6), (6, -28.6), (11.6, -23.6), (12, -17.4), (8.4, -13.2), (5.6, -13.4), (2, -13), (-.6, -11.6), (-1.8, -8), (-2.6, -4.6)],
 buzz=[(-4.4, -4.4), (-6, -9), (-6, -13.2), (-3, -16.4), (2.6, -16.6), (6.4, -14.4), (6.7, -11.8), (4.6, -13), (1.2, -12.6), (-.4, -10), (-1.6, -7), (-2.6, -4.6)])
FK.WHO.update(
 barber=dict(skin='#6e4430', top='#ff5a1f', leg='#23263a', shoe='#ffffff', trim='#ff5a1f', hair='#1a1415', cut='buzz', wide=1.2, beard=1, eye='#4a2f1c', fit=1, print='flame', chain='#ffd24a'),
 unc=dict(skin='#84563c', top='#7d2fd0', leg='#3a2a5c', shoe='#f4efe2', trim='#ffcf24', hair='#c9c9cf', cut='none', wide=1.04, beard=2, old=1, eye='#4a2f1c', fit=1, print='web', chain='#ffd24a', legprint='star', ink='#ffcf24'),
 client=dict(skin='#a46c49', top='#1fae6a', leg='#2c3e78', shoe='#ffffff', trim='#1fae6a', hair='#241a1c', cut='none', wide=1.06, eye='#4a2f1c', fit=1, hood=1, print='moto', legprint='star', ink='#ffffff'),
 boy=dict(skin='#8f5d40', top='#12b5d8', leg='#26252d', shoe='#c8ff3c', trim='#12b5d8', hair='#1a1415', cut='buzz', wide=.92, eye='#4a2f1c', fit=1, hood=1, bud=1, print='web', legprint='flame'),
 kid=dict(skin='#9c6747', top='#ffcf24', leg='#3d6fd0', shoe='#ff3d3d', trim='#ffffff', hair='#1a1415', cut='buzz', wide=.95, eye='#4a2f1c', fit=1, legprint='star', ink='#ffffff'),
 towelman=dict(skin='#7b4e37', top='#e8344e', leg='#22242e', shoe='#ffffff', trim='#e8344e', hair='#1a1415', cut='buzz', wide=1.05, eye='#4a2f1c', fit=1, hood=1, print='flame'),
 afro=dict(skin='#936043', top='#ff3d8b', leg='#ede7da', shoe='#3b46f0', trim='#ffcf24', hair='#1c1517', cut='afro', wide=1.0, eye='#4a2f1c', fit=1, hood=1, print='web', legprint='star', ink='#ff3d8b'),
 waiter1=dict(skin='#c58c68', top='#2f6df0', leg='#d8c9a8', shoe='#ffffff', trim='#2f6df0', hair='#3a2620', cut='crop', wide=1.1, eye='#5b8f4e', fit=1, hood=1, print='flame'),
 waiter2=dict(skin='#744a34', top='#c8ff3c', leg='#3a3440', shoe='#ff6a1f', trim='#c8ff3c', hair='#1d1719', cut='claw', wide=.92, eye='#4a2f1c', fit=1, crop=1, rib='#1b1a22', ink='#3a3440', print='moto', legprint='flame'))
def person(who, x, y, h, yaw=0, push=0, extra=None, flip=False, key=None, z=0, over=None, mid=None, style='real', **pose):
    F = Fig(key or who); r = folk(F, 0, 0, who, pose, style, flip)
    if mid: mid(F, r)
    F.push = push; hd = r['hand'](); F.push = 0
    if extra: extra(F, hd)
    if over: over(F, r)
    F.build(key or who, (x, y, z), h, yaw); return hd
def hand(px, pz, x, h, lean=0, bob=0, z=0, wide=1.0, back=False, flip=False, up=False):
    """IK: (shoulder, elbow) degrees that put the palm on world point (px, pz) for person(x, h, lean, bob, z). back = far arm, up = elbow points up. Use: a, e = hand(...); person(..., armF=a, elbF=e)"""
    k = h / 100; g = -1 if flip else 1; q = np.linalg.inv(chain(T(0, -48 + bob), Rot(lean), T((1.5 if back else -.8) * wide, -29.4))) @ [g * (px - x) / k, -(pz - z) / k, 1]
    d = min(31.3, max(3, math.hypot(q[0], q[1]))); th = math.degrees(math.atan2(q[0], q[1])); A = math.degrees(math.acos((14.5 ** 2 + d * d - 17 ** 2) / (29 * d))); B = math.degrees(math.acos((17 ** 2 + d * d - 14.5 ** 2) / (34 * d)))
    return (th + A, A + B) if up else (th - A, -(A + B))
SIT = dict(legF=84, kneeF=76, legB=80, kneeB=72, ankF=8, ankB=8, lean=-9, head=4)      # + bob from sit()
def sit(h, x=None, top=.66): return dict(bob=48 - (top + .085) / (h / 100), **SIT)
def cape(F, r, col='#1f6fe0', c2='#ffffff', stripe=True):
    """barber cape over a sitting man (pass as over=): neck to knees"""
    B = r['body']; f = lambda a, b: mix(mix(col, '#ffffff', .12), mix(col, '#1c1440', .4), min(1, max(0, (b + 32) / 44)))
    F.draw(M('cape' + col, [(-7.4, -31), (0, -34), (5.4, -32.4), (9.6, -24), (15, -13), (27, -8.6), (29.4, -4), (28.6, 5), (18, 3.6), (8, 5.6), (-5, 5), (-10.4, 3), (-11, -14), (-10, -25)], f, puff=8, rings=3, seed=5, jit=.05), B)
    if stripe:
        for j, p in enumerate(([(-10, -20), (-9.6, -23.4), (0, -20.6), (11.6, -21), (13.4, -17.6), (0, -17)], [(-10.8, -8), (-11, -11.6), (2, -8.6), (17.6, -12), (23.6, -9.6), (3, -4.6)])): F.draw(M('cps%d' % j + c2, p, c2, puff=.2, rings=1), B, decal=True)
    F.draw(M('capn', [(-5.4, -31.6), (-4.6, -35.4), (0, -36.2), (4.4, -34.8), (5.4, -31.4), (0, -30)], '#f4f1ea', puff=1.6, rings=2), B)
def apron(F, r):
    B = r['body']; F.draw(M('apr', [(-1.6, -29.4), (5.8, -29.6), (8.6, -14), (10, -2), (10.4, 14), (4, 16), (-5.6, 15), (-6, -4), (-4.6, -14)], lambda a, b: mix('#2c3444', '#171a26', min(1, max(0, (b + 29) / 44))), puff=2.6, rings=2, seed=4), B @ S(1.12, 1))
    F.draw(M('aprp', [(-2.4, -2), (7, -2), (7.4, 7), (-2.6, 7)], '#3c4760', puff=.8, rings=1), B @ S(1.12, 1)); F.draw(M('aprc', [(3.6, -8), (4.6, -8), (4.6, 1), (3.6, 1)], '#ffd24a', puff=.5, rings=1), B @ S(1.12, 1))
def comb_ear(F, r): F.draw(M('cmb', [(-3.4, -.5), (3.4, -.5), (3.4, .6), (-3.4, .6)], '#ffd24a', puff=.5, rings=1), chain(r['head'], T(-.6, -10.2), Rot(-18)))
def clippers(F, H, on=0, r=0):
    """gold clippers in the hand H (hand matrix), teeth away from the arm"""
    m = H @ T(0, .8) @ Rot(r); F.draw(M('clb', [(-1.5, -4), (1.5, -4), (1.8, 1), (1.4, 5), (-1.4, 5), (-1.8, 1)], lambda a, b: mix('#ffe27a', '#b9811c', min(1, max(0, (b + 4) / 9))), puff=1.5, rings=2), m); F.draw(M('clt', [(-1.7, 4.6), (1.7, 4.6), (2, 7), (-2, 7)], '#dfe4ea', puff=.8, rings=1), m @ T(.25 * on, 0))
    for j in range(5): F.draw(M('cln', [(-.2, 6.8), (.2, 6.8), (.12, 8), (-.12, 8)], '#dfe4ea', puff=.3, rings=1), m @ T(-1.5 + .75 * j + .25 * on, 0))
def barber(x, y, yaw=0, tool=True, on=0, tr=0, key='barber', h=1.90, flip=False, extra=None, over=None, **p):
    """Big calm man. tool = gold clippers in the front hand (on = buzz offset, tr = turn them)"""
    ex = extra or ((lambda F, H: clippers(F, H, on, tr)) if tool else None)
    def ov(F, r):
        comb_ear(F, r)
        if over: over(F, r)
    return person('barber', x, y, h, yaw, flip=flip, key=key, mid=apron, extra=ex, over=ov, **p)
def curl(F, m, col='#1a1415', n=15, r0=2.2, w=.5, turns=1.3, key='cu'):
    """one curly hair / tuft: a spiral ribbon, about 2 * r0 * 1.6 units wide"""
    P = []; L = []
    for i in range(n * 2 + 1): a = i / (n * 2); th = 2 * math.pi * turns * a; r = r0 * (1.0 - .72 * a); P.append((r * math.cos(th) - r0 * .2, r * math.sin(th))); 
    import shapely.geometry as sg_; g = sg_.LineString(P).buffer(w, cap_style=2, join_style=1, quad_segs=1).simplify(.05); g = max(getattr(g, 'geoms', [g]), key=lambda q: q.area)
    k = f'{key}{col}{r0}{w}{turns}'
    if k not in FK_c:
        T_ = [];
        for i in range(len(P) - 1):
            (a, b), (c, d) = P[i], P[i + 1]; l = math.hypot(c - a, d - b) or 1; nx, ny = -(d - b) / l * w, (c - a) / l * w; T_ += [[(a + nx, b + ny, 0), (c + nx, d + ny, 0), ((a + c) / 2, (b + d) / 2, w * .3)], [(a - nx, b - ny, 0), (c - nx, d - ny, 0), ((a + c) / 2, (b + d) / 2, w * .3)], [(a + nx, b + ny, 0), (a - nx, b - ny, 0), ((a + c) / 2, (b + d) / 2, w * .3)], [(c + nx, d + ny, 0), (c - nx, d - ny, 0), ((a + c) / 2, (b + d) / 2, w * .3)]]
        FK_c[k] = lp2d.Mesh(np.array(T_, float), np.array([rgb(mix(col, '#ffffff', .08 + .03 * (i % 2)))for i in range(len(T_))]))
    F.draw(FK_c[k], m)
UNC_HAIR = [(-4.6, -9.4, -60, 5.0), (-5.2, -11.2, -48, 5.6), (-4.6, -13, -34, 5.8), (-3.2, -14.6, -22, 6.4), (-1.6, -15.2, -10, 6.8), (0, -15.4, 0, 7.4), (1.5, -15.4, 9, 6.8), (2.9, -15.2, 18, 6.4), (4.1, -14.6, 28, 5.8), (5.1, -13.7, 38, 5.4), (5.9, -12.5, 48, 4.8)]
def unc_hair(gone=(), t=0): 
    """over= for unc: exactly eleven hairs; gone = indexes already cut (0 back .. 10 front)"""
    def f(F, r):
        for j, (a, b, an, l) in enumerate(UNC_HAIR): F.draw(M('uh%.1f' % l, [(-.17, .8), (-.2, -l * .5), (.1, -l), (.2, -l * .5), (.17, .8)], '#f6f6fa', puff=.25, rings=1), chain(r['head'], T(a, b), Rot(an + 5 * wave(t, .8, j * .13)), S(.01 if j in gone else 1)))
    return f
def bolt(F, r):
    """over= for the boy: lightning bolt cut in the side of his hair"""
    F.draw(M('bolt', [(-1.6, -15.6), (.9, -15.9), (-.7, -12.9), (1.2, -13.1), (-3.6, -7.2), (-2.1, -11.2), (-4, -10.9)], '#f3c59c', puff=.25, rings=1), chain(r['head'], T(-1.1, .2)), decal=True)
def towel(F, r):
    """over= : hot white towel round the whole face"""
    F.draw(M('tow', [(-6.4, -3), (-7.4, -9), (-5.6, -14), (0, -17), (6.6, -15), (9.4, -10), (9.6, -5), (7.6, .6), (2, 3.4), (-3.6, 2)], lambda a, b: mix('#ffffff', '#b9c3d6', min(1, max(0, (b + 16) / 20))), puff=5, rings=3, seed=6, jit=.08), r['head'])
    for j, p in enumerate(([(-6.8, -5), (9.4, -8.6), (9.4, -7.8), (-6.6, -4)], [(-6.8, -10.4), (8.6, -12.4), (8.8, -11.6), (-6.9, -9.4)], [(-4.4, .6), (8.2, -2.6), (8, -1.9), (-3.8, 1.4)])): F.draw(M('tw%d' % j, p, '#9aa7c0', puff=.1, rings=1), r['head'], decal=True)
def clip_off(F, r): pass
# ---------------------------------------------------------------- birds
import kit_q1 as P1
from kit_q1 import on_screen, feather
def hero(x, y, z, s=.42, yaw=0, turn=1.0, tilt=0, key='pigeon', cast=(1, 1, 1), flip=False, over=None, jaw=True, **pose):
    """the pigeon with a head that turns (turn 1 ahead, 0 at us, -1 over his shoulder). Feet at (x, y, z)."""
    if key not in PRIMED: PRIMED.add(key); _pigeon(Fig(key), 0, 0, 1, lid=.95)
    pose['lid'] = max(.05, min(.95, pose.get('lid', .32))); F = P1.Bird(key, cast); F.turn = turn; F.jaw = jaw; F.px = (chain(S(-1, 1) if flip else np.eye(3), T(0, -26 + pose.get('bob', 0)), Rot(pose.get('rot', 0)), T(24, -48), Rot(pose.get('head', 0) * .35)) @ np.array([3, -44, 1.0]))[0]
    _pigeon(F, 0, 0, 1, flip=flip, **pose)
    if over: over(F)
    return F.build(key, (x, y, z), s, yaw, tilt=tilt)
DC = (1.22, .92, .86)
def bonnet(F, curls=0, col='#ff4f9a'):
    H = F.head; f = lambda a, b: mix(mix(col, '#ffffff', .22), mix(col, '#4a1040', .42), min(1, max(0, (b + 84) / 42)))
    F.draw(M('dbo', [(6, -66), (3, -56), (-3, -47), (-10, -41), (-19, -40), (-27, -47), (-31, -58), (-28, -71), (-19, -80), (-7, -83), (4, -78), (9, -71)], f, puff=13, rings=3, seed=6, jit=.06), H)
    F.draw(M('dbb', [(7, -76), (10, -71), (2, -64), (-4, -52), (-9, -41), (-14, -42), (-9, -53), (-4, -65), (2, -74)], '#ffd23c', puff=3.4, rings=2, seed=3), H)                  # gold band
    for a, b in ((-20, -66), (-13, -56), (-22, -52), (-8, -72)): F.draw(M('dbd', [(2 * math.cos(q * 1.047), 2 * math.sin(q * 1.047)) for q in range(6)], '#ffe9f3', puff=.2, rings=1), H @ T(a, b), decal=True)
    for a, r in ((12.6, 52), (9.4, 26), (5.2, 4)): F.draw(M('dla', [(-1.1, 0), (0, -7), (1.1, 0)], '#17121e', puff=.7, rings=1), chain(H, T(a, -64.5 - (2 if a < 12 else 0)), Rot(r)))      # lashes
    F.draw(M('dho', [(5.2 * math.cos(q * .5236), 6 * math.sin(q * .5236)) for q in range(12)] , '#ffcf3a', puff=1.2, rings=1), H @ T(-1, -36)); F.draw(M('dhi', [(3.3 * math.cos(q * .5236), 4 * math.sin(q * .5236)) for q in range(12)], '#2f8f86', puff=.3, rings=1), H @ T(-1, -36.4))
    if curls: curl(F, H @ T(32, -44) @ S(1.0), '#1a1415', r0=6.5, w=1.3, turns=1.8)
def denise(x, y, z, s=.40, key='denise', curls=0, **k):
    """his wife: rosy brown, pink bonnet, gold hoop, lashes. curls=1: a black curl in her beak"""
    return hero(x, y, z, s, key=key + str(curls), cast=DC, over=lambda F: bonnet(F, curls), **k)
def hairnest(x, y, z, k=.62, front=0, seed=5, grey=5):
    """the nest: a bowl of dark curly hair. Draw front=0, then the birds, then front=1. k = metres per 100 units, bowl about 66 units wide; z = rim height"""
    F = Fig('hnest%d' % front); rr = np.random.RandomState(seed + front); r0 = (33, 14); C = '#1a1415 #241a1c #2e2022 #150f12 #3a2826'.split()
    P = [(-r0[0], -9), (-r0[0] * .5, -10.5), (r0[0] * .5, -10.5), (r0[0], -9), (r0[0] * .84, 6), (r0[0] * .4, 13), (-r0[0] * .4, 13), (-r0[0] * .84, 6)]
    F.draw(M('hb%d' % front, P if front else [(a, b * .5 - 6) for a, b in P], '#1c1517' if front else '#120d10', puff=7 if front else 2, rings=3))
    n = 90 if front else 34
    for j in range(n):
        a = rr.uniform(-1, 1); b = rr.uniform(0, 1); w = math.sqrt(1 - (b * .62) ** 2); xx = a * r0[0] * .96 * w; yy = (-10 + 22 * b) if front else rr.uniform(-16, -9); g = front and j % (n // grey) == 3
        curl(F, chain(T(xx, yy), Rot(rr.uniform(0, 360))), '#c9c9cf' if g else C[j % 5], r0=3.6 if g else (2.4, 3.2, 4.0)[j % 3], w=.38 if g else .62, turns=1.15 if g else 1.5)
    return F.build('hnest%d' % front, (x, y, z), k)
import kit_q4 as P4
FK_c['wall'] = mesh([(-1, 14), (1, 14), (1, 15), (-1, 15)], '#5c6f78', puff=.1, rings=1)
def brick(name, loc, size, a='#9c4a33', b='#7e3826', grout='#b9a48e'):
    """brick wall block, bricks of real size"""
    o = box(name, loc, size, a, bev=0); m = bpy.data.materials.get('brick' + a) or bpy.data.materials.new('brick' + a); o.data.materials.clear(); o.data.materials.append(m)
    if not m.use_nodes or 'BT' not in m.node_tree.nodes:
        m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; t = N.new('ShaderNodeTexBrick'); t.name = 'BT'; g = N.new('ShaderNodeNewGeometry'); x = N.new('ShaderNodeMapping'); x.inputs['Rotation'].default_value[0] = math.radians(-90); L.new(g.outputs['Position'], x.inputs[0]); L.new(x.outputs[0], t.inputs['Vector']); t.inputs['Scale'].default_value = 1
        for k, c in (('Color1', a), ('Color2', b), ('Mortar', grout)): t.inputs[k].default_value = (*[v ** 2.2 for v in rgb(c)], 1)
        t.inputs['Brick Width'].default_value = .22; t.inputs['Row Height'].default_value = .075; t.inputs['Mortar Size'].default_value = .006; L.new(t.outputs[0], N['Principled BSDF'].inputs['Base Color']); N['Principled BSDF'].inputs['Roughness'].default_value = .85
    return o
GUT = (0, 1.5, 1.35)
def roost():
    """props=roost: tiles, gutter and brick wall over the shop. Gutter lip at y 1.36-1.5, z 1.35; feet of a bird on it at z 1.36, y 1.40; hairnest(0, 1.42, 1.42, .75, 0) .. birds .. hairnest(0, 1.34, 1.42, .75, 1)"""
    P4.gutter(*GUT, .62); brick('wall', (0, 1.62, .35), (6, .2, 1.85))
