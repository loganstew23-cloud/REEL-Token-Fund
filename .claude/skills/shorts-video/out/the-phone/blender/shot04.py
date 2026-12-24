"""Shot 4, day 365: he presses the core, steps back, the robot wakes, looks at its own hand, holds it out. He lays his hand on it. Below, light from above: he looks up once, then back down."""
import life as L, world as W
V = L.V; s = L.Shot(4)
A, B, R = s.man('A', 1), s.man('B', 0), s.bot('R1', 1)
CORE = (.925, 1.715, 1.315); SHOW = (.52, 1.60, 1.60); GIVE = (.47, 1.60, 1.19); ON = (.455, 1.575, 1.262)
# ---- robot: asleep, eyes flicker, head lifts, looks at its hand, then at him, holds the hand out
R.pose(0, p=(1.0, 1.9), yaw=-20, h=.905, lean=5, nod=34, turn=0, lh='rest', rh='rest')
R.eyes.key(0, -.021).key(.28, -.021).key(.34, .30).key(.46, -.01).key(.86, -.01).key(.92, .55).key(.98, .0).key(1.08, .0).key(1.2, 1).key(3.36, 1).key(3.62, 1.7).key(4.3, 1.25)
R.pose(1.12, nod=34, lean=5, yaw=-20, h=.905, turn=0); R.pose(1.55, nod=-4, lean=0, h=.92, yaw=-32, turn=-8)
R.pose(1.5, rhl=R.rest('rh')); R.pose(1.6, nod=-4, turn=-8)
R.pose(1.98, rh=SHOW, nod=22, turn=-26); R.pose(2.36, rh=(SHOW[0] + .035, SHOW[1] - .03, SHOW[2] - .03), nod=22, turn=-26); R.pose(2.66, nod=2, turn=-34, lean=0); R.pose(2.72, rh=GIVE, lean=4)
R.pose(3.30, rh=GIVE); R.pose(3.42, rh=(GIVE[0], GIVE[1], GIVE[2] - .014)); R.pose(3.60, rh=GIVE)
R.pose(3.40, nod=2); R.pose(3.85, nod=9)
# ---- builder: right hand on the core, press, two steps back, waits, slowly lays his hand on the robot's
yA = 1.56; x0, x1 = .44, -.03
A.pose(0, p=(x0, yA), yaw=78, h=.89, lean=7, nod=8, rh=CORE, lh='rest', lf=(x0 - .13, yA + .10, .045), rf=(x0 + .08, yA - .10, .045))
A.pose(.16, rh=CORE, lean=7); A.pose(.30, rh=(CORE[0] + .012, CORE[1] + .02, CORE[2]), lean=10); A.pose(.44, rh=CORE, lean=7, p=(x0, yA), nod=8, yaw=78)
A.pose(.62, rh=(.58, 1.58, 1.10)); A.pose(.95, rhl=(-.19, .08, -.10))
def step(f, t0, t1, a, b, z=.075):
    A.pose(t0, **{f: (*a, .045)}); A.pose((t0 + t1) / 2, **{f: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, .045 + z)}); A.pose(t1, **{f: (*b, .045)})
step('lf', .44, .74, (x0 - .13, yA + .10), (x1 - .15, yA + .10)); step('rf', .72, 1.02, (x0 + .08, yA - .10), (x1 + .09, yA - .10))
A.pose(1.0, p=(x1, yA), lean=1, nod=2, yaw=84); A.pose(1.22, lean=1, nod=2); A.pose(1.5, lean=-5, nod=-2); A.pose(2.0, lean=-2, nod=0); A.pose(2.75, lean=0, nod=6, rhl=(-.19, .08, -.10), p=(x1, yA))
A.pose(3.08, rh=(.30, 1.54, 1.33)); A.pose(3.42, rh=(ON[0], ON[1], ON[2] - .014), lean=6, nod=14); A.pose(3.60, rh=ON); A.pose(4.2, nod=9, lean=6, p=(x1 + .02, yA))
# ---- scroller: still. The light from above falls in, he looks up once, holds, goes back down
H = dict(lhl=(.06, .32, .28), rhl=(-.06, .32, .28)); D_ = dict(lhl=(.06, .33, .20), rhl=(-.06, .33, .20))
B.pose(0, **L.SEAT, lf=(.74, 1.55, .045), rf=(.42, 1.58, .045), lean=8, nod=46, turn=0, **H)
B.pose(3.58, lean=8, nod=46, yaw=-12, **H); B.pose(3.92, lean=-3, nod=-46, yaw=-46, **D_); B.pose(4.40, lean=-3, nod=-46, yaw=-46, **D_); B.pose(4.80, lean=9, nod=47, yaw=-12, **H)
s.phone(B)
# ---- light: the robot's own glow, and what of it reaches the flat below through the window and from above him
g = W.lamp('wake', (.74, 1.42, 1.42), 0, (.5, .76, 1), .12, p=s.room[1]); up = W.lamp('above', (.45, 1.75, 2.68), 0, (.55, .78, 1), .5, 'AREA', s.room[0], look=(.6, 2.1, 0))
fall = L.Tr().key(0, 0).key(1.0, 0).key(1.4, .22).key(3.36, .22).key(3.66, 1).key(4.35, 1).key(4.9, .4)
s.on(lambda t: (setattr(g.data, 'energy', 7 * max(0, R.eyes(t))), setattr(up.data, 'energy', 60 * fall(t)))); s.dim(0, 'moon').key(0, 1).key(1.0, 1).key(1.4, 1.2).key(3.36, 1.2).key(3.66, 2).key(4.35, 2).key(4.9, 1.4)
s.run()
