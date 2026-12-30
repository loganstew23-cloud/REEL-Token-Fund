"""PIGEON 06 'The Courtroom'. pigeon-05 / 04 props + own props6.py. Each shot: draw(t), cam(t), run(nn, draw, cam, place).
  put(name, f, x, y, z=0, yaw=0, cast=)   f(F) adds parts in cm; x, y, z in metres. talk(t) = beak kwargs from mouth.json, t = VIDEO time (shot start T0 + t).
  THE SET: court(...) = bench, chair, witness stand, typist's desk in one call; jury(t, ...) = box with 12 people; judge(t, ...) = the judge at his bench; sill_(...)"""
import os, sys, math, json; HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.abspath(os.path.join(HERE, '..')); sys.path[:0] = [HERE, os.path.join(V, '../../pigeon2d')]; sys.path += [os.path.join(V, '../pigeon-05/blender'), os.path.join(V, '../pigeon-04/blender')]
import relief as Q, bpy; from relief import aim; from claybody import *; from props import *; from props5 import *; from props6 import *; from clay import _pf
PLACE = dict(bench=dict(hdri='music_hall_02_8k', yaw=90, sun=(2.2, 48, -40), strength=1.0),        # looking at a wall: judge, witness stand, typist
 jury=dict(hdri='music_hall_02_8k', yaw=0, sun=(2.2, 48, -40), strength=1.0),                       # green wall + door at the left: jury box
 room=dict(hdri='music_hall_02_8k', yaw=-90, sun=(2.2, 48, -40), strength=1.0),                     # tall windows, red sofas: lawyers, Tony, public
 hall=dict(hdri='music_hall_02_8k', yaw=180, sun=(2.2, 48, -40), strength=1.0))                     # the long way, gold ceiling, curtains: door scenes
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
def run(nn, draw, cam, place='bench', yaw=None, props=None, fill=(2.1, -32, 26), **over):
    """shotNN.py -- still PCT SPP t1,t2..  |  -- anim PCT SPP  (frames of shots.json)"""
    a = sys.argv[sys.argv.index('--') + 1:]; mode, pct, spp = a[0], int(a[1]), int(a[2]); P = {**PLACE[place], **over}; P['yaw'] = P['yaw'] if yaw is None else yaw
    s = Q.world(P.pop('hdri'), P.pop('yaw'), samples=spp, pct=pct, **P); s.render.threads_mode = 'FIXED' if 'RTHREADS' in os.environ else 'AUTO'; s.render.threads = int(os.environ.get('RTHREADS', 4)); s.render.use_motion_blur = False; fill_light(s, *fill)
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
# ------------------------------------------------------------------ the court
BY = 3.0                                                                   # front of the bench is here (m), it faces the camera
def judge(t, f=None, y=BY, st=.3, up=0, **kw):
    """the judge behind his bench. up 0 sits (hands on the desk) .. 1 stands. hands etc. in his frame: x ahead, desk top at z 60 of his frame, x 28 .. 50"""
    d = dict(hip=(0, 1.0 * wave(t, .25), 47 + 16 * up), lean=6 + wave(t, .3), hands=((36, 17, 63), (36, -17, 63)), head=(14 * wave(t, .15), 6, 2 * wave(t, .3)), lid=.32 + .9 * blink(t % 2.9, 1.3), st=st) | kw
    def g(F): o = person(F, 'judge', **d); extra(F, 'judge', o); f and f(F, o); return o
    return put('judge', g, 0, y + .48, BENCH_UP / 100, -90)
def court(y=BY, witness=1, desk_=1, chair=1):
    """bench at (0, y); witness stand at the right (1.62, y - .55); typist's desk at the left (-1.55, y - .75)"""
    put('bench', bench_, 0, y, 0, -90); chair and put('throne', throne, 0, y + .55, BENCH_UP / 100, -90)
    witness and put('stand', stand, 1.62, y - .55, 0, -90); desk_ and put('desk', lambda F: desk(F, 90, 50), -1.62, y - .75, 0, -90)
JURY = ('tourist', 'gran', 'teen', 'poopman', 'auntie', 'jogger', 'sculptor', 'lady', 'cousin', 'staff', 'oldman', 'niece')
def jury(t, y=2.9, x=0, st=.45, who=JURY, dx=.50, kw=None):
    """jury box + 12 people, 6 low in front, 6 high behind. kw = {index: dict of person() / sitter() arguments} for the ones that act"""
    put('jbox', jurybox, x, y, 0, -90)
    for i, w in enumerate(who): r = i // 6; c = i % 6; sitter(t, w, x + (c - 2.5) * dx, y + .78 * r, -90 + (6, -5, 3, -7, 5, -3)[c], st, .3 + .37 * i, name='j%02d' % i, z=.26 * r, **((kw or {}).get(i, {})))
def sill_(x=0, y=1.0, z=1.22, yaw=90, w=200): put('sill', lambda F: sill(F, w), x, y, z, yaw)
KEVIN = (2.1, 1.15, .50); WIFE = (2.5, 2.1, 1.55)                                 # cast= for Kevin (brown) and his wife (cream white)
