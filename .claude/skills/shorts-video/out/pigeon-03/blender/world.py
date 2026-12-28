"""PIGEON 03 'The Dog Park'. Clay cast (pigeon2d/clay.py heads, claybody.py bodies) in a photo park. Each shot: draw(t), cam(t), run(nn, draw, cam, place).
  put(name, f, x, y, z=0, yaw=0)   f(F) adds parts in cm; x, y, z in metres. talk(t) = beak kwargs from mouth.json, t = VIDEO time (shot start T0 + t)."""
import os, sys, math, json; V = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path[:0] = [os.path.join(V, '../../pigeon2d')]
import relief as Q, bpy; from relief import aim; from claybody import *
PLACE = dict(park=dict(hdri='noon_grass_8k', yaw=0), home=dict(hdri='anniversary_lounge_8k', yaw=90, sun=(1.2, 50, -40)))
MOUTH = json.load(open(V + '/mouth.json'))
def _m(k, t): a = MOUTH[k]; x = max(0, min(len(a) - 1.001, t * 24)); i = int(x); return a[i] + (a[i + 1] - a[i]) * (x - i)
def talk(t): return dict(open=float(_m('open', t)))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def snap(t, t0, d=.12): return ease((t - t0) / d)                          # bird moves: quick step 0 -> 1 at t0
def wave(t, f=1, p=0): return math.sin(2 * math.pi * (f * t + p))
def blink(t, *at): return max([0] + [1 - abs(t - a) / .09 for a in at if abs(t - a) < .09])
def pose(p): return {k: v for k, v in p.items() if k[0] != '_'}
def put(name, f, x, y, z=0, yaw=0, k=.01, tilt=0, roll=0): F = Fig(); out = f(F); F.build(name, (x, y, z), k, yaw, tilt, roll); return out
def run(nn, draw, cam, place='park', yaw=None, props=None, **over):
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
# ------------------------------------------------------------------ the park crowd: each one busy, all functions of time
def man_bench(t, x, y, yaw=-75, empty_leash=True, look=(12, 14), st=.4, bites=0):
    def f(F):
        bench(F); person(F, 'oldman', hip=(-9, 0, 53), lean=9, feet=((36, 11, 0, 0), (31, -13, 0, 0)), hands=((25, 9, 80), (24, -13, 62)), grip=(.6, .8), palm=((0, 0, 1), None), head=(look[0] + 5 * wave(t, .13), look[1] + 2 * wave(t, .3), 0), st=st, smile=.45, lid=.10 + .85 * blink(t % 3.1, 1.2)); bread(F, Tr(27, 9, 81) @ Rz(70), bites)
        if empty_leash: rope(F, (24, -13, 60), (40, -34, 2), 10, .9); F.tube([(40, -34, 1.5), (52, -30, 1.5), (60, -40, 1.5), (72, -36, 1.5)], .9, '#2f6fe0', 6); ring(F, (77, -38, 1.6), 6.5, 1.3, '#e0342e', 'z')
    put('bench', f, x, y, 0, yaw)
def boss_stroller(t, x, y, yaw=0, v=.7, st=.4):
    ph = t * v / (stride(24) / 100) + .1; r = -t * v / .094
    def f(F):
        p = pose(walk(ph, 24)); p['lean'] = 11; person(F, 'staff', **p, hands=((29, 12, 92), (29, -12, 92)), grip=(.95, .95), palm=((.2, 0, -1),) * 2, head=(0, 6, 0), st=st)
        F.M = Tr(83, 0, 0); stroller(F, r); F.M = Tr(85, 0, 46 + .4 * wave(t, 3)); dog(F, 'ugly', dogpose('ugly', 'sit'), sweater='#e0342e', st=st, head=(-55 + 15 * wave(t, .2), 0, 6), open=.12); F.M = np.eye(4)
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); put('stroller', f, x + t * v * c, y + t * v * s, 0, yaw)
def sniffers(t, x, y, yaw=0, st=.4):
    """sausage dog and poodle nose to tail, slowly turning"""
    for i, (b, r, a) in enumerate((('sausage', 34, 0), ('poodle', 30, 180))):
        q = math.radians(yaw + a + 8 * t + 90); d = .30; put(b, lambda F: dog(F, b, dogpose(b, 'sniffbutt') | (dict(neck=62) if b == 'sausage' else dict(neck=-20, nod=6)), wag=wave(t, 3.2, i * .3), head=(24, 4 * wave(t, 2.6, i * .4), 0), st=st), x + d * math.cos(q), y + d * math.sin(q), 0, math.degrees(q) - 90)
def fluffy(t, x, y, yaw, v=3.0, k=1.0, st=.36, **face):
    ph = t * v / (dstride('fluffy', True, k) / 100); f_ = dict(open=.75 + .2 * wave(ph, 1), sway=2.5 * wave(ph, 1, .2), ear=.35 + .4 * wave(ph, 1, .1)) | face
    put('fluffy', lambda F: dog(F, 'fluffy', dogpose('fluffy', 'run', ph, k), wag=wave(t, 2.4), st=st, **f_), x + t * v * math.cos(math.radians(yaw)), y + t * v * math.sin(math.radians(yaw)), 0, yaw)
# ------------------------------------------------------------------ home (yaw 90): the clay couch stands exactly over the couch of the photo
SEAT = .47                                                                 # z of paws / feet on the couch; seat centre line y about 1.95, x from -1.7 to .05
def home_couch(): put('couch', lambda F: couch(F, 190), -.82, 2.06, 0, -90)
