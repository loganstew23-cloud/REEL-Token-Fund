"""Shot 6, day 3650. Top: he kneels, gives the child the pencil, the child draws its first line on the empty wall, the robots clap.
Bottom: the phone slips from his hand to the floor; he bends down slowly between all the rubbish and picks up only the phone."""
import life as L, math
from mathutils import Vector as V, Quaternion as Q
s = L.Shot(6)
A, K, R1, R2, B = s.man('A', 1), s.man('K', 1, k=.58), s.bot('R1', 1), s.bot('R2', 1, k=.62), s.man('B', 0)
K.o.o['head'].scale = (1.18,) * 3     # child: bigger head for its body
def step(b, foot, t0, t1, to, up=.05):
    a = V(b.G[foot](t0)); to = V((*to, b.ANK * b.k)); b.pose(t0, **{foot: a}); b.pose((t0 + t1) / 2, **{foot: a.lerp(to, .5) + V((0, 0, up))}); b.pose(t1, **{foot: to})
def hold(b, t, **P): b.pose(t, **P)
# ---------------- top: the hand-over
TAKE = .82; CL = 3.72; MEET = V((.075, 3.10, .80))
A.pose(0, p=(.56, 3.10), yaw=-90, h=.475, lean=8, nod=12, lfl=(.10, .36, -9), rfl=(-.10, -.40, -9), rk=(-.05, .3, -1), lk=(.1, 1, .5), lhl=(.10, .36, .06), rh=(.22, 3.06, .72))
A.pose(.42, lean=16, nod=8, rh=MEET - V((0, 0, .035))); A.pose(TAKE + .06, lean=16, nod=8, rh=MEET - V((0, 0, .035)))
A.pose(1.35, lean=5, nod=2, rh=(.24, 3.04, .58)); A.pose(2.2, lean=5, nod=2, rh=(.24, 3.04, .58))
ka = K.ANK * K.k
K.pose(0, p=(-.24, 3.10), yaw=90, nod=-6, lean=0, lf=(-.24, 3.16, ka), rf=(-.24, 3.04, ka), lh='rest', rh='rest')
K.pose(.40, rh='rest', nod=-6, lean=0); K.pose(TAKE - .06, lean=9, nod=6, rh=MEET + V((-.01, 0, .045))); K.pose(TAKE + .08, rh=MEET + V((-.01, 0, .045)), lean=9, nod=6)
pc = s.pencil(1); pc.o.scale = (1.25,) * 3
pc.hold(-1, TAKE + .15, A, 'rh', off=(0, .02, .0), rot=(12, 0, 0), blend=0); pc.hold(TAKE, 9, K, 'rh', off=(0, .012, -.045), rot=(0, 0, 0), blend=.06); pc.hold(1.0, 9, K, 'rh', off=(0, .01, .01), rot=(78, 0, 0), blend=.25); pc.hold(CL, 9, K, 'rh', off=(0, .01, -.03), rot=(0, -14, 0), blend=.25)
# ---------------- the child turns to the wall and draws, walking sideways away from him
D0, D1 = 1.35, 2.2
pts = [(.02 - .64 * i / 24, 3.592, .64 + .10 * i / 24 + .022 * math.sin(i * .62)) for i in range(25)]
K.pose(.95, yaw=90, p=(-.24, 3.10)); K.pose(1.28, yaw=172, p=(-.17, 3.23), lean=3, nod=0)
step(K, 'lf', .92, 1.10, (-.23, 3.23)); step(K, 'rf', 1.08, 1.26, (-.11, 3.23))
f = s.draw(1, pts, D0, D1, r=.006, emit=3.2)
K.pose(1.08, rhl=(-.08, .20, .30)); s.follow(K, 'rh', f, D0 - .05, D1 + .02, off=(0, -.172, -.045), n=16)
K.pose(D0, p=(-.17, 3.23)); K.pose(D1, p=(-.72, 3.23), yaw=172, lean=3, nod=0)
for i in range(3):
    a = D0 + .08 + i * .26; x = -.17 - .183 * (i + 1); step(K, 'lf', a, a + .13, (x - .06, 3.23), .03); step(K, 'rf', a + .13, a + .26, (x + .06, 3.23), .03)
# it turns round to him, stays; at the end it throws up both arms
K.pose(D1 + .22, rh=(-.62, 3.36, .74)); K.pose(2.75, yaw=62, p=(-.72, 3.20), rhl=(-.16, .10, .05), lhl='rest', nod=-4); step(K, 'rf', 2.36, 2.54, (-.75, 3.12)); step(K, 'lf', 2.52, 2.70, (-.69, 3.25))
K.pose(CL, rhl=(-.16, .10, .05), lhl='rest', nod=-4, lean=0, h=.522); K.pose(CL + .14, h=.49, rhl=(-.48, .12, .40), lhl=(.48, .12, .40)); K.pose(CL + .32, rhl=(-.44, .08, .80), lhl=(.44, .08, .80), nod=-10, lean=-3, h=.53, yaw=62); K.pose(CL + .4, yaw=38)
A.pose(CL - .1, lean=5, nod=2, rh=(.24, 3.04, .58)); A.pose(CL - .1, lhl=(.10, .36, .06)); A.pose(CL + .35, lean=10, nod=0, rh=(-.02, 2.92, .84), lhl=(.20, .56, .42))
# ---------------- robots: watch, tilt the head, clap
R1.pose(0, p=(-1.40, 2.62), yaw=52, nod=14, lean=3, turn=0); R1.pose(1.3, turn=0); R1.pose(1.9, turn=12, nod=16)
R2.pose(0, p=(1.24, 2.62), yaw=-52, nod=0)
tilt = {R1: L.Tr().key(2.15, 0).key(2.5, 17).key(3.45, 17).key(3.8, 0), R2: L.Tr().key(2.3, 0).key(2.65, -14).key(3.55, -14).key(3.9, 0)}
for b, t0, z, w in ((R1, 3.5, .40, .25), (R2, 3.66, .42, .25)):
    b.pose(t0, lhl='rest', rhl='rest'); b.pose(t0 + .3, lhl=(w, .36, z), rhl=(-w, .36, z)); t = t0 + .3
    while t < 4.6: t += .11; b.pose(t, lhl=(.04, .38, z), rhl=(-.04, .38, z)); t += .13; b.pose(t, lhl=(w, .36, z), rhl=(-w, .36, z))
@s.on
def heads(t):
    for b, q in tilt.items(): e = b.g['head']; e.rotation_quaternion = Q(b.J['face'], math.radians(q(t))) @ e.rotation_quaternion
# ---------------- bottom: the phone slips
SL, LAND, GR, UP = 2.08, 2.44, 3.22, 3.36; LOC = V((.10, 1.50, .010)); FE = dict(lf=(.74, 1.55, .045), rf=(.42, 1.58, .045))
TWO = dict(lhl=(.06, .32, .28), rhl=(-.06, .32, .28))
B.pose(0, **L.SEAT, lean=16, nod=46, **FE, **TWO); ph = s.phone(B)
for i in range(4): B.pose(.35 + i * .45, rhl=(-.06, .32, .28)); B.pose(.47 + i * .45, rhl=(-.06, .325, .30))
B.pose(1.75, **TWO, nod=46, lean=16); B.pose(SL, lhl=(.075, .31, .23), rhl=(-.075, .31, .21), nod=52, lean=17); B.pose(LAND, lhl=(.10, .33, .13), rhl=(-.12, .33, .12), nod=52, lean=17)
B.pose(2.58, lean=17, nod=44, yaw=-12, p=(.62, 2.12), h=.50, lhl=(.10, .33, .13), rhl=(-.12, .33, .12))
HAND = LOC + V((.055, .02, .042))
B.pose(GR - .05, lean=80, nod=8, yaw=-46, p=(.57, 2.06), h=.49, lh=(.72, 1.70, .56), rh=HAND); B.pose(UP, lean=80, nod=8, yaw=-46, p=(.57, 2.06), h=.49, lh=(.72, 1.70, .56), rh=HAND)
B.pose(4.0, lean=17, nod=46, yaw=-12, p=(.62, 2.12), h=.50, **TWO); B.pose(4.16, rhl=(-.06, .32, .28)); B.pose(4.27, rhl=(-.06, .325, .30)); B.pose(4.42, rhl=(-.06, .32, .28))
P0 = B.solve(SL); S0 = (V(P0['lh']) + V(P0['rh'])) / 2; END = L._eul((0, 0, 28)); q0 = [None]
@s.on
def fall(t):
    if t <= SL: return
    e = ph.e; m, q = e.location.copy(), e.rotation_quaternion.copy(); x = t - SL; T = LAND - SL
    if x < T: u = x / T; l = S0.lerp(LOC + V((.05, .06, 0)), u); l.z = S0.z + (LOC.z + .02 - S0.z) * u * u; r = q.slerp(END, u) @ Q((1, 0, 0), 2 * math.pi * (1 - (1 - u)) - 2 * math.pi * (u >= 1))
    else: v = min(1, (x - T) / .16); l = (LOC + V((.05, .06, 0))).lerp(LOC, v); l.z += .06 * 4 * v * (1 - v); r = END @ Q((0, 1, 0), .35 * math.sin(math.pi * v))
    if t > UP - .06:
        h = B.J['rh'] - V((.055, .02, .034)); w = L.smooth(UP, 3.95, t); l = h.lerp(m, w); r = END.slerp(q, L.smooth(UP, 3.75, t))
    e.location = l; e.rotation_quaternion = r
s.run()
