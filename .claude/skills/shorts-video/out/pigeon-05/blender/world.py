"""PIGEON 05 'The Funeral'. Runs pigeon-04's props (props4) + own props5.py. Each shot: draw(t), cam(t), run(nn, draw, cam, place).
  put(name, f, x, y, z=0, yaw=0, cast=)   f(F) adds parts in cm; x, y, z in metres. talk(t) = beak kwargs from mouth.json, t = VIDEO time (shot start T0 + t).
  THE BOX: box(t, lid=, ...) at BOX draws the coffin; unc(t, ...) draws UNC in it (same place); bp(x, y, z) = point in box cm -> world m; bird on the box: put('hero', f, *bp(x, y, z), yaw)"""
import os, sys, math, json; HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.abspath(os.path.join(HERE, '..')); sys.path[:0] = [HERE, os.path.join(V, '../../pigeon2d')]; sys.path.append(os.path.join(V, '../pigeon-04/blender'))
import relief as Q, bpy; from relief import aim; from claybody import *; from props import *; from props5 import *; from clay import _pf
PLACE = dict(church=dict(hdri='afrikaans_church_interior_8k', yaw=-35, sun=(2.2, 48, -40), strength=1.0),        # looking to the pews and the back door
 altar=dict(hdri='afrikaans_church_interior_8k', yaw=144, sun=(2.2, 48, -40), strength=1.0),                    # looking to the pulpit
 food=dict(hdri='church_museum_8k', yaw=-126, sun=(2.4, 45, -45), strength=1.0),                                # the room in the back
 church2=dict(hdri='chapel_day_8k', yaw=-128, sun=(2.4, 45, -40), strength=1.2), church3=dict(hdri='white_chapel_8k', yaw=-125, sun=(2.4, 45, -40), strength=1.0))
MOUTH = json.load(open(V + '/mouth.json'))
def _m(k, t): a = MOUTH[k]; x = max(0, min(len(a) - 1.001, t * 24)); i = int(x); return a[i] + (a[i + 1] - a[i]) * (x - i)
def talk(t): return dict(open=float(_m('open', t)))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def snap(t, t0, d=.12): return ease((t - t0) / d)                          # bird moves: quick step 0 -> 1 at t0
def wave(t, f=1, p=0): return math.sin(2 * math.pi * (f * t + p))
def blink(t, *at): return max([0] + [1 - abs(t - a) / .09 for a in at if abs(t - a) < .09])
def pose(p): return {k: v for k, v in p.items() if k[0] != '_'}
def put(name, f, x, y, z=0, yaw=0, k=.01, tilt=0, roll=0, cast=(1, 1, 1)): F = Fig(cast); out = f(F); F.build(name, (x, y, z), k, yaw, tilt, roll); return out
def run(nn, draw, cam, place='church', yaw=None, props=None, **over):
    """shotNN.py -- still PCT SPP t1,t2..  |  -- anim PCT SPP  (frames of shots.json)"""
    a = sys.argv[sys.argv.index('--') + 1:]; mode, pct, spp = a[0], int(a[1]), int(a[2]); P = {**PLACE[place], **over}; P['yaw'] = P['yaw'] if yaw is None else yaw
    s = Q.world(P.pop('hdri'), P.pop('yaw'), samples=spp, pct=pct, **P); s.render.threads_mode = 'FIXED' if 'RTHREADS' in os.environ else 'AUTO'; s.render.threads = int(os.environ.get('RTHREADS', 4)); s.render.use_motion_blur = False
    if props: props()
    keep = set(bpy.data.objects)
    def frame(tt, fp):
        draw(tt); cam(tt); s.render.filepath = fp; bpy.ops.render.render(write_still=True)
        for o in [o for o in bpy.data.objects if o not in keep]: m = o.data; bpy.data.objects.remove(o); m and bpy.data.meshes.remove(m)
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
def hero(F, s=.5, **k): return pigeon(F, s, **(dict(lid=.36) | k))
def wpt(p, x, y, z=0, yaw=0, k=.01): return A3((x, y, z)) + k * (Rz(yaw)[:3, :3] @ A3(p))      # model cm -> world m
# ------------------------------------------------------------------ the box and unc
BOX = (0, 2.2, 0, 0)                                                       # x, y, z, yaw. Long axis = x, unc's head at the right end (+x), front side faces the camera (-y)
def bp(x, y, z, at=None): p = wpt((x, y, z), *(at or BOX)); return float(p[0]), float(p[1]), float(p[2])
def box(t=0, at=None, **k): put('box', lambda F: coffin(F, **k), *(at or BOX))
def unc(t=0, at=None, up=0, lie=22, sheet=1, fork=1, f=None, **k):
    """UNC in the box. up 0 lying .. 1 sitting straight; face turned to the camera. lid=1 eyes shut (default), open = mouth, head = (yaw, pitch, roll) added to the rest pose, hands / palm / grip as in person() but in HIS standing frame (x = out of his chest, z = towards his head).
    fork: 1 = in the breast pocket. f(F, out) adds things in his frame. Returns out; out['w'](p) = world point of a point in his frame"""
    ln = lie + (84 - lie) * up; h = k.pop('head', (0, 0, 0))
    def g(F):
        F.M = LIE_AT
        q = dict(hip=(0, 0, 63), lean=ln, feet=((0, 9, 0, 0), (0, -9, 0, 0)), head=(34 * (1 - .7 * up) + h[0], 2 - 6 * up + h[1], h[2]), hands=((17 + 24 * math.sin(math.radians(ln)), 3, 92 - 6 * up), (19 + 24 * math.sin(math.radians(ln)), -4, 97 - 6 * up)), palm=((-1, 0, -.1), (-1, 0, -.1)), grip=(.15, .15), elbow=((-.2, 1, -.3), (-.2, -1, -.3)), lid=1, st=.3) | k
        o = person(F, 'unc', **q); suit(F, o['torso'], fork=fork); f and f(F, o); F.M = np.eye(4); return o
    o = put('unc', g, *(at or BOX)); o['w'] = lambda p: bp(*ap(LIE_AT, p), at); return o
# ------------------------------------------------------------------ people: all functions of time
def stroll(t, who, x, y, yaw, v=.9, st=.45, step=25, p=0, f=None, name=None, **kw):
    """walks from (x, y) at t = 0 along yaw. f(F, out) adds things"""
    ph = t * v / (stride(step) / 100) + p; q = pose(walk(ph, step)); w = walk(ph, step); c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    def g(F): o = person(F, who, **(q | dict(hands=(swing(w, 0), swing(w, 1)), head=(10 * wave(t, .2, p), 3, 0), lid=.08 + .9 * blink(t % 2.9, 1.1), st=st) | dress(who) | kw)); extra(F, who, o); f and f(F, o)
    put(name or who, g, x + t * v * c, y + t * v * s, 0, yaw)
def stander(t, who, x, y, yaw, st=.42, p=0, f=None, name=None, z=0, **kw):
    """stands with a slow weight shift, looks about"""
    def g(F): o = person(F, who, **(dict(hip=(0, 1.2 * wave(t, .25, p), 62.6 + .3 * wave(t, .5, p)), lean=3 + wave(t, .3, p), twist=5 * wave(t, .21, p), head=(16 * wave(t, .17, p), 2, 2 * wave(t, .3, p)), lid=.08 + .9 * blink((t + p) % 2.7, .9), st=st) | dress(who) | kw)); extra(F, who, o); f and f(F, o); return o
    return put(name or who, g, x, y, z, yaw)
def sitter(t, who, x, y, yaw=-90, st=.42, p=0, f=None, name=None, cry=0, **kw):
    """sits on a pew seat at (x, y) (put pew() at the same y). cry 0..1 = sobs into a big hanky, shoulders shake"""
    sob = cry * .9 * abs(wave(t, 1.6, p)); hk = ((27, 2.5, 100 - 2 * sob), (27, -3.5, 97 - 2 * sob))
    base_ = dict(hip=(0, 0, 47), lean=6 + 9 * cry + 3 * sob, twist=3 * wave(t, .21, p), feet=((34, 10, 0, 0), (33, -9, 0, 0)), hands=((24, 11, 58), (24, -10, 58)) if not cry else hk, palm=((0, 0, -1), (0, 0, -1)) if not cry else ((-.3, -1, 0), (-.3, 1, 0)), head=(14 * wave(t, .17, p) * (1 - cry), 4 + 14 * cry + 4 * sob, 0), lid=(.08 + .9 * blink((t + p) % 2.7, .9)) if not cry else .75, brow=.9 * cry, st=st)
    def g(F):
        o = person(F, who, **(base_ | dress(who) | kw)); extra(F, who, o); f and f(F, o)
        if cry: hanky(F, (30, 0, 101 - 2 * sob), t + p)
    put(name or who, g, x, y, 0, yaw)
def row(y, w=330, x=0): put('pew', lambda F: pew(F, w), x, y, 0, -90)
def mourners(t, y=4.3, cry=1, seed=0, st=.45, who=('sister', 'deacon', 'mother', 'cousin'), dx=.62, x0=-.95):
    """one row of seated people, each in a different state, pew included"""
    row(y)
    for i, w in enumerate(who): c = cry * (.9, 0, .6, 1)[(i + seed) % 4]; sitter(t, w, x0 + i * dx, y + .02 * (i % 2), -90 + (4, -6, 5, -3)[i % 4], st, .3 + .37 * i + seed, cry=c)
