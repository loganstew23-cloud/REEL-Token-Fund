"""SHOT 05 (F44): Floor 10 was a market lit by giant glowing mushrooms.
Night market street in a cave. I walk through with the lantern, slow down, turn and stare up; the giant mushrooms swell alight one after another to the far end.
Creepy: on the mask stall by the lens one mask turns to follow me; a toy top still spins on the wet stones; nobody is here.
usage: /opt/bpy/bin/python shot05.py -- a|b|c|anim|<frame>|s:1,8,.. [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q2 as Q
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 36; spp = int(a[2]) if len(a) > 2 else 8
F = 44; KEYF = dict(a=5, b=26, c=43); rad = math.radians; r = random.Random(5); put = W.put
s = W.setup('market', spp, pct)
# ---------------------------------------------------------------- street
fl = T.box('Floor', (90, 150, .2), (0, 60, -.1), Q.wet_floor(scale=1.7)); W.roof(46, 80, 60, 4, Vector((0, 52, 0)))
KD = ['fruit', 'cloth', 'jars', 'pots', 'lamps']
for i in range(13):
    y = 2.2 + i * 3.75
    for sd in (-1, 1):
        if sd < 0 and i == 0: continue
        k = (i * 2 + (sd > 0) * 3) % 5; q = put(Q.stall(KD[k], (i * 2 + (sd > 0)) % 6), (sd * (3.75 + .25 * math.sin(i * 2.1)), y, 0), (0, 0, rad(-90 * sd + r.uniform(-5, 5))), name=f'st{i}{sd}')
W.tint_glow()
for i in range(8):   # carved houses behind the stalls and across the end
    for sd in (-1, 1): o = put(W.facade(r.randrange(12)), (sd * 15.5, 4 + i * 9.2, 0), (0, 0, rad(-90 * sd)), 1, name=f'fc{i}{sd}'); c = W.LEVEL_C[r.randrange(12)]; k = r.choice((1, .8, .5, .15)); o.color = (*[x * k for x in B.lin(c)], 1); o2 = put(W.facade(r.randrange(12)), (sd * 16.5, 6 + i * 9.2, 12), (0, 0, rad(-90 * sd)), 1, name=f'fd{i}{sd}'); o2.color = (*[x * .6 for x in B.lin(W.LEVEL_C[r.randrange(12)])], 1)
for j in range(3):
    for i in range(7): o = put(W.facade(r.randrange(12)), (-27.5 + i * 9.2, 84 + abs(i - 3) * -1.5, j * 12), (0, 0, rad((i - 3) * -9)), 1, name=f'fe{j}{i}'); o.color = (*[x * r.choice((1, 1, .5)) for x in B.lin(W.LEVEL_C[r.randrange(12)])], 1)
# giant mushrooms: (kind, x, y, height, colour, light-up frame, power)
MU = [(0, 7.3, 9.5, 9.5, '#16e6cf', 20, 2600), (2, -8.0, 14.0, 12.0, '#ff4fa6', 23, 4200), (1, 7.6, 20.5, 14.5, '#9a5cff', 26, 4200), (3, -7.4, 27, 12.5, '#25b8ff', 28, 0), (2, 8.6, 34, 17.5, '#ff5f9a', 30, 9000), (0, -9.2, 42, 19, '#1fe6b8', 32, 0), (1, 6.2, 52, 19, '#b45cff', 34, 0), (0, -4.0, 63, 23, '#ff6fd0', 36, 16000), (3, 11.5, 66, 20, '#2fd0ff', 37, 0), (1, -17.5, 44, 34, '#7f6bff', 33, 0), (3, 15.5, 58, 40, '#19dcc8', 36, 0), (0, -2.5, 78, 40, '#c05cff', 38, 0)]
for i, (k, x, y, h, c, f, pw) in enumerate(MU): Q.light_up(Q.mushroom(k, (x, y, 0), h, c, .10, i * 50, (0, -4 * (1 if x > 0 else -1)), pw, name=f'Mu{i}'), f, lo=.10, F=F)
for i in range(26):   # little ones at the feet of the stalls
    sd = r.choice((-1, 1)); y = r.uniform(1.5, 46); f = 20 + y * .35; mu = Q.mushroom(r.randrange(4), (sd * r.uniform(5.3, 6.6), y, 0), r.uniform(.9, 2.6), r.choice(['#16e6cf', '#ff4fa6', '#9a5cff', '#25b8ff']), .15, r.uniform(0, 360), name=f'mu_s{i}'); Q.light_up(mu, f, lo=.15, hi=.9, F=F)
for i, y in enumerate((5.6, 12.5, 21, 32)): W.V.garland((-2.9, y, 3.3 + .1 * i), (2.9, y + .6, 3.4 + .1 * i), 7, .5, name=f'gar{i}', s=.95)
# ---------------------------------------------------------------- mask stall by the lens (left), toy top, spilled things
R0 = B.empty('MaskRoot', (-1.98, 1.55, 0), rot=(0, 0, rad(40))); put(Q.stall('bare', 2), (0, .55, 0), parent=R0, name='MaskStall'); MK = []
for i in range(4): MK.append(Q.mask([1, 2, 3, 0][i], f'mk{i}', R0, (-1.08 + i * .72, .40, 1.98), 1.18)); T.cyl(f'mks{i}', .008, .008, .5, (-1.08 + i * .72, .46, 2.40), W.Ir(), seg=5).parent = R0
for i in range(4): e = Q.mask(4 + i, f'ml{i}', R0, (-1.05 + i * .70, -.22, 1.09), 1.0); e.rotation_euler = (rad(-34), 0, rad(r.uniform(-8, 8)))
Q.spin_top((.98, -1.05, .0), F, 1.0)
P2 = [T.box('cr', (.7, .5, .06), (0, 0, .05), W.wood())] + [T.box('cr', (.7, .04, .30), (0, y, .19), W.wood()) for y in (-.24, .24)] + [T.box('cr', (.04, .5, .30), (x, 0, .19), W.wood()) for x in (-.34, .34)] + [T.sphere('or', .10, (-.24 + (i % 4) * .16, -.13 + (i // 4) * .13, .26 + r.uniform(0, .04)), W.M('Fr#ffb02e', '#ffb02e', .35), seg=12, ring=8) for i in range(12)]
put(W.join(P2, 'Crate'), (2.05, .15, 0), (0, 0, rad(-24)), 1.15); [setattr(T.sphere(f'orr{i}', .115, (x, y, .11), W.M('Fr#ffb02e', '#ffb02e', .35), seg=16, ring=12), 'color', (1, 1, 1, 1)) for i, (x, y) in enumerate(((1.42, .30), (1.62, -.42)))]
Q.glow_worms(420, (-34, 34, 6, 80), lambda x, y: 36 - .012 * x * x - .006 * (y - 45) ** 2)
W.light('MaskL', (-.35, -.45, 2.05), 60, '#ffb060', .15)
# spores drifting up
sp = B.glow('Spore', '#bff8ff', 2.0)
T.anim_setup(F)
for i in range(60):
    x, y, z = r.uniform(-4.5, 4.5), r.uniform(1, 26), r.uniform(.6, 7); o = T.sphere(f'spo{i}', r.uniform(.010, .026), (x, y, z), sp, seg=6, ring=4); q = r.uniform(.6, 1.6); A.key_obj(o, 1, (x, y, z)); A.key_obj(o, F + 2, (x + r.uniform(-.5, .5), y, z + q)); A.linear([o])
# ---------------------------------------------------------------- me
m = W.me(); e = W.lantern(m, 'L', 300); X = .42; arm = dict(la=(62, 10), le=34)
A.walk(m, 1, 25, (X, -.1, 0), (X, 5.1, 0), 10, 180, lambda f: dict(arm, head=(-6 - 14 * W.sm(8, 22, f), 16 * math.sin(f * .22), 0), body=(2, 0, 0)), up=.02, sw=22, kn=38)
for f, rz, p in ((28, 168, dict(arm, head=(-20, -28, 0), ra=(4, 10), re=16)), (32, 118, dict(la=(96, 14), le=26, ra=(10, 14), re=26, head=(-27, -14, 4), body=(-4, 0, 0), ll=(8, 0), lk=6)), (36, 82, dict(la=(104, 16), le=24, ra=(14, 18), re=34, head=(-30, -12, 5), body=(-7, 0, 0))), (45, 78, dict(la=(107, 16), le=24, ra=(14, 18), re=34, head=(-32, -6, 5), body=(-8, 0, 0)))): A.plant(m, f, (X, 5.15, 0), rz, 'stand', None, 0, **p)
for f, x in ((1, 'worried'), (26, 'open'), (34, 'shock')): m.face(f, x)
W.upright(e, range(1, F + 3), lambda f: (5 * math.sin(f * .62), 4 * math.sin(f * .5 + 1), 0))
ff = W.light('FaceF', (1.6, -2.2, 2.9), 90, '#a8c4ff', .5)   # soft cool fill: on my back while I walk, on my face when I turn
for f, p, w in ((1, (1.9, -3.0, 3.0), 95), (22, (1.9, 2.0, 3.0), 95), (34, (2.1, 3.1, 2.7), 150), (46, (2.1, 3.1, 2.7), 165)): A.key_obj(ff, f, p); ff.data.energy = w; ff.data.keyframe_insert('energy', frame=f)
# the masks: all stare at the empty street, one follows me
for i, o in enumerate(MK):
    b = -26 + 6 * math.sin(i * 3)
    if i != 3: A.key_obj(o, 1, rot=(0, 0, b)); A.key_obj(o, F, rot=(2 * math.sin(i), 0, b + 2)); continue
    for f, z in ((1, -30), (4, -30), (6, -22), (10, 12), (14, 38), (20, 58), (45, 62)): A.key_obj(o, f, rot=(-3 if f > 7 else 0, 0, z))
# ---------------------------------------------------------------- camera: walks behind me, then cranes up to the caps
P = Q.path([(1, (.30, -4.30, 1.62), (-.10, 3.0, 1.95), 23), (12, (.32, -2.75, 1.70), (-.08, 5.0, 2.35), 23), (24, (.36, -1.55, 2.15), (.0, 8.0, 3.2), 22.5), (34, (.40, -.95, 2.85), (.04, 9.6, 4.4), 22), (46, (.44, -.85, 3.45), (.10, 10.6, 5.15), 22)])
cam = T.camera((0, -4, 1.7), (0, 0, 1.4), 24)
for f in range(1, F + 3): loc, tgt, le, _ = P(f); T.cam_key(cam, f, loc, tgt, lens=le)
W.finish(); Q.run(s, mode, KEYF, __file__)
