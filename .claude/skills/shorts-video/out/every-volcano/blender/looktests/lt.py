"""look tests: /opt/bpy/bin/python lt.py -- <scene> [pct] [spp]"""
import sys, os, math, random, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
t0 = time.time()
import world as W, toolkit as T, blocky as B, blocky_act as A, bpy
a = sys.argv[sys.argv.index('--') + 1:]; sc = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
rad = math.radians; f = 30
if sc == 'volc':
    s = W.setup('day', spp, pct); W.town(); W.my_house(); W.field(); m = W.me(); m.at(1, (-1, -5.5, 0), 0, 'point', 'shock'); T.anim_setup(60); T.camera((6, -62, 46), (0, 330, 52), 26)
elif sc == 'porch':
    s = W.setup('day', spp, pct); W.town(False); h = W.my_house(); W.porch_set(h); m = W.me(); m.at(1, (1.0, -1.75, .5 - .22), 90 - 130, 'sit', 'smile'); k = W.kid(); k.at(1, (2.9, -1.7, .5), -60, 'stand', 'grin'); T.anim_setup(60); T.camera((-2.2, -8.8, 2.1), (.6, -1.4, 1.75), 30)
elif sc == 'fly':
    s = W.setup('sky', spp, pct); W.lava_sea(); W.underlight(); W.city(); h = W.my_house(fly=True); W.porch_set(h); m = W.me(); m.at(1, (-.5, -2.4, .5), 10, 'wave_a', 'grin'); W.field(range(3, 14)); T.anim_setup(60); T.camera((26, -58, 26), (-4, 40, 6), 27)
elif sc == 'ash':
    s = W.setup('ash', spp, pct); W.lava_sea(); W.underlight(power=1.2); W.city(); h = W.my_house(fly=True); W.porch_set(h); W.ash_deck(75); W.black_snow(60, (-14, 14, -20, 14), (-5, 16)); m = W.me(); m.at(1, (-.5, -2.4, .5), 10, 'stand', 'worried')
    for k in range(4): W.garland((-4.7 + 0, -3.05, 3.1), (4.7, -3.05, 3.1), 7, .5, h, f'g{k}') if k == 0 else None
    W.light('pl', (0, -2.6, 2.6), 260, '#ffb45a', .5, h); T.anim_setup(60); T.camera((9, -22, 8), (-1, 8, 6), 28)
if sc in ('earth', 'pass'):
    import space as S
    s = S.setup('space', spp, pct); S.stars(3000, 9000, (4, 13)); e = S.earth(100); S.engines(e, 1, 8, 60)
    if sc == 'earth': T.camera((150, -520, 120), (45, 0, 0), 30)
    else: S.tail(e, 60); S.moon((-40, -190, -70), 27); S.ringed((-260, 520, 190), 120); T.camera((-190, -620, 120), (30, 0, 10), 26)
    T.anim_setup(60)
if sc == 'above':
    import space as S
    s = W.setup('above', spp, pct); W.ash_deck(-58, 60, 330, (-500, 500), (-60, 1300), (28, 70)); S.stars(3200, 9000, (4, 15), up=-4); h = W.my_house(fly=True); W.porch_set(h); m = W.me(); m.at(1, (-.5, -2.4, .5), 10, 'cheer', 'open'); W.city(60, 40); W.light('pl', (0, -2.6, 2.6), 260, '#ffb45a', .5, h); T.anim_setup(60); T.camera((14, -34, 5), (0, 14, 17), 24)
W.finish(); s.frame_set(f); c = s.cycles; c.max_bounces = 3; c.glossy_bounces = 2; c.use_adaptive_sampling = True; c.adaptive_threshold = .04; c.adaptive_min_samples = 4
s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('RTHREADS', '4')); t1 = time.time()
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), f'lt-{sc}.jpg'); T.render(out); print('built', round(t1 - t0), 's render', round(time.time() - t1), 's', out)
