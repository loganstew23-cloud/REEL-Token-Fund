"""World for 'Sneeze Town' (Roblox-style; every sneeze makes the thing in front of you 10x bigger).   import world as W

Built new for this video on blender/blocky.py (rig, faces, sneeze FX: B.sneeze / B.puff / B.grow / B.ring) and
blender/blocky_town.py (BT: walls, roofs, windows, rooms, trees, cars, lamps, mailboxes, fences, houses).
Metres, Z up, town ground z = 0. Every set is built only when a shot calls it.

  TOWN SQUARE (origin): cobbled plaza x -20..20, y -22..20, top z = 0.05. In the middle a bronze SNEEZING STATUE on a plinth (0, 0).
        NORTH ROW (fronts at y = 20, face -Y): DONUT SHOP x -18..-8 (door x -13; giant donut on its roof), PHARMACY x -7..1 (green cross),
        BAKERY x 2..11, CLOCK TOWER centre (15.5, 23) 5 x 5 m, 22 m high (clock faces numbers only).
        EAST ROW (fronts at x = 20, face -X): GYM y -1..13 (big windows, dumbbell sign), HARDWARE y -16..-3.
        WEST ROW (fronts at x = -20, face +X): TOWN HALL y -10..10 (columns, steps).
        Benches, lamps, trash bins around the plaza; outdoor FITNESS CORNER at (12, -14) (bench press, pull-up bar).
        NO-FLOWERS SIGN H['sign'] at (-6, -21) facing -Y (a daisy in a red crossed circle; no words).
  SOUTH STREET: road along X at y = -30 (asphalt y -34..-26, sidewalks to |y-(-30)| 6.5, top z 0.12). BUS STOP shelter (7, -37.5)
        facing +Y (bench seat top z 0.55). Houses south side fronts at y = -42 (face +Y), every 16 m (x = -40 .. 40).
        NEIGHBOUR HOUSE (x 24, front y -42): DOGHOUSE in its front yard (21.0, -39.0); the giant cat lies on its roof in shot 6.
  HILLS: ground rises north of y = 45 to ~22 m by y = 260 (W.hill_z(x, y)); the NEXT TOWN sits on the far hilltop
        around (0, 330), with flower fields (pink / yellow / purple) all around it.
  KITCHEN (interior) centre (0, 300, 0): 6 x 5 x 2.8 m, table at (0, 300.3) top z 0.78 (1.8 x 1.1), calendar on the north wall,
        window (north) with outdoor view, fridge, counter.
  BEDROOM (interior, night, curtains drawn) centre (80, 300, 0): 4.4 x 4.0 x 2.7 m, bed east wall, desk + lamp, door south.
Props: donut, pizza, coffee, gnome, tulip, mailbox (BT.mailbox), calendar, tissues; animals: cat, pigeon, bee (blocky).
Cast: W.me() (narrator), W.dad(), W.mom(), W.sis(), W.gym_bro(i), W.neighbour(), W.patterson(), W.cop(), W.kid(), W.townie(i).
Pollen: W.pollen_cloud(...). Keys in 12 fps units.
"""
import bpy, bmesh, math, random, os, sys
from mathutils import Vector
SK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'blender')
sys.path.insert(0, SK)
import toolkit as T
import blocky as B
import blocky_town as BT
B.NO_FACE = False

rad = math.radians
M = B.mat
H = {}

# ==================================================================================== SKY / MATERIALS
def sky(elev=46, azim=-35, energy=3.3, clouds=True, seed=7, night=False):
    if night:
        return B.night(0.25)
    return BT.sky(elev=elev, azim=azim, energy=energy, clouds=clouds, seed=seed)

def cobble(): return BT.tex_mat('Cobble', '#d4c3a3', '#c9b693', '#a89878', scale=1.6, bw=1.0, rh=0.55, msize=0.03, offset=0.5, rough=0.8)
def brick(c='#c0604a'): return BT.tex_mat(f'Brick{c}', c, c, '#e8dccb', scale=3.0, bw=1.0, rh=0.4, msize=0.03, offset=0.5, rough=0.8)
def tile_floor(): return BT.tex_mat('KitchenTile', '#f2efe6', '#e6e0d2', '#c9c2b2', scale=2.2, msize=0.02, rough=0.3)
def stripe(name, c1, c2, n=8.0):
    """Vertical awning stripes (object space X)."""
    if name in B._M: return B._M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; p = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sx.inputs[0])
    w = N.new('ShaderNodeMath'); w.operation = 'MULTIPLY'; w.inputs[1].default_value = n; L.new(sx.outputs['X'], w.inputs[0])
    fr = N.new('ShaderNodeMath'); fr.operation = 'PINGPONG'; fr.inputs[1].default_value = 1.0; L.new(w.outputs[0], fr.inputs[0])
    st = N.new('ShaderNodeMath'); st.operation = 'GREATER_THAN'; st.inputs[1].default_value = 0.5; L.new(fr.outputs[0], st.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(st.outputs[0], mx.inputs['Factor'])
    mx.inputs[6].default_value = (*B.lin(c1), 1); mx.inputs[7].default_value = (*B.lin(c2), 1); L.new(mx.outputs[2], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.6; T.add_haze(N, L, p); m.diffuse_color = (*B.lin(c1), 1); B._M[name] = m; return m

def flower_field_mat():
    """Far-away flower meadow: green with dense pink / yellow / purple / white dots (voronoi cells)."""
    if 'FlowerField' in B._M: return B._M['FlowerField']
    m = bpy.data.materials.new('FlowerField'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; p = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 1.3
    L.new(tc.outputs['Object'], v.inputs['Vector'])
    ramp = N.new('ShaderNodeValToRGB'); cr = ramp.color_ramp; cr.interpolation = 'CONSTANT'
    cols = ['#ff6fa5', '#ffd23f', '#b57bff', '#ffffff', '#ff8c42']
    cr.elements[0].position = 0.0; cr.elements[0].color = (*B.lin(cols[0]), 1); cr.elements[1].position = 0.2; cr.elements[1].color = (*B.lin(cols[1]), 1)
    for i, c in enumerate(cols[2:]): e = cr.elements.new(0.4 + 0.2 * i); e.color = (*B.lin(c), 1)
    L.new(v.outputs['Color'], ramp.inputs['Fac'])
    dist = N.new('ShaderNodeMapRange'); dist.inputs['From Min'].default_value = 0.18; dist.inputs['From Max'].default_value = 0.26
    L.new(v.outputs['Distance'], dist.inputs['Value'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(dist.outputs[0], mx.inputs['Factor'])
    L.new(ramp.outputs['Color'], mx.inputs[6]); mx.inputs[7].default_value = (*B.lin('#5cb84a'), 1); L.new(mx.outputs[2], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.9; T.add_haze(N, L, p); m.diffuse_color = (*B.lin('#8fcf6a'), 1); B._M['FlowerField'] = m; return m

def pollen_mat():
    if 'Pollen' in B._M: return B._M['Pollen']
    m = bpy.data.materials.new('Pollen'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*B.lin('#ffe066'), 1); p.inputs['Roughness'].default_value = 1.0
    p.inputs['Emission Color'].default_value = (*B.lin('#ffd84a'), 1); p.inputs['Emission Strength'].default_value = 0.35 * T.gain()
    try: p.inputs['Alpha'].default_value = 0.75
    except Exception: pass
    B._M['Pollen'] = m; return m

# ==================================================================================== GROUND / HILLS
def hill_z(x, y):
    """Town flat (z 0) south of y 45; rolling hills rise north to ~22 m; the next town's plateau around y 300-380."""
    t = min(max((y - 45) / 175.0, 0.0), 1.0); t = t * t * (3 - 2 * t)
    roll = 2.2 * math.sin(x * 0.021 + 1.3) * math.sin(y * 0.017) * t
    return 34.0 * t + roll

def ground(x0=-260, x1=260, y0=-140, y1=440, step=6.0, fields=True):
    """Grass ground (flat town + northern hills) as one grid mesh; flower-field patches around the next town."""
    nx, ny = int((x1 - x0) / step), int((y1 - y0) / step)
    bm = bmesh.new(); vs = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            x, y = x0 + i * step, y0 + j * step; row.append(bm.verts.new((x, y, hill_z(x, y) - 0.02)))
        vs.append(row)
    for j in range(ny):
        for i in range(nx): bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    g = T.mesh_obj('ground', bm, BT.grass_mat(), smooth=True)
    if fields:
        r = random.Random(5)
        for k in range(16):
            cx, cy = r.uniform(-160, 160), r.uniform(195, 330); w, d = r.uniform(30, 70), r.uniform(20, 45)
            bm = bmesh.new(); n = 6; vv = []
            for j in range(n + 1):
                row = []
                for i in range(n + 1):
                    x, y = cx - w / 2 + w * i / n, cy - d / 2 + d * j / n; row.append(bm.verts.new((x, y, hill_z(x, y) + 0.05)))
                vv.append(row)
            for j in range(n):
                for i in range(n): bm.faces.new((vv[j][i], vv[j][i + 1], vv[j + 1][i + 1], vv[j + 1][i]))
            T.mesh_obj(f'field{k}', bm, flower_field_mat(), smooth=True)
    return g

def next_town(centre=(0, 250), n=16, seed=3):
    """The flower town on the far hill: small pastel houses + flower beds + a windmill, all sitting on hill_z."""
    r = random.Random(seed)
    for k in range(n):
        x, y = centre[0] + r.uniform(-70, 70), centre[1] + r.uniform(-35, 35)
        wc, rc = BT.HOUSE_COLS[k % len(BT.HOUSE_COLS)]
        BT.house(f'nt_house{k}', (x, y, hill_z(x, y)), r.choice((0, 180)), wc, rc, w=r.uniform(8, 11), d=8, seed=k)
    wx, wy = centre[0] + 85, centre[1] - 10; wz = hill_z(wx, wy)
    root = B.empty('windmill', (wx, wy, wz))
    T.cyl('wm_tower', 3.2, 2.0, 14, (0, 0, 7), M('MillWall', '#f4efe2'), seg=12).parent = root
    T.cyl('wm_cap', 2.4, 0.3, 3, (0, 0, 15.5), M('MillRoof', '#b0473c'), seg=12).parent = root
    hub = B.empty('wm_hub', (0, -2.4, 13.5), root); H['windmill'] = hub
    for i in range(4):
        b = B.rbox(f'wm_blade{i}', (1.4, 0.15, 8.5), (0, 0, 4.6), M('MillBlade', '#fff8e8'), None, 0.05)
        piv = B.empty(f'wm_piv{i}', (0, 0, 0), hub, rot=(0, rad(90 * i + 20), 0)); b.parent = piv

# ==================================================================================== TOWN SQUARE
def plaza():
    T.box('plaza', (40, 42, 0.1), (0, -1, 0.0), cobble())
    T.box('plaza_rim', (41, 43, 0.06), (0, -1, -0.02), M('Kerb', '#bdb8ad'))
    # inner ring pattern around the statue
    T.cyl('plaza_ring', 5.5, 5.5, 0.11, (0, 0, 0.0), M('PlazaRing', '#b9a98b', rough=0.8), seg=48)
    T.cyl('plaza_ring2', 4.9, 4.9, 0.12, (0, 0, 0.0), cobble(), seg=48)

def statue():
    """Bronze blocky man frozen mid-ACHOO on a stone plinth (the town's founder). Plinth top z 1.6."""
    B.rbox('plinth', (2.2, 2.2, 1.5), (0, 0, 0.8), M('Plinth', '#d8d2c4', rough=0.7), None, 0.08)
    B.rbox('plinth_cap', (2.6, 2.6, 0.2), (0, 0, 1.6), M('Plinth2', '#c8c0ae', rough=0.7), None, 0.05)
    bz = '#b07a3a'
    c = B.Blocky('statue', 2.6, shirt=bz, pants=bz, skin=bz, shoes=bz, hair=bz, hair_style='short', hat=('top', bz))
    c.at(1, (0, 0, 1.7), -20, 'achoo', 'achoo')
    o, d = B.mouth_world(c, 1), B.facing(c, 1); Mb = M('Bronze', bz, rough=0.35, metal=0.6)
    side = d.cross(Vector((0, 0, 1))).normalized()
    for k, (a, b, up, s) in enumerate([(0.35, 0, 0, 0.32), (0.75, 0.25, 0.1, 0.26), (0.7, -0.28, 0.05, 0.24), (1.05, 0.05, 0.2, 0.2)]):
        T.sphere(f'statue_puff{k}', s, o + d * a + side * b + Vector((0, 0, up)), Mb, seg=14, ring=10)
    return c

def shop(name, x0, x1, front, depth=12, h=7.0, wall='#f4d6a0', trim='#ffffff', awning=('#e74c3c', '#ffffff'), icon=None,
         facing='S', roof='flat', roof_c='#7a4b3a', door_u=None):
    """Two-storey shop. facing 'S' = front wall on y=front facing -Y (x0..x1 along X); 'E' = front on x=front facing -X
    (x0..x1 along Y); 'W' = front on x=front facing +X. Big shop window + door + striped awning + icon sign + upper windows."""
    w = x1 - x0; cu = (x0 + x1) / 2
    if facing == 'S': root = B.empty(name, (cu, front, 0), rot=(0, 0, 0))
    elif facing == 'E': root = B.empty(name, (front, cu, 0), rot=(0, 0, rad(-90)))
    else: root = B.empty(name, (front, cu, 0), rot=(0, 0, rad(90)))
    Mw = M(f'ShopWall{wall}', wall, rough=0.75); Mt = M(f'Trim{trim}', trim, rough=0.5)
    B.rbox(name + '_body', (w, depth, h), (0, depth / 2, h / 2), Mw, root, 0.05)
    B.rbox(name + '_cornice', (w + 0.3, 0.5, 0.45), (0, -0.1, h - 0.1), Mt, root, 0.06)
    B.rbox(name + '_base', (w + 0.1, 0.25, 0.5), (0, -0.05, 0.25), M('ShopBase', '#8a6a55', rough=0.7), root, 0.04)
    du = door_u if door_u is not None else -w / 2 + 1.6
    # door
    B.rbox(name + '_door', (1.2, 0.12, 2.3), (du, -0.06, 1.15), M(f'ShopDoor{awning[0]}', awning[0], rough=0.4), root, 0.04)
    T.box(name + '_doorgl', (0.7, 0.04, 1.0), (du, -0.13, 1.55), BT.glass_win()).parent = root
    T.sphere(name + '_knob', 0.05, (du + 0.42, -0.16, 1.1), M('Brass', '#d4a73a', rough=0.3, metal=0.8)).parent = root
    # shop window (display) + frame
    ww = max(2.0, w - 4.2); wu = du + 0.8 + ww / 2 + 0.4 if du < 0 else du - 0.8 - ww / 2 - 0.4
    T.box(name + '_win', (ww, 0.06, 2.0), (wu, -0.04, 1.6), BT.glass_win()).parent = root
    for (sx, sz, ux, z) in [(ww + 0.2, 0.14, 0, 2.62), (ww + 0.2, 0.18, 0, 0.58), (0.14, 2.1, -ww / 2, 1.6), (0.14, 2.1, ww / 2, 1.6)]:
        T.box(f'{name}_wf{ux:.1f}{z:.1f}', (sx, 0.12, sz), (wu + ux, -0.08, z), Mt).parent = root
    # awning (sloped, striped) over window + door
    aw = B.rbox(name + '_awning', (w - 0.6, 1.6, 0.08), (0, -0.75, 3.05), stripe(f'Awn{awning[0]}{awning[1]}', *awning, n=1.2), root, 0.03)
    aw.rotation_euler = (rad(-18), 0, 0)
    B.rbox(name + '_valance', (w - 0.6, 0.06, 0.28), (0, -1.52, 2.68), stripe(f'Awn{awning[0]}{awning[1]}', *awning, n=1.2), root, 0.02)
    # upper windows
    for k in range(max(1, int(w // 3.2))):
        u = -w / 2 + (k + 0.5) * w / max(1, int(w // 3.2))
        BT.window(f'{name}_uw{k}', (u, -0.06, 5.0), 0, 1.2, 1.4, parent=root, shutters=awning[0])
    # icon sign above the awning (no words)
    if icon: sign_icon(name + '_icon', icon, root, (0, -0.25, 4.0) if w < 9 else (0, -0.25, 3.95))
    if roof == 'gable':
        r = BT.gable(name + '_roof', -w / 2, w / 2, 0, depth, h, 2.4, M(f'Roof{roof_c}', roof_c, rough=0.6), over=0.3); r.parent = root
        for k, x in enumerate((-w / 2, w / 2)):
            bm = bmesh.new(); vv = [bm.verts.new(p) for p in [(x, 0, h), (x, depth, h), (x, depth / 2, h + 2.4)]]; bm.faces.new(vv)
            o = T.mesh_obj(f'{name}_ge{k}', bm, Mw); o.modifiers.new('s', 'SOLIDIFY').thickness = 0.12; o.parent = root
    else:
        B.rbox(name + '_parapet', (w, depth, 0.6), (0, depth / 2, h + 0.3), Mt, root, 0.04)
    return root

def sign_icon(name, kind, parent, loc):
    """Icon-only shop sign: board + a 3D symbol (donut / cross / bread / dumbbell / hammer / cup)."""
    root = B.empty(name, loc, parent)
    B.rbox(name + '_board', (2.6, 0.14, 1.0), (0, 0, 0), M('SignBoard', '#fffaf0', rough=0.5), root, 0.06)
    y = -0.12
    if kind == 'donut':
        o = donut(name + '_d', 0.36); o.parent = root; o.location = (0, y, -0.32); o.rotation_euler = (rad(90), 0, 0)
    elif kind == 'cross':
        Mg = M('PharmGreen', '#27ae60', rough=0.4, emit=0.4)
        B.rbox(name + '_c1', (0.75, 0.1, 0.24), (0, y, 0), Mg, root, 0.03); B.rbox(name + '_c2', (0.24, 0.1, 0.75), (0, y, 0), Mg, root, 0.03)
    elif kind == 'bread':
        T.sphere(name + '_b', 0.3, (0, y, 0), M('Crust', '#d39a4c', rough=0.6), (1.6, 0.5, 0.8), seg=16, ring=10).parent = root
        for k in (-1, 0, 1): B.rbox(f'{name}_s{k}', (0.06, 0.04, 0.3), (k * 0.2, y - 0.14, 0.04), M('Score', '#f3d9a4'), root, 0.01).rotation_euler = (0, rad(25), 0)
    elif kind == 'dumbbell':
        Mk = M('Iron', '#2d3436', rough=0.35, metal=0.6)
        T.cyl(name + '_bar', 0.04, 0.04, 1.1, (0, y, 0), Mk, seg=10, rot=(0, rad(90), 0)).parent = root
        for s in (-1, 1): T.cyl(f'{name}_pl{s}', 0.2, 0.2, 0.16, (s * 0.42, y, 0), Mk, seg=16, rot=(0, rad(90), 0)).parent = root
    elif kind == 'hammer':
        B.rbox(name + '_h', (0.12, 0.08, 0.7), (0, y, -0.05), M('Handle', '#a0703c'), root, 0.02).rotation_euler = (0, rad(35), 0)
        B.rbox(name + '_hd', (0.45, 0.12, 0.16), (0.18, y, 0.24), M('Iron', '#2d3436', rough=0.35, metal=0.6), root, 0.03).rotation_euler = (0, rad(35), 0)
    return root

def clock_tower(loc=(15.5, 23.0)):
    x, y = loc; Mw = brick('#b8553f'); Mt = M('Stone', '#e6dccb', rough=0.7)
    B.rbox('tower', (5, 5, 18), (x, y, 9), Mw, None, 0.05)
    B.rbox('tower_band', (5.4, 5.4, 0.5), (x, y, 14.0), Mt, None, 0.05)
    B.rbox('tower_top', (5.6, 5.6, 4.0), (x, y, 20.0), Mt, None, 0.05)
    bm = bmesh.new(); s = 3.2; z0 = 22.0
    vv = [bm.verts.new(p) for p in [(x - s, y - s, z0), (x + s, y - s, z0), (x + s, y + s, z0), (x - s, y + s, z0), (x, y, z0 + 5.5)]]
    for f in [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)]: bm.faces.new([vv[i] for i in f])
    T.mesh_obj('tower_roof', bm, M('TowerRoof', '#3d6e8f', rough=0.5))
    # clock face (south) with numbers 12 / 3 / 6 / 9 and hands
    cz = 20.0; fy = y - 2.86
    T.cyl('clock', 1.55, 1.55, 0.12, (x, fy, cz), M('ClockFace', '#fffdf2', rough=0.4), seg=40, rot=(rad(90), 0, 0))
    T.cyl('clock_rim', 1.7, 1.7, 0.1, (x, fy + 0.03, cz), M('Brass', '#d4a73a', rough=0.3, metal=0.8), seg=40, rot=(rad(90), 0, 0))
    K = M('ClockInk', '#1b1714', rough=0.4)
    for txt, (dx, dz) in (('12', (0, 1.1)), ('3', (1.1, 0)), ('6', (0, -1.1)), ('9', (-1.1, 0))):
        BT.text(f'clock_{txt}', txt, (x + dx, fy - 0.08, cz + dz), (90, 0, 0), 0.42, K)
    B.rbox('clock_h', (0.1, 0.05, 0.75), (x, fy - 0.1, cz + 0.32), K, None, 0.02)
    hh = B.rbox('clock_m', (0.07, 0.05, 1.05), (x + 0.42, fy - 0.12, cz + 0.2), K, None, 0.02); hh.rotation_euler = (0, rad(-65), 0)
    for k in range(4):
        BT.window(f'tower_w{k}', (x, y - 2.53, 4 + k * 2.6) if k < 3 else (x, y - 2.53, 11.8), 0, 0.8, 1.2)

def town_hall(front=-20.0, y0=-10, y1=10):
    root = B.empty('townhall', (front, (y0 + y1) / 2, 0), rot=(0, 0, rad(90)))
    w = y1 - y0; Mw = M('HallWall', '#f2eee4', rough=0.7); Mc = M('Column', '#ffffff', rough=0.5)
    B.rbox('th_body', (w, 14, 9), (0, 7, 4.5), Mw, root, 0.05)
    for k in range(3): B.rbox(f'th_step{k}', (w * 0.6 - k * 0.8, 3.0 - k * 0.7, 0.2), (0, -1.6 + k * 0.35, 0.1 + 0.2 * k), M('Steps', '#d8d2c4'), root, 0.03)
    for k in range(6):
        T.cyl(f'th_col{k}', 0.38, 0.38, 6.6, (-w * 0.3 + k * w * 0.12, -2.4, 3.9), Mc, seg=14).parent = root
    B.rbox('th_portico', (w * 0.72, 3.4, 0.6), (0, -1.6, 7.4), Mc, root, 0.05)
    bm = bmesh.new(); hw = w * 0.36
    vv = [bm.verts.new(p) for p in [(-hw, -3.3, 7.7), (hw, -3.3, 7.7), (0, -3.3, 9.6)]]; bm.faces.new(vv)
    o = T.mesh_obj('th_pediment', bm, Mc); o.modifiers.new('s', 'SOLIDIFY').thickness = 3.4; o.parent = root
    B.rbox('th_door', (2.0, 0.15, 3.2), (0, -0.05, 2.1), M('HallDoor', '#6b3e26', rough=0.5), root, 0.05)
    for u in (-w * 0.38, w * 0.38):
        for z in (2.4, 6.0): BT.window(f'th_w{u:.0f}{z:.0f}', (u, -0.06, z), 0, 1.3, 1.8, parent=root)
    # flag pole (town flag: a sneeze-puff icon, no words)
    T.cyl('th_pole', 0.08, 0.06, 6.0, (0, 6, 12.0), M('Pole', '#c9ccd1', metal=0.7), seg=8).parent = root
    B.rbox('th_flag', (1.8, 0.04, 1.1), (0.95, 6, 14.3), M('Flag', '#2e86de'), root, 0.02)
    return root

def bench(name, loc, rot_z=0, c='#7a4b2a'):
    """Park bench; seat top z 0.48, faces -Y before rot_z."""
    root = B.empty(name, loc, rot=(0, 0, rad(rot_z))); Mw = M(f'BenchWood{c}', c, rough=0.6); Mi = M('BenchIron', '#2d3436', rough=0.4, metal=0.5)
    for k in range(3): B.rbox(f'{name}_s{k}', (1.8, 0.14, 0.05), (0, -0.16 + k * 0.16, 0.455), Mw, root, 0.02)
    for k in range(2): B.rbox(f'{name}_b{k}', (1.8, 0.05, 0.12), (0, 0.26, 0.72 + k * 0.18), Mw, root, 0.02)
    for s in (-0.8, 0.8):
        B.rbox(f'{name}_l{s}', (0.07, 0.5, 0.45), (s, 0, 0.22), Mi, root, 0.02)
        B.rbox(f'{name}_bk{s}', (0.06, 0.06, 0.6), (s, 0.28, 0.7), Mi, root, 0.02)
    return root

def bin_(name, loc):
    root = B.empty(name, loc)
    T.cyl(name + '_b', 0.28, 0.24, 0.85, (0, 0, 0.43), M('BinGreen', '#2f6e4a', rough=0.5), seg=14).parent = root
    T.cyl(name + '_l', 0.31, 0.31, 0.06, (0, 0, 0.88), M('BinLid', '#24573a'), seg=14).parent = root
    return root

def fitness_corner(loc=(12.0, -14.0)):
    x, y = loc; Mi = M('Iron', '#2d3436', rough=0.35, metal=0.6); Mr = M('Rubber', '#3d3d3d', rough=0.9)
    T.box('fit_mat', (7, 5, 0.06), (x, y, 0.06), M('GymMat', '#e2583e', rough=0.9))
    # pull-up bar
    for s in (-1, 1): T.cyl(f'fit_post{s}', 0.07, 0.07, 2.6, (x - 2 + s * 0.8, y + 1.2, 1.3), Mi, seg=10)
    T.cyl('fit_bar', 0.04, 0.04, 1.7, (x - 2, y + 1.2, 2.55), Mi, seg=10, rot=(0, rad(90), 0))
    # bench + rack
    B.rbox('fit_bench', (0.4, 1.4, 0.12), (x + 1.5, y - 0.2, 0.5), M('Pad', '#1f1f1f', rough=0.6))
    for dy in (-0.6, 0.5): B.rbox(f'fit_bl{dy}', (0.3, 0.08, 0.45), (x + 1.5, y - 0.2 + dy, 0.24), Mi, None, 0.02)
    for s in (-1, 1): T.cyl(f'fit_rack{s}', 0.05, 0.05, 1.2, (x + 1.5 + s * 0.65, y + 0.45, 0.6), Mi, seg=8)
    H['dumbbells'] = []
    for k in range(3):
        d = dumbbell(f'fit_db{k}'); d.location = (x - 0.2 + k * 0.5, y - 1.8, 0.16); H['dumbbells'].append(d)

def dumbbell(name, s=1.0):
    root = B.empty(name); Mi = M('Iron', '#2d3436', rough=0.35, metal=0.6)
    T.cyl(name + '_h', 0.025 * s, 0.025 * s, 0.32 * s, (0, 0, 0), Mi, seg=8, rot=(0, rad(90), 0)).parent = root
    for k in (-1, 1): T.cyl(f'{name}_p{k}', 0.08 * s, 0.08 * s, 0.08 * s, (k * 0.16 * s, 0, 0), Mi, seg=14, rot=(0, rad(90), 0)).parent = root
    return root

def no_flower_sign(loc=(-6.0, -21.0, 0.05), rot_z=0, scale=1.0):
    """Big town sign, no words: a daisy inside a red circle with a red slash. Faces -Y before rot_z. Board centre z 2.6*scale."""
    root = B.empty('nfsign', loc, rot=(0, 0, rad(rot_z))); root.scale = (scale,) * 3; H['sign'] = root
    Mp = M('SignPost', '#7a5a3a', rough=0.7)
    for s in (-1, 1): B.rbox(f'nfs_post{s}', (0.16, 0.16, 2.5), (s * 1.1, 0.05, 1.25), Mp, root, 0.03)
    B.rbox('nfs_board', (2.9, 0.14, 2.3), (0, 0, 2.6), M('SignWhite', '#fffdf6', rough=0.4), root, 0.08)
    B.rbox('nfs_border', (3.05, 0.1, 2.45), (0, 0.04, 2.6), M('SignGreen', '#2e7d4f', rough=0.5), root, 0.08)
    y = -0.12; Mpet = M('Petal', '#ffffff', rough=0.5); Mc = M('DaisyCore', '#ffcc29', rough=0.5); Ms = M('Stem', '#3e9e44', rough=0.6)
    B.rbox('nfs_stem', (0.08, 0.04, 0.8), (0, y, 2.2), Ms, root, 0.02)
    for k in range(8):
        a = k * math.pi / 4
        p = T.sphere(f'nfs_pet{k}', 1.0, (math.cos(a) * 0.26, y - 0.01, 2.7 + math.sin(a) * 0.26), Mpet, (0.16, 0.03, 0.09), seg=12, ring=8)
        p.rotation_euler = (0, -a, 0); p.parent = root
    T.cyl('nfs_core', 0.14, 0.14, 0.05, (0, y - 0.03, 2.7), Mc, seg=16, rot=(rad(90), 0, 0)).parent = root
    for k in range(9):    # petal outlines in grey so the white daisy reads on the white board
        pass
    Mr = M('SignRed', '#e53935', rough=0.4, emit=0.15)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.85, minor_radius=0.09, major_segments=48, minor_segments=8, location=(0, y - 0.06, 2.6), rotation=(rad(90), 0, 0))
    t = bpy.context.active_object; t.name = 'nfs_ring'; t.data.materials.append(Mr); t.parent = root
    sl = B.rbox('nfs_slash', (1.7, 0.08, 0.17), (0, y - 0.07, 2.6), Mr, root, 0.04); sl.rotation_euler = (0, rad(-45), 0)
    # make the white petals read: a soft grey board behind the daisy
    T.cyl('nfs_disc', 0.78, 0.78, 0.02, (0, y + 0.03, 2.6), M('SignDisc', '#dde8f0', rough=0.5), seg=40, rot=(rad(90), 0, 0)).parent = root
    return root

def square(detail=1.0, statue_on=True):
    """Everything around the town square."""
    plaza()
    if statue_on: H['statue'] = statue()
    H['donut_shop'] = shop('donutshop', -18, -8, 20, wall='#ffb8d1', awning=('#ff5c8a', '#ffffff'), icon='donut', door_u=-3.2)
    big = donut('roof_donut', 1.6); big.location = (-13, 25, 7.0 + 1.5); big.rotation_euler = (rad(78), 0, 0)
    shop('pharmacy', -7, 1, 20, wall='#e8f4ea', awning=('#2e9e5b', '#ffffff'), icon='cross', roof='gable', roof_c='#3f6e5a')
    shop('bakery', 2, 11, 20, wall='#ffe2a8', awning=('#c0782f', '#fff3d6'), icon='bread')
    clock_tower()
    shop('gym', -1, 13, 20, facing='E', wall='#cfd8e3', awning=('#2d3436', '#f1c40f'), icon='dumbbell', h=7.5)
    shop('hardware', -16, -3, 20, facing='E', wall='#f5cba7', awning=('#d35400', '#ffffff'), icon='hammer', roof='gable', roof_c='#6e3b2a')
    town_hall()
    for k, (x, y, rz) in enumerate([(-8, 14, 0), (8, 14, 0), (-15, -6, -90), (15, 6, 90), (-9, -12, 180), (9, -6, 180)]):
        bench(f'bench{k}', (x, y, 0.05), rz)
    for k, (x, y) in enumerate([(-19, 17.5), (19, 17.5), (-19, -19), (19, -19), (-6, 17.5), (6, 17.5)]):
        BT.lamp(f'lamp{k}', (x, y, 0.05))
    for k, (x, y) in enumerate([(-10.2, 14.4), (10.2, 14.4), (-15.4, -8.5)]): bin_(f'bin{k}', (x, y, 0.05))
    for k, (x, y) in enumerate([(-19, 6), (-19, -14), (19, -1.5)]): BT.tree(f'sqtree{k}', (x, y, 0.05), h=6.5, seed=k)
    fitness_corner()
    no_flower_sign()
    # behind the rows: a few roofs so gaps never show empty sky
    for k, x in enumerate((-30, -12, 6, 30)):
        wc, rc = BT.HOUSE_COLS[(k + 2) % len(BT.HOUSE_COLS)]
        BT.house(f'back{k}', (x, 40, 0), 0, wc, rc, w=12, seed=k)

def south_street(x0=-90, x1=90, houses=True, cars=True):
    yc = -30.0
    T.box('s_road', (x1 - x0, 8.0, 0.06), ((x0 + x1) / 2, yc, 0.0), BT.road_mat())
    for s in (1, -1):
        T.box(f's_kerb{s}', (x1 - x0, 0.25, 0.16), ((x0 + x1) / 2, yc + s * 4.1, 0.06), M('Kerb', '#bdb8ad'))
        T.box(f's_walk{s}', (x1 - x0, 2.3, 0.12), ((x0 + x1) / 2, yc + s * 5.35, 0.06), BT.walk_mat())
    for k in range(int((x1 - x0) / 4)):
        T.box(f's_dash{k}', (2.0, 0.15, 0.02), (x0 + 2 + k * 4, yc, 0.035), M('Dash', '#f5f0dc'))
    bus_stop()
    if houses:
        r = random.Random(11)
        for k, x in enumerate(range(-40, 41, 16)):
            if x == 24: continue
            wc, rc = BT.HOUSE_COLS[k % len(BT.HOUSE_COLS)]
            BT.house(f's_house{k}', (x, -42, 0), 180, wc, rc, w=11, seed=k)
        neighbour_house()
        for k, x in enumerate(range(-44, 45, 16)): BT.tree(f's_tree{k}', (x + 8, -40.5, 0), h=r.uniform(5.5, 7), seed=k + 3)
        for k, x in enumerate(range(-36, 41, 16)): BT.mailbox(f's_mail{k}', (x - 3.5, -37.2, 0.12), 180, ['#2e6fd8', '#e74c3c', '#27ae60'][k % 3])
    if cars:
        for k, (x, c) in enumerate([(-30, '#3498db'), (-6, '#f1c40f'), (30, '#9b59b6'), (52, '#e67e22')]):
            BT.car(f's_car{k}', (x, -33.2, 0), 90, c)

def bus_stop(loc=(7.0, -37.5)):
    x, y = loc; Mf = M('ShelterFrame', '#2c3e50', rough=0.4, metal=0.5); Mg = M('ShelterGlass', '#a9d6ef', rough=0.05, metal=0.1)
    for s in (-1, 1): B.rbox(f'bs_post{s}', (0.12, 0.12, 2.6), (x + s * 1.9, y - 0.5, 1.4), Mf, None, 0.03)
    for s in (-1, 1): B.rbox(f'bs_postb{s}', (0.12, 0.12, 2.6), (x + s * 1.9, y + 0.6, 1.4), Mf, None, 0.03)
    B.rbox('bs_roof', (4.3, 1.8, 0.14), (x, y, 2.75), Mf, None, 0.04)
    T.box('bs_back', (3.8, 0.05, 1.8), (x, y + 0.62, 1.4), Mg)
    for s in (-1, 1): T.box(f'bs_side{s}', (0.05, 1.0, 1.8), (x + s * 1.9, y + 0.1, 1.4), Mg)
    B.rbox('bs_seat', (2.8, 0.45, 0.08), (x, y + 0.3, 0.55), M('BenchWood#7a4b2a', '#7a4b2a', rough=0.6), None, 0.02)
    B.rbox('bs_sign', (0.6, 0.06, 0.6), (x + 2.3, y - 0.5, 2.6), M('BusSign', '#2e86de', rough=0.4), None, 0.04)
    T.cyl('bs_signpost', 0.05, 0.05, 2.9, (x + 2.3, y - 0.45, 1.45), Mf, seg=8)
    H['bus_seat'] = (x, y + 0.3, 0.59)

def neighbour_house(loc=(24.0, -42.0)):
    """The cat man's house (mint walls, red roof), front facing +Y at y = loc.y; roof ridge z 5.0. Doghouse in the yard."""
    x, y = loc
    BT.house('n_house', (x, y, 0), 180, '#bfe8d8', '#c0392b', w=11, d=9, seed=1)
    H['roof_ridge'] = (x, y - 4.5, 5.0)
    dh = B.empty('doghouse', (x - 3.0, y + 3.0, 0.0)); H['doghouse'] = dh
    Mw = M('DogWood', '#c0392b', rough=0.6); Mr = M('DogRoof', '#5d4037', rough=0.6)
    B.rbox('dh_body', (1.6, 1.8, 1.2), (0, 0, 0.6), Mw, dh, 0.04)
    r = BT.gable('dh_roof', -0.8, 0.8, -0.9, 0.9, 1.2, 0.7, Mr, over=0.12); r.parent = dh; r.rotation_euler = (0, 0, rad(90))
    r.location = (0, 0, 0)
    B.rbox('dh_hole', (0.7, 0.06, 0.8), (0, 0.9, 0.45), M('DogHole', '#1d1412', rough=0.9), dh, 0.2)
    T.cyl('dh_bowl', 0.18, 0.14, 0.1, (0.7, 1.3, 0.05), M('Bowl', '#3498db', rough=0.3), seg=14).parent = dh
    return dh

# ==================================================================================== INTERIORS
def kitchen(o=(0.0, 300.0, 0.0), light=1.0):
    ox, oy, oz = o
    BT.room('kitchen', o, 6.0, 5.0, 2.8, M('KitchenWall', '#fff1c9', rough=0.8), tile_floor(),
            holes={'N': [(3.0, 1.6, 1.0, 2.2)], 'S': [(4.6, 0.95, 0, 2.1)]}, light=70 * light)
    BT.area('kitchen_win_light', (ox, oy + 2.0, 2.2), 35 * light, 1.6, (0.95, 0.97, 1.0), rot=(rad(60), 0, 0))
    T.box('kitchen_winglass', (1.6, 0.03, 1.2), (ox, oy + 2.58, 1.6), BT.glass_win())
    BT.outdoor_view('kitchen_view', (ox, oy), 6.0, 'N')
    # table + chairs
    Mt = M('TableWood', '#c98f58', rough=0.5)
    B.rbox('k_table', (1.8, 1.1, 0.08), (ox, oy + 0.3, 0.74), Mt, None, 0.03)
    for sx in (-0.8, 0.8):
        for sy in (-0.45, 0.45): B.rbox(f'k_tleg{sx}{sy}', (0.08, 0.08, 0.72), (ox + sx, oy + 0.3 + sy, 0.36), Mt, None, 0.02)
    H['table_top'] = (ox, oy + 0.3, 0.78)
    # chairs (seat top z 0.47): south side faces +Y (rot 180), north side faces -Y (rot 0), ends face in. H['seats'] = [(x, y, z, rot)]
    H['seats'] = [(ox - 0.45, oy - 0.62, 0.47, 180), (ox + 0.45, oy - 0.62, 0.47, 180), (ox - 0.45, oy + 1.22, 0.47, 0),
                  (ox + 0.45, oy + 1.22, 0.47, 0), (ox - 1.3, oy + 0.3, 0.47, 90), (ox + 1.3, oy + 0.3, 0.47, -90)]
    for k, (x, y, z, rz) in enumerate(H['seats']): chair(f'k_chair{k}', (x, y, 0), rz)
    # counter + fridge along the east wall, cabinets
    B.rbox('k_counter', (0.65, 3.0, 0.9), (ox + 2.65, oy + 0.4, 0.45), M('Cabinet', '#6fa8a0', rough=0.5), None, 0.03)
    B.rbox('k_countertop', (0.72, 3.05, 0.06), (ox + 2.62, oy + 0.4, 0.93), M('Counter', '#f4f1ea', rough=0.3), None, 0.02)
    B.rbox('k_upper', (0.4, 3.0, 0.8), (ox + 2.78, oy + 0.4, 2.0), M('Cabinet', '#6fa8a0', rough=0.5), None, 0.03)
    B.rbox('k_fridge', (0.8, 0.75, 1.9), (ox + 2.55, oy - 1.85, 0.95), M('Fridge', '#f2f4f5', rough=0.25), None, 0.08)
    # calendar (north wall, left of the window): page with day grid + big month number on the page that flips
    cal = B.empty('calendar', (ox - 1.7, oy + 2.42, 1.6)); H['calendar'] = cal
    B.rbox('cal_back', (0.62, 0.03, 0.8), (0, 0.02, 0), M('CalBack', '#c0392b', rough=0.6), cal, 0.01)
    H['cal_pages'] = []
    for k in range(5):
        pg = B.empty(f'cal_pg{k}', (0, -0.01 - k * 0.004, 0.36), cal)       # hinge at the top
        B.rbox(f'cal_page{k}', (0.56, 0.006, 0.66), (0, 0, -0.34), M('CalPage', '#fffdf5', rough=0.6), pg, 0.0)
        for i in range(5):
            for j in range(4): T.box(f'cal_g{k}_{i}{j}', (0.07, 0.004, 0.06), (-0.2 + i * 0.1, -0.006, -0.36 - j * 0.09), M('CalGrid', '#d9d4c7'), None).parent = pg
        BT.text(f'cal_num{k}', str(30 - k * 7), (0, -0.008, -0.16), (90, 0, 0), 0.13, M('CalInk', '#c0392b'), parent=pg)
        H['cal_pages'].append(pg)
    # fruit-free decor: plates on a shelf, a clock
    for k in range(3): T.cyl(f'k_plate{k}', 0.12, 0.12, 0.02, (ox - 2.95, oy - 0.6 + k * 0.3, 1.75), M('Plate', '#ffffff'), seg=16, rot=(0, rad(90), 0))
    B.rbox('k_shelf', (0.25, 1.2, 0.04), (ox - 2.88, oy - 0.3, 1.62), Mt, None, 0.01)

def chair(name, loc, rot_z=0):
    """Kitchen chair; seat top z 0.47; faces -Y before rot_z (sitter's back to the backrest at +Y)."""
    root = B.empty(name, loc, rot=(0, 0, rad(rot_z))); Mw = M('ChairWood', '#b5794a', rough=0.5)
    B.rbox(name + '_seat', (0.46, 0.46, 0.05), (0, 0, 0.445), Mw, root, 0.02)
    for sx in (-0.2, 0.2):
        for sy in (-0.2, 0.2): B.rbox(f'{name}_l{sx}{sy}', (0.04, 0.04, 0.44), (sx, sy, 0.22), Mw, root, 0.01)
    B.rbox(name + '_back', (0.46, 0.04, 0.5), (0, 0.21, 0.72), Mw, root, 0.02)
    return root

def bedroom(o=(80.0, 300.0, 0.0), dark=True):
    """Night bedroom, curtains drawn: cool moonlight slit + warm desk lamp. Bed along the east wall (top z 0.55)."""
    ox, oy, oz = o
    BT.room('bedroom', o, 4.4, 4.0, 2.7, M('BedWall', '#8fb3d9', rough=0.85), BT.wood_floor(), holes={'N': [(2.2, 1.4, 0.9, 2.2)]},
            light=110 if dark else 350, light_color=(0.62, 0.72, 1.0))
    # drawn curtains (thick, wavy) over the window; a thin slit of blue light between them
    Mc = M('Curtain', '#4b3f72', rough=0.9)
    for s in (-1, 1):
        for k in range(4):
            T.cyl(f'curt{s}{k}', 0.1, 0.1, 1.7, (ox + s * (0.08 + k * 0.17), oy + 1.86, 1.55), Mc, seg=10)
    BT.area('moon_slit', (ox, oy + 1.7, 1.6), 90, 0.3, (0.6, 0.72, 1.0), rot=(rad(80), 0, 0))
    # bed
    Mb = M('BedFrame', '#7a5a3a', rough=0.6)
    B.rbox('b_frame', (1.1, 2.1, 0.35), (ox + 1.55, oy, 0.2), Mb, None, 0.04)
    B.rbox('b_matt', (1.0, 2.0, 0.18), (ox + 1.55, oy, 0.46), M('Sheet', '#f4f4f4', rough=0.8), None, 0.06)
    B.rbox('b_blanket', (1.04, 1.3, 0.08), (ox + 1.55, oy - 0.35, 0.56), M('Blanket', '#e74c3c', rough=0.85), None, 0.04)
    B.rbox('b_pillow', (0.7, 0.4, 0.14), (ox + 1.55, oy + 0.75, 0.6), M('Pillow', '#ffffff', rough=0.8), None, 0.06)
    B.rbox('b_head', (1.1, 0.08, 0.9), (ox + 1.55, oy + 1.06, 0.6), Mb, None, 0.03)
    # desk + lamp (warm glow) + tissue box pile (he is fighting a sneeze)
    B.rbox('desk', (1.2, 0.6, 0.05), (ox - 1.5, oy + 1.2, 0.75), M('Desk', '#c98f58', rough=0.5), None, 0.02)
    for sx in (-0.55, 0.55): B.rbox(f'desk_l{sx}', (0.05, 0.55, 0.73), (ox - 1.5 + sx, oy + 1.2, 0.37), M('Desk', '#c98f58'), None, 0.01)
    T.cyl('lamp_base', 0.1, 0.12, 0.04, (ox - 1.85, oy + 1.3, 0.8), M('LampBlk', '#222222'), seg=12)
    T.cyl('lamp_stem', 0.015, 0.015, 0.35, (ox - 1.85, oy + 1.3, 0.97), M('LampBlk', '#222222'), seg=6)
    T.cyl('lamp_shade', 0.08, 0.15, 0.16, (ox - 1.85, oy + 1.3, 1.17), M('Shade', '#ffe7a8', emit=1.2), seg=14)
    L = bpy.data.lights.new('desk_lamp', 'POINT'); L.energy = 120 * T.gain(); L.color = (1.0, 0.78, 0.5); L.shadow_soft_size = 0.1
    lo = bpy.data.objects.new('desk_lamp', L); T.link(lo); lo.location = (ox - 1.85, oy + 1.3, 1.1)
    tissues('tissue_box', (ox - 1.25, oy + 1.15, 0.78))
    for k in range(5):
        T.sphere(f'used_tissue{k}', 0.07, (ox - 0.9 + k * 0.25, oy + 0.6 - (k % 2) * 0.3, 0.06), M('TissueW', '#f6f6f6', rough=0.9), (1, 0.9, 0.7), seg=8, ring=6)
    # posters (no words): a planet, a pizza
    B.rbox('poster1', (0.6, 0.02, 0.8), (ox - 0.4, oy + 1.97, 1.6), M('Poster1', '#1f3a68', rough=0.6), None, 0.0)
    T.sphere('poster1_p', 0.18, (ox - 0.4, oy + 1.95, 1.6), M('Planet', '#f39c12', rough=0.5), (1, 0.1, 1), seg=16, ring=8)

def tissues(name, loc):
    root = B.empty(name, loc)
    B.rbox(name + '_box', (0.26, 0.14, 0.12), (0, 0, 0.06), M('TissueBox', '#7ec8e3', rough=0.5), root, 0.02)
    T.sphere(name + '_t', 0.06, (0, 0, 0.15), M('TissueW', '#f6f6f6', rough=0.9), (0.8, 0.6, 1.2), seg=10, ring=6).parent = root
    return root

# ==================================================================================== PROPS (origin at the base unless noted)
def donut(name, r=0.12, icing='#ff7eb3'):
    """Pink-iced donut with sprinkles. Origin at its centre, lying flat (hole along Z)."""
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=r * 0.48, major_segments=32, minor_segments=14)
    d = bpy.context.active_object; d.name = name; d.data.materials.append(M('Dough', '#e0a25a', rough=0.6))
    for p in d.data.polygons: p.use_smooth = True
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=r * 0.5, major_segments=32, minor_segments=14)
    ic = bpy.context.active_object; ic.name = name + '_icing'; ic.data.materials.append(M(f'Icing{icing}', icing, rough=0.3))
    for p in ic.data.polygons: p.use_smooth = True
    bm = bmesh.new(); bm.from_mesh(ic.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < r * 0.05], context='VERTS'); bm.to_mesh(ic.data); bm.free()
    ic.location.z = r * 0.02; ic.parent = d
    rr = random.Random(len(name)); cols = ['#ffffff', '#ffd23f', '#4ecdc4', '#7b61ff', '#ff6b6b']
    for k in range(22):
        a = rr.uniform(0, 2 * math.pi); rad_ = r + rr.uniform(-0.6, 0.6) * r * 0.42
        s = B.rbox(f'{name}_spr{k}', (r * 0.22, r * 0.06, r * 0.06), (math.cos(a) * rad_, math.sin(a) * rad_, r * 0.47), M(f'Spr{k % 5}', cols[k % 5], rough=0.4), d, 0.0)
        s.rotation_euler = (0, 0, rr.uniform(0, 3.14))
    return d

def pizza(name, r=0.2):
    """Pepperoni pizza, origin at the bottom centre (lies flat)."""
    root = B.empty(name)
    T.cyl(name + '_crust', r, r, r * 0.12, (0, 0, r * 0.06), M('Crust', '#d39a4c', rough=0.6), seg=40).parent = root
    T.cyl(name + '_cheese', r * 0.9, r * 0.9, r * 0.04, (0, 0, r * 0.13), M('Cheese', '#ffcf4a', rough=0.45), seg=40).parent = root
    rr = random.Random(2)
    for k in range(11):
        a = rr.uniform(0, 2 * math.pi); d = rr.uniform(0.15, 0.7) * r
        T.cyl(f'{name}_pep{k}', r * 0.11, r * 0.11, r * 0.03, (math.cos(a) * d, math.sin(a) * d, r * 0.16), M('Pepperoni', '#c0392b', rough=0.5), seg=16).parent = root
    for k in range(4):     # slice cuts
        c = T.box(f'{name}_cut{k}', (r * 1.8, r * 0.015, r * 0.02), (0, 0, r * 0.165), M('Cut', '#b5832f'))
        c.rotation_euler = (0, 0, k * math.pi / 4); c.parent = root
    return root

def coffee(name, h=0.14):
    root = B.empty(name)
    T.cyl(name + '_cup', h * 0.36, h * 0.3, h, (0, 0, h / 2), M('CupWhite', '#ffffff', rough=0.4), seg=16).parent = root
    T.cyl(name + '_lid', h * 0.38, h * 0.38, h * 0.1, (0, 0, h), M('Lid', '#5d4037', rough=0.4), seg=16).parent = root
    T.cyl(name + '_sleeve', h * 0.35, h * 0.33, h * 0.35, (0, 0, h * 0.5), M('Sleeve', '#c0782f', rough=0.7), seg=16).parent = root
    return root

def gnome(name, h=0.45):
    """Garden gnome: red pointy hat, white beard, blue coat. Origin at its feet."""
    root = B.empty(name); u = h
    T.cyl(name + '_body', 0.16 * u, 0.2 * u, 0.4 * u, (0, 0, 0.2 * u), M('GnomeCoat', '#2e6fd8', rough=0.5), seg=14).parent = root
    T.sphere(name + '_head', 0.12 * u, (0, 0, 0.5 * u), M('GnomeSkin', '#f2c9a0', rough=0.6), seg=14, ring=10).parent = root
    T.sphere(name + '_beard', 0.13 * u, (0, -0.06 * u, 0.42 * u), M('Beard', '#ffffff', rough=0.8), (1, 0.7, 1.3), seg=14, ring=10).parent = root
    T.sphere(name + '_nose', 0.035 * u, (0, -0.12 * u, 0.5 * u), M('GnomeNose', '#f08a7a', rough=0.5), seg=10, ring=6).parent = root
    T.cyl(name + '_hat', 0.14 * u, 0.0, 0.42 * u, (0, 0, 0.78 * u), M('GnomeHat', '#e53935', rough=0.5), seg=14).parent = root
    for s in (-1, 1): T.sphere(f'{name}_eye{s}', 0.018 * u, (s * 0.045 * u, -0.105 * u, 0.55 * u), M('FaceInk', B.INK), seg=8, ring=6).parent = root
    return root

def tulip(name, h=0.4, c='#ff4d6d'):
    """Single tulip, origin at the stem bottom."""
    root = B.empty(name)
    T.tube(name + '_stem', [(0, 0, 0), (0.01 * h, 0, 0.5 * h), (0, 0, 0.85 * h)], 0.03 * h, M('Stem', '#3e9e44', rough=0.6), root)
    T.sphere(name + '_leaf', 0.1 * h, (0.06 * h, 0, 0.3 * h), M('Stem', '#3e9e44'), (0.4, 0.2, 1.4), seg=10, ring=6).parent = root
    for k in range(3):
        a = k * 2 * math.pi / 3
        p = T.sphere(f'{name}_pet{k}', 0.09 * h, (math.cos(a) * 0.04 * h, math.sin(a) * 0.04 * h, 0.95 * h), M(f'Tulip{c}', c, rough=0.4), (0.8, 0.8, 1.4), seg=12, ring=8)
        p.parent = root
    return root

# ==================================================================================== ANIMALS (blocky, Roblox-like)
def cat(name, s=1.0, coat='#f0a04b', stripe_c='#c8742b'):
    """Blocky orange tabby, standing on all fours, facing -Y; s = shoulder height scale (1 = 0.3 m). Handles: root, head, tail, legs."""
    u = s * 0.3; root = B.empty(name); Mc = M(f'Cat{coat}', coat, rough=0.7); Ms = M(f'CatS{stripe_c}', stripe_c, rough=0.7)
    body = B.empty(name + '.body', (0, 0, 0.9 * u), root)
    B.rbox(name + '_torso', (0.7 * u, 1.5 * u, 0.62 * u), (0, 0, 0), Mc, body, 0.15 * u)
    for k in range(3): B.rbox(f'{name}_st{k}', (0.72 * u, 0.12 * u, 0.5 * u), (0, -0.4 * u + k * 0.4 * u, 0.08 * u), Ms, body, 0.05 * u)
    head = B.empty(name + '.head', (0, -0.85 * u, 0.35 * u), body)
    B.rbox(name + '_head', (0.68 * u, 0.6 * u, 0.58 * u), (0, -0.12 * u, 0.12 * u), Mc, head, 0.16 * u)
    for sx in (-1, 1):
        e = B.rbox(f'{name}_ear{sx}', (0.2 * u, 0.12 * u, 0.24 * u), (sx * 0.22 * u, -0.05 * u, 0.48 * u), Mc, head, 0.04 * u)
        e.rotation_euler = (0, sx * rad(-12), 0)
        T.sphere(f'{name}_eye{sx}', 1.0, (sx * 0.15 * u, -0.43 * u, 0.2 * u), M('FaceInk', B.INK), (0.06 * u, 0.02 * u, 0.09 * u), seg=12, ring=8).parent = head
    T.sphere(name + '_nose', 0.04 * u, (0, -0.44 * u, 0.08 * u), M('CatNose', '#f08a9a', rough=0.5), seg=10, ring=6).parent = head
    B.rbox(name + '_muzzle', (0.3 * u, 0.1 * u, 0.16 * u), (0, -0.42 * u, -0.02 * u), M('CatWhite', '#fff4e6', rough=0.7), head, 0.05 * u)
    for sx in (-1, 1):
        for k in range(2): T.tube(f'{name}_wh{sx}{k}', [(sx * 0.12 * u, -0.46 * u, 0.02 * u + k * 0.05 * u), (sx * 0.42 * u, -0.5 * u, 0.06 * u + k * 0.1 * u - 0.05 * u)], 0.006 * u, M('Whisker', '#ffffff'), head)
    legs = {}
    for k, (lx, ly) in enumerate([(0.22, -0.55), (-0.22, -0.55), (0.22, 0.55), (-0.22, 0.55)]):
        p = B.empty(f'{name}.leg{k}', (lx * u, ly * u, -0.2 * u), body)
        B.rbox(f'{name}_leg{k}', (0.2 * u, 0.22 * u, 0.72 * u), (0, 0, -0.33 * u), Mc, p, 0.06 * u)
        B.rbox(f'{name}_paw{k}', (0.22 * u, 0.26 * u, 0.1 * u), (0, -0.03 * u, -0.66 * u), M('CatWhite', '#fff4e6'), p, 0.04 * u)
        legs[k] = p
    tail = B.empty(name + '.tail', (0, 0.72 * u, 0.2 * u), body)
    T.tube(name + '_tail', [(0, 0, 0), (0, 0.3 * u, 0.3 * u), (0, 0.35 * u, 0.7 * u)], 0.07 * u, Mc, tail)
    return dict(root=root, body=body, head=head, tail=tail, legs=legs, u=u)

def cat_lie(c, lift=0.0):
    """Loaf pose: body down on its belly, legs tucked."""
    u = c['u']; c['body'].location = (0, 0, 0.36 * u + lift)
    for k, p in c['legs'].items(): p.rotation_euler = (rad(-80 if k < 2 else 80), 0, 0)
    return c

def pigeon(name, s=1.0):
    """Blocky grey pigeon facing -Y, body length 0.3 m * s. Wings are hinged empties (flap: rotate Y)."""
    u = s * 0.3; root = B.empty(name); Mg = M('PigeonGrey', '#8e9aab', rough=0.6); Md = M('PigeonDark', '#5d6878', rough=0.6)
    body = B.empty(name + '.body', (0, 0, 0.45 * u), root)
    T.sphere(name + '_torso', 1.0, (0, 0, 0), Mg, (0.32 * u, 0.55 * u, 0.32 * u), seg=16, ring=10).parent = body
    T.sphere(name + '_neck', 1.0, (0, -0.35 * u, 0.2 * u), M('PigeonNeck', '#5f8f86', rough=0.4, metal=0.3), (0.22 * u, 0.2 * u, 0.24 * u), seg=14, ring=8).parent = body
    head = B.empty(name + '.head', (0, -0.42 * u, 0.42 * u), body)
    T.sphere(name + '_head', 0.15 * u, (0, 0, 0), Md, seg=14, ring=10).parent = head
    T.cyl(name + '_beak', 0.035 * u, 0.005 * u, 0.14 * u, (0, -0.18 * u, -0.02 * u), M('Beak', '#e8b04a', rough=0.5), seg=8, rot=(rad(90), 0, 0)).parent = head
    for sx in (-1, 1): T.sphere(f'{name}_eye{sx}', 0.03 * u, (sx * 0.1 * u, -0.08 * u, 0.04 * u), M('PigeonEye', '#ff7f27', emit=0.2), seg=8, ring=6).parent = head
    T.sphere(name + '_tail', 1.0, (0, 0.55 * u, 0.05 * u), Md, (0.2 * u, 0.3 * u, 0.06 * u), seg=12, ring=6).parent = body
    wings = []
    for sx in (-1, 1):
        w = B.empty(f'{name}.wing{sx}', (sx * 0.28 * u, -0.05 * u, 0.12 * u), body)
        T.sphere(f'{name}_wing{sx}', 1.0, (sx * 0.3 * u, 0.08 * u, 0), Md, (0.36 * u, 0.32 * u, 0.05 * u), seg=12, ring=6).parent = w
        wings.append(w)
    for sx in (-1, 1): T.cyl(f'{name}_leg{sx}', 0.025 * u, 0.025 * u, 0.25 * u, (sx * 0.1 * u, 0, -0.32 * u), M('PigeonLeg', '#e86a6a'), seg=6).parent = body
    return dict(root=root, body=body, head=head, wings=wings, u=u)

def flap(p, f0, f1, per=2, amp=60):
    """Key wing flaps on a pigeon/bee dict from f0 to f1."""
    f, i = f0, 0
    while f <= f1:
        for k, w in enumerate(p['wings']):
            sx = -1 if k == 0 else 1; a = amp if i % 2 == 0 else -amp * 0.4
            w.rotation_euler = (0, rad(sx * a), 0); w.keyframe_insert('rotation_euler', frame=f)
        f += per / 2; i += 1

def bee(name, s=1.0):
    """Blocky bumblebee facing -Y, body length 0.3 m * s; glassy wings (flap with W.flap, per=1)."""
    u = s * 0.3; root = B.empty(name); Y = M('BeeYellow', '#ffcc29', rough=0.5); K = M('BeeBlack', '#2b2420', rough=0.5)
    body = B.empty(name + '.body', (0, 0, 0), root)
    T.sphere(name + '_abd', 1.0, (0, 0.15 * u, 0), Y, (0.34 * u, 0.48 * u, 0.32 * u), seg=18, ring=12).parent = body
    for k in range(3):
        T.cyl(f'{name}_band{k}', 0.335 * u * (1 - abs(k - 1) * 0.12), 0.335 * u * (1 - abs(k - 1) * 0.12), 0.08 * u, (0, 0.02 * u + k * 0.15 * u, 0), K, seg=20, rot=(rad(90), 0, 0)).parent = body
    T.cyl(name + '_sting', 0.05 * u, 0.0, 0.14 * u, (0, 0.65 * u, 0), K, seg=8, rot=(rad(-90), 0, 0)).parent = body
    head = B.empty(name + '.head', (0, -0.42 * u, 0.04 * u), body)
    T.sphere(name + '_head', 0.2 * u, (0, 0, 0), K, seg=16, ring=10).parent = head
    for sx in (-1, 1):
        T.sphere(f'{name}_eye{sx}', 1.0, (sx * 0.1 * u, -0.15 * u, 0.04 * u), M('BeeEye', '#ffffff', rough=0.2), (0.06 * u, 0.04 * u, 0.08 * u), seg=10, ring=6).parent = head
        T.sphere(f'{name}_pup{sx}', 1.0, (sx * 0.1 * u, -0.185 * u, 0.04 * u), M('FaceInk', B.INK), (0.035 * u, 0.02 * u, 0.05 * u), seg=8, ring=6).parent = head
        T.tube(f'{name}_ant{sx}', [(sx * 0.06 * u, -0.05 * u, 0.15 * u), (sx * 0.12 * u, -0.15 * u, 0.32 * u), (sx * 0.16 * u, -0.22 * u, 0.36 * u)], 0.012 * u, K, head)
    Mw = M('BeeWing', '#e8f6ff', rough=0.05)
    try: Mw.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.5
    except Exception: pass
    wings = []
    for sx in (-1, 1):
        w = B.empty(f'{name}.wing{sx}', (sx * 0.12 * u, -0.08 * u, 0.28 * u), body)
        T.sphere(f'{name}_wing{sx}', 1.0, (sx * 0.28 * u, 0.1 * u, 0.04 * u), Mw, (0.3 * u, 0.16 * u, 0.02 * u), seg=12, ring=6).parent = w
        wings.append(w)
    for k in range(3):
        for sx in (-1, 1): T.tube(f'{name}_leg{k}{sx}', [(sx * 0.12 * u, -0.15 * u + k * 0.12 * u, -0.2 * u), (sx * 0.2 * u, -0.15 * u + k * 0.12 * u, -0.36 * u)], 0.02 * u, K, body)
    return dict(root=root, body=body, head=head, wings=wings, u=u)

def pollen_cloud(name, loc, size=30.0, n=18, seed=4, dots=160):
    """Billowing yellow pollen cloud (puffs) + loose drifting pollen dots around it. Animate root location/scale in shots."""
    r = random.Random(seed); root = B.empty(name, loc); Pm = pollen_mat()
    for k in range(n):
        x = r.uniform(-1, 1) * size * 0.8; y = r.uniform(-0.4, 0.4) * size; mid = 1 - min(1, abs(x) / size)
        s = size * (0.18 + 0.3 * mid) * r.uniform(0.75, 1.15); z = s * 0.3 + mid * size * r.uniform(0.0, 0.2)
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
        for v in bm.verts: v.co += v.co * (0.08 * math.sin(v.co.x * 5 + k) * math.cos(v.co.y * 4 + seed))
        o = T.mesh_obj(f'{name}_{k}', bm, Pm, smooth=True); o.parent = root; o.location = (x, y, z); o.scale = (s, s * 0.85, s * 0.7)
        o.visible_shadow = False
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0); dot = T.mesh_obj(name + '_dot', bm, Pm, smooth=True)
    dot.hide_render = True; dot.hide_viewport = True
    for k in range(dots):
        d = dot.copy(); T.link(d); d.hide_render = False; d.hide_viewport = False; d.parent = root
        d.location = (r.uniform(-1.4, 1.4) * size, r.uniform(-1.2, 0.6) * size, r.uniform(0, 0.9) * size)
        sc = size * r.uniform(0.006, 0.014); d.scale = (sc, sc, sc)
    return root

# ==================================================================================== CAST
SKIN_ME = '#f0c9a0'
def me(name='me'):
    """THE NARRATOR (teen, 1.62 m): brown messy hair, RED-and-white STRIPED tee, khaki pants, white sneakers with blue soles,
    a blue wristband on the right wrist. Never changes."""
    c = B.Blocky(name, 1.62, shirt='#e84a5f', sleeves='#e84a5f', pants='#d8c08a', skin=SKIN_ME, shoes='#f7f7f7', hair='#6b3e26', hair_style='messy')
    U = c.U; Mw = M('MeStripe', '#ffffff', rough=0.6)
    for k in range(3):
        B.rbox(f'{name}.stripe{k}', (2.03 * U, 1.03 * U, 0.2 * U), (0, 0, 0.45 * U + k * 0.55 * U), Mw, c.pelvis, 0.05 * U)
    for sd in ('L', 'R'):
        B.rbox(f'{name}.sstripe{sd}', (0.99 * U, 0.99 * U, 0.16 * U), (0, 0, -0.4 * U), Mw, c.sh[sd], 0.04 * U)
        B.rbox(f'{name}.sole{sd}', (1.0 * U, 1.14 * U, 0.08 * U), (0, -0.06 * U, -0.99 * U), M('SoleBlue', '#2e86de', rough=0.5), c.kn[sd], 0.03 * U)
    B.rbox(f'{name}.band', (0.96 * U, 0.96 * U, 0.2 * U), (0, 0, -0.5 * U), M('Wristband', '#2e86de', rough=0.6), c.el['R'], 0.05 * U)
    return c

def dad(name='dad'):
    """DAD: 1.82 m, belly, blue polo, grey slacks, black glasses, balding (brown sides), brown shoes."""
    c = B.Blocky(name, 1.82, shirt='#3b7dd8', pants='#7f8c8d', skin='#e8b98c', shoes='#5d4037', hair='#5a3a22', hair_style='short', belly=0.4)
    U = c.U; zc = c.hh / 2 + 0.04 * U
    B.rbox(f'{name}.stache', (0.72 * U, 0.12 * U, 0.17 * U), (0, -c.hr - 0.03 * U, zc - 0.08 * U), M('StacheB', '#5a3a22', rough=0.8), c.neck, 0.06 * U)
    B.rbox(f'{name}.collar', (1.0 * U, 0.08 * U, 0.25 * U), (0, -(0.5 + 0.4 * 0.3) * U - 0.02 * U, 1.9 * U), M('PoloCollar', '#ffffff'), c.pelvis, 0.04 * U)
    bald = c.head.children
    for o in list(bald):
        if o.name == f'{name}.hair': o.scale = (1, 1, 0.5)
    return c

def mom(name='mom'):
    return B.Blocky(name, 1.68, shirt='#2ecc71', pants='#34495e', skin='#e8b98c', shoes='#e74c3c', hair='#c94f2a', hair_style='long')

def sis(name='sis'):
    """Little sister (1.2 m): yellow dress top, pigtail bun, purple pants."""
    return B.Blocky(name, 1.2, shirt='#ffd23f', pants='#9b59b6', skin=SKIN_ME, shoes='#ff6fa5', hair='#6b3e26', hair_style='bun')

GYM = [dict(shirt='#2d3436', hair='#1e1a18', hair_style='short', band='#e74c3c', h=1.86, skin='#c98f62'),     # BRAD: black tank, red headband
       dict(shirt='#f1c40f', hat=('cap', '#2d3436'), hair='#f2d26a', h=1.84, skin='#f2d3a8')]                 # CHAD: yellow tank, black cap
def gym_bro(i, name=None):
    """Gym bros: tank tops (bare skin arms), grey joggers, broad. i 0 BRAD (black tank, red headband), 1 CHAD (yellow tank, black cap)."""
    d = dict(GYM[i % 2]); h = d.pop('h'); sk = d.pop('skin'); band = d.pop('band', None)
    c = B.Blocky(name or ['brad', 'chad'][i % 2], h, pants='#95a5a6', skin=sk, shoes='#ffffff', sleeves=None, **d)
    U = c.U; Msk = M(f'skin{sk}', sk)
    for sd in ('L', 'R'):      # bare upper arms
        for o in c.sh[sd].children:
            if o.name.startswith(f'{c.name}.uarm'): o.data.materials[0] = Msk if o.data.materials else None
    if band: T.cyl(f'{c.name}.hband', c.hr * 1.03, c.hr * 1.03, 0.18 * U, (0, 0, c.hh * 0.78), M('Headband', band), seg=28).parent = c.head
    return c

def neighbour(name='neighbour'):
    """MR. GRUBER (the cat man): 1.74 m, purple bathrobe (shirt + robe panel), striped pyjama pants, white hair, bushy moustache, slippers."""
    c = B.Blocky(name, 1.74, shirt='#6c3483', sleeves='#6c3483', pants='#a9cce3', skin='#f2d3a8', shoes='#8e44ad', hair='#eeeeee', hair_style='short', belly=0.2)
    U = c.U; zc = c.hh / 2 + 0.04 * U
    B.rbox(f'{name}.stache', (0.7 * U, 0.12 * U, 0.16 * U), (0, -c.hr - 0.03 * U, zc - 0.08 * U), M('StacheW', '#eeeeee', rough=0.8), c.neck, 0.06 * U)
    B.rbox(f'{name}.robe', (0.5 * U, 0.06 * U, 2.0 * U), (0.35 * U, -0.58 * U, 0.9 * U), M('RobeTrim', '#d2b4de'), c.pelvis, 0.03 * U)
    B.rbox(f'{name}.belt', (2.25 * U, 1.25 * U, 0.16 * U), (0, 0, 0.55 * U), M('RobeTrim', '#d2b4de'), c.pelvis, 0.05 * U)
    return c

def patterson(name='patterson'):
    """MRS. PATTERSON: 1.58 m, pink cardigan, lavender skirt-pants, grey bun, gold glasses, white pearls, a red handbag (W.bag_on)."""
    c = B.Blocky(name, 1.58, shirt='#f78fb3', sleeves='#f78fb3', pants='#b39ddb', skin='#f5dcc0', shoes='#5d4037', hair='#cfcfcf', hair_style='bun', glasses='gold')
    U = c.U
    pts = [(math.sin(a) * 0.62 * U, -0.52 * U - 0.02 * U * math.cos(a), 2.0 * U - math.cos(a) * 0.4 * U) for a in [rad(-70 + 14 * i) for i in range(11)]]
    T.tube(f'{name}.pearls', pts, 0.06 * U, M('Pearl', '#fbfbf5', rough=0.2), c.pelvis)
    bag = B.empty(f'{name}.bag'); B.rbox(f'{name}.bagb', (0.32, 0.12, 0.24), (0, 0, -0.14), M('HandBag', '#c0392b', rough=0.4), bag, 0.04)
    T.tube(f'{name}.bagstrap', [(-0.1, 0, -0.04), (0, 0, 0.12), (0.1, 0, -0.04)], 0.012, M('HandBag', '#c0392b'), bag)
    BT.hold(c, bag, 'L', (0, 0, -1.0)); return c

def cop(name='cop'):
    """OFFICER: 1.85 m, navy uniform, navy police cap, gold badge, black belt."""
    c = B.Blocky(name, 1.85, shirt='#22346b', pants='#1b2547', skin='#8d5a3b', shoes='#111111', hat=('cap', '#1b2547'), hair='#111111')
    U = c.U; Mg = M('Gold', '#e0b23a', rough=0.3, metal=0.8)
    B.rbox(f'{name}.badge', (0.3 * U, 0.06 * U, 0.34 * U), (0.45 * U, -0.53 * U, 1.55 * U), Mg, c.pelvis, 0.05 * U)
    B.rbox(f'{name}.belt', (2.05 * U, 1.05 * U, 0.2 * U), (0, 0, 0.12 * U), M('Belt', '#111111'), c.pelvis, 0.04 * U)
    B.rbox(f'{name}.capbadge', (0.3 * U, 0.05 * U, 0.2 * U), (0, -c.hr * 1.05, c.hh + 0.2 * U), Mg, c.head, 0.03 * U)
    return c

def kid(name='kid'):
    """KID with the tulip: 1.15 m, orange overalls look (shirt white + straps), red cap backwards-free, blond."""
    return B.Blocky(name, 1.15, shirt='#ffffff', pants='#2e86de', skin='#f2d3a8', shoes='#e74c3c', hair='#f2d26a', hair_style='messy', straps='#2e86de')

TOWN_LOOKS = [dict(shirt='#16a085', pants='#2c3e50', hair='#3a2a1a', hair_style='quiff'),
              dict(shirt='#e67e22', pants='#1d4f91', hair='#1e1a18', hair_style='short', glasses='plain'),
              dict(shirt='#ff6fa5', pants='#ffffff', hair='#f2d26a', hair_style='long'),
              dict(shirt='#8e44ad', pants='#7f8c8d', hat=('beanie', '#f1c40f')),
              dict(shirt='#ecf0f1', pants='#c0392b', hair='#d9d9d9', hair_style='bun'),
              dict(shirt='#2980b9', pants='#f5cba7', hat=('cap', '#e74c3c'), hair='#2a2a2a'),
              dict(shirt='#27ae60', pants='#34495e', hair='#c94f2a', hair_style='messy', belly=0.3),
              dict(shirt='#f1c40f', pants='#5d6d7e', hair='#6b3e26', hair_style='long', glasses='plain'),
              dict(shirt='#c0392b', pants='#2c3e50', hat=('sun', '#f5deb3', '#c0392b')),
              dict(shirt='#7f8c8d', pants='#1b2547', hair='#111111', hair_style='spiky')]
def townie(i, name=None):
    d = dict(TOWN_LOOKS[i % len(TOWN_LOOKS)]); sk = B.SKINS[(i * 3 + 1) % 5]
    return B.Blocky(name or f'townie{i}', 1.6 + (i * 0.083) % 0.28, skin=sk, shoes='#3b3b3b', **d)

def extras(specs, f0, f1, seed=2):
    """Living background people: specs = [(i, loc, rot_z, pose, expr)]; pose 'a|b' alternates; small random head motion."""
    rr = random.Random(seed); out = []
    for k, (i, loc, rz, pose, expr) in enumerate(specs):
        c = townie(i, f'xtra{k}_{i}')
        ph = rr.uniform(0, 6.28); per = rr.choice((6, 8, 10))
        for j, f in enumerate(range(f0, f1 + per, per)):
            f = min(f, f1); hd = (rr.uniform(-10, 8), 22 * math.sin(ph + j * 1.3), rr.uniform(-6, 6))
            ps = pose.split('|'); c.at(f, loc, rz, ps[j % len(ps)], None, head=hd)
        c.face(f0, expr); out.append(c)
    return out

def town(square_on=True, street_on=True, hills=True, next_town_on=True, statue_on=True):
    ground(fields=next_town_on)
    if square_on: square(statue_on=statue_on)
    if street_on: south_street()
    if next_town_on: next_town()
