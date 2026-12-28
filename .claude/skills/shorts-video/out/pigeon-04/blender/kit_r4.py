"""helpers of agent r4 (shots 19-23): the tank on the bars, singers with candles, the litter in front of the hall"""
import world as W; from world import *
from p3_r5 import glow, wpos, birdwalk, birdstride
from p3_r1 import ramp
RAIL, TOPB = 98, 230                                                       # cm: foot rail and top of the cell bars the tank climbs
def cell(F, w=300, gap=15, h=TOPB, rail=RAIL, col='#3c424e'):
    n = int(w / gap)
    for i in range(n + 1): F.tube([(0, -w / 2 + i * gap, 0), (0, -w / 2 + i * gap, h)], 2.0, col, 8, lump=.01, seed=i, mat='horn', ends=False)
    for z in (4, rail - 3, h - 3): bx(F, (0, 0, z), (5, w + 5, 6), col, mat='horn')
def cling(t, x, y, yaw, u=1, scram=0, near=0, st=.3, head=(-60, 30, 0), w=300, name='tank', dy=0, **face):
    """tank on the inside of a wall of bars, facing it. u 0 on the floor .. 1 on the rail with his hands on the top bar; scram = phase of the scramble (hands and feet over each other), 0 at rest. (x, y) = foot of the wall under him"""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); q = 1.25; bxl = 40; z0 = RAIL * u; put('cell', lambda F: cell(F, w), x - s * dy, y + c * dy, 0, yaw); a = (1 - u) if u < 1 else 0; k = clamp(a * 6)
    H = []; Ft = []
    for i, sd in enumerate((1, -1)):
        g = math.sin(2 * math.pi * scram + math.pi * i) * k; H.append((bxl - 1, 21 * sd, (TOPB - z0 - 4) / q - 0 if u >= 1 else min((TOPB - z0 - 4) / q, 96 + 13 * g + 6 * (1 - k))))
        if i == near: H[-1] = (H[-1][0], (29 if not i else -29), H[-1][2] - 26)                      # the hand on the camera's side holds a bar lower: his face stays free
        Ft.append((bxl - 12 - 8 * (1 - u), 11 * sd, max(-z0 / q, 9 * k + 12 * g * k), -10 * k))
    def f(F): return person(F, 'tank', **(dict(hip=(-2 + .4 * wave(t, 9) * (1 - k), 0, 38 + 18 * (1 - u) * (u < .2)), lean=11 + 5 * k, feet=Ft, hands=H, palm=((1, 0, -.3), (1, 0, -.3)), grip=(.95, .95), elbow=((-.5, 1, -.5), (-.5, -1, -.5)), knees=(.8, .8), foot_yaw=(14, -14), head=(head[0] + .8 * wave(t, 11), head[1], head[2]), st=st) | face))
    return put(name, f, x - c * bxl * .0125, y - s * bxl * .0125, z0 / 100, yaw, .0125)
def aah(t, p, f=1.35):
    """soft singing mouth"""
    a = .5 + .5 * wave(t, f, p); b = .5 + .5 * wave(t, f * .47, p * 1.7); return dict(open=.12 + .42 * a, round=.75 * b, smile=.35 * (1 - b))
def sway(t, p=0, a=1): w_ = wave(t, .55, p * .12) * a; return dict(hip=(0, 3.2 * w_, 62.4), roll_=3 * w_)
def flame(F, z, t, p=0, k=1.0):
    w = 1 + .12 * math.sin(t * 17 + p * 5) + .08 * math.sin(t * 29 + p); x = .5 * math.sin(t * 6 + p); F.tube([(0, 0, z), (0, 0, z + 2.0 * k), (x * .4, 0, z + 4 * k), (x, 0, z + 7.6 * w * k)], (.8 * k, 1.9 * k, 1.5 * k, .1), '#d05a00', 9, lump=0, mat='glow'); F.tube([(.9, 0, z + .4), (1.35, 0, z + 1.8 * k), (.9, 0, z + 3.4 * k)], (.3, .9 * k, .1), '#d8a030', 7, lump=0, mat='glow')
def portrait(F, M):
    """props.bird_picture with the bird small enough: his tail stays inside the frame"""
    bx(F, (-1, 0, 0), (2, 42, 50), '#7fd0ee', M)
    for y in (-22, 22): F.tube([(0, y, -27), (0, y, 27)], 2.8, '#e8b030', 7, M=M, mat='horn', lump=.05)
    for z in (-27, 27): F.tube([(0, -22, z), (0, 22, z)], 2.8, '#e8b030', 7, M=M, mat='horn', lump=.05, side=(1, 0, 0))
    m = F.M; F.M = m @ M @ Tr(.5, -4, -18) @ Sc((.16, 1, 1)) @ Rz(-90); pigeon(F, .345, st=.10, lid=.36); F.M = m
def singer(t, who, x, y, yaw, p=0, st=.36, lit=1, side=1, hold=None, look=(0, 0, 0), f=None, face=None, k=.01, head=None, hz=102, statue_=False, **kw):
    """sways, sings, holds a candle in the left (side 1) or right hand; returns world place of the flame"""
    s = sway(t, p); got = {}; w_ = s['roll_'] / 3; hd = (26, 14 * side + 3 * w_, hz - 3 + 1.2 * wave(t, .8, p)); oth = (17, -7 * side + 3 * w_, 88); hands = (hd, oth) if side > 0 else (oth, hd); pl = (-1, -.25 * side, 0); po = (0, 0, 1)
    P = dict(hip=s['hip'], lean=3, twist=5 * w_, hands=hands, palm=(pl, (-1, .2, 0)) if side > 0 else ((-1, -.2, 0), pl), grip=(.8, .3) if side > 0 else (.3, .8), head=head or (look[0] + 7 * wave(t, .31, p), look[1] - 4 * wave(t, .55, p), look[2] + 7 * w_), lid=.10 + .85 * blink((t + p) % 2.3, 1.2), st=st) | aah(t, p) | (face or {}) | kw
    def g(F):
        if statue_: o = statue(F, t, wipe=[((8, 0, 4.5), (5, 6, 3.6)), ((7, 4, -1.5), (3, 3, 2.6))], **(P | dict(elbow=None)))
        else: o = person(F, who, **P)
        c = o['hold'][0 if side > 0 else 1]; b = A3(c) - [0, 0, 6]
        F.M = Tr(*b) @ Sc(1.45)
        if lit > .02: flame(F, 15.6, t, p, .4 + .6 * lit)
        F.tube([(0, 0, 0), (0, 0, 15)], 1.7, '#fbf3df', 8, seed=2)
        F.tube([(0, 0, 6.4), (0, 0, 7.6)], (2.6, 5.2), '#e8dcc4', 10, lump=.02, side=(1, 0, 0)); F.M = np.eye(4); got['c'] = b + [0, 0, 27]; got['o'] = o; f and f(F, o)
    put(who, g, x, y, 0, yaw, k); return wpos((x, y, 0), yaw, got['c'], k)
def litter(t, x, y, yaw, crew, v=.4, zb=128, st=.3, half=19, lx=(0, -98), cx=34):
    """board on two poles, carried by four walking people = crew [(who, kw)] front left, front right, rear left, rear right. (x, y) = its middle now. Returns world z of the cushion top"""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); bob = .7 * wave(t * v / (stride(23) / 100), 2)
    def f(F):
        for sd in (1, -1): F.tube([(-128, half * sd, zb), (-30, half * sd, zb), (66, half * sd, zb)], 2.4, '#a86a3a', 8, lump=.02, seed=2)
        bx(F, (cx, 0, zb + 3.6), (56, 2 * half + 12, 3.2), '#8a5a34', seed=2); cushion(F, (cx, 0, zb + 10), k=.92)
    put('litter', f, x, y, bob / 100, yaw)
    for i, (who, kw) in enumerate(crew):
        sd = 1 if i % 2 == 0 else -1; ox, oy = lx[i // 2], (half + 19.5) * sd; w = walk(t * v / (stride(23) / 100) + .27 * i, 23); q = pose(w); inn = 1 if sd > 0 else 0; h = [None, None]; h[inn] = (16, -19.5 * sd, zb + bob - 1); out_ = 1 - inn; wv = kw.pop('wave', None); h[out_] = swing(w, out_) if not wv else (20, 30 * sd, 138 + 8 * wave(t, 2.2, i * .3))
        pl = [None, None]; pl[inn] = (0, 0, 1); 
        if wv: pl[out_] = (1, 0, .1)
        gr = [.35, .35]; gr[inn] = .8; el = [None, None]; el[inn] = (-.3, .8 * -sd * -1, -.6)
        put(who, lambda F: person(F, who, **(q | dict(hands=h, palm=pl, grip=gr, elbow=el, head=(0, 0, 0), lid=.08 + .9 * blink((t + .7 * i) % 2.4, 1.0), smile=.8, st=st) | kw)), x + (ox * c - oy * s) / 100, y + (ox * s + oy * c) / 100, 0, yaw)
    return x + cx * c / 100, y + cx * s / 100, (zb + 14.5 + bob) / 100
def sworn_in(F, s=.5, hat=None, sash_=None, tip=0, **k):
    """hero who gets the sash and the hat: heights above their place (sash cm, hat head units), None = not there yet"""
    o = pigeon(F, s, **(dict(lid=.36) | k))
    if sash_ is not None: sash(F, Tr(0, 0, sash_) @ o['body'])
    if hat is not None: top_hat(F, o['head'] @ Tr(-.16, 0, .80 + hat) @ Ry(-7 + tip), .073)
    return o
def bucket(x, y, col='#5f7f9a'):
    """upturned, 30 cm: a stage for the bird"""
    c2 = mix(col, '#ffffff', .14); put('bucket', lambda F: (F.tube([(0, 0, 0), (0, 0, 28)], (17, 14), col, 16, lump=.01, ends=False, side=(1, 0, 0), mat='horn'), F.tube([(0, 0, 0), (0, 0, 3)], 17.8, mix(col, '#000000', .25), 16, lump=0, ends=False, side=(1, 0, 0), mat='horn'), F.tube([(0, 0, 25.5), (0, 0, 28)], 14.9, c2, 16, lump=0, ends=False, side=(1, 0, 0), mat='horn'), F.blob((0, 0, 28), (14.7, 14.7, 1.4), c2, 3, 0, mat='horn')), x, y)
