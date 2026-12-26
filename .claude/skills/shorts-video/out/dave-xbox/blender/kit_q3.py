"""q3 kit (shots 07, 08, 09): table dressing, turf hat, beetle pad, crab remote, gutted clock, singing teeth, phone."""
import math, random, bpy
import world as W
from world import *

def K(o, f, loc=None, rot=None, sc=None, hide=None):
    """Set and key what is given (rot in degrees)."""
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if rot is not None: o.rotation_euler = [rad(x) for x in rot]; o.keyframe_insert('rotation_euler', frame=f)
    if sc is not None: o.scale = (sc,) * 3 if isinstance(sc, (int, float)) else sc; o.keyframe_insert('scale', frame=f)
    if hide is not None: o.hide_render = hide; o.keyframe_insert('hide_render', frame=f)

def tree(o):
    out = [o]
    for c in o.children: out += tree(c)
    return out

def back(x, s=1.7):
    """0..1 with overshoot."""
    x = max(0, min(1, x)) - 1; return x * x * ((s + 1) * x + s) + 1

def strength(m, f, v):
    n = next(n for n in m.node_tree.nodes if n.type == 'EMISSION'); n.inputs['Strength'].default_value = v; n.inputs['Strength'].keyframe_insert('default_value', frame=f)

def hide_tv():
    for o in bpy.data.objects:
        if o.name.startswith(('TV', 'Stand', 'Con', 'Router')): o.hide_render = True

def table_top(gone=2):
    """Pizza with two slices gone + the can, as in the contract."""
    z, _ = pizza(open_=172, slices=8 - gone); z.location = (-.2, -.06, .43); z.rotation_euler = (0, 0, rad(186))
    cyl('Can', .045, .045, .15, (.42, -.05, .505), mat('CanR', '#19b8c9', rough=.3, metal=.3), 10); cyl('CanT', .038, .038, .005, (.42, -.05, .582), mat('CanS', '#d5d8e0', rough=.3), 10); return z

def dusk():
    """Afterglow for shots 7 and 8."""
    L = lights('evening'); L['sun'].data.energy *= .4; L['fill'].data.energy *= 1.5; return L

def turf_hat(d):
    """What is left of Gary's lawn on Dave's head: sod, blades, one little eye and a worm. Returns (pivot, eye, worm joints)."""
    r = d.head_r; e = empty('Turf', (0, -.02, 1.98 * r), d.head, (rad(4), rad(-7), 0)); e.scale = (1 / .9, 1 / .92, 1 / 1.34); g = mat('LawnG', '#6fae35', LP.pix_noise('og', 16, .75, 1), 1.5); b = mat('Blade', '#8fd044'); R = random.Random(4)
    loft('TurfD', [(-.07, .13, .13), (-.02, .20, .19), (.02, .205, .195)], mat('Dirt', '#6a4028', LP.pix_noise('dn', 8, .7, 1), 8), e, seg=9); loft('TurfG', [(.015, .215, .205), (.05, .20, .19), (.065, .1, .1)], g, e, seg=9)
    for i in range(46):
        a = R.uniform(0, 6.28); q = .19 * math.sqrt(R.random()); cyl(f'TBl{i}', .016, .001, R.uniform(.10, .19), (q * math.cos(a), q * math.sin(a), .045), b if i % 3 else g, 4, e, (R.uniform(-.45, .45), R.uniform(-.45, .45), 0), base=True)
    for i, (a, l) in enumerate([(-100, .09), (-60, .06), (-150, .07), (10, .08), (190, .08)]): cyl(f'TRoot{i}', .012, .002, l, (.17 * math.cos(rad(a)), .17 * math.sin(rad(a)), -.03), mat('Dirt', '#6a4028'), 4, e, (math.pi, 0, 0), base=True)
    ball('TurfE', .062, (-.05, -.175, .035), mat('EyeW', '#fbf7ea', floor=.25), e, seg=10, ring=7); ey = empty('TurfEp', (-.05, -.175, .035), e); ball('TurfP', .03, (0, -.058, 0), mat('Ink', '#2a1210'), ey, (1, .45, 1), 8, 6)
    J = []; p = e; pk = mat('Worm', '#f08a94', rough=.4, spec=.4)
    for i in range(6): j = empty(f'Worm{i}', (.10, -.13, .04) if i == 0 else (0, 0, .032), p); ball(f'WormM{i}', .019 - .0012 * i, (0, 0, .016), pk, j, (1, 1, 1.25), 7, 5); J.append(j); p = j
    for k, (u, v) in enumerate([(-30, -12), (33, 2), (12, -52)]): d.decal(f'mud{k}', u, v, .07, .05, mat('Dirt', '#6a4028'), seg=6, out=.002, depth=.006)
    return e, ey, J

def beetle(p):
    """Four little jointed legs under a pad (grow with scale). Returns [(hip, knee, sign)]."""
    k = mat('LegK', '#121318', rough=.3, spec=.6); out = []
    for i, (x, y) in enumerate([(-.06, -.025), (.06, -.025), (-.06, .035), (.06, .035)]):
        h = empty(f'BLeg{i}', (x, y, -.02), p, (0, 0, 0)); cyl(f'BLegA{i}', .011, .008, .06, (0, 0, 0), k, 5, h, (math.pi, 0, 0), base=True)
        n = empty(f'BKnee{i}', (0, 0, -.06), h); cyl(f'BLegB{i}', .008, .003, .055, (0, 0, 0), k, 5, n, (math.pi, 0, 0), base=True); ball(f'BKn{i}', .011, (0, 0, 0), k, n, seg=6, ring=4); ball(f'BToe{i}', .010, (0, -.004, -.055), mat('LegT', '#ff7a4a'), n, seg=6, ring=4); out.append((h, n, 1 if x > 0 else -1))
    return out

def rod(name, r, m, seg=6):
    """Unit stick along +Z from its pivot; aim it with span()."""
    return cyl(name, r, r, 1.0, (0, 0, 0), m, seg, base=True)

def span(o, f, a, b, hide=None):
    """Lay a unit stick / spring from world point a to b on frame f."""
    a, b = V(a), V(b); d = b - a; o.rotation_mode = 'QUATERNION'; q = d.to_track_quat('Z', 'Y')
    if o.rotation_quaternion.dot(q) < 0: q = -q
    o.location = a; o.rotation_quaternion = q; o.scale = (1, 1, max(.001, d.length))
    for k in ('location', 'rotation_quaternion', 'scale'): o.keyframe_insert(k, frame=f)
    if hide is not None: o.hide_render = hide; o.keyframe_insert('hide_render', frame=f)

def spring(name, r=.03, turns=7, w=.006, m=None):
    """Coil of unit length along +Z (stretch it with span())."""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = w; cu.bevel_resolution = 0; sp = cu.splines.new('POLY'); n = turns * 8; sp.points.add(n)
    for i in range(n + 1): a = i * math.pi / 4; q = r * min(1, i / 4, (n - i) / 4 + .2); sp.points[i].co = (q * math.cos(a), q * math.sin(a), i / n, 1)
    o = bpy.data.objects.new(name, cu); T.link(o); cu.materials.append(m or mat('Steel', '#c9ccd6', rough=.3, metal=.5)); return o

def gear(name, r=.05, n=8, m=None, d=.014):
    pts = []
    for i in range(n * 4): a = 2 * math.pi * i / (n * 4); q = r if i % 4 in (0, 1) else r * .76; pts.append((q * math.cos(a), q * math.sin(a)))
    N = len(pts); o = poly(name, [(x, y, z) for z in (-d / 2, d / 2) for x, y in pts], [tuple(range(N))[::-1], tuple(range(N, 2 * N))] + [(i, (i + 1) % N, N + (i + 1) % N, N + i) for i in range(N)], m or mat('Brass', '#ffcf4a', rough=.3, metal=.4))
    cyl(name + '_h', r * .3, r * .3, d * 1.6, (0, 0, 0), mat('Ink', '#2a1210', floor=.05), 7, o); return o

def throw(o, f, f0, p0, v, spin=(300, 200, 0), g=7.0, floor=None, size=1.0, end=999):
    """Ballistic bit born on frame f0 (hidden before)."""
    t = (f - f0) / 12
    if t < 0 or f >= end: K(o, f, p0, hide=True); return
    p = V(p0) + V(v) * t + V((0, 0, -g / 2 * t * t)); 
    if floor is not None and p.z < floor: p.z = floor
    K(o, f, p, [s * t for s in spin], size * min(1, .4 + t * 6), hide=False)

def crab_remote():
    """The TV remote as a crab: base shell + lid on a back hinge, meat and board inside, 6 legs, 2 claws, stalk eyes. Long axis X, opens to -Y."""
    e = empty('Crab'); k = mat('RemK', '#2a2b33', rough=.45, spec=.4); kn = mat('CrabKn', '#e2502e', rough=.4, spec=.4); meat = mat('Meat', '#f08a84', rough=.3, spec=.5); pcb = mat('Pcb', '#1f9a5a', LP.pix_noise('pcb', 8, .6, 1), 14)
    bv(box('CrBase', (.40, .13, .035), (0, 0, 0), k, e), .01); box('CrIn', (.36, .10, .006), (0, 0, .018), pcb, e)
    R = random.Random(8)
    for i in range(15): ball(f'CrM{i}', R.uniform(.014, .026), (R.uniform(-.165, .165), R.uniform(-.045, .045), .022), meat, e, ico=True, scale=(1.3, 1, .8))
    lid = empty('CrLid', (0, .062, .020), e); bv(box('CrLidM', (.40, .13, .03), (0, -.062, .016), k, lid), .01); box('CrLidI', (.36, .10, .004), (0, -.062, -.0005), meat, lid)
    for i in range(12): box(f'CrK{i}', (.024, .020, .012), (-.13 + .035 * (i // 2), -.085 + .042 * (i % 2), .034), mat('RemG', '#b9bccb') if i % 5 else mat('RemK2', '#3aa0ff'), lid)
    box('CrPw', (.03, .03, .014), (.145, -.062, .034), mat('RemR', '#ff3b30'), lid)
    legs = []
    for i in range(6):
        s_ = 1 if i < 3 else -1; x = (-.10, 0, .10)[i % 3]                     # legs along the long edges
        h = empty(f'CrL{i}', (x, -.055 * s_, -.012), e); cyl(f'CrLa{i}', .013, .009, .085, (0, 0, 0), k, 5, h, (math.pi, 0, 0), base=True); n = empty(f'CrN{i}', (0, 0, -.085), h); ball(f'CrNb{i}', .014, (0, 0, 0), kn, n, seg=6, ring=4); cyl(f'CrLb{i}', .009, .002, .09, (0, 0, 0), kn, 5, n, (math.pi, 0, 0), base=True); legs.append((h, n, s_, i))
    claws = []
    for s_ in (1, -1):
        h = empty(f'CrC{s_}', (s_ * .165, -.06, 0), e); cyl(f'CrCa{s_}', .014, .012, .09, (0, 0, 0), k, 5, h, (rad(90), 0, 0), base=True); w = empty(f'CrW{s_}', (0, -.09, 0), h); ball(f'CrWp{s_}', .032, (0, -.02, 0), kn, w, (1, 1.2, .7), 7, 5)
        a = empty(f'CrPa{s_}', (.012, -.045, 0), w); cyl(f'CrPam{s_}', .016, .002, .07, (0, 0, 0), kn, 4, a, (rad(90), 0, 0), base=True); b = empty(f'CrPb{s_}', (-.012, -.045, 0), w); cyl(f'CrPbm{s_}', .016, .002, .07, (0, 0, 0), kn, 4, b, (rad(90), 0, 0), base=True); claws.append((h, a, b, s_))
    eyes = []
    for s_ in (1, -1):
        h = empty(f'CrS{s_}', (s_ * .05, -.066, .0), e); cyl(f'CrSm{s_}', .008, .007, .075, (0, 0, 0), kn, 5, h, base=True); g = empty(f'CrG{s_}', (0, 0, .09), h); ball(f'CrE{s_}', .027, (0, 0, 0), mat('EyeW', '#fbf7ea', floor=.25), g, seg=9, ring=7); ball(f'CrP{s_}', .012, (0, -.024, 0), mat('Ink', '#2a1210'), g, (1, .5, 1), 7, 5); eyes.append((h, g, s_))
    return dict(root=e, lid=lid, legs=legs, claws=claws, eyes=eyes)

def crab_pose(C, f, open_, panic, limp=0):
    """open_ = lid degrees, panic 0..1 = thrashing, limp 0..1 = dead."""
    t = f * 1.9; K(C['lid'], f, rot=(-open_, 0, 0))
    for h, n, s_, i in C['legs']:
        w = math.sin(t + i * 1.3) * panic; sp = (-18, 0, 18)[i % 3]
        K(h, f, rot=(s_ * (-62 + 26 * w) * (1 - limp) + s_ * -10 * limp, -sp * (1 - .5 * limp), 0)); K(n, f, rot=(s_ * (58 + 24 * w) * (1 - limp) + s_ * 12 * limp, 0, 0))
    for h, a, b, s_ in C['claws']:
        w = math.sin(t * 1.1 + s_) * panic; o_ = 14 + 16 * abs(math.sin(t * 1.4 + s_)) * panic
        K(h, f, rot=(-38 + 26 * w + 95 * limp, 0, s_ * (24 + 16 * w))); K(a, f, rot=(0, 0, o_)); K(b, f, rot=(0, 0, -o_))
    for h, g, s_ in C['eyes']: K(h, f, rot=(18 + 10 * math.sin(t + s_) * panic + 60 * limp, s_ * (14 + 10 * panic), 0)); K(g, f, rot=(-20 * (1 - limp), 0, 40 * math.sin(t * 1.3) * panic), sc=1 + .25 * panic)

def clock_scar():
    """What the clock leaves on the wall: a paler round patch with a dark hole, plaster crumbs' edge, an empty hook."""
    c = V((CLOCK.x, 1.992, CLOCK.z)); cyl('ScarA', .235, .235, .012, c, mat('ScarA', '#5f8a54'), 14, rot=(rad(90), 0, 0)); cyl('ScarB', .215, .215, .016, c, mat('ScarB', '#86ab6c'), 14, rot=(rad(90), 0, 0))
    k = mat('Ink', '#2a1210', floor=.05); cyl('HookA', .009, .009, .06, c + V((0, -.03, .10)), mat('Brass', '#ffcf4a', rough=.3, metal=.4), 6, rot=(rad(90), 0, 0)); cyl('HookB', .009, .009, .04, c + V((0, -.058, .118)), mat('Brass', '#ffcf4a', rough=.3, metal=.4), 6); return c

def human_teeth(fd):
    """Gums and big square human teeth in the fish's mouth, plus two eyes. Returns the eye pivots."""
    tooth = mat('Tooth', '#f7f2df', floor=.3); gum = mat('Gum', '#e0606a', rough=.35, spec=.5)
    U = [(-.158, y, 90) for y in (-.030, -.010, .010, .030)] + [(-.142 + .021 * i, s_ * .043, 0) for i in range(5) for s_ in (1, -1)]
    for i, (x, y, a) in enumerate(U):
        sz = (.019, .010, .034); q = (0, 0, rad(a)); bv(box(f'FTu{i}', sz, (x, y, -.052), tooth, fd['head'], q), .003); bv(box(f'FTl{i}', (.018, .010, .027), (x + .05, y * .97, .022), tooth, fd['jaw'], q), .003)
    box('FGu', (.125, .094, .016), (-.098, 0, -.034), gum, fd['head']); box('FGl', (.125, .092, .014), (-.052, 0, .006), gum, fd['jaw'])
    ball('FTong', .03, (-.045, 0, .018), mat('Tongue', '#d8505a', rough=.3, spec=.5), fd['jaw'], (1.7, .85, .5), 8, 5)
    lid = []
    for s_ in (-1, 1):                                    # an eye on each cheek, each with a lid (last child, scale 0 = open)
        e = empty(f'FEye{s_}', (-.085, s_ * .052, .036), fd['head']); ball(f'FEw{s_}', .031, (0, 0, 0), mat('EyeW', '#fbf7ea'), e, seg=9, ring=7); ball(f'FEp{s_}', .014, (-.017, s_ * .021, .002), mat('Ink', '#2a1210'), e, seg=6, ring=5)
        ball(f'FLidm{s_}', .037, (0, 0, .004), mat('FLid', '#3f6e32'), e, (1, 1, .95), 8, 6); lid.append(e)
    return lid

def note(name, col):
    """Low-poly music note, faces -Y, ~0.12 high."""
    e = empty(name); m = glow('Note' + col, col, 1.5); ball(name + 'h', .024, (0, 0, 0), m, e, (1.35, .7, .95), 8, 5); box(name + 's', (.009, .012, .10), (.026, 0, .05), m, e); box(name + 'f', (.045, .012, .02), (.046, 0, .088), m, e, (0, rad(28), 0)); return e

def dead_fish(fd):
    """Shot 9 on: batteries out, hanging slack, jaw open."""
    fd['root'].rotation_euler = (0, rad(9), 0); fd['head'].rotation_euler = (0, rad(-24), rad(14)); fd['jaw'].rotation_euler = (0, rad(-48), 0); fd['tail'].rotation_euler = (0, rad(28), rad(-6))

def call_face(p):
    """Tiny flat Mom on the ringing phone's screen (faces -Y). Returns its pivot."""
    e = empty('Call', (0, -.012, .018), p); h = mat('CallHair', '#8c3a22', floor=.5); sk = mat('CallSkin', '#f0b088', floor=.12); pk = mat('CallGl', '#ff2f78', floor=.7); R_ = (rad(90), 0, 0)
    for i in range(9): a = rad(-20 + 27.5 * i); cyl(f'CaH{i}', .013, .013, .002, (.026 * math.cos(a), 0, .008 + .026 * math.sin(a)), h, 7, e, R_)
    cyl('CaF', .025, .025, .003, (0, -.001, 0), sk, 10, e, R_)
    for s_ in (1, -1): cyl(f'CaG{s_}', .010, .010, .002, (s_ * .011, -.003, .004), pk, 6, e, R_); cyl(f'CaE{s_}', .006, .006, .002, (s_ * .011, -.0045, .004), mat('EyeW', '#fbf7ea'), 6, e, R_); cyl(f'CaP{s_}', .0025, .0025, .002, (s_ * .011, -.006, .004), mat('Ink', '#2a1210'), 5, e, R_)
    box('CaM', (.022, .002, .007), (0, -.003, -.013), mat('Tooth', '#f7f2df', floor=.3), e)
    for s_, c in ((1, '#ff3b30'), (-1, '#3ddc5c')): cyl(f'CaB{s_}', .011, .011, .003, (s_ * .026, .001, -.078), glow('CaB' + c, c, 1.6), 10, e, R_)
    return e
