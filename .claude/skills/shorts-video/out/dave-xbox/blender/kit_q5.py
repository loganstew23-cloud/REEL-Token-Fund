"""q5 kit: 3 a.m. table, gutted clock, hat creature, taped phone, TV with a live picture (hole in the wall), fighter gear, tears."""
import math, random
import bpy
import world as W, lowpoly as LP
from world import *
for k, v in (('q3', .72), ('q1', .28)): W.GAZES.setdefault(k, (0, 0, v))         # finer steps for eyes that fall asleep

def kids(o):
    r = [o]
    for c in o.children: r += kids(c)
    return r
def show(objs, a, b, F):
    """Visible only on key frames a..b-1 (snaps)."""
    for o in objs:
        for f, h in ((1, a > 1), (a, False), (b, True)):
            if f <= F + 2: o.hide_render = h; o.keyframe_insert('hide_render', frame=f)
def key_light(o, f, e, loc=None, look=None, rgb=None):
    if loc is not None:
        o.location = loc; o.keyframe_insert('location', frame=f)
        if look is not None: LP.T.aim(o, V(look)); o.keyframe_insert('rotation_euler', frame=f)
    if rgb is not None: o.data.color = rgb; o.data.keyframe_insert('color', frame=f)
    o.data.energy = e; o.data.keyframe_insert('energy', frame=f)
def key(o, f, loc=None, rot=None, scale=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if rot is not None: o.rotation_euler = [rad(a) for a in rot]; o.keyframe_insert('rotation_euler', frame=f)
    if scale is not None: o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale; o.keyframe_insert('scale', frame=f)
def pop(f, a, d=3, over=.25):
    """0 -> overshoot -> 1 from frame a on."""
    u = (f - a) / d
    return 0 if u <= 0 else 1 + over * math.cos(u * math.pi) * math.exp(-1.3 * u) * -1 / .27 * .27 if u > 1 else ease(u) * (1 + over)

def can(nm, x, y, col, lying=None):
    e = empty(nm, (x, y, .505 if lying is None else .475), None, (0, 0, 0) if lying is None else (rad(90), 0, rad(lying)))
    cyl(nm + 'b', .045, .045, .15, (0, 0, 0), mat('Can' + col, col, rough=.3, metal=.3), 10, e); cyl(nm + 't', .038, .038, .005, (0, 0, .077), mat('CanS', '#d5d8e0', rough=.3), 10, e); return e
def table_3am():
    """Empty box with gnawed crusts and four cans."""
    z, _ = pizza(slices=0, open_=172); z.location = (-.2, -.06, .43); z.rotation_euler = (0, 0, rad(186)); cr = mat('Crust', '#d9913f'); R_ = random.Random(4)
    for i in range(5):
        a = R_.uniform(0, 6.28); c = empty(f'Cru{i}', (R_.uniform(-.16, .16), R_.uniform(-.16, .16), .036), z, (0, 0, a))
        for j in (-1, 0, 1): box(f'Cru{i}{j}', (.062, .036, .03), (j * .052, -abs(j) * .012, 0), cr, c, (0, 0, rad(-j * 22)))
    for i in range(4): cyl(f'Grease{i}', .03, .03, .002, (-.12 + .08 * i, .1 - .07 * (i % 3), .021), mat('Grease', '#c9a25a'), 7, z)
    return [z, can('Can', .42, -.05, '#19b8c9'), can('Can2', .53, .12, '#19b8c9'), can('Can3', .30, -.20, '#e8483a'), can('Can4', .45, .19, '#19b8c9', 60)]

def ribbon(nm, prof, w, m, parent, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Strip of width w (local x) along the (z, y) profile."""
    n = len(prof); pts = [(-w / 2, y, z) for z, y in prof] + [(w / 2, y, z) for z, y in prof]
    o = poly(nm, pts, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], m, parent, loc, solid=.004); o.rotation_euler = [rad(a) for a in rot]; return o
def broken_clock():
    """Clock back on the wall: plaster strips, bent hands, guts hanging out. dict(root, h, m, spring, gear)."""
    k = wall_clock('Clock', None, CLOCK, .23, (3, 0)); e = k['root']; ink = mat('Ink', '#2a1210')
    for n_ in ('h', 'm'): bpy.data.objects[f'Clock_{n_}m'].hide_render = True
    def bent(p, pts, w):
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            d = (V(b) - V(a)); o = box(f'{p.name}b{i}', (w, .008, d.length + .008), (0, 0, 0), ink, p); o.location = (V(a) + V(b)) / 2; o.rotation_euler = (0, math.atan2(d.x, d.z), 0)
    bent(k['h'], [(0, 0, 0), (.012, 0, .055), (-.008, 0, .085), (.004, 0, .115)], .022); bent(k['m'], [(0, 0, 0), (-.012, 0, .06), (.014, 0, .10), (-.004, 0, .15)], .014)
    pl = mat('Plaster', '#eab88a', LP.pix_noise('pla', 8, .88, 1), 14, floor=.12); pd = mat('PlasterP', '#f6dcc0', floor=.12)
    for i, (a, s) in enumerate(((52, 1), (-58, 1))):
        q = empty(f'Pl{i}', (0, 0, 0), e, (0, rad(a), 0)); ribbon(f'PlS{i}', [(.12, -.046), (.19, -.05), (.235, -.036), (.262, .022), (.36, .036)], .062, pl, q); ribbon(f'PlP{i}', [(.17, -.054), (.195, -.056), (.236, -.042)], .044, pd, q)
    st = mat('Spring', '#ffcf4a', rough=.3, metal=.3, floor=.12); sp = empty('Spr', (-.02, -.02, -.215), e)
    for i in range(30):
        a = i * math.pi / 3; p = lambda j: V((.026 * math.cos(j * math.pi / 3), .026 * math.sin(j * math.pi / 3), -.0052 * j)); d = p(i + 1) - p(i)
        c = cyl(f'SprC{i}', .0045, .0045, d.length * 1.15, (0, 0, 0), st, 4, sp); c.location = (p(i) + p(i + 1)) / 2; c.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    g = empty('Gear', (0, 0, -.156), sp); gm = mat('GearM', '#c9762e', rough=.35, metal=.3, floor=.12)
    gg = empty('GearW', (0, 0, -.05), g); cyl('GearB', .046, .046, .016, (0, 0, 0), gm, 10, gg, (rad(90), 0, 0))
    for i in range(8): a = i * math.pi / 4; box(f'GearT{i}', (.02, .015, .022), (.052 * math.sin(a), 0, .052 * math.cos(a)), gm, gg, (0, a, 0))
    ball('GearE', .026, (0, -.014, -.05), mat('EyeW#fbf7ea', '#fbf7ea', floor=.3), g, (1, .6, 1), 10, 8); ball('GearP', .012, (0, -.029, -.052), mat('Ink', '#2a1210'), g, (1, .5, 1), 8, 6)
    lid = ball('GearL', .029, (0, -.014, -.05), gm, g, (1, .72, 1), 10, 8); k.update(spring=sp, gear=gg, lid=lid); return k

def hat_thing():
    """Gary's hat walking about on Gary's moustache. dict(root, hat, eyes, lids, st)."""
    e = empty('HatT'); r = .29; h = empty('HatH', (0, 0, .13), e); W_ = mat('GaryHat', '#f4efdf', LP.pix_noise('hat', 8, .9, 1), 5.0); band = mat('GaryBand', '#2f8f5a')
    loft('HatL', [(0, 1.42 * r, 1.4 * r), (.08 * r, 1.4 * r, 1.38 * r), (.2 * r, .92 * r, .92 * r), (.68 * r, .78 * r, .78 * r), (.76 * r, .5 * r, .5 * r)], W_, h, seg=10); loft('HatB', [(.18 * r, .95 * r, .95 * r), (.34 * r, .91 * r, .91 * r)], band, h, seg=10)
    d = dict(root=e, hat=h, eyes=[], lids=[], st=[]); ew = mat('EyeW#fbf7ea', '#fbf7ea', floor=.3); m = mat('GaryStache', '#f2efe6', LP.pix_noise('st', 8, .85, 1), 8.0)
    for s in (1, -1):
        b = empty(f'HatE{s}', (s * .085, -.27, .135), e); ball(f'HatEw{s}', .062, (0, 0, 0), glow('HatEye', '#fff6dc', .75), b, seg=12, ring=8); g = empty(f'HatEg{s}', (0, 0, 0), b); ball(f'HatEp{s}', .024, (0, -.052, 0), mat('Ink', '#2a1210'), g, (1, .5, 1), 8, 6); d['eyes'].append(g)
        q = empty(f'HatS{s}', (s * .01, -.30, .075), e)
        loft(f'HatSt{s}', [(0, .036, .036), (.07, .052, .048), (.17, .03, .028), (.24, .006, .006)], m, q, seg=6, rot=(0, rad(s * 100), 0)); d['st'].append(q)
    return d

def taped_phone():
    """Dead phone gagged with plaster, one limp Mom curl out of the ear piece. Screen faces -Y."""
    p = phone('Phone', None); bpy.data.objects['Phone_s'].data.materials[0] = mat('PhDark', '#10131f', rough=.12, spec=.7, floor=.03)
    pl = mat('Plaster', '#eab88a', LP.pix_noise('pla', 8, .88, 1), 14, floor=.12); pd = mat('PlasterP', '#f6dcc0', floor=.12); X = []
    for i, a in enumerate((52, -52)):
        q = empty(f'Tape{i}', (0, -.0125 - .004 * i, -.035), p, (0, rad(a), 0)); box(f'TapeB{i}', (.034, .004, .15), (0, 0, 0), pl, q); X.append(q)
        for s in (1, -1): cyl(f'TapeE{i}{s}', .017, .017, .004, (0, 0, s * .075), pl, 10, q, (rad(90), 0, 0))
    box('TapeP', (.034, .003, .034), (0, -.0195, -.035), pd, p, (0, rad(45), 0))
    h = mat('MomHair', '#8c3a22', LP.pix_noise('mh', 8, .72, 1), 7.0); curl = []
    for j, (x, L, s) in enumerate(((-.012, 8, -1), (.014, 6, 1))):
        c = empty(f'Curl{j}', (x, -.008, .092), p); curl.append(c)
        for i in range(L): ball(f'Curl{j}{i}', .017 - .001 * i, (s * (.006 + .013 * math.sin(i * .9)), -.012 - .004 * i, .014 * math.sin(min(i, 3) * 1.0) - .011 * max(0, i - 1)), h, c, ico=True)
    return p, X, curl

# ------------------------------------------------------------------ TV WITH A LIVE PICTURE
HOLE = (-.71, .71, .72, 1.54)
GAME = [(0, '#5a2a86'), (.16, '#8a3a94'), (.30, '#c94a78'), (.44, '#f0693c'), (.60, '#ff9a34'), (.80, '#ffc04a')]
def bands(nm, y, x0, x1, z0, z1, hole=None, strength=.8, face=-1):
    """Orange game sky in low-poly steps, optional hole."""
    out = []; hs = [z0 + (z1 - z0) * a for a, _ in GAME] + [z1]
    for i, (_, c) in enumerate(GAME):
        a, b = hs[i], hs[i + 1]; m = glow(f'GSky{i}', c, strength); parts = [(x0, x1, a, b)]
        if hole and b > hole[2] and a < hole[3]:
            lo, hi = max(a, hole[2]), min(b, hole[3]); parts = [(x0, x1, a, lo), (x0, x1, hi, b), (x0, hole[0], lo, hi), (hole[1], x1, lo, hi)]
        for j, (p, q, r, s) in enumerate(parts):
            if s - r > 1e-4: out.append(box(f'{nm}{i}{j}', (q - p, .004, s - r), ((p + q) / 2, y, (r + s) / 2), m))
    return out
def island(nm, parent=None, s=1.0):
    """Round grass island, crooked white tower; about 1 m wide, grass at z 0."""
    e = empty(nm, parent=parent); e.scale = (s,) * 3; g = mat('IsGrass', '#7ed03e', LP.pix_noise('ig', 16, .78, 1), 6, floor=.22); d = mat('IsDirt', '#9a5a3a', LP.pix_noise('id', 8, .7, 1), 5, floor=.18); w = mat('IsTower', '#fff4e4', LP.pix_noise('it', 8, .86, 1), 9, floor=.3)
    loft(nm + 'g', [(-.07, .47, .47), (-.02, .5, .5), (0, .48, .48)], g, e, seg=12); loft(nm + 'd', [(-.55, .02, .02), (-.36, .16, .14), (-.2, .33, .3), (-.06, .46, .46)], d, e, seg=9)
    t = empty(nm + 't', (.2, .08, 0), e, (0, rad(11), 0)); loft(nm + 'tw', [(0, .11, .11), (.3, .085, .085), (.31, .12, .12), (.38, .12, .12), (.39, .07, .07)], w, t, seg=8); cyl(nm + 'tr', .10, .004, .16, (0, 0, .38), mat('IsRoof', '#e0403a', floor=.25), 8, t, base=True); box(nm + 'td', (.05, .02, .09), (-.0, -.105, .05), mat('Ink', '#2a1210'), t); ball(nm + 'te', .03, (0, -.095, .22), mat('EyeW#fbf7ea', '#fbf7ea', floor=.3), t, (1, .5, 1), 8, 6); ball(nm + 'tp', .013, (0, -.112, .22), mat('Ink', '#2a1210'), t, (1, .5, 1), 6, 4)
    for i in range(9): a = i * 2.3; r = .2 + .025 * i; cyl(f'{nm}b{i}', .016, .002, .06, (r * math.cos(a), r * math.sin(a), -.01), g, 4, e, base=True)
    return e
def pillar(nm, loc, s, parent=None):
    """Giant pale chess piece."""
    e = empty(nm, loc, parent); e.scale = (s,) * 3; loft(nm + 'm', [(-1.2, .16, .16), (-.1, .15, .15), (0, .2, .2), (.05, .12, .12), (.4, .075, .075), (.46, .14, .14), (.5, .14, .14), (.54, .07, .07)], mat('GPil', '#f3d8e6', floor=.35), e, seg=8); ball(nm + 'b', .12, (0, 0, .64), mat('GPil', '#f3d8e6', floor=.35), e, seg=8, ring=6); return e
def game_moon(nm, loc, r, rot_z=0, parent=None):
    e = empty(nm, loc, parent, (0, 0, rad(rot_z))); m = glow('GMoonM', '#fff0be', 1.0); k = glow('GMoonK', '#7a3048', .6); ball(nm + 'B', r, (0, 0, 0), m, e, (1, .3, 1), 14, 10)
    for s_ in (1, -1): ball(f'{nm}E{s_}', .17 * r, (s_ * .34 * r, -.29 * r, .19 * r), k, e, (1, .3, .6), 8, 6)
    box(nm + 'N', (.1 * r, .09 * r, .32 * r), (0, -.31 * r, -.06 * r), k, e); ball(nm + 'Mo', .28 * r, (0, -.28 * r, -.46 * r), k, e, (1, .25, .3), 8, 6); return e
def picture():
    """The game inside the TV as a shallow relief facing the room (+Y). Returns its objects (hide them when the camera is inside)."""
    x0, x1, z0, z1 = HOLE; o = bands('Pic', -2.285, x0, x1, z0, z1)
    e = empty('PicE', (0, -2.2, 0), None, (0, 0, math.pi)); i = island('PicI', e, .62); i.location = (.12, -.02, 1.02); m = game_moon('PicM', (.40, .055, 1.34), .16, 0, e)
    pillar('PicP0', (-.52, .03, .86), .42, e); pillar('PicP1', (.60, .03, .78), .32, e); pillar('PicP2', (-.26, .05, .82), .26, e)
    f = mat('GFog', '#9a5ac8', floor=.5)
    for j in range(9): ball(f'PicF{j}', .1 + .02 * (j % 3), (-.64 + .16 * j, -.03 + .03 * (j % 2), .72), f, e, (1.3, .5, .7), ico=True)
    return o + kids(e), i, m
def tv_hole():
    """Own TV wall with a hole + bare frame: call room(hide=('tv',)) first; removes the kit screen."""
    for n_ in ('TVBody', 'TVScreen'): bpy.data.objects[n_].hide_render = True
    x0, x1, z0, z1 = HOLE; P, D_ = mat('Paper', ''), mat('Panel', ''); w = []
    for i, (a, b, lo, hi, m) in enumerate([(-2.7, 2.7, z1, 2.7, P), (-2.7, x0, .95, z1, P), (x1, 2.7, .95, z1, P), (-2.7, x0, 0, .95, D_), (x1, 2.7, 0, .95, D_), (x0, x1, 0, z0, D_)]): w.append(box(f'WTq{i}', (b - a, .1, hi - lo), ((a + b) / 2, -2.35, (lo + hi) / 2), m))
    for i, (a, b) in enumerate(((-2.7, x0), (x1, 2.7))): w.append(box(f'WTr{i}', (b - a, .03, .07), ((a + b) / 2, -2.288, .95), mat('Rail', '')))
    tk = mat('TVk', '#17181d', rough=.35, spec=.5); fr = []
    for i, (sx, sz, x, z) in enumerate([(1.54, .06, 0, z1 + .03), (1.54, .06, 0, z0 - .03), (.06, .94, x0 - .03, 1.13), (.06, .94, x1 + .03, 1.13)]): fr.append(bv(box(f'TVf{i}', (sx, .46, sz), (x, -2.24, z), tk), .012))
    return w, fr

# ------------------------------------------------------------------ FIGHTER
def fighter(d, lid=True):
    """Dave's gear: colander on the head, saucepan lid on the left arm, wooden spoon in the right hand. dict of pivots."""
    r = d.head_r; k = mat('Colander', '#aab2c0', rough=.35, metal=.35, floor=.12); dk = mat('ColDot', '#23242b'); c = empty('Helm', (0, .02 * r, 1.36 * r), d.head); c.scale = (1, 1, .75)
    prof = [(0, 1.16 * r, 1.12 * r), (.35 * r, 1.08 * r, 1.05 * r), (.8 * r, .78 * r, .78 * r), (1.0 * r, .42 * r, .42 * r)]; loft('HelmB', prof, k, c, seg=12); loft('HelmR', [(-.05 * r, 1.26 * r, 1.22 * r), (.05 * r, 1.26 * r, 1.22 * r)], k, c, seg=12)
    for s in (1, -1): box(f'HelmH{s}', (.3 * r, .4 * r, .09 * r), (s * 1.34 * r, 0, .02 * r), k, c)
    for i in range(10):
        for z, q in ((.2, 1.07), (.5, .95), (.75, .78)): a = 2 * math.pi * (i + (z == .5) * .5) / 10; ball(f'HelmD{i}{z}', .055 * r, (q * r * math.cos(a), q * .97 * r * math.sin(a), z * r), dk, c, (.8, .8, 1.1), 6, 4)
    out = dict(helm=c); wd = mat('Spoon', '#c98a4a', LP.pix_planks('spo', 8, 4), 9, floor=.1); s = empty('Spoon', (0, -.02, -.055), d.arm['R'][2], (rad(90), 0, 0))
    cyl('SpoonH', .016, .02, .40, (0, 0, .13), wd, 6, s); ball('SpoonB', .08, (0, 0, .38), wd, s, (1, .35, 1.3), 8, 6); out['spoon'] = s
    if lid:
        l = empty('Lid', (.07, 0, -.10), d.arm['L'][1], (0, rad(90), 0)); m = mat('LidM', '#c6ccd8', rough=.3, metal=.35, floor=.12); loft('LidD', [(0, .22, .22), (.02, .21, .21), (.05, .1, .1)], m, l, seg=12); ball('LidK', .03, (0, 0, .07), dk, l, seg=8, ring=6); out['lid'] = l
    return out

def tears(F, eyes, windows, col='#6fd8ff', rate=2.2, life=6.5, g=6.5):
    """Fountains of tears. eyes(f, s) -> world point; windows = [(f0, f1, vx, vy, vz)] emission spans (m/s, x is mirrored per eye); drops die at the end of their span."""
    m = mat('Tear', col, rough=.12, spec=.8, floor=.45); R_ = random.Random(6); n = 0
    for f0, f1, vx, vy, vz in windows:
        for i in range(int((f1 - f0) * rate)):
            b = f0 + i / rate
            for s in (1, -1):
                p0 = V(eyes(int(b), s)); v = V((s * vx * R_.uniform(.75, 1.2), vy * R_.uniform(.7, 1.3), vz * R_.uniform(.85, 1.15))); o = ball(f'Tear{n}', R_.uniform(.022, .038), p0, m, None, (.8, .8, 1.35), ico=True); n += 1
                a, z = math.ceil(b), min(f1 + 1, math.ceil(b + life)); LP.LINEAR.add(o.name)
                for f in range(a, z + 1):
                    q = (f - b) / 12; o.location = p0 + v * q + V((0, 0, -g * q * q)); o.keyframe_insert('location', frame=f)
                show([o], a, z, F)
def game_side(y=-2.42):
    """The game world seen from inside, looking back at the floating TV window. Returns (all objects, moon pivot, moon pupils, island)."""
    x0, x1, z0, z1 = HOLE; o = bands('Gm', y, -7, 7, -2.6, 5.2, HOLE, .75); e = empty('GmE'); tk = mat('TVk', '#17181d', rough=.35, spec=.5)
    for i, (sx, sz, x, z) in enumerate([(1.60, .07, 0, z1 + .035), (1.60, .07, 0, z0 - .035), (.07, .96, x0 - .035, 1.13), (.07, .96, x1 + .035, 1.13)]): bv(box(f'GmF{i}', (sx, .36, sz), (x, -2.60, z), tk, e), .014)
    for i, (sx, sz, x, z) in enumerate([(1.44, .014, 0, z1 - .002), (1.44, .014, 0, z0 + .002), (.014, .82, x0 + .002, 1.13), (.014, .82, x1 - .002, 1.13)]): box(f'GmL{i}', (sx, .02, sz), (x, -2.785, z), glow('GmGold', '#ffd75a', 2.5), e)
    m = game_moon('GmM', (-.62, -2.56, 2.30), .46, 0, e); pu = []
    for s in (1, -1): b = empty(f'GmPu{s}', (s * .34 * .46, -.40 * .46, .19 * .46), m); ball(f'GmPuB{s}', .055 * .46, (0, 0, 0), glow('GmPuM', '#fff0be', 1.4), b, (1, .4, 1), 8, 6); pu.append(b)
    for i, (x, z, s) in enumerate(((.60, 1.92, .62), (.94, 1.72, .44), (-1.06, 1.78, .5))): p = pillar(f'GmP{i}', (x, -2.52 - .02 * i, z), s, e); p.scale = (s, s * .35, s)
    f = mat('GFog', '#9a5ac8', floor=.5); R_ = random.Random(2)
    for j in range(22): ball(f'GmFo{j}', R_.uniform(.22, .4), (-1.5 + 3 * j / 21, R_.uniform(-3.2, -2.75), R_.uniform(-.25, .12)), f, e, (1.4, 1, .7), ico=True)
    i = island('GmI', e, .62); i.location = (.36, -3.25, .42); return o + kids(e), m, pu, i
def bits(n=26, seed=3):
    r = random.Random(seed); return [(box(f'Bit{i}', (r.uniform(.018, .045),) * 3, (0, 0, -5), glow('Bit' + 'ab'[i % 2], ['#ffd75a', '#ff9a34'][i % 2], 2.2)), r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(0, 1)) for i in range(n)]
