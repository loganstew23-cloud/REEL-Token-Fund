"""SHOT 09 (F45): Even@4 the@6 baby@8 mooed.@13 One@22 old@24 lady@27 hit@31 me@33 with@34 her@36 handbag.@38
Close: the baby on its mother's shoulder turns round to me, takes a big breath, tiny moo, stares. The old lady gets up from across the aisle and dabs me with her handbag: 31 (my hair block jumps) and 38. Chin up. I say nothing.
usage: /opt/bpy/bin/python shot09.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q4 as K4, bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
F = 45; KEYF = dict(a=13, b=31, c=44); ME = W.seat(1, 2)
def path(f):
    """One move: from the baby, gliding back and round until the old lady, me and the baby are all in the picture."""
    t = W.sm(7, 32, f) * .92 + .08 * W.sm(-4, F + 4, f)
    return Vector((-.72, 1.20, 2.08)).lerp(Vector((-.36, -.55, 2.58)), t), Vector((1.15, 2.02, 1.80)).lerp(Vector((.95, 2.75, 1.30)), t), 23
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
    s = W.setup('air', spp, pct); T.anim_setup(F); K4.cabin(F, azim=(-76, -100))
    for r in range(8):
        for q in range(4):
            if (r, q) in ((1, 2), (1, 1), (0, 2)): continue
            n = 20 + r * 4 + q; c = W.folk(n); K4.watch_seat(c, W.seat(r, q), q, r, F, 31, n)
    # ---- mother and baby
    mo = W.folk(22); ms = W.seat(0, 2) + Vector((-.13, 0, 0)); MA, MB = dict(ra=(62, 6), re=112, la=(30, 6), le=60), dict(ra=(38, 2), re=62, la=(44, -14), le=60)
    for f, h, x in ((-2, (0, 6, 0), MA), (8, (0, 10, 4), MA), (14, (-4, -14, 0), MA), (19, (0, -14, 0), MA), (26, (12, -14, 0), MB), (30, (0, 4, 0), MB), (33, (-4, 26, 0), MB), (F + 4, (-4, 28, 0), MB)): mo.sit_at(ms, 0, 'sit', f, head=h, **x)
    mo.face(-2, 'smile'); mo.face(13, 'open'); mo.face(18, 'smile'); mo.face(32, 'open'); mo.face(39, 'grin')
    # the baby stands on her shoulder, then she lifts it down on her knee (19-27)
    b = W.baby(); P, P2 = Vector((.90, 1.40, 1.37)), Vector((.93, .80, .875))
    def bb(f, rz, h, bo=(0, 0, 0), arm=(20, 30), l=0, p=0): b.root.location = P.lerp(P2, p) + Vector((-.10, 0, .10)) * 4 * p * (1 - p); b.root.rotation_euler = (0, 0, math.radians(rz)); b.pose(la=arm, ra=arm, le=30, re=30, head=h, body=bo, lift=l); b.key(f)
    bb(-2, -72, (4, 0, 4)); bb(3, -72, (2, 0, -4)); bb(7.5, -112, (2, -8, 0)); bb(9, -114, (0, -8, 0)); bb(11, -114, (-22, -4, 0), (-10, 0, 0), (30, 60), .02); bb(13, -114, (4, -4, 0), (8, 0, 0), (50, 30)); bb(15.5, -114, (4, -8, 0), (4, 0, 0), (45, 25)); bb(19, -114, (2, -10, 8)); bb(21, -100, (2, -10, 4), (0, 0, 0), (40, 40), 0, .25); bb(24, -80, (0, -20, 0), (0, 0, 0), (40, 40), 0, .75); bb(27, -62, (0, -26, 0), p=1); bb(30, -62, (0, -34, 0), p=1)
    for f, h, l in ((32, -10, .012), (35, 2, 0), (38, -10, .02), (40, 2, 0), (42, -10, .02), (44, -2, 0), (F + 4, -10, .02)): bb(f, -44, (h, -10, 4 if l else -4), (-4 if l else 0, 0, 0), (75, 62) if l else (45, 50), l, 1)
    b.face(-2, 'smile'); b.face(9.5, 'open'); b.set_face('flat', 'eyes_shut', None, f=11.5); b.set_face('open', 'eyes', None, f=12.5); b.set_face('flat', 'eyes_wide', None, f=17); b.face(31, 'open'); b.face(33, 'grin'); b.face(38, 'happy')
    # ---- me: arms crossed, two soft dabs from the aisle side
    m = W.me(); H = dict(W.FOLD, rl=(82, 14), rk=74)
    def me(f, h, bo=(0, 0, 0), l=0): m.sit_at(ME, 0, 'sit', f, head=h, body=bo, **H); m.pelvis.location.z += l; m.key(f)
    me(-2, (0, -10, 0)); me(6, (0, -12, 0)); me(10, (-6, -22, 0)); me(15, (-7, -24, -4)); me(20, (-2, -20, 0)); me(26, (0, -16, 0)); me(30.6, (0, -10, 0)); me(31.6, (-4, -24, 12), (0, -6, 7), .03); me(33, (-4, -24, 10), (0, -6, 6), .03); me(36, (0, -8, 4), (0, 0, 2)); me(37.6, (0, -8, 2)); me(38.6, (-4, -24, 11), (0, -6, 6), .03); me(41, (0, -12, 5), (0, 0, 2)); me(F + 4, (-1, -17, 4), (0, -4, 1))
    m.face(-2, 'flat'); m.face(13.5, 'open'); m.face(17, 'flat'); m.face(31, 'tired'); m.face(34.5, 'open'); m.face(38, 'tired'); m.face(41, 'flat'); m.gaze(-2, 0, 0); m.gaze(8, 0, 0); m.gaze(9, -.6, .5); m.gaze(24, -.6, .5); m.gaze(26, 0, 0); m.gaze(40, 0, 0); m.gaze(42, -.4, .4)
    K4.hair_hop(m, ((-2, 0, 0, 0, 1), (30.8, 0, 0, 0, 1), (31.5, .02, .16, 5, .74), (33, .62, .20, 24, 1.1), (34.5, .02, .12, 10, .84), (35.5, .03, .10, 9, 1), (37.8, .03, .10, 9, 1), (38.5, .02, .20, 9, .76), (40, .40, .22, -10, 1.08), (41.5, .02, .16, 13, .88), (42.5, .03, .16, 12, 1), (F + 4, .03, .16, 12, 1)))
    # ---- old lady: up, one step into the aisle, swing, swing, hmph
    o = W.old_lady(); S = W.seat(1, 1); A1, A2 = (-.62, 2.32, 0), (-.04, 2.50, 0)
    o.sit_at(S, 0, 'sit', -2, 'flat', head=(0, 20, 0)); o.sit_at(S, 0, 'sit', 14, None, head=(0, 20, 0)); o.sit_at(S, 0, 'sit', 17, 'angry', head=(-4, 40, 0)); o.sit_at(S, 20, 'sit', 19, None, head=(8, 20, 0), body=(18, 0, 0))
    A.plant(o, 22, A1, 40, 'stand', None, la=(20, 20), le=20); A.plant(o, 24, (-.36, 2.42, 0), 36, 'stand', None, rl=(18, 0), rk=24, la=(0, 70), le=20)
    WU = dict(la=(-10, 160), le=20, ra=(24, 26), re=50); HT = dict(la=(14, 122), le=4, ra=(-10, 34), re=30)
    A.plant(o, 27, A2, 28, 'stand', None, head=(-4, 34, 0), body=(-3, -6, -9), **WU); A.plant(o, 28.7, A2, 26, 'stand', None, head=(-5, 36, 0), body=(-4, -8, -12), **WU)
    for f in (31, 32): A.plant(o, f, A2, 36, 'stand', None, head=(4, 6, 0), body=(4, 4, 15), **HT)
    for f in (34.5, 36): A.plant(o, f, A2, 30, 'stand', None, head=(-2, 18, 0), body=(-2, -4, -4), la=(0, 150), le=14, ra=(24, 26), re=50)
    for f in (38, 38.8): A.plant(o, f, A2, 36, 'stand', None, head=(4, 6, 0), body=(4, 4, 15), **HT)
    HM = dict(la=(38, 14), le=78, ra=(0, 14), re=20)
    A.plant(o, 42, A2, 2, 'stand', None, head=(-14, -10, -4), body=(-4, 0, 0), **HM); A.plant(o, F + 4, A2, -2, 'stand', None, head=(-17, -14, -5), body=(-5, 0, 0), **HM)
    o.set_face('scream', 'eyes', 'brow_angry', f=30); o.face(33, 'angry'); o.set_face('scream', 'eyes', 'brow_angry', f=37); o.face(39.5, 'angry'); o.set_face('smirk', 'eyes_shut', None, f=42)
    bag = W.handbag()
    W.face_light((-.35, .75, 2.3), 44); W.face_light((.45, 1.95, 2.15), 26, name="FaceM")
    cam = T.camera(*path(1)[:2], 23)
    for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
    W.finish(); dn = (0, 0, -1)
    for f in (31, 38): s.frame_set(f); h = o.el['L'].matrix_world @ Vector((0, 0, -1.10 * o.U)); print('HAND', f, h, 'HEAD', m.neck.matrix_world @ Vector((0, 0, 1.3 * m.U)))
    hit = Vector((1.17, 2.88, 1.79)) - h
    K4.swing(bag, o, [(-1, dn, 0), (20, dn, 0), (23, (.1, 0, -1), 0), (27, (-.5, 0, .8), 20), (28.7, (-.8, -.1, .45), 20), (30, (-.1, -.2, 1), 20), (31, hit, 20), (32, hit + Vector((0, 0, -.12)), 20), (34.5, (-.3, -.1, 1), 20), (36.3, (-.4, -.1, 1), 20), (38, hit, 20), (39, hit + Vector((0, 0, -.12)), 20), (42, (.12, -.1, -1), 0), (F + 3, dn, 0)], 'L')
    K4.render(s, mode, KEYF, __file__)
