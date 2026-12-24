"""Look tests: python looktest.py -- <set> <out.jpg> [pct] [spp]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, bpy, time
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; k, out = a[0], a[1]; pct = int(a[2]) if len(a) > 2 else 36; spp = int(a[3]) if len(a) > 3 else 8; t0 = time.time()
s = W.setup(dict(cabin='air', plane='air', eye='air', yard='gold').get(k, 'day'), spp, pct); T.anim_setup(40)
if k == 'town':
    W.town(40); c, m = W.king_seat(); W.meadows(); e = W.me(); e.at(1, (.3, 3.2, 0), 10, 'stand', 'smirk')
    for i, (x, y) in enumerate(((-2.0, 6.5), (1.9, 6.0), (-.6, 9.5), (2.6, 10.5), (-2.6, 12), (.8, 14))): W.bow(W.folk(i), 1, (x, y, 0), 180)
    cam = ((.3, -4.2, 1.5), (0, 20, 7.2), 22)
if k == 'cow': c, m = W.king_seat((0, 0, 0), 10); cam = ((3, -17, 6), (0, 0, 4.6), 26)
if k == 'face': c, m = W.king_seat((0, 0, 0), 10); c.jaw_to(1, .7); cam = ((2.2, -9, 7.6), (0, -1, 7.2), 30)
if k == 'eye':
    W.cabin(40); c = W.cow(110, (0, 0, 0)); bpy.context.view_layer.update(); w = W.window_c(1, 1); e = c.eye['R'].matrix_world.translation; c.root.rotation_euler = (0, 0, -1.5708); bpy.context.view_layer.update(); e = c.eye['R'].matrix_world.translation.copy(); c.root.location = Vector((w.x + 11.5, w.y, w.z)) - e
    m = W.me(); m.sit_at(W.seat(1, 2), 0, f=1, expr='open'); cam = ((-.9, w.y - .5, 2.1), w + Vector((0, .1, .1)), 24)
if k == 'cabin':
    W.cabin(40); W.meadows([(140, 60, -20, 50), (-160, 80, -10, 46)]); n = 0
    for r in range(5):
        for q in range(4): c = W.folk(n); c.sit_at(W.seat(r, q), 0, f=1, expr=('open', 'grin')[n % 2]); n += 1
    cam = ((0, -2.6, 2.35), (0, 6, 1.0), 22)
if k == 'plane': p = W.plane(); W.lamp(p, 1, 1); W.sea(40, -300, False); W.meadows([(-60, 160, 30, 40), (80, 260, -30, 60)]); cam = ((17, -26, 6), (0, 0, 0), 28)
if k == 'yard': W.granny_yard(40); g = W.granny(); g.at(1, (-1.5, 2.2, 0), 20, 'idle', 'smile'); q = W.goat(); q.at(1, (8.2, 1, 0), -70, 'wave_a', 'open'); cam = ((.6, -7.5, 2.3), (0, 2, 1.7), 24)
if k == 'yard2': W.granny_yard(40); W.sun(None, 34, 150); p = W.plane(); p.root.location = (0, -34, 3.1); cam = ((1, 3.5, 3.0), (0, -20, 1.8), 22)
if k == 'shop': W.shopfront(40); g = W.goat(); g.at(1, (-.8, -.6, 0), 25, 'hold', 'smile'); BT.hold(g, W.clipboard(), 'R', (0, 0, -1.1), (-1.5, 0, 0)); m = W.me(); m.at(1, (.9, -.8, 0), -30, 'hold', 'smile'); BT.hold(m, W.cone(), 'L', (0, 0, -1.1), (-1.5, 0, 0)); cam = ((.2, -6.6, 1.7), (0, 2, 2.0), 24)
if k == 'cast':
    T.box('fl', (40, 40, .2), (0, 0, -.1), B.mat('F', '#8fd0c4', .8)); T.box('w', (40, .2, 20), (0, 5, 10), B.mat('Wl', '#bfe4f4', .9))
    for i, (f, e) in enumerate(((W.me, 'smirk'), (W.granny, 'smile'), (W.goat, 'smile'), (W.chicken, 'smile'), (W.neighbour, 'flat'), (W.old_lady, 'angry'), (W.pilot, 'smile'), (W.baby, 'open'))): c = f(); c.at(1, (-2.1 + 1.4 * (i % 4), 0 if i < 4 else 2.4, 0 if i < 4 else 1.75), 12, 'idle', e)
    T.box('st', (8, 1.6, 1.75), (0, 2.4, .87), B.mat('F2', '#ffd0a0', .8)); cam = ((.2, -7.6, 2.4), (0, 0, 1.75), 30)
if k == 'props':
    T.box('fl', (40, 40, .2), (0, 0, -.1), B.mat('F', '#8fd0c4', .8))
    for i, o in enumerate((W.clipboard(1), W.cone(), W.cake(), W.bowl(), W.newspaper(), W.fork(), W.shoe(), W.handbag())): o.location = (-.75 + .5 * (i % 4), 0 if i < 4 else .9, (.12 if i < 4 else .5) + (.35 if i == 7 else 0)); 
    W.puddle((0, -.6, 0), .4); cam = ((.0, -2.6, 1.5), (0, .3, .45), 28)
if k == 'news': W.newspaper(); W.state(None); cam = ((.1, -1.6, .45), (0, 0, .4), 34)
if k == 'animals':
    T.box('fl', (40, 40, .2), (0, 0, -.1), B.mat('F', '#8fd0c4', .8)); g = W.goat(); g.at(1, (-.55, 0, 0), 12, 'wave_a', 'open'); h = W.chicken(); h.at(1, (.75, .2, 0), -14, 'hold', 'open'); cam = ((0, -3.8, 1.5), (0, 0, 1.05), 28)
if k == 'fold':
    T.box('fl', (40, 40, .2), (0, 0, -.1), B.mat('F', '#8fd0c4', .8)); m = W.me(); m.at(1, (-.7, 0, 0), 12, 'stand', 'smirk', **W.FOLD); g = W.goat(); g.at(1, (.8, .3, 0), -5, 'stand', 'smile'); W.bow(W.folk(3), 1, (0, 2.6, 0), 90); W.bow(W.folk(4), 1, (0, -.9, 0), 90); cam = ((0, -4.2, 1.6), (0, 0, .95), 28)
if k == 'milk':
    W.town(40, hills=False); W.sea(40); W.milk(40); n = W.neighbour(); n.at(1, (0, 3, 0), 10, 'hold', 'smile'); W.puddle((1.2, 1.6, 0), .8); W.puddle((-1.4, 4, 0), 1.2, 3); cam = ((.3, -2.6, 1.6), (0, 8, 3.0), 22)
s.camera = T.camera(Vector(cam[0]), Vector(cam[1]), lens=cam[2]); t1 = time.time(); W.finish(); A.lean_paths(s); s.frame_set(1); T.render(out); print(f'{k}: build {t1 - t0:.0f} s, render {time.time() - t1:.0f} s')
