"""Story helpers for shots 13-15 (q4): the night bedroom floor after the shatter.   import kit_q4 as K
Built on world.py (room mode). Town-scale debris (1 m = 1 m) lies in a FLATTENED CLEARING of the giant carpet around TC (0, -360);
the standing tufts (7 m) ring it. Rug top z = Z0.
  K.floor_set(...)      carpet (standing tufts annulus + flattened tufts in the clearing; keyable 'Tremble'/'Time'), debris, lights
  K.debris()            houses on their sides, snapped clock tower, toppled lit Christmas tree, lamp post, gifts, glass shards
  K.broken_base()       the globe base the giant kid holds (wood + gold band + snow disc + jagged glass rim + one big shard)
  K.kneel_kid()         W.giant_kid() kneeling on his heels, facing +Y (toward the town), hands on the base
  K.bigdog_extras(d)    teeth, palate + black throat, nostrils, glowing eye glints for W.dog('bigdog', 600)
  K.ground(c, z)        shift a Blocky's root so its lowest part touches z
  K.cam_roll(cam, f, deg) roll the camera about its view axis after T.cam_key at frame f
Note (world.py bug, worked around here): W.carpet's base disc sits exactly on R_rug's top (z-fighting); our tufts have no base disc.
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Euler
import world as W
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A

rad = math.radians
M = B.mat
Z0 = W.FLOOR_Z + 0.01 * W.S_ROOM          # rug top (-466.5)
TC = Vector((0.0, -360.0, Z0))            # where the town landed
CLEAR_R = 34.0                            # flattened clearing radius
ME = Vector((3.0, -345.0, Z0))            # where I stand (rel to TC: (3, 15))
KID = Vector((0.0, -900.0, Z0))           # giant kid kneels here, facing +Y (toward the town)


def rel(x, y, z=0.0): return Vector((TC.x + x, TC.y + y, Z0 + z))

# ------------------------------------------------------------------------------------------------ carpet tufts
def tufts(name, bm, pile=7.0, density=1.4, seed=4, flat=False):
    """GN tufts on the faces of bm (world xy, z = 0) at the rug top. flat=True: tufts pressed flat (lying, random direction).
    Keyable value nodes 'Tremble' (0 = still) and 'Time' (drives the tremble noise)."""
    o = T.mesh_obj(name, bm); o.location = (0, 0, Z0)
    ng = bpy.data.node_groups.new(name + 'GN', 'GeometryNodeTree'); I = ng.interface
    I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N, L = ng.nodes, ng.links; gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    dp = N.new('GeometryNodeDistributePointsOnFaces'); dp.inputs['Density'].default_value = density; dp.inputs['Seed'].default_value = seed
    L.new(gi.outputs[0], dp.inputs['Mesh'])
    cn = N.new('GeometryNodeMeshCone'); cn.inputs['Vertices'].default_value = 7
    cn.inputs['Radius Top'].default_value = 0.35; cn.inputs['Radius Bottom'].default_value = 0.6; cn.inputs['Depth'].default_value = pile
    tr = N.new('GeometryNodeTransform'); L.new(cn.outputs['Mesh'], tr.inputs['Geometry']); tr.inputs['Translation'].default_value = (0, 0, pile / 2)
    if flat: tr.inputs['Scale'].default_value = (0.28, 0.28, 1.0)
    sm = N.new('GeometryNodeSetMaterial'); L.new(tr.outputs[0], sm.inputs['Geometry'])
    sm.inputs['Material'].default_value = M('RugTuftQ4' if not flat else 'RugTuftFlat', '#5b6fa8' if not flat else '#52639a', rough=0.95)
    rr = N.new('FunctionNodeRandomValue'); rr.data_type = 'FLOAT_VECTOR'
    if flat: rr.inputs['Min'].default_value = (1.47, -0.1, 0); rr.inputs['Max'].default_value = (1.57, 0.1, 6.28)
    else: rr.inputs['Min'].default_value = (-0.25, -0.25, 0); rr.inputs['Max'].default_value = (0.25, 0.25, 6.28)
    # tremble: 4D noise per point (W = Time) * Tremble, on X/Y only
    v_tr = N.new('ShaderNodeValue'); v_tr.name = 'Tremble'; v_tr.outputs[0].default_value = 0.0
    v_t = N.new('ShaderNodeValue'); v_t.name = 'Time'
    pos = N.new('GeometryNodeInputPosition')
    nz = N.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'; nz.inputs['Scale'].default_value = 0.9; nz.inputs['Detail'].default_value = 0.0
    L.new(pos.outputs[0], nz.inputs['Vector']); L.new(v_t.outputs[0], nz.inputs['W'])
    sub = N.new('ShaderNodeVectorMath'); sub.operation = 'SUBTRACT'; L.new(nz.outputs['Color'], sub.inputs[0]); sub.inputs[1].default_value = (0.5, 0.5, 0.5)
    mk = N.new('ShaderNodeVectorMath'); mk.operation = 'MULTIPLY'; L.new(sub.outputs[0], mk.inputs[0]); mk.inputs[1].default_value = (1.0, 1.0, 0.0)
    sc = N.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; L.new(mk.outputs[0], sc.inputs[0]); L.new(v_tr.outputs[0], sc.inputs['Scale'])
    ad = N.new('ShaderNodeVectorMath'); ad.operation = 'ADD'; L.new(rr.outputs['Value'], ad.inputs[0]); L.new(sc.outputs[0], ad.inputs[1])
    rs = N.new('FunctionNodeRandomValue'); rs.data_type = 'FLOAT'; rs.inputs['Min'].default_value = 0.7; rs.inputs['Max'].default_value = 1.25
    ip = N.new('GeometryNodeInstanceOnPoints'); L.new(dp.outputs['Points'], ip.inputs['Points']); L.new(sm.outputs[0], ip.inputs['Instance'])
    L.new(ad.outputs[0], ip.inputs['Rotation']); L.new(rs.outputs['Value'], ip.inputs['Scale'])
    L.new(ip.outputs[0], go.inputs[0])
    o.modifiers.new('GN', 'NODES').node_group = ng
    try: o.cycles.use_motion_blur = False          # 50k+ instances with keyed tremble: motion blur on them x3 render time
    except Exception: pass
    return o

def tuft_set(o, f, tremble=None, t=None):
    N = o.modifiers['GN'].node_group.nodes
    for k, v in (('Tremble', tremble), ('Time', t)):
        if v is None: continue
        N[k].outputs[0].default_value = v; N[k].outputs[0].keyframe_insert('default_value', frame=f)

def clear_r(a):
    """Clearing edge radius at angle a (ragged), with the skid channel the town gouged toward +Y (the desk) as it landed."""
    da = (a - math.pi / 2 + math.pi) % (2 * math.pi) - math.pi
    return CLEAR_R + 62.0 * math.exp(-(da / 0.32) ** 2) + 3.0 * math.sin(a * 3 + 0.7) + 1.8 * math.sin(a * 7 + 2.0) + 1.0 * math.sin(a * 13)

def carpet_bms(r_out=150.0, keep=(), nr=40, ns=96):
    """bmeshes (world xy) for the standing tufts (clearing edge .. r_out) and the flattened tufts (inside the clearing),
    minus small keep-clear discs keep = [(x, y, r)] (feet, debris footprints)."""
    st, fl = bmesh.new(), bmesh.new()
    def ok(x, y): return all(math.hypot(x - kx, y - ky) > kr for kx, ky, kr in keep)
    for i in range(nr):
        for j in range(ns):
            a0, a1 = 2 * math.pi * j / ns, 2 * math.pi * (j + 1) / ns
            def P(t, a):
                r0 = clear_r(a); r = r0 + (max(r_out, r0 + 50.0) - r0) * t
                return (TC.x + r * math.cos(a), TC.y + r * math.sin(a), 0.0)
            t0, t1 = (i / nr) ** 1.6, ((i + 1) / nr) ** 1.6
            q = [P(t0, a0), P(t1, a0), P(t1, a1), P(t0, a1)]
            st.faces.new([st.verts.new(p) for p in q])
    # flattened: polar grid inside the clearing
    for i in range(14):
        for j in range(48):
            a0, a1 = 2 * math.pi * j / 48, 2 * math.pi * (j + 1) / 48
            def Q(t, a):
                r = clear_r(a) * t; return (TC.x + r * math.cos(a), TC.y + r * math.sin(a), 0.0)
            t0, t1 = i / 14, (i + 1) / 14
            q = [Q(t0, a0), Q(t1, a0), Q(t1, a1), Q(t0, a1)]
            cx = sum(p[0] for p in q) / 4; cy = sum(p[1] for p in q) / 4
            if ok(cx, cy): fl.faces.new([fl.verts.new(p) for p in q])
    return st, fl

def rug_mat():
    """Rug top with matted-fibre noise (colour variation + bump) so the flattened clearing doesn't read as plastic."""
    if 'RugQ4' in B._M: return B._M['RugQ4']
    m = bpy.data.materials.new('RugQ4'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; p = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.6; nz.inputs['Detail'].default_value = 6
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(nz.outputs['Factor'], mx.inputs['Factor'])
    mx.inputs[6].default_value = (*B.lin('#46578a'), 1); mx.inputs[7].default_value = (*B.lin('#6577b0'), 1); L.new(mx.outputs[2], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.95
    n2 = N.new('ShaderNodeTexWave'); n2.inputs['Scale'].default_value = 0.9; n2.inputs['Distortion'].default_value = 6.0; L.new(tc.outputs['Object'], n2.inputs['Vector'])
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.5; L.new(n2.outputs['Fac'], bump.inputs['Height']); L.new(bump.outputs[0], p.inputs['Normal'])
    T.add_haze(N, L, p); B._M['RugQ4'] = m; return m

# ------------------------------------------------------------------------------------------------ debris
HOUSES = [  # (name, rel xy, rot_z, tip (x, y deg), wall, roof, w, d, lift)
    ('dh0', (-12.0, -15.0), 30, (-75, 0), '#e8b86a', '#7a2e2e', 10, 8, 4.0),     # on its side (my street's yellow house)
    ('dh1', (15.0, -14.0), 125, (0, -90), '#9cc3d5', '#2c3e50', 10, 8, 5.0),   # on its other side
    ('dh2', (-21.0, 13.0), 110, (100, 0), '#e9a7a0', '#4e342e', 9, 7, 4.2),    # flipped on its back-ish
    ('dh3', (22.0, 9.0), 200, (0, 90), '#b9d39b', '#24323f', 9, 7, 4.5),
]

def debris(lit=True, which=('houses', 'tower', 'tree', 'lamp', 'gifts', 'shards')):
    """The town's wreckage in the clearing (positions fixed so shots 13-15 match). Returns dict of root objects."""
    D = {}
    if 'houses' in which:
        for nm, (x, y), rz, (tx, ty), wc, rc, w, d, lift in HOUSES:
            root = W.snow_house(nm, (0, 0, 0), 0, wc, rc, w=w, d=d, seed=len(nm) + int(x), ropes=False)
            piv = B.empty(nm + '_piv', tuple(rel(x, y, lift)), rot=(rad(tx), rad(ty), rad(rz)))
            root.parent = piv; root.location = (0, -d / 2, -0.0)      # centre the footprint on the pivot (front at -d/2)
            for x in ('_path', '_step'):
                o = bpy.data.objects.get(nm + x)
                if o: bpy.data.objects.remove(o, do_unlink=True)
            D[nm] = piv
    if 'tower' in which:
        D.update(snapped_tower())
    if 'tree' in which:
        tr = W.xmas_tree('DXTree', (0, 0, 0), h=8.5)
        for k in range(7):                       # the presents spilled on the carpet
            g = bpy.data.objects.get(f'DXTree_gift{k}')
            if g:
                mw = g.matrix_world.copy(); g.parent = None
                g.location = tuple(rel(-4.0 + (k % 4) * 2.4, 0.5 + (k // 4) * 3.0 + (k % 2) * 0.8, 0.35))
                g.rotation_euler = (rad(90 * (k % 2)), 0, k * 0.9)
        piv = B.empty('DXTree_piv', tuple(rel(-3.0, -3.0, 2.3)), rot=(0, rad(-84), rad(-20)))
        tr.parent = piv; tr.location = (0, 0, -0.5); D['tree'] = piv
    if 'lamp' in which:
        lp = B.empty('DLamp_piv', tuple(rel(6.0, -7.0, 0.35)), rot=(rad(88), 0, rad(-120)))
        W.street_lamp('dlamp', (0, 0, 0), 0, lp); D['lamp'] = lp
    if 'shards' in which:
        D['shards'] = shards()
    return D

def snapped_tower(snap=11.0):
    """W.clock_tower split at z=snap: stump stands at rel(9, 20); the top (clock + belfry) lies on the carpet at rel(16, 30)."""
    stump = B.empty('DTower_stump', tuple(rel(13.0, 28.0, 0)), rot=(0, 0, rad(12)))
    root = W.clock_tower(stump)
    top = B.empty('DTower_top', tuple(rel(13.0, 6.0, 2.75)), rot=(rad(-90), 0, rad(-28)))   # lies along the carpet, clock up
    mw_top = None
    for o in list(root.children):
        z = o.location.z
        if o.name == 'Tw_shaft':
            bpy.data.objects.remove(o, do_unlink=True); continue
        if z > snap:
            o.parent = top; o.location = (o.location.x, o.location.y, z - snap)
    Mb = bpy.data.materials.get('TowerBrick')
    B.rbox('Tw_shaftA', (4.6, 4.6, snap - 3.0), (0, 0, (3.0 + snap) / 2), Mb, root, 0.06)
    B.rbox('Tw_shaftB', (4.6, 4.6, 24.0 - snap), (0, 0, (24.0 - snap) / 2), Mb, top, 0.06)
    r = random.Random(3)
    for k in range(9):          # jagged brick teeth on both break faces + rubble
        x, y = r.uniform(-1.9, 1.9), r.uniform(-1.9, 1.9); hgt = r.uniform(0.4, 1.6)
        B.rbox(f'Tw_jagA{k}', (r.uniform(0.8, 1.6), r.uniform(0.8, 1.6), hgt), (x, y, snap + hgt / 2 - 0.1), Mb, root, 0.04, rot=(0, 0, r.uniform(0, 1)))
        B.rbox(f'Tw_jagB{k}', (r.uniform(0.8, 1.6), r.uniform(0.8, 1.6), hgt), (x, y, -hgt / 2 + 0.1), Mb, top, 0.04, rot=(0, 0, r.uniform(0, 1)))
    for k in range(10):
        a = r.uniform(0, 6.28); d = r.uniform(3.5, 9.0)
        B.rbox(f'Tw_rubble{k}', (r.uniform(0.5, 1.2),) * 3, tuple(rel(13.0 + d * math.cos(a), 28.0 + d * math.sin(a), 0.3)), Mb, None, 0.05,
               rot=(r.uniform(0, 3), r.uniform(0, 3), r.uniform(0, 3)))
    return dict(stump=stump, top=top)

def shards(n=14, seed=7):
    """Curved glass shards stuck in / lying on the carpet (glass sky material + a bright edge line)."""
    r = random.Random(seed); out = []
    Me = M('ShardEdge', '#dff4ff', rough=0.2, emit=1.2, haze=False)
    for k in range(n):
        a = r.uniform(0, 6.28); d = r.uniform(6, 30)
        if math.hypot(TC.x + d * math.cos(a) - ME.x, TC.y + d * math.sin(a) - ME.y) < 4: d += 6
        s = r.uniform(1.5, 4.5)
        pts = [(0, 0, 0), (s * r.uniform(0.5, 1.0), 0, s * r.uniform(0.2, 0.5)), (s * r.uniform(0.1, 0.4), 0, s * r.uniform(0.9, 1.6))]
        o = T.tri_obj(f'Shard{k}', pts, [(0, 1, 2)], W.glass_mat(), None, solid=0.12)
        W.cam_only(o); o.visible_transmission = True
        T.tube(f'Shard{k}_e', [Vector(p) for p in (pts + [pts[0]])], 0.03, Me, o)
        o.location = tuple(rel(d * math.cos(a), d * math.sin(a), -0.3)); o.rotation_euler = (r.uniform(-0.5, 0.5), r.uniform(-0.6, 0.6), r.uniform(0, 6.28))
        out.append(o)
    return out

def floor_set(keep=(), r_out=80.0, debris_on=True, which=None):
    """Room-mode floor: bedroom + carpet tufts (standing + flattened) + debris. Returns dict."""
    W.bedroom()
    rug = bpy.data.objects.get('R_rug')
    if rug: rug.data.materials[0] = rug_mat()
    st_bm, fl_bm = carpet_bms(r_out, keep=list(keep) + [(ME.x, ME.y, 1.6)])
    S = dict(stand=tufts('CarpetStand', st_bm, density=1.4, seed=4), flat=tufts('CarpetFlat', fl_bm, pile=4.0, density=0.9, seed=5, flat=True))
    if debris_on: S.update(debris(which=which) if which else debris())
    return S

# ------------------------------------------------------------------------------------------------ the broken base
BASE_S = 2.0          # the base is a 17 cm toy in a 1300 m kid's hand: a bit bigger so it reads between his block hands

def broken_glass_mat():
    """Thick broken glass seen from 600 m: transparent with a strong icy fresnel sheen + faint blue glow so the jagged rim reads."""
    if 'BrokenGlass' in B._M: return B._M['BrokenGlass']
    m = bpy.data.materials.new('BrokenGlass'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial'); tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (0.85, 0.93, 1.0, 1)
    gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.08; gl.inputs['Color'].default_value = (0.85, 0.93, 1.0, 1)
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (0.55, 0.75, 1.0, 1); em.inputs['Strength'].default_value = 0.22 * T.gain()
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    ad = N.new('ShaderNodeMath'); ad.operation = 'ADD'; ad.use_clamp = True; L.new(lw.outputs['Fresnel'], ad.inputs[0]); ad.inputs[1].default_value = 0.18
    mx = N.new('ShaderNodeMixShader'); L.new(ad.outputs[0], mx.inputs['Fac']); L.new(tr.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2])
    a2 = N.new('ShaderNodeAddShader'); L.new(mx.outputs[0], a2.inputs[0]); L.new(em.outputs[0], a2.inputs[1])
    L.new(a2.outputs[0], out.inputs[0]); B._M['BrokenGlass'] = m; return m

def broken_base(name='BrokenBase'):
    """Globe base (world.py proportions x BASE_S), origin at the base BOTTOM centre; snow disc on top with a few leftovers,
    jagged glass rim (the sphere cut at random heights) + one tall shard. Returns the root empty."""
    s = BASE_S; root = B.empty(name)
    RG0 = W.RG0; Mw = M('BaseWood', '#3a2218', rough=0.35); Mg = M('BaseGold', '#c9a04a', rough=0.25, metal=0.9)
    T.cyl(name + '_wood', (RG0 + 2.5) * s, (RG0 + 6.0) * s, 20.0 * s, (0, 0, 10.0 * s), Mw, seg=72).parent = root
    T.cyl(name + '_band', (RG0 + 3.6) * s, (RG0 + 3.6) * s, 3.0 * s, (0, 0, 16.5 * s), Mg, seg=72).parent = root
    T.cyl(name + '_foot', (RG0 + 7.0) * s, (RG0 + 7.0) * s, 2.5 * s, (0, 0, 1.25 * s), Mg, seg=72).parent = root
    T.cyl(name + '_felt', (RG0 + 6.6) * s, (RG0 + 6.6) * s, 0.4 * s, (0, 0, -0.15 * s), M('BaseFelt', '#7a5a3c', rough=0.95), seg=72).parent = root
    T.cyl(name + '_lip', (RG0 + 1.2) * s, (RG0 + 2.6) * s, 2.2 * s, (0, 0, 20.9 * s), Mw, seg=72).parent = root
    T.cyl(name + '_snow', RG0 * s, RG0 * s, 1.6 * s, (0, 0, 21.4 * s), W.snow_mat(), seg=72).parent = root
    # torn patches where the houses were ripped off (dark holes) + a couple of leftover pines
    r = random.Random(11); Mh = M('BaseTorn', '#9aa3b8', rough=0.9)
    for k in range(7):
        a = r.uniform(0, 6.28); d = r.uniform(12, 36) * s
        T.cyl(f'{name}_torn{k}', r.uniform(3, 6) * s, r.uniform(3, 6) * s, 0.3 * s, (d * math.cos(a), d * math.sin(a), 22.25 * s), Mh, seg=9).parent = root
    for k in range(3):
        a = r.uniform(0, 6.28); d = r.uniform(18, 38) * s
        W.pine(f'{name}_pine{k}', (d * math.cos(a), d * math.sin(a), 22.2 * s), 6.0 * s, k + 20, root)
    # jagged glass rim: sphere (radius RG, centre 14 below the ground) from the ground up to a ragged edge
    Mgl = broken_glass_mat(); Me = M('RimEdge', '#e8f7ff', rough=0.2, emit=1.6, haze=False)
    zc = 22.2 * s - 14.0 * s; R = 48.0 * s; n = 120; bm = bmesh.new(); edge = []
    hts = []
    for j in range(n):
        u = j / n; base = 6.0 + 5.0 * math.sin(u * 6.28 * 3 + 1) + 3.0 * math.sin(u * 6.28 * 7)
        if j % 2: base += r.uniform(3.0, 9.0)        # teeth
        if 0.30 < u < 0.36: base += 26.0 * math.sin((u - 0.30) / 0.06 * math.pi)   # the big shard
        hts.append(max(2.5, base) * s)
    def sp(a, hz):            # point on the sphere at height hz above the ground, angle a
        z = 14.0 * s + hz; rr = math.sqrt(max(R * R - z * z, 1.0))
        return Vector((rr * math.cos(a), rr * math.sin(a), zc + z))
    rows = 4; vv = []
    for j in range(n):
        a = 2 * math.pi * j / n; col = []
        for i in range(rows + 1):
            col.append(bm.verts.new(sp(a, hts[j] * i / rows)))
        vv.append(col); edge.append(sp(a, hts[j]))
    for j in range(n):
        for i in range(rows):
            bm.faces.new((vv[j][i], vv[(j + 1) % n][i], vv[(j + 1) % n][i + 1], vv[j][i + 1]))
    rim = T.mesh_obj(name + '_rim', bm, Mgl, smooth=True); rim.parent = root; rim.visible_shadow = False
    rim.modifiers.new('s', 'SOLIDIFY').thickness = 0.6 * s
    T.tube(name + '_rimedge', edge + [edge[0]], 1.4 * s, Me, root)
    root['top_z'] = 22.2 * s
    return root

# ------------------------------------------------------------------------------------------------ the giant kid, kneeling
def ground(c, z, parts=None):
    """Move c.root in z so the lowest vertex of its body parts sits at z (bbox corners, world)."""
    bpy.context.view_layer.update(); lo = 1e9
    for p in (parts or c.parts):
        for v in p.bound_box: lo = min(lo, (p.matrix_world @ Vector(v)).z)
    c.root.location.z += z - lo; bpy.context.view_layer.update()

KNEEL = dict(ll=(78, 5), rl=(78, 5), lk=168, rk=168, body=(6, 0, 0), head=(26, 0, 0))

def kid_pose(c, f, base_c, side_off, pose=None, expr=None, head=None, bend=None):
    """Kneeling kid at KID facing +Y, both hands on the base sides (base_c = base centre, side_off = half width + hand gap).
    Solves each arm with A.reach_grid (root fixed)."""
    d = dict(KNEEL); d.update(pose or {})
    if head is not None: d['head'] = head
    c.root.location = KID; c.root.rotation_euler = (0, 0, rad(180)); c.pose(**d); ground(c, Z0, [c.parts[i] for i in range(len(c.parts))])
    xL = Vector((-side_off, 0, 0)); xR = Vector((side_off, 0, 0))        # kid's left (+X local) = world -X when facing +Y
    mL, fL, oL, bL = A.reach_grid(c, 'L', base_c + xL, fwds=range(10, 131, 5), outs=range(-60, 41, 5), bends=(0, 20, 40, 60, 80), **d)
    d['la'] = (fL, oL); d['le'] = bL
    mR, fR, oR, bR = A.reach_grid(c, 'R', base_c + xR, fwds=range(10, 131, 5), outs=range(-60, 41, 5), bends=(0, 20, 40, 60, 80), **d)
    d['ra'] = (fR, oR); d['re'] = bR; c.pose(**d)
    c.key(f)
    if expr: c.face(f, expr)
    return mL, mR, d

def kid_key(c, f, d, head=None, expr=None):
    """Re-key the solved kneel pose d with a new head (hands stay on the base)."""
    dd = dict(d)
    if head is not None: dd['head'] = head
    c.root.location = KID; c.root.rotation_euler = (0, 0, rad(180)); c.pose(**dd); ground(c, Z0); c.key(f)
    if expr: c.face(f, expr)

# ------------------------------------------------------------------------------------------------ the giant dog extras
def bigdog_extras(d):
    """Teeth, dark palate + black throat (for the push into the mouth), nostrils, glowing eye glints."""
    u = d['u']; head, jaw = d['head'], d['jaw']; nm = d['root'].name
    Mt = M('DogTooth', '#f4efe2', rough=0.35); Mp = M('DogPalate', '#3a0d12', rough=0.6, haze=False); Mk = M('Throat', '#020102', rough=1.0, haze=False)
    for k, x in enumerate((-0.15, -0.09, -0.03, 0.03, 0.09, 0.15)):
        big = abs(x) > 0.12; L = 0.075 if big else 0.04
        B.rbox(f'{nm}_ut{k}', (0.035 * u, 0.035 * u, L * u), (x * u, -0.71 * u, -0.06 * u - L * u / 2), Mt, head, 0.01 * u)
        B.rbox(f'{nm}_lt{k}', (0.035 * u, 0.035 * u, L * 0.8 * u), (x * u, -0.32 * u, 0.02 * u + L * 0.4 * u), Mt, jaw, 0.01 * u)
    B.rbox(f'{nm}_palate', (0.33 * u, 0.36 * u, 0.012 * u), (0, -0.56 * u, -0.066 * u), Mp, head, 0.004 * u)
    B.rbox(f'{nm}_throat', (0.34 * u, 0.04 * u, 0.3 * u), (0, -0.37 * u, -0.2 * u), Mk, head, 0.0)
    B.rbox(f'{nm}_throat2', (0.3 * u, 0.3 * u, 0.02 * u), (0, -0.25 * u, -0.07 * u), Mk, head, 0.0)
    nos = []
    for sx in (-1, 1):
        o = T.sphere(f'{nm}_nostril{sx}', 1.0, (sx * 0.045 * u, -0.805 * u, 0.14 * u), M('Nostril', '#000000', rough=0.9, haze=False),
                     (0.03 * u, 0.012 * u, 0.019 * u), seg=12, ring=8)
        o.parent = head; o.rotation_euler = (0, 0, sx * rad(-20)); nos.append(o)
    Mg = M('DogGlintGlow', '#fff6d8', rough=0.3, emit=3.0, haze=False)
    for sx in (-1, 1):
        g = bpy.data.objects.get(f'{nm}_glint{sx}')
        if g: g.data.materials[0] = Mg
    d['nostrils'] = nos
    no = bpy.data.objects.get(f'{nm}_nose')          # a big wet LEATHER nose: dark grey (so the black nostrils read), pebbly bump, glossy
    if no: no.data.materials[0] = big_nose_mat()
    return d

def big_nose_mat():
    if 'BigNose' in B._M: return B._M['BigNose']
    m = bpy.data.materials.new('BigNose'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; p = N['Principled BSDF']
    p.inputs['Base Color'].default_value = (*B.lin('#5a5256'), 1); p.inputs['Roughness'].default_value = 0.32
    try: p.inputs['Specular IOR Level'].default_value = 0.8; p.inputs['Coat Weight'].default_value = 0.5; p.inputs['Coat Roughness'].default_value = 0.18
    except Exception: pass
    tc = N.new('ShaderNodeTexCoord'); vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 0.35
    L.new(tc.outputs['Object'], vo.inputs['Vector'])
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.35; L.new(vo.outputs['Distance'], bump.inputs['Height']); L.new(bump.outputs[0], p.inputs['Normal'])
    B._M['BigNose'] = m; return m

def cam_roll(cam, f, deg):
    """Roll the (already T.cam_key'd) camera about its view axis at frame f and re-key rotation."""
    cam.rotation_euler.rotate_axis('Z', rad(deg)); cam.keyframe_insert('rotation_euler', frame=f)

def black_card(cam, f_on):
    """Black plane right in front of the lens from f_on (fade to black by occlusion)."""
    o = T.box('BlackCard', (2.0, 2.0, 0.001), (0, 0, -0.12), M('BlackCard', '#000000', rough=1.0, haze=False)); o.parent = cam
    o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False
    B.show(o, 1, False); B.show(o, f_on, True); return o

def clump_fall(name, src, f0, f1, n=90, seed=5, spread=40.0, size=(1.5, 4.0), ground_z=Z0, g=9.0):
    """Clumps of snow tipped out of the base: each leaves `src(f)` (a function giving the pour point at frame f) at a random
    frame in f0..f1-8, falls with gravity (scaled: g m per frame^2-ish) and drifts sideways; hidden before release / after landing."""
    r = random.Random(seed); Ms = W.snow_white(); out = []
    for k in range(n):
        fr = r.randint(f0, max(f0, f1 - 6)); p0 = Vector(src(fr)) + Vector((r.uniform(-12, 12), r.uniform(-12, 12), 0))
        v = Vector((r.uniform(-1, 1) * spread / 20, r.uniform(-0.2, 1.5) * spread / 20, r.uniform(-4, 1)))
        sz = r.uniform(*size)
        o = T.sphere(f'{name}{k}', sz, tuple(p0), Ms, (1.0, 1.0, 0.7), seg=8, ring=6); o.visible_shadow = False
        o.rotation_euler = (r.uniform(0, 3), r.uniform(0, 3), r.uniform(0, 3))
        B.show(o, 1, False); B.show(o, fr, True)
        f = fr; t = 0
        while True:
            p = p0 + v * t + Vector((0, 0, -0.5 * g * t * t))
            if p.z < ground_z or f > f1 + 2:
                o.location = p; o.keyframe_insert('location', frame=f); break
            o.location = p; o.keyframe_insert('location', frame=f); f += 2; t += 2
        for fc in B._fcurves(o.animation_data.action):
            if fc.data_path == 'location':
                for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
        out.append(o)
    return out

def report(s, cam, named, frames):
    """Print screen positions (x, y in 0..1, depth) of named world points/functions at frames (framing check before renders).
    named = {label: Vector or callable()->Vector}."""
    from bpy_extras.object_utils import world_to_camera_view as w2c
    for f in frames:
        s.frame_set(f); bpy.context.view_layer.update(); out = []
        for k, p in named.items():
            p = p() if callable(p) else p; q = w2c(s, cam, Vector(p))
            out.append(f'{k}({q.x:.2f},{q.y:.2f},{q.z:.0f})')
        print('F', f, ' '.join(out))

def spot(name, loc, target, energy, cone=20.0, color=(0.62, 0.74, 1.0), soft=20.0, blend=0.6):
    ld = bpy.data.lights.new(name, 'SPOT'); ld.energy = energy * T.gain(); ld.color = color; ld.spot_size = rad(cone); ld.spot_blend = blend
    ld.shadow_soft_size = soft; o = bpy.data.objects.new(name, ld); T.link(o); o.location = loc; T.aim(o, target); return o
