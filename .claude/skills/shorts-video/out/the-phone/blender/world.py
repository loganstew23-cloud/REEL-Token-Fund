"""THE PHONE (MOTIVATION #4, realistic 3D): one building cut open, two identical flats, same evening, same 2 hours.
Top flat (z 3.55): he builds a robot. Bottom flat (z 0): he scrolls. x = left/right, y = away from the camera, metres.
import world as W; s = W.scene(); up = W.flat(1); down = W.flat(0); bot = W.robot(up, built=17); man = W.Stick('A'); man.key(f, pose)"""
import bpy, os, math, random, sys
from mathutils import Vector, Matrix
R = os.path.expanduser('~/.cache/ph'); WID, DEP, HGT, SLAB = 4.3, 3.6, 2.75, .62; FZ = {0: 0.0, 1: HGT + SLAB}
DOOR = (-2.0, -1.2, 2.05); CAL = {1: .27, 2: .24, 3: .19, 4: .145, 5: .118}   # door hole (x0, x1, top); calendar digits size by length
D = bpy.data; _m = {}
def link(o, p=None):
    bpy.context.scene.collection.objects.link(o)
    if p: o.parent = p
    return o
def scene(samples=64, pct=100, sky=.45, expo=0.0):
    bpy.ops.wm.read_factory_settings(use_empty=True); _m.clear(); import addon_utils; addon_utils.enable('cycles', default_set=True)
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.samples = samples; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces = 7; c.diffuse_bounces = 4; c.glossy_bounces = 3; c.sample_clamp_indirect = 4; c.caustics_reflective = c.caustics_refractive = False
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1080, 1920, pct
    s.view_settings.view_transform = 'AgX'
    try: s.view_settings.look = 'AgX - Medium High Contrast'
    except Exception as e: print(e)
    s.view_settings.exposure = expo; s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 94; s.render.fps = 24
    w = D.worlds.new('W'); s.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links
    tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); cr = N.new('ShaderNodeValToRGB'); mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = -.25, .4
    E = cr.color_ramp.elements; E[0].color = (.004, .008, .02, 1); E[1].color = (.006, .014, .045, 1); [setattr(E.new(x), 'color', (*c, 1)) for x, c in ((.383, (.008, .018, .05)), (.388, (.06, .12, .28)), (.6, (.02, .045, .13)))]
    L.new(tc.outputs['Generated'], sx.inputs[0]); L.new(sx.outputs[2], mr.inputs[0]); L.new(mr.outputs[0], cr.inputs[0]); L.new(cr.outputs[0], N['Background'].inputs[0]); N['Background'].inputs[1].default_value = sky
    cd = D.cameras.new('Cam'); cam = link(D.objects.new('Cam', cd)); s.camera = cam; cam.location = (0, -13.0, 4.45); cam.rotation_euler = (math.pi / 2, 0, 0)
    cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36; cd.lens = 36 * 13.0 / 4.55; cd.shift_y = (3.50 - 4.45) / 4.55; cd.clip_start = .1; cd.clip_end = 500
    return s
def mat(name, tex=None, rgb=(.8, .8, .8), size=1.0, rough=None, metal=0, tint=None, bump=1.0, emit=0, coat=0, sss=0):
    if name in _m: return _m[name]
    m = D.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N['Principled BSDF']; _m[name] = m
    p.inputs['Base Color'].default_value = (*rgb, 1); p.inputs['Roughness'].default_value = .5 if rough is None else rough; p.inputs['Metallic'].default_value = metal
    p.inputs['Coat Weight'].default_value = coat; p.inputs['Coat Roughness'].default_value = .25
    if sss: p.inputs['Subsurface Weight'].default_value = sss; p.inputs['Subsurface Radius'].default_value = (.03, .02, .015); p.inputs['Subsurface Scale'].default_value = 1
    if emit: p.inputs['Emission Color'].default_value = (*rgb, 1); p.inputs['Emission Strength'].default_value = emit
    if tex:
        tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / size,) * 3; L.new(tc.outputs['Object'], mp.inputs[0])
        def img(k, nc):
            n = N.new('ShaderNodeTexImage'); n.image = D.images.load(f'{R}/tex/{tex}_{k}.jpg', check_existing=True); n.projection = 'BOX'; n.projection_blend = .15
            if nc: n.image.colorspace_settings.name = 'Non-Color'
            L.new(mp.outputs[0], n.inputs[0]); return n.outputs[0]
        c = img('diff', 0)
        if tint:
            x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs['Factor'].default_value = 1; x.inputs[7].default_value = (*tint, 1); L.new(c, x.inputs[6]); c = x.outputs[2]
        L.new(c, p.inputs['Base Color']); nm = N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = bump; L.new(img('nor', 1), nm.inputs['Color']); L.new(nm.outputs[0], p.inputs['Normal'])
        if rough is None: L.new(img('rough', 1), p.inputs['Roughness'])
    return m
def mesh(name, vs, fs, m, p=None, smooth=False, bevel=0):
    me = D.meshes.new(name); me.from_pydata(vs, [], fs); me.update(); o = link(D.objects.new(name, me), p); o.data.materials.append(m)
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 2; b.limit_method = 'ANGLE'
    return o
def box(name, a, b, m, p=None, bevel=.004):
    v = [(x, y, z) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]
    return mesh(name, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, p, bevel=bevel)
def mono(m, tint=(.72, .84, 1.12)):
    """Take the colour out of a photo-scanned material and push it to cool grey (palette: black, navy, white)."""
    p = m.node_tree.nodes.get('Principled BSDF')
    if not p or m.get('mono'): return
    m['mono'] = 1; N, L = m.node_tree.nodes, m.node_tree.links; i = p.inputs['Base Color']; h = N.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = 0; h.inputs['Color'].default_value = i.default_value
    if i.links: L.new(i.links[0].from_socket, h.inputs['Color'])
    x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs['Factor'].default_value = 1; x.inputs[7].default_value = (*tint, 1); L.new(h.outputs[0], x.inputs[6]); L.new(x.outputs[2], i)
def blueprint(name='blueprint', minor=.1, major=.5, base=(.009, .036, .15)):
    """Navy wall paint with a printed white grid (object space, metres)."""
    if name in _m: return _m[name]
    m = mat(name, 'beige_wall_002', size=2.2, bump=.45, rough=.6); N, L = m.node_tree.nodes, m.node_tree.links; p = N['Principled BSDF']; tc = N.new('ShaderNodeTexCoord'); ge = N.new('ShaderNodeNewGeometry'); a, b = N.new('ShaderNodeSeparateXYZ'), N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], a.inputs[0]); L.new(ge.outputs['True Normal'], b.inputs[0])
    def M(op, x, y=None):
        n = N.new('ShaderNodeMath'); n.operation = op
        for k, v in enumerate((x, y)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[k].default_value = v
            else: L.new(v, n.inputs[k])
        return n.outputs[0]
    tot = 0
    for st, w, amt in ((minor, .0018, .16), (major, .004, .5)):
        for k in range(3): d = M('ABSOLUTE', M('SUBTRACT', M('FRACT', M('ADD', M('DIVIDE', a.outputs[k], st), 100.5)), .5)); on = M('MULTIPLY', M('LESS_THAN', d, w / st), M('LESS_THAN', M('ABSOLUTE', b.outputs[k]), .5)); tot = M('MAXIMUM', tot, M('MULTIPLY', on, amt))
    x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[6].default_value = (*base, 1); x.inputs[7].default_value = (.55, .75, 1, 1); L.new(tot, x.inputs['Factor']); L.new(x.outputs[2], p.inputs['Base Color']); return m
def line(pts, r=.0035, emit=1.6, p=None, name='line'):
    """White blueprint line: on a wall, or hanging in the air for a part that is not built yet."""
    c = D.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; sp = c.splines.new('POLY'); sp.points.add(len(pts) - 1); [setattr(sp.points[k], 'co', (*q, 1)) for k, q in enumerate(pts)]; c.materials.append(mat(f'line{emit}', rgb=(.55, .78, 1), emit=emit)); return link(D.objects.new(name, c), p)
def drawing(p, x=-.52, z=.62, k=.76):
    """The robot plan on the wall: front view, side view, measure lines with numbers."""
    y = DEP - .006; ln = lambda q, r=.003: line([(x + a * k, y, z + b * k) for a, b in q], r, .8, p)
    for q in PARTS:
        c, E = _edges(q)
        for l in E: ln([(v.x, v.z) for v in l], .0024)
        if q[4] >= 0:
            for l in E: ln([(.95 + v.y, v.z) for v in l], .0024)
    ln([(-.55, 0), (-.55, 1.85)]); [ln([(-.6, b), (-.5, b)]) for b in (0, 1.85)]; ln([(-.36, 1.98), (.36, 1.98)]); [ln([(a, 1.94), (a, 2.02)]) for a in (-.36, .36)]; ln([(-.6, 0), (1.25, 0)], .002)
    ln([(.06 * math.cos(t / 4) * 1.6, 1.345 + .06 * 1.6 * math.sin(t / 4)) for t in range(27)]); ln([(.09, 1.4), (.45, 1.7), (.62, 1.7)], .002)
    for t, a, b in ((185, -.68, .95), (72, 0, 2.07), (24, .7, 1.7)): number(t, (x + a * k, y, z + b * k), .07, mat('line0.8'), p)
def model(i, loc, rot=0, size=None, axis=0, p=None, tilt=(0, 0)):
    """Poly Haven model standing on loc (bottom centre); size = metres along axis (None = true size). Returns its handle (an empty)."""
    old = set(D.objects); bpy.ops.import_scene.gltf(filepath=f'{R}/{i}/{i}.gltf'); new = [o for o in D.objects if o not in old]; bpy.context.view_layer.update()
    P = [o.matrix_world @ Vector(c) for o in new if o.type == 'MESH' for c in o.bound_box]; lo, hi = [Vector([f(q[k] for q in P) for k in range(3)]) for f in (min, max)]
    [mono(q.material) for o in new if o.type == 'MESH' for q in o.material_slots if q.material]
    k = size / (hi - lo)[axis] if size else 1; e = link(D.objects.new(i, None), p); q = link(D.objects.new(i + '_c', None), e); q.location = (-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)
    for o in new:
        if o.parent is None: o.parent = q
    e.location = loc; e.scale = (k,) * 3; e.rotation_euler = (tilt[0], tilt[1], rot); return e
def lamp(name, loc, energy, rgb, size=.1, kind='POINT', p=None, look=None, spot=None):
    l = D.lights.new(name, kind); l.energy = energy; l.color = rgb; o = link(D.objects.new(name, l), p); o.location = loc
    if kind == 'AREA': l.size = size
    else: l.shadow_soft_size = size
    if spot: l.spot_size = math.radians(spot); l.spot_blend = .6
    if look: o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o
def number(n, loc, size, m, p=None):
    c = D.curves.new('num', 'FONT'); c.body = str(n); c.size = size; c.align_x = c.align_y = 'CENTER'; c.extrude = .0005; o = link(D.objects.new('num', c), p); o.location = loc; o.rotation_euler = (math.pi / 2, 0, 0); c.materials.append(m); return o
def flat(i, day=100, wallmat=None, floormat=None):
    """Empty room shell with a sea window, radiator, skirting and the day calendar. i: 1 = top, 0 = bottom. Children use room coordinates (floor z = 0)."""
    r = link(D.objects.new(f'flat{i}', None)); r.location.z = FZ[i]; w, d, h = WID / 2, DEP, HGT; T = .14
    wall = wallmat or blueprint() if i or wallmat else mat('wall0', 'grey_plaster_03', size=2.2, tint=(.085, .12, .20), bump=.7); con = mat('slab', 'concrete_wall_006', size=2.5, tint=(.05, .06, .085)); wh = mat(f'paint{i}', rgb=(.10, .16, .30) if i else (.07, .08, .11), rough=.45)
    fl = floormat or blueprint() if i or floormat else mat('floor0', 'dark_wood', size=2.0, tint=(.15, .235, .42))
    x0, x1, z0, z1 = .60, 1.62, .95, 2.2; da, db, dz = DOOR
    box('floor', (-w - .5, 0, -.02), (w + .5, d, 0), fl, r, 0); box('slab', (-w - .5, 0, -SLAB), (w + .5, d + .3, -.02), con, r); box('ceil', (-w - .5, .0, h), (w + .5, d + .3, h + .02), mat(f'ceil{i}', 'beige_wall_002', size=3, tint=(.03, .06, .15) if i else (.03, .035, .05), bump=.3), r, 0)
    if i: box('roof', (-w - .5, 0, h + .02), (w + .5, d + .3, h + .14), con, r)
    for a in (-1, 1): box('side', (min(a * w, a * (w + .5)), 0, 0), (max(a * w, a * (w + .5)), d, h), wall, r, 0)
    for a, b in (((-w, d, 0), (da, d + .2, h)), ((da, d, dz), (db, d + .2, h)), ((db, d, 0), (x0, d + .2, h)), ((x1, d, 0), (w, d + .2, h)), ((x0, d, 0), (x1, d + .2, z0)), ((x0, d, z1), (x1, d + .2, h))): box('back', a, b, wall, r, 0)
    for a, b in (((-w, d - .02, 0), (da - .07, d, .1)), ((db + .07, d - .02, 0), (w, d, .1)), ((da - .07, d - .03, 0), (da, d + .1, dz + .07)), ((db, d - .03, 0), (db + .07, d + .1, dz + .07)), ((da, d - .03, dz), (db, d + .1, dz + .07)), ((-w, 0, 0), (-w + .02, d, .1)), ((w - .02, 0, 0), (w, d, .1)), ((x0 - .06, d - .05, z0 - .05), (x1 + .06, d + .2, z0)), ((x0, d + .08, z1 - .06), (x1, d + .14, z1)), ((x0, d + .08, z0), (x1, d + .14, z0 + .06)),
                 ((x0, d + .08, z0), (x0 + .06, d + .14, z1)), ((x1 - .06, d + .08, z0), (x1, d + .14, z1)), (((x0 + x1) / 2 - .03, d + .08, z0), ((x0 + x1) / 2 + .03, d + .14, z1))): box('trim', a, b, wh, r, .006)
    for k in range(9): box('rad', (x0 + .02 + k * .11, d - .13, .16), (x0 + .11 + k * .11, d - .04, .72), wh, r, .02)
    box('cal', (1.74, d - .012, 1.62), (2.10, d, 2.04), mat('paper', rgb=(.62, .7, .84), rough=.8), r, 0); box('calbar', (1.74, d - .02, 1.99), (2.10, d, 2.07), mat('navy', rgb=(.01, .03, .11), rough=.5), r)
    r['num'] = number(day, (1.92, d - .014, 1.80), CAL.get(len(str(day)), .1), mat('ink', rgb=(.03, .03, .035), rough=.7), r).name; return r
# ---------------------------------------------------------------- the robot
def _parts():
    """(name, kind, z0, z1, x, y, (w, d) bottom, (w, d) top) in build order; kind B = tapered shell, J = round joint across x (r, length), N = upright post."""
    L = []
    for g in (1, -1): L += [('foot', 'B', 0, .08, .11 * g, -.05, (.13, .28), (.11, .22)), ('shin', 'B', .11, .49, .11 * g, 0, (.09, .11), (.135, .155)), ('knee', 'J', .525, .055, .11 * g, 0, .15, 0), ('thigh', 'B', .56, .89, .11 * g, 0, (.12, .13), (.16, .18))]
    L += [('hip', 'J', .925, .06, 0, 0, .36, 0), ('pelvis', 'B', .95, 1.05, 0, 0, (.22, .17), (.29, .19)), ('waist', 'N', 1.05, 1.17, 0, 0, .075, 0), ('torso', 'B', 1.17, 1.52, 0, 0, (.27, .2), (.47, .28))]
    for g in (1, -1): L += [('shoulder', 'J', 1.44, .075, .30 * g, 0, .13, 0), ('uarm', 'B', 1.15, 1.38, .315 * g, 0, (.085, .1), (.115, .13)), ('elbow', 'J', 1.115, .045, .315 * g, 0, .11, 0), ('farm', 'B', .83, 1.08, .315 * g, 0, (.075, .085), (.105, .115)), ('hand', 'B', .71, .81, .315 * g, 0, (.06, .05), (.08, .06))]
    return L + [('neck', 'N', 1.52, 1.6, 0, 0, .05, 0), ('head', 'B', 1.6, 1.85, 0, 0, (.17, .19), (.215, .23))]
PARTS = _parts()   # 0-7 legs, 8-11 hip to torso, 12-16 left-side arm (screen right), 17-21 other arm, 22 neck, 23 head
def _edges(q):
    n, k, a, b, x, y, u, v = q
    if k == 'B':
        c = [Vector((x + sx * w / 2, y + sy * d / 2, z)) for z, (w, d) in ((a, u), (b, v)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        return c, [[c[0], c[1], c[2], c[3], c[0]], [c[4], c[5], c[6], c[7], c[4]]] + [[c[i], c[i + 4]] for i in range(4)]
    T = [2 * math.pi * i / 24 for i in range(25)]
    if k == 'J': return None, [[Vector((x + g * u / 2, y + b * math.cos(t), a + b * math.sin(t))) for t in T] for g in (-1, 1)]
    return None, [[Vector((x + u * math.cos(t), y + u * math.sin(t), z)) for t in T] for z in (a, b)]
def robot(p, loc=(.25, 1.9, 0), rot=.22, built=17, awake=0):
    """Parts below index `built` are real metal, the rest hang in the air as blueprint lines. Returns {'root', 'real': {i: [objects]}, 'ghost': {i: [objects]}} (key hide_render / location to assemble on screen)."""
    e = link(D.objects.new('robot', None), p); e.location = loc; e.rotation_euler[2] = rot; out = {'root': e, 'real': {}, 'ghost': {}}
    sh = mat('shell', rgb=(.62, .66, .74), rough=.32, coat=.5); dk = mat('joint', rgb=(.035, .045, .07), rough=.35, metal=.9); gl = mat(f'eye{awake}', rgb=(.4, .72, 1), emit=.3 + 12 * awake)
    for i, q in enumerate(PARTS):
        n, k, a, b, x, y, u, v = q; c, E = _edges(q)
        out['ghost'][i] = [line(l, .0028, 2.0, e, 'ghost') for l in E] if i >= built else []
        if i >= built: out['real'][i] = []; continue
        if k == 'B':
            o = [mesh(n, c, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], sh, e, smooth=True)]; w = o[0].modifiers.new('b', 'BEVEL'); w.width = min(*u, b - a) * .24; w.segments = 5
            if n in ('shin', 'thigh', 'uarm', 'farm'):   # dark panel gap + bolts
                m = (a + b) / 2; t = (u[0] + v[0]) / 2; f = -(u[1] + v[1]) / 4 + y; o += [box('gap', (x - t * .28, f - .004, m - (b - a) * .28), (x + t * .28, f + .02, m + (b - a) * .28), dk, e, .006)] + [cylinder('bolt', (x + sx * t * .18, f - .009, m + sz * (b - a) * .2), (x + sx * t * .18, f, m + sz * (b - a) * .2), .006, sh, e) for sx in (-1, 1) for sz in (-1, 1)]
            if n == 'torso': o += [box('plate', (-.13, -.132, 1.24), (.13, -.09, 1.44), dk, e, .012), cylinder('core', (0, -.142, 1.345), (0, -.12, 1.345), .045, gl, e, 40)] + [box('vent', (-.1, -.139, 1.262 + z * .012), (.1, -.12, 1.267 + z * .012), sh, e, .001) for z in range(3)]
            if n == 'head': o += [box('visor', (-.083, -.118, 1.69), (.083, -.07, 1.775), dk, e, .014), box('eyes', (-.06, -.122, 1.727), (.06, -.115, 1.739), gl, e, .003)]
        elif k == 'J': o = [cylinder(n, (x - u / 2, y, a), (x + u / 2, y, a), b, dk, e, 36), cylinder(n, (x - u / 2 - .006, y, a), (x + u / 2 + .006, y, a), b * .5, sh, e, 30)]
        else: o = [cylinder(n, (x, y, a), (x, y, b), u, dk, e, 36)]
        out['real'][i] = o
    return out
def cylinder(name, a, b, r, m, p=None, seg=20):
    a, b = Vector(a), Vector(b); d = b - a; q = d.to_track_quat('Z', 'Y'); vs = [q @ Vector((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), 0)) + o for o in (a, b) for k in range(seg)]
    return mesh(name, vs, [(k, (k + 1) % seg, seg + (k + 1) % seg, seg + k) for k in range(seg)] + [tuple(range(seg))[::-1], tuple(range(seg, 2 * seg))], m, p, smooth=seg > 8)
# ---------------------------------------------------------------- the stick figure
class Stick:
    """Smooth pale figure, 1.74 m: no face, no clothes. pose = dict of points in room coordinates: hip, chest, head, lh, rh (hands), lf, rf (feet), optional le/re/lk/rk bend hints."""
    B = dict(spine=.047, lua=.036, lfa=.033, rua=.036, rfa=.033, lth=.041, lsh=.036, rth=.041, rsh=.036, neck=.036); UA, FA, TH, SH = .30, .29, .43, .43
    def __init__(s, name, p=None, k=1.0, rgb=(.78, .80, .84)):
        s.k = k; s.B = {a: b * k for a, b in s.B.items()}; s.UA, s.FA, s.TH, s.SH = (v * k for v in (s.UA, s.FA, s.TH, s.SH))
        s.m = mat(f'skin{rgb[0]}', rgb=rgb, rough=.42, sss=.25, coat=.15); s.p = p; s.o = {}
        for k, r in s.B.items(): s.o[k] = s.cap(name + k, r)
        me = D.meshes.new('head'); import bmesh; bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=.15 * s.k); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); s.o['head'] = link(D.objects.new(name + 'head', me), p); me.materials.append(s.m)
        for k in ('lhand', 'rhand', 'lfoot', 'rfoot'): o = link(D.objects.new(name + k, me.copy()), p); q = .30 if 'hand' in k else .30; o.scale = (q, q, q) if 'hand' in k else (.62, .33, .27); s.o[k] = o
    def cap(s, n, r):   # capsule along +Z; ends are two half balls, the middle stretches by shape key
        vs, fs, S = [], [], 20
        for e, rng in ((0, range(0, 9)), (1, range(8, 17))):
            for j in rng:
                a = math.pi * j / 16; vs += [(r * math.sin(a) * math.cos(2 * math.pi * k / S), r * math.sin(a) * math.sin(2 * math.pi * k / S), -r * math.cos(a)) for k in range(S)]
        for j in range(17): fs += [(j * S + k, j * S + (k + 1) % S, (j + 1) * S + (k + 1) % S, (j + 1) * S + k) for k in range(S)]
        o = mesh(n, vs, fs, s.m, s.p, smooth=True); o.shape_key_add(name='b'); K = o.shape_key_add(name='len'); K.slider_max = 2
        for i in range(9 * S, 18 * S): K.data[i].co.z += 1
        return o
    @staticmethod
    def ik(a, b, l1, l2, hint):
        a, b = Vector(a), Vector(b); d = b - a; n = min(d.length, (l1 + l2) * .999); u = d.normalized(); b = a + u * n; x = (l1 * l1 - l2 * l2 + n * n) / (2 * n); h = math.sqrt(max(0, l1 * l1 - x * x)); v = Vector(hint); v -= u * v.dot(u); return a + u * x + v.normalized() * h, b
    def key(s, f=None, **P):
        V = Vector; hip, ch, hd = V(P['hip']), V(P['chest']), V(P['head']); sd = V(P.get('side', (0, 1, 0))).normalized(); J = {}   # side = towards his left shoulder
        J['spine'] = (hip, ch); J['neck'] = (ch, hd)
        for q, a in (('l', 1), ('r', -1)):
            sh = ch + sd * a * .055 * s.k - (ch - hip).normalized() * .03 * s.k; hp = hip + sd * a * .05 * s.k
            e, h = s.ik(sh, P[q + 'h'], s.UA, s.FA, P.get(q + 'e', (0, 0, -1))); k, t = s.ik(hp, P[q + 'f'], s.TH, s.SH, P.get(q + 'k', (1, 0, .2)))
            J[q + 'ua'], J[q + 'fa'], J[q + 'th'], J[q + 'sh'] = (sh, e), (e, h), (hp, k), (k, t); s.o[q + 'hand'].location = h; o = s.o[q + 'foot']; w = V(P.get('face', (1, 0, 0))); o.location = t + w * .055 * s.k + V((0, 0, -.0)); o.rotation_euler = (0, P.get(q + 'toe', 0), math.atan2(w.y, w.x))
        for k, (a, b) in J.items():
            o = s.o[k]; o.location = a; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (b - a).to_track_quat('Z', 'Y'); K = o.data.shape_keys.key_blocks['len']; K.value = (b - a).length
            if f is not None: K.keyframe_insert('value', frame=f)
        s.o['head'].location = hd
        if f is not None:
            for o in s.o.values(): o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion' if o.rotation_mode == 'QUATERNION' else 'rotation_euler', frame=f)
        s.J = J; return J
def render(path): bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)
