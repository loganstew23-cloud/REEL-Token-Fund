"""SHOT 11 (F67): I@3 could@4 smell@7 Granny's@10 chicken@15 from@19 up@21 there,@23 so@31 I@33 bowed@34 down@38 low@41 and@46 gave@49 him@51 my@53 smallest@56 moo.@63
Turning point. A warm wisp drifts to my nose, I sniff with my eyes shut (4-15), look at the eye, give in, get up and walk to the free floor at the front (18-31), kneel and bow deep in front of the king's window (34-41), lift my head (49-56) and give the tiniest moo (63). He watches through the windows; his lid rises. The passengers hold their breath, then grin.
usage: /opt/bpy/bin/python shot11.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q4 as K4, kit_q5 as Q5
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
F = 67; KEYF = dict(a=9, b=42, c=65); KH = 60; WIN = W.window_c(1, 1)
P0 = (.62, .55, 0); RZ = -6
def path(f):
    """One slow glide back and down: from my seat to low on the floor in front of me."""
    t = W.sm(-1, 32, f); u = W.sm(30, F + 4, f) * .12
    return Vector((.40, .30, 1.80)).lerp(Vector((-.52, -2.02, .86)), t) - Vector((0, u * .4, u)), Vector((2.9, 2.7, 1.50)).lerp(Vector((1.80, 1.59, .98)), t), 32 - 9.5 * t
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
    s = W.setup('air', spp, pct); T.anim_setup(F); K4.dress(F); W.meadows([(150, 60, -34, 46), (260, 170, 10, 60), (300, -40, -60, 70)]); W.sea(F, -300, False)
    Q5.unseat([(0, 0), (0, 1), (0, 2), (0, 3)])
    # ---- king: his eye stays in my window and follows me
    k = W.cow(KH, (0, 0, 0)); keys = list(range(-2, F + 5, 6)) + [F + 4]
    for f in keys:
        C = path(f)[0]; q = W.sm(12, 38, f); D = 22.5 + 19 * q; Q5.two_eyes(k, C, WIN + Vector((0, .02, -.02 - .10 * q)), W.window_c(0, 1), D, f, A.face_to(Q5.beyond(C, WIN, D), C) + 14, q)
    for f, p in ((-2, (.4, 2.3, 1.4)), (18, (.4, 2.3, 1.4)), (32, (.2, -.6, 1.1)), (F + 4, (.1, -1.2, .8))): Q5.eyes_on(k, f, p)
    for f, v in ((-2, .78), (26, .78), (28.5, 0), (29, 0), (32, .74), (52, .74), (60, .90), (F + 4, .92)): k.lids(f, v)
    # ---- me
    m = W.me(); S = W.seat(1, 3) + Vector((0, -.27, 0)); X = dict(la=(20, 6), ra=(20, 6), le=34, re=34)
    m.sit_at(S, 0, f=-2, expr='flat', head=(0, -8, 0), **X); m.sit_at(S, 0, f=3, head=(4, -10, 0), **X); m.sit_at(S, 0, f=8, head=(-18, -10, 0), body=(-4, 0, 0), **X); m.sit_at(S, 0, f=11, head=(-12, -12, 4), body=(-2, 0, 0), **X); m.sit_at(S, 0, f=15, head=(-20, -14, -3), body=(-5, 0, 0), **X); m.sit_at(S, 0, f=18, head=(4, -20, 0), body=(8, 0, 0), **X)
    m.face(4.5, 'sleep'); m.face(16.5, 'flat'); m.gaze(-2, 0, .2); m.gaze(17, -.3, 0)
    P1, P2 = Vector((2.0, 2.2, 0)), Vector(P0); r1 = A.face_to(P1, P2)
    A.plant(m, 21.5, P1, r1 * .6, 'stand', None, head=(2, -10, 0)); A.walk(m, 22, 31, P1, P2, 7, r1); A.plant(m, 33, P0, RZ, 'stand', None, head=(6, 20, 0))
    def kneel(f, lean, head=None):
        W.bow(m, f, P0, RZ, lean)
        if head: m.neck.rotation_euler = [math.radians(q) for q in (head[0], head[2], head[1])]
        Q5.floor_hands(m, f)
    W.bow(m, 36.5, P0, RZ, .15); kneel(41, 1.0); kneel(47, 1.0); m.face(35, 'sleep')
    kneel(54, .88, (-46, -1, 0)); kneel(61, .88, (-48, -1, 0)); kneel(63, .88, (-58, -1, 0)); kneel(F + 4, .88, (-57, -1, 2))
    m.face(50, 'flat'); m._log += [(q, 'eyes') for q in range(52, 72, 2)]; m.set_face('open', 'eyes', 'brow_worried', f=62); m.gaze(49, .5, .8); m.gaze(F + 4, .5, .8)
    for n, (dy, f0) in enumerate(((0, 1), (.10, 4.5), (-.06, 8))):       # the smell of Granny's chicken
        N_ = Vector((2.66, 2.36, 1.50)); Q5.wisp([Vector((3.38, 1.62 + dy, 2.10)).lerp(N_, t) + Vector((0, .05 * math.sin(t * 9 + n * 2), .11 * math.sin(t * 10 + n) * (1 - t) - .10 * math.sin(t * math.pi))) for t in [i / 11 for i in range(12)]], f0, f0 + 4, f0 + 9, ('#ff9d4a', '#ffc070', '#ff8a5a')[n]  , .019, f'Wisp{n}')
    # ---- passengers
    for n, (r, c) in enumerate(((2, 2), (2, 3), (3, 2), (3, 3), (4, 3))):       # they climb on their seats to see it
        p = Q5.rider(r, c, -2, 'flat', head=(0, -8, 0)); q = W.seat(r, c); f0 = 22 + n * 1.5; p.sit_at(q, 0, f=f0, head=(0, -10, 0)); z = Vector((q.x - .1 + .12 * (n % 2), q.y - .22, q.z)); Y = dict(la=(44, 4), ra=(44, 4), le=40, re=40)
        A.plant(p, f0 + 5, z, -8, 'stand', 'open', head=(8, -6, 0), **Y); A.plant(p, 52, z, -8, 'stand', None, head=(12, -8, 4 * (-1) ** n), **Y); A.plant(p, F + 4, z, -8, 'stand', None, head=(13, -8, -3 * (-1) ** n), **Y); p.face(63.5 + (n % 3) * .5, 'grin')
    b = W.baby(); z = Vector((2.02, 3.86, 1.0)); b.at(-2, z, -8, 'stand', 'open'); b.at(30, z, -8, 'stand', None); z.z = 1.52; b.at(35, z, -8, 'stand', None, head=(8, 0, 0)); b.at(F + 4, z, -8, 'stand', None, head=(10, 0, 6)); b.face(64, 'grin')
    Q5.gift((3.10, 1.80, 0), 24); Q5.popcorn((2.42, 1.98, 0)); [T.sphere('crumb', .021, (p[0] + dx, p[1] + dy, p[2]), B.mat('PopY', '#fff0b8', .8), (1, .85, .8), 10, 7) for p in ((1.25, -.42, .022), (1.42, -.12, .022), (.62, -.92, .022), (1.02, -.75, .022), (1.7, .5, .022), (.30, -1.02, .022), (1.55, .95, .022)) for dx, dy in ((0, 0), (.026, .012), (.006, .028))]
    for q in range(3): bpy.data.objects[f'CabL{q}'].data.energy = 80
    W.light('WinL', (3.05, 2.2, 1.75), 22, '#d89a5a', .35); W.face_light((-.2, -1.0, 1.7), 34); Q5.spot('EyeL', (4.2, 2.0, 4.0), Q5.beyond(path(40)[0], WIN, 22), 30000, '#ffe8c8', 90, .8)
    cam = T.camera(*path(1)[:2], 32)
    for f in range(1, F + 3, 2): l_, t, le = path(f); T.cam_key(cam, f, l_, t, lens=le)
    W.finish(); A.render_block(s, mode, KEYF, __file__)
