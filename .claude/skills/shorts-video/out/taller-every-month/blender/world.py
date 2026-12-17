"""World for 'Taller Every Month' (Roblox-style suburb + interiors, shared by every shot).   import world as W

Every set is built only when a shot calls it, each at its own spot so they never overlap (metres, Z up, ground z = 0):
  TOWN (exterior, origin): Maple Street runs along X at y = 0 (asphalt y -4.5..4.5, sidewalks to |y| 7, kerbs, dashed centre line).
        HERO HOUSE (north side) front wall y = 17, x -7..7, walls 3.0 m, gable roof; FRONT DOOR centre x = -2.0 (opening 1.0 x 2.1,
        door leaf H['door'] hinged at x -2.5, swings +Y into the house: key rotation_euler.z 0 -> -rad(100)); porch step; path to the
        sidewalk; lawn; mailbox (-5.5, 8.2). GARAGE x 7..13 (front y 17, opening x 7.6..12.4, 2.6 high; roll door H['garage_door']
        (key location.z 0 -> 2.45 to open), concrete floor, shelves; driveway to the road. Back yard y 27..45 (fence, tree, shed).
        Other houses both sides of the street every 24 m (x = +-24, +-48, ...; south side faces +Y, fronts at y = -17).
        DOWNTOWN x 60..150, north side (shop fronts at y = 12, awnings, BARBER POLE beside the barber door x 84); benches, lamps.
        SCHOOL x -150..-96, north side (front wall y = 30, doors x -123, flagpole, lawn); SCHOOLYARD court in front-west x -150..-128,
        y 10..26 (hoop H['hoop'] at (-139, 25.5)); bike rack. Parked cars along both kerbs.
  BEDROOM  (interior) centre (0, 300): 4.6 x 4.2 x 2.7 m. Door in the south wall at x +1.2 (0.95 wide). HEIGHT MARKS on the wall left of
        that door (face +Y) from 4'6" to 8'10" (the wall top), then they carry on across the CEILING (+Y) up to 12'6"; labels beside them.
        Bed along the east wall (H['bed'] root; mattress top z 0.55, inner length 1.5 m; head end at y +1.6 (north), foot end south),
        nightstand + alarm clock, desk, posters, rug, window (north) with curtains, '16' balloon H['balloon'] tied to the foot post.
  BARBER   (interior) centre (80, 300): 7 x 5 x 3.0 m, checker floor, mirror wall (north), BARBER CHAIR H['chair'] at (80, 301.2)
        facing north (seat top z 0.62), BOOSTER SEAT H['booster'] on it (top z 0.80), waiting chairs (south), window, barber pole.
  HALLWAY  (interior) centre (0, -300): school corridor along Y, y -315..-285, x -2.4..2.4, 3.2 high; lockers both sides,
        classroom doors, ceiling light panels, glossy floor, bright window wall at the north end.
Props: W.truck, W.ladder, W.phone, W.basketball, W.clipboard, W.whistle, W.bed, W.balloon, W.tarp, W.text (numbers only).
Cast: W.hero(month) (cartoon scale, 5'10" = 1.75 m, 3.5 cm per inch: m0 1.40 m, m2 1.75, m3 1.925, m4 2.10, m6 2.45, m8 2.80, m12 3.50, m18 4.55;
      orange hoodie, navy jeans, white sneakers, black messy hair; from month 8 his wrists and ankles show (outgrown clothes)),
      W.friend(i) i 0..2 (the bullies), W.girl(i) i 0..2, W.mom(), W.barber(), W.coach(), W.townie(i) i 0..7, W.extras(...).
Faces: 'chill' / 'meh' = half-lidded nonchalant eyes (blocky.py). Poses added: pockets, cool, duck, selfie, nod, phone, armrest.
Time: keys in 12 fps units. Day = W.sky(); evening = W.sky(dusk=True).
"""
import bpy, bmesh, math, random, os, sys
from mathutils import Vector
SK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'blender')
sys.path.insert(0, SK)
import toolkit as T
import blocky as B
B.NO_FACE = False

rad = math.radians
M = B.mat
H = {}          # handles filled by the set builders

def inches(n): return n * 0.0254
def hero_h(month):
    """Cartoon height scale so the change READS: 5'10\" = 1.75 m (average), 3.5 cm per inch."""
    return 1.75 + (60 + 5 * month - 70) * 0.035
def ft(n_in): return f"{int(n_in) // 12}'{int(n_in) % 12}\""

# ==================================================================================== SKY / LIGHT / MATERIALS
def sky(elev=46, azim=-35, energy=3.3, clouds=True, seed=4, dusk=False):
    if dusk:
        sun = B.sunny(elev=10, azim=azim, energy=2.6, top='#3c5698', mid='#e59a74', horizon='#ffcf96', amb=0.55,
                      sun_color=(1.0, 0.72, 0.46), amb_color='#8d8fc0')
    else:
        sun = B.sunny(elev=elev, azim=azim, energy=energy)
    if clouds: B.clouds((0, 0, 0), n=16, r=(160, 700), z=(70, 160), size=(22, 50), seed=seed)
    return sun

def area(name, loc, energy=300, size=2.0, color=(1.0, 0.93, 0.82), rot=(0, 0, 0)):
    """Soft rectangular light (pointing down by default) for interiors."""
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy * T.gain(); ld.size = size; ld.color = color
    o = bpy.data.objects.new(name, ld); T.link(o); o.location = loc; o.rotation_euler = rot; return o

def tex_mat(name, c1, c2, mortar, scale=1.0, bw=1.0, rh=1.0, msize=0.02, offset=0.0, rough=0.7):
    """Brick-texture tiles in object space (floors, walls, siding)."""
    if name in B._M: return B._M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    p = N['Principled BSDF']; p.inputs['Roughness'].default_value = rough
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale, scale)
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    br = N.new('ShaderNodeTexBrick'); br.offset = offset; br.inputs['Scale'].default_value = 1.0
    br.inputs['Mortar Size'].default_value = msize; br.inputs['Brick Width'].default_value = bw; br.inputs['Row Height'].default_value = rh
    br.inputs['Color1'].default_value = (*B.lin(c1), 1); br.inputs['Color2'].default_value = (*B.lin(c2), 1)
    br.inputs['Mortar'].default_value = (*B.lin(mortar), 1); br.inputs['Bias'].default_value = 0.0
    L.new(mp.outputs[0], br.inputs['Vector']); L.new(br.outputs['Color'], p.inputs['Base Color'])
    T.add_haze(N, L, p); m.diffuse_color = (*B.lin(c1), 1); B._M[name] = m; return m

def grass_mat(): return tex_mat('Grass', '#6cc24a', '#63b844', '#5aa83f', scale=0.25, msize=0.0, rough=0.9)
def walk_mat(): return tex_mat('Sidewalk', '#d9d6cf', '#d2cfc7', '#b9b5ac', scale=0.6, msize=0.015, rough=0.8)
def road_mat(): return M('Asphalt', '#4a4d55', rough=0.85)
def wood_floor(): return tex_mat('WoodFloor', '#c98f58', '#bf8550', '#9c6a3e', scale=1.2, bw=2.4, rh=0.35, msize=0.01, offset=0.5, rough=0.45)
def checker(): return tex_mat('Checker', '#f4f4f4', '#2b2b2b', '#2b2b2b', scale=3.0, msize=0.0, rough=0.25)
def hall_floor(): return tex_mat('HallFloor', '#e9dfc9', '#dccfb4', '#c9bb9c', scale=0.8, msize=0.01, rough=0.2)
def glass_win(): return M('WinGlass', '#7fb8e0', rough=0.08, metal=0.2)
def white(): return M('White', '#f6f6f2', rough=0.5)

FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def text(name, txt, loc, rot, size, m, parent=None, extrude=0.004, align='CENTER'):
    """Text object (only numbers are allowed on screen). Unrotated it lies flat facing +Z, reading +X; rot=(90,0,0) stands it up facing -Y."""
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = txt; cu.size = size; cu.extrude = extrude; cu.align_x = align; cu.align_y = 'CENTER'
    try: cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    except Exception: pass
    cu.materials.append(m); o = bpy.data.objects.new(name, cu); T.link(o)
    if parent: o.parent = parent
    o.location = loc; o.rotation_euler = tuple(rad(a) for a in rot); return o

# ==================================================================================== BUILDING BLOCKS
def wall(name, a, b, h, t, m, holes=(), parent=None, z0=0.0):
    """Straight wall a=(x,y) -> b=(x,y), thickness t (centred), height h. holes = [(u_centre, width, z_bottom, z_top)], u from a."""
    a, b = Vector((a[0], a[1], 0)), Vector((b[0], b[1], 0)); L = (b - a).length; d = (b - a).normalized()
    root = B.empty(name, (a.x, a.y, z0), parent, rot=(0, 0, math.atan2(d.y, d.x)))
    segs, u = [], 0.0
    for (uc, w, zb, zt) in sorted(holes):
        u0, u1 = uc - w / 2, uc + w / 2
        if u0 > u: segs.append((u, u0, 0, h))
        if zb > 0: segs.append((u0, u1, 0, zb))
        if zt < h: segs.append((u0, u1, zt, h))
        u = u1
    if u < L: segs.append((u, L, 0, h))
    for k, (p, q, zb, zt) in enumerate(segs):
        T.box(f'{name}_{k}', (q - p, t, zt - zb), ((p + q) / 2, 0, (zb + zt) / 2), m).parent = root
    return root

def gable(name, x0, x1, y0, y1, z, rise, m, over=0.45, parent=None):
    """Gable roof, ridge along X, eaves overhang `over`; a thick slab (0.18 m)."""
    bm = bmesh.new(); x0 -= over; x1 += over; y0 -= over; y1 += over; yc = (y0 + y1) / 2; th = 0.18
    P = [(x0, y0, z), (x1, y0, z), (x1, yc, z + rise), (x0, yc, z + rise), (x0, y1, z), (x1, y1, z)]
    v = [bm.verts.new(p) for p in P] + [bm.verts.new((p[0], p[1], p[2] + th)) for p in P]
    for f in [(0, 1, 2, 3), (3, 2, 5, 4), (6, 9, 8, 7), (9, 10, 11, 8), (0, 6, 7, 1), (4, 5, 11, 10), (0, 3, 9, 6), (3, 4, 10, 9), (1, 7, 8, 2), (2, 8, 11, 5)]:
        bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = T.mesh_obj(name, bm, m)
    if parent: o.parent = parent
    # gable end triangles (walls under the roof)
    return o

def gable_ends(name, x0, x1, y0, y1, z, rise, m, t=0.15):
    for k, x in enumerate((x0, x1)):
        bm = bmesh.new(); yc = (y0 + y1) / 2
        vv = [bm.verts.new(p) for p in [(x, y0, z), (x, y1, z), (x, yc, z + rise)]]
        bm.faces.new(vv); o = T.mesh_obj(f'{name}{k}', bm, m); o.modifiers.new('s', 'SOLIDIFY').thickness = t

def window(name, loc, rot_z, w=1.2, h=1.1, frame='#ffffff', shutters=None, parent=None):
    """Exterior window: glossy blue pane in a white frame with a cross mullion (no real hole). Faces -Y before rot_z."""
    root = B.empty(name, loc, parent, rot=(0, 0, rad(rot_z))); Mf = M(f'Frame{frame}', frame, rough=0.4)
    T.box(name + '_g', (w, 0.06, h), (0, 0, 0), glass_win()).parent = root
    for (sx, sz, x, z) in [(w + 0.16, 0.1, 0, h / 2), (w + 0.16, 0.14, 0, -h / 2), (0.1, h, -w / 2, 0), (0.1, h, w / 2, 0), (0.06, h, 0, 0), (w, 0.06, 0, 0)]:
        T.box(f'{name}_f{x:.1f}{z:.1f}{sx:.2f}', (sx, 0.1, sz), (x, -0.03, z), Mf).parent = root
    if shutters:
        Ms = M(f'Shutter{shutters}', shutters, rough=0.6)
        for s in (-1, 1): B.rbox(f'{name}_sh{s}', (0.42, 0.06, h + 0.1), (s * (w / 2 + 0.3), -0.02, 0), Ms, root, 0.03)
    return root

def room(name, o, w, d, h, wall_m, floor_m, ceil_m=None, holes=None, t=0.15, light=350, light_color=(1.0, 0.92, 0.8)):
    """Closed interior box: floor centre o; x o.x-w/2..+w/2, y o.y-d/2..+d/2. holes = {'S'|'N'|'W'|'E': [(u, width, zb, zt)]};
    u runs from the wall's left end seen from inside the room: S from x-, N from x+, W from y+, E from y-."""
    ox, oy, oz = o; holes = holes or {}; x0, x1, y0, y1 = ox - w / 2, ox + w / 2, oy - d / 2, oy + d / 2
    root = B.empty(name, (0, 0, 0))
    T.box(name + '_floor', (w + 2 * t, d + 2 * t, 0.1), (ox, oy, oz - 0.05), floor_m).parent = root
    if ceil_m is not False:
        T.box(name + '_ceil', (w + 2 * t, d + 2 * t, 0.1), (ox, oy, oz + h + 0.05), ceil_m or white()).parent = root
    wall(name + '_S', (x0 - t / 2, y0 - t / 2), (x1 + t / 2, y0 - t / 2), h, t, wall_m, [(u + t / 2, *r) for (u, *r) in holes.get('S', [])], root, oz)
    wall(name + '_N', (x1 + t / 2, y1 + t / 2), (x0 - t / 2, y1 + t / 2), h, t, wall_m, [(u + t / 2, *r) for (u, *r) in holes.get('N', [])], root, oz)
    wall(name + '_W', (x0 - t / 2, y1 + t / 2), (x0 - t / 2, y0 - t / 2), h, t, wall_m, [(u + t / 2, *r) for (u, *r) in holes.get('W', [])], root, oz)
    wall(name + '_E', (x1 + t / 2, y0 - t / 2), (x1 + t / 2, y1 + t / 2), h, t, wall_m, [(u + t / 2, *r) for (u, *r) in holes.get('E', [])], root, oz)
    if light: area(name + '_light', (ox, oy, oz + h - 0.05), light, min(w, d) * 0.6, light_color)
    return root

def outdoor_view(name, centre, dist=7.0, side='N'):
    """A bright backdrop (lawn, trees, fence) seen through an interior window so it isn't empty sky."""
    cx, cy = centre; r = random.Random(len(name))
    T.box(name + '_lawn', (40, 30, 0.1), (cx, cy + (dist + 15) * (1 if side == 'N' else -1), -0.3), grass_mat())
    for k in range(5):
        tree(f'{name}_t{k}', (cx - 12 + k * 6 + r.uniform(-1, 1), cy + (dist + 4 + r.uniform(0, 6)) * (1 if side == 'N' else -1), -0.25), h=r.uniform(5, 7), seed=k)

# ==================================================================================== NATURE / STREET FURNITURE
def tree(name, loc, h=7.0, seed=0):
    r = random.Random(seed); root = B.empty(name, loc)
    T.cyl(name + '_t', 0.35 * h / 7, 0.25 * h / 7, h * 0.55, (0, 0, h * 0.27), M('Bark', '#8a5a36', rough=0.9), seg=7).parent = root
    Mg = M(f'Leaf{seed % 3}', ['#4caf50', '#5cbf45', '#3e9e44'][seed % 3], rough=0.8)
    for k in range(3):
        s = h * r.uniform(0.26, 0.34)
        T.sphere(f'{name}_c{k}', s, (r.uniform(-.5, .5) * h * 0.15, r.uniform(-.5, .5) * h * 0.15, h * (0.7 + 0.1 * k)), Mg, seg=12, ring=8).parent = root
    return root

def bush(name, loc, s=0.9, c='#4fae3f'):
    root = B.empty(name, loc); Mb = M(f'Bush{c}', c, rough=0.85)
    for k, (dx, dz, f) in enumerate([(0, 0.35, 1.0), (0.45, 0.28, 0.75), (-0.45, 0.28, 0.75)]):
        T.sphere(f'{name}_{k}', 0.5 * s * f, (dx * s, 0, dz * s), Mb, seg=12, ring=8).parent = root
    return root

def car(name, loc, rot_z, c):
    root = B.empty(name, loc, rot=(0, 0, rad(rot_z))); Mc = M(f'Car{c}', c, rough=0.3)
    B.rbox(name + '_b', (1.9, 4.2, 0.8), (0, 0, 0.75), Mc, root, 0.2)
    B.rbox(name + '_c', (1.7, 2.3, 0.7), (0, 0.2, 1.45), M('CarGlass', '#9fd3ee', rough=0.1), root, 0.15)
    for x in (-0.9, 0.9):
        for y in (-1.3, 1.3): T.cyl(f'{name}_w{x}{y}', 0.38, 0.38, 0.3, (x, y, 0.38), M('Tyre', '#222222'), seg=12, rot=(0, rad(90), 0)).parent = root
    return root

def lamp(name, loc):
    root = B.empty(name, loc); Ms = M('LampPost', '#3b4a5a', rough=0.4, metal=0.5)
    T.cyl(name + '_p', 0.09, 0.07, 5.0, (0, 0, 2.5), Ms, seg=10).parent = root
    B.rbox(name + '_arm', (0.12, 1.1, 0.12), (0, -0.5, 4.95), Ms, root, 0.04)
    B.rbox(name + '_h', (0.4, 0.6, 0.18), (0, -1.0, 4.85), Ms, root, 0.06)
    T.box(name + '_bulb', (0.3, 0.45, 0.04), (0, -1.0, 4.75), M('LampGlow', '#fff3c4', emit=1.5)).parent = root
    return root

def mailbox(name, loc, rot_z=0, c='#2e6fd8'):
    root = B.empty(name, loc, rot=(0, 0, rad(rot_z)))
    T.cyl(name + '_p', 0.05, 0.05, 1.0, (0, 0, 0.5), M('Post', '#7a5a3a'), seg=8).parent = root
    B.rbox(name + '_b', (0.32, 0.55, 0.32), (0, 0, 1.15), M(f'Mail{c}', c, rough=0.4), root, 0.1)
    B.rbox(name + '_f', (0.04, 0.06, 0.22), (0.18, 0.12, 1.3), M('Flag', '#e74c3c'), root, 0.01)
    return root

def fence(name, a, b, h=1.1, c='#ffffff', step=0.45):
    a, b = Vector(a), Vector(b); L = (b - a).length; d = (b - a).normalized(); ang = math.atan2(d.y, d.x)
    root = B.empty(name, (a.x, a.y, 0), rot=(0, 0, ang)); Mf = M(f'Fence{c}', c, rough=0.6)
    for k in range(int(L / step) + 1):
        B.rbox(f'{name}_p{k}', (0.1, 0.05, h), (k * step, 0, h / 2), Mf, root, 0.02)
    for z in (0.35, h - 0.25): T.box(f'{name}_r{z}', (L, 0.06, 0.09), (L / 2, 0.04, z), Mf).parent = root
    return root

# ==================================================================================== TOWN
HOUSE_COLS = [('#f6c85f', '#c0392b'), ('#a8d8ea', '#34495e'), ('#f5b7b1', '#5d4037'), ('#c8e6a0', '#2c3e50'), ('#ffffff', '#8e44ad'), ('#ffd8a8', '#1f618d')]

def house(name, loc, rot_z, wall_c, roof_c, w=11.0, d=9.0, h=3.0, seed=0):
    """Plain neighbour house (no interior), front wall faces -Y before rot_z, centred on loc's x, front wall at loc y."""
    root = B.empty(name, loc, rot=(0, 0, rad(rot_z)))
    Mw = M(f'Wall{wall_c}', wall_c, rough=0.7); Mr = M(f'Roof{roof_c}', roof_c, rough=0.6)
    B.rbox(name + '_body', (w, d, h), (0, d / 2, h / 2), Mw, root, 0.04)
    r = gable(name + '_roof', -w / 2, w / 2, 0, d, h, 2.0, Mr); r.parent = root
    for k, x in enumerate((-w / 2, w / 2)):
        bm = bmesh.new(); vv = [bm.verts.new(p) for p in [(x, 0, h), (x, d, h), (x, d / 2, h + 2.0)]]; bm.faces.new(vv)
        o = T.mesh_obj(f'{name}_ge{k}', bm, Mw); o.modifiers.new('s', 'SOLIDIFY').thickness = 0.12; o.parent = root
    B.rbox(name + '_door', (1.0, 0.12, 2.1), (-1.5, -0.04, 1.05), M(f'Door{roof_c}', roof_c, rough=0.4), root, 0.04)
    for x in (-3.6, 1.2, 3.6):
        if x != -1.5: window(f'{name}_w{x}', (x, -0.08, 1.6), 0, 1.3, 1.1, parent=root, shutters=roof_c if seed % 2 else None)
    B.rbox(name + '_step', (1.6, 0.8, 0.18), (-1.5, -0.45, 0.09), M('Concrete', '#cfcac0'), root, 0.03)
    T.box(name + '_path', (1.2, 9.8, 0.04), (-1.5, -5.4, 0.02), walk_mat()).parent = root
    bush(name + '_b1', (loc[0] + (3.5 if rot_z == 0 else -3.5), loc[1] + (-1.2 if rot_z == 0 else 1.2), 0), 1.0)
    return root

def street(x0=-200, x1=200, detail=1.0):
    """Maple Street: road, kerbs, sidewalks, dashed line, grass verges, lamps."""
    T.box('ground', (900, 480, 0.2), (0, 0, -0.1), grass_mat())   # |y| < 240: never under the interiors at y +-300
    T.box('road', (x1 - x0, 9.0, 0.06), ((x0 + x1) / 2, 0, 0.0), road_mat())
    for s in (1, -1):
        T.box(f'kerb{s}', (x1 - x0, 0.25, 0.16), ((x0 + x1) / 2, s * 4.6, 0.06), M('Kerb', '#bdb8ad'))
        T.box(f'walk{s}', (x1 - x0, 2.4, 0.14), ((x0 + x1) / 2, s * 5.95, 0.05), walk_mat())
    Ml = M('RoadLine', '#f5d142', rough=0.5)
    for k in range(int((x1 - x0) / 6)):
        T.box(f'dash{k}', (2.6, 0.18, 0.02), (x0 + 3 + k * 6, 0, 0.035), Ml)
    for k in range(int((x1 - x0) / 32) + 1):
        lamp(f'lampN{k}', (x0 + 8 + k * 32, 7.4, 0.12)); l2 = lamp(f'lampS{k}', (x0 + 24 + k * 32, -7.4, 0.12)); l2.rotation_euler.z = rad(180)

def hero_house(detail=1.0):
    """The narrator's house (north side, origin x). Returns H with 'door', 'garage_door', 'porch', 'garage_floor'."""
    Mw = M('HeroWall', '#f3e3c3', rough=0.7); Mr = M('HeroRoof', '#7b3f2b', rough=0.6); Mt = white(); Mg = M('GarageWall', '#e8d6b0', rough=0.7)
    y0, y1, h = 17.0, 27.0, 3.0
    root = B.empty('HeroHouse')
    wall('hh_front', (-7, y0), (7, y0), h, 0.2, Mw, [(5.0, 1.0, 0, 2.1)], root)          # door x -2.0
    wall('hh_back', (7, y1), (-7, y1), h, 0.2, Mw, [(7.0, 1.0, 0, 2.1)], root)           # back door x 0
    wall('hh_west', (-7, y1), (-7, y0), h, 0.2, Mw, [], root)
    wall('hh_east', (7, y0), (7, y1), h, 0.2, Mw, [], root)
    T.box('hh_floor', (14, 10, 0.2), (0, 22, 0.0), wood_floor()).parent = root
    T.box('hh_ceil', (14.2, 10.2, 0.12), (0, 22, h + 0.06), white()).parent = root
    T.box('hh_inwall', (0.15, 10, h), (2.0, 22, h / 2), M('InWall', '#e9eef3')).parent = root   # hallway wall inside
    T.box('hh_inwall2', (9.0, 0.15, h), (-2.5, 20.2, h / 2), M('InWall', '#e9eef3')).parent = root
    area('hh_inlight', (-2.0, 18.8, h - 0.1), 120, 1.2)
    r = gable('hh_roof', -7, 7, y0, y1, h, 2.4, Mr); r.parent = root
    gable_ends('hh_ge', -7, 7, y0, y1, h, 2.4, Mw)
    # front door: leaf hinged at x -2.5, swings into the house (rotation z 0 -> -100 deg)
    hinge = B.empty('hh_door_hinge', (-2.5, y0 + 0.05, 0), root)
    B.rbox('hh_door', (0.98, 0.07, 2.08), (0.49, 0, 1.04), M('FrontDoor', '#2e6fa8', rough=0.35), hinge, 0.03)
    T.sphere('hh_knob', 0.05, (0.85, -0.06, 1.0), M('Brass', '#d4a73a', rough=0.3, metal=0.8)).parent = hinge
    for (sx, sz, x, z) in [(0.12, 2.2, -2.56, 1.1), (0.12, 2.2, -1.44, 1.1), (1.24, 0.12, -2.0, 2.16)]:
        T.box(f'hh_trim{x}{z}', (sx, 0.26, sz), (x, y0, z), Mt).parent = root
    B.rbox('hh_porch', (2.6, 1.4, 0.2), (-2.0, y0 - 0.7, 0.1), M('Concrete', '#cfcac0'), root, 0.03)
    T.box('hh_path', (1.3, 9.4, 0.04), (-2.0, 11.0, 0.02), walk_mat()).parent = root
    for x in (-5.4, 1.6, 4.6):
        window(f'hh_win{x}', (x, y0 - 0.12, 1.65), 0, 1.4, 1.2, parent=root, shutters='#2e6fa8')
    # garage (x 7..13)
    wall('gg_front', (7, y0), (13, y0), h, 0.2, Mg, [(3.0, 4.8, 0, 2.6)], root)
    wall('gg_back', (13, y1), (7, y1), h, 0.2, Mg, [], root)
    wall('gg_east', (13, y0), (13, y1), h, 0.2, Mg, [], root)
    T.box('gg_floor', (6, 10, 0.12), (10, 22, 0.0), M('GarageFloor', '#b9b5ad', rough=0.8)).parent = root
    T.box('gg_ceil', (6.2, 10.2, 0.12), (10, 22, h + 0.06), M('GarageCeil', '#d8d2c4')).parent = root
    gd = B.empty('gg_door', (10, y0 + 0.02, 0), root)
    for k in range(5):
        B.rbox(f'gg_panel{k}', (4.8, 0.08, 0.52), (0, 0, 0.27 + k * 0.52), M('GarageDoor', '#fdfdf8', rough=0.5), gd, 0.03)
    area('gg_light', (10, 22, h - 0.05), 160, 2.0)
    Ms = M('Shelf', '#8d6e4b', rough=0.7)
    for k in range(3):
        T.box(f'gg_shelf{k}', (0.5, 3.0, 0.06), (12.6, 25.0, 0.6 + k * 0.7), Ms).parent = root
        for j in range(4): B.rbox(f'gg_bx{k}{j}', (0.4, 0.5, 0.35), (12.6, 23.9 + j * 0.7, 0.81 + k * 0.7), M(f'Box{j%3}', ['#c49a6c', '#5d9cec', '#e74c3c'][j % 3]), root, 0.03)
    bike = B.empty('gg_bike', (8.0, 25.8, 0), root)
    for y in (-0.5, 0.5): T.cyl(f'gg_wh{y}', 0.33, 0.33, 0.05, (0, y, 0.33), M('Tyre', '#222222'), seg=16, rot=(0, rad(90), 0)).parent = bike
    T.box('gg_bframe', (0.05, 1.0, 0.05), (0, 0, 0.6), M('BikeRed', '#e74c3c')).parent = bike
    T.box('gg_drive', (5.4, 10.3, 0.05), (10, 11.6, 0.025), M('Driveway', '#c7c2b8', rough=0.8)).parent = root
    # yard
    mailbox('hh_mail', (-5.5, 8.2, 0.12), 0)
    bush('hh_b1', (-5.5, 16.0, 0), 1.1); bush('hh_b2', (4.0, 16.0, 0), 1.0); bush('hh_b3', (-0.4, 16.1, 0), 0.8)
    tree('hh_tree', (-11, 12, 0), 8, 2)
    if detail >= 1.0:
        fence('hh_fenceW', (-8.5, 28), (-8.5, 45)); fence('hh_fenceE', (14.5, 28), (14.5, 45)); fence('hh_fenceN', (-8.5, 45), (14.5, 45))
        tree('hh_tree2', (6, 36, 0), 9, 1)
        B.rbox('hh_shed', (3, 2.5, 2.4), (-4, 40, 1.2), M('Shed', '#b5651d'), None, 0.05)
    H.update(door=hinge, garage_door=gd, porch=Vector((-2.0, y0 - 0.7, 0.2)), house=root)
    return H

def downtown(detail=1.0):
    """Shop fronts x 60..150 (north side, fronts at y 12, face -Y): coloured facades, striped awnings, big windows, barber pole at x 84."""
    cols = ['#e67e22', '#5dade2', '#f4d03f', '#58d68d', '#ec7063', '#af7ac5', '#48c9b0', '#f5b041']
    for k in range(8):
        x = 66 + k * 11.5; c = cols[k]; hgt = [6.5, 8.0, 6.0, 9.0, 7.0, 6.5, 8.5, 7.0][k]
        B.rbox(f'shop{k}', (11.2, 10, hgt), (x, 17, hgt / 2), M(f'Shop{c}', c, rough=0.7), None, 0.05)
        T.box(f'shop{k}_top', (11.4, 10.2, 0.3), (x, 17, hgt + 0.15), white())
        T.box(f'shop{k}_win', (6.0, 0.1, 2.0), (x + 1.8, 11.97, 1.6), glass_win())
        T.box(f'shop{k}_door', (1.3, 0.1, 2.3), (x - 3.0, 11.97, 1.15), M('ShopDoor', '#3e2c23', rough=0.4))
        for j in range(8):   # striped awning
            T.box(f'shop{k}_aw{j}', (11.0 / 8, 1.6, 0.06), (x - 5.5 + 11.0 / 16 + j * 11.0 / 8, 11.2, 3.2 - 0.0), M('AwnA' if j % 2 else f'Awn{c}', '#ffffff' if j % 2 else c), rot=(rad(-18), 0, 0))
        if hgt > 7: window(f'shop{k}_up', (x, 11.95, hgt - 2.0), 0, 2.2, 1.2)
    # barber pole at the barber shop (k = 2, x 89 -> door x 86)
    pole = B.empty('barberpole', (84.0, 11.8, 1.6))
    T.cyl('bp_glass', 0.16, 0.16, 1.1, (0, 0, 0), stripe_mat(), seg=20).parent = pole
    for z in (-0.6, 0.6): T.cyl(f'bp_cap{z}', 0.2, 0.2, 0.12, (0, 0, z), M('Chrome', '#dfe6ea', rough=0.2, metal=0.9), seg=20).parent = pole
    H['barber_pole'] = pole
    for k in range(3):
        b = B.empty(f'bench{k}', (72 + k * 30, 7.6, 0.12))
        B.rbox(f'bench{k}_s', (1.8, 0.5, 0.08), (0, 0, 0.45), M('BenchWood', '#a0522d'), b, 0.02)
        B.rbox(f'bench{k}_b', (1.8, 0.08, 0.45), (0, 0.24, 0.75), M('BenchWood', '#a0522d'), b, 0.02)
        for x in (-0.8, 0.8): B.rbox(f'bench{k}_l{x}', (0.08, 0.45, 0.45), (x, 0, 0.22), M('Iron', '#2d3436'), b, 0.01)

def stripe_mat():
    """Red/white/blue spiral stripes (barber pole)."""
    if 'PoleStripe' in B._M: return B._M['PoleStripe']
    m = bpy.data.materials.new('PoleStripe'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    p = N['Principled BSDF']; p.inputs['Roughness'].default_value = 0.15
    tc = N.new('ShaderNodeTexCoord'); wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'DIAGONAL'
    wv.inputs['Scale'].default_value = 3.0; L.new(tc.outputs['Object'], wv.inputs['Vector'])
    ramp = N.new('ShaderNodeValToRGB'); cr = ramp.color_ramp; cr.interpolation = 'CONSTANT'
    cr.elements[0].color = (*B.lin('#d92b2b'), 1); cr.elements[1].position = 0.66; cr.elements[1].color = (*B.lin('#2453b8'), 1)
    e = cr.elements.new(0.33); e.color = (1, 1, 1, 1)
    L.new(wv.outputs['Fac'], ramp.inputs['Fac']); L.new(ramp.outputs['Color'], p.inputs['Base Color'])
    B._M['PoleStripe'] = m; return m

def school(detail=1.0):
    """School building x -150..-96 (front y 30, faces -Y), steps + doors at x -123, flagpole, schoolyard court with hoop."""
    Mb = tex_mat('SchoolBrick', '#c0563b', '#b34e35', '#e8d9c4', scale=2.2, bw=0.9, rh=0.32, msize=0.03, offset=0.5)
    B.rbox('school', (54, 16, 9), (-123, 38, 4.5), Mb, None, 0.05)
    T.box('school_top', (54.4, 16.4, 0.5), (-123, 38, 9.25), white())
    T.box('school_entry', (8, 1.2, 4.2), (-123, 29.5, 2.1), white())
    for x in (-124.2, -121.8): T.box(f'school_door{x}', (2.1, 0.1, 2.6), (x, 28.85, 1.3), M('SchoolDoor', '#2e86de', rough=0.3))
    for k in range(3): T.box(f'school_step{k}', (8, 0.5, 0.18), (-123, 28.6 - k * 0.5, 0.09 + (2 - k) * 0.18), M('Concrete', '#cfcac0'))
    for row in (2.0, 5.6):
        for k in range(10):
            x = -147 + k * 5.4
            if abs(x + 123) > 5: window(f'sch_w{row}{k}', (x, 29.9, row + 0.6), 0, 2.6, 1.6)
    fp = B.empty('flagpole', (-112, 26, 0))
    T.cyl('fp_p', 0.08, 0.06, 10, (0, 0, 5), M('Chrome', '#dfe6ea', rough=0.2, metal=0.9), seg=10).parent = fp
    T.box('fp_flag', (1.8, 0.03, 1.1), (0.95, 0, 9.3), M('Flag2', '#2e86de', rough=0.6)).parent = fp
    T.box('sch_lawn_path', (6, 23, 0.04), (-123, 17.5, 0.02), walk_mat())
    # schoolyard court
    T.box('court', (22, 16, 0.05), (-139, 18, 0.025), M('Court', '#3d7fbf', rough=0.6))
    Ml = M('CourtLine', '#ffffff')
    for (sx, sy, x, y) in [(22, 0.12, -139, 10.06), (22, 0.12, -139, 25.94), (0.12, 16, -149.94, 18), (0.12, 16, -128.06, 18), (6, 0.12, -139, 20.2)]:
        T.box(f'cl{x}{y}', (sx, sy, 0.02), (x, y, 0.06), Ml)
    hoop = B.empty('hoop', (-139, 25.5, 0))
    T.cyl('hoop_p', 0.1, 0.1, 3.4, (0, 0.4, 1.7), M('Iron', '#2d3436'), seg=10).parent = hoop
    T.box('hoop_board', (1.8, 0.06, 1.1), (0, 0.0, 3.35), white()).parent = hoop
    T.box('hoop_sq', (0.6, 0.07, 0.45), (0, -0.01, 3.2), M('Red', '#e74c3c')).parent = hoop
    ring = T.cyl('hoop_ring', 0.24, 0.24, 0.03, (0, -0.32, 3.05), M('Orange', '#ff7f27'), seg=20); ring.parent = hoop
    H['hoop'] = hoop
    rack = B.empty('bikerack', (-108, 22, 0))
    for k in range(5): T.cyl(f'rack{k}', 0.03, 0.03, 0.8, (k * 0.5, 0, 0.4), M('Chrome', '#dfe6ea', rough=0.2, metal=0.9), seg=8).parent = rack

def town(detail=1.0, downtown_on=True, school_on=True, houses=True, cars=True, x0=-200, x1=200):
    """The exterior: street + hero house + neighbours (+ downtown, school). Build only what the camera sees."""
    street(x0, x1, detail)
    hero_house(detail)
    if houses:
        k = 0
        for x in (-72, -48, -24, 24, 48):
            if x0 - 10 < x < x1 + 10:
                wc, rc = HOUSE_COLS[k % 6]; house(f'nh{k}', (x, 17, 0), 0, wc, rc, seed=k); k += 1
        for x in (-60, -36, -12, 12, 36, 60):
            if x0 - 10 < x < x1 + 10:
                wc, rc = HOUSE_COLS[(k + 2) % 6]; house(f'sh{k}', (x, -17, 0), 180, wc, rc, seed=k); k += 1
        for k, x in enumerate(range(-84, 90, 12)):
            if x0 < x < x1: tree(f'vt{k}', (x + 6, 9.8 if k % 2 else -9.8, 0), 6.5 + (k % 3), k)
    if downtown_on: downtown(detail)
    if school_on: school(detail)
    if cars:
        cc = ['#e74c3c', '#3498db', '#f1c40f', '#2ecc71', '#ecf0f1', '#9b59b6']
        for k, (x, s) in enumerate([(-40, 1), (-18, -1), (30, 1), (52, -1), (95, 1), (120, -1), (-100, -1), (-75, 1)]):
            if x0 < x < x1: car(f'pcar{k}', (x, s * 3.4, 0), 90, cc[k % 6])
    # hills far away
    for k in range(9):
        a = k * 40; T.sphere(f'hill{k}', 120, (math.cos(rad(a)) * 420, math.sin(rad(a)) * 420, -70), M('Hill', '#5fae48', rough=0.9), (1.6, 1.6, 0.6), seg=20, ring=10)
    return H

# ==================================================================================== INTERIORS
def height_marks(root_loc, face_y, x, ceil_z, parent=None):
    """Pencil marks + labels: the 'how tall' history. On the wall (facing +Y at face_y) up to ceil_z, then across the ceiling (+Y)."""
    Mp = M('Pencil', '#3a3a44', rough=0.6); Mt = M('PencilText', '#2c2c36', rough=0.6)
    marks = [54, 57, 59, 60, 60, 60, 65, 70, 75, 80, 85, 90, 95, 100, 105, 110, 115, 120, 125, 130, 135, 140, 145, 150]
    seen = {}
    for k, n in enumerate(marks):
        z = 1.75 + (n - 70) * 0.035; dup = seen.get(n, 0); seen[n] = dup + 1
        if z < ceil_z - 0.03:
            T.box(f'mark{k}', (0.26, 0.012, 0.012), (x, face_y + 0.006, z + dup * 0.018), Mp)
            if not dup: text(f'markt{k}', ft(n), (x + 0.27, face_y + 0.008, z + 0.012), (90, 0, 180), 0.075, Mt, align='CENTER')
        else:   # across the ceiling
            d = z - ceil_z
            T.box(f'mark{k}', (0.26, 0.012, 0.012), (x, face_y + d + 0.02, ceil_z - 0.006), Mp)
            text(f'markt{k}', ft(n), (x + 0.27, face_y + d + 0.02, ceil_z - 0.008), (180, 0, 180), 0.075, Mt)

def bed(name, loc, rot_z=0, length=1.5, w=0.95, blanket='#3b6fd8'):
    """Single bed, head end at local +Y. Root at the floor under the bed centre. Returns root (mattress top z 0.55)."""
    root = B.empty(name, loc, rot=(0, 0, rad(rot_z))); Mw = M('BedWood', '#a8754a', rough=0.5)
    T.box(name + '_frame', (w + 0.08, length + 0.08, 0.25), (0, 0, 0.25), Mw).parent = root
    B.rbox(name + '_head', (w + 0.12, 0.1, 1.0), (0, length / 2 + 0.06, 0.5), Mw, root, 0.03)
    B.rbox(name + '_foot', (w + 0.12, 0.1, 0.62), (0, -length / 2 - 0.06, 0.31), Mw, root, 0.03)
    B.rbox(name + '_matt', (w, length, 0.18), (0, 0, 0.46), white(), root, 0.05)
    B.rbox(name + '_blank', (w + 0.04, length * 0.68, 0.06), (0, -length * 0.16, 0.57), M(f'Blanket{blanket}', blanket, rough=0.8), root, 0.03)
    B.rbox(name + '_pillow', (w * 0.7, 0.32, 0.12), (0, length / 2 - 0.22, 0.6), M('Pillow', '#fbfbfb', rough=0.7), root, 0.06)
    for x in (-1, 1):
        for y in (-1, 1): T.box(f'{name}_leg{x}{y}', (0.07, 0.07, 0.13), (x * w / 2, y * length / 2, 0.06), Mw).parent = root
    return root

def balloon(name, txt, loc, c='#e74c3c', string_to=None):
    """Round party balloon with a number printed on it, floating at loc; string down to string_to."""
    root = B.empty(name, loc)
    T.sphere(name + '_b', 0.24, (0, 0, 0), M(f'Balloon{c}', c, rough=0.15), (1, 1, 1.15), seg=24, ring=16).parent = root
    text(name + '_t', txt, (0, -0.25, 0.0), (90, 0, 0), 0.26, white(), root, extrude=0.012)
    T.cyl(name + '_knot', 0.03, 0.015, 0.05, (0, 0, -0.29), M(f'Balloon{c}', c), seg=8).parent = root
    if string_to:
        p = Vector(string_to) - Vector(loc)
        T.tube(name + '_s', [(0, 0, -0.31), (p.x * 0.5 + 0.05, p.y * 0.5, (p.z - 0.31) * 0.5), tuple(p)], 0.004, M('String', '#eeeeee'), root)
    return root

def gift(name, loc, c='#9b59b6', s=0.3):
    root = B.empty(name, loc)
    B.rbox(name + '_b', (s, s, s * 0.8), (0, 0, s * 0.4), M(f'Gift{c}', c, rough=0.4), root, 0.02)
    for r in ((s + 0.01, 0.05, s * 0.82), (0.05, s + 0.01, s * 0.82)): T.box(f'{name}_r{r[0]}', r, (0, 0, s * 0.41), M('Ribbon', '#f1c40f')).parent = root
    return root

def bedroom(o=(0.0, 300.0, 0.0), detail=1.0):
    """The narrator's bedroom (see docstring). H['bed'], H['balloon'], H['bedroom_door'] (doorway centre), H['marks_x']."""
    ox, oy, oz = o; w, d, h = 4.6, 4.2, 2.7
    Mw = M('BedroomWall', '#9fc9e8', rough=0.8)
    room('bedroom', o, w, d, h, Mw, wood_floor(), holes={'S': [(3.5, 0.95, 0, 2.1)], 'N': [(2.9, 1.4, 0.9, 2.1)]}, light=110)
    y0 = oy - d / 2
    for (sx, sz, x, z) in [(0.1, 2.2, ox + 1.2 - 0.525, 1.1), (0.1, 2.2, ox + 1.2 + 0.525, 1.1), (1.15, 0.1, ox + 1.2, 2.15)]:
        T.box(f'br_trim{x:.2f}{z}', (sx, 0.2, sz), (x, y0, z), white())
    height_marks(o, y0, ox + 1.2 - 0.85, h)
    H['marks_x'] = ox + 1.2 - 0.85; H['marks_y'] = y0
    H['bedroom_door'] = Vector((ox + 1.2, y0, 0))
    # window (north wall, centre x ox - 0.6) with curtains + the view outside
    for s in (-1, 1): B.rbox(f'br_curt{s}', (0.45, 0.1, 1.5), (ox - 0.6 + s * 0.85, oy + d / 2 - 0.12, 1.45), M('Curtain', '#f7dc6f', rough=0.9), None, 0.04)
    T.box('br_sill', (1.6, 0.25, 0.06), (ox - 0.6, oy + d / 2 - 0.05, 0.88), white())
    area('br_sunpatch', (ox - 0.6, oy + d / 2 + 0.6, 1.6), 150, 1.4, (1.0, 0.95, 0.85), rot=(rad(-70), 0, 0))
    outdoor_view('br_out', (ox, oy + d / 2), 6.0, 'N')
    # bed (east wall, head north)
    b = bed('bed', (ox + w / 2 - 0.55, oy + 0.75, oz), 0, 1.5); H['bed'] = b
    H['bed_foot'] = Vector((ox + w / 2 - 0.55, oy + 0.75 - 0.81, 0.62))
    ns = B.empty('nightstand', (ox + w / 2 - 0.3, oy + d / 2 - 0.3, oz))
    B.rbox('ns_b', (0.45, 0.4, 0.5), (0, 0, 0.25), M('BedWood', '#a8754a'), ns, 0.02)
    B.rbox('clock', (0.2, 0.1, 0.13), (0, 0, 0.57), M('ClockRed', '#e74c3c', rough=0.3), ns, 0.03)
    T.box('clock_face', (0.14, 0.02, 0.07), (0, -0.05, 0.57), M('ClockGlow', '#7dff9a', emit=2.0)).parent = ns
    H['balloon'] = balloon('balloon', '16', (ox + w / 2 - 1.15, oy - 0.25, 1.75), '#e74c3c', string_to=(ox + w / 2 - 1.05, oy + 0.0 - 0.06, 0.62))
    balloon('balloon2', '', (ox + w / 2 - 0.85, oy - 0.45, 1.9), '#3498db', string_to=(ox + w / 2 - 1.05, oy - 0.06, 0.62))
    gift('gift1', (ox + 0.2, oy - 0.9, oz), '#9b59b6'); gift('gift2', (ox + 0.55, oy - 1.05, oz), '#2ecc71', 0.22)
    # desk + chair + poster + rug
    B.rbox('desk', (1.2, 0.55, 0.06), (ox - w / 2 + 0.35, oy - 0.6, 0.74), M('Desk', '#f0f0f0'), None, 0.02)
    for (x, y) in [(-0.55, -0.22), (0.55, -0.22), (-0.55, 0.22), (0.55, 0.22)]:
        T.box(f'desk_l{x}{y}', (0.05, 0.05, 0.72), (ox - w / 2 + 0.35 + y, oy - 0.6 + x, 0.36), M('Desk', '#f0f0f0'))
    bpy.data.objects['desk'].rotation_euler.z = rad(90)
    B.rbox('laptop', (0.35, 0.25, 0.02), (ox - w / 2 + 0.38, oy - 0.6, 0.78), M('Laptop', '#2d3436', rough=0.3), None, 0.01)
    T.box('poster1', (0.02, 0.7, 0.95), (ox - w / 2 + 0.01, oy + 0.6, 1.65), M('Poster1', '#ff7a1a'))
    T.sphere('poster1_ball', 0.2, (ox - w / 2 + 0.025, oy + 0.6, 1.7), M('PosterBall', '#e8590c'), (0.05, 1, 1), seg=16, ring=10)
    T.box('poster2', (0.7, 0.02, 0.5), (ox - 1.3, oy + d / 2 - 0.01, 1.9), M('Poster2', '#8e44ad'))
    T.cyl('rug', 0.9, 0.9, 0.02, (ox - 0.2, oy - 0.1, 0.01), M('Rug', '#e8798a', rough=0.95), seg=32)
    B.rbox('sneakers', (0.3, 0.2, 0.1), (ox + 0.9, oy - 1.4, 0.05), white(), None, 0.03)
    return H

def barber_chair(name, loc, rot_z=0):
    """Red barber chair facing -Y before rot_z (seat top z 0.62)."""
    root = B.empty(name, loc, rot=(0, 0, rad(rot_z))); Mr = M('ChairRed', '#c0392b', rough=0.35); Mc = M('Chrome', '#dfe6ea', rough=0.2, metal=0.9)
    T.cyl(name + '_base', 0.35, 0.35, 0.05, (0, 0, 0.025), Mc, seg=24).parent = root
    T.cyl(name + '_col', 0.07, 0.07, 0.4, (0, 0, 0.25), Mc, seg=12).parent = root
    B.rbox(name + '_seat', (0.6, 0.6, 0.18), (0, 0, 0.53), Mr, root, 0.06)
    B.rbox(name + '_back', (0.6, 0.15, 0.75), (0, 0.3, 0.95), Mr, root, 0.06)
    B.rbox(name + '_head', (0.32, 0.1, 0.18), (0, 0.32, 1.45), Mr, root, 0.05)
    for x in (-0.33, 0.33): B.rbox(f'{name}_arm{x}', (0.09, 0.5, 0.08), (x, 0.0, 0.78), Mc, root, 0.03)
    B.rbox(name + '_foot', (0.4, 0.15, 0.04), (0, -0.45, 0.18), Mc, root, 0.02)
    return root

def barber_shop(o=(80.0, 300.0, 0.0), detail=1.0):
    ox, oy, oz = o; w, d, h = 7.0, 5.0, 3.0
    room('barber', o, w, d, h, M('BarberWall', '#a3e4d7', rough=0.8), checker(), holes={'S': [(1.5, 1.0, 0, 2.2), (4.5, 3.0, 0.8, 2.4)]}, light=200)
    T.box('mirror', (5.0, 0.04, 1.4), (ox, oy + d / 2 - 0.03, 1.55), M('MirrorGlass', '#dbe7ee', rough=0.03, metal=1.0))
    T.box('mirror_frame', (5.2, 0.03, 1.6), (ox, oy + d / 2 - 0.01, 1.55), white())
    T.box('counter', (5.0, 0.45, 0.85), (ox, oy + d / 2 - 0.25, 0.43), M('Counter', '#f8f9f9', rough=0.4))
    for k in range(7):
        x = ox - 2.2 + k * 0.7
        T.cyl(f'bottle{k}', 0.05, 0.05, 0.22, (x, oy + d / 2 - 0.3, 0.97), M(f'Bottle{k%3}', ['#3498db', '#2ecc71', '#e67e22'][k % 3], rough=0.2), seg=10)
    c = barber_chair('chair', (ox, oy + 1.2, oz), 180); H['chair'] = c
    bs = B.rbox('booster', (0.5, 0.5, 0.18), (ox, oy + 1.15, 0.71), M('Booster', '#2e86de', rough=0.5), None, 0.07)
    H['booster'] = bs; H['booster_top'] = Vector((ox, oy + 1.15, 0.80))
    for k in range(3):
        cx = ox - 2.6 + k * 0.7
        B.rbox(f'wait{k}', (0.55, 0.5, 0.08), (cx, oy - d / 2 + 0.4, 0.45), M('WaitSeat', '#34495e'), None, 0.03)
        B.rbox(f'waitb{k}', (0.55, 0.08, 0.5), (cx, oy - d / 2 + 0.18, 0.72), M('WaitSeat', '#34495e'), None, 0.03)
    pole = B.empty('in_pole', (ox + 3.3, oy - 1.0, 1.6))
    T.cyl('ip_glass', 0.12, 0.12, 0.9, (0, 0, 0), stripe_mat(), seg=20).parent = pole
    T.cyl('hair_floor', 0.35, 0.35, 0.01, (ox + 0.4, oy + 0.6, 0.006), M('Hair', '#1e1a18', rough=0.9), seg=12)
    outdoor_view('bb_out', (ox, oy - d / 2), 6.0, 'S')
    return H

def hallway(o=(0.0, -300.0, 0.0), detail=1.0):
    """School corridor along Y (see docstring). H['lockers_W'] / ['lockers_E'] = lists of locker door objects."""
    ox, oy, oz = o; w, d, h = 4.8, 30.0, 3.2
    room('hall', o, w, d, h, M('HallWall', '#f2ecd8', rough=0.8), hall_floor(), holes={'N': [(2.4, 3.6, 0.6, 2.8)]}, light=0)
    for k in range(5): area(f'hall_l{k}', (ox, oy - 12 + k * 6, h - 0.05), 160, 1.6)
    for k in range(5): T.box(f'hall_panel{k}', (1.2, 0.6, 0.03), (ox, oy - 12 + k * 6, h - 0.015), M('Panel', '#ffffff', emit=1.2))
    T.box('hall_stripe_W', (0.02, d, 0.2), (ox - w / 2 + 0.01, oy, 2.2), M('HallStripe', '#2e86de'))
    T.box('hall_stripe_E', (0.02, d, 0.2), (ox + w / 2 - 0.01, oy, 2.2), M('HallStripe', '#2e86de'))
    cols = {'W': '#3d7fbf', 'E': '#e67e22'}; H['lockers_W'], H['lockers_E'] = [], []
    for side, sx in (('W', -1), ('E', 1)):
        Ml = M(f'Locker{side}', cols[side], rough=0.35, metal=0.3); Mv = M('Vent', '#1f2a36')
        y = oy - d / 2 + 1.0; k = 0
        while y < oy + d / 2 - 1.0:
            if (k % 9) == 4:   # classroom door
                T.box(f'cdoor{side}{k}', (0.08, 1.0, 2.2), (ox + sx * (w / 2 - 0.04), y + 0.3, 1.1), M('ClassDoor', '#8e5a2b', rough=0.5))
                T.box(f'cwin{side}{k}', (0.09, 0.35, 0.5), (ox + sx * (w / 2 - 0.04), y + 0.3, 1.55), glass_win())
                y += 1.6; k += 1; continue
            lk = B.rbox(f'locker{side}{k}', (0.5, 0.44, 1.9), (ox + sx * (w / 2 - 0.25), y, 0.95), Ml, None, 0.02)
            for j in range(3): T.box(f'lvent{side}{k}{j}', (0.02, 0.26, 0.03), (ox + sx * (w / 2 - 0.5), y, 1.62 + j * 0.07), Mv)
            T.box(f'lhandle{side}{k}', (0.03, 0.04, 0.14), (ox + sx * (w / 2 - 0.51), y - 0.14, 1.0), M('Chrome', '#dfe6ea', rough=0.2, metal=0.9))
            H[f'lockers_{side}'].append(lk); y += 0.46; k += 1
    area('hall_window', (ox, oy + d / 2 + 0.8, 1.7), 300, 3.0, (1.0, 0.97, 0.9), rot=(rad(-90), 0, 0))
    outdoor_view('hall_out', (ox, oy + d / 2), 5.0, 'N')
    T.box('trophy_case', (0.4, 2.0, 1.8), (ox - w / 2 + 0.2, oy + d / 2 - 2.0, 0.9), glass_win())
    return H

# ==================================================================================== PROPS
def truck(name, loc, rot_z=0, c='#c0392b'):
    """Pickup truck facing -Y before rot_z. Bed floor top z 1.0 from local y +0.45 to +2.65, x -0.85..0.85. H[name] = dict(bed=..)."""
    root = B.empty(name, loc, rot=(0, 0, rad(rot_z))); Mc = M(f'Truck{c}', c, rough=0.3); Mk = M('TruckTrim', '#2d3436', rough=0.5)
    B.rbox(name + '_hood', (2.0, 1.6, 0.75), (0, -1.75, 1.0), Mc, root, 0.15)
    B.rbox(name + '_cab', (2.0, 1.55, 1.45), (0, -0.25, 1.35), Mc, root, 0.15)
    B.rbox(name + '_ws', (1.8, 0.08, 0.6), (0, -1.02, 1.75), M('CarGlass', '#9fd3ee', rough=0.1), root, 0.05, rot=(rad(-25), 0, 0))
    for s in (-1, 1): B.rbox(f'{name}_sw{s}', (0.06, 1.0, 0.55), (s * 1.0, -0.35, 1.75), M('CarGlass', '#9fd3ee', rough=0.1), root, 0.03)
    T.box(name + '_bedfloor', (1.9, 2.25, 0.15), (0, 1.55, 0.92), Mk).parent = root
    for s in (-1, 1): B.rbox(f'{name}_bside{s}', (0.12, 2.3, 0.6), (s * 0.95, 1.55, 1.25), Mc, root, 0.04)
    B.rbox(name + '_tail', (2.0, 0.12, 0.6), (0, 2.68, 1.25), Mc, root, 0.04)
    B.rbox(name + '_chassis', (1.9, 5.3, 0.35), (0, 0.4, 0.62), Mk, root, 0.08)
    B.rbox(name + '_bump', (2.05, 0.2, 0.25), (0, -2.6, 0.62), M('Chrome', '#dfe6ea', rough=0.2, metal=0.9), root, 0.06)
    for s in (-1, 1): T.box(f'{name}_hl{s}', (0.35, 0.05, 0.18), (s * 0.7, -2.56, 1.05), M('Headlight', '#fffbe0', emit=1.0)).parent = root
    for x in (-0.95, 0.95):
        for y in (-1.6, 1.8): T.cyl(f'{name}_w{x}{y}', 0.45, 0.45, 0.35, (x, y, 0.45), M('Tyre', '#222222'), seg=16, rot=(0, rad(90), 0)).parent = root
    H[name] = dict(root=root, bed_top=1.0, bed_y=(0.45, 2.65))
    return root

def ladder(name, loc, h=3.0, rot_z=0, lean=12, c='#d4ac0d'):
    """Step ladder: rails up local +Z, leaning `lean` deg toward -Y (before rot_z). Rungs every 0.3 m. Root at the feet."""
    root = B.empty(name, loc, rot=(rad(-lean), 0, rad(rot_z))); Ml = M(f'Ladder{c}', c, rough=0.4, metal=0.3)
    for s in (-1, 1): B.rbox(f'{name}_r{s}', (0.07, 0.07, h), (s * 0.24, 0, h / 2), Ml, root, 0.02)
    for k in range(int(h / 0.3)): T.box(f'{name}_g{k}', (0.48, 0.05, 0.04), (0, 0, 0.3 + k * 0.3), Ml).parent = root
    return root

def phone(name='phone', glow=True):
    o = B.rbox(name, (0.08, 0.012, 0.16), (0, 0, 0), M('PhoneBody', '#1b1b1f', rough=0.3), None, 0.01)
    if glow: T.box(name + '_scr', (0.068, 0.004, 0.14), (0, -0.008, 0), M('PhoneScreen', '#bfe3ff', emit=1.4)).parent = o
    return o

def basketball(name='ball', loc=(0, 0, 0), r=0.12):
    o = T.sphere(name, r, loc, M('Ball', '#e8590c', rough=0.6), seg=20, ring=12)
    for k, rot in enumerate([(0, 0, 0), (rad(90), 0, 0), (0, rad(90), 0)]):
        t = T.cyl(f'{name}_l{k}', r * 1.01, r * 1.01, r * 0.06, (0, 0, 0), M('BallLine', '#1b1b1b'), seg=20, rot=rot); t.parent = o
    return o

def clipboard(name='clipboard'):
    root = B.empty(name)
    B.rbox(name + '_b', (0.24, 0.015, 0.32), (0, 0, 0), M('Board', '#a0522d'), root, 0.01)
    T.box(name + '_p', (0.2, 0.004, 0.24), (0, -0.01, -0.02), white()).parent = root
    B.rbox(name + '_c', (0.1, 0.02, 0.04), (0, -0.012, 0.15), M('Chrome', '#dfe6ea', rough=0.2, metal=0.9), root, 0.005)
    return root

def whistle_on(c, name=None):
    """Silver whistle on a cord at the chest (coach)."""
    U = c.U; n = name or c.name + '.whistle'
    T.tube(n + '_cord', [(-0.35 * U, -0.48 * U, 1.98 * U), (0, -0.55 * U, 1.35 * U), (0.35 * U, -0.48 * U, 1.98 * U)], 0.025 * U, M('Cord2', '#f4f4f4'), c.pelvis)
    B.rbox(n, (0.22 * U, 0.12 * U, 0.12 * U), (0, -0.58 * U, 1.3 * U), M('Chrome', '#dfe6ea', rough=0.2, metal=0.9), c.pelvis, 0.03 * U)

def tarp(name, loc, size=(5, 4), c='#2e86de'):
    o = T.box(name, (size[0], size[1], 0.03), loc, M(f'Tarp{c}', c, rough=0.6)); return o

def hold(c, obj, side='R', local=(0, 0, -0.85), rot=(0, 0, 0)):
    """Parent a prop to a hand (elbow empty space; hand centre = (0, 0, -0.86 U)). local in U units if small, else metres."""
    e = c.el[side]; obj.parent = e; obj.location = Vector(local) * c.U if max(abs(x) for x in local) < 3 else Vector(local); obj.rotation_euler = rot
    return obj

# ==================================================================================== CAST
HOOD = '#ff7a1a'; SKIN_HERO = '#f0c9a0'
def hero(month=0, name='hero'):
    """THE NARRATOR: black messy hair, ORANGE hoodie (hood at the back, front pocket, white drawstrings), navy jeans, white sneakers.
    Height = hero_h(month). From month 8 his clothes are too small: skin shows at the wrists and ankles."""
    h = hero_h(month)
    c = B.Blocky(name, h, shirt=HOOD, sleeves=HOOD, pants='#2c3e6b', skin=SKIN_HERO, shoes='#f7f7f7', hair='#1e1a18', hair_style='messy')
    U = c.U; Md = M(f'{name}_hood2', '#e8650f', rough=0.7)
    B.rbox(f'{name}.hood', (1.45 * U, 0.42 * U, 0.6 * U), (0, 0.6 * U, 1.82 * U), Md, c.pelvis, 0.16 * U)
    B.rbox(f'{name}.pocket', (1.3 * U, 0.06 * U, 0.55 * U), (0, -0.52 * U, 0.45 * U), Md, c.pelvis, 0.05 * U)
    for s in (1, -1):
        T.tube(f'{name}.cord{s}', [(s * 0.2 * U, -0.53 * U, 1.96 * U), (s * 0.22 * U, -0.55 * U, 1.45 * U)], 0.03 * U, M('Cord', '#ffffff'), c.pelvis)
    for sd in ('L', 'R'):   # sneaker soles (red stripe)
        B.rbox(f'{name}.sole{sd}', (1.0 * U, 1.14 * U, 0.08 * U), (0, -0.06 * U, -0.99 * U), M('SoleRed', '#e74c3c', rough=0.5), c.kn[sd], 0.03 * U)
    if month >= 8:
        Msk = M(f'skin{SKIN_HERO}', SKIN_HERO)
        for sd in ('L', 'R'):
            B.rbox(f'{name}.ankle{sd}', (0.97 * U, 0.97 * U, 0.2 * U), (0, 0, -0.68 * U), Msk, c.kn[sd], 0.05 * U)
            B.rbox(f'{name}.wrist{sd}', (0.94 * U, 0.94 * U, 0.16 * U), (0, 0, -0.6 * U), Msk, c.el[sd], 0.05 * U)
    c.month = month
    return c

FRIEND_LOOKS = [dict(shirt='#2e86de', pants='#34495e', hat=('cap', '#e74c3c'), hair='#3a2a1a', h=1.76),          # TYLER: red cap, blue tee
                dict(shirt='#2ecc71', pants='#1d2b4f', hair='#f2d26a', hair_style='spiky', h=1.80),              # JAY: spiky blond, green tee
                dict(shirt='#8e44ad', pants='#2c3e50', hair='#2a1d14', hair_style='quiff', chain='#e0b23a', h=1.73)]  # MARCUS: purple, gold chain
def friend(i, name=None):
    d = dict(FRIEND_LOOKS[i % 3]); h = d.pop('h'); sk = B.SKINS[[0, 4, 2][i % 3]]
    return B.Blocky(name or ['tyler', 'jay', 'marcus'][i % 3], h, skin=sk, shoes='#2b2b2b', **d)

GIRL_LOOKS = [dict(shirt='#ff6fa5', pants='#5dade2', hair='#f2d26a', hair_style='long', h=1.66),
              dict(shirt='#ffd166', pants='#ffffff', hair='#3a2a1a', hair_style='bun', h=1.63),
              dict(shirt='#4ecdc4', pants='#2c3e50', hair='#c94f2a', hair_style='long', h=1.69)]
def girl(i, name=None):
    d = dict(GIRL_LOOKS[i % 3]); h = d.pop('h'); sk = B.SKINS[[4, 1, 0][i % 3]]
    return B.Blocky(name or f'girl{i}', h, skin=sk, shoes='#ffffff', **d)

def mom(name='mom'):
    """MOM: purple top, cream apron, dark jeans, brown hair in a bun."""
    return B.Blocky(name, 1.68, shirt='#9b59b6', pants='#34495e', skin=SKIN_HERO, shoes='#5d4037', hair='#6b3e26', hair_style='bun', apron='#f5e6c8')

def barber(name='barber'):
    """BARBER: bald, big black moustache, white smock, black trousers, belly."""
    c = B.Blocky(name, 1.75, shirt='#ffffff', pants='#222222', skin='#e8b98c', shoes='#222222', hair_style='bald', belly=0.35)
    U = c.U; zc = c.hh / 2 + 0.04 * U
    B.rbox(f'{name}.stache', (0.7 * U, 0.12 * U, 0.16 * U), (0, -c.hr - 0.03 * U, zc - 0.08 * U), M('Stache', '#2a1d14', rough=0.8), c.neck, 0.06 * U)
    return c

def coach(name='coach'):
    """COACH: red tracksuit with white side stripes, white cap, whistle, belly, clipboard (add with W.hold)."""
    c = B.Blocky(name, 1.86, shirt='#d63031', pants='#d63031', skin='#c98f62', shoes='#ffffff', hat=('cap', '#ffffff'), hair='#1e1a18', belly=0.3)
    for sd in ('L', 'R'):
        B.rbox(f'{name}.stripe{sd}', (0.1 * c.U, 1.0 * c.U, 1.9 * c.U), ((1 if sd == 'L' else -1) * 0.5 * c.U, 0, -0.9 * c.U), white(), c.hip[sd], 0.03 * c.U)
    whistle_on(c); return c

TOWN_LOOKS = [dict(shirt='#ffffff', pants='#2e86de', hair='#3a2a1a', hair_style='short', glasses='gold'),
              dict(shirt='#ff8fab', pants='#5d6d7e', hair='#d9d9d9', hair_style='bun'),                       # old lady
              dict(shirt='#ffd166', pants='#1d4f91', hair='#1e1a18', hair_style='quiff'),
              dict(shirt='#4ecdc4', pants='#4ecdc4', hair='#c94f2a', hair_style='long'),
              dict(shirt='#e74c3c', pants='#34495e', hat=('cap', '#2e86de'), hair='#2a2a2a'),
              dict(shirt='#9b59b6', pants='#ffffff', hair='#d9d9d9', hair_style='short', belly=0.4),
              dict(shirt='#27ae60', pants='#7f8c8d', hat=('beanie', '#f39c12')),
              dict(shirt='#34495e', pants='#bdc3c7', hair='#6b3e26', hair_style='messy')]
def townie(i, name=None):
    d = dict(TOWN_LOOKS[i % len(TOWN_LOOKS)]); sk = B.SKINS[(i * 2 + 1) % 5]
    return B.Blocky(name or f'townie{i}', 1.62 + (i * 0.07) % 0.3, skin=sk, shoes='#3b3b3b', **d)

def extras(specs, f0, f1, seed=2):
    """Living background people: specs = [(cast, i, loc, rot_z, pose, expr)], cast 'townie'|'girl'|'friend'; pose 'a|b' alternates."""
    rr = random.Random(seed); out = []; mk = dict(townie=townie, girl=girl, friend=friend)
    for k, (cast, i, loc, rz, pose, expr) in enumerate(specs):
        c = mk[cast](i, f'xtra{k}_{cast}{i}')
        ph = rr.uniform(0, 6.28); per = rr.choice((6, 8, 10))
        for j, f in enumerate(range(f0, f1 + per, per)):
            f = min(f, f1); hd = (rr.uniform(-12, 8), 25 * math.sin(ph + j * 1.3), rr.uniform(-6, 6))
            ps = pose.split('|'); pz = ps[j % len(ps)]
            c.at(f, loc, rz, pz, None, head=hd)
        c.face(f0, expr); out.append(c)
    return out
