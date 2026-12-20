"""Reusable Roblox-style town building blocks (on blocky.py + toolkit.py).   import blocky_town as BT
First written inside out/taller-every-month/blender/world.py (2026-12-17); moved here 2026-12-20 (Sneeze Town) so every
Roblox-style video starts from them: sky(), area(), tex_mat() + grass/sidewalk/asphalt/wood/checker materials, text() (numbers
only), wall() with holes, gable() roofs, window(), room() interiors, outdoor_view(), tree(), bush(), car(), lamp(), mailbox(),
fence(), house(), hold() (prop to a hand). Build each video's own world (layout, sets, cast) on top of these.
"""
import bpy, bmesh, math, random
from mathutils import Vector
import toolkit as T
import blocky as B

rad = math.radians
M = B.mat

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

def hold(c, obj, side='R', local=(0, 0, -0.85), rot=(0, 0, 0)):
    """Parent a prop to a hand (elbow empty space; hand centre = (0, 0, -0.86 U)). local in U units if small, else metres."""
    e = c.el[side]; obj.parent = e; obj.location = Vector(local) * c.U if max(abs(x) for x in local) < 3 else Vector(local); obj.rotation_euler = rot
    return obj

# ==================================================================================== CAST
