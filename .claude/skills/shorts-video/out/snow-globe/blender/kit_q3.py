"""Story-only builders for shots 09-12 (q3) of 'In This Town, The Sky Is Made of Glass'.   import kit_q3 as K
  ceiling()            camera-only dark ceiling over the giant bedroom (bedroom() has none: looking up through the glass showed sky)
  kid_peek(c, f, target, side, **pose)  key the giant kid with his face (side 0 = between the eyes, +1/-1 = left/right eye)
                       exactly on `target` (world), body/head pose from **pose
  glossy_eyes(c)       giant kid's eye decals -> glossy black (the tiny town reflects in them)
  crack(name, f0, f1)  jagged glowing crack across the glass sky (globe space), grows f0..f1 (shot 8's crack, kept in 9-11)
  shards(...)          the glass dome cut into curved Voronoi shards (hidden until the break), key_shards() bursts them out
  burst_snow(...)      flakes that blast radially out of the broken globe (GN, keyed 'Burst' value)
  sock(...)            giant grey sock with a red stripe (heel + toe), lying on the rug
  cam_roll_key(...)    T.cam_key + roll about the view axis
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Quaternion
import world as W
import toolkit as T, blocky as B, blocky_town as BT

rad = math.radians
M = B.mat


def ceiling():
    S = W.S_ROOM; z = W.FLOOR_Z + 3.0 * S
    m = bpy.data.materials.new('RoomCeil'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*B.lin('#141a30'), 1); e.inputs['Strength'].default_value = 0.35 * T.gain()
    nt.links.new(e.outputs[0], nt.nodes.new('ShaderNodeOutputMaterial').inputs['Surface'])
    o = T.box('R_ceiling', (8 * S, 8 * S, 10), (0, 0, z + 5), m)
    W.cam_only(o, glossy=False); return o


def face_pt(c, side=0):
    """Neck-space point on the face surface at eye height: side 0 = between the eyes, +1 = his left eye, -1 = his right eye."""
    U = c.U; zc = c.hh / 2 + 0.04 * U; ez = zc + 0.16 * U; x = side * 0.26 * U
    return Vector((x, -math.sqrt(max(c.hr * c.hr - x * x, 0.0)) - 0.012 * U, ez))


def kid_peek(c, f, target, side=0, rot_z=0.0, expr=None, **pose):
    c.root.rotation_euler = (0, 0, rad(rot_z)); c.pose(**pose)
    for _ in range(3):
        bpy.context.view_layer.update()
        p = c.neck.matrix_world @ face_pt(c, side); c.root.location += Vector(target) - p
    c.key(f)
    if expr: c.face(f, expr)
    return c


def glossy_eyes(c):
    """Giant kid's eyes read as Roblox eyes up close: flat matte-ish black ovals (no brown skin reflection), a SMALL white
    emissive glint (~16% of the eye width), smoothed (subsurf) so they don't facet at 1300 m."""
    m = bpy.data.materials.new('GiantEye'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (0.003, 0.003, 0.004, 1); p.inputs['Roughness'].default_value = 0.4
    try: p.inputs['Specular IOR Level'].default_value = 0.06
    except Exception: pass
    gm = bpy.data.materials.new('GiantGlint'); gm.use_nodes = True; nt = gm.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = (1, 1, 1, 1); e.inputs['Strength'].default_value = 2.2 * T.gain()
    nt.links.new(e.outputs[0], o.inputs['Surface'])
    for k, g in c.faces.items():
        if not k.startswith('eyes'): continue
        for ch in g.children:
            if ch.type != 'MESH': continue
            glint = k == 'eyes_wide' and '_g' in ch.name.split('eyes_wide')[-1]
            if ch.data.materials and ch.data.materials[0].name.startswith('FaceInk'):
                ch.data.materials[0] = m
            if glint:                                   # the glint read as a big egg: small, flat, pure white
                ch.scale = (ch.scale[0] * 0.45, ch.scale[1] * 0.4, ch.scale[2] * 0.45); ch.data.materials[0] = gm
                ch.location.y -= 0.026 * c.U                 # sit ON the black oval's bulge (else it is buried in it)
                ch.location.z -= 0.07 * c.U                  # below the hair fringe (it hid the glint)
            sd = ch.modifiers.new('sub', 'SUBSURF'); sd.levels = sd.render_levels = 2
    return m


def _sph(az, el, r):
    return Vector((r * math.cos(el) * math.cos(az), r * math.cos(el) * math.sin(az), r * math.sin(el)))


def crack_mat():
    if 'CrackGlow' in B._M: return B._M['CrackGlow']
    m = bpy.data.materials.new('CrackGlow'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = (0.85, 0.93, 1.0, 1); e.inputs['Strength'].default_value = 9.0 * T.gain()
    nt.links.new(e.outputs[0], o.inputs['Surface']); B._M['CrackGlow'] = m; return m


def crack(name='Crack', f0=1, f1=1, seed=11, r=47.85, az0=200.0, az1=20.0, width=0.09):
    """Main jagged crack over the top of the glass from azimuth az0 to az1 (through near the zenith) + branches.
    Each segment pops in (scale 0 -> 1 from its start point) between f0 and f1. Parent = the globe. Returns all segment objects."""
    rr = random.Random(seed); g = W.H['globe']; segs = []
    def path(a0, e0, a1, e1, n, jit):
        pts = []
        for i in range(n + 1):
            t = i / n; a = rad(a0 + (a1 - a0) * t); e = rad(e0 + (e1 - e0) * t)
            if 0 < i < n: a += rad(rr.uniform(-jit, jit)); e += rad(rr.uniform(-jit, jit) * 0.6)
            pts.append(_sph(a, e, r))
        return pts
    # main crack: up from one side, over (near) the top, down the other side
    main = path(az0, 34, az0 + 8, 86, 9, 5) + path(az1 - 8, 84, az1, 30, 9, 5)[1:]
    lines = [(main, 0.0, width)]
    for k in range(7):                                  # branches off the main line
        i = rr.randint(2, len(main) - 3); p = main[i]; d = p.normalized()
        az = math.atan2(p.y, p.x); el = math.asin(max(-1, min(1, d.z)))
        da = rr.uniform(25, 55) * rr.choice((-1, 1)); de = rr.uniform(-25, 8)
        br = path(math.degrees(az), math.degrees(el), math.degrees(az) + da, max(15, math.degrees(el) + de), 5, 4)
        lines.append((br, i / len(main), width * 0.7))
    Mc = crack_mat()
    for li, (pts, t0, w) in enumerate(lines):
        for j in range(len(pts) - 1):
            a, b = pts[j], pts[j + 1]
            o = T.tube(f'{name}{li}_{j}', [Vector((0, 0, 0)), b - a], w, Mc, g); o.location = a
            W.cam_only(o, glossy=False)
            t = min(1.0, t0 + (j / (len(pts) - 1)) * (1.0 - t0) * 0.9)
            fk = f0 + (f1 - f0) * t
            o.scale = (0.001,) * 3
            if f1 > f0:
                o.keyframe_insert('scale', frame=1); o.keyframe_insert('scale', frame=max(1, fk))
            o.scale = (1, 1, 1); o.keyframe_insert('scale', frame=max(1, fk) + (1.2 if f1 > f0 else 0))
            segs.append(o)
    return segs


def shard_mat():
    if 'ShardGlass' in B._M: return B._M['ShardGlass']
    m = bpy.data.materials.new('ShardGlass'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial'); tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (0.96, 0.98, 1.0, 1)
    gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.03; gl.inputs['Color'].default_value = (1, 1, 1, 1)
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    mr = N.new('ShaderNodeMapRange'); L.new(lw.outputs['Fresnel'], mr.inputs['Value']); mr.inputs['To Min'].default_value = 0.04; mr.inputs['To Max'].default_value = 0.55
    mx = N.new('ShaderNodeMixShader'); L.new(mr.outputs[0], mx.inputs['Fac']); L.new(tr.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2])
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (0.8, 0.9, 1.0, 1)
    mm = N.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; L.new(lw.outputs['Fresnel'], mm.inputs[0]); mm.inputs[1].default_value = 0.22 * T.gain()
    L.new(mm.outputs[0], em.inputs['Strength'])
    ad = N.new('ShaderNodeAddShader'); L.new(mx.outputs[0], ad.inputs[0]); L.new(em.outputs[0], ad.inputs[1])
    L.new(ad.outputs[0], out.inputs['Surface']); m.diffuse_color = (0.85, 0.92, 1.0, 0.3); B._M['ShardGlass'] = m; return m


def shards(n=110, seed=7, thick=0.45, centre_dir=(0, 0, 1)):
    """Cut the glass sky into n curved shards (Voronoi cells of a 96x64 sphere cap, same radius as the glass).
    Seeds cluster toward centre_dir (the impact point) so the shards there are small. Returns [(obj, dir)] parented to the globe."""
    rr = random.Random(seed); g = W.H['globe']; RG, CZ = W.RG, W.CZ; zc = -CZ - 1.5; cd = Vector(centre_dir).normalized()
    seeds = []
    while len(seeds) < n:
        v = Vector((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1))).normalized()
        if v.z * RG < zc: continue
        if len(seeds) < n * 0.45:                       # half of them near the impact
            v = (cd * 2.2 + v).normalized()
            if v.z * RG < zc: continue
        seeds.append(v)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=64, radius=RG)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < zc], context='VERTS')
    groups = {}
    for fc in bm.faces:
        c = fc.calc_center_median().normalized()
        k = max(range(n), key=lambda i: c.dot(seeds[i])); groups.setdefault(k, []).append(fc)
    out = []; Ms = shard_mat()
    for k, fs in groups.items():
        nb = bmesh.new(); vm = {}
        cen = sum((f.calc_center_median() for f in fs), Vector()) / len(fs)
        for f in fs:
            vs = []
            for v in f.verts:
                if v.index not in vm: vm[v.index] = nb.verts.new(v.co - cen)
                vs.append(vm[v.index])
            try: nb.faces.new(vs)
            except ValueError: pass
        o = T.mesh_obj(f'Shard{k}', nb, Ms, smooth=True); o.parent = g; o.location = cen
        s = o.modifiers.new('sol', 'SOLIDIFY'); s.thickness = thick; s.offset = 0
        o.visible_shadow = False
        out.append((o, cen.normalized()))
    return out


def key_shards(sh, f_break, f_end, speed=(0.5, 1.6), spin=(30, 140), seed=3, impact=(0, 0, 1), fall=0.02):
    """Shards hidden until f_break, then fly outward (slow motion: metres per key frame), tumble, sink a little."""
    rr = random.Random(seed); imp = Vector(impact).normalized()
    for o, d in sh:
        p0 = o.location.copy(); near = max(0.0, d.dot(imp))
        sg = -1.0 if near > 0.95 else 1.0               # pushed IN at the impact: those shards rain down into the town
        v = d * rr.uniform(*speed) * sg * (1.0 + 0.8 * near ** 3) + Vector((rr.uniform(-0.3, 0.3), rr.uniform(-0.3, 0.3), rr.uniform(-0.2, 0.3)))
        if sg < 0: v += Vector((0, 0, -0.6))
        ax = Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-1, 1))).normalized(); sp = rad(rr.uniform(*spin)) / max(1, f_end - f_break)
        o.rotation_mode = 'QUATERNION'
        for f in (1, f_break):
            o.location = p0; o.rotation_quaternion = (1, 0, 0, 0)
            o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
        for f in range(f_break + 2, f_end + 1, 2):
            t = f - f_break; o.location = p0 + v * t - Vector((0, 0, fall * t * t))
            o.rotation_quaternion = Quaternion(ax, sp * t)
            o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
        B.show(o, 1, False); B.show(o, f_break, True)
        ad = o.animation_data
        for fc in B._fcurves(ad.action):
            if fc.data_path in ('location', 'rotation_quaternion'):
                for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'


def burst_snow(name='SnowBurst', n=1800, r0=44.0, seed=5, size=(0.06, 0.16)):
    """Flakes on a shell inside the glass (globe space) that blast out radially: key the 'Burst' value (1 = rest)."""
    rr = random.Random(seed); pts = []
    while len(pts) < n:
        v = Vector((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1))).normalized() * (r0 * rr.uniform(0.55, 1.0))
        if v.z > -W.CZ + 1.0: pts.append(tuple(v))
    me = bpy.data.meshes.new(name); me.from_pydata(pts, [], []); o = bpy.data.objects.new(name, me); T.link(o); o.parent = W.H['globe']
    ng = bpy.data.node_groups.new(name + 'GN', 'GeometryNodeTree'); I = ng.interface
    I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N, L = ng.nodes, ng.links; gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    bv = N.new('ShaderNodeValue'); bv.name = 'Burst'; bv.outputs[0].default_value = 1.0
    pos = N.new('GeometryNodeInputPosition'); sc = N.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'
    L.new(pos.outputs[0], sc.inputs[0]); L.new(bv.outputs[0], sc.inputs['Scale'])
    sp = N.new('GeometryNodeSetPosition'); L.new(gi.outputs[0], sp.inputs['Geometry']); L.new(sc.outputs[0], sp.inputs['Position'])
    mp = N.new('GeometryNodeMeshToPoints'); L.new(sp.outputs[0], mp.inputs['Mesh'])
    ico = N.new('GeometryNodeMeshIcoSphere'); ico.inputs['Radius'].default_value = 1.0; ico.inputs['Subdivisions'].default_value = 2
    sm = N.new('GeometryNodeSetMaterial'); L.new(ico.outputs['Mesh'], sm.inputs['Geometry']); sm.inputs['Material'].default_value = W.snow_flake_mat()
    rv = N.new('FunctionNodeRandomValue'); rv.data_type = 'FLOAT'; rv.inputs['Min'].default_value = size[0]; rv.inputs['Max'].default_value = size[1]
    ip = N.new('GeometryNodeInstanceOnPoints'); L.new(mp.outputs[0], ip.inputs['Points']); L.new(sm.outputs[0], ip.inputs['Instance'])
    L.new(rv.outputs['Value'], ip.inputs['Scale']); L.new(ip.outputs[0], go.inputs[0])
    o.modifiers.new('GN', 'NODES').node_group = ng; o.visible_shadow = False
    return o


def burst_key(o, f, v):
    n = o.modifiers['GN'].node_group.nodes['Burst']; n.outputs[0].default_value = v; n.outputs[0].keyframe_insert('default_value', frame=f)


def sock(name='Sock', loc=(0, 0, 0), rot_z=0.0, s=1.0):
    """Giant crew sock lying on its side: grey tube leg (ribbed cuff, red stripe), heel bump, rounded toe. s = 1 -> ~150 m long."""
    root = B.empty(name, loc, rot=(0, 0, rad(rot_z)))
    Mg = M('SockGrey', '#9aa0aa', rough=0.95); Mr = M('SockRed', '#c0392b', rough=0.95); Mc = M('SockCuff', '#7d838d', rough=0.95)
    R = 22.0 * s
    def seg(nm, a, b, r, m):
        a, b = Vector(a), Vector(b); d = b - a
        o = T.cyl(nm, r, r, d.length, (a + b) / 2, m, seg=28); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.parent = root
        bv = o.modifiers.new('bev', 'BEVEL'); bv.width = r * 0.35; bv.segments = 4; bv.limit_method = 'ANGLE'
        return o
    z = R * 0.82
    seg(name + '_leg', (-80 * s, 0, z), (10 * s, 0, z), R, Mg)
    seg(name + '_cuff', (-92 * s, 0, z), (-78 * s, 0, z), R * 1.04, Mc)
    for k, x in enumerate((-66, -56)): seg(f'{name}_st{k}', (x * s, 0, z), ((x + 5) * s, 0, z), R * 1.02, Mr)
    seg(name + '_foot', (4 * s, 0, z * 0.9), (52 * s, -6 * s, z * 0.72), R * 0.92, Mg)
    T.sphere(name + '_heel', R * 0.95, (6 * s, 4 * s, z * 0.85), M('SockHeel', '#c0392b', rough=0.95), (1.0, 1.0, 0.9), seg=24, ring=14).parent = root
    T.sphere(name + '_toe', R * 0.92, (54 * s, -6 * s, z * 0.72), M('SockHeel', '#c0392b', rough=0.95), (1.05, 0.95, 0.8), seg=24, ring=14).parent = root
    return root


def cam_roll_key(cam, f, loc, look, roll=0.0, lens=None, focus=None, fstop=None):
    """T.cam_key, then roll (deg) about the view axis; Euler kept compatible with the previous key."""
    prev = cam.rotation_euler.copy()
    q = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), rad(roll))
    cam.location = loc; cam.rotation_euler = q.to_euler('XYZ', prev)
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
    c = cam.data
    if lens is not None: c.lens = lens; c.keyframe_insert('lens', frame=f)
    if focus is not None:
        c.dof.use_dof = True
        c.dof.focus_distance = focus if isinstance(focus, (int, float)) else (Vector(focus) - Vector(loc)).length
        c.dof.keyframe_insert('focus_distance', frame=f)
    if fstop is not None: c.dof.aperture_fstop = fstop; c.dof.keyframe_insert('aperture_fstop', frame=f)


def glare(k=0.4):
    """Scale the glass sky's window-glare bands (world.py glass_mat, azimuth ~75-90 deg) by k for shots looking out at the room."""
    for n in W.glass_mat().node_tree.nodes:
        if n.type == 'MATH' and n.operation == 'MULTIPLY' and n.outputs[0].links and n.outputs[0].links[0].to_node.type == 'EMISSION':
            n.inputs[1].default_value *= k


def az_pt(az, el, r, c=(0.0, 0.0, -14.0)):
    """World point at azimuth az / elevation el (deg) and distance r from the sphere centre (globe at rest)."""
    return Vector(c) + _sph(rad(az), rad(el), r)


def hide(names):
    for n in names:
        o = bpy.data.objects.get(n)
        if o:
            for x in [o] + list(o.children_recursive): x.hide_render = True


def lamp_room_only(extra=(), kid=False):
    """The bedroom's desk-lamp point light (7e7 W, sized for 600 m distances) blows the tiny town out when the room is built in a
    'globe' shot: light-link it to the room objects (R_*), the giant kid and `extra` only. The town keeps the dusk light."""
    L = bpy.data.objects.get('R_lampL')
    if not L: return
    col = bpy.data.collections.new('LampReceivers')
    for o in bpy.data.objects:
        if o.type in ('MESH', 'CURVE') and (o.name.startswith('R_') or (kid and o.name.startswith('giant')) or o.name in extra):
            col.objects.link(o)
    L.light_linking.receiver_collection = col
    L.visible_glossy = False          # its 30 m-wide highlight still mirrored in the glass shards as a blown white quad
    return col


def kid_light(loc, energy=1.2e6, color=(1.0, 0.78, 0.55), name='TownGlow', prefix='giant.'):
    """Warm point light from the town (inside the globe) that lights ONLY the giant kid (light-linked): his face glows over the
    town like a face lit by a candle, without blowing the town out."""
    o = W.light(name, loc, energy, color, r=4.0); o.visible_camera = False; o.visible_glossy = False
    col = bpy.data.collections.new(name + 'Rcv')
    for x in bpy.data.objects:
        if x.type in ('MESH', 'CURVE') and x.name.startswith(prefix): col.objects.link(x)
    o.light_linking.receiver_collection = col
    return o


def kid_pts(c, f):
    """World points of the giant kid's face at frame f: 'eyeL' (his left), 'eyeR', 'mid' (between the eyes), 'mouth'."""
    bpy.context.scene.frame_set(int(f)); bpy.context.view_layer.update()
    U = c.U; zc = c.hh / 2 + 0.04 * U; mz = zc - 0.22 * U; y0 = -c.hr - 0.012 * U; Mw = c.neck.matrix_world
    gx = -0.26 * U + 0.05 * U; gl = Vector((gx, -math.sqrt(c.hr * c.hr - gx * gx) - 0.02 * U, zc + 0.16 * U + 0.15 * U))
    return dict(eyeL=Mw @ face_pt(c, 1), eyeR=Mw @ face_pt(c, -1), mid=Mw @ face_pt(c, 0), mouth=Mw @ Vector((0, y0, mz)), glintR=Mw @ gl)


def star_crack(name, u, f0, f1, n=10, steps=9, step=0.075, seed=21, r=47.85, width=0.11):
    """Cracks racing out from impact direction u (globe space unit vector) in n jagged lines, popping in f0..f1."""
    rr = random.Random(seed); g = W.H['globe']; u = Vector(u).normalized(); Mc = crack_mat(); out = []
    a = u.orthogonal().normalized(); b = u.cross(a).normalized()
    for k in range(n):
        ang = 2 * math.pi * k / n + rr.uniform(-0.2, 0.2); t = (a * math.cos(ang) + b * math.sin(ang)); p = u.copy()
        ns = steps + rr.randint(-3, 3)
        for j in range(ns):
            t = (t + a * rr.uniform(-0.35, 0.35) + b * rr.uniform(-0.35, 0.35)); t = (t - p * t.dot(p)).normalized()
            q = (p + t * step * rr.uniform(0.7, 1.3)).normalized()
            if q.z * r < -W.CZ + 0.5: break
            o = T.tube(f'{name}{k}_{j}', [Vector((0, 0, 0)), (q - p) * r], width * (1 - 0.5 * j / ns), Mc, g); o.location = p * r
            W.cam_only(o, glossy=False)
            fk = f0 + (f1 - f0) * (j / ns)
            o.scale = (0.001,) * 3; o.keyframe_insert('scale', frame=1); o.keyframe_insert('scale', frame=fk)
            o.scale = (1, 1, 1); o.keyframe_insert('scale', frame=fk + 0.5)
            out.append(o); p = q
    return out


def giant_finger(name, s=1.0):
    """The giant kid's poking hand (h 1300 Blocky proportions): fingertip at the root origin, finger + hand + green pyjama sleeve
    extend along local +Z. Aim the root's +Z away from the glass."""
    U = 1300.0 / 5.15; root = B.empty(name)
    Msk = B.mat('skin#f2d3a8', '#f2d3a8'); Msl = B.mat('giant_shirt', '#3f8f5a')
    B.rbox(name + '_finger', (0.26 * U, 0.26 * U, 0.62 * U), (0, 0, 0.31 * U), Msk, root, 0.1 * U)
    B.rbox(name + '_thumb', (0.24 * U, 0.24 * U, 0.4 * U), (0.38 * U, 0, 0.55 * U), Msk, root, 0.09 * U)
    B.rbox(name + '_hand', (0.9 * U, 0.9 * U, 0.42 * U), (0.12 * U, 0, 0.8 * U), Msk, root, 0.12 * U)
    B.rbox(name + '_larm', (0.92 * U, 0.92 * U, 1.6 * U), (0.12 * U, 0, 1.75 * U), Msl, root, 0.08 * U)
    return root


def rest_on(root, z, dz=0.0):
    """Shift root in z so the lowest point of its meshes sits at z + dz (debris lying on the carpet)."""
    bpy.context.view_layer.update(); lo = 1e9
    for o in [root] + list(root.children_recursive):
        if o.type == 'MESH' and not o.hide_render:
            for v in o.bound_box: lo = min(lo, (o.matrix_world @ Vector(v)).z)
    root.location.z += (z + dz) - lo; bpy.context.view_layer.update()
    return root


def tower_piece(part, parent=None, cut=14.0):
    """One half of the snapped clock tower (W.clock_tower rebuilt): part 'bottom' (base + shaft up to cut) or 'top' (shaft from cut
    + clock + belfry + roof). Built at the origin standing; move/rotate its root."""
    keep = set(bpy.data.objects); r = W.clock_tower(parent); bpy.context.view_layer.update()
    for o in r.children_recursive:
        z = o.matrix_world.translation.z
        if o.name.startswith('Tw_shaft'):
            if part == 'bottom': o.scale.z = (cut - 3.0) / 21.0; o.location.z = 3.0 + (cut - 3.0) / 2
            else: o.scale.z = (24.0 - cut) / 21.0; o.location.z = cut + (24.0 - cut) / 2
            continue
        if (part == 'bottom' and z > cut) or (part == 'top' and z < cut):
            o.hide_render = True
    return r


def pitch_look(cp, tgt, dpitch=0.0):
    """Look point from camera cp toward tgt's azimuth, at tgt's elevation + dpitch (deg)."""
    d = Vector(tgt) - Vector(cp); az = math.atan2(d.y, d.x); el = math.atan2(d.z, d.xy.length) + rad(dpitch)
    return Vector(cp) + Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el))) * 100.0
