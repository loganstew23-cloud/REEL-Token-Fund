"""Shot 7, day 10000: both men are old. Top: the grown child finishes the rocket and lays a hand on his shoulder. Bottom: the battery dies; he taps, nothing, lifts his head and looks round the empty room."""
import life as L
V = L.V
s = L.Shot(7)
ST = dict(lf=(.74, 1.55, .045), rf=(.42, 1.58, .045))
# ---------------- top
A = s.man('A', 1); K = s.man('K', 1, k=.97); R1 = s.bot('R1', 1); R2 = s.bot('R2', 1, k=.62)
THR = (-.12, .38, .06); THL = (.12, .38, .06)
A.pose(0, **dict(L.SEAT, yaw=-24, p=(.62, 2.20)), **ST, lean=6, nod=22, lhl=THL, rhl=THR)
A.pose(1.2, p=(.62, 2.20), yaw=-24, lean=6, nod=22, lhl=THL)                          # watches the drawing hand
# the rocket's right side is the last line: upper part is there, he draws the rest
for o in (s.rocket[4],): o.hide_render = True
Y = L.D - .006; pt = [(-.36 + a, Y, .42 + b) for a, b in ((0, 1.72), (.09, 1.55), (.16, 1.32), (.20, 1.05), (.20, .55), (.17, .28))]
top = V(pt[2]).lerp(V(pt[3]), .25)
L.W.line(pt[:3] + [tuple(top)], .0032, 1.1, s.room[1], 'rocket')
f = s.draw(1, [top, pt[3], pt[4], pt[5]], .08, .80, r=.0032, emit=1.1)
K.pose(0, p=(.17, 3.13), yaw=200, nod=12, lean=4, lh='rest'); s.follow(K, 'rh', f, 0, .80, off=(.015, -.125, .01))
K.pose(.80, nod=16, lean=4); K.pose(1.15, rhl=(-.2, .12, -.08), nod=5); K.walk(.84, 1.30, (.20, 2.97), yaw=36)
pk = s.pencil(1); pk.hold(-1, 99, K, 'rh', rot=(80, 0, 0), blend=0)
pa = s.pencil(1); pa.o.scale = (1.7,) * 3; pa.hold(-1, 99, A, 'rh', off=(0, .02, .055), rot=(5, 0, 0), blend=0)      # his old pencil: shot 8 sends it down
SH = (.545, 2.19, 1.00)
K.pose(1.25, lean=0, lh='rest'); K.pose(1.65, lean=42, nod=0, lh=SH); K.pose(2.30, lean=42, nod=0, lh=SH)
A.pose(1.60, yaw=-24, lean=6, nod=22); A.pose(1.95, yaw=-36, nod=-14, lean=4, p=(.62, 2.20)); A.pose(2.3, yaw=-36, nod=-14, lean=4, p=(.62, 2.20), lhl=THL)
A.pose(3.0, **L.SEAT, lean=20, nod=10, lhl=THL, rhl=THR)
K.pose(2.65, lean=0, nod=0, lh='rest', rh='rest'); K.walk(2.55, 3.3, (-.45, 2.9), yaw=40)
R1.pose(0, p=(-1.05, 1.75), yaw=35, turn=100, nod=-6).pose(1.0, turn=100, nod=-6).pose(1.5, turn=52, nod=4).pose(2.8, turn=52, nod=4).pose(3.5, turn=0, nod=0)
R2.pose(0, p=(-1.6, .95), yaw=40, turn=70, nod=-10).pose(1.2, turn=70, nod=-10).pose(1.7, turn=20, nod=-6).pose(2.8, turn=20, nod=-6).pose(3.4, turn=0, nod=0)
# ---------------- bottom
B = s.man('B', 0); HL, HR = (.06, .32, .28), (-.06, .32, .28)
B.pose(0, **L.SEAT, **ST, lean=22, nod=46, lhl=HL, rhl=HR); B.pose(2.3, yaw=-12, lean=22, nod=46, lhl=HL, rhl=HR)
ph = s.phone(B)
class Steady:      # the phone stays with the left hand while the right one taps
    @property
    def J(q): J = dict(B.J); J['rh'] = J['lh'] - J['side'] * .12 * B.k; return J
ph.b = Steady()
g = ph.glow.key(0, 1).key(1.95, 1).key(2.0, .1).key(2.08, .1).key(2.13, .9).key(2.24, .9).key(2.30, 0)
LOW = (.06, .36, .13); B.pose(2.56, lean=20, nod=40, lhl=LOW, rhl=(-.08, .34, .14))
UP, DN = (-.17, .36, .32), (.0, .33, .18)
B.pose(2.70, rhl=UP).pose(2.81, rhl=DN).pose(2.86, rhl=DN).pose(2.99, rhl=UP).pose(3.10, rhl=DN).pose(3.24, rhl=DN, lean=20, nod=40, yaw=-12, lhl=LOW)
B.pose(3.62, lean=8, nod=0, yaw=-20, rhl=(-.05, .30, .05), lhl=(.05, .30, .05)); B.pose(3.88, yaw=-62, lean=12, nod=8); B.pose(4.12, yaw=-62, lean=12, nod=8)
B.pose(4.46, yaw=42, lean=12, nod=6); B.pose(4.66, yaw=42, lean=12, nod=6); B.pose(4.96, yaw=-12, lean=14, nod=5)
s.run()
