"""PIGEON 09 'The Dating App'. pigeon-08 / 07 / 06 / 05 / 04 props + own props9.py. Each shot: draw(t), cam(t), run(nn, draw, cam).
  put(name, f, x, y, z=0, yaw=0, cast=)   f(F) adds parts in cm; x, y, z in metres. talk(t) = beak kwargs from mouth.json, t = VIDEO time (shot start T0 + t).
  THE SETS: place='resto' (dinner(), lady(), guests(), courier()), place='night' (street at night, +y down the road), place='cloud' (sky: home() = Denise's gutter, applan() = pink clouds with a giant phone)."""
import os, sys, math, json; HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.abspath(os.path.join(HERE, '..')); sys.path[:0] = [HERE, os.path.join(V, '../../pigeon2d')]; sys.path += [os.path.join(V, '../pigeon-08/blender'), os.path.join(V, '../pigeon-07/blender'), os.path.join(V, '../pigeon-06/blender'), os.path.join(V, '../pigeon-05/blender'), os.path.join(V, '../pigeon-04/blender')]
import relief as Q, bpy; from relief import aim; from claybody import *; from props import *; from props5 import *; from props6 import *; from props7 import *; from props8 import *; from props9 import *; from clay import _pf
PLACE = dict(resto=dict(hdri='warm_restaurant_night', yaw=0, sun=(2.0, 46, -38), strength=.46, expo=.15),
             night=dict(hdri='cobblestone_street_night', yaw=290, sun=(1.2, 48, -40), strength=1.3, ground=.8),
             cloud=dict(hdri='kloofendal_48d_partly_cloudy_puresky', yaw=90, sun=(2.6, 42, -40), strength=1.05, ground=0, expo=-.3),
             room=dict(hdri='unfinished_office_8k', yaw=0, sun=(1.7, 52, -35), strength=.85))
MOUTH = json.load(open(V + '/mouth.json'))
def _m(k, t): a = MOUTH[k]; x = max(0, min(len(a) - 1.001, t * 24)); i = int(x); return a[i] + (a[i + 1] - a[i]) * (x - i)
def talk(t): return dict(open=float(_m('open', t)))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def snap(t, t0, d=.12): return ease((t - t0) / d)                          # bird moves: quick step 0 -> 1 at t0
def wave(t, f=1, p=0): return math.sin(2 * math.pi * (f * t + p))
def blink(t, *at): return max([0] + [1 - abs(t - a) / .09 for a in at if abs(t - a) < .09])
def pose(p): return {k: v for k, v in p.items() if k[0] != '_'}
def put(name, f, x, y, z=0, yaw=0, k=.01, tilt=0, roll=0, cast=(1, 1, 1)):
    F = Fig(cast); out = f(F)
    if F.P: F.build(name, (x, y, z), k, yaw, tilt, roll)                   # nothing drawn (e.g. dust that has settled): skip
    return out
def fill_light(s, e=2.1, side=-32, up=26):
    """big soft light that rides with the camera, so faces against bright windows stay readable. Skips the photo floor"""
    ld = bpy.data.lights.new('fill', 'SUN'); ld.energy = e; ld.angle = .9; ld.color = (1, .93, .85); l = bpy.data.objects.new('fill', ld); s.collection.objects.link(l); l.parent = s.camera; l.rotation_euler = (math.radians(-up), math.radians(side), 0)
    c = bpy.data.collections.new('nofill'); c.objects.link(bpy.data.objects['ground']); l.light_linking.receiver_collection = c; c.collection_objects[0].light_linking.link_state = 'EXCLUDE'
def run(nn, draw, cam, place='resto', yaw=None, props=None, fill=None, **over):
    """shotNN.py -- still PCT SPP t1,t2..  |  -- anim PCT SPP  (frames of shots.json)"""
    a = sys.argv[sys.argv.index('--') + 1:]; mode, pct, spp = a[0], int(a[1]), int(a[2]); P = {**PLACE[place], **over}; P['yaw'] = P['yaw'] if yaw is None else yaw
    fill = fill or ((1.5, -32, 26) if place == 'cloud' else (1.0, -32, 26))
    s = Q.world((lambda h: h if h.endswith('_8k') else h + '_8k')(P.pop('hdri')), P.pop('yaw'), samples=spp, pct=pct, **P); s.render.threads_mode = 'FIXED' if 'RTHREADS' in os.environ else 'AUTO'; s.render.threads = int(os.environ.get('RTHREADS', 4)); s.render.use_motion_blur = False; fill_light(s, *fill)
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
def sitter(t, who, x, y, yaw=-90, st=.42, p=0, f=None, name=None, cry=0, z=0, **kw):
    """sits on a pew seat at (x, y) (put pew() at the same y). cry 0..1 = sobs into a big hanky, shoulders shake"""
    sob = cry * .9 * abs(wave(t, 1.6, p)); ln, tw, hy, hp = 6 + 4 * cry + 3 * sob, 3 * wave(t, .21, p), 14 * wave(t, .17, p) * (1 - cry), 4 + 8 * cry + 5 * sob
    HM = Tr(*ap(Tr(0, 0, 47) @ Rz(tw) @ Ry(ln), (2.2, 0, 51.5))) @ Rz(tw + hy) @ Ry(hp) @ Sc(1.95) @ Tr(2.4, 0, 11.2); hk = [tuple(ap(HM, (10.6, s * 4.2, -8.2))) for s in (1, -1)]      # both hands at the mouth, eyes stay free
    base_ = dict(hip=(0, 0, 47), lean=ln, twist=tw, feet=((34, 10, 0, 0), (33, -9, 0, 0)), hands=((24, 11, 58), (24, -10, 58)) if not cry else hk, palm=((0, 0, -1), (0, 0, -1)) if not cry else ((-1, -.35, 0), (-1, .35, 0)), head=(hy, hp, 0), lid=(.08 + .9 * blink((t + p) % 2.7, .9)) if not cry else .45 + .3 * sob, brow=.9 * cry, st=st)
    def g(F):
        o = person(F, who, **(base_ | dress(who) | kw)); extra(F, who, o); f and f(F, o)
        if cry: _M = F.M; F.M = _M @ Tr(*ap(HM, (10.9, 0, -7.2))) @ Ry(hp); hanky(F, (0, 0, 0), t + p); F.M = _M; tears(F, o['head'], t + p, 1.2)
    put(name or who, g, x, y, z, yaw)
def row(y, w=330, x=0): put('pew', lambda F: pew(F, w), x, y, 0, -90)
# ------------------------------------------------------------------ the restaurant (place='resto')
TY, TOP, LADY = 2.15, .78, (.05, 2.98)                                       # table middle y, table top z, where she sits
def dinner(t, plate=1, seat=1, seats=0, vase=1, men=1, r=56):
    """their round table with cloth, two candles, wine, a rose, the menu, her plate; her red chair"""
    def f(F):
        rtable(F, r); [candle(F, (x, y, 78), t, i, 12) for i, (x, y) in enumerate(((-26, 30), (-20, -36)))]; glass(F, (-8, 40, 78)); vase and rosevase(F, (-34, 14, 78)); plate and dish(F, (-20, 0, 78), 15); men and menu(F, Tr(-36, -20, 78) @ Rz(12))
    put('table', f, 0, TY, 0, -90); seat and put('lchair', lambda F: rchair(F, k=1.15, high=112), LADY[0], LADY[1] + .06, 0, -90)
def lady(t, name='lady', x=LADY[0], y=LADY[1], z=0, yaw=-90, st=.05, bib_=0, fork=0, f=None, s=1.0, **k):
    """the hawk in her chair behind the table; breathes, looks, blinks. bib_=1 napkin on, fork=1 knife and fork in her wings. f(F, o) adds things. returns o"""
    base_ = dict(hip=(0, 0, 50 + .5 * wave(t, .4)), head=(3 * wave(t, .23), 6, 2 * wave(t, .31)), lid=max(.22, .97 * blink(t % 2.7, 1.2)), st=st, legs=0)
    if fork: base_ |= dict(hands=((40, 27, 90), (40, -27, 90)), tool=((.1, -.25, 1), (.1, .25, 1)))
    def g(F):
        o = hawk(F, s, **(base_ | k)); bib_ and bib(F, o)
        if fork: knife(F, o['face'][0] @ Tr(0, 0, 9), 1.5); fork_(F, o['face'][1] @ Tr(0, 0, 15), 1.7)
        f and f(F, o); return o
    return put(name, g, x, y, z, yaw)
DUOS = (('tourist', 'lady'), ('gran', 'poopman'), ('teen', 'jogger'), ('auntie', 'sculptor'))
def guests(t, spots=((-1.35, 4.1, 0), (1.4, 4.3, 2)), st=.45, **kw):
    """couples at small tables: (x, y, which couple). They chew, chat, look round, each in its own time. kw goes to both people (face, hands ...)"""
    for n, (x, y, d) in enumerate(spots):
        put('gt%d' % n, lambda F: (rtable(F, 34, 74), dish(F, (0, 18, 74), 11), dish(F, (0, -18, 74), 11), candle(F, (0, 0, 74), t, n, 9), glass(F, (14, 10, 74), .9)), x, y, 0, 90)
        for i, who in enumerate(DUOS[d % 4]):
            s = 1 - 2 * i; p = .6 * n + .33 * i; yw = 180 if s > 0 else 0; put('gc%d%d' % (n, i), lambda F: rchair(F, '#2a4a6a'), x + .60 * s, y, 0, yw); up = max(0, wave(t, .45, p))
            sitter(t, who, x + .56 * s, y, yw, st, p, name=f'g{n}{i}', **(dict(hands=((31, 13, 79 + 16 * up), (31, -13, 79)), feet=((30, 9, 0, 0), (29, -9, 0, 0)), open=max(0, .3 * wave(t, 1.3, p)), smile=.5) | kw))
def dye(F, i0, c, i1=None):
    """tints everything drawn since F.P index i0"""
    for j in range(i0, len(F.P) if i1 is None else i1): v, tt, col, m, rest = F.P[j]; F.P[j] = (v, tt, np.clip(np.asarray(col) * np.array(c), 0, 1), m, rest)
def courier(t, x=-.80, y=4.5, z=0, yaw=-70, bag=1, **k):
    """KEVIN IN THE CLOSED HELMET, nobody knows him: stands on his delivery bag by the door and looks at us"""
    bag and put('dbag', lambda F: dbag(F), x, y, z, yaw - 8)
    return put('courier', lambda F: kevin(F, 1, **(dict(head=(12 * wave(t, .3), 0, 0), pitch=2 * wave(t, .5)) | k)), x, y, z + .54 * bag, yaw)
def kevin(F, helm=0, **k):
    """brown cousin Kevin with his gold chain, tints himself. helm=1: closed moped helmet"""
    i = len(F.P); o = pigeon(F, .5, **(dict(chain=True, puff=1.12, lid=.5) | k)); dye(F, i, KEVIN); helm and helmet(F, o['head']); return o
def denise(F, bon=1, **k):
    """Denise, his wife: rosy brown, pink bonnet, gold hoops, lashes. She tints herself (no cast= in put)"""
    i = len(F.P); o = pigeon(F, .47, **(dict(lid=.2) | k)); dye(F, i, DENISE); bon and bonnet(F, o['head']); return o
# ------------------------------------------------------------------ home and app land (place='cloud')
HZ = 2.6
def home(y=2.4, x=0, nest=1, nx=-.35):
    """brick wall with the zinc gutter in the blue sky: birds stand IN the gutter at (x, y - .12, HZ - .10). Camera at about z HZ + .4 (3.0)"""
    put('gwall', lambda F: gutterwall(F), x, y, HZ, -90); nest and put('nest', lambda F: twignest(F), x + nx, y - .10, HZ - .06, -90)
def heaven(hole=None, seed=1, n=46, tint=(1.0, .74, .86)): put('cloudfloor', lambda F: cloudfloor(F, seed, n, hole=hole), 0, 0, 0, 0, cast=tint)
def appland(t, x=0, y=2.6, z=0, yaw=-90, hole=(0, 230, 120), f=None, k=1.0, **c):
    """pink clouds with the GIANT phone (cell). f(F) draws things inside its screen, in the phone's own cm (faces +x)"""
    heaven(hole=hole); put('cell', lambda F: cell(F, **c), x, y, z, yaw, k=.01 * k); f and put('inphone', f, x, y, z, yaw, k=.01 * k)
def hearts(t, x, y, z, n=7, seed=1, k=1.0, col=('#ff3f6e', '#ff9cc0'), w=.5):
    """hearts that rise and swing, loose, any t"""
    for i in range(n): r = np.random.RandomState(seed * 31 + i); u = (t * r.uniform(.45, .7) + i / n) % 1; put(f'hrt{seed}{i}', lambda F: heart(F, None, r.uniform(4, 9) * math.sin(math.pi * min(1, u * 1.3 + .05)) ** .6, col[i % 2]), x + w * r.uniform(-1, 1) + .05 * wave(t, .7, i * .3), y + .2 * r.uniform(-1, 1), z + 1.0 * u, -90 + 25 * wave(t, .5, i * .2), k=.01 * k)
