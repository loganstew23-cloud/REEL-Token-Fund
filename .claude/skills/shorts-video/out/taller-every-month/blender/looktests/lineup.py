import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import world as W
import bpy
import toolkit as T, blocky as B
s = B.reset(spp=12, pct=50, blur=False); s.render.resolution_x = 2000; s.render.resolution_y = 1100
W.sky(clouds=False)
T.box('floor', (60, 40, 0.2), (0, 0, -0.1), W.walk_mat())
x = 0.0
for k, m in enumerate((0, 2, 4, 8, 12, 18)):
    x += 0.3 * W.hero_h(m); c = W.hero(m, f'hero{m}'); c.at(1, (x, 0, 0), 0, 'cool' if k % 2 else 'pockets', 'chill' if k % 2 else 'meh'); x += 0.3 * W.hero_h(m) + 0.25
for i in range(3): W.friend(i).at(1, (x + i * 1.0, 0, 0), 0, 'stand', ['grin', 'smirk', 'smile'][i])
x += 3.2
for i in range(3): W.girl(i).at(1, (x + i * 0.9, 0, 0), 0, 'wave_a' if i == 1 else 'stand', 'smile')
x += 2.9
W.mom().at(1, (x, 0, 0), 0, 'stand', 'smile'); W.barber().at(1, (x + 1.0, 0, 0), 0, 'stand', 'grin'); W.coach().at(1, (x + 2.1, 0, 0), 0, 'point', 'grin')
x += 3.2
for i in range(4): W.townie(i).at(1, (x + i * 0.9, 0, 0), 0, 'point' if i % 2 else 'stand', 'grin')
B.cam((x / 2 + 0.4, -24, 2.6), (x / 2 + 0.4, 0, 2.0), lens=40)
T.render(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'renders', 'look', 'lineup.jpg'))
