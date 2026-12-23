"""Quarter 4 kit (shots 13-15): arm solver, quarter coin, line riders' floats, gulls, gift bow, gleam, bait boat."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Euler
import world as W, toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
rad = math.radians; M = B.mat; sm = W.sm

def fcurve_linear(o): W.H.setdefault('linear', []).append(o)
def arm(c, side, target, pole=(0, 0, -1), grip=.88):
    """Put the hand centre of c on a world point (elbow bends toward pole). Sets shoulder + elbow; key afterwards with c.key(f)."""
    U = c.U; bpy.context.view_layer.update(); sh, el = c.sh[side], c.el[side]; PM = sh.parent.matrix_world; S = sh.matrix_world.translation.copy(); d = Vector(target) - S; a, b = .75 * U, grip * U; L_ = min(max(d.length, abs(a - b) + .02 * U), (a + b) * .999); u = d.normalized()
    e = math.pi - math.acos(max(-1, min(1, (a * a + b * b - L_ * L_) / (2 * a * b))))                       # elbow bend
    v = Vector((0, 0, -a)) + Euler((-e, 0, 0)).to_matrix() @ Vector((0, 0, -b)); v.normalize(); x = Vector((1, 0, 0)); w = v.cross(x)                   # local frame: v = to the hand, x = hinge axis
    p = Vector(pole); p = (p - u * p.dot(u)).normalized()                                                   # elbow goes to -w or +w side
    el_side = Vector((0, 0, -a)) - v * Vector((0, 0, -a)).dot(v); el_side = el_side.normalized() if el_side.length > 1e-5 else w
    X = u.cross(p).normalized(); src = Matrix((v, el_side, v.cross(el_side))).transposed(); dst = Matrix((u, p, u.cross(p))).transposed(); R = dst @ src.inverted()
    Rl = PM.to_3x3().normalized().inverted() @ R; sh.rotation_euler = Rl.to_euler('XYZ', sh.rotation_euler); el.rotation_euler = (-e, 0, 0); return (d.length <= (a + b))

def quarter(r=.15, name='Quarter'):
    """Big shiny silver quarter: '25' on both faces, reeded edge, round rim. Faces -Y."""
    e = B.empty(name); Sv, D, R_ = M('QuarS', '#d3e0f5', .28, .55, emit=.03), M('QuarD', '#4a5f8c', .4, .3), M('QuarR', '#f8fbff', .15, .8); T.cyl(name + 'c', r, r, r * .20, (0, 0, 0), Sv, seg=64, rot=(rad(90), 0, 0)).parent = e
    for sd in (-1, 1):
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=8, radius1=1, radius2=1, depth=1); bm.free()
        pts = [(math.cos(a) * r * .93, sd * r * .105, math.sin(a) * r * .93) for a in [k * math.tau / 48 for k in range(49)]]; W.sweep(name + 'r', pts, r * .055, R_, 8, e)
        t = BT.text(name + 't', '25', (0, sd * r * .10, -.02 * r), (90, 0, 0 if sd < 0 else 180), r * 1.12, D, e, extrude=r * .03)
        [setattr(T.sphere('qd', r * .035, (math.cos(a) * r * .78, sd * r * .10, math.sin(a) * r * .78), R_, (1, .5, 1), 8, 6), 'parent', e) for a in [k * math.tau / 20 for k in range(20)]]
    return e

def float_step(z, name='Step', r=.26, parent=None, c='#ff3f4a'):
    """A red-white fishing float on the line: the riders stand on it."""
    e = B.empty(name, (0, 0, z), parent); e.scale = (r, r, r * .62)
    for sg, m in ((1, M('BobR' + c, c, .2)), (-1, M('BobW', '#fffaf0', .15))):
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=1); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z * sg < -.01], context='VERTS'); T.mesh_obj(f'{name}{sg}', bm, m, smooth=True).parent = e
    T.cyl(name + 'b', 1.02, 1.02, .16, (0, 0, 0), M('BobB', '#2a2a48', .3), seg=40).parent = e; T.cyl(name + 'k', .14, .10, .5, (0, 0, 1.1), M('BobW', '#fffaf0', .15), seg=14).parent = e; return e

def step(p, sx, c='#ff3f4a', w=.78):
    """A rider's foot plank: sticks out from the line at p to side sx, top z = p.z, on a brace and a small float."""
    p = Vector(p); Wd = W.two('StepW', '#d99a56', '#b97a3c', 6, .7); B.rbox('Step', (w, .56, .06), p + Vector((sx * (w / 2 - .07), 0, -.03)), Wd, None, .02); B.rbox('StepE', (.05, .57, .07), p + Vector((sx * (w - .07), 0, -.03)), M('StepC' + c, c, .5), None, .02)
    W.sweep('Brace', [p + Vector((sx * (w - .20), 0, -.05)), p + Vector((0, 0, -.42))], .024, Wd, 8); f = float_step(0, 'Fl', .15, None, c); f.location = p + Vector((0, 0, -.40)); return f

def gull(name, F, path, s=1.0, per=7.0, ph=0.0):
    """White gull that really flaps. path(f) -> (x, y, z); it looks along its way. s = 1 -> 1.6 m wing span."""
    e = B.empty(name); e.scale = (s,) * 3; w, g, o = M('GullW', '#ffffff', .6), M('GullG', '#7f95b4', .6), M('GullB', '#ffb02e', .5)
    for r_, l, sc, m in ((.13, (0, 0, 0), (.8, 2.2, .8), w), (.10, (0, -.30, .06), (1, 1, 1), w), (.035, (0, -.42, .05), (1, 2.0, .8), o), (.09, (0, .30, .01), (.9, 1.6, .25), g)): T.sphere(name + 'p', r_, l, m, sc, 14, 10).parent = e
    wings = []
    for sd in (-1, 1):
        a = B.empty(f'{name}w{sd}', (sd * .07, -.03, .05), e); b = B.empty(f'{name}v{sd}', (sd * .38, 0, 0), a); q = T.tri_obj(f'{name}wa{sd}', [(0, -.14, 0), (sd * .40, -.17, 0), (sd * .40, .07, 0), (0, .15, 0)], [(0, 1, 2, 3)], w, a, solid=.025); q = T.tri_obj(f'{name}wb{sd}', [(0, -.17, 0), (sd * .45, .02, 0), (sd * .40, .08, 0), (0, .07, 0)], [(0, 1, 2, 3)], g, b, solid=.02); wings.append((sd, a, b))
    for f in range(-1, F + 5):
        p = Vector(path(f)); d = Vector(path(f + 1)) - p; k = math.sin((f / per + ph) * math.tau); W.fkey(e, f, location=p, rotation_euler=(max(-.6, min(.6, -math.atan2(d.z, math.hypot(d.x, d.y)))) * .5, 0, math.atan2(d.x, -d.y)))
        for sd, a, b in wings: W.fkey(a, f, rotation_euler=(0, -sd * (.15 + .55 * k), 0)); W.fkey(b, f, rotation_euler=(0, sd * (.25 - .35 * math.cos((f / per + ph) * math.tau)), 0))
    return e

def gift_bow(loc, s, parent=None, rot=(0, 0, 0), c='#ffd21f'):
    """Yellow present bow, s = half width: 'brand new'. Faces -Y."""
    e = B.empty('GiftBow', loc, parent, [rad(a) for a in rot]); m = M('Ribbon' + c, c, .35)
    for sd in (-1, 1):
        pts = [Vector((sd * (.12 + .80 * math.sin(a) ** 1.0), 0, .34 * math.sin(2 * a) + .16)) * s for a in [k * math.pi / 16 for k in range(17)]]; q = W.sweep('BowL', pts, .13 * s, m, 10, e); q.scale = (1, 1.7, 1)
        q = W.sweep('BowT', [Vector(p) * s for p in ((0, 0, 0), (sd * .22, -.04, -.45), (sd * .50, -.02, -.95))], [.12 * s, .14 * s, .15 * s], m, 8, e); q.scale = (1, .5, 1)
    T.sphere('BowK', .24 * s, (0, -.05 * s, .06 * s), m, (1, .9, 1), 18, 12).parent = e; return e

def gleam(name, loc, size, cam, f, life=7, parent=None):
    """A star of light that opens at f and closes again."""
    o = T.flare(name, size, loc, (1, .98, .88), 7.0, 1.0, cam); o.parent = parent
    for ff, k in ((f - life * .5, .001), (f, 1), (f + life * .35, .72), (f + life, .001)): W.fkey(o, ff, scale=(size * k,) * 3)
    return o

def bait_boat(h, off=14.0, L=84.0, tilt=(-6, -30), rz=66, sink=13.5):
    """Shiny new red boat, stuck on the hook where the 100 was. Returns root (child of h.root)."""
    b = W.boat('NewBoat', L, L * .43, L * .165, '#ff2e3c', '#d9122e', '#fff6e6', ('#f2b765', '#dd9a48'), (-.20, .08, .30), 28, True, False); b.parent = h.root; d = Vector((math.sin(rad(rz)), -math.cos(rad(rz)), 0)); b.location = h.tip + d * off + Vector((0, 0, -sink)); b.rotation_euler = (rad(tilt[0]), rad(tilt[1]), rad(rz)); return b
