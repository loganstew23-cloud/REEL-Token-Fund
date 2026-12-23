"""Character test sheet: look at the blocky people without building a shot.
usage: /opt/bpy/bin/python charsheet.py -- <outdir> <views, comma list> [pct] [spp] [look]     look = 1 old | 2 new (default)
views: front q34 side back shut f:<expr> (faces, e.g. f:smile) w<frame> (walk) r<frame> (run) | walkvid runvid i<frame> idlevid (24 fps frames) | people people2 peopleback
cast: narrator (stolen-sun me()) + 2 townspeople."""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'out', 'stolen-sun', 'blender')); sys.path.insert(0, HERE)
a = sys.argv[sys.argv.index('--') + 1:]; out, views = a[0], a[1].split(','); pct = int(a[2]) if len(a) > 2 else 50; spp = int(a[3]) if len(a) > 3 else 16; look = int(a[4]) if len(a) > 4 else 2
if len(views) > 1:      # one process per view (world.py caches meshes per scene), 2 at a time
    import subprocess
    from concurrent.futures import ThreadPoolExecutor
    def one(v): r = subprocess.run([sys.executable, __file__, '--', out, v, str(pct), str(spp), str(look)], capture_output=True, text=True); return v, r.returncode, r.stderr[-600:] if r.returncode else ''
    bad = [x for x in ThreadPoolExecutor(2).map(one, views) if x[1]]; print('FAILED' if bad else 'all ok', *bad, sep='\n'); sys.exit(bool(bad))
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
B.LOOK = look
import world as W
os.makedirs(out, exist_ok=True)

def scene(w=1080, h=1080):
    s = B.reset(spp, pct, blur=False); B.sunny(elev=42, azim=-30, energy=3.2); s.render.resolution_x, s.render.resolution_y = w, h
    T.box('floor', (60, 60, .2), (0, 0, -.1), B.mat('Floor', '#8fd0c4', .8)); T.box('wall', (60, .2, 30), (0, 9, 15), B.mat('Wall', '#f3c987', .9))
    return s
def cast():
    return [W.me(), W.folk(0, 'town0'), W.folk(1, 'town1')]
def shot(s, name, loc, look_, lens, f=1):
    s.camera = T.camera(Vector(loc), Vector(look_), lens=lens); s.frame_set(f); T.render(os.path.join(out, name + '.jpg'))

for v in views:
    if v in ('front', 'q34', 'side', 'back'):
        s = scene(1280, 960); r = dict(front=0, q34=35, side=90, back=180)[v]
        for c, x in zip(cast(), (-1.25, 0, 1.25)): c.place((x, 0, 0), r); c.P('idle')
        shot(s, v, (0, -7.2, 1.25), (0, 0, .92), 58)
    elif v in ('people', 'people2', 'peopleback'):
        s = scene(1500, 800); k0 = 7 if v == 'people2' else 0
        for k in range(7): c = B.person(k0 + k); c.place(((k - 3) * 1.18, (k % 2) * .5, 0), 180 if v == 'peopleback' else 14 - 5 * k); c.P(['idle', 'wave_a', 'stand', 'pockets', 'shrug', 'idle', 'cool'][k]); c.set_face(*c.EXPR[['smile', 'grin', 'smirk', 'chill', 'open', 'happy', 'smile'][k]], key=False)
        shot(s, v, (0, -9.4, 1.35), (0, 0, .95), 44)
    elif v == 'shut' or v.startswith('f:'):
        s = scene(1500, 640); e = 'sleep' if v == 'shut' else v[2:]
        for c, x, h in zip(cast(), (-.85, 0, .85), (0, 0, 0)):
            c.place((x, 0, 1.62 - c.h), 12 * (x < 0) - 12 * (x > 0)); c.P('stand'); c.set_face(*c.EXPR[e], key=False)
        shot(s, 'face_' + e, (0, -5.2, 1.42), (0, 0, 1.36), 100)
    else:
        kind = v[0]; s = scene(1280, 720); T.anim_setup(48); cs = cast()
        for k, c in enumerate(cs):
            y = k * 1.3 - 1.0; x0 = -3.6 + 1.35 * k
            if kind == 'i':      # acting: idle, then poses with wind-up + settle
                c.place((k * 1.45 - 1.45, 0, 0), 8 - 8 * k); c.P('idle'); c.key(1); c.face(1, 'smile'); q = [('wave_a', 'wave_b', 'grin'), ('point', 'idle', 'open'), ('shrug', 'cool', 'smirk')][k]
                if look >= 2: c.act(12 + 2 * k, q[0], q[2]); c.act(22 + 2 * k, q[1]); c.act(30 + 2 * k, q[0]); c.act(41 + k, 'idle', 'smile'); c.gaze(1, 0, 0); c.gaze(24, 0, 0); c.gaze(26, (-1, 0, 1)[k], 0); c.gaze(36, (-1, 0, 1)[k], 0); c.gaze(38, 0, 0)
                else: [c.at(f, None, None, p, e) for f, p, e in ((12, q[0], q[2]), (22, q[1], None), (30, q[0], None), (41, 'idle', 'smile'))]
            elif kind == 'w': A.walk(c, 1, 48, (x0, y, 0), (x0 + 4.6, y, 0), period=12, expr='smile')
            else: B.run(c, 1, 48, (x0 - 3.4, y, 0), (x0 + 8, y, 0), period=8, expr='grin')
        for m in bpy.data.materials: m.cycles.emission_sampling = 'NONE'
        A.lean_paths(s); B.finish(); cam = ((0, -7.6, 1.45), (0, 0, .95), 52) if kind == 'i' else ((3.2, -9.0, 1.9), (0, 0, .85), 50)
        if v.endswith('vid'):
            s.camera = T.camera(Vector(cam[0]), Vector(cam[1]), lens=cam[2]); T.render_anim(os.path.join(out, v))
        else: shot(s, v, *cam, f=int(v[1:]))
print('done', out, views)
