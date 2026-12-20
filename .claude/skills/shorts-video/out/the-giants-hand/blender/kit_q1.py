"""Quarter-1 props + helpers (shots 01-03) for 'The Giant's Hand'.   import kit_q1 as K
Hand-space helpers, linear re-timing after B.finish, chimney smoke, pool party, set clearing, the wrist ruler fixed onto the rock."""
import bpy, bmesh, math, random
from mathutils import Vector
import toolkit as T, blocky as B
import world as W

rad = math.radians
M = B.mat
LINEAR = []          # objects whose keys must stay LINEAR after B.finish() (lava drift, smoke, slow sink)

def keep_linear(*objs):
    for o in objs:
        if isinstance(o, (list, tuple)): keep_linear(*o)
        elif o is not None: LINEAR.append(o)

def relinear():
    """B.finish() eases every key: put constant-speed things back to LINEAR (call right after B.finish)."""
    objs = list(LINEAR) + [o for o in bpy.data.objects if o.name.startswith(('LavaDrift', 'bub'))]
    for o in objs:
        ad = o.animation_data
        if not ad or not ad.action: continue
        for fc in B._fcurves(ad.action):
            if fc.data_path == 'hide_render': continue
            if o.name.startswith('bub') and fc.data_path == 'scale': continue      # bubbles keep their pop shape
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'
            fc.update()

def hw(H, v):
    """Hand space -> world (at the current hand pose: call after keying + frame_set, or for a static hand)."""
    bpy.context.view_layer.update()
    return H['root'].matrix_world @ Vector(v)

def key_hand(H, f, z, tilt=W.TILT):
    r = H['root']; r.location = (0, 0, z); r.rotation_euler = (rad(tilt), 0, 0)
    r.keyframe_insert('location', frame=f); r.keyframe_insert('rotation_euler', frame=f)

# ------------------------------------------------------------------ set clearing (make room for the acting cast)
def clear_crowd(H, pts, r=3.0):
    """Delete static crowd instances standing within r (hand space, xy) of any of pts."""
    for o in [o for o in bpy.data.objects if o.name.startswith('hcrowd')]:
        p = o.location
        if any((p.x - x) ** 2 + (p.y - y) ** 2 < r * r for x, y in pts): bpy.data.objects.remove(o)

def clear_box(H, x0, x1, y0, y1, prefixes=('shack', 'line', 'cloth', 'hcrowd')):
    """Hide (delete) wrist props whose hand-space location falls in the box (shacks with their roof/door/chimney)."""
    idx = set()
    for o in bpy.data.objects:
        if o.parent is not H['root'] or not o.name.startswith(prefixes): continue
        p = o.location
        if x0 <= p.x <= x1 and y0 <= p.y <= y1:
            if o.name.startswith('shack') and not o.name.startswith('shackpipe'): idx.add(o.name.split('_')[0])
            elif o.name.startswith('line'): idx.add('cloth' + o.name[4:] + '_')
            bpy.data.objects.remove(o)
    for o in [o for o in bpy.data.objects if o.parent is H['root'] and any(o.name.startswith(k + '_') or o.name.startswith(k) and k.startswith('cloth') for k in idx)]:
        bpy.data.objects.remove(o)

# ------------------------------------------------------------------ the wrist ruler (world.py floats it up to 4 m off the rounded rock)
def fix_ruler(H, zs=(-3.0, -6.0, -9.0)):
    """Re-seat the painted ruler marks and the numbers 1 2 3 flush on the wrist's rounded -x side face (ray-cast in hand space)."""
    bpy.context.view_layer.update(); deps = bpy.context.evaluated_depsgraph_get()
    wr = bpy.data.objects['Wrist']; we = wr.evaluated_get(deps); mw = wr.matrix_world; inv = mw.inverted(); R = H['root'].matrix_world
    def surf(y, z):
        o = inv @ (R @ Vector((-120, y, z))); d = (inv.to_3x3() @ (R.to_3x3() @ Vector((1, 0, 0)))).normalized()
        ok, loc, nrm, idx = we.ray_cast(o, d)
        if not ok: return None, None
        wl = R.inverted() @ (mw @ loc); wn = (R.inverted().to_3x3() @ (mw.to_3x3() @ nrm)).normalized()
        return wl, wn
    from mathutils import Euler
    base = Euler((rad(90), 0, rad(-90))).to_quaternion()
    for k in range(1, 4):
        for nm, y in ((f'rulermark{k}', -40.0), (f'num{k}', -36.5)):
            o = bpy.data.objects.get(nm)
            if not o: continue
            p, n = surf(y, zs[k - 1])
            if p is None: continue
            q = Vector((-1, 0, 0)).rotation_difference(n)
            if nm.startswith('num'): o.rotation_euler = (q @ base).to_euler(); o.location = p + n * 0.04
            else: o.rotation_euler = q.to_euler(); o.location = p + n * 0.1
    # a long painted gauge stripe joining the marks (reads as a ruler, not loose dashes)
    pts = []
    for z in [zs[0] + 1.5 - 0.5 * i for i in range(int((zs[0] - zs[-1] + 3.0) / 0.5) + 1)]:
        p, n = surf(-41.3, z)
        if p is not None: pts.append(tuple(p + n * 0.06))
    if len(pts) > 2: T.tube('RulerStripe', pts, 0.18, M('RulerPaint', '#fff3c0'), H['root'])

# ------------------------------------------------------------------ smoke (rising puffs, no wrap: each puff climbs once over the shot)
def smoke(name, base, f0, f1, n=6, rise=30.0, size=3.0, rgb='#a59ea0', drift=(0.8, -0.5), seed=1, emit=0.3):
    r = random.Random(seed); Ms = M(f'SmokeQ1{rgb}', rgb, rough=1.0, emit=emit, haze=True); out = []
    for i in range(n):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
        for v in bm.verts: v.co += v.co * (0.1 * math.sin(v.co.x * 4 + i) * math.cos(v.co.z * 3 + seed))
        o = T.mesh_obj(f'{name}_{i}', bm, Ms, smooth=True); o.visible_shadow = False; o.rotation_euler = (0, 0, r.uniform(0, 6.3))
        t0 = i / n * 0.7; t1 = t0 + 0.55; jx, jy = r.uniform(-0.5, 0.5) * size, r.uniform(-0.5, 0.5) * size
        for f, t in ((f0, t0), (f1, t1)):
            o.location = (base[0] + drift[0] * t * rise + jx * (0.3 + t), base[1] + drift[1] * t * rise + jy * (0.3 + t), base[2] + t * rise)
            s = size * (0.4 + 1.5 * t); o.scale = (s, s, s * 0.85)
            o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
        out.append(o)
    keep_linear(out); return out

def town_smoke(H, f0, f1, spots, **kw):
    """Smoke columns from hand-space spots (the hand is static during the shot)."""
    out = []
    for i, p in enumerate(spots):
        k = dict(kw)
        if len(p) > 3: k['size'] = p[3]; k['rise'] = p[3] * 7
        out += smoke(f'tsm{i}', tuple(hw(H, p[:3])), f0, f1, seed=i + 3, **k)
    return out

# ------------------------------------------------------------------ the rich pool deck on the middle finger (hand space)
def pool_deck(H, cx=22.0, cy=212.0):
    """Big gold-rimmed pool with loungers, umbrellas, drinks on the middle finger (between the palm and the Mayor's tip).
    Returns dict of lounger seat spots (hand space) and the pool centre."""
    root = H['root']; Mg = M('Gold', '#e0b23a', rough=0.25, metal=0.9)
    T.box('DeckTiles', (22, 30, 0.3), (cx, cy, 0.45), tile_mat()).parent = root
    T.box('PoolRim', (11.6, 17.6, 0.5), (cx, cy, 0.62), Mg).parent = root
    T.box('PoolBig', (10, 16, 0.5), (cx, cy, 0.66), B.water_mat('PoolWaterQ1', '#1aa6d6', '#7fe6f5', 0.05)).parent = root
    seats = []
    for k, y in enumerate((cy - 6, cy, cy + 6)):
        for sx in (-1, 1):
            x = cx + sx * 6.9
            W.BW.lounger(f'lng{k}{sx}', (x, y, 0.6), 0, gold=(k == 1), parent=root)
            seats.append((x, y))
    for k, (x, y, c) in enumerate(((cx - 8.5, cy - 9, '#ff6f91'), (cx + 8.5, cy + 9, '#ffd166'), (cx + 8.5, cy - 9, '#7cd1f0'))):
        W.BW.umbrella(f'umb{k}', (x, y, 0.6), c, root)
    W.BW.floatie('floatQ1a', (cx - 1.5, cy + 3, 0.95), '#ff6fa5', root)
    W.BW.floatie('floatQ1b', (cx + 2, cy - 4, 0.95), '#ffe066', root)
    return dict(seats=seats, c=(cx, cy))

# ------------------------------------------------------------------ lava glow light (night close-ups: the lava lights the rock)
def lava_light(name, loc, energy=60000.0, size=30.0, c=(1.0, 0.42, 0.12)):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.color = c; l.size = size
    o = bpy.data.objects.new(name, l); T.link(o); o.location = loc; o.rotation_euler = (0, 0, 0)   # area faces -Z: flip to face up
    o.rotation_euler = (rad(180), 0, 0); return o

# ------------------------------------------------------------------ the giant's neck (world.py's head floats ~65 m above his chest)
def giant_neck(G):
    """Thick stone neck joining the jaw to the chest (call right after W.giant())."""
    n = W._blob('Giant_neck', (230, 210, 200), (0, -25, -195), G['root'], sub=2)
    W._blob('Giant_neck2', (330, 260, 90), (0, -45, -265), G['root'], sub=2)        # collar flaring into the shoulders
    return n

def clear_path(cam, objs, f0, f1, k=2.3):
    """Push dive clouds (root, size) out of the camera's path so it slides past them, never through."""
    sc = bpy.context.scene
    for o, size in objs:
        for _ in range(6):
            best = None
            for f in range(f0, f1 + 1):
                sc.frame_set(f); d = o.matrix_world.translation - cam.matrix_world.translation
                if best is None or d.length < best[0]: best = (d.length, d.copy())
            if best[0] >= k * size: break
            v = best[1]; v.z *= 0.3; v.normalize() if v.length > 1e-6 else None
            o.location += v * (k * size - best[0] + 5)
            if o.animation_data and o.animation_data.action:
                for fc in B._fcurves(o.animation_data.action):
                    if fc.data_path == 'location':
                        for kp in fc.keyframe_points: kp.co.y += v[fc.array_index] * (k * size - best[0] + 5); kp.handle_left.y = kp.handle_right.y = kp.co.y
    sc.frame_set(f0)

def smoke_mat_light():
    """Paler, puffier smoke for clouds seen from above / close (sooty grey tops, lava-orange bellies, a little glow)."""
    if 'SmokeLightQ1' in B._M: return B._M['SmokeLightQ1']
    m = bpy.data.materials.new('SmokeLightQ1'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    p = N['Principled BSDF']; p.inputs['Roughness'].default_value = 1.0
    tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0])
    mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; L.new(sp.outputs['Z'], mr.inputs['Value'])
    mr.inputs['From Min'].default_value = 0.1; mr.inputs['From Max'].default_value = 0.65
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(mr.outputs[0], mx.inputs['Factor'])
    mx.inputs[6].default_value = (*B.lin('#d0865e'), 1); mx.inputs[7].default_value = (*B.lin('#a49aa0'), 1)
    L.new(mx.outputs[2], p.inputs['Base Color'])
    p.inputs['Emission Color'].default_value = (*B.lin('#ffb07a'), 1); p.inputs['Emission Strength'].default_value = 0.12 * T.gain()
    T.add_haze(N, L, p); B._M['SmokeLightQ1'] = m; return m

# ------------------------------------------------------------------ street skins float ~2 m above the subdivided rock (world.py): fill the gap
def fill_skins(H, names=('WristTop', 'PalmTop')):
    """Solid stone plinth under each walkable skin, from the rock up to the skin's underside (no see-through gap at the edges)."""
    for nm in names:
        o = bpy.data.objects.get(nm)
        if not o: continue
        sx, sy = o.dimensions.x, o.dimensions.y
        T.box(nm + '_fill', (sx - 0.1, sy - 0.1, 3.4), (o.location.x, o.location.y, -1.7), W.stone_mat()).parent = H['root']

def stars(n=500, R=9000.0, seed=3):
    """Night sky stars: tiny glowing points on a far dome (instanced from one mesh)."""
    rr = random.Random(seed); Mst = B.glow('StarGlow', '#fff6e0', 12.0)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0); me = bpy.data.meshes.new('StarMesh'); bm.to_mesh(me); bm.free()
    me.materials.append(Mst)
    for i in range(n):
        a = rr.uniform(0, 2 * math.pi); el = math.asin(rr.uniform(0.12, 1.0))
        o = bpy.data.objects.new(f'star{i}', me); T.link(o)
        o.location = (R * math.cos(el) * math.cos(a), R * math.cos(el) * math.sin(a) - 400, R * math.sin(el)); o.scale = (rr.uniform(6, 16),) * 3
        o.visible_shadow = False

def drop_clouds_between(cam_pts, target, r=260.0, prefix='cloud'):
    """Delete world smoke clouds that would sit between the camera (any of cam_pts) and the target (e.g. the giant's face)."""
    from mathutils.geometry import intersect_point_line
    for o in [o for o in bpy.data.objects if o.name.startswith(prefix) and o.parent is None and o.type == 'EMPTY']:
        p = o.location
        for c in cam_pts:
            q, t = intersect_point_line(p, Vector(c), Vector(target))
            if 0.0 < t < 1.0 and (q - p).length < r:
                for ch in list(o.children): bpy.data.objects.remove(ch)
                bpy.data.objects.remove(o); break

# ------------------------------------------------------------------ surface detail (close-ups): tiled deck, packed-dirt wrist, slum clutter
def tile_mat(name='DeckTileQ1', c1='#f7f1e3', c2='#e9dcc2', grout='#c9b48e', scale=0.5):
    """Square stone tiles with grout lines (object space, 1 tile = 1/scale m)."""
    if name in B._M: return B._M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    p = N['Principled BSDF']; p.inputs['Roughness'].default_value = 0.35
    tc = N.new('ShaderNodeTexCoord'); br = N.new('ShaderNodeTexBrick'); L.new(tc.outputs['Object'], br.inputs['Vector'])
    br.offset = 0.0; br.inputs['Scale'].default_value = scale; br.inputs['Mortar Size'].default_value = 0.02; br.inputs['Brick Width'].default_value = 1.0; br.inputs['Row Height'].default_value = 1.0
    br.inputs['Color1'].default_value = (*B.lin(c1), 1); br.inputs['Color2'].default_value = (*B.lin(c2), 1); br.inputs['Mortar'].default_value = (*B.lin(grout), 1)
    L.new(br.outputs['Color'], p.inputs['Base Color'])
    T.add_haze(N, L, p); B._M[name] = m; return m

def dirt_mat(name='WristDirtQ1'):
    """Packed dirt street: patchy browns, darker wet stains, scattered pale pebbles (object space)."""
    if name in B._M: return B._M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    p = N['Principled BSDF']; p.inputs['Roughness'].default_value = 0.95
    tc = N.new('ShaderNodeTexCoord')
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.9; nz.inputs['Detail'].default_value = 8; L.new(tc.outputs['Object'], nz.inputs['Vector'])
    ramp = N.new('ShaderNodeValToRGB'); L.new(nz.outputs['Fac'], ramp.inputs['Fac']); e = ramp.color_ramp.elements
    e[0].position = 0.38; e[0].color = (*B.lin('#4a3628'), 1); e[1].position = 0.62; e[1].color = (*B.lin('#a8896a'), 1)
    mid = e.new(0.5); mid.color = (*B.lin('#7a6048'), 1)
    vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 3.5; L.new(tc.outputs['Object'], vo.inputs['Vector'])
    peb = N.new('ShaderNodeMapRange'); L.new(vo.outputs['Distance'], peb.inputs['Value']); peb.inputs['From Min'].default_value = 0.12; peb.inputs['From Max'].default_value = 0.08
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(peb.outputs[0], mx.inputs['Factor']); L.new(ramp.outputs['Color'], mx.inputs[6]); mx.inputs[7].default_value = (*B.lin('#b9a88e'), 1)
    L.new(mx.outputs[2], p.inputs['Base Color'])
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.6; L.new(nz.outputs['Fac'], bump.inputs['Height']); L.new(bump.outputs['Normal'], p.inputs['Normal'])
    T.add_haze(N, L, p); B._M[name] = m; return m

def retex(obj_name, mat):
    o = bpy.data.objects.get(obj_name)
    if o: o.data.materials.clear(); o.data.materials.append(mat)

def slum_clutter(H, spots, seed=1):
    """Crates, barrels, buckets, sacks, a hand cart on the wrist (hand space spots (x, y, kind, rot_deg)); all on the ground z 0.4."""
    R = H['root']; Mw = M('CrateWood', '#9a7048', rough=0.85); Mb = M('BarrelWood', '#7a4f30', rough=0.8); Mr = M('BarrelHoop', '#3a3a3c', metal=0.5)
    Mk = M('Bucket', '#8d9aa3', rough=0.5, metal=0.4); Ms = M('Sack', '#c9b38a', rough=1.0)
    for i, (x, y, kind, rz) in enumerate(spots):
        if kind == 'crate':
            B.rbox(f'crate{i}', (0.9, 0.9, 0.8), (x, y, 0.8), Mw, R, 0.04, rot=(0, 0, rad(rz)))
            if i % 2: B.rbox(f'crate{i}b', (0.7, 0.7, 0.6), (x + 0.05, y, 1.5), Mw, R, 0.04, rot=(0, 0, rad(rz + 20)))
        elif kind == 'barrel':
            T.cyl(f'barrel{i}', 0.42, 0.42, 1.0, (x, y, 0.9), Mb, seg=14).parent = R
            for z in (0.62, 1.18): T.cyl(f'hoop{i}_{z}', 0.44, 0.44, 0.06, (x, y, z), Mr, seg=14).parent = R
        elif kind == 'bucket':
            T.cyl(f'bucket{i}', 0.22, 0.17, 0.35, (x, y, 0.575), Mk, seg=12).parent = R
        elif kind == 'sack':
            T.sphere(f'sack{i}', 0.4, (x, y, 0.7), Ms, (1.0, 0.8, 0.75), seg=12, ring=8).parent = R
        elif kind == 'cart':
            c = B.empty(f'cart{i}', (x, y, 0.4), R, (0, 0, rad(rz)))
            B.rbox(f'cartbed{i}', (1.4, 2.2, 0.5), (0, 0, 0.75), Mw, c, 0.04)
            for sx in (-1, 1): T.cyl(f'cartw{i}{sx}', 0.42, 0.42, 0.1, (sx * 0.78, 0, 0.42), Mb, seg=14, rot=(0, rad(90), 0)).parent = c
            for sx in (-1, 1): T.cyl(f'carth{i}{sx}', 0.04, 0.04, 1.4, (sx * 0.5, -1.7, 0.95), Mw, seg=6, rot=(rad(80), 0, 0)).parent = c
            for k in range(3): T.sphere(f'cartsack{i}{k}', 0.32, (-0.35 + k * 0.35, 0.3 - 0.3 * k, 1.2), Ms, (1, 0.8, 0.7), seg=10, ring=6).parent = c

# ------------------------------------------------------------------ night look for shot 03 (lead 2026-12-14: deep purple-blue sky, moonlit clouds)
def night_sky(zenith='#121a52', mid='#2e2466', horizon='#7a3a6a', strength=1.35, amb='#3a3f7a', amb_strength=0.55):
    """Replace B.night's flat navy with a gradient dome (camera rays) + a cool ambient for everything else."""
    w = bpy.context.scene.world; nt = w.node_tree; nt.nodes.clear(); N, L = nt.nodes, nt.links
    o = N.new('ShaderNodeOutputWorld'); bg = N.new('ShaderNodeBackground'); ab = N.new('ShaderNodeBackground')
    tc = N.new('ShaderNodeTexCoord'); nrm = N.new('ShaderNodeVectorMath'); nrm.operation = 'NORMALIZE'; L.new(tc.outputs['Generated'], nrm.inputs[0])
    sp = N.new('ShaderNodeSeparateXYZ'); L.new(nrm.outputs[0], sp.inputs[0])
    ramp = N.new('ShaderNodeValToRGB'); e = ramp.color_ramp.elements
    e[0].position = 0.0; e[0].color = (*B.lin(horizon), 1); e[1].position = 0.6; e[1].color = (*B.lin(zenith), 1)
    m = e.new(0.14); m.color = (*B.lin(mid), 1)
    L.new(sp.outputs['Z'], ramp.inputs['Fac']); L.new(ramp.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = strength
    ab.inputs['Color'].default_value = (*B.lin(amb), 1); ab.inputs['Strength'].default_value = amb_strength
    lp = N.new('ShaderNodeLightPath'); mx = N.new('ShaderNodeMixShader')
    L.new(lp.outputs['Is Camera Ray'], mx.inputs['Fac']); L.new(ab.outputs[0], mx.inputs[1]); L.new(bg.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs['Surface'])

def moon_clouds(n=7, seed=21):
    """Moonlit clouds: pale lilac tops, warm lava-lit bellies, soft glow."""
    if 'MoonCloud' not in B._M:
        m = bpy.data.materials.new('MoonCloud'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
        p = N['Principled BSDF']; p.inputs['Roughness'].default_value = 1.0
        tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0])
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(sp.outputs['Z'], mx.inputs['Factor'])
        mx.inputs[6].default_value = (*B.lin('#b0607a'), 1); mx.inputs[7].default_value = (*B.lin('#aab0e0'), 1)
        L.new(mx.outputs[2], p.inputs['Base Color']); L.new(mx.outputs[2], p.inputs['Emission Color'])
        p.inputs['Emission Strength'].default_value = 0.16 * T.gain(); B._M['MoonCloud'] = m
    cl = B.clouds(centre=(0, -400, 0), n=n, r=(700, 2600), z=(380, 700), size=(80, 160), seed=seed)
    for root in cl:
        for c in root.children: c.data.materials.clear(); c.data.materials.append(B._M['MoonCloud'])
    return cl

def ruler_panel(H, y0=-42.6, y1=-34.6, z0=-3.6, z1=-12.6, step=0.5, c='#3a302c'):
    """A painted dark panel behind the ruler (following the rounded rock), so the giant's glowing cracks don't fight the numbers."""
    bpy.context.view_layer.update(); deps = bpy.context.evaluated_depsgraph_get()
    wr = bpy.data.objects['Wrist']; we = wr.evaluated_get(deps); mw = wr.matrix_world; inv = mw.inverted(); Rm = H['root'].matrix_world; Ri = Rm.inverted()
    ny = int(round((y1 - y0) / step)) + 1; nz = int(round((z0 - z1) / step)) + 1; grid = []
    for iz in range(nz):
        row = []
        for iy in range(ny):
            y = y0 + iy * step; z = z0 - iz * step
            o = inv @ (Rm @ Vector((-120, y, z))); d = (inv.to_3x3() @ (Rm.to_3x3() @ Vector((1, 0, 0)))).normalized()
            ok, loc, nrm, idx = we.ray_cast(o, d)
            p = Ri @ (mw @ loc); n = (Ri.to_3x3() @ (mw.to_3x3() @ nrm)).normalized()
            row.append(p + n * 0.025)
        grid.append(row)
    bm = bmesh.new(); vv = [[bm.verts.new(p) for p in row] for row in grid]
    for iz in range(nz - 1):
        for iy in range(ny - 1): bm.faces.new((vv[iz][iy], vv[iz][iy + 1], vv[iz + 1][iy + 1], vv[iz + 1][iy]))
    o = T.mesh_obj('RulerPanel', bm, M('RulerPanelPaint', c, rough=0.8)); o.parent = H['root']
    for k in range(1, 4):            # lift the marks/numbers clear of the panel
        for nm in (f'num{k}', f'rulermark{k}'):
            ob = bpy.data.objects.get(nm)
            if ob: ob.location.x -= 0.04
    return o

def rock_mat(name='WristRockQ1'):
    """Close-up stone for the street plinth: mottled grey-brown with fine dark cracks and a few faint hot seams."""
    if name in B._M: return B._M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    p = N['Principled BSDF']; p.inputs['Roughness'].default_value = 0.9
    tc = N.new('ShaderNodeTexCoord')
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.6; nz.inputs['Detail'].default_value = 6; L.new(tc.outputs['Object'], nz.inputs['Vector'])
    col = N.new('ShaderNodeMix'); col.data_type = 'RGBA'; L.new(nz.outputs['Fac'], col.inputs['Factor'])
    col.inputs[6].default_value = (*B.lin('#5e544b'), 1); col.inputs[7].default_value = (*B.lin('#9a8a76'), 1)
    vo = N.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 0.45; L.new(tc.outputs['Object'], vo.inputs['Vector'])
    cr = N.new('ShaderNodeMapRange'); L.new(vo.outputs['Distance'], cr.inputs['Value']); cr.inputs['From Min'].default_value = 0.015; cr.inputs['From Max'].default_value = 0.04
    cr.inputs['To Min'].default_value = 1.0; cr.inputs['To Max'].default_value = 0.0
    c2 = N.new('ShaderNodeMix'); c2.data_type = 'RGBA'; L.new(cr.outputs[0], c2.inputs['Factor']); L.new(col.outputs[2], c2.inputs[6]); c2.inputs[7].default_value = (*B.lin('#2a211c'), 1)
    L.new(c2.outputs[2], p.inputs['Base Color'])
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.5; L.new(nz.outputs['Fac'], bump.inputs['Height']); L.new(bump.outputs['Normal'], p.inputs['Normal'])
    T.add_haze(N, L, p); B._M[name] = m; return m

def lava_lap(name, loc, size=(3.2, 24.0, 0.32), f0=1, f1=45, amp=0.22, period=10):
    """Bright molten rim where the lava meets the rock (world space, fixed level, small lapping bob)."""
    o = T.sphere(name, 1.0, loc, B.glow('LavaLapGlow', '#ffa53a', 7.0), size, seg=32, ring=12)
    f = f0; k = 0
    while f <= f1 + period:
        o.location.z = loc[2] + (amp if k % 2 else -amp * 0.5); o.keyframe_insert('location', index=2, frame=f); f += period // 2; k += 1
    return o
