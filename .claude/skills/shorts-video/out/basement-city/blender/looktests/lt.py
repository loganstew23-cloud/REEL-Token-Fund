"""look tests: /opt/bpy/bin/python lt.py -- <scene> [pct] [spp]"""
import sys, os, math, random, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); t0 = time.time()
import world as W, toolkit as T, blocky as B, blocky_act as A, bpy
a = sys.argv[sys.argv.index('--') + 1:]; sc = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12; f = 30
if sc == 'shaft':
    s = W.setup('shaft', spp, pct); W.shaft(); W.statue(); W.ledge(); w = W.brick_wall(); [setattr(o, 'hide_render', True) for o, _ in w['loose']]; w['plug'].hide_render = True; m = W.me(); m.at(1, (.4, 3.6, 0), 180, 'stand', 'open', la=(35, 14), le=40); e = W.lantern(m, 'L'); T.anim_setup(60); W.upright(e, [1]); T.camera((1.6, 1.6, 4.4), (5, 60, -30), 21)
elif sc == 'base':
    s = W.setup('shaft', spp, pct); W.basement(); w = W.brick_wall(); m = W.me(); m.at(1, (-.45, -1.35, 0), 180, 'stand', 'determined', ra=(150, 10), la=(140, -10)); W.hammer(m); T.anim_setup(60); T.camera((1.0, -5.6, 1.7), (-.2, 0, 1.45), 24)
elif sc == 'back':
    s = W.setup('deep', spp, pct); W.basement(); w = W.brick_wall(); [setattr(o, 'hide_render', True) for o, _ in w['loose']]; w['plug'].hide_render = True; m = W.me(); m.at(1, (.2, -1.6, 0), 180, 'stand', 'shock', ra=(158, 4), re=26, la=(150, -20), le=30); W.hammer(m); T.anim_setup(60); T.camera((.7, 4.2, 1.6), (.3, -2, 1.3), 26)
elif sc == 'stair':
    s = W.setup('stair', spp, pct); pos = W.stair(); m = W.me(); p, rz = pos(12); m.at(1, p, rz, 'stand', 'worried', la=(40, 10), le=30); e = W.lantern(m, 'L'); T.anim_setup(60); W.upright(e, [1]); q, _ = pos(3, -.6); T.camera(q + W.Vector((0, 0, 2.6)), pos(16)[0] + W.Vector((0, 0, .6)), 24)
W.finish(); s.frame_set(1); print('build %.1fs' % (time.time() - t0)); s.cycles.max_bounces = 3; t0 = time.time(); T.render(os.path.join(os.path.dirname(os.path.abspath(__file__)), f'lt-{sc}.jpg')); print('render %.1fs' % (time.time() - t0))
