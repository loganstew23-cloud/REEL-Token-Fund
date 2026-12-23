"""Look tests: python looktest.py -- <set> <out.jpg> [pct] [spp]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, bpy, time
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; k, out = a[0], a[1]; pct = int(a[2]) if len(a) > 2 else 36; spp = int(a[3]) if len(a) > 3 else 8; t0 = time.time()
L = dict(cast='day', street='night', evening='evening', day='day', bridge='bridge', top='sunrise', hall='club', bath='morning')[k]; s = W.setup(L, spp, pct); T.anim_setup(40)
if k == 'cast':
    T.box('fl', (40, 40, .2), (0, 0, -.1), B.mat('F', '#8fd0c4', .8)); T.box('w', (40, .2, 20), (0, 5, 10), B.mat('Wl', '#f3c987', .9)); m = W.me(); m.at(1, (-1.0, 0, 0), 20, 'idle', 'smile'); q = W.me('me2', coat=False); q.at(1, (.35, 0, 0), -10, 'wave_a', 'open'); c = W.shade(); c.at(1, (1.6, .2, 0), -15, 'shrug'); d = W.shade('sh2'); d.at(1, pose='cheer'); W.lay(d, 1, (0.2, 1.4, .02), 0, 90, .01, 1.2); W.rim(d, 1, 0); cam = ((.3, -5.2, 1.7), (.3, 0, .95), 30)
if k in ('street', 'evening', 'day'):
    W.street(40, cross=16 if k == 'day' else None, wet=0 if k == 'day' else 1); m = W.me(); m.at(1, (0, 0, 0), 15, 'idle', 'smile'); c = W.shade(h=1.7); c.at(1, (1.3, .8, 0), -20, 'shrug'); cam = ((.4, -6.5, 1.7), (0, 12, 4.2), 25)
if k in ('street', 'evening', 'day'): W.face_light((-1.6, -3.2, 2.2), 90)
if k == 'street': W.rain(40)
if k == 'bridge': W.bridge(40); cam = ((-120, -330, 70), (0, -60, 108), 26)
if k == 'top': W.bridge(40); W.state(None, night=.15); p = W.TOP; m = W.me(); m.sit_at(p + Vector((-.6, -1.6, 0)), 0, 'sit', 1, 'smile'); c = W.shade(); c.sit_at(p + Vector((.7, -1.6, 0)), 0, 'sit', 1); cam = (p + Vector((1.5, -6.5, 1.6)), p + Vector((0, 0, .4)), 25)
if k == 'hall': W.hall(40); c = W.shade(); c.at(1, (0, 0, 0), 10, 'cheer'); m = W.me(); m.at(1, (-2.2, -2.6, 0), 40, 'stand', 'flat'); W.crowd([(x * .9 - 5.6, 4.5 + (i % 2) * .8, 0, 0) for i, x in enumerate(range(13))] + [(s_ * (6.8 + j), y * 1.1 - 4, .45 * (j + 1), 90 * -s_) for s_ in (-1, 1) for y in range(9) for j in range(3)]); cam = ((.8, -8.2, 2.4), (0, 2, 2.7), 24)
if k == 'bath':
    W.bathroom(); m = W.me(coat=False); m.at(1, (.72, .62, .03), 160, 'stand', 'flat'); r = W.me('refl', coat=False); r.at(1, (.72, 2.38, .03), 20, 'stand', 'flat'); c = W.shade(hat='fedora'); c.at(1, pose='wave_a'); W.wall_shadow(c, 1); cam = W.BATH_CAM
s.camera = T.camera(Vector(cam[0]), Vector(cam[1]), lens=cam[2]); t1 = time.time(); W.finish(); A.lean_paths(s); s.frame_set(1); T.render(out); print(f'{k}: build {t1 - t0:.0f} s, render {time.time() - t1:.0f} s')
