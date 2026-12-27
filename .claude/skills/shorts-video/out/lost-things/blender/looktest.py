"""One look at each piece of world.py.  /opt/bpy/bin/python looktest.py -- <piece> [pct] [spp]  -> renders/tmp/shot<2 letters>-f06.jpg
pieces: dogs cast back living livnight pile lane sunrise evening"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, bpy
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; p = a[0]; pct = int(a[1]) if len(a) > 1 else 36; spp = int(a[2]) if len(a) > 2 else 8
look = dict(dogs='day', cast='day', back='day', living='morning', livnight='indoor', pile='day', lane='day', sunrise='sunrise', evening='evening')[p]
s = W.setup(look, spp, pct); T.anim_setup(12)
if p == 'sunrise': W.state(None, 0.0, 0.3, 1.0)
if p in ('dogs', 'cast', 'back', 'lane', 'sunrise', 'evening'): W.lane(-24, 125)
if p == 'dogs':
    d = W.Dog('d1', (-.75, 0, 0), 0); d.stand(1); d.wag(1, 12)
    W.red_shoe((-.1, -1.0, 0), (0, 0, 40)); W.hair_clip((.5, -1.1, 0), (0, 0, 15), .8)
    d = W.Dog('d2', (.55, .1, 0), 90); d.stand(1, jaw=14); d.wag(1, 12)
    d = W.Dog('d3', (-.75, 1.7, 0), 25); d.sit(1)
    d = W.Dog('d4', (.2, 1.9, 0), 0); d.run(1, 12, (.0, 1.8, 0), (1.6, 1.4, 0))
    c = ((.3, -4.2, 1.5), (0, .8, .55), 34)
elif p in ('cast', 'back'):
    rz = 0 if p == 'cast' else 180
    for c_, x in ((W.me(), -.95), (W.kid(), .15), (W.cole(), 1.15)): A.plant(c_, 1, (x, 0, 0), rz + (8 if x < 0 else -8), 'stand', 'happy'); 
    c = ((.1, -5.2, 1.5), (.1, 0, .95), 38)
elif p in ('living', 'livnight'):
    W.living(p == 'livnight'); m = W.me(); A.plant(m, 1, (-.3, .25, 0), 10, 'stand', 'open'); d = W.Dog('d', (.95, .0, 0), 20); d.sit(1); c = ((.1, -4.6, 1.7), (0, 1, 1.45), 22)
elif p == 'pile':
    W.lane(-24, 62, far=False, trees=False); W.pile((0, 112, 4), 52, 80, n=1500, s=6.5, face=-90); m = W.me(); A.plant(m, 1, (0, 0, 0), 180, 'stand', None); c = ((.8, -6, 1.5), (0, 20, 9), 24)
elif p == 'lane': c = ((2.2, -9, 3.2), (-1.5, 10, 3.4), 24)
else: c = ((-1.6, -9, 2.2), (0, 14, 5.2), 24)
cam = T.camera(*c[:2], c[2]); W.finish(); A.render_block(s, '6', dict(a=6), os.path.join(W.HERE, 'look' + dict(dogs='dg', cast='ca', back='ba', living='li', livnight='ln', pile='pi', lane='la', sunrise='su', evening='ev')[p] + '.py'))
