"""Look tests: python looktest.py -- <set> <out.jpg> [pct] [spp]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, bpy, time
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; k, out = a[0], a[1]; pct = int(a[2]) if len(a) > 2 else 36; spp = int(a[3]) if len(a) > 3 else 8; t0 = time.time()
s = W.setup(dict(field='field', cast='field', lake='lake', face='lake', lakeset='lake', bucket='bucket', far='sunset')[k], spp, pct); T.anim_setup(40)
if k == 'field': W.field(40); h = W.hook(); h.root.location = (0, 0, 4.9); m = W.me(); m.at(1, (-.2, 1.2, 0), 10, 'wave_a', 'open'); cam = ((.5, -5.6, 1.15), (.2, 4, 3.4), 24)
if k == 'cast':
    T.box('fl', (40, 40, .2), (0, 0, -.1), B.mat('F', '#8fd0c4', .8)); T.box('w', (40, .2, 20), (0, 5, 10), B.mat('Wl', '#f3c987', .9)); m = W.me(); m.at(1, (-2.0, 0, 0), 15, 'idle', 'smile'); q = W.me('me2', True); q.at(1, (-.7, .2, 0), 165, 'idle'); W.snag(q, 1, 1); c = W.mailman(); c.at(1, (.5, 0, 0), -10, 'idle', 'smile'); W.couch().location = (2.1, .4, 0); l = W.lady(); l.sit_at((1.8, .25, .5), -10, 'sit', 1, 'smile'); b = W.bill(1.0); b.location = (0, 0, 2.6); cam = ((.1, -7.4, 2.0), (.1, 0, 1.3), 30)
if k in ('lake', 'lakeset'): W.lake(40, keep=lambda x, y: abs(x) > 60 or y > 60); f = W.fisher(rz=28); cam = ((-6, -190, 26), (6, 0, 34), 24)
if k == 'lakeset': W.state(None, night=1); W.sun(None, 14, -34)
if k == 'face': W.lake(40, towers=True, pads=False); f = W.fisher(rz=20, rod_=False); W.hand(f.g, None, 'R', .2, 1); f.g.pose(ll=(90, 6), rl=(90, 6), lk=78, rk=78, ra=(95, 0), re=60, la=(24, 14), le=40); cam = ((10, -75, 78), (0, 0, 62), 26)
if k == 'bucket': W.bucket(40); W.camp(); m = W.me(); m.at(1, (.3, -8, .02), 160, 'stand'); W.crowd([(x, y, .02, z) for x, y, z in ((-3, 1, 10), (-5, 3, 30), (4, 2, -20), (6, 5, -30), (0, 6, 0), (-2, 9, 5), (3, 10, -10), (-8, 7, 40), (8, 9, -40), (1.5, 3, -5), (-1.6, -4.5, 20), (2.6, -5, -30), (3.9, -3, -10), (-3.6, -3.2, 35))]); cam = ((1.0, -13, 1.7), (0, 4, 5.4), 20)
if k == 'far': W.farland(40); m = W.me(); m.root.location = (0, 0, 520); cam = ((1.5, -4, 523.5), (0, 3, 519), 22)
s.camera = T.camera(Vector(cam[0]), Vector(cam[1]), lens=cam[2]); t1 = time.time(); W.finish(); A.lean_paths(s); s.frame_set(1); T.render(out); print(f'{k}: build {t1 - t0:.0f} s, render {time.time() - t1:.0f} s')
