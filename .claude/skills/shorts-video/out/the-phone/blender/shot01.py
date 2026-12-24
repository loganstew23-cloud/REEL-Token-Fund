"""Shot 1, day 1: two identical flats, two identical men, same move. Then one puts the phone away and draws the first line; the other sits down."""
import life as L
s = L.Shot(1, bloom_room=1)
def enter(A):
    A.pose(0, p=(-.55, 1.75), yaw=20, nod=30, lh='rest', rhl=(-.10, .30, .30))
A, B = s.man('A', 1), s.man('B', 0)
for m in (A, B): enter(m)
PH = dict(rhl=(-.10, .30, .30))
# both: stand and look at the phone (1.1 s)
pa, pb = s.phone(A, 'rh'), s.phone(B, 'rh')
A.pose(1.1, nod=30, **PH)
# A: lowers it, walks to the toolbox, drops it in, takes the pencil, turns to the wall and draws
A.pose(1.35, nod=5); A.walk(1.2, 1.9, (-1.12, 1.45), yaw=-75)
A.pose(1.9, h=.90, lean=0, rhl=(-.12, .30, .10)); A.pose(2.25, h=.62, lean=38, nod=15, rh=(-1.5, 1.27, .30)); A.pose(2.5, h=.62, lean=38, nod=15, rh=(-1.5, 1.27, .24)); A.pose(2.85, h=.90, lean=2, nod=0, rhl=(-.15, .32, .25))
pa.off(2.42, 99, (-1.53, 1.26, .10), (0, 0, 20)); pa.glow.key(2.4, 1).key(2.6, 0)
pc = s.pencil(1).show(2.42); pc.o.scale = (1.7,) * 3; pc.hold(2.42, 99, A, 'rh', off=(0, .02, .02), rot=(78, 0, 0), blend=0)
A.walk(2.8, 3.55, (-.62, 3.02), yaw=180)
line = [(-.98, 3.592, 1.12), (-.20, 3.592, 1.12)]
f = s.draw(1, line, 3.75, 4.6); s.follow(A, 'rh', f, 3.72, 4.6, off=(0, -.13, 0)); A.pose(3.4, rhl=(-.15, .32, .25)); A.pose(4.6, p=(-.42, 3.02)); A.pose(5.0, rhl=(-.2, .2, .1), nod=-12)
s.bloom_at(3.85, (-.98, 3.6, 1.12), 2.6)
# B: goes to the sofa, falls into it, both hands on the phone
B.pose(1.2, nod=30, **PH); B.walk(1.2, 2.3, (.52, 1.62), yaw=5); B.pose(2.3, h=.90, lean=0, nod=30, **PH)
B.pose(2.45, h=.88, lean=12, p=(.52, 1.62)); B.pose(2.85, h=.47, lean=-14, nod=42, p=(.60, 2.10), yaw=-8, lf=(.72, 1.55, .045), rf=(.42, 1.58, .045)); B.pose(3.2, h=.50, lean=-6, nod=40, lhl=(.06, .32, .28), rhl=(-.06, .32, .28)); B.pose(4.6, lean=2, nod=48)
s.run()
