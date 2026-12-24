"""Shot 9, day 10000 -> 1: he gets up, walks to the wall, draws one line, his room becomes blueprint. The old calendar page falls: day 1. Same picture as shot 1, so it loops."""
import life as L, world as W, math, bpy
s = L.Shot(9, bloom_room=0); V = L.V
# ---- top: they listen
A, K = s.man('A', 1), s.man('K', 1, k=.97); R2 = s.bot('R2', 1, k=.62)
A.pose(0, **L.SEAT, lean=20, nod=25, lhl=(.12, .38, .06), rhl=(-.12, .38, .06), lf=(.74, 1.55, .045), rf=(.42, 1.58, .045)); A.pose(3.4, nod=25, lean=20); A.pose(4.3, nod=-12, lean=8)
K.pose(0, p=(-.45, 2.9), yaw=40, nod=8); K.pose(3.4, nod=8); K.pose(4.2, nod=26)
R2.pose(0, p=(-1.6, .95), yaw=40, nod=12); R2.pose(3.6, nod=12); R2.pose(4.2, nod=-6)
# ---- bottom
B = s.man('B', 0); R = s.bot('R1', 0); ph = s.phone(B); ph.glow.key(0, 0); ph.off(-1, 99, (.98, 2.15, .47), (0, 0, -20)); s.door[0].ang.key(0, 80)
R.pose(0, p=(-.12, 1.45), yaw=70, nod=8, turn=42); R.pose(.5, turn=42); R.pose(1.0, turn=0); R.walk(.55, 1.75, (-1.38, 1.95), yaw=75); R.pose(2.6, yaw=75, nod=4); R.pose(3.5, yaw=135); R.pose(4.0, nod=4); R.pose(4.7, nod=-10)
PEN = (-.14, .34, .20)
B.pose(0, **{**L.SEAT, 'yaw': -35}, lean=8, nod=-8, rhl=PEN, lhl=(.12, .36, .06), lf=(.74, 1.55, .045), rf=(.42, 1.58, .045)); B.pose(.35, lean=8, nod=20, yaw=-35, rhl=PEN)
# up: lean over the feet, push, stand, small old steps to the wall
B.pose(.55, p=(.62, 2.12), h=.50, lean=10); B.pose(.95, p=(.60, 1.90), h=.60, lean=42, nod=5, lhl=(.13, .34, .02)); B.pose(1.45, p=(.56, 1.56), h=.885, lean=12, nod=5, yaw=-12, rhl=PEN, lhl='rest', lfl='rest', rfl='rest')
B.walk(1.45, 2.65, (-.52, 1.62), yaw=180 + 80); B.walk(2.6, 3.35, (-.60, 3.02), yaw=180)
B.pose(1.8, lean=12, nod=8); B.pose(3.2, lean=6, nod=0, rhl=PEN); f = s.draw(0, [(-.98, 3.592, 1.12), (-.20, 3.592, 1.12)], 3.62, 4.45); s.follow(B, 'rh', f, 3.58, 4.45, off=(0, -.13, 0)); B.pose(3.6, p=(-.60, 3.02)); B.pose(4.45, p=(-.26, 3.0), lean=5, yaw=180); B.pose(4.8, rhl=(-.2, .2, .1), lean=0, nod=-8); B.pose(5.0, yaw=180, p=(-.26, 3.0)); B.pose(5.55, yaw=375, p=(-.24, 2.9), nod=-24)
s.bloom_at(3.75, (-.98, 3.6, 1.12), 2.6)
pc = s.pencil(0); pc.o.scale = (1.7,) * 3; pc.hold(-1, 99, B, 'rh', off=(0, .02, .055), rot=(5, 0, 0), blend=0); pc.hold(3.0, 99, B, 'rh', off=(0, .02, .02), rot=(78, 0, 0), blend=.5)
pk = s.pencil(1); pk.hold(-1, 99, K, 'rh', rot=(80, 0, 0), blend=0)
# the lamp comes back with the line
m = s.lamps[(0, 'main')][0][0]; s.on(lambda t: setattr(m.data, 'energy', 95 * L.smooth(3.9, 4.6, t) * (.55 + .45 * ((int(t * 24) * 7) % 5 > 0) if t < 4.35 else 1)))
# calendar: a loose page with 10000 swings off and falls, 1 is under it
r = s.room[0]; e = W.link(bpy.data.objects.new('page', None), r); e.location = (1.92, 3.58, 1.99); W.box('pg', (-.18, -.003, -.37), (.18, 0, 0), W.mat('paper'), e, 0); n = s.num[0]; n.data.body = '1'; n.data.size = W.CAL[1]; W.number(10000, (0, -.005, -.19), W.CAL[5], W.mat('ink'), e)
g = s.prop(e); g.at(4.62, (1.92, 3.58, 1.99), (0, 0, 0)).at(4.8, (1.90, 3.50, 1.96), (-28, 0, 4)).at(5.05, (1.78, 3.32, 1.55), (-62, 16, 20)).at(5.3, (1.98, 3.18, 1.05), (-40, -18, -8)).at(5.62, (1.90, 3.1, .3), (-80, 5, 10))
s.run()
