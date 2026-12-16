import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # EXAMPLE only (both houses furnished + a knock): python3 example_scene.py
import sets as Z; S, M = Z.S, Z.M
sc = S.Scene(Z.DUR)
L = Z.house(sc.L, 'L', sky=M.SKY_DAWN, sun=0.5, hour=7)
R = Z.house(sc.R, 'R', sky=M.SKY_DAWN, sun=0.5, hour=7, light=dict(bedroom=0.4, kitchen=0.6, living=0.5), cups=2)
b = L.down.add(Z.balanced(330)); b.key(0, pose='stand', dir=1)
p = L.down.add(Z.partner(560)); p.key(0, dir=-1)
k = L.down.add(Z.kid(450)); k.key(0, dir=-1)
g = R.up.add(Z.grinder(585)); g.key(0, y=M.seat_y(g), pose=('sit', dict(sb=72, eb=40, sa=64, ea=44, head=16, lean=12)))
w = R.up.add(Z.partner(330)); w.key(0, dir=1, pose=('point', dict(sb=95, eb=60)))
R.door.key(0, knock=1.0)
S.render([sc], None, preview_pngs={1.0: os.path.join(os.path.dirname(os.path.abspath(__file__)), 'renders', 'example.png')})
