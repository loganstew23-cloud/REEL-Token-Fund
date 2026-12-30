"""PIGEON 07 helpers of builder r2 (shots 08 to 13)"""
from world import *
import world as _w; _extra = _w.extra
def extra(F, who, o):
    """extra() of props7, but the earrings hang on the ear lobes (there they float 3 cm beside the head)"""
    H = o['head']
    if who == 'boss': suit(F, o['torso'], fork=0, shirt='#fff4c8', tie='#ffd24a', lapel='#d62a70'); glasses(F, H, '#ffffff'); [F.blob(ap(H, (.1, 7.9 * s, -3.7)), (1.9, 1.7, 1.9), GOLD, 2, .02, mat='horn') for s in (1, -1)]
    elif who == 'water': [ring(F, (.1, 7.5 * s, -6.2), 3.4, .5, GOLD, 'y', H) for s in (1, -1)]
    else: _extra(F, who, o)
_w.extra = extra
def fly(p, v, dt, g=520, floor_=0):
    """thrown thing: start p, speed v (cm/s), dt s after the throw; stays where it lands (z = floor_)"""
    p, v = A3(p), A3(v); T = (v[2] + math.sqrt(max(0, v[2] ** 2 + 2 * g * max(0, p[2] - floor_)))) / g; u = min(dt, T); q = p + v * u - [0, 0, .5 * g * u * u]; q[2] = max(q[2], floor_); return q, u
def key_(F, p, a=(0, 0, 0), k=1.0, i=0): bx(F, (0, 0, 0), (3.5 * k, 3.4 * k, 2.2 * k), ('#ffffff', '#cfd4e0', '#ffc52e')[2 if i % 7 == 3 else i % 2], Tr(*p) @ Rz(a[0]) @ Ry(a[1]) @ Rx(a[2]), seed=1)
def held(F, M, f):
    """draws f(F) in the frame M (cm)"""
    m = F.M; F.M = m @ M; f(F); F.M = m
def cookie(F, p, r=5, a=(0, 0, 0), i=0, bite=0):
    """fat cookie with chocolate chips"""
    M = Tr(*p) @ Rz(a[0]) @ Ry(a[1]) @ Rx(a[2]); F.blob((0, 0, 0), (r, r, 1.7), ('#d99a4a', '#e0a85a', '#c98a40')[i % 3], 2, .09, M, seed=i)
    for j in range(6): b = 2.4 * j + i; q = r * (.25 + .13 * j); F.blob((q * math.cos(b), q * math.sin(b), 1.5), (.95, .85, .7), '#3a2014', 1, .1, M, seed=j)
def plate(F, p, r=17, n=9):
    """white plate with a heap of cookies"""
    F.tube([A3(p) + [0, 0, .2], A3(p) + [0, 0, 1.6]], (r * .7, r), '#ffffff', 20, lump=0, mat='horn', ends=False); F.blob(A3(p) + [0, 0, .9], (r * .93, r * .93, .5), '#ffffff', 3, 0, mat='horn')
    for i in range(n): b = 2.4 * i; q = r * .62 * math.sqrt(i / max(1, n)); cookie(F, A3(p) + [q * math.cos(b), q * math.sin(b), 3.2 + 2.2 * max(0, 1.6 - q / 5)], 5, (40 * i, 14 * math.sin(i), 14 * math.cos(2 * i)), i)
def crew(t, seats, n, st=.4, near=2.2, nf=.32, name='s', **kw):
    """people on swivel chairs round the table, (who, x, y, yaw). kw values may be functions of the index"""
    for i, (w, x, y, a) in enumerate(seats):
        c = 1 if abs(a) < 90 else -1; o = {k: v(i) if callable(v) else v for k, v in kw.items()}; sitter(t, w, x, y, a, nf if y < near else st, .2 * i, name=name + str(i), **(dict(lean=6 + 3 * n, hands=((40, 9, 77), (40, -9, 77)), head=(-c * 16, 2 + 15 * n, 0), smile=.4) | o)); put('%sc%d' % (name, i), lambda F: swivel(F, 0, CLOTH[i % 5]), x - .02 * c, y, -.02, a)
def meetroom(yb=5.0, xs=2.4): floor(); back('wall', yb); side(1, xs, y=2.5); side(-1, xs, y=2.5)
def soap():
    """thin see-through skin of a bubble"""
    m = bpy.data.materials.get('soap_r2')
    if m: return m
    m = bpy.data.materials.new('soap_r2'); m.use_fake_user = True; m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; o = N['Material Output']; a = N.new('ShaderNodeBsdfTransparent'); a.inputs[0].default_value = (.86, .95, 1, 1); b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (.62, .86, 1, 1); b.inputs['Roughness'].default_value = .05
    f = N.new('ShaderNodeLayerWeight'); f.inputs[0].default_value = .42; r = N.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = .10; r.inputs['To Max'].default_value = .85; x = N.new('ShaderNodeMixShader'); K.new(f.outputs['Facing'], r.inputs['Value']); K.new(r.outputs[0], x.inputs[0]); K.new(a.outputs[0], x.inputs[1]); K.new(b.outputs[0], x.inputs[2]); K.new(x.outputs[0], o.inputs['Surface']); return m
def bubble(p, r, name='bubble'):
    """snore bubble, p in metres, r in m"""
    v, t = ico(3); me = bpy.data.meshes.new(name); me.from_pydata((v * r).tolist(), [], [tuple(map(int, q)) for q in t]); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(soap()); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.location = p; o.visible_shadow = False
def world_(p, X, Y, Z, yaw):
    """point of a figure (cm) -> world (m)"""
    a = math.radians(yaw); return X + .01 * (p[0] * math.cos(a) - p[1] * math.sin(a)), Y + .01 * (p[0] * math.sin(a) + p[1] * math.cos(a)), Z + .01 * p[2]
def sleeper(F, t, s=.58, m=0, lid=1.0, dy=0, st=.045, yaw=18, roll=16):
    """hero asleep on his belly, head on a plate of cookies (plate in his frame); breathes slowly. dy = head lift in units"""
    b = wave(t, .55); plate(F, (27 * s / .56, 0, 0), 20, 12); [cookie(F, (x, y, 1.6), 5, (30 * i, 0, 0), i) for i, (x, y) in enumerate(((44, -24), (12, 27)))]
    o = hero7(F, s, badge=0, z=-20.5, pitch=-2 + 1.5 * b, puff=1.02 + .035 * b, legs=False, head=(yaw, 8 + 2 * b, roll), hx=(20, -33 + 1.4 * b + dy), lid=lid, open=m, st=st)
    B = o['body']; F.tube([ap(B, (20, 14, 14)), ap(B, (26, 24, -8)), (20 * s / .56, 24, .8), (34, 32, .8)], .5, '#2f63e0', 6, lump=0); bx(F, (39, 36, .9), (10, 8.5, .8), '#ffffff', Tr(0, 0, 0), rot=None, seed=3); bx(F, (40, 36, 1.4), (4.5, 4.5, .3), '#9fc4e8', seed=4)
    [F.blob((30 + 15 * math.cos(2.2 * i), 24 * math.sin(2.2 * i + 1), .7), (.9, .8, .6), '#c98a40', 1, .15, seed=i) for i in range(12)]; return o
def beam(x, y, r=.62, top=3.6, dx=.5, name='beam'):
    """faint visible light cone of a spot lamp that hangs at (x + dx, y, top) and lights a round on the floor"""
    m = bpy.data.materials.get('beam_r2')
    if not m:
        m = bpy.data.materials.new('beam_r2'); m.use_fake_user = True; m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; o = N['Material Output']; a = N.new('ShaderNodeBsdfTransparent'); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, .90, .62, 1); e.inputs[1].default_value = .9
        f = N.new('ShaderNodeLayerWeight'); f.inputs[0].default_value = .5; r_ = N.new('ShaderNodeMapRange'); r_.inputs['To Min'].default_value = .035; r_.inputs['To Max'].default_value = 0; r_.inputs['From Max'].default_value = .9; x_ = N.new('ShaderNodeMixShader'); K.new(f.outputs['Facing'], r_.inputs['Value']); K.new(r_.outputs[0], x_.inputs[0]); K.new(a.outputs[0], x_.inputs[1]); K.new(e.outputs[0], x_.inputs[2]); K.new(x_.outputs[0], o.inputs['Surface'])
    n = 48; V = [(x + dx + .05 * math.cos(2 * math.pi * i / n), y + .05 * math.sin(2 * math.pi * i / n), top) for i in range(n)] + [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n), .02) for i in range(n)]; me = bpy.data.meshes.new(name); me.from_pydata(V, [], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]); me.polygons.foreach_set('use_smooth', [True] * n); me.materials.append(m)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False
def spot(x, y, r=.62, top=3.6, dx=.5, e=260, back=.6):
    """real spot lamp for beam(); call from props= of run (stays for all frames)"""
    from mathutils import Vector
    l = bpy.data.lights.new('spot', 'SPOT'); l.energy = e; l.color = (1, .90, .70); l.shadow_soft_size = .06; l.spot_blend = .18; o = bpy.data.objects.new('spot', l); bpy.context.scene.collection.objects.link(o); o.location = (x + dx, y - back, top); d = Vector((x, y, 0)) - o.location; o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); l.spot_size = 2 * math.atan(r / d.length)
