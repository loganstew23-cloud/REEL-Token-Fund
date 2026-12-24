"""Shot 5, day 1000. Top: robot 1 brings the next torso to the bench, two people finish small robot 2. Bottom: the door opens, someone with a suitcase
waits for a look, gets none, goes; dark. Top again: robot 2 wakes up and waves, the two high-five over its head."""
import math
import life as L
W, V = L.W, L.V
s = L.Shot(5); up, dn = s.room[1], s.room[0]
# ---------------------------------------------------------------- props
def suitcase(room):
    """Hard-shell travel case, origin = the handle grip, long side along y."""
    e = W.link(L.bpy.data.objects.new('suitcase', None), room); m = W.mat('case', rgb=(.30, .35, .44), rough=.4, coat=.3); d = W.mat('casedark', rgb=(.05, .065, .10), rough=.4)
    W.box('case', (-.085, -.24, -.60), (.085, .24, -.07), m, e, .035)
    for y in (-.15, -.05, .05, .15): W.box('rib', (-.093, y - .014, -.555), (.093, y + .014, -.115), m, e, .006)
    W.box('seam', (-.006, -.246, -.606), (.006, .246, -.064), d, e, .004)
    for y in (-.075, .075): W.box('post', (-.013, y - .011, -.075), (.013, y + .011, .006), d, e, .004)
    W.box('grip', (-.014, -.086, -.012), (.014, .086, .014), d, e, .008); return s.prop(e)
def torso(room, k=.86):
    """The next robot's chest: same shape as the torso of the kit robot, origin = its middle."""
    e = W.link(L.bpy.data.objects.new('newtorso', None), room); q = [p for p in W.PARTS if p[0] == 'torso'][0]; c, _ = W._edges(q); o = W.mesh('ntorso', [(v - V((0, 0, 1.345))) * k for v in c], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], W.mat('shell'), e, smooth=True)
    b = o.modifiers.new('b', 'BEVEL'); b.width = .04; b.segments = 5; j = W.mat('joint'); W.box('nplate', (-.13 * k, -.132 * k, -.105 * k), (.13 * k, -.09 * k, .095 * k), j, e, .01); W.cylinder('ncore', (0, -.142 * k, 0), (0, -.12 * k, 0), .045 * k, W.mat('shell'), e, 40)
    W.cylinder('nneck', (0, 0, .16 * k), (0, 0, .195 * k), .05 * k, j, e); [W.cylinder('nsh', (g * .20 * k, 0, .095 * k), (g * .27 * k, 0, .095 * k), .06 * k, j, e, 30) for g in (-1, 1)]; return s.prop(e)
# ---------------------------------------------------------------- top: robot 1 sets the torso on the bench (0 .. 1.4)
R1 = s.bot('R1', 1); BX, BY = 1.27, 1.0; CARRY = dict(lhl=(.14, .42, .22), rhl=(-.14, .42, .22)); T = torso(up)
R1.pose(-.6, p=(.42, BY), yaw=90, nod=8, lean=0, h=.92, **CARRY); R1.walk(-.5, .55, (BX, BY), yaw=90); R1.pose(.5, lean=0, h=.92, nod=8, **CARRY)
PUT = (1.76, BY, .80 + .151); g = lambda x, z, w=.14: dict(lh=(x, BY + w, z), rh=(x, BY - w, z))
R1.pose(.85, lean=13, h=.88, nod=18, **g(1.76, .955)); R1.pose(.95, lean=13, h=.88, nod=18, **g(1.76, .955)); R1.pose(1.1, **g(1.62, 1.0, .24)); R1.pose(1.4, lean=0, h=.92, nod=0, lh='rest', rh='rest')
T.at(0, PUT, (0, 0, 0))
def carry(t):          # torso rides exactly between the two hands until it stands on the bench
    J = R1.J; m = (J['lh'] + J['rh']) / 2; w = L.smooth(.72, .85, t); T.o.location = m.lerp(V(PUT), w) if t < .85 else V(PUT)
s.on(carry)
R1.walk(1.25, 1.85, (.98, 1.15), yaw=-55); R1.pose(4.2, turn=0, nod=0); R1.pose(4.55, turn=0, nod=8)
# ---------------------------------------------------------------- top: A and C work on robot 2, then it wakes, waves, high five
RX, RY = -.45, 1.9; AX, CX = -1.02, .07
R2 = s.bot('R2', 1, k=.62); R2.eyes = L.Tr(0).key(4.02, 0).key(4.14, 1)
R2.pose(0, p=(RX, RY), yaw=0, nod=24, rh='rest'); R2.pose(4.05, nod=24, rh='rest'); R2.pose(4.17, rhl=(-.33, .34, .45)); R2.pose(4.3, nod=-10, rhl=(-.36, .20, 1.10))
for i, t in enumerate((4.45, 4.60, 4.75, 4.90, 5.05)): R2.pose(t, rhl=(-.52 if i % 2 == 0 else -.26, .20, 1.06 if i % 2 == 0 else 1.12))
A, C = s.man('A', 1), s.man('C', 1, k=.94)
A.pose(0, p=(AX, RY), yaw=90, lean=22, nod=26, h=.86); C.pose(0, p=(CX, RY), yaw=-90, lean=20, nod=26, h=.81)
for i in range(9):     # quiet work: the screwdriver turns a little, the other hand holds still
    t = i * .48; a = .012 * (-1) ** i; A.pose(t, lh=(-.80, 1.95, .95 + a), rh=(-.70, 1.78, .80)); C.pose(t, rh=(-.36, 1.93, 1.19), lh=(-.20, 1.76, .86 - a * .6))
A.pose(3.95, lean=22, nod=26, h=.86); C.pose(4.0, lean=20, nod=26, h=.81)
HF = V((-.46, 1.80, 1.60))
A.pose(4.28, lean=-5, nod=0, h=.90, lhl=(.20, .10, -.05), rhl=(-.12, .26, .66)); C.pose(4.30, lean=-5, nod=0, h=.846, rhl=(-.20, .10, -.05), lhl=(.12, .26, .66))
A.pose(4.55, lean=9, nod=-4, h=.905, rh=HF + V((-.042, 0, 0))); C.pose(4.55, lean=9, nod=-4, h=.855, lh=HF + V((.042, 0, 0))); A.pose(5, lean=9, nod=-4, h=.905, rh=HF + V((-.042, 0, .0))); C.pose(5, lean=9, nod=-4, h=.855, lh=HF + V((.042, 0, 0)))
e = W.link(L.bpy.data.objects.new('driver', None), up); W.cylinder('grip', (0, .05, 0), (0, -.045, 0), .015, W.mat('joint'), e); W.cylinder('blade', (0, -.045, 0), (0, -.13, 0), .005, W.mat('shell'), e); s.prop(e).hold(-1, 99, A, 'lh', blend=0)
# ---------------------------------------------------------------- bottom: he scrolls and never looks up
B = s.man('B', 0); B.pose(0, **L.SEAT, lean=11, nod=46, lf=(.74, 1.55, .045), rf=(.42, 1.58, .045), lhl=(.06, .32, .28), rhl=(-.06, .32, .28)); s.phone(B)
# ---------------------------------------------------------------- bottom: door, visitor, suitcase
s.door[0].ang.key(1.15, 0).key(1.6, 88).key(3.72, 88).key(4.1, 0)
P = s.man('P', 0, k=.94, rgb=(.40, .45, .55)); P.o.m.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = 0; HOLD = (-.25, .04, -.055); PX, PY = -1.77, 3.42
P.pose(0, p=(-1.28, 4.78), yaw=0, nod=0, lean=0, rhl=HOLD, lh='rest'); P.walk(1.4, 2.0, (PX, PY), yaw=52)
P.pose(2.0, lh='rest', nod=0, lean=0); P.pose(2.3, lhl=(.12, .47, .42), lean=4); P.pose(2.7, lhl=(.12, .47, .42), nod=0, lean=4); P.pose(3.05, lh='rest', nod=42, lean=8)
P.pose(3.25, rhl=HOLD); P.pose(3.42, rhl=(-.21, -.06, -.055)); P.walk(3.25, 3.95, (-1.02, 4.86), yaw=120); P.pose(5, nod=42, lean=8)
CASE = suitcase(dn).hold(-1, 99, P, 'rh', blend=0)
s.run()
