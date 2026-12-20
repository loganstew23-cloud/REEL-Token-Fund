"""Story props + helpers for shots 10-12 of 'The Giant's Hand' (quarter 4).   import kit_q4 as K
Built only from W (world.py), B (blocky.py) and T (toolkit.py); nothing here changes the shared kits.
  hand_pose(H, f, z, tilt)        key the hand root (CONTRACT table)
  hw(H, v)                        hand-space point -> world (at the hand's CURRENT pose)
  ground(H, x, y)                 hand-space surface z under (x, y) (ray along the hand's -Z): feet sit exactly on curved tips
  crowd(H, n, y0, y1, ...)        static crowd on the walkable tops, with a y window and a bias (people slid toward the wrist)
  t37_plinth(H)                   gold base under tower 37 (its +Y half floated over the dip before the tip bump)
  detach(o)                       unparent keeping the world transform
  exhale(...)                     the giant's relief breath: soft grey puffs blown out of his mouth
  melt_mat()                      gold that glows red-hot toward its lower side (tower 37 melting in the lava)
  drips(...)                      molten gold drops sliding down into the lava
  slick(...)                      a spreading molten-gold puddle on the lava around the sunk tower
  confetti(...)                   party confetti on the fingertip (the rich's gold party)
"""
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix
import toolkit as T
import blocky as B
import world as W
rad = math.radians; M = B.mat

def hand_pose(H, f, z, tilt):
    r = H['root']; r.location = (0, 0, z); r.rotation_euler = (rad(tilt), 0, 0)
    r.keyframe_insert('location', frame=f); r.keyframe_insert('rotation_euler', frame=f)

def hw(H, v):
    bpy.context.view_layer.update()
    return H['root'].matrix_world @ Vector(v)

def ground(H, x, y, top=80.0, skip=()):
    """Hand-space surface height at (x, y): ray down the hand's -Z, ignoring people/crowd and the names in skip."""
    bpy.context.view_layer.update(); deps = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene
    Mw = H['root'].matrix_world; dn = Mw.to_3x3() @ Vector((0, 0, -1)); o = Mw @ Vector((x, y, top))
    for _ in range(12):
        ok, loc, nrm, idx, ob, mx = sc.ray_cast(deps, o, dn)
        if not ok: return None
        if ob.name.startswith(('hcrowd', 'q4crowd', 'crowdT')) or ob.name in skip or '.' in ob.name:
            o = loc + dn * 0.05; continue
        return (Mw.inverted() @ loc).z
    return None

def crowd(H, n, y0, y1, seed=11, bias=1.0, tops=None, avoid=()):
    """Static crowd instances on the hand tops between y0..y1 (bias > 1 piles them toward y0). avoid = [(x, y, r)]."""
    if os.environ.get('NOCROWD'): return []
    rr = random.Random(seed); root = H['root']; bpy.context.view_layer.update(); deps = bpy.context.evaluated_depsgraph_get()
    sc = bpy.context.scene; Mw = root.matrix_world; dn = Mw.to_3x3() @ Vector((0, 0, -1))
    tops = tops or (('PalmTop', 'WristTop') + tuple(f'FingerTop{i}' for i in range(4)))
    spots = []; tries = 0
    while len(spots) < n and tries < n * 12:
        tries += 1; x = rr.uniform(-78, 78); y = y0 + (y1 - y0) * rr.random() ** bias
        if any((x - ax) ** 2 + (y - ay) ** 2 < ar * ar for ax, ay, ar in avoid): continue
        ok, loc, nrm, idx, ob, mx = sc.ray_cast(deps, Mw @ Vector((x, y, 80)), dn)
        if ok and ob.name in tops: spots.append((x, y, 0.4, rr.uniform(0, 360)))
    es = W.BW.crowd('q4crowd', spots, seed)
    for e in es: e.parent = root
    return es

def t37_plinth(H):
    t = H['tower37']
    p = B.rbox('Tower37plinth', (13.2, 13.2, 3.0), (0, 0, -26.4 - 1.0), M('Gold', '#e0b23a', rough=0.25, metal=0.9), t, 0.4)
    return p

def detach(o):
    bpy.context.view_layer.update(); mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw; return o

def puff_mesh(name, i, seed, m):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    for v in bm.verts: v.co += v.co * (0.1 * math.sin(v.co.x * 4 + i) * math.cos(v.co.z * 3 + seed))
    o = T.mesh_obj(f'{name}_{i}', bm, m, smooth=True); o.visible_shadow = False
    return o

def exhale(name, origin, direction, f0, f1, n=9, dist=220.0, size=(14.0, 70.0), seed=3, rgb='#8f8783', emit=0.12, fade=None):
    """A big breath of smoke: n soft puffs leave origin one after another (f0..f0+(f1-f0)/2) and billow out along direction,
    growing and rising a little; they fade by shrinking at the end (f1)."""
    rr = random.Random(seed); m = M(f'Exhale{rgb}', rgb, rough=1.0, emit=emit); d = Vector(direction).normalized(); out = []
    up = Vector((0, 0, 1)); side = d.cross(up).normalized()
    for i in range(n):
        o = puff_mesh(name, i, seed, m); o.rotation_euler = (rr.uniform(0, 3), rr.uniform(0, 3), rr.uniform(0, 6.3))
        s0 = f0 + (f1 - f0) * 0.45 * i / max(1, n - 1); s1 = f1 + rr.uniform(-2, 2)
        spread = side * rr.uniform(-0.25, 0.25) * dist + up * rr.uniform(0.0, 0.3) * dist
        end = Vector(origin) + d * dist * rr.uniform(0.75, 1.1) + spread
        mid = Vector(origin) + d * dist * 0.45 + spread * 0.4
        o.scale = (0.01,) * 3; o.location = origin; o.keyframe_insert('scale', frame=max(1, s0 - 1)); o.keyframe_insert('location', frame=max(1, s0 - 1))
        o.scale = (size[0],) * 3; o.keyframe_insert('scale', frame=s0)
        sm = size[0] + (size[1] - size[0]) * 0.55; o.location = mid; o.scale = (sm, sm, sm * 0.85); o.keyframe_insert('location', frame=s0 + (s1 - s0) * 0.35); o.keyframe_insert('scale', frame=s0 + (s1 - s0) * 0.35)
        o.location = end; o.scale = (size[1] * rr.uniform(0.8, 1.1),) * 3; o.keyframe_insert('location', frame=s1); o.keyframe_insert('scale', frame=s1)
        if fade:
            o.location = end + d * dist * 0.15 + up * dist * 0.1; o.scale = (0.01,) * 3
            o.keyframe_insert('location', frame=s1 + fade); o.keyframe_insert('scale', frame=s1 + fade)
        out.append(o)
    return out

def melt_mat():
    """Gold that turns red-hot / molten toward its object -Y side... computed in WORLD z: the lower it is, the hotter."""
    if 'GoldMelt' in B._M: return B._M['GoldMelt']
    m = bpy.data.materials.new('GoldMelt'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    p = N['Principled BSDF']; p.inputs['Roughness'].default_value = 0.22; p.inputs['Metallic'].default_value = 0.85
    geo = N.new('ShaderNodeNewGeometry'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], sp.inputs[0])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.35; L.new(geo.outputs['Position'], nz.inputs['Vector'])
    add = N.new('ShaderNodeMath'); add.operation = 'MULTIPLY_ADD'; L.new(nz.outputs['Fac'], add.inputs[0]); add.inputs[1].default_value = 1.6; L.new(sp.outputs['Z'], add.inputs[2])
    mr = N.new('ShaderNodeMapRange'); L.new(add.outputs[0], mr.inputs['Value'])
    mr.inputs['From Min'].default_value = W.LAVA_Z + 0.6; mr.inputs['From Max'].default_value = W.LAVA_Z + 3.4   # 0 = molten, 1 = gold
    ramp = N.new('ShaderNodeValToRGB'); L.new(mr.outputs[0], ramp.inputs['Fac'])
    e = ramp.color_ramp.elements; e[0].color = (*B.lin('#ff4a10'), 1); e[1].color = (*B.lin('#e0b23a'), 1); e.new(0.45).color = (*B.lin('#ffb020'), 1)
    L.new(ramp.outputs['Color'], p.inputs['Base Color']); L.new(ramp.outputs['Color'], p.inputs['Emission Color'])
    em = N.new('ShaderNodeMapRange'); L.new(mr.outputs[0], em.inputs['Value']); em.inputs['To Min'].default_value = 3.5 * T.gain(); em.inputs['To Max'].default_value = 0.0
    L.new(em.outputs[0], p.inputs['Emission Strength'])
    mt = N.new('ShaderNodeMapRange'); L.new(mr.outputs[0], mt.inputs['Value']); mt.inputs['To Min'].default_value = 0.0; mt.inputs['To Max'].default_value = 0.85
    L.new(mt.outputs[0], p.inputs['Metallic'])
    T.add_haze(N, L, p); B._M['GoldMelt'] = m; return m

def drips(name, pts, f0, f1, length=6.0, seed=5):
    """Molten gold drops: from each world point, a glowing elongated drop stretches and slides down to the lava (loops)."""
    rr = random.Random(seed); m = M('MoltenGold', '#ffb020', rough=0.2, metal=0.3, emit=2.2); out = []
    for i, p in enumerate(pts):
        per = rr.randint(10, 16); ph = rr.randint(0, per)
        o = T.sphere(f'{name}{i}', 1.0, p, m, seg=12, ring=8); out.append(o)
        f = f0 - ph
        while f < f1 + per:
            for df, z, sc in ((0, 0.0, (0.2, 0.2, 0.2)), (per * 0.5, -length * 0.3, (0.7, 0.7, 1.6)), (per * 0.95, -length, (0.6, 0.6, 2.2)), (per, -length - 0.5, (0.01, 0.01, 0.01))):
                o.location = (p[0], p[1], p[2] + z); o.scale = sc
                o.keyframe_insert('location', frame=f + df); o.keyframe_insert('scale', frame=f + df)
            f += per
    return out

def slick(name, loc, f0, f1, r0=8.0, r1=30.0, stretch=(1.0, 2.2)):
    """Molten gold spreading on the lava (flat glowing disc, scale keyed)."""
    o = T.cyl(name, 1.0, 1.0, 0.6, loc, M('MoltenSlick', '#ffc23a', rough=0.15, metal=0.5, emit=1.6), seg=40)
    o.scale = (r0 * stretch[0], r0 * stretch[1], 1); o.keyframe_insert('scale', frame=f0)
    o.scale = (r1 * stretch[0], r1 * stretch[1], 1); o.keyframe_insert('scale', frame=f1)
    return o

def confetti(H, centre, n=160, r=(9.0, 6.0), seed=8, zf=None):
    """Party confetti lying on the fingertip (hand space centre (x, y)); z from the surface."""
    rr = random.Random(seed); cols = ['#ff4d6d', '#ffd166', '#06d6a0', '#4cc9f0', '#f72585', '#ffffff', '#e0b23a']
    out = []
    for i in range(n):
        x = centre[0] + rr.uniform(-r[0], r[0]); y = centre[1] + rr.uniform(-r[1], r[1])
        z = ground(H, x, y) if zf is None else zf
        if z is None: continue
        o = T.box(f'confetti{i}', (0.18, 0.12, 0.02), (x, y, z + 0.02), M(f'Conf{i % 7}', cols[i % 7], rough=0.5), rot=(0, 0, rr.uniform(0, 6.3)))
        o.parent = H['root']; out.append(o)
    return out

def hot_mat():
    """Fresh splashing lava: bright yellow core, orange-red rim (facing ratio), strongly emissive."""
    if 'HotLava' in B._M: return B._M['HotLava']
    m = bpy.data.materials.new('HotLava'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    p = N['Principled BSDF']; p.inputs['Roughness'].default_value = 0.5
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.45
    ramp = N.new('ShaderNodeValToRGB'); L.new(lw.outputs['Facing'], ramp.inputs['Fac'])
    e = ramp.color_ramp.elements; e[0].color = (*B.lin('#ffe27a'), 1); e[1].color = (*B.lin('#c42a08'), 1); e.new(0.5).color = (*B.lin('#ff7a1a'), 1)
    L.new(ramp.outputs['Color'], p.inputs['Base Color']); L.new(ramp.outputs['Color'], p.inputs['Emission Color'])
    p.inputs['Emission Strength'].default_value = 1.1 * T.gain()
    B._M['HotLava'] = m; return m

def hot(objs):
    for o in objs:
        o.data.materials.clear(); o.data.materials.append(hot_mat())
    return objs

def wave_ring(name, loc, f0, f1, r0=10.0, r1=80.0, h0=10.0, h1=2.0):
    """Expanding crown of lava around an impact (torus, hot material)."""
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.12, major_segments=48, minor_segments=10, location=loc)
    o = bpy.context.active_object; o.name = name; o.data.materials.append(hot_mat())
    for f in o.data.polygons: f.use_smooth = True
    o.scale = (0.01, 0.01, 0.01); o.keyframe_insert('scale', frame=f0 - 1)
    o.scale = (r0, r0 * 1.3, h0); o.keyframe_insert('scale', frame=f0)
    o.scale = (r1, r1 * 1.2, h1); o.keyframe_insert('scale', frame=f1)
    return o

def t37_side_number(H):
    """A second '37' on tower 37's +X face, low (near Toby's height) so the 3/4 shove views read it with him."""
    return W.number('37', (6.25, -2.6, -16.5), size=5.5, parent=H['tower37'], rot=(rad(90), 0, rad(90)), c='#3a2a10')

def party_props(H):
    """The rich's gold party on the tip, knocked over by the tilt: a tipped gold lounger, drinks, a champagne bottle, a gold
    ice bucket, balloons tied to the lounger. Hand space; z from the surface so nothing floats."""
    out = []; Mg = M('Gold', '#e0b23a', rough=0.25, metal=0.9)
    def gz(x, y): z = ground(H, x, y); return z if z is not None else 0.4
    lg = W.BW.lounger('partyLounger', (19.2, 331.4, gz(19.2, 331.4) - 0.05), rot_z=200, gold=True, parent=H['root'])
    lg.rotation_euler = (rad(-14), rad(8), rad(200)); out.append(lg)
    for k, (x, y, c) in enumerate(((24.2, 330.6, '#ff9f43'), (25.3, 331.6, '#f72585'), (21.4, 332.2, '#ffd166'))):
        out.append(W.BW.drink(f'partyDrink{k}', (x, y, gz(x, y)), H['root'], c))
    bz = gz(16.6, 330.4)
    b = T.cyl('partyBottle', 0.16, 0.16, 0.7, (16.6, 330.4, bz + 0.16), M('BottleGreen', '#1f6b3a', rough=0.15), seg=14, rot=(0, rad(90), rad(30)))
    b.parent = H['root']; nk = T.cyl('partyBottleNeck', 0.07, 0.07, 0.3, (0, 0, 0.48), Mg, seg=10); nk.parent = b; out.append(b)
    iz = gz(26.8, 330.2)
    bk = T.cyl('partyBucket', 0.38, 0.3, 0.55, (26.8, 330.2, iz + 0.27), Mg, seg=18); bk.parent = H['root']; out.append(bk)
    for k, (dx, h, c) in enumerate(((-0.5, 3.2, '#ff4d6d'), (0.3, 3.6, '#ffd166'), (0.9, 3.0, '#4cc9f0'))):
        bz2 = gz(19.2 + dx, 330.6)
        bl = T.sphere(f'partyBalloon{k}', 0.42, (19.2 + dx, 330.6, bz2 + h), M(f'Balloon{c}', c, rough=0.25), (1, 1, 1.18), seg=20, ring=14); bl.parent = H['root']
        st = T.cyl(f'partyString{k}', 0.012, 0.012, h - 0.4, (19.2 + dx, 330.6, bz2 + (h - 0.4) / 2), M('Rope', '#d8cfb8'), seg=4); st.parent = H['root']
        out += [bl, st]
    return out
