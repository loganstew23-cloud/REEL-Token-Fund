"""SHOT 12 (F25): He@3 put@5 us@7 down@9 right@13 in@16 her@17 yard.@19
From the porch over the dinner table: the king, sitting at the end of Granny's lawn, lowers the whole plane between his two cream-socked hooves, touch @13 with a small bounce, grass and petals fly, hooves slide out and lift. Granny holds the tablecloth and her glasses.
usage: /opt/bpy/bin/python shot12.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q6 as J, kit_q3 as Z, bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
F = 25; KEYF = dict(a=3, b=13, c=24); KH = 66; KY = -77; PY = -51
def path(f):
    t = W.sm(-8, F + 8, f); return Vector((.50, 4.05, 2.72)).lerp(Vector((.20, 3.45, 2.45)), t), Vector((-.1, -30, 9.0)).lerp(Vector((-.1, -30, 8.9)), t), 21 + 1.0 * t
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
    s = W.setup('gold', spp, pct); T.anim_setup(F); J.yard(F); W.sun(None, 36, 158)
    k = W.cow(KH, (0, KY, 0), 180); W.meadow((0, KY - 4, 1.2), 34, 1, n=13); W.meadows([(-120, -420, 120, 46), (150, -560, 170, 60), (-260, -800, 230, 90), (260, -1000, 300, 110)])
    p = W.plane(); G = 3.08
    # ---- plane height: down on 9-13, one small bounce
    HT = {-3: 17.5, 1: 14.6, 5: 9.6, 9: 3.4, 13: 0, 14.5: .55, 16: 0, 17: .10, 18: 0, F + 4: 0}
    tilt = {-3: 5, 5: 4, 11: -3, 14: 1.5, 17: 0, F + 4: 0}
    for f, z in HT.items(): W.fkey(p.root, f, location=(0, PY, G + z))
    for f, r in tilt.items(): p.root.rotation_euler = (0, math.radians(r), math.radians(180)); p.root.keyframe_insert('rotation_euler', frame=f)
    # ---- he leans down with it; hooves under the wing tips; after the touch they slide out and lift
    J.bender(k); zt = J.curve(HT); ln = J.curve({-3: 6, 2: 9, 13: 27, 17: 27, F + 4: 15}); nod = J.curve({-3: 12, 13: 4, 17: 2, F + 4: 0}); tl = J.curve({14: 0, F: 5})
    for f in range(-2, F + 5):
        k.lean(f, ln(f)); k.head_to(f, nod(f), 0, tl(f)); o = W.sm(14, 20, f); up = W.sm(17, F + 3, f)
        for sd, sx in (('L', -1), ('R', 1)): k.arm(f, sd, (sx * (11.4 + 5.0 * o), PY + 1.6 - 1.5 * up, max(.15, zt(f) + .15) + 9 * up), .55)
    Z.glints(k); k.live(F, blinks=(17,)); k.look(-2, 0, -.7); k.look(15, 0, -.7); k.look(20, 0, -.35); k.look(F + 4, 0, -.35)
    J.tuft_bits((0, PY, 0), 12.6, 110, 11, 4, 2.2, 5); J.tuft_bits((-1, -9, 0), 13.5, 50, 6, 7, .5, 1.8, 14)
    # ---- Granny on the lawn side of the table: a hand on the cloth, a hand on her glasses; then she turns round, pleased
    for o in bpy.data.objects:
        if o.name.startswith('P_chair#28b4b4') and abs(o.location.y + .35) < .3: o.hide_render = True
    g = W.granny(); Z.watch(g, 'L'); Z.brows(g, [(-2, 0), (8, 0), (11, -.4), (15, -.4), (18, .1), (F + 4, .1)]); P0 = (-.80, -.62, 0); CL = dict(la=(26, 50), le=14); GL = dict(ra=(62, -22), re=122); DN = dict(ra=(4, 12), re=26)
    A.plant(g, -2, P0, 92, 'stand', 'open', head=(-16, -14, 0), **CL, **DN); A.plant(g, 7, P0, 92, 'stand', None, head=(-12, -14, 0), **CL, **DN)
    A.plant(g, 11, P0, 90, 'stand', 'scream', head=(0, -6, 3), body=(5, 0, 0), **CL, **GL); A.plant(g, 14, P0, 90, 'stand', None, head=(-6, -2, 5), body=(-4, 0, 0), **CL, **GL)
    A.plant(g, 16.5, P0, 94, 'stand', 'smile', head=(0, 0, 0), **CL, **GL); A.plant(g, 20.5, P0, 122, 'stand', 'smile', head=(-8, 34, 0), la=(8, 22), le=20, ra=(8, 14), re=26); A.plant(g, 22.5, P0, 128, 'stand', None, head=(4, 36, 3), la=(8, 22), le=20, ra=(8, 14), re=26); A.plant(g, F + 4, P0, 128, 'stand', None, head=(-10, 36, 3), la=(8, 22), le=20, ra=(8, 14), re=26)
    W.face_light((.3, 1.6, 2.3), 45)
    J.shoot(path, F, mode, KEYF, __file__, s)
