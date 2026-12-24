"""SHOT 08 (F50): So@4 round@7 and@12 round@14 we@17 go,@19 the@25 whole@28 plane@32 mooing@36 except@40 me.@47
The plane flies circles (sky turns past the windows, sun patches slide). The pilot leans out of the cockpit and starts to moo, the moo runs back through the rows, everybody moos in time. Me: arms crossed, mouth shut.
usage: /opt/bpy/bin/python shot08.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q4 as K4, bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
F = 50; KEYF = dict(a=15, b=36, c=48); ME = W.seat(1, 2)
def path(f):
    """One push down the aisle, sinking and turning a little to me."""
    t = W.sm(-4, F + 1, f)
    return Vector((.10, -4.05, 2.55)).lerp(Vector((-.02, 1.0, 2.36)), t), Vector((-.10, 6, .45)).lerp(Vector((1.26, 3.0, 1.38)), W.sm(8, F + 1, f)), 22 + 2 * t
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
    s = W.setup('air', spp, pct); T.anim_setup(F); K4.cabin(F)
    for r in range(8):
        for q in range(4):
            if (r, q) == (1, 2): continue
            n = 20 + r * 4 + q; c = W.old_lady() if (r, q) == (1, 1) else W.folk(n); d = r * .5
            par = (r, q) == (0, 2); X = dict(ra=(38, 2), re=62, la=(44, -14), le=60, lean=0) if par else {}
            K4.moo_seat(c, W.seat(r, q) + Vector((-.13 if par else 0, 0, 0)), q, 27 + d, F, (29 + d, 34.2 + d * .5, 42 + d * .3), seed=n, **X)
            if (r, q) == (1, 1): BT.hold(c, W.handbag(), 'R', (0, 0, -1.1), (-1.2, 0, 0))
    # ---- pilot leans out from behind the cockpit wall and starts the moo
    p = W.pilot(); P0, P = (-2.0, -.12, 0), (-.90, -.16, 0); LE = dict(la=(10, 26), ra=(10, 30), le=16, re=16)
    A.plant(p, -2, P0, 62, 'stand', 'smile'); A.walk(p, 1, 8, P0, P, 8, 62)
    A.plant(p, 10, P, 48, 'stand', None, head=(8, 0, 0), body=(6, 0, 0)); K4.moo(p, 12, True)
    for f, h, b in ((13, -26, -9), (17, -28, -10), (19.5, -4, 0), (22, -26, -9), (27, -28, -10), (29, -4, 0), (31, -26, -9), (F + 4, -28, -10)): A.plant(p, f, P, 48, 'stand', None, head=(h, 0, 6), body=(b, 0, 0), **LE)
    K4.moo(p, 18.5, False, mouth='flat'); K4.moo(p, 21, True); K4.moo(p, 28, False, mouth='flat'); K4.moo(p, 30, True)
    # ---- the baby on the knee in row 0 (still silent: its moo comes in shot 9)
    b = W.baby(); BP = Vector((.93, .80, .875))
    for f, rz, h, l in ((-2, -10, (0, 10, 4), 0), (6, -14, (-4, -20, -4), .01), (11, -20, (-6, -34, 0), 0), (18, -20, (-4, -30, 6), .015), (24, -10, (0, 0, -5), 0), (29, -8, (-6, 20, 0), .02), (34, -8, (0, 24, 6), 0), (F + 4, -8, (-4, 10, 0), .01)): b.root.location = BP; b.root.rotation_euler = (0, 0, math.radians(rz)); b.P('stand', head=h, la=(40, 40), ra=(40, 40), le=30, re=30, lift=l); b.key(f)
    b.face(-2, 'smile'); b.face(11, 'open'); b.face(17, 'grin')
    # ---- me
    m = W.me(); H = dict(W.FOLD, rl=(82, 16), rk=70)
    def me(f, h, b=(0, 0, 0)): m.sit_at(ME, 0, 'sit', f, head=h, body=b, **H)
    me(-2, (0, 0, 0)); m.face(-2, 'flat'); me(28, (0, 0, 0)); me(34, (3, -6, 0)); me(40, (4, 0, 0)); me(45, (0, -14, 0), (0, -8, 0)); me(F + 4, (-1, -17, 0), (0, -8, 0)); m.gaze(-2, 0, 0); m.gaze(43, 0, 0); m.gaze(45, -.5, .35); m.gaze(F + 4, -.5, .35)
    K4.fruit_roll(F, [('#ff8a1e', .075, [(-2, -.30, -1.6), (16, .25, .2), (34, -.28, 1.9), (F + 4, .20, 3.4)]), ('#5cd048', .07, [(-2, .32, -.9), (18, -.15, 1.1), (36, .30, 2.6), (F + 4, -.25, 4.2)]), ('#ff4a5a', .072, [(-2, .05, -2.3), (20, .34, -.6), (38, -.1, 1.4), (F + 4, .32, 2.7)])])
    W.face_light((.45, 1.35, 2.35), 62)
    cam = T.camera(*path(1)[:2], 22)
    for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
    W.finish(); K4.render(s, mode, KEYF, __file__)
