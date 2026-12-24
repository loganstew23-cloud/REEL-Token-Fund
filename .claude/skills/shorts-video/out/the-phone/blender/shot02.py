"""Shot 2, day 30: the first metal leg stands on its own. He steps back, proud; it falls over and breaks. He sinks, waits, kneels down and puts the first piece back."""
import life as L, math, bpy
from mathutils import Vector as V, Quaternion as Q
W = L.W; sm = L.smooth; UP = V((0, 0, 1))
s = L.Shot(2)
A, B = s.man('A', 1), s.man('B', 0); R = s.bot('R1', 1, built=0); R.pose(0, p=(1.0, 1.9), yaw=-17); R.eyes.key(0, 0)
# ------------------------------------------------ the leg: 0 foot, 1 shin, 2 knee, 3 thigh, each on its own empty
RL, QB = V((1.0, 1.9, 0)), Q(UP, math.radians(-17)); CEN = {0: V((.11, -.05, .04)), 1: V((.11, 0, .30)), 2: V((.11, 0, .525)), 3: V((.11, 0, .725))}; src = W.robot(None, (0, 0, 0), 0, 4); E = {}
for i in range(24):
    for o in src['ghost'][i]: bpy.data.objects.remove(o)
    if i > 3: continue
    e = E[i] = W.link(bpy.data.objects.new(f'piece{i}', None), s.room[1]); e.rotation_mode = 'QUATERNION'
    for o in src['real'][i]: o.parent = e; o.location = -CEN[i]
HOME = {i: RL + QB @ c for i, c in CEN.items()}; ANK = RL + QB @ V((.11, 0, .095))
FD = V((-.95, -.31, 0)).normalized(); AX = UP.cross(FD)          # falls to the left, towards him, a little to the camera
T0, TC = 1.18, 1.66; TG, TP = 3.00, 3.42                          # starts to tip, hits the floor; shin lifted, shin in place
def tilt(t):
    w = 1.6 * math.sin((t - .82) * 21) * sm(.82, 1.0, t) * (1 - sm(1.1, 1.25, t)); x = max(0, min(1, (t - T0) / (TC - T0))); return math.radians(w + 90 * (.12 * x + .88 * x**2.6))
def rigid(i, t): q = Q(AX, tilt(t)); return ANK + q @ (HOME[i] - ANK), q @ QB
def lying(a, roll=0): d = V((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)); return Q(d, math.radians(roll)) @ UP.rotation_difference(d) @ QB     # long axis points to angle a on the floor
REST = {1: (V((.84, 1.70, .078)), lying(188, 0)), 3: (V((.33, 1.42, .086)), lying(210, 0))}
def bounce(x, a, b, h):      # two hops after the hit
    return 4 * h * (x / a) * (1 - x / a) if x < a else 4 * h * .28 * ((x - a) / b) * (1 - (x - a) / b) if x < a + b else 0
KN = V((-.06, 1.36, .055))
def fall(i, t):
    if t <= TC: return rigid(i, t)
    p, q = rigid(i, TC); x = t - TC
    if i == 2:
        d = KN - p; d.z = 0; n = d.normalized(); u = 1 - (1 - min(1, x / .85))**2.4; ax = UP.cross(n); roll = Q(ax, d.length * (u - 1) / .055) @ V((1, 0, 0)).rotation_difference(ax)
        z = p.z + (KN.z - p.z) * sm(0, .2, x) + bounce(x, .24, .14, .10); return V((p.x + d.x * u, p.y + d.y * u, z)), q.slerp(roll, sm(0, .2, x))
    a, b = REST[i]; k = 1 - (1 - min(1, x / .42))**2.2; r = p.lerp(a, k); r.z = p.z + (a.z - p.z) * sm(0, .25, x) + bounce(x, *((.24, .15, .085) if i == 3 else (.19, .12, .05))); return r, q.slerp(b, k)
def piece(i, t):
    if i == 0:      # the foot jerks when the ankle breaks, then stays
        x = t - 1.32; a = 7 * math.exp(-9 * x) * abs(math.cos(17 * x)) if x > 0 else 0; a = a * sm(0, .05, x) if x > 0 else 0
        q = Q(AX, math.radians(a)); c = HOME[0] + FD * .055 - V((0, 0, .04)); return c + q @ (HOME[0] - c), q @ QB
    if i == 1 and t > TG:
        a, b = fall(1, t); u = sm(TG, TP, t); r = a.lerp(HOME[1], sm(TG + .06, TP, t)); r.z = a.z + (HOME[1].z + .012 - a.z) * sm(TG, TG + .34, t) + .05 * math.sin(math.pi * sm(TG, TP, t)) - .012 * sm(TP, TP + .08, t); return r, b.slerp(QB, sm(TG + .02, TP - .03, t))
    return fall(i, t)
def grow(i, t, a, d=.45):      # its blueprint lines come back where the metal is gone
    for o in R.parts[i][1]: u = sm(a, a + d, t); o.data.bevel_factor_end = max(.0001, u); o.hide_render = u <= 0 or (i == 1 and t > TP)
def leg(t):
    for i in E: E[i].location, E[i].rotation_quaternion = piece(i, t)
    for o in R.parts[0][1]: o.hide_render = True
    for i in (1, 2, 3): grow(i, t, 1.62 + .1 * i)
s.on(leg)
L.light(s, 1, 'leg', (.55, .35, .55), 5, (.80, .90, 1), .35, 'AREA', look=(.95, 1.85, .35))      # small soft light so the dark metal reads on a phone
# ------------------------------------------------ the builder
Y = 1.98; grip = lambda i, z, sd: (lambda t: (lambda p, q: p + q @ V((0, 0, z)) - AX * sd * .098)(*piece(i, t)))
gr, gl = grip(3, .07, -1), grip(3, -.02, 1)       # right hand on the camera side, left hand behind
A.pose(0, p=(.70, Y), yaw=88, lean=20, nod=18, h=.88, lf=(.66, 2.09, .045), rf=(.52, 1.90, .045), rh=gr(0), lh=gl(0)); A.pose(.28, p=(.70, Y), lean=20, nod=18, h=.88, rh=gr(0), lh=gl(0), yaw=88)
A.pose(.52, rh=gr(0) + V((-.09, -.10, .03)), lh=gl(0) + V((-.10, .07, .05)), lean=12, nod=16)                                       # lets go, hands stay open next to it
A.pose(.42, rf=(.52, 1.90, .045)); A.pose(.56, rf=(.28, 1.88, .12)); A.pose(.70, rf=(.02, 1.88, .045), lf=(.66, 2.09, .045)); A.pose(.84, lf=(.42, 2.10, .12)); A.pose(.98, lf=(.17, 2.10, .045)); A.pose(.40, p=(.70, Y))
hips = dict(lhl=(.13, .02, .07), rhl=(-.13, .02, .07), le=(1, -.25, .1), re=(-1, -.25, .1))
A.pose(0, le=(.45, -.5, -1), re=(-.45, -.5, -1)); A.pose(.55, le=(.45, -.5, -1), re=(-.45, -.5, -1))
A.pose(1.02, p=(.08, Y), yaw=52, lean=-5, nod=-6, h=.895, **hips); A.pose(1.34, p=(.08, Y), yaw=52, lean=-6, nod=-6, h=.895, **hips)      # proud
A.pose(1.60, p=(.13, Y), yaw=70, lean=14, nod=0, h=.82, lhl=(.16, .42, .38), rhl=(-.18, .44, .32), le=(.45, -.5, -1), re=(-.45, -.5, -1)); A.pose(1.76, p=(.07, Y), yaw=70, lean=-3, nod=12, h=.84, lhl=(.18, .34, .46), rhl=(-.20, .36, .40))      # too late
down = dict(p=(.08, Y), yaw=70, lean=15, nod=42, h=.865, lhl=(.13, .13, -.13), rhl=(-.13, .13, -.13)); A.pose(2.12, **down); A.pose(2.42, **down)      # shoulders sink
# kneels, takes the shin with both hands, puts it on the foot
A.pose(2.42, lf=(.17, 2.10, .045), rf=(.02, 1.88, .045), lk=(.12, 1, .2), rk=(-.12, 1, .2)); A.pose(2.58, lf=(.40, 2.12, .13)); A.pose(2.74, lf=(.66, 2.13, .045)); A.pose(2.70, rf=(.02, 1.88, .045)); A.pose(2.92, rf=(.10, 1.90, .06), rk=(-.05, 1, -1.2))
def shin(z, sd, a, b):      # palms on both faces while it lies there; on his own side of it once it stands, so the metal stays visible
    def f(t): w = sm(TG + .05, TP - .05, t); p, q = piece(1, t); return p + q @ V((0, 0, z)) - AX * sd * (.098 + (a - .098) * w) + V((FD.x, FD.y, 0)) * b * w
    return f
sr, sl = shin(.07, -1, .045, .095), shin(-.03, 1, .085, .055); g0, g1 = sr(TG), sl(TG)
A.pose(2.92, p=(.40, Y), yaw=84, h=.45, lean=44, nod=12, rh=g0 + V((0, -.03, .05)), lh=g1 + V((0, .03, .05))); A.pose(TG, p=(.41, Y), h=.44, lean=46, nod=12)
s.follow(A, 'rh', sr, TG, TP + .1); s.follow(A, 'lh', sl, TG, TP + .1)
A.pose(TP, p=(.47, Y), h=.47, lean=40, nod=0, yaw=84); e0, e1 = sr(TP + .2), sl(TP + .2)
A.pose(3.60, rh=e0, lh=e1, p=(.47, Y), h=.47, lean=40, nod=0); A.pose(3.88, rh=e0 + V((-.13, -.05, .05)), lh=e1 + V((-.12, .03, .04)), p=(.44, Y), h=.48, lean=24, nod=14)      # lets go again, more careful
# ------------------------------------------------ the scroller: only his thumb moves
B.pose(0, **L.SEAT, lean=2, nod=46, lf=(.74, 1.55, .045), rf=(.42, 1.58, .045), lhl=(.06, .32, .28), rhl=(-.06, .32, .28)); ph = s.phone(B); B.breathe = .5
th = W.link(bpy.data.objects.new('thumb', B.o.o['head'].data.copy()), ph.e); th.scale = (.085, .20, .085)
def thumb(t): x = (t + .25) % .8; y = -.030 + .055 * sm(.10, .26, x) - .055 * sm(.42, .72, x); th.location = (-.030, y - .012, .014 + .012 * sm(.28, .42, x) * (1 - sm(.6, .75, x))); th.rotation_euler = (0, 0, -.45)
s.on(thumb)
s.run()
