"""World checks: wide square (+ next town on the hill), south street + cat house, cast lineup, kitchen, bedroom. arg: which pct"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import world as W
import bpy
import toolkit as T, blocky as B, blocky_town as BT
which = sys.argv[-2]; pct = int(sys.argv[-1])
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'renders', 'look')
s = B.reset(spp=16, pct=pct, blur=False)
if which == 'square':
    W.sky(); W.town()
    B.cam((-4, -48, 14), (0, 10, 6), lens=22)
elif which == 'street':
    W.sky(); W.town(next_town_on=False)
    cat = W.cat('cat', 15); W.cat_lie(cat); cat['root'].location = (24, -46.5, 4.2); cat['root'].rotation_euler = (0, 0, math.radians(200))
    W.neighbour().at(1, (21.0, -37.6, 0), 180, 'shrug', 'worried')
    B.cam((10, -24, 6), (22, -44, 4), lens=24)
elif which == 'lineup':
    W.sky(clouds=False); W.town(street_on=False, next_town_on=False)
    cast = [W.me(), W.dad(), W.mom(), W.sis(), W.gym_bro(0), W.gym_bro(1), W.neighbour(), W.patterson(), W.cop(), W.kid(), W.townie(0), W.townie(3)]
    for k, c in enumerate(cast): c.at(1, (-6.6 + k * 1.2, -9, 0.05), 0, 'stand', 'smile')
    b = W.bee('bee', 1.0); b['root'].location = (7.9, -9.3, 1.2)
    p = W.pigeon('pig', 1.0); p['root'].location = (7.4, -9.4, 0.05)
    ct = W.cat('cat', 1.0); ct['root'].location = (8.6, -9.2, 0.05)
    g = W.gnome('gnome', 0.45); g.location = (9.2, -9.2, 0.05)
    B.cam((1.3, -20.5, 1.6), (1.3, -9, 1.0), lens=24)
elif which == 'kitchen':
    W.sky(); W.kitchen()
    pz = W.pizza('pizza', 0.2); pz.location = W.H['table_top']
    x, y, z, rz = W.H['seats'][0]; W.dad().sit_at((x, y, z), rz, 'sit', f=1, expr='smile')
    B.cam((1.6, 302.2, 1.8), (-0.2, 299.6, 0.9), lens=20)
elif which == 'bedroom':
    W.sky(night=True); W.bedroom()
    W.me().at(1, (80.2, 299.4, 0), -10, 'hold_nose', 'strain')
    B.cam((79.6, 298.35, 1.35), (80.2, 299.4, 1.3), lens=24)
T.render(os.path.join(OUT, f'{which}.jpg'))
