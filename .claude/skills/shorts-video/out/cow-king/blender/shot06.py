"""SHOT 06 (F49): But@4 I@8 had@9 to@11 fly@13 home@17 because@22 Granny@26 doesn't@29 hold@33 dinner@35 for@38 anybody.@42
A tiny plane crosses the sky full of meadows over the red porch roof (king far away); down to GRANNY behind her Sunday table: she looks at the empty chair, taps her big watch @35 + @38, drags the roast chicken to herself @42 and guards it.
usage: /opt/bpy/bin/python shot06.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q3 as Z
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
F = 49; KEYF = dict(a=12, b=36, c=47)
def path(f):
    """One move: from the sky over the roof down and in to Granny."""
    t = W.sm(2, 30, f); u = W.sm(2, F + 2, f)
    return Vector((-1.5, -6.6, 1.9)).lerp(Vector((.16, -1.12, 1.86)), u), Vector((.95, 1.6, 5.9)).lerp(Vector((.0, 1.6, 1.54)), t), 22 + 4 * u
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
    s = W.setup('day', spp, pct); T.anim_setup(F)
    W.granny_yard(F, dinner_=False); pl = Z.dinner_loose(W.TABLE); W.chair((-1.25, -.35, 0), 180); W.chair((1.25, -.35, 0), 180, '#ff7a5a')
    k = W.cow(110, (127, 260, 88), -24); W.meadow((127, 267, 90), 68, 1, n=13)
    for i, (x, y, z, r) in enumerate(((-70, 300, 120, 34), (-150, 420, 215, 60), (20, 520, 290, 70), (250, 560, 330, 80), (-30, 620, 170, 46))): W.meadow((x, y, z), r, i)
    Z.glints(k); k.live(F, blinks=(16, 44)); k.head_to(-2, 8, 0, 0); k.head_to(F + 4, 11, -4, 3); k.look(-2, -.2, -.5); k.look(F, 0, -.6)
    # ---- the plane I am in: from the king's side across the sky
    p = W.plane(1.35); pos = lambda f: Vector((52, 150, 97)).lerp(Vector((-66, 78, 50)), (f + 4) / 40)
    Z.path_fly(p, pos, -2, F + 4, lambda f: -10, 4)
    # ---- Granny
    g = W.granny(); P0 = (-.12, 1.56, .14); T.box('Stool', (.9, .5, .14), (-.12, 1.62, .07), B.mat('StoolW', '#ff9a3c', .6)); Z.watch(g, 'L'); Z.brows(g, [(-2, .1), (17, .1), (20, .8), (31, .7), (33, .3), (38, .3), (40, .9), (F + 3, .9)]); L = lambda f, e=None, **kw: A.plant(g, f, P0, 0, 'stand', e, **kw)
    hip = dict(la=(-6, 34), le=62, ra=(-6, 34), re=62)
    L(-2, 'flat', head=(-8, 16, 0), **hip); L(9, None, head=(-6, 18, 2), **hip); L(16, None, head=(8, 30, 3), **hip); L(21, 'determined', head=(8, 30, 3), **hip); L(26, None, head=(2, 0, 0), **hip)
    L(28, None, head=(3, -13, 0), **hip); L(30, None, head=(3, 13, 0), **hip)
    wl = dict(la=(134, 80), le=62, body=(3, 8, 0))                                # watch arm high across the chest, dial to the lens
    def tap(f, off, **kw):
        g.P('stand', **wl, **kw); W.bpy.context.view_layer.update(); mw = DI.matrix_world; n = (mw.to_3x3() @ Vector((0, -1, 0))).normalized()
        ar, br, er = Z.hand_ik(g, 'R', mw.translation + n * (.05 + off) + Vector((-.06 - off * .5, 0, -.05 - off * .4)), tip=1.05); L(f, None, **wl, ra=ar, re=br, **kw)
    DI = W.bpy.data.objects['Dial']
    tap(33, .16, head=(10, 10, 0)); tap(35, .03, head=(14, 10, 0)); tap(36.5, .12, head=(12, 8, 0)); tap(38, .03, head=(14, 6, 0)); tap(39, .08, head=(4, 0, 0))
    # ---- the chicken comes to Granny
    P1, P2 = Vector((0, .70, .82)), Vector((-.12, .93, .82))
    def grab(f, c, body, e=None, **kw):
        g.P('stand', body=body); q = {}
        for sd, sx in (('L', 1), ('R', -1)): an, b, er = Z.hand_ik(g, sd, c + Vector((sx * .45, .16, .13))); q[sd.lower() + 'a'] = an; q[sd.lower() + 'e'] = b
        L(f, e, body=body, **q, **kw)
    grab(41, P1 + Vector((0, .05, 0)), (24, 0, 0), 'angry', head=(-14, 4, 0)); grab(42, P1 + Vector((0, .05, 0)), (24, 0, 0), None, head=(-14, 4, 0)); grab(45, P2, (12, 0, 0), None, head=(2, 14, 5)); grab(47, P2, (13, 0, 0), None, head=(3, 6, 5)); grab(F + 3, P2, (13, 0, 0), None, head=(3, 2, 6))
    for x in (-1, 1): fo = W.fork(f'Fk{x}', False); fo.location = (x * .62 - .30, .26, .822); fo.rotation_euler = (math.radians(90), 0, math.radians(180))
    for f, q in ((1, P1), (42, P1), (43.5, P1.lerp(P2, .6) + Vector((0, 0, .03))), (45, P2), (F + 3, P2)): A.key_obj(pl, f, q)
    for f, x, z in ((1, .5, .3), (12, .6, 0), (15, .9, -.4), (23, .9, -.4), (25, 0, .1), (32, 0, .1), (33, .5, -.9), (38, .4, -.9), (39, 0, .2), (43, .3, .2), (45, 1, -.1), (46, 1, -.1), (47, 0, .2)): g.gaze(f, x, z)
    W.face_light((-.35, -.5, 2.2), 44); W.tufts([(x * .37 - 3, -3.2 - (x % 3) * .4, 0) for x in range(18)], F, 1.0, 4)
    cam = T.camera(*path(1)[:2], 22)
    for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
    W.finish(); A.render_block(s, mode, KEYF, __file__)
