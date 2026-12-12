"""Shared world for 'Mervin, the yodeling neighbor' (low-poly). Every shot imports this:  import world as W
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
DAY = dict(stops=[(0.0, '#b4b9c8'), (0.15, '#9ea6bb'), (0.6, '#7d88a3')], amb=(0.42, 0.46, 0.56))   # grey snowy afternoon (shots 6-7)

def setup(spp=16, pct=100, time='night', fog_start=30, fog_full=140):
    """Scene + sky + light for 'night' or 'day'. Returns the scene."""
    P = NIGHT if time == 'night' else DAY
    LP.FOG[:] = [LP.lin(P['stops'][0][1]), fog_start, fog_full, 0.9]
    LP.FLOOR[0] = 0.16 if time == 'night' else 0.1
    s = LP.reset(spp, pct)
    LP.sky(P['stops'], ambient=P['amb'], amb_strength=1.0, stars=time == 'night')
    if time != 'night': LP.clouds(9, rgb='#c9ccd6', rim='#eef0f4')   # night: stars + moon only (dark cloud blobs read as rocks)
    if time == 'night': LP.moonlight(elev=38, azim=160, energy=1.1)
    else: T.sun(elev=28, azim=200, energy=1.6, color=(0.9, 0.92, 1.0), angle=8)
    s.view_settings.exposure = 0.0
    return s

# ------------------------------------------------------------------------------------------- street
def street(lit_windows=True, sweater=False, bedroom_lit=True):
    """The whole street. Returns dict of handles (houses, doors, thermometer setter, clock, chimney, pines)."""
    LP.ground('Ground', (260, 200), 3.0, 0.3, flat=[((0, -4), 22), ((0, -9), 60)])
    road = LP.box('Road', (260, 4.2, 0.05), (0, -9.0, 0.0), LP.mat('Road', '#3b3f4a', LP.pix_noise('rd', 16, 0.7, 1.0), 0.6))
    LP.box('RoadSnowL', (260, 0.6, 0.12), (0, -11.3, 0.02), LP.mat('Snow', '#e9eef8', LP.pix_snow(), 0.5))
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
                            LP.mat('RoofDark', '#3a3542', LP.pix_shingles(), 1.5), ridge='x')
        for j, wx in enumerate((-w / 4, w / 4)):
            for k, wz in enumerate([1.6] + ([h - 1.2] if h > 4.6 else [])):
                nbw.append(LP.window(f'nb{i}w{j}{k}', 0.9, 1.0, hs['root'], (wx, -3.05, wz), lit=True))
    out['nb_windows'] = nbw
    for i, x in enumerate(range(-66, 67, 14)):
        w, h = 6 + r.random() * 3, 3.5 + r.random() * 3
        hs = LP.gable_house(f'bk{i}', w, 6.0, h, 2.2 + r.random(), (x + r.uniform(-2, 2), 34 + r.uniform(-3, 3), 0), 180,
                            LP.mat(f'nbw{i % 6}', cols[i % 6], LP.pix_planks('pl', 16, 4), 1.0), LP.mat('RoofDark', '#3a3542', LP.pix_shingles(), 1.5),
                            ridge='x', ice=False)
        for j, wx in enumerate((-w / 4, w / 4)):
            if r.random() < 0.7: LP.window(f'bk{i}w{j}', 0.9, 1.0, hs['root'], (wx, -3.05, 1.6), lit=True)
    # pines behind and between houses
    proto = LP.pine_proto('PineProto', 7.0); proto.location = (0, 300, -50)
    spots = []
    rr = random.Random(9)
    for i in range(70):
        x = rr.uniform(-110, 110); y = rr.uniform(7, 80)
        spots.append((x, y))
    spots += [(-1.0, 6.5), (13.5, 4.0), (-14.5, 5.0), (25.0, 9.0), (-27, 8)]
    out['pines'] = LP.pines(proto, spots)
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
    if sweater: out['sweater'] = sweater_on(out['mervin'])
    return out

def mervin_house(lit=True):
    M = MERVIN_HOUSE
    wall = LP.mat('MervinWall', '#7b4aa6', LP.pix_planks('mpl', 16, 4), 1.0)
    roof = LP.mat('MervinRoof', '#2f5560', LP.pix_shingles('msh', 16), 1.4)
    h = LP.gable_house('MervinHouse', M['w'], M['d'], M['h'], M['roof_h'], (M['x'], M['y'], 0), 0, wall, roof, ridge='y', skew=M['skew'])
    root = h['root']; fy = -M['d'] / 2 - 0.02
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
    LP.box('MervinChimneyCap', (1.1, 1.1, 0.15), (0, 0, 4.05), LP.mat('Snow', '#e9eef8', LP.pix_snow(), 0.5), ch)
    h['clock'] = LP.clock('ChimneyClock', ch, (0, -0.47, 3.25), r=0.36, hour=3, minute=0)
    h['chimney'] = ch
    # snow on the roof ridge cap
    # porch light
    LP.cyl('MervinPorchLamp', 0.12, 0.1, 0.25, (0.9, fy - 0.12, 2.75), LP.glow_mat('LampGlow', '#ffd28a', 6.0), seg=6, parent=root)
    LP.point('MervinPorchL', (M['x'] + 0.9, fy - 0.8, 2.6), 40)
    h['ridge'] = (M['x'] + M['skew'], M['y'], M['h'] + M['roof_h'] + 0.31)  # top of the roof snow on the ridge (stand here)
    h['smoke_base'] = Vector((M['x'] + cx + 0.4 * math.sin(math.radians(-6)) * 0, cy, zr - 0.6 + 4.1))
    return h

def your_house(lit=True, bedroom_lit=True):
    Y = YOUR_HOUSE
    wall = LP.mat('YourWall', '#d8c49a', LP.pix_planks('ypl', 16, 4), 1.2)
    roof = LP.mat('YourRoof', '#6b3f2e', LP.pix_shingles('ysh', 16), 1.4)
    h = LP.gable_house('YourHouse', Y['w'], Y['d'], Y['h'], Y['roof_h'], (Y['x'], Y['y'], 0), 0, wall, roof, ridge='x')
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
    h['thermo'], h['set_temp'] = LP.thermometer('PorchThermo', root, (1.05, fy - 0.04, 1.55), 0.7)
    LP.cyl('YourPorchLamp', 0.11, 0.09, 0.22, (-0.9, fy - 0.1, 2.45), LP.glow_mat('LampGlow', '#ffd28a', 6.0), seg=6, parent=root)
    LP.point('YourPorchL', (Y['x'] - 0.9, fy - 0.9, 2.3), 30)
    return h

def sweater_on(house, show=1.0):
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
def mervin(name='Mervin'):
    """Tall, skinny: long neck, huge pointy nose, bushy orange beard, green lederhosen + suspenders, striped socks,
    hat of 7 rubber ducks. Returns the LPChar with .ducks (pivots, bottom first)."""
    socks = LP.mat('MervinSocks', '#ffffff', LP.pix_stripes('sock', '#e8e2d2', '#c8302a', 8, 1, 2), 4.0)
    c = LP.LPChar(name, hip=1.0, torso=0.58, neck=0.3, head_r=0.2, width=0.27, limb_r=0.05,
                  mats={'skin': '#f0c09a', 'shirt': '#efe8da', 'pants': '#2f7d3a', 'thigh': '#2f7d3a', 'shin': socks, 'shoe': '#4a2e1e'})
    G = LP.mat('Lederhosen', '#2f7d3a')
    t = c.torso
    for sx in (1, -1):     # suspenders over the shirt
        LP.box(f'{name}_susp{sx}', (0.05, 0.03, c.torso * 0.95), (sx * 0.075, -c.width * 0.27, c.torso * 0.5), G, c.spine, rot=(rad(-4), rad(sx * 6), 0))
    LP.box(f'{name}_bib', (0.2, 0.025, 0.05), (0, -c.width * 0.3, c.torso * 0.62), G, c.spine)
    for sx in (1, -1):     # shirt collar points
        LP.poly(f'{name}_collar{sx}', [(0, -0.07, 0), (sx * 0.1, -0.06, 0.0), (sx * 0.05, -0.1, -0.08)], [(0, 1, 2)], LP.mat(f'{name}_shirt', '#efe8da'),
                c.neck, solid=0.015)
    LP.box(f'{name}_lhtop', (c.width * 0.9, c.width * 0.62, 0.14), (0, 0, 0.05), G, c.spine)
    # huge pointy nose
    p, d = c.surf(0, 2, 0.0)
    nose = LP.cyl(f'{name}_nose', 0.07, 0.0, 0.3, p + d * 0.14, LP.mat('MervinNose', '#f2b08e'), seg=5, parent=c.head)
    nose.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    # bushy orange beard hanging below the mouth
    B = LP.mat('Beard', '#e0741c', LP.pix_noise('brd', 8, 0.75, 1.0), 6.0)
    p, d = c.surf(0, -64, -0.02)
    LP.ball(f'{name}_beard', 0.115, p + Vector((0, -0.03, -0.06)), B, c.head, (1.0, 0.6, 1.15), ico=True)
    for sx in (1, -1):
        p, d = c.surf(sx * 46, -50, -0.015)
        LP.ball(f'{name}_beardS{sx}', 0.06, p, B, c.head, (1, 0.8, 1.2), ico=True)
    # tiny bushy brows
    for sx in (1, -1):
        c.decal(f'brow{sx}', sx * 22, 28, c.head_r * 0.3, c.head_r * 0.08, m=B, seg=4, depth=0.02)
    # duck tower hat on top of the head
    top = LP.empty(f'{name}_hat', (0, 0, c.head_r * 1.82), c.head)
    c.ducks = LP.duck_tower(f'{name}_ducks', top, 7, 0.19)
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
