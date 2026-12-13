"""Shared world for 'Geeked Mervin: the house that bounced' (low-poly sequel; autumn, Mervin's house on 40 red rubber balls). Every shot imports this:  import world as W
Builders: setup(), street(), mervin(), you(), neighbour(i), goose(), sweater(house), room(), mervin_kitchen(), your_kitchen().
Layout (see CONTRACT.md): street along X; road y -11..-7; sidewalk y -6.4..-5; your house centred (-7, 0); Mervin's house (5.5, 0).
Houses face -Y (the street). Night unless a shot says otherwise."""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.join(HERE, '..', '..', '..', 'blender')
sys.path.insert(0, SKILL); sys.path.insert(0, HERE)
import bpy
from mathutils import Vector
import toolkit as T
import lowpoly as LP

rad = math.radians
MERVIN_HOUSE = dict(x=5.5, y=0.0, w=6.0, d=6.0, h=6.0, roof_h=4.5, skew=0.5)
YOUR_HOUSE = dict(x=-7.0, y=0.0, w=7.5, d=6.0, h=3.2, roof_h=2.2)
NIGHT = dict(stops=[(0.0, '#3b3f6e'), (0.1, '#2e2d60'), (0.28, '#1b1a48'), (0.6, '#0b0c26')], amb=(0.07, 0.08, 0.16))
DAY = dict(stops=[(0.0, '#e6cfa0'), (0.12, '#cbbfae'), (0.6, '#8e9db6')], amb=(0.5, 0.46, 0.4))   # hazy grey-gold autumn day (shots 1-6)
BALL_R = 0.6; LIFT = 1.1      # Mervin's house sits on 40 rubber balls (r 0.6, slightly squashed) -> floor at z 1.1

def setup(spp=16, pct=100, time='night', fog_start=30, fog_full=140):
    """Scene + sky + light for 'night' or 'day'. Returns the scene."""
    P = NIGHT if time == 'night' else DAY
    LP.FOG[:] = [LP.lin(P['stops'][0][1]), fog_start, fog_full, 0.9]
    LP.FLOOR[0] = 0.16 if time == 'night' else 0.1
    s = LP.reset(spp, pct)
    LP.sky(P['stops'], ambient=P['amb'], amb_strength=1.0, stars=time == 'night')
    if time != 'night': LP.clouds(9, rgb='#e9dcc6', rim='#fff4e0')   # night: stars + moon only (dark cloud blobs read as rocks)
    if time == 'night': LP.moonlight(elev=38, azim=160, energy=1.1)
    else: T.sun(elev=30, azim=210, energy=1.9, color=(1.0, 0.9, 0.74), angle=8)
    s.view_settings.exposure = 0.0 if time == 'night' else 0.35
    return s

# ------------------------------------------------------------------------------------------- street
def street(lit_windows=True, sweater=False, bedroom_lit=True):
    """The whole street. Returns dict of handles (houses, doors, thermometer setter, clock, chimney, pines)."""
    LP.ground('Ground', (260, 200), 3.0, 0.3, flat=[((0, -4), 22), ((0, -9), 60)], m=LP.mat('Grass', '#7a7f3e', LP.pix_noise('grs', 16, 0.72, 1.0, 3), 2.0))
    road = LP.box('Road', (260, 4.2, 0.05), (0, -9.0, 0.0), LP.mat('Road', '#3b3f4a', LP.pix_noise('rd', 16, 0.7, 1.0), 0.6))
    LP.box('RoadVerge', (260, 0.6, 0.08), (0, -11.3, 0.02), LP.mat('Verge', '#8a7a46', LP.pix_noise('vg', 16, 0.7, 1.0, 5), 1.0))
    LP.box('Sidewalk', (260, 1.4, 0.12), (0, -5.7, 0.02), LP.mat('Sidewalk', '#9da3ad', LP.pix_bricks('swb', 16), 1.0))
    out = {}
    out['mervin'] = mervin_house(lit_windows)
    out['your'] = your_house(lit_windows, bedroom_lit)
    # paths from sidewalk to doors
    for x in (MERVIN_HOUSE['x'] + 0.0, YOUR_HOUSE['x']):
        LP.box(f'Path{x}', (1.3, 2.3, 0.06), (x, -4.0, 0.03), LP.mat('Sidewalk', '#9da3ad', LP.pix_bricks('swb', 16), 1.0))
    # neighbour houses down the street (lit windows pop on in shot 2: handles in out['nb_windows'])
    r = random.Random(4); nbw = []
    cols = ['#6f8fa8', '#a8836f', '#7f9a72', '#b0a07a', '#8a7aa0', '#a06f6f']
    for i, x in enumerate([-21, 19, -34, 32, -47, 45, -60, 58]):
        w, h = 6.5 + r.random() * 2, 3.4 + r.random() * 2.6
        hs = LP.gable_house(f'nb{i}', w, 6.0, h, 2.0 + r.random() * 1.5, (x, 1.0, 0), 0, LP.mat(f'nbw{i}', cols[i % 6], LP.pix_planks('pl', 16, 4), 1.0),
                            LP.mat('RoofDark', '#3a3542', LP.pix_shingles(), 1.5), ridge='x', snow=False, ice=False)
        for j, wx in enumerate((-w / 4, w / 4)):
            for k, wz in enumerate([1.6] + ([h - 1.2] if h > 4.6 else [])):
                nbw.append(LP.window(f'nb{i}w{j}{k}', 0.9, 1.0, hs['root'], (wx, -3.05, wz), lit=True))
    out['nb_windows'] = nbw
    for i, x in enumerate(range(-66, 67, 14)):
        w, h = 6 + r.random() * 3, 3.5 + r.random() * 3
        hs = LP.gable_house(f'bk{i}', w, 6.0, h, 2.2 + r.random(), (x + r.uniform(-2, 2), 34 + r.uniform(-3, 3), 0), 180,
                            LP.mat(f'nbw{i % 6}', cols[i % 6], LP.pix_planks('pl', 16, 4), 1.0), LP.mat('RoofDark', '#3a3542', LP.pix_shingles(), 1.5),
                            ridge='x', snow=False, ice=False)
        for j, wx in enumerate((-w / 4, w / 4)):
            if r.random() < 0.7: LP.window(f'bk{i}w{j}', 0.9, 1.0, hs['root'], (wx, -3.05, 1.6), lit=True)
    # pines behind and between houses
    proto = autumn_tree_proto('TreeProto', 6.5); proto.location = (0, 300, -50)
    pproto = pine_proto_bare('PineProto', 7.0); pproto.location = (4, 300, -50)
    spots = []
    rr = random.Random(9)
    for i in range(70):
        x = rr.uniform(-110, 110); y = rr.uniform(7, 80)
        spots.append((x, y))
    spots += [(-1.0, 6.5), (13.5, 4.0), (-14.5, 5.0), (25.0, 9.0), (-27, 8)]
    out['pines'] = LP.pines(proto, spots[0::2]) + [LP.copy(pproto, f'pineB{i}', (x, y, -0.1), (0, 0, i * 1.7), 0.8 + (i % 3) * 0.2) for i, (x, y) in enumerate(spots[1::2])]
    leaf_piles()
    # lamps and mailboxes
    for i, x in enumerate((-1.5, 13.0, -15.0, 27.0, -29.0)):
        LP.lamp_post(f'lamp{i}', (x, -6.6, 0), light=abs(x) < 20)
    LP.mailbox('MailYou', (YOUR_HOUSE['x'] - 2.2, -6.2, 0), rgb='#2c4f8c')
    LP.mailbox('MailMervin', (MERVIN_HOUSE['x'] - 1.8, -6.2, 0), rgb='#7a3fa0')
    # fence between the two front yards
    F = LP.mat('Fence', '#efe9da', LP.pix_planks('fpl', 8, 2), 1.0)
    for k in range(6):
        LP.box(f'fence{k}', (0.12, 0.08, 0.9), (-1.3, -4.6 + k * 0.85, 0.45), F)
    LP.box('fenceRail', (0.06, 4.4, 0.1), (-1.3, -2.5, 0.7), F)
    out['car'] = car('Car', (YOUR_HOUSE['x'] + 5.2, -3.4, 0), 90)
    return out

def mervin_house(lit=True):
    M = MERVIN_HOUSE
    wall = LP.mat('MervinWall', '#7b4aa6', LP.pix_planks('mpl', 16, 4), 1.0)
    roof = LP.mat('MervinRoof', '#2f5560', LP.pix_shingles('msh', 16), 1.4)
    h = LP.gable_house('MervinHouse', M['w'], M['d'], M['h'], M['roof_h'], (M['x'], M['y'], 0), 0, wall, roof, ridge='y', skew=M['skew'], snow=False, ice=False)
    root = h['root']; fy = -M['d'] / 2 - 0.02
    # float: everything of the house hangs from this empty at the bed's centre (rotate/shift it to wobble or roll the house)
    h['float'] = LP.empty('MervinFloat', (M['x'], M['y'], LIFT)); root.parent = h['float']; root.location = (0, 0, 0)
    h['balls'] = ball_bed(M)
    h['door'] = LP.door('MervinDoor', root, (0, fy, 0.2), 1.1, 2.2, '#3d8a4a', hinge='L')
    h['windows'] = [LP.window(f'MervinWin{i}', 1.0, 1.2, root, (x, fy, z), lit=lit, frame='#f2e14a') for i, (x, z) in
                    enumerate([(-1.8, 1.7), (1.8, 1.7), (-1.6 + 0.25, 4.3), (1.9 + 0.25, 4.3)])]
    # round attic window in the front gable
    att = LP.cyl('MervinAttic', 0.55, 0.55, 0.08, (M['skew'] * 0.85, fy - 0.03, M['h'] + 1.4), LP.glow_mat('Glass_#ffd772_2.2', '#ffd772', 2.2, True),
                 seg=8, parent=root, rot=(rad(90), 0, rad(22.5)))
    LP.cyl('MervinAtticF', 0.66, 0.66, 0.06, (M['skew'] * 0.85, fy - 0.0, M['h'] + 1.4), LP.mat('Frame_#f2e14a', '#f2e14a'), seg=8, parent=root,
           rot=(rad(90), 0, rad(22.5)))
    # leaning chimney with the clock (3:00) on its front
    cx, cy = M['skew'] + 1.35, 0.6
    zr = M['h'] + M['roof_h'] * (1 - 1.35 / (M['w'] / 2 + 0.35))
    ch = LP.box('MervinChimney', (0.9, 0.9, 4.0), (cx, cy, zr - 0.6), LP.mat('Brick', '#9a4a3a', LP.pix_bricks('brk', 16), 2.0), root,
                rot=(0, rad(-6), 0), origin=(0, 0, -1))
    LP.box('MervinChimneyCap', (1.1, 1.1, 0.15), (0, 0, 4.05), LP.mat('ChimCap', '#5a5458'), ch)
    h['clock'] = LP.clock('ChimneyClock', ch, (0, -0.47, 3.25), r=0.36, hour=3, minute=0)
    h['chimney'] = ch
    # snow on the roof ridge cap
    # porch light
    LP.cyl('MervinPorchLamp', 0.12, 0.1, 0.25, (0.9, fy - 0.12, 2.75), LP.glow_mat('LampGlow', '#ffd28a', 6.0), seg=6, parent=root)
    LP.point('MervinPorchL', (M['x'] + 0.9, fy - 0.8, LIFT + 2.6), 40)
    h['ridge'] = (M['x'] + M['skew'], M['y'], LIFT + M['h'] + M['roof_h'] + 0.05)  # top of the ridge (stand here; static house)
    h['smoke_base'] = Vector((M['x'] + cx, cy, LIFT + zr - 0.6 + 4.1))
    h['steps'] = door_steps(M, fy)
    h['door_sill'] = Vector((M['x'], M['y'] + fy, LIFT + 0.2))
    return h

def your_house(lit=True, bedroom_lit=True):
    Y = YOUR_HOUSE
    wall = LP.mat('YourWall', '#d8c49a', LP.pix_planks('ypl', 16, 4), 1.2)
    roof = LP.mat('YourRoof', '#6b3f2e', LP.pix_shingles('ysh', 16), 1.4)
    h = LP.gable_house('YourHouse', Y['w'], Y['d'], Y['h'], Y['roof_h'], (Y['x'], Y['y'], 0), 0, wall, roof, ridge='x', snow=False, ice=False)
    root = h['root']; fy = -Y['d'] / 2 - 0.02
    h['door'] = LP.door('YourDoor', root, (0, fy, 0.2), 1.0, 2.1, '#2f4f7a', hinge='R')
    h['windows'] = [LP.window('YourWinL', 1.2, 1.1, root, (-2.3, fy, 1.6), lit=bedroom_lit),
                    LP.window('YourWinR', 1.2, 1.1, root, (2.3, fy, 1.6), lit=lit)]
    # porch: deck, two posts, little roof
    P = LP.mat('PorchWood', '#a8865e', LP.pix_planks('pw', 16, 4), 1.5)
    LP.box('Porch', (3.6, 1.8, 0.25), (0, fy - 0.9, 0.12), P, root)
    for sx in (-1.6, 1.6):
        LP.box(f'PorchPost{sx}', (0.16, 0.16, 2.5), (sx, fy - 1.65, 1.5), LP.mat('Frame_#f4efe2', '#f4efe2'), root)
    LP.box('PorchRoof', (4.0, 2.0, 0.14), (0, fy - 0.95, 2.78), LP.mat('YourRoof', '#6b3f2e', LP.pix_shingles('ysh', 16), 1.4), root, rot=(rad(-8), 0, 0))
    your_extras(h, root, fy)
    LP.cyl('YourPorchLamp', 0.11, 0.09, 0.22, (-0.9, fy - 0.1, 2.45), LP.glow_mat('LampGlow', '#ffd28a', 6.0), seg=6, parent=root)
    LP.point('YourPorchL', (Y['x'] - 0.9, fy - 0.9, 2.3), 30)
    return h

def _sweater_unused(house, show=1.0):
    """The giant red knitted sweater over Mervin's house: shell over walls + roof, two sleeves down the sides, ribbed hem.
    Pivot at the ridge top, so scaling the 'Sweater' root in Z from 0 to 1 pulls it down over the house. Chimney pokes out."""
    M = MERVIN_HOUSE; K = LP.mat('Knit', '#ffffff', LP.pix_knit(), 1.6); R = LP.mat('KnitRib', '#9e1520', LP.pix_stripes('rib', '#b81c26', '#8a121b', 8, 0, 1), 3)
    top = M['h'] + M['roof_h'] + 0.12
    root = LP.empty('Sweater', (M['x'] + M['skew'], M['y'], top))
    g = LP.gable_house('SweaterShell', M['w'] + 0.3, M['d'] + 0.3, M['h'] + 0.05, M['roof_h'] + 0.1, (-M['skew'], 0, -top), 0, K, K, ridge='y',
                       skew=M['skew'], over=0.45)
    g['root'].parent = root
    for nm in ('SweaterShell_base',):
        bpy.data.objects[nm].hide_render = True
    LP.box('SweaterHem', (M['w'] + 0.5, M['d'] + 0.5, 0.6), (-M['skew'], 0, -top + 0.3), R, root)
    for sx in (1, -1):    # sleeves hang from the upper wall corners down the sides
        s = LP.cyl(f'SweaterSleeve{sx}', 0.6, 0.5, 4.2, (sx * (M['w'] / 2 + 0.55) - M['skew'] * (0 if sx > 0 else 0), 0.6, -top + M['h'] - 2.2), K, seg=7,
                   parent=root, rot=(0, rad(sx * 8), 0))
        LP.cyl(f'SweaterCuff{sx}', 0.55, 0.55, 0.45, (0, 0, -2.2), R, seg=7, parent=s)
    root.scale = (1, 1, show)
    return root

# ------------------------------------------------------------------------------------------- cast
def strap(name, a, b, w, t, m, parent):
    """Flat strap (suspender, belt) from point a to b in parent space, its face towards -Y."""
    a, b = Vector(a), Vector(b); d = b - a
    o = LP.box(name, (w, t, d.length), (a + b) / 2, m, parent)
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); return o

def checker(name, c1, c2, n=8, cell=2):
    A = tuple(x for x in LP.lin(c1)); B = tuple(x for x in LP.lin(c2))
    A = tuple(x ** (1 / 2.2) for x in A); B = tuple(x ** (1 / 2.2) for x in B)
    return LP._img(name, n, n, lambda x, y: A if ((x // cell) + (y // cell)) % 2 == 0 else B)

MERVIN_HEAD = [(0.0, 0.30, 0.30, 0, -0.12), (0.2, 0.62, 0.6, 0, -0.1), (0.5, 0.88, 0.82, 0, -0.04), (0.85, 0.98, 0.9, 0, 0.0),
               (1.25, 0.98, 0.92, 0, 0.02), (1.6, 0.86, 0.84, 0, 0.03), (1.9, 0.6, 0.62, 0, 0.04), (2.08, 0.22, 0.24, 0, 0.04)]
MERVIN_TORSO = [(0.0, 0.14, 0.11), (0.08, 0.16, 0.14, 0, -0.015), (0.2, 0.17, 0.155, 0, -0.035), (0.32, 0.155, 0.125, 0, -0.015),
                (0.45, 0.16, 0.11), (0.55, 0.19, 0.1), (0.6, 0.13, 0.08), (0.64, 0.06, 0.05)]

def mervin(name='Mervin'):
    """Mervin v2 (user asked for a different, much better character): tall and lanky with a little belly pot, egg head with
    big googly eyes, huge droopy nose, jug ears, wild orange side-hair, bushy brows, curly moustache and bushy beard;
    red-white checked shirt with puffy sleeves, brown leather lederhosen with green embroidered suspenders, knobbly
    knees, green-striped knee socks, chunky boots, hat of 7 rubber ducks. Returns the LPChar with .ducks (bottom first)."""
    skin = '#f1c19c'
    shirt = LP.mat('MervinShirt', '#ffffff', checker('chk', '#2f63b8', '#f3ece0', 8, 2), 9.0)
    leather = LP.mat('Leather', '#7a4a26', LP.pix_noise('lth', 8, 0.8, 1.0), 6.0)
    green = LP.mat('Suspender', '#2f8a3e', LP.pix_noise('sus', 8, 0.85, 1.0), 8.0)
    socks = LP.mat('MervinSocks', '#ffffff', LP.pix_stripes('sock', '#f0ead8', '#2f8a3e', 8, 1, 2), 5.0)
    boot = LP.mat('Boot', '#3e2717', LP.pix_noise('bt', 8, 0.8, 1.0), 6.0); sole = LP.mat('Sole', '#1c1512')
    SK = LP.mat(f'{name}_skin', skin)
    c = LP.LPChar(name, hip=1.0, torso=0.64, neck=0.24, head_r=0.19, width=0.3, limb_r=0.05, head_shape=MERVIN_HEAD, torso_shape=MERVIN_TORSO,
                  googly=True, eye_v=16, eye_u=27, mouth_v=-38,
                  mats={'skin': skin, 'shirt': shirt, 'sleeve': shirt, 'pants': leather, 'thigh': leather, 'shin': socks, 'shoe': boot})
    r = c.head_r
    # ---- swap the plain limbs for shaped ones
    for side in 'LR':
        for part in ('ua', 'fa', 'th', 'sn', 'ft', 'mit'):
            o = bpy.data.objects.get(f'{name}_{part}{side}')
            if o: bpy.data.objects.remove(o)
        sh, el, hd = c.arm[side]; hp, kn, an = c.leg[side]; sx = 1 if side == 'L' else -1
        ua, fa = -el.location.z, -hd.location.z; th, sn = -kn.location.z, -an.location.z
        LP.limb_loft(f'{name}_ua{side}', ua, [(0, 0.06), (0.12, 0.088), (0.55, 0.086), (0.85, 0.064), (1.0, 0.058)], shirt, sh)
        LP.cyl(f'{name}_cuff{side}', 0.062, 0.062, 0.05, (0, 0, 0.0), LP.mat('Cuff', '#f3ece0'), seg=7, parent=el)
        LP.limb_loft(f'{name}_fa{side}', fa, [(0, 0.044), (0.45, 0.042), (1.0, 0.034)], SK, el)
        LP.ball(f'{name}_mit{side}', 0.06, (0, -0.005, -0.055), SK, hd, (0.85, 0.7, 1.15), seg=7, ring=5)
        LP.ball(f'{name}_thumb{side}', 0.026, (-sx * 0.035, -0.04, -0.03), SK, hd, (1, 1, 1.4), seg=5, ring=4)
        LP.limb_loft(f'{name}_th{side}', th * 0.78, [(0, 0.09), (0.5, 0.085), (0.92, 0.08), (1.0, 0.088)], leather, hp)
        LP.limb_loft(f'{name}_thk{side}', th, [(0.74, 0.05), (1.0, 0.048)], SK, hp)
        LP.ball(f'{name}_knee{side}', 0.062, (0, -0.012, 0), SK, kn, (1, 1, 1.1), seg=7, ring=5)
        LP.limb_loft(f'{name}_sn{side}', sn - 0.08, [(0, 0.05), (0.15, 0.06), (0.4, 0.064), (1.0, 0.048)], socks, kn)
        LP.box(f'{name}_sockcuff{side}', (0.13, 0.13, 0.035), (0, 0, -0.02), LP.mat('SockCuff', '#2f8a3e'), kn)
        # chunky boot: shaft + foot + toe + sole, sole bottom on the ground (ankle pivot is 0.07 up)
        LP.cyl(f'{name}_bshaft{side}', 0.068, 0.072, 0.16, (0, 0, -0.0), boot, seg=7, parent=an)
        LP.box(f'{name}_bfoot{side}', (0.14, 0.24, 0.09), (0, -0.05, -0.025), boot, an)
        LP.ball(f'{name}_btoe{side}', 0.075, (0, -0.16, -0.03), boot, an, (1, 1.1, 0.75), seg=7, ring=4)
        LP.box(f'{name}_bsole{side}', (0.16, 0.34, 0.03), (0, -0.075, -0.07 + 0.015), sole, an)
        LP.box(f'{name}_blace{side}', (0.06, 0.012, 0.08), (0, -0.075, 0.03), LP.mat('Lace', '#e8dcc0'), an, rot=(math.radians(-20), 0, 0))
    # ---- lederhosen: seat, front flap with buttons, suspenders + embroidered chest bar
    pel = bpy.data.objects[f'{name}_pelvis']; pel.scale = (1.05, 1.25, 1.4)
    LP.loft(f'{name}_seat', [(-0.1, 0.16, 0.12), (0.0, 0.17, 0.155, 0, -0.01), (0.12, 0.165, 0.15, 0, -0.025)], leather, c.hips, seg=8)
    flap = LP.box(f'{name}_flap', (0.2, 0.02, 0.14), (0, -0.17, 0.02), leather, c.hips)
    for bx in (-0.08, 0.08):
        LP.cyl(f'{name}_btn{bx}', 0.014, 0.014, 0.01, (bx, -0.183, 0.07), LP.mat('Horn', '#e8dcc0'), seg=6, parent=c.hips, rot=(math.radians(90), 0, 0))
    for sx in (1, -1):
        strap(f'{name}_susp{sx}', (sx * 0.075, -0.175, 0.12), (sx * 0.1, -0.11, 0.56), 0.045, 0.015, green, c.spine)
        strap(f'{name}_suspB{sx}', (sx * 0.1, -0.11, 0.56), (sx * 0.08, 0.1, 0.56), 0.045, 0.015, green, c.spine)
    bar = LP.box(f'{name}_bar', (0.2, 0.016, 0.06), (0, -0.133, 0.4), green, c.spine)
    for k in range(5):     # embroidered edelweiss on the bar
        a = k / 5 * 2 * math.pi
        LP.ball(f'{name}_edel{k}', 0.009, (math.cos(a) * 0.014, -0.01, math.sin(a) * 0.014), LP.mat('Edelweiss', '#ffffff', floor=0.5), bar, seg=4, ring=3)
    LP.ball(f'{name}_edelC', 0.007, (0, -0.012, 0), LP.mat('EdelC', '#f2c21a', floor=0.5), bar, seg=4, ring=3)
    for sx in (1, -1):     # shirt collar points
        LP.poly(f'{name}_collar{sx}', [(0, -0.055, 0.0), (sx * 0.085, -0.045, 0.0), (sx * 0.04, -0.085, -0.07)], [(0, 1, 2)], LP.mat('Cuff', '#f3ece0'),
                c.neck, solid=0.012)
    LP.ball(f'{name}_adam', 0.018, (0, -0.045, 0.12), SK, c.neck, seg=5, ring=4)
    # ---- face: droopy nose, jug ears, wild side hair, brows, curly moustache, bushy beard, blush
    p, n = c.surf(0, 2, -0.01)
    nr = LP.empty(f'{name}_noseR', p, c.head); nr.rotation_euler = (n + Vector((0, 0, -0.06))).normalized().to_track_quat('Z', 'Y').to_euler()
    LP.loft(f'{name}_nose', [(0, 0.06, 0.055), (0.1, 0.05, 0.045), (0.2, 0.052, 0.05), (0.27, 0.068, 0.064), (0.32, 0.05, 0.05), (0.345, 0.0, 0.0)],
            LP.mat('Nose', '#eea383'), nr, seg=7)
    LP.ball(f'{name}_nosetip', 0.06, (0, 0, 0.335), LP.mat('NoseTip', '#e0675e', floor=0.25), nr, (1, 1, 0.9), seg=7, ring=5)
    for sx in (1, -1):
        p, n = c.surf(sx * 92, 4, -0.01)
        LP.ball(f'{name}_ear{sx}', 0.07, p + n * 0.025, SK, c.head, (0.45, 0.8, 1.2), seg=7, ring=5)
        LP.ball(f'{name}_earin{sx}', 0.04, p + n * 0.05, LP.mat('EarIn', '#d98a76'), c.head, (0.3, 0.6, 0.9), seg=6, ring=4)
    HR = LP.mat('Beard', '#5a3a24', LP.pix_noise('brd', 8, 0.75, 1.0), 6.0)
    for sx in (1, -1):
        for k, (u, v, L) in enumerate([(70, 40, 0.16), (100, 34, 0.2), (125, 26, 0.17), (85, 52, 0.12), (110, 50, 0.14)]):
            p, n = c.surf(sx * u, v, -0.02)
            o = LP.cyl(f'{name}_hair{sx}{k}', 0.05, 0.0, L, p + n * L * 0.45, HR, seg=5, parent=c.head)
            o.rotation_euler = (n + Vector((0, 0, 0.35))).normalized().to_track_quat('Z', 'Y').to_euler()
        p, n = c.surf(sx * 27, 34, 0.0)
        b = LP.box(f'{name}_brow{sx}', (0.1, 0.03, 0.035), p + n * 0.01, HR, c.head)
        b.rotation_euler = n.to_track_quat('-Y', 'Z').to_euler(); b.rotation_euler.y += math.radians(sx * 14)
        c.decal(f'blush{sx}', sx * 40, -12, r * 0.3, r * 0.2, m=LP.mat('Blush', '#ef8f8a', floor=0.4), seg=7, out=0.004)
        for k, (u, v, rr) in enumerate([(10, -14, 0.036), (22, -17, 0.033), (33, -13, 0.028), (40, -5, 0.021)]):   # curly moustache
            p, n = c.surf(sx * u, v, 0.012)
            LP.ball(f'{name}_mst{sx}{k}', rr, p, HR, c.head, (1.2, 0.8, 0.8), seg=6, ring=4)
    # forked beard: bushy chin base splitting into two braids with yellow beads
    p, n = c.surf(0, -74, -0.03)
    LP.ball(f'{name}_beard', 0.1, p + Vector((0, -0.04, -0.05)), HR, c.head, (1.15, 0.7, 0.95), ico=True)
    for sx in (1, -1):
        p, n = c.surf(sx * 44, -60, -0.02)
        LP.ball(f'{name}_beardS{sx}', 0.06, p + Vector((0, -0.01, -0.03)), HR, c.head, (1, 0.8, 1.2), ico=True)
        b0 = p + Vector((-sx * 0.02, -0.06, -0.1))
        for k in range(4):          # braid: stacked faceted knots, tapering, bead at the end
            q = b0 + Vector((sx * 0.012 * k, -0.01 * k, -0.045 * (k + 1)))
            LP.ball(f'{name}_braid{sx}{k}', 0.036 - k * 0.004, q, HR, c.head, (1, 0.9, 1.25), seg=6, ring=4)
        LP.ball(f'{name}_bead{sx}', 0.028, b0 + Vector((sx * 0.05, -0.04, -0.215)), LP.mat('Bead', '#ffd21a', floor=0.4, spec=0.5, rough=0.3), c.head,
                seg=6, ring=4)
    # ---- duck tower hat on the crown
    top = LP.empty(f'{name}_hat', (0, 0, 1.98 * r), c.head)
    c.ducks = LP.duck_tower(f'{name}_ducks', top, 7, 0.19)
    geek_eyes(c, SK)
    c.expr('neutral')
    return c

def duck_wobble(c, f, amp=1.0, phase=0.0):
    """Sway the duck tower (set + key). amp in 'tower lean' units; alternating per duck gives the wobble."""
    for i, p in enumerate(c.ducks):
        a = amp * math.sin(phase + i * 0.7) * (6 + i * 1.5)
        p.rotation_euler = (rad(a * 0.3), rad(a), 0); p.keyframe_insert('rotation_euler', frame=f)

def you(name='You'):
    """Short, round: blue striped pyjamas, floppy blue nightcap with a pompom, messy brown hair, dark eye bags."""
    pj = LP.mat('Pyjama', '#ffffff', LP.pix_stripes('pj', '#4a78c8', '#dfe8f6', 8, 0, 2), 5.0)
    c = LP.LPChar(name, hip=0.56, torso=0.5, neck=0.05, head_r=0.235, width=0.42, belly=1.25, limb_r=0.055,
                  mats={'skin': '#e3ad85', 'shirt': pj, 'pants': pj, 'shoe': '#3b5fa8'})
    # eye bags
    for sx in (1, -1):
        c.decal(f'bag{sx}', sx * 22, -2, c.head_r * 0.26, c.head_r * 0.07, m=LP.mat('EyeBag', '#6a4a6a', floor=0.2), seg=6)
    # messy hair tufts around the cap rim
    H = LP.mat('Hair', '#5a3a22')
    rr = random.Random(2)
    for i, u in enumerate((-80, -55, 55, 80, 150, -150, 180)):
        p, d = c.surf(u, 30 + rr.uniform(-6, 6), -0.02)
        o = LP.cyl(f'{name}_tuft{i}', 0.05, 0.0, 0.13, p + d * 0.05, H, seg=4, parent=c.head)
        o.rotation_euler = (d + Vector((0, 0, 0.5))).to_track_quat('Z', 'Y').to_euler()
    # floppy nightcap: band + cone + flopped tip + pompom
    C = LP.mat('Nightcap', '#3f6fd0', LP.pix_noise('cap', 8, 0.85, 1.0), 4.0)
    capb = LP.empty(f'{name}_cap', (0, 0.02, c.head_r * 1.55), c.head, (rad(12), rad(-8), 0))
    LP.cyl(f'{name}_capband', c.head_r * 0.98, c.head_r * 0.98, 0.07, (0, 0, -0.02), LP.mat('CapBand', '#e8eef8'), seg=8, parent=capb)
    LP.cyl(f'{name}_cap1', c.head_r * 0.92, c.head_r * 0.35, 0.26, (0, 0, 0.13), C, seg=7, parent=capb)
    c.cap_tip = LP.empty(f'{name}_captip', (0, 0, 0.26), capb, (rad(-20), rad(70), 0))
    LP.cyl(f'{name}_cap2', c.head_r * 0.35, 0.02, 0.3, (0, 0, 0.15), C, seg=6, parent=c.cap_tip)
    LP.ball(f'{name}_pom', 0.06, (0, 0, 0.31), LP.mat('CapBand', '#e8eef8'), c.cap_tip, seg=6, ring=4)
    c.expr('neutral')
    return c

NB_LOOKS = [('#8a7a6a', 'curlers'), ('#6f7480', 'glasses'), ('#7d6a55', 'beard'), ('#857c8f', 'mask'), ('#6b7a6b', 'glasses'), ('#91806a', 'beard')]
def neighbour(i, h_scale=1.0):
    """Blocky neighbour in muted pyjamas with one detail (curlers, glasses, beard, sleep mask)."""
    col, det = NB_LOOKS[i % len(NB_LOOKS)]
    c = LP.LPChar(f'nb{i}', hip=0.78 * h_scale, torso=0.52 * h_scale, neck=0.07, head_r=0.2, width=0.34, limb_r=0.05,
                  mats={'skin': LP.SKIN[i % 4], 'shirt': col, 'pants': col, 'shoe': '#3a332e'})
    if det == 'curlers':
        for k, u in enumerate((-40, 0, 40)):
            p, d = c.surf(u, 55, 0.0); LP.cyl(f'nb{i}_cur{k}', 0.045, 0.045, 0.12, p, LP.mat('Curler', '#e86fa0'), seg=6, parent=c.head, rot=(0, rad(90), 0))
    elif det == 'glasses':
        for sx in (1, -1):
            p, d = c.surf(sx * 22, 10, 0.03); o = LP.cyl(f'nb{i}_gl{sx}', 0.05, 0.05, 0.015, p, LP.flat_black(), seg=6, parent=c.head)
            o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    elif det == 'beard':
        p, d = c.surf(0, -45, -0.02); LP.ball(f'nb{i}_beard', 0.14, p, LP.mat('GreyBeard', '#8d8a86'), c.head, (1, 0.6, 0.9), ico=True)
    elif det == 'mask':
        c.decal('mask', 0, 12, c.head_r * 0.95, c.head_r * 0.3, m=LP.mat('SleepMask', '#c25a8a'), seg=6, out=0.01)
    return c

def goose(name='goose'):
    return LP.Goose(name, 1.0)

# ------------------------------------------------------------------------------------------- interiors
def room(name, w, d, h, wall, floor, origin=(0, 0, 0), open_side='-y', ceiling=True):
    """Simple room box (open towards -Y unless open_side says otherwise), centred on origin at floor level."""
    ox, oy, oz = origin; parts = {}
    parts['floor'] = LP.box(f'{name}_floor', (w, d, 0.1), (ox, oy, oz - 0.05), floor)
    parts['back'] = LP.box(f'{name}_back', (w, 0.15, h), (ox, oy + d / 2, oz + h / 2), wall)
    parts['left'] = LP.box(f'{name}_left', (0.15, d, h), (ox - w / 2, oy, oz + h / 2), wall)
    parts['right'] = LP.box(f'{name}_right', (0.15, d, h), (ox + w / 2, oy, oz + h / 2), wall)
    if ceiling: parts['ceil'] = LP.box(f'{name}_ceil', (w, d, 0.1), (ox, oy, oz + h + 0.05), LP.mat('Ceiling', '#d9d4c8'))
    return parts

MK = Vector((200.0, 0.0, 0.0))      # Mervin's kitchen origin
YK = Vector((300.0, 0.0, 0.0))      # your kitchen origin

def mervin_kitchen():
    """Cluttered purple kitchen: long counter along the back wall with a sink and 4 brass taps numbered 1-4 (left to right,
    x = MK.x -1.2, -0.4, 0.4, 1.2 at counter height 0.95), duck pictures, goose bed, warm ceiling lamp.
    Returns dict(taps=[pivot empties], drips=[drop objects], counter_z, sink)."""
    o = MK
    room('MK', 7.0, 5.0, 3.0, LP.mat('MKWall', '#6a3f8e', LP.pix_planks('mkp', 16, 4), 1.2), LP.mat('MKFloor', '#c8b27a', LP.pix_bricks('mkf', 16), 1.0), o)
    CB = LP.mat('Cabinet', '#3f7a5a', LP.pix_planks('cab', 16, 2), 1.5); TOP = LP.mat('Counter', '#e8e2d0', LP.pix_noise('ct', 8, 0.85, 1.0), 2)
    LP.box('MK_counter', (6.2, 0.8, 0.9), o + Vector((0, 2.05, 0.45)), CB)
    LP.box('MK_top', (6.4, 0.9, 0.08), o + Vector((0, 2.0, 0.94)), TOP)
    sink = LP.box('MK_sink', (3.2, 0.55, 0.06), o + Vector((0, 1.95, 0.985)), LP.mat('Steel', '#a9b2bc', metal=0.5, rough=0.35))
    LP.box('MK_sinkhole', (3.0, 0.45, 0.02), o + Vector((0, 1.95, 1.0)), LP.mat('SinkDark', '#2a3038'))
    LP.box('MK_upper', (6.2, 0.45, 0.8), o + Vector((0, 2.27, 2.35)), CB)
    Brass = LP.mat('Brass', '#d9a63a', metal=0.6, rough=0.4)
    taps, drips = [], []
    for i, x in enumerate((-1.2, -0.4, 0.4, 1.2), 1):
        base = o + Vector((x, 2.3, 0.98))
        LP.cyl(f'MK_tapb{i}', 0.05, 0.05, 0.3, base + Vector((0, 0, 0.15)), Brass, seg=6)
        LP.box(f'MK_spout{i}', (0.06, 0.28, 0.06), base + Vector((0, -0.14, 0.3)), Brass)
        LP.box(f'MK_spoutT{i}', (0.06, 0.06, 0.08), base + Vector((0, -0.26, 0.25)), Brass)
        hv = LP.empty(f'MK_tap{i}', base + Vector((0, 0.02, 0.38)))
        LP.box(f'MK_handle{i}', (0.22, 0.05, 0.05), (0, 0, 0.02), Brass, hv)
        plate = LP.cyl(f'MK_plate{i}', 0.07, 0.07, 0.02, (0, -0.04, 0.09), LP.mat('TagWhite', '#f4f1e8'), seg=8, parent=hv, rot=(rad(90), 0, 0))
        LP.number(f'MK_n{i}', str(i), 0.08, (0, -0.052, 0.09), parent=hv)
        taps.append(hv)
        dr = LP.ball(f'MK_drip{i}', 0.025, base + Vector((0, -0.26, 0.19)), LP.glow_mat('Water', '#9fd0ff', 1.2), seg=6, ring=4, scale=(1, 1, 1.4))
        drips.append(dr)
    # duck pictures on the wall
    for k, x in enumerate((-2.6, 2.6)):
        fr = LP.box(f'MK_pic{k}', (0.8, 0.06, 0.65), o + Vector((x, 2.4, 1.9)), LP.mat('PicFrame', '#5a3a22'))
        LP.box(f'MK_picbg{k}', (0.66, 0.02, 0.52), (0, -0.035, 0), LP.mat('PicBg', '#8ec5e8'), fr)
        LP.duck(f'MK_picduck{k}', 0.32, fr, (0, -0.05, -0.18), 0).scale = (1, 0.15, 1)
    # goose bed in the corner
    LP.cyl('MK_gooseBed', 0.55, 0.6, 0.22, o + Vector((-2.8, 0.6, 0.11)), LP.mat('GooseBed', '#c8402a', LP.pix_noise('gb', 8, 0.8, 1.0), 2), seg=8)
    LP.cyl('MK_gooseBedIn', 0.45, 0.45, 0.06, o + Vector((-2.8, 0.6, 0.21)), LP.mat('GooseBedIn', '#f0e0c0'), seg=8)
    # warm lamp
    LP.cyl('MK_lamp', 0.35, 0.15, 0.25, o + Vector((0, 0.5, 2.8)), LP.mat('LampShade', '#e8c84a', floor=0.6), seg=6)
    LP.point('MK_light', o + Vector((0, 0.3, 2.5)), 260, (1.0, 0.8, 0.55), 0.5)
    LP.point('MK_fill', o + Vector((0, -3.0, 1.8)), 120, (1.0, 0.85, 0.7), 1.0)
    return dict(taps=taps, drips=drips, counter_z=0.98, sink=sink, origin=o)

def your_kitchen(clock_hour=3):
    """Small beige kitchen: sink cabinet against the back wall with its doors open (one copper pipe inside, a U-bend from
    the floor up to the sink), round wall clock at 3:00 above, window onto Mervin's purple house. Returns dict(pipe, pipe_pts,
    cabinet, clock, origin)."""
    o = YK
    room('YK', 6.0, 5.0, 2.8, LP.mat('YKWall', '#e3d3a8', LP.pix_planks('ykp', 16, 4), 1.0), LP.mat('YKFloor', '#b9c4cc', LP.pix_bricks('ykf', 16), 1.5), o)
    CB = LP.mat('YKCab', '#f1ede2', LP.pix_planks('ykc', 16, 2), 1.5)
    # cabinet: carcass open at the front, doors swung open
    LP.box('YK_cabback', (2.0, 0.05, 0.9), o + Vector((0, 2.42, 0.45)), CB)
    LP.box('YK_cabL', (0.05, 0.8, 0.9), o + Vector((-1.0, 2.05, 0.45)), CB)
    LP.box('YK_cabR', (0.05, 0.8, 0.9), o + Vector((1.0, 2.05, 0.45)), CB)
    LP.box('YK_cabfloor', (2.0, 0.8, 0.05), o + Vector((0, 2.05, 0.05)), CB)
    LP.box('YK_cabin', (1.9, 0.02, 0.85), o + Vector((0, 2.4, 0.45)), LP.mat('YKCabIn', '#a89f8a'))
    LP.box('YK_top', (2.4, 0.9, 0.08), o + Vector((0, 2.0, 0.94)), LP.mat('Counter', '#e8e2d0', LP.pix_noise('ct', 8, 0.85, 1.0), 2))
    LP.box('YK_sink', (1.1, 0.55, 0.06), o + Vector((0, 1.95, 0.985)), LP.mat('Steel', '#a9b2bc', metal=0.5, rough=0.35))
    for sx in (-1, 1):
        hg = LP.empty(f'YK_door{sx}', o + Vector((sx * 0.98, 1.64, 0.08)), None, (0, 0, rad(sx * -105)))
        LP.box(f'YK_doorm{sx}', (0.95, 0.04, 0.78), (-sx * 0.475, 0, 0.39), CB, hg)
        LP.box(f'YK_knob{sx}', (0.04, 0.05, 0.12), (-sx * 0.85, -0.04, 0.6), LP.mat('Brass', '#d9a63a', metal=0.6, rough=0.4), hg)
    # copper pipe: up from the floor, U-bend, up to the sink drain
    Cu = LP.mat('Copper', '#c8763a', metal=0.55, rough=0.35)
    pts = [o + Vector(p) for p in [(-0.55, 2.3, 0.05), (-0.55, 2.3, 0.45), (-0.25, 2.2, 0.45), (0.15, 2.2, 0.45), (0.15, 2.0, 0.6), (0.15, 1.95, 0.96)]]
    segs = []
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]; d = b - a
        s = LP.cyl(f'YK_pipe{i}', 0.04, 0.04, d.length, (a + b) / 2, Cu, seg=6)
        s.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); segs.append(s)
        LP.ball(f'YK_joint{i}', 0.05, b, Cu, seg=6, ring=4)
    LP.box('YK_valve', (0.1, 0.1, 0.1), pts[1], LP.mat('Brass', '#d9a63a', metal=0.6, rough=0.4))
    clk = LP.clock('YK_clock', None, o + Vector((1.9, 2.4, 2.0)), r=0.3, hour=clock_hour, minute=0, rim='#c8402a')
    # window onto Mervin's purple house (lit, outside is night)
    win = LP.window('YK_window', 1.2, 1.0, None, o + Vector((-1.9, 2.42, 1.75)), lit=False)
    LP.box('YK_outside', (2.0, 0.05, 1.6), o + Vector((-1.9, 3.2, 1.75)), LP.mat('MervinWall', '#7b4aa6', LP.pix_planks('mpl', 16, 4), 1.0))
    LP.box('YK_outsideWin', (0.5, 0.06, 0.5), o + Vector((-1.75, 3.16, 1.85)), LP.glow_mat('Glass_#ffd772_2.2', '#ffd772', 2.2, True))
    LP.point('YK_moon', o + Vector((-1.9, 1.6, 2.2)), 25, (0.55, 0.65, 1.0), 0.6)
    return dict(pipe=segs, pipe_pts=pts, clock=clk, origin=o)


# =========================================================================================== sequel additions
def geek_eyes(c, skin_mat):
    """'Geeked' Mervin: bloodshot pink-red eye whites with red veins and heavy droopy upper lids (skin) over each googly eye.
    Lids are parented to the whites, so winks/shut/wide still work."""
    import numpy as np
    n = 16; img = bpy.data.images.new('pix_redeye', n, n); px = np.ones((n, n, 4), np.float32)
    base = LP.lin('#f2b4ae'); vein = LP.lin('#c4262a'); r = random.Random(3)
    px[:, :, :3] = base
    for k in range(7):                                    # a few jagged red veins from the rim inwards
        x, y = r.choice([(0, r.randrange(n)), (n - 1, r.randrange(n)), (r.randrange(n), 0), (r.randrange(n), n - 1)])
        for _ in range(6):
            px[y % n, x % n, :3] = vein; x += r.choice((-1, 0, 1)) + (1 if x < n / 2 else -1); y += r.choice((-1, 0, 1)) + (1 if y < n / 2 else -1)
    img.pixels = px.flatten().tolist(); img.pack()
    LP.STEP_IMG = getattr(LP, 'STEP_IMG', None)
    m = LP.mat('EyeRed', '#ffffff', img, 1.0, floor=0.5)
    for side, w in c.whites.items():
        w.data.materials.clear(); w.data.materials.append(m)
        rw = c.head_r * 0.27
        lid = LP.ball(f'{c.name}_lid{side}', rw * 1.08, (0, rw * 0.42, rw * 0.12), skin_mat, w, (1.04, 0.62, 1.05), seg=8, ring=6)
        LP.STEP.add(lid.name)

def ball_bed(M, n=40, seed=6):
    """40 shiny red rubber balls under Mervin's house: a 6x6 grid under the footprint + 4 at the front corners.
    Each ball sits on the ground (z = BALL_R*0.92, slightly squashed). Returns list of balls (index 0..39)."""
    R = LP.mat('RubberRed', '#d3262b', LP.pix_noise('rub', 8, 0.88, 1.0, 2), 1.0, rough=0.35, spec=0.6, floor=0.25)
    Wt = LP.mat('RubberStripe', '#f4efe2', floor=0.4)
    out = []; r = random.Random(seed); k = 0
    pts = [(-2.6 + i * 1.04, -2.6 + j * 1.04) for j in range(6) for i in range(6)] + [(-3.3, -3.3), (3.3, -3.3), (-3.3, 3.3), (3.3, 3.3)]
    for (x, y) in pts:
        b = LP.ball(f'Ball{k:02d}', BALL_R, (M['x'] + x + M['skew'] * 0.3, M['y'] + y, BALL_R * 0.92), R, scale=(1.0, 1.0, 0.92), seg=10, ring=7)
        b.rotation_euler = (r.uniform(0, 6.28), r.uniform(0, 6.28), r.uniform(0, 6.28))
        LP.cyl(f'Ball{k:02d}_band', BALL_R * 1.005, BALL_R * 1.005, 0.12, (0, 0, 0), Wt, seg=10, parent=b)   # white stripe band (shows rolling)
        out.append(b); k += 1
    return out

def door_steps(M, fy):
    """Three stacked wooden crates as stairs up to Mervin's raised front door."""
    Wd = LP.mat('Crate', '#a8784a', LP.pix_planks('crt', 8, 4), 1.0); out = []
    for i, (w, h, dy) in enumerate(((1.4, 0.38, -1.3), (1.4, 0.76, -0.85), (1.4, 1.14, -0.4))):
        out.append(LP.box(f'Step{i}', (w, 0.5, h), (M['x'], M['y'] + fy + dy, h / 2), Wd))
    return out

def your_extras(h, root, fy):
    """Your chimney (falls in shot 8), porch rail with a glass of water (shot 7) and a little radio (shot 8, shows 6.8)."""
    Y = YOUR_HOUSE
    B = LP.mat('Brick', '#9a4a3a', LP.pix_bricks('brk', 16), 2.0)
    zr = Y['h'] + Y['roof_h'] * 0.45
    h['chimney'] = LP.box('YourChimney', (0.8, 0.8, 2.2), (2.2, 0.9, zr + 0.6), B, root, origin=(0, 0, -1))   # pivot at its base
    LP.box('YourChimneyCap', (0.95, 0.95, 0.14), (0, 0, 2.27), LP.mat('ChimCap', '#5a5458'), h['chimney'])
    P = LP.mat('Frame_#f4efe2', '#f4efe2')
    LP.box('PorchRail', (3.4, 0.12, 0.08), (0, fy - 1.68, 1.05), P, root)
    for k, x in enumerate((-1.0, -0.4, 0.4, 1.0)):
        LP.box(f'Baluster{k}', (0.06, 0.06, 0.8), (x, fy - 1.68, 0.65), P, root)
    G = LP.mat('GlassCup', '#cfe6f2', rough=0.1, spec=0.9, floor=0.5)
    h['glass'] = LP.cyl('WaterGlass', 0.055, 0.045, 0.16, (0.7, fy - 1.68, 1.17), G, seg=8, parent=root)
    h['water'] = LP.cyl('WaterTop', 0.05, 0.05, 0.005, (0, 0, 0.05), LP.mat('Water', '#3f8fd0', rough=0.05, spec=1.0, floor=0.35), seg=8, parent=h['glass'])
    rd = LP.box('Radio', (0.42, 0.18, 0.26), (-1.0, fy - 0.5, 0.38), LP.mat('RadioBody', '#c4512f', LP.pix_noise('rdo', 8, 0.85, 1.0), 2.0), root)
    LP.box('RadioDisp', (0.24, 0.01, 0.1), (0.04, -0.095, 0.03), LP.glow_mat('RadioGlow', '#9df07a', 1.6), rd)
    LP.cyl('RadioAnt', 0.008, 0.008, 0.45, (-0.15, 0, 0.3), LP.mat('NeedleSteel', '#c9ced6', metal=0.6, rough=0.3), seg=4, parent=rd, rot=(0, rad(-25), 0))
    h['radio_num'] = LP.number('RadioNum', '6.8', 0.085, (0.04, -0.105, 0.03), LP.flat_black('NumInk'), rd); h['radio'] = rd

def car(name, loc, rot_z=0.0, rgb='#3b6fc4'):
    """Your small blue hatchback. Body + separate cabin '<name>_cabin' (scale its Z to crumple), 4 wheels '<name>_w0..3'."""
    root = LP.empty(name, loc, rot=(0, 0, rad(rot_z)))
    Bd = LP.mat('CarBody', rgb, LP.pix_noise('car', 8, 0.88, 1.0), 2.0, rough=0.4, spec=0.6)
    LP.box(f'{name}_body', (3.4, 1.6, 0.75), (0, 0, 0.62), Bd, root)
    cab = LP.empty(f'{name}_cabin', (0.2, 0, 1.0), root)
    LP.box(f'{name}_cab', (1.9, 1.45, 0.62), (0, 0, 0.31), Bd, cab)
    Gl = LP.mat('CarGlass', '#24324a', rough=0.15, spec=0.8, floor=0.15)
    LP.box(f'{name}_wsF', (0.05, 1.3, 0.48), (0.96, 0, 0.32), Gl, cab); LP.box(f'{name}_wsB', (0.05, 1.3, 0.48), (-0.96, 0, 0.32), Gl, cab)
    for sy in (1, -1): LP.box(f'{name}_side{sy}', (1.6, 0.04, 0.42), (0, sy * 0.73, 0.32), Gl, cab)
    T_ = LP.mat('Tyre', '#1d1d22'); Hb = LP.mat('Hubcap', '#c9ced6', metal=0.5, rough=0.35)
    for i, (x, y) in enumerate(((1.15, 0.8), (1.15, -0.8), (-1.15, 0.8), (-1.15, -0.8))):
        w = LP.cyl(f'{name}_w{i}', 0.36, 0.36, 0.26, (x, y, 0.36), T_, seg=8, parent=root, rot=(rad(90), 0, 0))
        LP.cyl(f'{name}_hub{i}', 0.18, 0.18, 0.27, (0, 0, 0), Hb, seg=6, parent=w)
    for sy in (1, -1):
        LP.ball(f'{name}_lamp{sy}', 0.1, (1.7, sy * 0.55, 0.75), LP.glow_mat('HeadLamp', '#fff2c0', 1.2), root, seg=6, ring=4)
    return root

def autumn_tree_proto(name='TreeProto', h=6.0):
    """Low-poly autumn tree: trunk + 3 lumpy ico crowns in orange / gold / rust, one mesh."""
    B = LP.mat('Bark', '#4a3226'); parts = [LP.cyl(f'{name}_t', 0.2 * h / 6, 0.14 * h / 6, h * 0.5, (0, 0, h * 0.25), B, seg=5)]
    cols = [('LeafOrange', '#d9772b'), ('LeafGold', '#e0a93a'), ('LeafRust', '#b0482a')]
    for i, (dx, dy, z, r) in enumerate(((0, 0, 0.66, 0.36), (0.22, 0.1, 0.55, 0.26), (-0.2, -0.12, 0.58, 0.27))):
        nm, c = cols[i]
        parts.append(LP.ball(f'{name}_c{i}', r * h, (dx * h, dy * h, z * h), LP.mat(nm, c, LP.pix_noise(nm, 8, 0.75, 1.0, i), 0.6), ico=True))
    p = LP.join(name, parts); p.rotation_euler = (0, 0, 0); return p

def pine_proto_bare(name='PineProto', h=6.0, seg=6):
    """Pine without snow: trunk + 3 stacked cones, one mesh."""
    G = LP.mat('PineGreen', '#2a5a40', LP.pix_noise('pnp', 8, 0.75, 1.0), 0.6); B = LP.mat('Bark', '#4a3226')
    parts = [LP.cyl(f'{name}_t', 0.18 * h / 6, 0.14 * h / 6, h * 0.25, (0, 0, h * 0.125), B, seg=5)]
    for i, (r, z0, hh) in enumerate([(0.42, 0.18, 0.4), (0.33, 0.42, 0.34), (0.22, 0.64, 0.33)]):
        parts.append(LP.cyl(f'{name}_c{i}', r * h, 0.0, hh * h, (0, 0, (z0 + hh / 2) * h), G, seg=seg))
    p = LP.join(name, parts); p.rotation_euler = (0, 0, 0); return p

def leaf_piles(seed=11):
    """Orange leaf piles and scattered leaves on the lawns (not on the road)."""
    r = random.Random(seed); cols = ['#d9772b', '#e0a93a', '#b0482a']
    for i, (x, y) in enumerate(((-9.5, -4.2), (-3.0, -2.5), (1.5, -4.5), (10.5, -3.0), (-12.5, -1.0), (12.0, 2.5))):
        LP.ball(f'LeafPile{i}', 0.55 + r.random() * 0.3, (x, y, 0.0), LP.mat(f'Pile{i % 3}', cols[i % 3], LP.pix_noise('lp', 8, 0.7, 1.0, i), 0.8),
                scale=(1.3, 1.0, 0.45), ico=True)
    for i in range(70):
        x = r.uniform(-16, 16); y = r.uniform(-4.9, 6)
        if abs(x - MERVIN_HOUSE['x']) < 3.6 and -3.6 < y < 3.6: continue
        l = LP.box(f'Leaf{i}', (0.16, 0.12, 0.01), (x, y, 0.03), LP.mat(f'Leaf{i % 3}', cols[i % 3], floor=0.25)); l.rotation_euler.z = r.uniform(0, 6.28)

def garbage_truck(name='Truck', loc=(0, -9, 0)):
    """Boxy green low-poly garbage truck facing +X, number 7 on both cab doors. Wheels '<name>_w0..5' (rotate about local Y)."""
    root = LP.empty(name, loc)
    G = LP.mat('TruckGreen', '#3f8a4a', LP.pix_noise('trk', 8, 0.85, 1.0), 2.0, rough=0.5); Dk = LP.mat('TruckDark', '#2b3a2e')
    LP.box(f'{name}_cab', (1.9, 2.3, 2.1), (3.1, 0, 1.55), G, root)
    LP.box(f'{name}_ws', (0.05, 2.0, 0.8), (4.06, 0, 2.05), LP.mat('CarGlass', '#24324a', rough=0.15, spec=0.8, floor=0.15), root)
    LP.box(f'{name}_box', (5.0, 2.5, 2.8), (-0.6, 0, 1.95), G, root)
    LP.box(f'{name}_lip', (0.4, 2.6, 0.5), (-3.2, 0, 3.1), Dk, root)
    LP.box(f'{name}_chassis', (7.6, 2.1, 0.35), (0.2, 0, 0.55), Dk, root)
    Y = LP.mat('TruckStripe', '#f2c230', floor=0.4)
    for sy in (1, -1):
        LP.box(f'{name}_stripe{sy}', (5.0, 0.02, 0.25), (-0.6, sy * 1.26, 1.4), Y, root)
        LP.number(f'{name}_num{sy}', '7', 0.7, (3.1, sy * 1.17, 1.6), LP.mat('NumWhite', '#f4efe2', floor=0.6), root, rot=(rad(90), 0, rad(0 if sy < 0 else 180)))
    T_ = LP.mat('Tyre', '#1d1d22'); Hb = LP.mat('Hubcap', '#c9ced6', metal=0.5, rough=0.35)
    for i, (x, y) in enumerate(((3.1, 1.15), (3.1, -1.15), (-0.4, 1.15), (-0.4, -1.15), (-1.9, 1.15), (-1.9, -1.15))):
        w = LP.cyl(f'{name}_w{i}', 0.55, 0.55, 0.4, (x, y, 0.55), T_, seg=8, parent=root, rot=(rad(90), 0, 0))
        LP.cyl(f'{name}_hub{i}', 0.26, 0.26, 0.41, (0, 0, 0), Hb, seg=6, parent=w)
    LP.ball(f'{name}_beacon', 0.14, (3.1, 0, 2.7), LP.glow_mat('Beacon', '#ffb020', 2.0), root, seg=6, ring=4)
    return root

class Elephant:
    """Chunky low-poly circus elephant facing +X. Pivots: .root (place/turn), .body (bob/tilt), .head (nod), .trunk[0..2]
    (curl: rotate about local Y), .ear['L'/'R'] (flap: rotate about local Z), .leg['FL','FR','BL','BR'] (swing: rotate
    about local Y at the hip), .tail. Red blanket with gold trim and its number on both sides.
    Size s=1 -> about 2.6 m at the shoulder.  walk(f, speed_phase) keys a trot pose; key(f) keys everything."""
    def __init__(self, name, number=1, s=1.0, loc=(0, 0, 0), rot_z=0.0):
        self.name = name; g = LP.mat('ElephantGrey', '#8f8f96', LP.pix_noise('ele', 8, 0.82, 1.0, 4), 1.5)
        dk = LP.mat('ElephantDark', '#6e6e76'); pink = LP.mat('EarPink', '#c99a9a')
        self.root = LP.empty(name, loc, rot=(0, 0, rad(rot_z))); self.s = s
        self.body = LP.empty(f'{name}_bodyP', (0, 0, 2.0 * s), self.root)
        LP.ball(f'{name}_body', 1.25 * s, (0, 0, 0), g, self.body, (1.45, 1.0, 0.95), seg=10, ring=7)
        # blanket + gold trim + number
        R = LP.mat('CircusRed', '#c0262d', LP.pix_noise('crd', 8, 0.85, 1.0), 2.0); Au = LP.mat('Gold', '#e8b830', metal=0.4, rough=0.35, floor=0.35)
        LP.ball(f'{name}_blanket', 1.27 * s, (0, 0, 0.12 * s), R, self.body, (1.0, 1.01, 0.84), seg=10, ring=7).scale = (0.95, 1.01, 0.84)
        for sy in (1, -1):
            LP.box(f'{name}_trim{sy}', (1.9 * s, 0.03, 0.12 * s), (0, sy * 1.25 * s, -0.55 * s), Au, self.body)
            LP.number(f'{name}_num{sy}', str(number), 0.65 * s, (0, sy * 1.27 * s, 0.05 * s), Au, self.body, rot=(rad(90), 0, rad(0 if sy < 0 else 180)))
        # head, ears, eyes, tusks, trunk
        self.head = LP.empty(f'{name}_headP', (1.55 * s, 0, 0.45 * s), self.body)
        LP.ball(f'{name}_head', 0.78 * s, (0.25 * s, 0, 0), g, self.head, (1.0, 0.95, 1.05), seg=9, ring=6)
        LP.cyl(f'{name}_hat', 0.22 * s, 0.05 * s, 0.5 * s, (0.15 * s, 0, 0.85 * s), R, seg=6, parent=self.head)
        LP.ball(f'{name}_pom', 0.09 * s, (0.15 * s, 0, 1.12 * s), Au, self.head, seg=6, ring=4)
        self.ear = {}
        for side, sy in (('L', 1), ('R', -1)):
            e = LP.empty(f'{name}_ear{side}', (0.05 * s, sy * 0.55 * s, 0.1 * s), self.head, (0, 0, rad(sy * 20)))
            LP.cyl(f'{name}_earM{side}', 0.75 * s, 0.75 * s, 0.07 * s, (-0.35 * s, sy * 0.25 * s, -0.15 * s), g, seg=7, parent=e, rot=(rad(90), 0, 0)).scale = (0.9, 1.15, 1)
            LP.cyl(f'{name}_earI{side}', 0.55 * s, 0.55 * s, 0.075 * s, (-0.33 * s, sy * 0.27 * s, -0.15 * s), pink, seg=7, parent=e, rot=(rad(90), 0, 0)).scale = (0.9, 1.15, 1)
            self.ear[side] = e
            LP.ball(f'{name}_eyeW{side}', 0.11 * s, (0.78 * s, sy * 0.33 * s, 0.22 * s), LP.mat('EyeWhite', '#f7f5ee', floor=0.55), self.head, seg=6, ring=4)
            LP.ball(f'{name}_eye{side}', 0.06 * s, (0.86 * s, sy * 0.34 * s, 0.22 * s), LP.flat_black(), self.head, seg=5, ring=3)
            tk = LP.cyl(f'{name}_tusk{side}', 0.07 * s, 0.01, 0.55 * s, (0.85 * s, sy * 0.28 * s, -0.42 * s), LP.mat('Tusk', '#f3ead2', floor=0.5), seg=5, parent=self.head)
            tk.rotation_euler = (0, rad(120), rad(sy * 10))
        self.trunk = []; par = LP.empty(f'{name}_tr0', (0.85 * s, 0, -0.2 * s), self.head, (0, rad(15), 0))
        for i, (ln, r0, r1) in enumerate(((0.6, 0.27, 0.21), (0.55, 0.21, 0.15), (0.5, 0.15, 0.1))):
            if i: par = LP.empty(f'{name}_tr{i}', (0, 0, -ln_prev * s), par)
            LP.cyl(f'{name}_trunk{i}', r0 * s, r1 * s, ln * s, (0, 0, -ln * s / 2), g, seg=7, parent=par)
            self.trunk.append(par); ln_prev = ln
        # legs
        self.leg = {}
        for nm, x, y in (('FL', 0.95, 0.55), ('FR', 0.95, -0.55), ('BL', -0.95, 0.55), ('BR', -0.95, -0.55)):
            hp = LP.empty(f'{name}_hip{nm}', (x * s, y * s, -0.45 * s), self.body)
            LP.cyl(f'{name}_leg{nm}', 0.36 * s, 0.33 * s, 1.5 * s, (0, 0, -0.75 * s), g, seg=8, parent=hp)
            LP.cyl(f'{name}_foot{nm}', 0.38 * s, 0.38 * s, 0.12 * s, (0, 0, -1.45 * s), dk, seg=8, parent=hp)
            for k in (-1, 0, 1):
                LP.ball(f'{name}_nail{nm}{k}', 0.07 * s, (0.33 * s, k * 0.17 * s, -1.47 * s), LP.mat('Nail', '#efe6d0'), hp, seg=5, ring=3)
            self.leg[nm] = hp
        self.tail = LP.empty(f'{name}_tailP', (-1.75 * s, 0, 0.2 * s), self.body, (0, rad(-150), 0))
        LP.cyl(f'{name}_tail', 0.06 * s, 0.03 * s, 0.8 * s, (0, 0, 0.4 * s), dk, seg=5, parent=self.tail)
        LP.ball(f'{name}_tuft', 0.1 * s, (0, 0, 0.82 * s), LP.mat('Hair', '#5a3a22'), self.tail, seg=5, ring=3)

    def pose(self, legs=(0, 0, 0, 0), bob=0.0, tilt=0.0, head=0.0, trunk=(15, 15, 15), ears=(20, 20), tail=-150):
        for nm, a in zip(('FL', 'FR', 'BL', 'BR'), legs): self.leg[nm].rotation_euler = (0, rad(a), 0)
        self.body.location.z = (2.0 + bob) * self.s; self.body.rotation_euler = (0, rad(tilt), 0)
        self.head.rotation_euler = (0, rad(head), 0)
        for p, a in zip(self.trunk, trunk): p.rotation_euler = (0, rad(a), 0)
        self.ear['L'].rotation_euler = (0, 0, rad(ears[0])); self.ear['R'].rotation_euler = (0, 0, rad(-ears[1]))
        self.tail.rotation_euler = (0, rad(tail), 0)

    def trot(self, f, t):
        """Trot pose at phase t (cycles per 1.0): diagonal legs together, body bobs twice a cycle, ears flap, trunk swings."""
        a = 28 * math.sin(2 * math.pi * t)
        self.pose(legs=(a, -a, -a, a), bob=-0.08 * abs(math.cos(2 * math.pi * t)), tilt=3 * math.sin(4 * math.pi * t),
                  head=-6 + 6 * math.sin(2 * math.pi * t + 1), trunk=(20 + 18 * math.sin(2 * math.pi * t), 25, 30),
                  ears=(25 + 30 * math.sin(4 * math.pi * t), 25 + 30 * math.sin(4 * math.pi * t + 0.5)), tail=-140 + 25 * math.sin(2 * math.pi * t))
        self.key(f)

    def trumpet(self, f):
        """Trunk thrown up and back, head up, ears wide (key)."""
        self.pose(head=-18, trunk=(-70, -50, -40), ears=(70, 70)); self.key(f)

    def key(self, f):
        objs = [self.root, self.body, self.head, self.tail] + self.trunk + list(self.ear.values()) + list(self.leg.values())
        for o in objs:
            o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)

def raccoon(name, loc=(0, 0, 0), rot_z=0.0, s=1.0):
    """Small low-poly raccoon facing +X: grey body, black eye mask, ears, ringed tail. Returns dict root/head/tail pivots."""
    gr = LP.mat('RaccGrey', '#7f7a78', LP.pix_noise('rac', 8, 0.8, 1.0), 2.0); bk = LP.mat('RaccBlack', '#26232a'); wh = LP.mat('RaccWhite', '#e6e1da')
    root = LP.empty(name, loc, rot=(0, 0, rad(rot_z)))
    LP.ball(f'{name}_body', 0.22 * s, (0, 0, 0.2 * s), gr, root, (1.35, 1.0, 0.9), seg=8, ring=5)
    head = LP.empty(f'{name}_headP', (0.28 * s, 0, 0.32 * s), root)
    LP.ball(f'{name}_head', 0.14 * s, (0, 0, 0), gr, head, (1.1, 1.0, 0.9), seg=8, ring=5)
    LP.cyl(f'{name}_snout', 0.07 * s, 0.03 * s, 0.12 * s, (0.15 * s, 0, -0.03 * s), wh, seg=6, parent=head, rot=(0, rad(90), 0))
    LP.ball(f'{name}_nose', 0.025 * s, (0.21 * s, 0, -0.03 * s), bk, head, seg=5, ring=3)
    LP.box(f'{name}_mask', (0.06 * s, 0.25 * s, 0.07 * s), (0.11 * s, 0, 0.03 * s), bk, head)
    for sy in (1, -1):
        LP.ball(f'{name}_eye{sy}', 0.025 * s, (0.14 * s, sy * 0.06 * s, 0.035 * s), LP.mat('EyeShine', '#f4f0e0', floor=0.8), head, seg=5, ring=3)
        LP.cyl(f'{name}_ear{sy}', 0.05 * s, 0.0, 0.08 * s, (0.0, sy * 0.08 * s, 0.13 * s), gr, seg=4, parent=head)
        for k in (1, -1):
            LP.cyl(f'{name}_leg{sy}{k}', 0.04 * s, 0.035 * s, 0.14 * s, (k * 0.17 * s, sy * 0.1 * s, 0.07 * s), bk, seg=5, parent=root)
    tail = LP.empty(f'{name}_tailP', (-0.28 * s, 0, 0.22 * s), root, (0, rad(-120), 0))
    for k in range(5):
        LP.cyl(f'{name}_tail{k}', 0.07 * s, 0.065 * s, 0.07 * s, (0, 0, (k + 0.5) * 0.07 * s), bk if k % 2 else gr, seg=6, parent=tail)
    return dict(root=root, head=head, tail=tail)

def circus_wagon(name='Wagon', loc=(0, 0, 0), rot_z=0.0):
    """Red circus wagon with gold trim and bars; the back doors '<name>_doorL/R' hinge open (rotate about local Z)."""
    root = LP.empty(name, loc, rot=(0, 0, rad(rot_z)))
    R = LP.mat('CircusRed', '#c0262d', LP.pix_noise('crd', 8, 0.85, 1.0), 2.0); Au = LP.mat('Gold', '#e8b830', metal=0.4, rough=0.35, floor=0.35)
    LP.box(f'{name}_floor', (6.0, 3.0, 0.3), (0, 0, 1.0), R, root)
    LP.box(f'{name}_roof', (6.4, 3.4, 0.35), (0, 0, 4.6), R, root)
    LP.box(f'{name}_back', (0.2, 3.0, 3.4), (-3.0, 0, 2.85), R, root)
    for sy in (1, -1):
        for k in range(9):
            LP.cyl(f'{name}_bar{sy}{k}', 0.05, 0.05, 3.3, (-2.6 + k * 0.62, sy * 1.45, 2.8), Au, seg=5, parent=root)
        LP.box(f'{name}_trim{sy}', (6.2, 0.08, 0.2), (0, sy * 1.5, 1.2), Au, root)
    T_ = LP.mat('WagonWheel', '#e8b830', floor=0.3)
    for i, (x, y) in enumerate(((2.2, 1.6), (2.2, -1.6), (-2.2, 1.6), (-2.2, -1.6))):
        LP.cyl(f'{name}_w{i}', 0.8, 0.8, 0.18, (x, y, 0.8), T_, seg=10, parent=root, rot=(rad(90), 0, 0))
    for side, sy in (('L', 1), ('R', -1)):
        hg = LP.empty(f'{name}_door{side}', (3.0, sy * 1.5, 1.15), root)
        LP.box(f'{name}_doorM{side}', (0.12, 1.5, 3.35), (0, -sy * 0.75, 1.67), R, hg)
    return root

def living_room(origin=(400.0, 0.0, 0.0)):
    """Mervin's purple living room as its own set (shots 10, 12): back wall with a big window onto a painted street
    backdrop (empty 'LR_outside' holds the backdrop so a shot can shake it), couch, armchair, rug, duck picture, a lamp
    swinging on its cord ('LR_lampCord' pivot at the ceiling). The camera looks at +Y. Returns handles."""
    import prev_k4 as K4
    ox, oy, oz = origin; w, d, h = 7.0, 6.0, 3.6
    Wall = LP.mat('LRWallP', '#7b4aa6', LP.pix_stripes('lrwp', '#7f4eaa', '#6a3c92', 8, 0, 2), 2.0)
    Flr = LP.mat('LRFloor', '#8a5a34', LP.pix_planks('lrf', 16, 4), 1.2)
    out = {'origin': Vector(origin)}
    rm = LP.empty('LR', origin); out['room'] = rm
    W_ = room('LRr', w, d, h, Wall, Flr, origin)
    # big window in the back wall (+Y): rebuild back wall around a hole
    bpy.data.objects.remove(W_['back']); yb = oy + d / 2
    x0, x1, z0, z1 = ox + 0.6, ox + 3.0, oz + 1.0, oz + 2.7
    for nm, a, b, za, zb in (('L', ox - w / 2, x0, oz, oz + h), ('R', x1, ox + w / 2, oz, oz + h), ('B', x0, x1, oz, z0), ('T', x0, x1, z1, oz + h)):
        LP.box(f'LR_back{nm}', (b - a, 0.15, zb - za), ((a + b) / 2, yb, (za + zb) / 2), Wall)
    Fr = LP.mat('Frame_#f2e14a', '#f2e14a')
    for nm, sz, loc in (('s', (x1 - x0 + 0.2, 0.3, 0.1), ((x0 + x1) / 2, yb - 0.05, z0)), ('t', (x1 - x0 + 0.2, 0.3, 0.1), ((x0 + x1) / 2, yb - 0.05, z1)),
                        ('l', (0.1, 0.3, z1 - z0), (x0, yb - 0.05, (z0 + z1) / 2)), ('r', (0.1, 0.3, z1 - z0), (x1, yb - 0.05, (z0 + z1) / 2)),
                        ('m', (0.06, 0.2, z1 - z0), ((x0 + x1) / 2, yb - 0.05, (z0 + z1) / 2))):
        LP.box(f'LR_wf{nm}', sz, loc, Fr)
    out['window'] = Vector(((x0 + x1) / 2, yb, (z0 + z1) / 2))
    # backdrop outside the window: night street strip (ground, a couple of houses, lamp) on its own empty -> shake it
    bd = LP.empty('LR_outside', (ox, yb + 0.5, oz)); out['outside'] = bd
    LP.box('LR_bdGround', (40, 30, 0.1), (0, 15, -0.9), LP.mat('Grass', '#7a7f3e', LP.pix_noise('grs', 16, 0.72, 1.0, 3), 2.0), bd)
    LP.box('LR_bdRoad', (40, 4, 0.12), (1.8, 9.0, -0.86), LP.mat('Road', '#3b3f4a', LP.pix_noise('rd', 16, 0.7, 1.0), 0.6), bd)
    cols = ['#6f8fa8', '#a8836f', '#7f9a72']
    for i, x in enumerate((-6, 2, 10)):
        hs = LP.gable_house(f'LR_bdH{i}', 6, 5, 4, 2, (x, 17, -0.9), 180, LP.mat(f'nbw{i}', cols[i], LP.pix_planks('pl', 16, 4), 1.0),
                            LP.mat('RoofDark', '#3a3542', LP.pix_shingles(), 1.5), ridge='x', snow=False, ice=False)
        hs['root'].parent = bd; hs['root'].location = (x, 17, -0.9)
        LP.window(f'LR_bdW{i}', 1.0, 1.0, hs['root'], (0, 2.55, 1.6), (0, 0, rad(180)), lit=True)
    lp = LP.lamp_post('LR_bdLamp', (5.0, 7.2, -0.9), light=True); 
    for o in bpy.data.objects:
        if o.name.startswith('LR_bdLamp') and o.parent is None: o.parent = bd
    # furniture
    out['couch'] = K4.couch('LR_Couch', (ox - 1.2, oy + 1.9, oz), 0, 2.6, '#b8563a')
    out['chair'] = K4.armchair('LR_Chair', (ox + 2.4, oy + 0.4, oz), 35, '#3f7a5a')
    K4.rug('LR_rug', (ox - 0.4, oy + 0.2, oz), (3.2, 2.2), 0)
    fr = LP.box('LR_pic', (0.9, 0.06, 0.7), (ox - 2.4, yb - 0.1, oz + 2.0), LP.mat('PicFrame', '#5a3a22'))
    LP.box('LR_picbg', (0.76, 0.02, 0.56), (0, -0.035, 0), LP.mat('PicBg', '#8ec5e8'), fr)
    LP.duck('LR_picduck', 0.34, fr, (0, -0.05, -0.2), 0).scale = (1, 0.15, 1)
    cord = LP.empty('LR_lampCord', (ox - 0.4, oy + 0.3, oz + h), None); out['lamp'] = cord
    LP.cyl('LR_cordM', 0.01, 0.01, 1.0, (0, 0, -0.5), LP.flat_black(), seg=4, parent=cord)
    LP.cyl('LR_shade', 0.12, 0.35, 0.3, (0, 0, -1.15), LP.mat('LRShade', '#f2c86a', floor=0.9), seg=6, parent=cord)
    LP.point('LR_bulb', (ox - 0.4, oy + 0.3, oz + h - 1.35), 70, (1.0, 0.78, 0.5), 0.2)
    LP.point('LR_fill', (ox, oy - 2.0, oz + 2.4), 120, (1.0, 0.82, 0.6), 1.0)
    return out
