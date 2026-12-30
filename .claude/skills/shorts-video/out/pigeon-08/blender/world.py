"""PIGEON 08 'God Quit'. pigeon-07 / 06 / 05 / 04 props + own props8.py. Each shot: draw(t), cam(t), run(nn, draw, cam).
  put(name, f, x, y, z=0, yaw=0, cast=)   f(F) adds parts in cm; x, y, z in metres. talk(t) = beak kwargs from mouth.json, t = VIDEO time (shot start T0 + t).
  THE SETS: place='cloud' (heaven(), desk_(), chair_(), tvs(), world_()), place='street' (photo street, +y down the road), place='room' (floor(), back(), side()), place='night' (hill, moons)."""
import os, sys, math, json; HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.abspath(os.path.join(HERE, '..')); sys.path[:0] = [HERE, os.path.join(V, '../../pigeon2d')]; sys.path += [os.path.join(V, '../pigeon-07/blender'), os.path.join(V, '../pigeon-06/blender'), os.path.join(V, '../pigeon-05/blender'), os.path.join(V, '../pigeon-04/blender')]
import relief as Q, bpy; from relief import aim; from claybody import *; from props import *; from props5 import *; from props6 import *; from props7 import *; from props8 import *; from clay import _pf
PLACE = dict(cloud=dict(hdri='kloofendal_48d_partly_cloudy_puresky', yaw=90, sun=(2.6, 42, -40), strength=1.05, ground=0, expo=-.3),
             street=dict(hdri='wide_street_01', yaw=0, sun=(3.2, 48, -45), strength=1.0),
             room=dict(hdri='unfinished_office_8k', yaw=0, sun=(1.7, 52, -35), strength=.85),
             night=dict(hdri='kloofendal_48d_partly_cloudy_puresky', yaw=90, sun=(.9, 40, 150), strength=.05, ground=0))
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
def run(nn, draw, cam, place='cloud', yaw=None, props=None, fill=None, **over):
    """shotNN.py -- still PCT SPP t1,t2..  |  -- anim PCT SPP  (frames of shots.json)"""
    a = sys.argv[sys.argv.index('--') + 1:]; mode, pct, spp = a[0], int(a[1]), int(a[2]); P = {**PLACE[place], **over}; P['yaw'] = P['yaw'] if yaw is None else yaw
    fill = fill or ((1.5, -32, 26) if place == 'cloud' else (2.1, -32, 26))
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
# ------------------------------------------------------------------ God's office on the cloud
KEVIN = (2.1, 1.15, .50); DTOP = .86                                       # cast= for Kevin (brown); height of God's desk
def heaven(hole=None, seed=1, n=46): put('cloudfloor', lambda F: cloudfloor(F, seed, n, hole=hole), 0, 0, 0, 0)
def desk_(x=0, y=2.2, yaw=-90, **k): put('gdesk', lambda F: goddesk(F, **k), x, y, 0, yaw)
def chair_(x=0, y=3.2, yaw=-90, k=1.0, **a): put('gchair', lambda F: armchair(F, k, **a), x, y, 0, yaw)
def world_(t, x, y, z=1.25, R=60, soup=0, spin=None, name='earth', **k): put(name, lambda F: earth(F, (0, 0, 0), R, 9 * t if spin is None else spin, soup, **k), x, y, z, -90)
TVW = ('tourist', 'lady', 'poopman', 'gran', 'teen', 'gary', 'auntie', 'staff', 'signlady', 'jogger', 'flyer', 'sculptor')
TVC = ('#ff7ab0', '#ffd24a', '#18a08a', '#8a4fd0', '#ff7a3c')
def tvs(t, x=0, y=3.6, z=.25, cols=4, rows=3, yaw=-90, st=.42, who=TVW, face=None, dx=.42, dz=.52, name='tvs'):
    """wall of little TVs, each with a real head that looks, blinks, talks a little in its own time; Gary frowns. face(i, who) -> dict to change one"""
    for r in range(rows):
        for c in range(cols):
            i = r * cols + c; w = who[i % len(who)]; p = .37 * i; f = dict(head=(16 * wave(t, .3, p), 4 * wave(t, .4, p), 5 * wave(t, .25, p)), smile=.7, open=max(0, .5 * wave(t, 1.1, p)), lid=.05 + .9 * blink((t + p) % 2.6, 1.0), brow=.4)
            if w == 'gary': f = dict(head=(4 * wave(t, .2), 7, 0), smile=-.8, brow=-1, lid=.28, open=0)
            f |= face(i, w) if face else {}; put(f'{name}{i}', lambda F: tv(F, np.eye(4), w, TVC[(i * 2 + r) % 5], st, **f), x + (c - (cols - 1) / 2) * dx, y + .03 * ((i * 7) % 3), z + r * dz, yaw + 4 * ((i * 5) % 3 - 1))
def hero8(F, s=.5, hal=1, y=0, roll=14, pitch=-8, up=1.6, **k):
    """hero() with God's halo (02 to 43)"""
    o = hero(F, s, **k); hal and halo(F, o['head'], y, roll, pitch, up); return o
def flyer_(t, who, x, y, z, yaw=-90, k=1.0, p=0, st=.45, name=None, f=None, wk=1.0, **kw):
    """a person in the air with little wings: legs swim, arms out, up and down a little. x, y, z = where the feet would be"""
    b = wave(t, .8, p); a = wave(t, 2.6, p)
    def g(F):
        o = person(F, who, **(dict(lean=16 + 4 * b, head=(12 * wave(t, .3, p), -8, 0), feet=((-14 + 9 * wave(t, 1, p), 9, 6, 35), (-8 - 9 * wave(t, 1, p), -9, 10, 35)), hands=((14, 46, 98 + 8 * b), (14, -46, 98 - 8 * b)), palm=((0, 0, -1), (0, 0, -1)), smile=1, open=.55 + .3 * b, brow=1, st=st) | dress(who) | kw)); extra(F, who, o); wings(F, o['torso'], wk, a); f and f(F, o); return o
    return put(name or 'fly' + who, g, x, y, z + .05 * b, yaw, k=.01 * k)
# ------------------------------------------------------------------ rooms (place='room')
WY = 2.6
def floor(col='#c98a5a'): put('carpet', lambda F: carpet(F, col=col), 0, 0, 0, 0)
def back(kind='wall', y=WY, t=0, x=0, **k): put('back', lambda F: winwall(F, t=t, **k) if kind == 'win' else wall(F, **k), x, y, 0, -90)
def side(s=1, x=2.6, y=1.5, **k): put('side%d' % s, lambda F: wall(F, **k), s * x, y, 0, 180 if s > 0 else 0)
