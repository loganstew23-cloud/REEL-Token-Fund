"""PIGEON 02 shared set (cold city park, sky, hippie clearing). Read the "PIGEON 02" part at the end for snow, smoke, ice, joint, tree, goose, flyer, Kevin. Everything is a function of t (seconds inside the shot): no keyframes.
  import world as W; from world import *
  def draw(t): ...build every figure at time t...
  def cam(t): aim(loc, at, lens, focus, fstop)
  W.run(NN, draw, cam, place='snow' | 'woods' | 'sky', props=function)
Command line: shotNN.py -- still 40 8 0.1,1.2,2.4    -> renders/tmp/still/shotNN_1.20.png (one process, all times)
              shotNN.py -- anim 75 16                -> renders/tmp/shotNN/f_0002.jpg ... (FRANGE=lo-hi for a slice; several processes share the work)"""
import sys, os, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.dirname(HERE); sys.path[:0] = [HERE, os.path.join(V, '../../pigeon2d')]
import numpy as np, bpy, relief as Q, folk as FK
from cast import M, _c as FK_c, pigeon as _pigeon
from folk import folk, terrier, step, foot, WHO
from lp2d import mesh, T, R as Rot, S, chain, mix, rgb, ease
WHO.update(                                                                                    # five hippies, all grown adults
 sunny=dict(skin='#e0a888', top='#ff8a1c', leg='#c23b7a', shoe='#fff', trim='#ffd23c', hair='#c9c6cc', cut='long', wide=.96, old=1, eye='#4f86a8', fit=1, bare=1, round='#ff9cc6', band='#ff3d8b', print='dye', dye=['#ff3d8b', '#ffcf24', '#ff7a1c', '#38c6d8'], legprint='star', ink='#ffd23c'),
 moss=dict(skin='#cf9674', top='#3fae5a', leg='#7a4f2c', shoe='#fff', trim='#ffd23c', hair='#7a4a26', cut='long', wide=1.16, beard=3, eye='#5b8f4e', fit=1, bare=1, band='#ffcf24', print='dye', dye=['#2fb36a', '#f7e23c', '#7b3fe0', '#18c5c0'], legprint='star', ink='#f7e23c', chain='#ffffff'),
 river=dict(skin='#7d4f38', top='#7b3fe0', leg='#e8dcc0', shoe='#fff', trim='#ffd23c', hair='#1d1719', cut='long', wide=1.0, beard=1, eye='#4a2f1c', fit=1, bare=1, band='#18c5c0', print='dye', dye=['#ff3b3b', '#ffb21c', '#2fb36a', '#3b6cf0', '#a03be0'], legprint='flame', chain='#ffd24a'),
 willow=dict(skin='#a8714f', top='#18c5c0', leg='#ff7a1c', shoe='#fff', trim='#ffd23c', hair='#5a2f1c', cut='claw', wide=.92, old=1, eye='#5b8f4e', fit=1, bare=1, round='#b9f03c', print='dye', dye=['#18c5c0', '#ffffff', '#ff5fa8', '#7b3fe0'], legprint='flame'),
 jay=dict(skin='#e8b896', top='#ff3b3b', leg='#3d6fd0', shoe='#fff', trim='#ffd23c', hair='#e0903a', cut='balding', wide=1.04, beard=3, eye='#4f86a8', fit=1, bare=1, round='#ffd23c', print='dye', dye=['#3b46f0', '#ffffff', '#ff3b3b', '#ffcf24'], legprint='star', ink='#ffffff', chain='#ff9cc6'))
aim, rod, model = Q.aim, Q.rod, Q.model; t = 0.0
# ---- time helpers
def wave(t, f, o=0): return math.sin(2 * math.pi * (f * t + o))
def snap(t, a, d=.12): return ease((t - a) / d)                                              # quick turn at time a (pigeon head)
def pop(t, a, up=.12, hold=.3, dn=.25): return ease((t - a) / up) * (1 - ease((t - a - up - hold) / dn))      # up, hold, back
def blend(A, B, k): return {n: A.get(n, 0) * (1 - k) + B.get(n, 0) * k for n in {*A, *B}}      # two poses
def blink(t, *at): return max([0] + [1 - abs(t - a) / .09 for a in at])
# ---- figures
class Fig(Q.Fig):
    """Q.Fig with a colour cast (cousins). key: unique name per figure; use a NEW key when the drawn parts change, or depths go to the wrong part."""
    def __init__(s, key=None, cast=(1, 1, 1)): super().__init__(key); s.lid = 0; s.cast = np.array(cast, float)
    def draw(s, m, mat=None, tint=None, **k):
        if 'phead' in FK_c and m is FK_c['phead']: s.head = mat                              # pigeon head matrix, for hats and things in the beak
        if (s.lid > .55 and m is FK_c.get('pspk')) or (s.lid > .82 and m is FK_c.get('ppup')): mat = mat @ S(.01)                         # glint and pupil must not poke through a shut lid
        super().draw(m, mat, s.cast * (1 if tint is None else rgb(tint)), **k)
def at(p, x, y, k, d=.1): return (x + p[0] * k, y - d, -p[1] * k)                              # figure point (units) -> world point; k = height / 100
def person(who, x, y, h, yaw=0, push=0, extra=None, flip=False, key=None, z=0, over=None, **pose):
    """feet at (x, y), looks right (+x), flip=True looks left. extra(F, hand) draws a held thing under the front hand's depth, over(F, r) draws last. Returns the hand matrix (world units = figure units)."""
    F = Fig(key or who); r = folk(F, 0, 0, who, pose, 'real', flip); F.push = push; hd = r['hand'](); F.push = 0
    if extra: extra(F, hd)
    if over: over(F, r)
    F.build(key or who, (x, y, z), h, yaw); return hd
PRIMED = set()
def bird(x, y, z, s=.42, yaw=0, key='pigeon', cast=(1, 1, 1), over=None, tilt=0, **pose):
    """the hero (s = .42 in every shot). pose = cast.pigeon: head, gaze, lid, step, bob, flap, tail, flip, beak, puff, rot. Over(F) draws on top (a hat)."""
    if key not in PRIMED: PRIMED.add(key); _pigeon(Fig(key), 0, 0, 1, lid=.95)                # freeze the lid depth from a shut eye, or a lid that sinks later hides behind the iris
    pose['lid'] = max(.05, min(.95, pose.get('lid', .32)))                                   # below .02 the lid part vanishes and shifts all later parts
    F = Fig(key, cast); F.lid = pose['lid']; _pigeon(F, 0, 0, 1, **pose)
    if over: over(F)
    return F.build(key, (x, y, z), s, yaw, tilt=tilt)
def phone(F, H, m='#20242e'): F.draw(M('phone' + m, [(-1.8, -3.6), (1.8, -3.6), (1.8, 3.6), (-1.8, 3.6)], m, puff=.6, rings=1), H @ Rot(-25))
def loaf(F, m, n=0):
    """a crusty loaf, about 17 units long, lying along x at matrix m"""
    F.draw(M('loaf%d' % (n % 3), [(-8.4, .4), (-7, -2.2), (-2.6, -3.2), (3, -3.1), (7.2, -2), (8.6, .3), (7, 2.3), (2, 3), (-4, 2.9), (-7.4, 2.2)], lambda x, y: mix('#e9a850', '#a85f22', min(1, max(0, (y + 3) / 6))), puff=3, rings=2, seed=n % 3 + 1), m)
    for j in range(3): F.draw(M('lcut%d' % j, [(-.9, -1.9), (.3, -2.3), (1.7, 1), (.6, 1.4)], '#f8dfa6', puff=.2, rings=1), m @ T(-4.2 + 4 * j, 0), decal=True)
def hatted(F, dx=0, dy=0, r=0, col='#8a52dc'):
    """the tall man's bucket hat on a pigeon head (pass as over=lambda F: hatted(F))"""
    H = chain(F.head, T(3 + dx, -63 + dy), Rot(-6 + r), S(2.6)); f = lambda a, b: mix(mix(col, '#ffffff', .13), mix(col, '#2b2140', .42), min(1, max(0, (b + 11) / 12)))
    F.draw(M('hbk', [(-5.8, 0), (-5.4, -7.6), (-3.8, -9.4), (4, -9.8), (6, -8), (6.8, -.4), (0, 1)], f, puff=4.4, rings=3, seed=4), H); F.draw(M('hbi', [(-6, -1.8), (0, -.8), (6.8, -2.2), (11.2, 2.2), (6, 1.4), (0, 1.8), (-5, 2.6), (-10, 3.6)], mix(col, '#ffffff', .1), puff=2, rings=2, seed=4), H)
# ---- place, run
PLACE = dict(snow=dict(hdri='snowy_park_01_8k', yaw=0, sun=(.5, 40, -50), strength=1.0, ground=.8, sat=.55),
             woods=dict(hdri='meadow_8k', yaw=0, sun=(4.2, 42, -50), strength=1.0, ground=.8),
             sky=dict(hdri='kloofendal_48d_partly_cloudy_puresky_8k', yaw=0, sun=(4.0, 45, -50), strength=1.0, ground=1.0))
def run(nn, draw, cam, place='snow', yaw=None, lamp=None, box=None, props=None, **over):
    """lamp / box = (x, y) or None; props() loads extra models once"""
    global t
    a = sys.argv[sys.argv.index('--') + 1:]; mode, pct, spp = a[0], int(a[1]), int(a[2]); P = {**PLACE[place], **over}; P['yaw'] = P['yaw'] if yaw is None else yaw; sat = P.pop('sat', 1)
    s = Q.world(P.pop('hdri'), P.pop('yaw'), samples=spp, pct=pct, **P); s.render.threads_mode = 'FIXED' if 'RTHREADS' in os.environ else 'AUTO'; s.render.threads = int(os.environ.get('RTHREADS', 4)); s.render.use_motion_blur = False
    s.cycles.transparent_max_bounces = 32
    if sat != 1:                                                                            # snow photo is very blue: take some colour out
        for tr in (s.world.node_tree, bpy.data.materials['ground'].node_tree):
            for e in [n for n in tr.nodes if n.type == 'TEX_ENVIRONMENT']:
                to = [l.to_socket for l in e.outputs[0].links]; h = tr.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; tr.links.new(e.outputs[0], h.inputs['Color']); [tr.links.new(h.outputs[0], q) for q in to]
    if place == 'snow': bpy.data.objects['sun'].data.color = (.92, .96, 1)
    if place == 'sky': bpy.data.objects['ground'].hide_render = True
    if lamp: model('street_lamp_01', (*lamp, 0), 0, 4.4)
    if box: model('utility_box_01', (*box, 0), 180, .80)
    if props: props()
    keep = set(bpy.data.objects)
    def clear():
        for o in [o for o in bpy.data.objects if o not in keep]: m = o.data; bpy.data.objects.remove(o); m and bpy.data.meshes.remove(m)
        for m in [m for m in bpy.data.materials if not m.users and m.name != 'relief']: bpy.data.materials.remove(m)
    def frame(tt, fp): draw(tt); cam(tt); s.render.filepath = fp; bpy.ops.render.render(write_still=True); clear()
    draw(0.0); clear()                                                                      # depths are frozen from t = 0 in every process
    if mode == 'still':
        d = os.path.join(V, 'renders/tmp/still'); os.makedirs(d, exist_ok=True)
        for x in a[3].split(','): fp = f'{d}/shot{nn:02d}_{float(x):.2f}.png'; frame(float(x), fp); print('STILL', fp)
        return
    n0 = 2; N = json.load(open(V + '/shots.json'))[nn - 1]['frames'] * 2; lo, hi = map(int, os.environ.get('FRANGE', f'{n0}-{n0 + N - 1}').split('-')); d = f'{V}/renders/tmp/shot{nn:02d}'; os.makedirs(d, exist_ok=True)
    s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 94
    for n in range(lo, min(hi, n0 + N - 1) + 1):
        fp = f'{d}/f_{n:04d}.jpg'
        try: os.close(os.open(fp, os.O_CREAT | os.O_EXCL))                                     # placeholder: other processes skip this frame
        except FileExistsError: continue
        frame((n - n0) / 24, fp)

# ==================== PIGEON 02 ====================
from mathutils import Vector, Matrix, noise as _nz
def _mat(name, make):
    m = bpy.data.materials.get(name)
    if not m: m = bpy.data.materials.new(name); m.use_nodes = True; m.use_fake_user = True; make(m.node_tree.nodes, m.node_tree.links, m)
    return m
def _obj(name, v, f, mat, loc=(0, 0, 0), smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v], [], f); me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.location = loc
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    return o
def _ico(n):
    import bmesh; b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=n, radius=1); v = [x.co.copy() for x in b.verts]; f = [[q.index for q in p.verts] for p in b.faces]; b.free(); return v, f
_icos = {}
def cloud(name, x, y, z, r, alpha=.6, col=(.93, .95, 1), seed=0, sq=1.0, glow=.25):
    """one soft smoke ball: thick in the middle, gone at the rim. alpha 0..1. Overlap several for a big cloud."""
    if alpha < .01 or r < .002: return
    if 3 not in _icos: _icos[3] = _ico(3)
    v, f = _icos[3]; k = Vector((seed * 3.7, seed * 1.3, 0)); a = round(alpha, 2)
    def mk(N, L, m):
        out = N['Material Output']; N.remove(N['Principled BSDF']); d = N.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (*col, 1); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = glow; ad = N.new('ShaderNodeAddShader'); L.new(d.outputs[0], ad.inputs[0]); L.new(e.outputs[0], ad.inputs[1])
        lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs['From Min'].default_value = .12; mr.inputs['From Max'].default_value = .95; mr.inputs['To Min'].default_value = a; mr.inputs['To Max'].default_value = 0; L.new(lw.outputs['Facing'], mr.inputs[0])
        gb = N.new('ShaderNodeNewGeometry'); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; L.new(gb.outputs['Backfacing'], inv.inputs[1]); L.new(mr.outputs[0], mu.inputs[0]); L.new(inv.outputs[0], mu.inputs[1])
        t_ = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); L.new(mu.outputs[0], mx.inputs[0]); L.new(t_.outputs[0], mx.inputs[1]); L.new(ad.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    o = _obj(name, [p * r * (1 + .22 * _nz.noise(p * 1.6 + k)) for p in v], f, _mat(f'cloud{a}{col}{glow}', mk), (x, y, z), True); o.scale = (1, 1, sq); o.visible_shadow = False; return o
def smoke(name, t, x, y, z, rate=5, life=1.6, rise=.35, r=(.012, .09), alpha=.5, drift=.05, seed=0, t0=-9, t1=99):
    """a thin rising trail out of (x, y, z), running since t0 and stopping at t1"""
    n1 = int(math.floor(min(t, t1) * rate)); n0 = int(math.ceil(max(t0, t - life) * rate))
    for n in range(n0, n1 + 1):
        u = (t - n / rate) / life
        if 0 <= u <= 1: q = n * 1.7 + seed; cloud(f'{name}{n - n0}', x + drift * u * math.sin(q + 3 * u) + drift * .8 * u, y + .02 * math.cos(q), z + rise * life * u * (1 - .25 * u), r[0] + (r[1] - r[0]) * u ** .7, alpha * min(1, u / .08) * (1 - u) ** 1.2, seed=n % 7)
def breath(name, t, x, y, z, at_, d=1, size=.10, alpha=.55):
    """cold breath: one puff at time at_, blown to the right (d=1) or left (-1), gone after 1.1 s"""
    u = (t - at_) / 1.1
    if not 0 < u < 1: return
    for j in range(4): w = max(0, u - j * .06); cloud(f'{name}{j}', x + d * size * (3.0 * (1 - math.exp(-2.5 * w)) - .25 * j), y - .01 * j, z + size * (.7 * u + .25 * math.sin(j * 2.1)), size * (.25 + .95 * w ** .6) * (1 - .12 * j), alpha * min(1, w / .08) * (1 - u) ** 1.3, seed=j)
_snow = {}
def snow(t, n=1500, wind=.35, fall=.75, box=((-3.5, 3.5), (.5, 9), (0, 5)), size=(.008, .024), seed=1):
    """falling flakes, same flakes in every shot. box = x, y, z range"""
    if 'm' not in _snow: _snow['m'] = 1
    rr = np.random.RandomState(seed); U = rr.rand(n, 6); lo = np.array([b[0] for b in box]); sp = np.array([b[1] - b[0] for b in box]); T_ = t + 40
    p = U[:, :3].copy(); v = .7 + .6 * U[:, 3]; p[:, 0] = (p[:, 0] + wind * T_ * v / sp[0]) % 1; p[:, 2] = (p[:, 2] - fall * T_ * v / sp[2]) % 1; p = lo + p * sp; p[:, 0] += .05 * np.sin(1.8 * T_ + 6.3 * U[:, 4]); s = size[0] + (size[1] - size[0]) * U[:, 5] ** 2
    o = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); fc = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]; V_ = (p[:, None] + o[None] * s[:, None, None]).reshape(-1, 3); F_ = [tuple(6 * i + a for a in f) for i in range(n) for f in fc]
    def mk(N, L, m): b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (.95, .97, 1, 1); b.inputs['Emission Color'].default_value = (.9, .95, 1, 1); b.inputs['Emission Strength'].default_value = .35; b.inputs['Roughness'].default_value = .9
    _obj('snow', V_.tolist(), F_, _mat('snow', mk)).visible_shadow = False
def snowcap(name, x, y, z, w, d, h=.05, seed=0):
    """soft heap of snow lying on something: centre of its underside at (x, y, z), w wide, d deep, h high"""
    def mk(N, L, m): b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (.86, .91, 1, 1); b.inputs['Roughness'].default_value = .85; b.inputs['Subsurface Weight'].default_value = 0
    v, f = _icos.setdefault(3, _ico(3)); P = []
    for p in v: q = 1 + .16 * _nz.noise(p * 2 + Vector((seed, 0, 0))); sx, sy = (math.copysign(abs(c) ** .55, c) for c in (p.x, p.y)); P.append((sx * w / 2 * q, sy * d / 2 * q, max(-.12, p.z) * h * q))
    return _obj(name, P, f, _mat('snowcap', mk), (x, y, z), True)
def ice(name, x, y, z, w, d, h, seed=0):
    """clear blue block of ice round a frozen person: base centre (x, y, z)"""
    def mk(N, L, m):
        out = N['Material Output']; N.remove(N['Principled BSDF']); tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (.80, .92, 1, 1); g = N.new('ShaderNodeBsdfGlossy'); g.inputs[0].default_value = (.85, .95, 1, 1); g.inputs['Roughness'].default_value = .12; d_ = N.new('ShaderNodeBsdfDiffuse'); d_.inputs[0].default_value = (.7, .87, 1, 1)
        lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .35; a = N.new('ShaderNodeMixShader'); L.new(lw.outputs['Fresnel'], a.inputs[0]); L.new(tr.outputs[0], a.inputs[1]); L.new(g.outputs[0], a.inputs[2]); b = N.new('ShaderNodeMixShader'); b.inputs[0].default_value = .13; L.new(a.outputs[0], b.inputs[1]); L.new(d_.outputs[0], b.inputs[2]); L.new(b.outputs[0], out.inputs[0])
    rr = np.random.RandomState(seed); c = .1; ring = [(-.5 + c, -.5), (.5 - c, -.5), (.5, -.5 + c), (.5, .5 - c), (.5 - c, .5), (-.5 + c, .5), (-.5, .5 - c), (-.5, -.5 + c)]; V_ = []
    for zz, k in ((0, 1.06), (.35, 1), (.7, .97), (.95, .92), (1, .78)): V_ += [((a * w * k) * (1 + .05 * rr.randn() * (zz < 1)), b * d * k, zz * h * (1 + .012 * rr.randn())) for a, b in ring]
    F_ = [(8 * r + i, 8 * r + (i + 1) % 8, 8 * r + 8 + (i + 1) % 8, 8 * r + 8 + i) for r in range(4) for i in range(8)] + [tuple(range(32, 40))]
    o = _obj(name, V_, F_, _mat('ice', mk), (x, y, z)); o.visible_shadow = False; return o
def tree(x, y, r=.24, h=9, seed=0):
    """a real-bark trunk with root flare (call it in props). A hugger's numbers for the lamp work with r = .13 to .16; for a thicker one move him left by the extra radius"""
    n, m_ = 28, 40; V_, F_, UV = [], [], []
    for j in range(m_ + 1):
        z = h * (j / m_) ** 1.5; q = r * (1 + 1.1 * math.exp(-z / .16) - .05 * z)
        for i in range(n): a = 2 * math.pi * i / n; fl = 1 + .3 * math.exp(-z / .22) * math.sin(5 * a + seed) + .10 * _nz.noise(Vector((2.2 * math.cos(a), 2.2 * math.sin(a), 1.1 * z + seed))); V_.append((q * fl * math.cos(a) + .03 * math.sin(1.3 * z + seed) * min(1, z), q * fl * math.sin(a), z - .02))
    for j in range(m_):
        for i in range(n): F_.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)); UV += [(i / n * 2, V_[j * n][2] / 1.6), ((i + 1) / n * 2, V_[j * n][2] / 1.6), ((i + 1) / n * 2, V_[(j + 1) * n][2] / 1.6), (i / n * 2, V_[(j + 1) * n][2] / 1.6)]
    def mk(N, L, m):
        b = N['Principled BSDF']; b.inputs['Roughness'].default_value = .9
        for f_, s_ in (('diff', 'Base Color'), ('nor', None)):
            e = N.new('ShaderNodeTexImage'); e.image = bpy.data.images.load(os.path.expanduser(f'~/.cache/ph/tex/bark_willow_02_{f_}.jpg'))
            if s_: L.new(e.outputs[0], b.inputs[s_])
            else: e.image.colorspace_settings.name = 'Non-Color'; nm = N.new('ShaderNodeNormalMap'); nm.inputs[0].default_value = 1.4; L.new(e.outputs[0], nm.inputs[1]); L.new(nm.outputs[0], b.inputs['Normal'])
    o = _obj('tree', V_, F_, _mat('bark', mk), (x, y, 0), True); uv = o.data.uv_layers.new(); uv.data.foreach_set('uv', [c for p in UV for c in p]); return o
def grass(spots, seed=0):
    """real grass tufts (call it in props): spots = [(x, y, scale), ...]. Keep them off faces and feet the line is about"""
    for i, (x, y, k) in enumerate(spots):
        old = set(bpy.data.objects); model('grass_medium_01', (0, 0, 0)); new = [o for o in bpy.data.objects if o not in old]; ms = sorted((o for o in new if o.type == 'MESH'), key=lambda o: o.name); m_ = ms[(i + seed) % len(ms)]
        bpy.context.view_layer.update(); mw = m_.matrix_world.copy(); P = [mw @ Vector(c) for c in m_.bound_box]; cx, cy, cz = (sum(p.x for p in P) / 8, sum(p.y for p in P) / 8, min(p.z for p in P))
        m_.parent = None; m_.matrix_world = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(1.17 * i + seed, 4, 'Z') @ Matrix.Scale(k, 4) @ Matrix.Translation((-cx, -cy, -cz)) @ mw; [bpy.data.objects.remove(o) for o in new if o != m_]
def joint(F, H, r=-8, lit=1.0, l=9.0, ash=0):
    """the 'worm on fire' in a hand (H = hand matrix of person(extra=...)). Returns the figure point of the tip: world = at(tip, x, y, h / 100)"""
    A = H @ T(.6, 1.2) @ Rot(r); F.draw(M('jo%.1f' % l, [(-1.6, -.42), (l * .3, -.62), (l * .62, -.72), (l, -.95), (l, .95), (l * .6, .78), (l * .3, .6), (-1.6, .42)], lambda a, b: mix('#fbf6ea', '#cbbfa6', min(1, max(0, (b + .8) / 1.8))), puff=.7, rings=2, seed=2), A)
    F.draw(M('jo1', [(l * .2, -.62), (l * .28, -.66), (l * .24, .6), (l * .16, .58)], '#d8cbb0', puff=.1, rings=1), A, decal=True)
    F.draw(M('jo2%.1f' % l, [(l - .4, -1), (l + 1.0, -.9), (l + 1.5, 0), (l + 1.0, .9), (l - .4, 1)], mix('#7a6d68', '#ff6a1c', lit), puff=.9, rings=1), A)
    return (A @ np.array([l + 1.2, 0, 1.0]))[:2]
def ember(x, y, z, r=.012, power=9):
    """glow of the burning tip; power up while somebody pulls on it"""
    p_ = round(power)
    def mk(N, L, m): b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (1, .3, .05, 1); b.inputs['Emission Color'].default_value = (1, .25, .03, 1); b.inputs['Emission Strength'].default_value = p_
    v, f = _icos.setdefault(2, _ico(2)); return _obj('ember', [q * r for q in v], f, _mat(f'ember{p_}', mk), (x, y, z), True)
def sit(knee=28, bob=37, lean=-4, **k):
    """pose of a person sitting on the ground with the knees up; add arms, head, face. Hip sits about 11 units up"""
    return {**dict(lean=lean, bob=bob), **foot('F', knee, 0, bob), **foot('B', knee + 7, 0, bob), **k}
HIGH = dict(red=1, eye=1.4, lid=.5, smile=1, brow=.6, blush=.4, mouth=.1)                             # the high face: person(..., **{**HIGH, 'gaze': (1, 0)})
_WG = [(-9, 2), (10, 2), (13, -16), (9, -40), (0, -62), (-9, -72), (-13, -60), (-15, -36), (-14, -14)]
def _wing(F, tag, m, up, a, b, dk):
    k = up if abs(up) > .12 else math.copysign(.12, up or 1)
    F.draw(M(f'wg{tag}', _WG, lambda x, y: mix(a, b, min(1, max(0, (-y - 8) / 50))) if int((x + 30) / 4) % 3 else mix(a, b, .75), puff=3, rings=3, seed=5, jit=.05), chain(m, Rot(-12 * k), S(1, k)), tint=(dk,) * 3)
def goose(x, y, z, s=.9, up=0, honk=0, neck=0, head=0, lid=.12, yaw=0, tilt=0, key='goose', flip=False, gaze=(1, 0)):
    """Canada goose in flight, looks right. s = size (body with neck is about 1.0 * s long); up 1 wings high .. -1 low; honk 0..1 opens the beak; neck, head degrees"""
    F = Fig(key); B = np.eye(3) if not flip else S(-1, 1); body = lambda a, b: mix('#a58c74', '#e9dfd0', min(1, max(0, (b + 10) / 16)))
    _wing(F, 'gf', chain(B, T(6, -9)), up, '#8a7462', '#4a3f3a', .7); F.draw(M('gt', [(-34, -8), (-50, -5), (-52, 0), (-32, 3)], '#2a2628', puff=1.4), B)
    F.draw(M('gb', [(-38, -3), (-26, -12), (-4, -16), (16, -13), (28, -6), (26, 3), (10, 10), (-14, 9), (-32, 3)], body, puff=11, rings=3, seed=3, jit=.05), B)
    N = chain(B, T(22, -5), Rot(-8 + neck)); F.draw(M('gn', [(-3, -6), (10, -5.4), (26, -4), (38, -4), (38, 3.4), (24, 3.4), (8, 5), (-3, 6)], '#26232a', puff=4, rings=2, seed=2), N)
    H = chain(N, T(38, 0), Rot(8 - neck * .6 + head)); F.draw(M('gkl', [(9, 1.2), (19, 1.8), (18, 3.6), (8, 4)], '#3a3338', puff=1, rings=1), chain(H, T(8, 1), Rot(26 * honk), T(-8, -1))); F.draw(M('gto', [(9, 1), (16, 1.4), (15, 2.4), (9, 2.6)], '#f0808c', puff=.5, rings=1), chain(H, T(8, 1), Rot(16 * honk), T(-8, -1)))
    F.draw(M('gh', [(-6, -3), (-2, -8), (5, -8.6), (11, -5), (12, 1), (7, 5), (-1, 5), (-6, 3)], '#26232a', puff=5, rings=2, seed=4), H); F.draw(M('gbk', [(10, -4), (16, -2), (21, 0), (20, 1.6), (10, 2)], '#4a4248', puff=1.6, rings=1), H)
    F.draw(M('gc', [(-3, -1.6), (1, -2.4), (4, 1), (3, 4.6), (-2, 4.4)], '#f7f3ea', puff=.3, rings=1), H, decal=True); o8 = lambda r: [(r * math.cos(a * .785), r * math.sin(a * .785)) for a in range(8)]
    F.draw(M('gew', o8(2.2), '#f6f0e6', puff=.2, rings=1), H @ T(5.6, -4), decal=True); F.draw(M('gep', o8(1.1), '#150f16', puff=.1, rings=1), H @ T(5.6 + .8 * gaze[0], -4 + .7 * gaze[1]), decal=True)
    if lid > .05: hy = -2.5 + 5 * min(.98, round(lid, 1) + .02); a0 = math.asin(max(-1, min(1, hy / 2.5))); F.draw(M('gel%.1f' % lid, [(2.5 * math.cos(a), 2.5 * math.sin(a)) for a in np.linspace(math.pi - a0, 2 * math.pi + a0, 9)], '#4a4248', puff=.1, rings=1), H @ T(5.6, -4), decal=True)
    _wing(F, 'gn', chain(B, T(4, -8)), up, '#a58c74', '#5a4b42', 1); return F.build(key, (x, y, z), s, yaw, tilt=tilt)
class _Fly(Fig):
    def draw(s, m, mat=None, tint=None, **k):
        n = next((q for q in ('pleg', 'ptoe0', 'ptoe1', 'ptoe2', 'pwing') if m is FK_c.get(q)), None)
        if n and n != 'pwing': return
        if n == 'pwing': _wing(s, 'pn', chain(T(4, -42), S(1.35)), s.up, '#a9b4d0', '#4d5675', 1); return
        if m is FK_c.get('pbody'): _wing(s, 'pf', chain(T(14, -44), S(1.35)), s.up, '#8b97b9', '#4d5675', .72)
        super().draw(m, mat, tint, **k)
def flyer(x, y, z, up=0, s=.42, yaw=0, tilt=0, key='flyer', cast=(1, 1, 1), over=None, **pose):
    """the hero (or Kevin) flying to the right, legs tucked away. up 1..-1 wings; tilt > 0 = nose down; pose as bird()"""
    F = _Fly(key, cast); F.up = up; pose['lid'] = max(.05, min(.95, pose.get('lid', .32)))
    if key not in PRIMED: PRIMED.add(key); P0 = _Fly(key, cast); P0.up = 1; _pigeon(P0, 0, 0, 1, lid=.95)
    F.lid = pose['lid']; _pigeon(F, 0, 0, 1, **{'rot': 14, **pose})
    if over: over(F)
    return F.build(key, (x, y, z), s, yaw, tilt=tilt)
KC = (1.15, .85, .7)                                                                          # Kevin's cast
def banded(F, hat=True):
    """Kevin at the hippies: hat + tie-dye headband round it. bird(key='kevin2', cast=KC, over=banded)"""
    if hat: hatted(F)
    H = chain(F.head, T(3, -63), Rot(-6), S(2.6))
    F.draw(M('kb', [(-6.2, -3.4), (0, -2.6), (6.9, -3.6), (6.9, -.7), (0, .4), (-6.2, -.4)], lambda a, b: ('#ff3d8b', '#ffcf24', '#18c5c0', '#ff7a1c')[int((a + 7) / 2.1) % 4], puff=4.9, rings=2, seed=1), H); F.draw(M('kbt', [(-6, -2.6), (-9.6, .4), (-12.4, 6), (-10, 5), (-8.6, 7.4), (-7, 1.6), (-5.6, -.4)], '#ff3d8b', puff=.8), H)
