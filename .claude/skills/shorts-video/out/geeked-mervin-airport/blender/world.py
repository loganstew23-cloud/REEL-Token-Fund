"""Shared world for 'Geeked Mervin at the airport' (SAME look: Mervin series low-poly). Every shot imports this:  import world as W
The cast (mervin, you, goose, neighbour, duck_wobble, geek_eyes, setup, room, mervin_kitchen ...) comes unchanged from the
earthquake video's world (symlinked here as cast.py) and is re-exported, so W.mervin() etc. work as before.
New sets (each its own origin, the camera usually looks +Y into them): hall() at HALL, security() at SEC, kitchen() at MK
(cast.mervin_kitchen + fridge-freezer), gate() at GATE (window wall onto the runway, Plane outside).
Style: tacky and loud on purpose: lime zigzag carpet, hot-pink chairs, flickering tubes, pineapple posters."""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from cast import *          # noqa: F401,F403  (cast builders, setup, room, mervin_kitchen, LP, T, bpy, Vector, rad)
import cast as C
import bpy
from mathutils import Vector
import toolkit as T
import lowpoly as LP

rad = math.radians
HALL, SEC, MK, GATE = Vector((0, 0, 0)), Vector((100, 0, 0)), C.MK, Vector((300, 0, 0))

# ------------------------------------------------------------------------------------------- loud materials
def _zigzag(x, y):
    a, b = (0.5, 0.82, 0.1), (0.95, 0.35, 0.65)
    return a if ((x + abs((y % 8) - 4)) // 4) % 2 else b
def carpet_mat():
    return LP.mat('LimeCarpet', '#ffffff', LP._img('zig', 16, 16, lambda x, y: _zigzag(x, y)), 0.6)
def leopard_mat():
    r = random.Random(4)
    spots = [(r.randrange(16), r.randrange(16)) for _ in range(9)]
    def f(x, y):
        for sx, sy in spots:
            d = (x - sx) ** 2 + (y - sy) ** 2
            if d < 2: return (0.15, 0.1, 0.05)
            if d < 5: return (0.55, 0.32, 0.08)
        return (0.95, 0.7, 0.3)
    return LP.mat('Leopard', '#ffffff', LP._img('leo', 16, 16, f), 3.0)
PINK = '#ff4fa3'; LIME = '#8fe31f'; ORANGE = '#ff7a1a'; TEAL = '#2f8f8a'

def setup_inside(spp=16, pct=100, time='day'):
    """Day scene for interiors: C.setup + slightly cooler fluorescent exposure. Returns the scene."""
    s = C.setup(spp, pct, time, fog_start=40, fog_full=160)
    s.view_settings.exposure = -0.2
    return s

def tubes(prefix, origin, w, d, h, nx=3, ny=4, flicker=None):
    """Fluorescent tube lights on the ceiling (glow boxes + area lights). flicker = (obj index, [frames]) keys a dead tube."""
    o = Vector(origin); objs = []
    G = LP.glow_mat('Tube', '#f4fff0', 3.0); D = LP.mat('TubeDead', '#7a8478', floor=0.05)
    for i in range(nx):
        for j in range(ny):
            x = o.x + (i - (nx - 1) / 2) * w / nx; y = o.y + (j - (ny - 1) / 2) * d / ny
            t = LP.box(f'{prefix}_tube{i}{j}', (0.25, 2.2, 0.08), (x, y, o.z + h - 0.06), G); objs.append(t)
    LP.area(f'{prefix}_ceilA', o + Vector((0, 0, h - 0.3)), o + Vector((0, 0, 0)), 260 * (w * d) / 300, (0.95, 1.0, 0.97), max(w, d) * 0.7)
    LP.point(f'{prefix}_warm', o + Vector((0, -d * 0.35, h * 0.55)), 600, (1.0, 0.82, 0.6), 2.0)
    return objs

def flicker(tube, frames):
    """Blink a tube off on the given frames (keys hide_render on its material swap via visibility)."""
    for f in range(min(frames) - 1, max(frames) + 2):
        tube.hide_render = f in frames; tube.keyframe_insert('hide_render', frame=f)

def poster(name, loc, rot_z=0.0, size=(1.6, 2.2), parent=None):
    """Cheesy pineapple poster: hot-pink background, big pineapple, a palm frond."""
    fr = LP.box(name, (size[0], 0.06, size[1]), loc, LP.mat('PosterBg', PINK, floor=0.35), parent, (0, 0, rad(rot_z)))
    LP.ball(f'{name}_pine', 0.45, (0, -0.06, -0.15), LP.mat('Pineapple', '#ffcf2a', LP.pix_noise('pna', 8, 0.7, 1.0), 6), fr, (0.75, 0.15, 1.05), seg=6, ring=5)
    for k, a in enumerate((-35, 0, 35)):
        lf = LP.cyl(f'{name}_leaf{k}', 0.1, 0.0, 0.55, (0, -0.07, 0.38), LP.mat('PalmLeaf', '#2fb84a'), seg=4, parent=fr)
        lf.rotation_euler = (0, rad(a), 0); lf.scale = (1, 0.2, 1)
    LP.ball(f'{name}_sun', 0.22, (size[0] * 0.28, -0.07, size[1] * 0.3), LP.glow_mat('PosterSun', '#ffe14a', 1.5), fr, (1, 0.1, 1), seg=6, ring=4)
    return fr

# ------------------------------------------------------------------------------------------- props
SUIT_COLS = ['leopard', PINK, LIME, '#3fd0ff', ORANGE, '#b04ae8', '#ffe14a', '#ff3b3b', 'duck', '#1fbfa0']
def suitcase(name, n, loc=(0, 0, 0), size=(0.8, 0.35, 0.6), style=None, parent=None, rot_z=0.0):
    """One loud suitcase with a big white number sticker n (1-10) on its front (-Y). style: colour, 'leopard' or 'duck'
    (a yellow duck-shaped case). Returns its root empty (origin at the bottom centre)."""
    style = style or SUIT_COLS[(n - 1) % len(SUIT_COLS)]
    root = LP.empty(name, loc, parent, (0, 0, rad(rot_z)))
    w, d, h = size
    if style == 'duck':
        LP.duck(f'{name}_duck', h * 1.1, root, (0, 0, 0), 0)
        tag_y, tag_z = -h * 0.55, h * 0.45
    else:
        m = leopard_mat() if style == 'leopard' else LP.mat(f'Suit{style}', style, LP.pix_noise('suit', 8, 0.82, 1.0), 4)
        LP.box(f'{name}_body', (w, d, h), (0, 0, h / 2), m, root)
        LP.box(f'{name}_rim', (w + 0.02, d + 0.02, 0.05), (0, 0, h / 2), LP.mat('SuitRim', '#2a2a30'), root)
        LP.box(f'{name}_handle', (w * 0.35, 0.06, 0.06), (0, 0, h + 0.05), LP.mat('SuitRim', '#2a2a30'), root)
        tag_y, tag_z = -d / 2 - 0.01, h * 0.55
    st = LP.cyl(f'{name}_sticker', 0.13, 0.13, 0.02, (0, tag_y, tag_z), LP.mat('Sticker', '#fbfbf4', floor=0.3), seg=8, parent=root, rot=(rad(90), 0, 0))
    LP.number(f'{name}_num', str(n), 0.17, (0, tag_y - 0.015, tag_z), parent=root)
    return root

def luggage_tower(name='Luggage', loc=(0, 0, 0), rot_z=0.0):
    """Squeaky trolley with a wobbling tower of 10 suitcases (1 at the bottom). Each case hangs from the one below (pivot
    empties), so rotating tower['levels'][k] sways everything above it. Returns dict(root, trolley, cases, levels, wheels)."""
    root = LP.empty(name, loc, None, (0, 0, rad(rot_z)))
    Fr = LP.mat('TrolleyMetal', '#b8c0c8', metal=0.6, rough=0.4)
    LP.box(f'{name}_deck', (1.3, 0.8, 0.06), (0, 0, 0.18), Fr, root)
    LP.box(f'{name}_backbar', (1.3, 0.06, 1.2), (0, 0.4, 0.8), Fr, root)
    LP.box(f'{name}_handlebar', (1.5, 0.08, 0.08), (0, 0.48, 1.45), LP.mat('Grip', '#ff4fa3'), root)
    wheels = [LP.cyl(f'{name}_w{i}', 0.09, 0.09, 0.06, (sx * 0.55, sy * 0.3, 0.09), LP.mat('Rubber', '#1c1c20'), seg=6, parent=root, rot=(0, rad(90), 0))
              for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]
    sizes = [(1.0, 0.5, 0.55), (0.9, 0.45, 0.5), (0.85, 0.4, 0.45), (0.95, 0.42, 0.4), (0.7, 0.38, 0.5),
             (0.8, 0.35, 0.38), (0.6, 0.35, 0.45), (0.65, 0.3, 0.35), (0.55, 0.3, 0.45), (0.5, 0.28, 0.32)]
    r = random.Random(9); levels, cases = [], []
    base = LP.empty(f'{name}_lv0', (0, -0.05, 0.21), root); z = 0.0; parent = base
    for k, s in enumerate(sizes, 1):
        pv = LP.empty(f'{name}_lv{k}', (r.uniform(-0.08, 0.08), r.uniform(-0.03, 0.03), z), parent, (0, 0, rad(r.uniform(-12, 12))))
        levels.append(pv)
        cases.append(suitcase(f'{name}_case{k}', k, (0, 0, 0), s, parent=pv))
        z = s[2] if SUIT_COLS[(k - 1) % 10] != 'duck' else s[2] * 1.15; parent = pv
    # a fish tail sticking out of case 4 (stupid detail)
    LP.cyl(f'{name}_fish', 0.0, 0.1, 0.22, (0.5, 0, 0.2), LP.mat('Fish', '#7fb8d8'), seg=4, parent=cases[3], rot=(0, rad(-90), 0)).scale = (1, 0.3, 1)
    return dict(root=root, cases=cases, levels=levels, wheels=wheels)

def tower_wobble(tw, f, amp=1.0, phase=0.0):
    """Sway the suitcase tower (set + key at f)."""
    for i, p in enumerate(tw['levels']):
        a = amp * math.sin(phase + i * 0.6) * (1.5 + i * 0.6)
        e = p.rotation_euler; p.rotation_euler = (rad(a * 0.4), rad(a), e.z); p.keyframe_insert('rotation_euler', frame=f)

def passport(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    """Navy passport (closed booklet, gold emblem). Origin at its centre."""
    p = LP.box(name, (0.18, 0.025, 0.25), loc, LP.mat('Passport', '#1f2f6e', floor=0.2), parent, rot)
    LP.ball(f'{name}_seal', 0.045, (0, -0.014, 0.03), LP.mat('Gold', '#e8b83a', metal=0.5, rough=0.4), p, (1, 0.15, 1), seg=6, ring=4)
    return p

def sword(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    """4-foot rusty sword (1.22 m), origin at the hilt end of the grip, blade along +Z. Tag on the hilt shows 4."""
    root = LP.empty(name, loc, parent, rot)
    Bl = LP.mat('Blade', '#b8bcc4', LP.pix_noise('rust', 8, 0.6, 1.0), 8, metal=0.6, rough=0.45)
    LP.box(f'{name}_blade', (0.09, 0.02, 1.0), (0, 0, 0.62), Bl, root)
    LP.cyl(f'{name}_tip', 0.065, 0.0, 0.14, (0, 0, 1.19), Bl, seg=4, parent=root).scale = (1, 0.25, 1)
    LP.box(f'{name}_guard', (0.36, 0.05, 0.05), (0, 0, 0.1), LP.mat('Gold', '#e8b83a', metal=0.5, rough=0.4), root)
    LP.cyl(f'{name}_grip', 0.025, 0.025, 0.18, (0, 0, 0.0), LP.mat('GripLeather', '#5a3018'), seg=6, parent=root)
    LP.ball(f'{name}_pommel', 0.04, (0, 0, -0.1), LP.mat('Gold', '#e8b83a', metal=0.5, rough=0.4), root, seg=6, ring=4)
    tag = LP.box(f'{name}_tag', (0.16, 0.01, 0.12), (0.12, -0.02, -0.06), LP.mat('TagWhite', '#f4f1e8', floor=0.3), root)
    LP.number(f'{name}_tag4', '4', 0.1, (0, -0.008, 0), parent=tag)
    return root

def trash_can(name, loc=(0, 0, 0)):
    """Dented metal airport trash can (0.95 m). Returns its root."""
    root = LP.empty(name, loc)
    M = LP.mat('CanMetal', '#9aa3ab', LP.pix_noise('can', 8, 0.7, 1.0), 4, metal=0.5, rough=0.5)
    LP.cyl(f'{name}_body', 0.32, 0.36, 0.85, (0, 0, 0.425), M, seg=8, parent=root, base=False)
    LP.cyl(f'{name}_lid', 0.38, 0.3, 0.14, (0, 0, 0.92), M, seg=8, parent=root)
    LP.box(f'{name}_dent', (0.2, 0.05, 0.2), (0.1, -0.33, 0.45), LP.mat('CanDent', '#7a838b'), root)
    return root

def guard(i, name=None):
    """Airport guard: 0 = very tall and thin, 1 = very short and wide. Grey uniform, orange safety vest, tiny flat cap."""
    name = name or f'Guard{i}'
    tall = i == 0
    U = LP.mat('Uniform', '#7d838c', LP.pix_noise('uni', 8, 0.85, 1.0), 4)
    c = LP.LPChar(name, hip=1.1 if tall else 0.55, torso=0.7 if tall else 0.48, neck=0.12 if tall else 0.03, head_r=0.18 if tall else 0.22,
                  width=0.28 if tall else 0.5, belly=1.0 if tall else 1.3, limb_r=0.045 if tall else 0.06,
                  mats={'skin': LP.SKIN[1 + i], 'shirt': U, 'pants': U, 'shoe': '#1c1a18'})
    V = LP.mat('Vest', ORANGE, floor=0.5)
    if tall:
        v = LP.cyl(f'{name}_vest', c.width * 0.47, c.width * 0.6, c.torso * 0.75, (0, 0, c.torso * 0.5), V, seg=6, parent=c.spine); v.scale = (1.05, 0.75, 1)
    else:
        LP.ball(f'{name}_vest', 0.5, (0, 0, c.torso * 0.5), V, c.spine, (c.width * 1.36, c.width * 1.17, c.torso * 0.95), seg=8, ring=6)
    for k in (-1, 1):
        LP.box(f'{name}_stripe{k}', (c.width * 1.1, 0.02, 0.035), (0, -c.width * (0.32 if tall else 0.6), c.torso * (0.45 + 0.12 * k)), LP.glow_mat('Reflect', '#e8f0ff', 0.6), c.spine)
    cap = LP.cyl(f'{name}_cap', c.head_r * 0.7, c.head_r * 0.75, 0.06, (0, 0, c.head_r * 1.9), LP.mat('CapNavy', '#26304a'), seg=7, parent=c.head)
    LP.box(f'{name}_brim', (c.head_r * 1.0, c.head_r * 0.6, 0.02), (0, -c.head_r * 0.7, c.head_r * 1.86), LP.mat('CapNavy', '#26304a'), c.head)
    c.expr('neutral')
    return c

# ------------------------------------------------------------------------------------------- sets
def hall():
    """Terminal hall at HALL, looking +Y: sliding glass doors in the back wall (y +12) onto a sunny kerb, check-in desks on the
    left, a huge flickering departure board hanging on the right showing 17 and a countdown, pineapple posters, lime carpet.
    Returns dict(doorL, doorR (slide them along X), board, count (dict of number objects by value: 40, 39, 38 hide/show),
    tubes, origin, kerb)."""
    o = HALL; w, d, h = 24.0, 24.0, 7.0
    Wall = LP.mat('HallWall', '#e9e2cf', LP.pix_noise('hw', 16, 0.85, 1.0), 1.0)
    rm = C.room('Hall', w, d, h, Wall, carpet_mat(), o)
    bpy.data.objects.remove(rm['back']); yb = o.y + d / 2
    # back wall with a 5 m wide door opening, glass doors
    LP.box('Hall_backL', (w / 2 - 2.5, 0.2, h), (o.x - (w / 4 + 1.25), yb, h / 2), Wall)
    LP.box('Hall_backR', (w / 2 - 2.5, 0.2, h), (o.x + (w / 4 + 1.25), yb, h / 2), Wall)
    LP.box('Hall_backT', (5.0, 0.2, h - 3.2), (o.x, yb, 3.2 + (h - 3.2) / 2), Wall)
    Gl = LP.mat('Glass', '#bfe6f0', rough=0.1, floor=0.25); Fr = LP.mat('DoorFrame', '#4a5058', metal=0.4)
    doors = []
    for side, sx in (('L', -1), ('R', 1)):
        dr = LP.empty(f'Hall_door{side}', (o.x + sx * 1.25, yb - 0.05, 0))
        g = LP.box(f'Hall_door{side}_g', (2.4, 0.05, 3.1), (0, 0, 1.55), Gl, dr); g.display_type = 'SOLID'
        for nm, sz, lc in (('t', (2.5, 0.1, 0.1), (0, 0, 3.1)), ('b', (2.5, 0.1, 0.12), (0, 0, 0.06)), ('s', (0.1, 0.1, 3.1), (sx * -1.2, 0, 1.55))):
            LP.box(f'Hall_door{side}_{nm}', sz, lc, Fr, dr)
        doors.append(dr)
    # sunny kerb outside: pavement, taxi-yellow bollards, palm trees in pots, bright sky
    LP.box('Hall_kerb', (40, 20, 0.1), (o.x, yb + 10, -0.05), LP.mat('Pavement', '#c9c2b0', LP.pix_noise('pav', 16, 0.75, 1.0), 0.8))
    for k, x in enumerate((-4, -1.5, 1.5, 4)):
        LP.cyl(f'Hall_bollard{k}', 0.15, 0.15, 0.9, (o.x + x, yb + 3.5, 0.45), LP.mat('Bollard', '#ffd21f'), seg=6)
    # check-in desks on the left (teal fronts, pink tops) with a dumb pineapple on each
    for k in range(3):
        y = o.y - 4 + k * 5
        LP.box(f'Hall_desk{k}', (1.2, 3.0, 1.1), (o.x - 9.5, y, 0.55), LP.mat('DeskFront', TEAL, LP.pix_planks('dk', 16, 4), 1.0))
        LP.box(f'Hall_deskTop{k}', (1.4, 3.2, 0.08), (o.x - 9.5, y, 1.14), LP.mat('DeskTop', PINK))
        LP.box(f'Hall_belt{k}', (1.6, 1.2, 0.35), (o.x - 8.2, y + 0.6, 0.18), LP.mat('BeltBlack', '#25252a'))
    # posters
    for k, (x, y, rz) in enumerate(((o.x - 11.9, o.y + 6, -90), (o.x + 11.9, o.y - 4, 90), (o.x - 6.5, yb - 0.12, 0), (o.x + 6.5, yb - 0.12, 0))):
        poster(f'Hall_poster{k}', (x, y, 3.0), rz if k < 2 else 0)
    # departure board hanging on the right: black panel, yellow 17, a countdown number (swap visibility per frame)
    bd = LP.empty('Hall_board', (o.x + 5.5, o.y + 7.0, 4.6))
    LP.box('Hall_boardPanel', (5.0, 0.3, 2.4), (0, 0, 0), LP.mat('BoardBlack', '#15161c', floor=0.05), bd)
    for k in range(2):
        LP.cyl(f'Hall_boardRod{k}', 0.03, 0.03, 2.4, ((k - 0.5) * 4, 0, 2.4), LP.mat('Rod', '#6a6e76'), seg=4, parent=bd)
    Y = LP.glow_mat('BoardYellow', '#ffd21f', 2.2); Gy = LP.glow_mat('BoardRow', '#6a6a3a', 0.6)
    for r_ in range(4):      # dummy flap rows (bars, no words)
        for cc in range(5):
            LP.box(f'Hall_flap{r_}{cc}', (0.55, 0.02, 0.28), (-2.0 + cc * 0.62, -0.16, 0.75 - r_ * 0.45), Gy, bd)
    n17 = LP.number('Hall_b17', '17', 0.62, (-1.2, -0.17, -0.55), Y, bd)
    count = {}
    for v in range(40, 29, -1):
        o_ = LP.number(f'Hall_bc{v}', str(v), 0.62, (1.3, -0.17, -0.55), LP.glow_mat('BoardRed', '#ff3b30', 2.2), bd)
        o_.hide_render = v != 40; o_.hide_viewport = v != 40; count[v] = o_
    tb = tubes('Hall', o + Vector((0, 0, 0)), w, d, h, 3, 4)
    return dict(doorL=doors[0], doorR=doors[1], board=bd, n17=n17, count=count, tubes=tb, origin=o, kerb=yb + 3)

def show_count(count, f, v):
    """Departure-board countdown: from frame f show number v (keys hide_render on all)."""
    for k, o in count.items():
        o.hide_render = k != v; o.keyframe_insert('hide_render', frame=f)

def security():
    """Security checkpoint at SEC, looking +Y. Metal-detector arch centred at SEC+(-2.5, 2, 0) (walk through along X),
    X-ray machine tunnel at SEC+(2.6, 2.5) with a long conveyor belt from x +0.3 to +6.8 (top z 0.85; things on it slide
    -X into the tunnel), rubber flaps, an X-ray monitor on a desk at SEC+(1.0, 0.6) facing -Y, grey bins, a rope line.
    Returns dict(arch, alarm (red glow obj; hide/show), alarm_off, belt_z, belt_x=(x0, x1), tunnel_x, flaps, monitor, screen
    (empty at the screen centre, faces -Y), bins, origin)."""
    o = SEC; w, d, h = 20.0, 16.0, 6.0
    Wall = LP.mat('SecWall', '#cfd6da', LP.pix_noise('sw', 16, 0.85, 1.0), 1.0)
    C.room('Sec', w, d, h, Wall, carpet_mat(), o)
    Grey = LP.mat('SecGrey', '#9aa1a8', LP.pix_noise('sg', 8, 0.85, 1.0), 2, metal=0.2)
    # metal detector arch
    ax, ay = o.x - 2.5, o.y + 2.0
    arch = LP.empty('Sec_arch', (ax, ay, 0))
    for sx in (-1, 1):
        LP.box(f'Sec_archPost{sx}', (0.25, 0.7, 2.4), (0, sx * 0.55, 1.2), Grey, arch)
    LP.box('Sec_archTop', (0.3, 1.4, 0.3), (0, 0, 2.5), Grey, arch)
    alarm = LP.ball('Sec_alarm', 0.13, (0, 0, 2.72), LP.glow_mat('AlarmRed', '#ff1a1a', 6.0), arch, seg=8, ring=5)
    alarm_off = LP.ball('Sec_alarmOff', 0.13, (0, 0, 2.72), LP.mat('AlarmDim', '#6a1010', floor=0.1), arch, seg=8, ring=5)
    alarm.hide_render = True
    al = LP.point('Sec_alarmLight', (ax, ay, 2.9), 0, (1.0, 0.1, 0.08), 0.3); al.parent = None
    # x-ray machine
    tx = o.x + 2.6; ty = o.y + 2.5
    LP.box('Sec_xrayL', (2.2, 0.2, 1.6), (tx, ty - 0.7, 1.25), Grey); LP.box('Sec_xrayR', (2.2, 0.2, 1.6), (tx, ty + 0.7, 1.25), Grey)
    LP.box('Sec_xrayTop', (2.2, 1.6, 0.4), (tx, ty, 2.05), LP.mat('XrayTop', '#b8bec4'))
    LP.box('Sec_xrayBase', (2.2, 1.6, 0.45), (tx, ty, 0.42), Grey)
    belt = LP.box('Sec_belt', (6.8, 1.2, 0.12), (o.x + 3.55, ty, 0.79), LP.mat('BeltBlack', '#25252a', LP.pix_stripes('belt', '#25252a', '#33333a', 8, 0, 1), 2))
    LP.box('Sec_beltLegs', (6.6, 1.0, 0.72), (o.x + 3.6, ty, 0.36), LP.mat('BeltLeg', '#5a5f66'))
    flaps = []
    for k in range(6):
        fl = LP.empty(f'Sec_flapP{k}', (tx + 1.12, ty - 0.5 + k * 0.2, 1.75))
        LP.box(f'Sec_flap{k}', (0.02, 0.19, 0.9), (0, 0, -0.45), LP.mat('Flap', '#3a3a3f'), fl); flaps.append(fl)
    # monitor desk
    mx, my = o.x + 0.6, o.y + 0.4
    LP.box('Sec_desk', (1.6, 0.8, 1.0), (mx, my, 0.5), LP.mat('DeskFront', TEAL, LP.pix_planks('dk', 16, 4), 1.0))
    mon = LP.box('Sec_monitor', (1.1, 0.12, 0.8), (mx, my + 0.1, 1.55), LP.mat('MonitorCase', '#2a2d33'))
    LP.box('Sec_monStand', (0.12, 0.12, 0.2), (mx, my + 0.15, 1.1), LP.mat('MonitorCase', '#2a2d33'))
    screen = LP.empty('Sec_screen', (mx, my + 0.03, 1.55))
    LP.box('Sec_screenBg', (0.98, 0.01, 0.68), (0, 0, 0), LP.glow_mat('XrayBg', '#0a2a1a', 1.0), screen)
    # bins + rope line + 'line' area
    bins = []
    for k in range(4):
        b = LP.box(f'Sec_bin{k}', (0.6, 0.45, 0.15), (o.x + 6.0 - k * 0.1, o.y - 1.6 + k * 0.05, 1.0 + k * 0.15), LP.mat('Bin', '#8a9098')); bins.append(b)
    for k in range(5):
        x = o.x - 8 + k * 1.6
        LP.cyl(f'Sec_post{k}', 0.05, 0.05, 1.0, (x, o.y - 1.5, 0.5), LP.mat('PostChrome', '#c8ccd2', metal=0.7, rough=0.3), seg=6)
        LP.cyl(f'Sec_postBase{k}', 0.2, 0.2, 0.05, (x, o.y - 1.5, 0.03), LP.mat('PostChrome', '#c8ccd2', metal=0.7, rough=0.3), seg=6)
        if k < 4: LP.box(f'Sec_rope{k}', (1.6, 0.05, 0.05), (x + 0.8, o.y - 1.5, 0.92), LP.mat('Rope', '#c81e3a'))
    poster('Sec_poster0', (o.x - 6, o.y + d / 2 - 0.12, 3.2)); poster('Sec_poster1', (o.x + 6.5, o.y + d / 2 - 0.12, 3.4))
    tubes('Sec', o, w, d, h, 3, 3)
    return dict(arch=arch, alarm=alarm, alarm_off=alarm_off, alarm_light=al, belt_z=0.85, belt_x=(o.x + 0.15, o.x + 6.95), tunnel_x=tx,
                belt_y=ty, flaps=flaps, monitor=mon, screen=screen, bins=bins, origin=o)

def alarm_on(sec, f, on=True):
    """Key the metal-detector alarm (red ball glows + red light) at frame f."""
    sec['alarm'].hide_render = not on; sec['alarm'].keyframe_insert('hide_render', frame=f)
    sec['alarm_off'].hide_render = on; sec['alarm_off'].keyframe_insert('hide_render', frame=f)
    sec['alarm_light'].data.energy = 400 if on else 0; sec['alarm_light'].data.keyframe_insert('energy', frame=f)

def xray_skeleton(screen, w=0.9, h=0.62):
    """Glowing green X-ray picture of Mervin lying down hugging the goose, 7 duck skeletons on his skull, 2 red eye dots.
    Built flat on the screen (faces -Y). Returns dict(root, eyes)."""
    G = LP.glow_mat('XrayBone', '#7dffb0', 2.5); R = LP.glow_mat('XrayEye', '#ff2020', 6.0)
    root = LP.empty('Xray', (0, -0.012, 0), screen)
    def bone(nm, a, b, t=0.012):
        a, b = Vector((a[0], 0, a[1])), Vector((b[0], 0, b[1])); v = b - a
        o = LP.box(f'Xr_{nm}', (v.length, 0.004, t), ((a + b) / 2), G, root); o.rotation_euler = (0, -math.atan2(v.z, v.x), 0); return o
    # body lies along X (head at left)
    bone('spine', (-0.22, 0.0), (0.12, 0.0), 0.016)
    for k in range(6): bone(f'rib{k}', (-0.18 + k * 0.045, -0.07), (-0.18 + k * 0.045, 0.07), 0.008)
    bone('pelvis', (0.12, -0.06), (0.12, 0.06), 0.02)
    for s in (-1, 1):
        bone(f'thigh{s}', (0.12, s * 0.03), (0.27, s * 0.05)); bone(f'shin{s}', (0.27, s * 0.05), (0.41, s * 0.04))
        bone(f'arm{s}', (-0.17, s * 0.075), (-0.07, s * 0.1)); bone(f'fore{s}', (-0.07, s * 0.1), (-0.04, s * 0.02))
    skull = LP.ball('Xr_skull', 0.06, (-0.3, 0, 0.0), G, root, (1.0, 0.05, 0.85), seg=8, ring=5)
    LP.ball('Xr_nose', 0.03, (-0.3, -0.002, -0.06), G, root, (0.6, 0.05, 1.2), seg=6, ring=4)
    eyes = [LP.ball(f'Xr_eye{s}', 0.014, (-0.3 + s * 0.022, -0.006, 0.015), R, root, (1, 0.3, 1), seg=6, ring=4) for s in (-1, 1)]
    for k in range(7):     # duck skeletons stacked sideways off the skull (head is at left, so the tower goes further left)
        x = -0.38 - k * 0.04
        LP.ball(f'Xr_duck{k}', 0.018, (x, 0, 0.0), G, root, (1, 0.05, 1.2), seg=6, ring=4)
        LP.ball(f'Xr_duckH{k}', 0.01, (x, 0, 0.025), G, root, (1, 0.05, 1), seg=6, ring=4)
    # goose skeleton on the chest
    bone('gooseBody', (-0.12, 0.08), (0.0, 0.1), 0.03); bone('gooseNeck', (-0.12, 0.09), (-0.16, 0.2), 0.008)
    LP.ball('Xr_gooseHead', 0.018, (-0.16, 0, 0.21), G, root, (1.2, 0.05, 1), seg=6, ring=4)
    return dict(root=root, eyes=eyes)

def kitchen():
    """Mervin's kitchen (cast.mervin_kitchen at MK) plus a lumpy old fridge-freezer with duck magnets on the left wall side,
    at MK+(-2.4, 1.7) facing -Y; freezer door pivots on its left hinge ('MK_freezerDoor', rotate Z to open, + = opens
    towards camera-left), ice tray with a giant ice cube holding the passport inside the freezer. Returns dict(kitchen, door,
    tray, cube, passport, freezer_in (point inside), origin)."""
    k = C.mervin_kitchen(); o = C.MK
    fx, fy = o.x - 2.4, o.y + 1.75
    Body = LP.mat('Fridge', '#e9e4c8', LP.pix_noise('fr', 8, 0.85, 1.0), 2)
    LP.box('MK_fridge', (1.1, 0.8, 1.35), (fx, fy, 0.68), Body)                       # fridge part
    LP.box('MK_freezerBack', (1.1, 0.1, 0.75), (fx, fy + 0.35, 1.75), Body)
    LP.box('MK_freezerTop', (1.1, 0.8, 0.08), (fx, fy, 2.14), Body)
    LP.box('MK_freezerL', (0.08, 0.8, 0.75), (fx - 0.51, fy, 1.75), Body); LP.box('MK_freezerR', (0.08, 0.8, 0.75), (fx + 0.51, fy, 1.75), Body)
    LP.box('MK_freezerIn', (0.94, 0.6, 0.6), (fx, fy + 0.02, 1.75), LP.mat('Frost', '#dff4ff', floor=0.5))
    door = LP.empty('MK_freezerDoor', (fx - 0.55, fy - 0.42, 1.75))
    LP.box('MK_freezerDoorM', (1.1, 0.07, 0.75), (0.55, 0, 0), Body, door)
    LP.box('MK_freezerHandle', (0.06, 0.06, 0.3), (1.0, -0.06, 0), LP.mat('Chrome', '#c8ccd2', metal=0.7, rough=0.3), door)
    for i, (x, z) in enumerate(((-0.25, 0.25), (0.1, -0.35), (0.3, 0.3))):   # duck magnets on the fridge
        LP.duck(f'MK_magnet{i}', 0.12, None, (fx + x, fy - 0.42, 0.9 + z), 0).scale = (1, 0.3, 1)
    tray = LP.empty('MK_tray', (fx, fy - 0.05, 1.5))
    LP.box('MK_trayM', (0.7, 0.35, 0.05), (0, 0, 0), LP.mat('TrayBlue', '#6fb8e8'), tray)
    Ice = bpy.data.materials.get('IceCube') or bpy.data.materials.new('IceCube')
    Ice.use_nodes = True; p = next(n for n in Ice.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value = (0.75, 0.92, 1.0, 1); p.inputs['Roughness'].default_value = 0.15
    if 'Transmission Weight' in p.inputs: p.inputs['Transmission Weight'].default_value = 0.85
    p.inputs['Alpha'].default_value = 0.55
    cube = LP.box('MK_iceCube', (0.42, 0.3, 0.36), (0, 0, 0.2), Ice, tray)
    pp = passport('MK_passport', (0, 0, 0.2), tray, (0, 0, rad(10)))
    return dict(kitchen=k, door=door, tray=tray, cube=cube, passport=pp, freezer_in=Vector((fx, fy, 1.75)), origin=o)

class Plane:
    """Chubby white low-poly airliner, fuselage along X (nose at +X), parked at loc. Near wing points to -Y (towards the
    terminal). Each wing is a chain of 5 segment pivots, so bend(f, deg) curves the whole wing smoothly (+deg = tip up).
    .root moves the plane, .windows lists window positions (world, near side), tail number 17."""
    def __init__(self, name='Plane', loc=(0, 0, 0), rot_z=0.0, s=1.0):
        self.name = name
        self.root = LP.empty(name, loc, None, (0, 0, rad(rot_z))); self.root.scale = (s, s, s)
        Wt = LP.mat('PlaneWhite', '#f4f4ee', LP.pix_noise('pw', 8, 0.9, 1.0), 1.0, floor=0.25); Tl = LP.mat('PlaneTeal', TEAL, floor=0.25)
        L = 28.0; R = 1.9
        rings = [(-L / 2, 0.2, 0.5), (-L / 2 + 2, 0.9, 0.9), (-L / 2 + 5, 1.0, 1.0), (L / 2 - 5, 1.0, 1.0), (L / 2 - 2, 0.85, 0.85), (L / 2, 0.3, 0.15)]
        self.body = LP.loft(f'{name}_body', [(x, R * a, R * a, 0, R * (b - a) * 0.3) for x, a, b in rings], Wt, self.root, seg=10, rot=(0, rad(90), 0))
        self.body.rotation_euler = (0, rad(90), 0)
        LP.box(f'{name}_belly', (L * 0.7, R * 1.3, 0.3), (0, 0, -R * 0.85), Tl, self.root)
        # tail fin with 17
        fin = LP.poly(f'{name}_fin', [(0, 0, 0), (4.0, 0, 0), (4.6, 0, 5.0), (2.6, 0, 5.0)], [(0, 1, 2, 3)], Tl, self.root, (-L / 2 + 0.5, 0, R * 0.6), solid=0.3)
        for sy, rz in ((-0.2, 0), (0.2, 180)):
            LP.number(f'{name}_t17{rz}', '17', 1.6, (-L / 2 + 3.3, sy * 1.0, R * 0.6 + 2.8), LP.mat('TailNum', '#fbfbf4', floor=0.6), self.root, (rad(90), 0, rad(rz)))
        for sy in (-1, 1):
            LP.poly(f'{name}_stab{sy}', [(0, 0, 0), (2.6, 0, 0), (1.2, sy * 4.0, 0), (0.2, sy * 4.0, 0)], [(0, 1, 2, 3)], Wt, self.root, (-L / 2 + 0.6, 0, R * 0.4), solid=0.2)
        # windows (near side -Y and far side) + cockpit
        Win = LP.mat('PlaneWin', '#1e2a3a', floor=0.1); self.windows = []
        for k in range(16):
            x = -L / 2 + 5 + k * 1.15
            for sy in (-1, 1):
                w_ = LP.ball(f'{name}_win{sy}_{k}', 0.22, (x, sy * R * 0.99, R * 0.25), Win, self.root, (0.8, 0.3, 1.0), seg=6, ring=4)
                if sy < 0: self.windows.append(w_)
        LP.box(f'{name}_cockpit', (1.0, R * 1.2, 0.4), (L / 2 - 2.2, 0, R * 0.55), Win, self.root)
        LP.box(f'{name}_door', (0.9, 0.05, 1.9), (L / 2 - 4.0, -R * 0.99, -0.1), LP.mat('PlaneDoor', '#d8d8d0'), self.root)
        # wings: 5-segment chains per side
        self.wing = {}
        for sy in (-1, 1):
            p = LP.empty(f'{name}_wing{sy}', (1.0, sy * R * 0.8, -R * 0.45), self.root); chain = [p]
            seg_l = 3.2; chord = [4.2, 3.6, 3.0, 2.4, 1.8]
            for k in range(5):
                LP.box(f'{name}_wseg{sy}_{k}', (chord[k], seg_l + 0.05, 0.28 - k * 0.03), (-k * 0.5, sy * seg_l / 2, 0), Wt, chain[-1])
                if k == 1:
                    LP.cyl(f'{name}_engine{sy}', 0.85, 0.75, 2.8, (0.8, sy * seg_l / 2, -0.85), LP.mat('Engine', '#c9ccd2', metal=0.3), seg=8, parent=chain[-1], rot=(0, rad(90), 0))
                    LP.cyl(f'{name}_fan{sy}', 0.7, 0.7, 0.05, (2.22, sy * seg_l / 2, -0.85), LP.mat('Fan', '#2a2d33'), seg=8, parent=chain[-1], rot=(0, rad(90), 0))
                nxt = LP.empty(f'{name}_wp{sy}_{k + 1}', (-0.5, sy * seg_l, 0), chain[-1]); chain.append(nxt)
            LP.poly(f'{name}_winglet{sy}', [(0, 0, 0), (1.4, 0, 0), (0.6, 0, 1.6), (0.1, 0, 1.6)], [(0, 1, 2, 3)], Tl, chain[-1], (-0.6, 0, 0), solid=0.15)
            self.wing[sy] = chain
        # wheels
        for k, (x, y) in enumerate(((L / 2 - 4, 0), (0, -1.6), (0, 1.6))):
            LP.cyl(f'{name}_gear{k}', 0.05, 0.05, 1.2, (x, y, -R - 0.4), LP.mat('Rod', '#6a6e76'), seg=4, parent=self.root)
            LP.cyl(f'{name}_tyre{k}', 0.45, 0.45, 0.35, (x, y, -R - 1.0), LP.mat('Rubber', '#1c1c20'), seg=8, parent=self.root, rot=(rad(90), 0, 0))
        self.root.location.z += (R + 1.45) * s

    def bend(self, f, deg, side=None, sweep=0.0):
        """Bend wing(s) so the tip rises deg (spread over the 5 joints, a bit more towards the tip), and key at f."""
        for sy in ([side] if side else (-1, 1)):
            for k, p in enumerate(self.wing[sy][1:]):
                a = deg * (0.12 + k * 0.04) * -sy
                p.rotation_euler = (rad(a), 0, rad(sweep)); p.keyframe_insert('rotation_euler', frame=f)

def gate():
    """Gate 17 at GATE, looking +Y towards a huge window wall (y +7) onto the runway. Rows of hot-pink chairs, a giant 17 on
    the left wall and on a sign by the jet-bridge door (right), a dented trash can at GATE+(1.5, 3.5), the Plane parked
    outside side-on (nose +X) at GATE+(4, 24) with its near wing reaching towards the glass. Returns dict(plane, can, door,
    window_y, sign17, origin, runway)."""
    o = GATE; w, d, h = 22.0, 14.0, 6.0
    Wall = LP.mat('GateWall', '#e3dccb', LP.pix_noise('gw', 16, 0.85, 1.0), 1.0)
    rm = C.room('Gate', w, d, h, Wall, carpet_mat(), o)
    bpy.data.objects.remove(rm['back']); yb = o.y + d / 2
    # window wall: thin mullions + low sill, no glass (glass would fog the plane)
    Mu = LP.mat('Mullion', '#3a4048', metal=0.3)
    LP.box('Gate_sill', (w, 0.3, 0.5), (o.x, yb, 0.25), Mu); LP.box('Gate_head', (w, 0.3, 0.6), (o.x, yb, h - 0.3), Mu)
    for k in range(9): LP.box(f'Gate_mull{k}', (0.12, 0.2, h), (o.x - w / 2 + k * w / 8, yb, h / 2), Mu)
    LP.box('Gate_transom', (w, 0.15, 0.1), (o.x, yb, 3.6), Mu)
    # runway outside
    LP.box('Gate_tarmac', (220, 140, 0.1), (o.x, yb + 70, -0.05), LP.mat('Tarmac', '#6d7077', LP.pix_noise('tm', 16, 0.75, 1.0), 0.4))
    for k in range(10): LP.box(f'Gate_line{k}', (5, 0.4, 0.02), (o.x - 40 + k * 10, yb + 38, 0.01), LP.mat('RunwayLine', '#f4f1e8', floor=0.5))
    LP.box('Gate_taxiY', (200, 0.25, 0.02), (o.x, yb + 9, 0.01), LP.mat('TaxiYellow', '#ffd21f', floor=0.4))
    plane = Plane('Plane', (o.x + 4, yb + 17, 0), 0, 1.0)
    # chairs
    Ch = LP.mat('PinkChair', PINK, floor=0.3); Leg = LP.mat('ChairLeg', '#5a5f66')
    for row in range(2):
        for k in range(6):
            x = o.x - 7.5 + k * 0.75; y = o.y - 1.5 + row * 2.4
            LP.box(f'Gate_seat{row}{k}', (0.62, 0.55, 0.08), (x, y, 0.48), Ch); LP.box(f'Gate_back{row}{k}', (0.62, 0.08, 0.6), (x, y + 0.28, 0.8), Ch)
        LP.box(f'Gate_bench{row}', (4.6, 0.12, 0.08), (o.x - 5.6, o.y - 1.5 + row * 2.4, 0.3), Leg)
    # 17 on the left wall + sign by the door, jet bridge door on the right wall
    LP.number('Gate_17wall', '17', 2.2, (o.x - w / 2 + 0.12, o.y + 1.0, 3.4), LP.mat('Big17', ORANGE, floor=0.6), rot=(rad(90), 0, rad(-90)))
    sg = LP.box('Gate_sign', (1.4, 0.1, 0.9), (o.x + 7.5, yb - 0.4, 3.2), LP.mat('SignTeal', TEAL, floor=0.4))
    LP.number('Gate_sign17', '17', 0.6, (0, -0.06, 0), LP.mat('TailNum', '#fbfbf4', floor=0.6), sg)
    door = LP.box('Gate_door', (1.6, 0.12, 2.6), (o.x + 9.0, yb - 0.1, 1.3), LP.mat('GateDoor', '#4a5058', metal=0.3))
    can = trash_can('Gate_can', (o.x + 1.5, o.y + 3.5, 0))
    poster('Gate_poster0', (o.x + w / 2 - 0.12, o.y - 1.0, 3.0), 90)
    tubes('Gate', o, w, d, h, 3, 3)
    return dict(plane=plane, can=can, door=door, window_y=yb, sign17=sg, origin=o, runway=yb + 38)
