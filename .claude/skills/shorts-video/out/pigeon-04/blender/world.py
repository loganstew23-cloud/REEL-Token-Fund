"""PIGEON 04 'The Statue'. Clay cast (pigeon2d/clay.py, claybody.py) + props.py in three photo places. Each shot: draw(t), cam(t), run(nn, draw, cam, place).
  put(name, f, x, y, z=0, yaw=0, cast=)   f(F) adds parts in cm; x, y, z in metres. talk(t) = beak kwargs from mouth.json, t = VIDEO time (shot start T0 + t).
  hero(F) / mayor(F) / kevin(F) = the birds, statue(F) = the painted man, folks(...) = people who live their lives. Old kits of part 3: p3_r1..r6.py (paths, bird walk, hen, ...)."""
import os, sys, math, json; V = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path[:0] = [os.path.join(V, '../../pigeon2d')]
import relief as Q, bpy; from relief import aim; from claybody import *; from props import *; from clay import _pf
PLACE = dict(square=dict(hdri='palermo_square_8k', yaw=-143, sun=(4.6, 40, -48), strength=1.12), hall=dict(hdri='konzerthaus_8k', yaw=-90, strength=1.75, sun=(3.6, 42, -40)), jail=dict(hdri='debris_basement_corridor_8k', yaw=-130, sun=(1.2, 55, -30)),
 dusk=dict(hdri='palermo_square_8k', yaw=-143, strength=.28, sun=(.5, 8, 60)))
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
def run(nn, draw, cam, place='square', yaw=None, props=None, **over):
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
    n0 = 2; N = json.load(open(V + '/shots.json'))[nn - 1]['frames'] * 2 if nn < 90 else int(os.environ['NF']); lo, hi = map(int, os.environ.get('FRANGE', f'{n0}-{n0 + N - 1}').split('-')); d = f'{V}/renders/tmp/shot{nn:02d}'; os.makedirs(d, exist_ok=True)
    s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 94
    for n in range(lo, min(hi, n0 + N - 1) + 1):
        fp = f'{d}/f_{n:04d}.jpg'
        try: os.close(os.open(fp, os.O_CREAT | os.O_EXCL))                                     # placeholder: other processes skip this frame
        except FileExistsError: continue
        frame((n - n0) / 24, fp)
# ------------------------------------------------------------------ the birds
KEVIN = (1.22, .86, .62)                                                   # put(..., cast=KEVIN)
def hero(F, s=.5, **k): return pigeon(F, s, **(dict(lid=.36) | k))
def kevin(F, s=.5, **k): return pigeon(F, s, **(dict(lid=.42, chain=True) | k))
def mayor(F, s=.5, hat=1, drop=0, tip=0, painted=0, wipe=None, sash_=1, **k):
    """hero in office: top hat + red sash. drop = height of the falling hat (head units), tip tilts it, painted 0..1 = stone paint (hat and sash too), wipe see props.stone (head units, e.g. [((.3, .7, .1), (.7, .6, .7))])"""
    i0 = len(F.P); o = pigeon(F, s, **(dict(lid=.36) | k)); sash(F, o['body']) if sash_ else None
    if hat: top_hat(F, o['head'] @ Tr(-.16, 0, .80 + drop) @ Ry(-7 + tip), .073)
    if painted: stone(F, i0, painted, wipe)
    return o
def statue(F, t=0, amt=1, wipe=None, st=.3, **k):
    """the street performer painted as an old general; stands on z = 0 (put him at z = .45 on the plinth). k = person kwargs. Default pose: hand on the hip, the other on his chest"""
    i0 = len(F.P); o = person(F, 'stoneman', **(dict(hip=(0, 0, 62.5), lean=1, feet=((5, 10, 0, 0), (-6, -9, 0, 0)), hands=((3, 23, 72), (19, -4, 98)), palm=((0, -1, .2), (-1, .1, 0)), elbow=((-.3, 1, 0), None), grip=(.5, .35), st=st) | k)); coat(F, o['torso']); stone(F, i0, amt, wipe); return o
def on_head(o, x=0.0, z=12.6): """model point (cm) on top of a human head for the bird's feet"""; return ap(o['head'], (x, 0, z))
def wpt(p, x, y, z=0, yaw=0, k=.01): return A3((x, y, z)) + k * (Rz(yaw)[:3, :3] @ A3(p))      # model cm -> world m
# ------------------------------------------------------------------ people who live their lives: all functions of time
def stroll(t, who, x, y, yaw, v=.9, st=.45, step=25, p=0, f=None, name=None, **kw):
    """walks from (x, y) at t = 0 along yaw. f(F, out) adds things (a bag, an ice cream)"""
    ph = t * v / (stride(step) / 100) + p; q = pose(walk(ph, step)); w = walk(ph, step); c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    def g(F): o = person(F, who, **(q | dict(hands=(swing(w, 0), swing(w, 1)), head=(10 * wave(t, .2, p), 3, 0), lid=.08 + .9 * blink(t % 2.9, 1.1), st=st) | kw)); f and f(F, o)
    put(name or who, g, x + t * v * c, y + t * v * s, 0, yaw)
def stander(t, who, x, y, yaw, st=.42, p=0, f=None, name=None, **kw):
    """stands with a slow weight shift, looks about"""
    def g(F): o = person(F, who, **(dict(hip=(0, 1.2 * wave(t, .25, p), 62.6 + .3 * wave(t, .5, p)), lean=3 + wave(t, .3, p), twist=5 * wave(t, .21, p), head=(16 * wave(t, .17, p), 2, 2 * wave(t, .3, p)), lid=.08 + .9 * blink((t + p) % 2.7, .9), st=st) | kw)); f and f(F, o)
    put(name or who, g, x, y, 0, yaw)
def birds(t, x, y, n=4, seed=1, s=.42):
    """far ordinary pigeons pecking on the ground"""
    q = np.random.RandomState(seed)
    for i in range(n): a, b, c, ph = q.uniform(-.8, .8), q.uniform(-.8, .8), q.uniform(0, 360), q.uniform(0, 3); u = ss(.1, .3, (t * .8 + ph) % 1.6) * (1 - ss(.5, .7, (t * .8 + ph) % 1.6)); put('pg', lambda F: pigeon(F, s, pitch=6 + 24 * u, head=(0, 40 * u, 0), hx=(10 * u, -30 * u), st=.12, lid=.3), x + a, y + b, 0, c, cast=(.9 + .2 * q.rand(), .9, .92))
def base(x=0, y=0, yaw=-90, marks=1): put('plinth', lambda F: plinth(F, marks), x, y, 0, yaw)
# ------------------------------------------------------------------ shots 27-33: he is the statue now, on a column on the same plinth. His hat top = the height of the stone man's head, so shot 33 = the picture of shot 01
MAN = (0, 2.35, .45, -84); COL_H = 104; COL_TOP = .45 + COL_H / 100; TOP_BIRD = (.010, 2.253, 2.047)      # TOP_BIRD = place of the bird's feet on the head (shot 01: hero; 32, 33: kevin), yaw -58
MAYOR_AT = (.0, 2.35, COL_TOP, -84)                                                                         # put('hero', lambda F: mayor(F, painted=1, ...), *MAYOR_AT)
def monument(): put('plinth', lambda F: (plinth(F), column(F, COL_H)), 0, 2.35, 0, -84)
