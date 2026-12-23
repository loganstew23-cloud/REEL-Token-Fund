"""SHOT 12 (F53): My@4 100@6 went@11 back@13 on@16 the@18 hook,@19 and@25 down@28 we@31 went,@33 couch@41 included.@45
A (1-27) sunset in the bucket: I stand in the mouth of the hook and hang the 100 back on its point @19; the line gets tight. CUT @28 (allowed in the brief).
B (28-53) outside: the line swings out over the sunset land and everybody rides it down: first the hook with the 100, then the folk on their planks, the lady on her couch @41, mailman and me on top (same layout as shot 13).
usage: python shot12.py -- a|b|c|anim|<frame> [pct] [spp]     two scenes, so `anim` runs itself twice with FRANGE (2-55, 56-107)"""
import sys, os, math, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 53; KEYF = dict(a=19, b=41, c=52); CUT = 28; part = os.environ.get('Q3PART')
if mode == 'anim' and not part:
    lo, hi = (int(x) for x in os.environ.get('FRANGE', f'2-{2 * F + 1}').split('-'))
    for p, l, h in (('A', max(lo, 2), min(hi, 2 * CUT - 1)), ('B', max(lo, 2 * CUT), hi)):
        if l <= h: subprocess.run([sys.executable, os.path.abspath(__file__), '--', *a], env=dict(os.environ, Q3PART=p, FRANGE=f'{l}-{h}'), check=True)
    sys.exit(0)
_f = KEYF[mode] if mode in KEYF else int(mode) if mode.isdigit() else 1; part = part or ("A" if _f < CUT else "B")
import time; _t = time.time()
import world as W, kit_q3 as Q
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
if part == 'A':
    s = W.setup('bucket', spp, pct); T.anim_setup(F); c = Q.camp_cast(F, target=(.6, 0, 1.5), move={3: (-2.5, 2.2), 12: (4.1, 3.0), 10: (.55, 3.3), 17: (-3.6, .3), 6: (2.4, 4.2)}); c.couch.location = (3.05, 1.3, 0); c.lady.sit_at((2.72, 1.15, .50), -22, 'sit', 1, 'smile', la=(38, -6), ra=(38, -6), le=62, re=62, head=(0, -28, 0)); c.lady.rz = -22; c.lady.hd = (0, -28, 0); c.mail.root.location = (-1.25, 1.15, .02); c.mail.rz = 34; Q.hold(c.mail, 1, head=(0, 24, 0))
    sp = Q.sunpool(38000, color=(1.0, .56, .26)); sp.location = (-12, -14, 44); Q.pool(sp, None, (1.5, 1.0), 5.2); W.state(None, night=1); W.sun(None, 14, -34); Q.dusk(c, None, 1); Q.lamp(c.lamps, 1, 1)
    h = W.hook(bill_=False); EZ = 2.70; tip = Vector((h.tip.x, 0, EZ + h.tip.z)); up = lambda f: 0 if f < 24 else (.16 * W.sm(24, 26.5, f) + (.5 * W.sm(26, 30, f)))
    for f in range(1, F + 3): W.fkey(h.root, f, location=(0, 0, EZ + up(f)), rotation_euler=(0, .012 * math.sin(f * .5) + .03 * W.sm(17, 19, f) * math.exp(-max(0, f - 19) / 6) * math.cos((f - 19) * .9), 0))
    import kit_q4 as Q4; old = {o.name for o in Q.bpy.data.objects}; Q4.step((0, 0, 1.12), 1, '#ff3f4a'); Q4.step((0, 0, 2.3), -1, '#3f8fe8'); Q.parent_new(old, h.root)
    m = W.me(); Q.fingers(m, 'L'); n = Q.note(.88, F=F); n.bill.location = (.40, -.02, .02); P = (.50, .50, .02)
    def me(f, hand, turn=8, head=(0, 0, 0), curl=.75, expr=None, near=(80, 5, 50), ra=(4, 8), re=12, **kw):
        A.plant(m, f, P, turn, 'stand', expr, head=head, ra=ra, re=re, **kw); (x, o), e = Q.ik(m, 'L', hand, near); A.plant(m, f, P, turn, 'stand', None, head=head, la=(x, o), le=e, ra=ra, re=re, **kw); Q.grip(m, f, curl)
    H0, H1 = Vector((.92, .02, 1.02)), tip + Vector((.05, .10, -.10)); path_ = lambda f: H0.lerp(H1, W.sm(6, 16.5, f)) + Vector((.03, -.02, .10)) * math.sin(math.pi * W.sm(8, 17, f)) * .8 + Vector((0, 0, .06)) * (W.sm(13, 16, f) - W.sm(16.5, 19, f))
    for f in (1, 4, 6, 8, 10, 12, 14, 16, 17.5, 19, 21): me(f, path_(f), head=(10 - 16 * W.sm(6, 16, f), 22 + 8 * W.sm(6, 16, f), 0), expr={1: 'smile', 19: 'smile'}.get(f))
    for f in range(1, 20): p = path_(f); Q.nkey(n, f, p + Vector((0, -.12, .06)).lerp(Vector((-.03, -.18, .06)), W.sm(12, 19, f)), (-14 * (1 - W.sm(4, 14, f)), 6 * W.sm(12, 19, f), -8))
    for f in range(20, F + 3): Q.nkey(n, f, h.root.location.lerp(Vector((0, 0, EZ + up(f))), 1) + Vector((h.tip.x + .02, -.08, h.tip.z - .04)), (0, 6 + 5 * math.sin((f - 19) * .8) * math.exp(-(f - 19) / 9), -8))
    me(23, tip + Vector((.10, .02, -.40)), head=(0, 6, 0), curl=.2, expr='grin'); me(25, tip + Vector((.06, .10, -.42)), head=(-8, 0, 0), curl=1); me(F, tip + Vector((.06, .10, -.40)), head=(-12, 0, 0), curl=1)
    Q.turn(c.mail, 20, (.5, .5, 0), 'grin'); W.face_light((1.1, -2.0, 2.3), 62).visible_glossy = False
    def path(f): t = W.sm(-6, 30, f); return Vector((-.30, -4.6, 1.75)).lerp(Vector((.35, -3.7, 1.60)), t), Vector((.90, .3, 1.10)).lerp(Vector((1.0, .3, 1.24)), t), 27
else:
    import kit_q4 as Q4
    s = W.setup('sunset', spp, pct); T.anim_setup(F); W.farland(F); r = Q.riders(F); Z = 520.0; g = lambda f: (1 - min(1, max(0, f - 26.5) / 26.5)) ** 1.9; cz = lambda f: Z + 5.0 * g(f) - .10 * (f - 28)
    for f in range(26, F + 5): k = g(f); a_ = 9 * k * math.cos((f - 27) * .06) - 1.6 * math.sin((f - 34) * .19) * W.sm(34, 46, f); W.fkey(r.root, f, location=(-1.5 * k, 0, cz(f) + 10.6 * k), rotation_euler=(0, math.radians(a_), 0))
    r.me.face(26, 'smile'); r.mail.face(26, 'smile'); r.me.face(46, 'smile'); r.me.face(51.5, 'smile'); l = r.lady
    for f, ra, re, hd, e in ((26, (38, -6), 62, (4, -10, 0), 'smile'), (37, (38, -6), 62, (2, -8, 0), 'smile'), (41, (20, 128), 40, (-2, -10, 5), 'grin'), (45, (20, 116), 62, (-2, -10, -3), None), (49, (20, 128), 38, (-2, -10, 4), None), (F + 4, (20, 116), 60, (-2, -10, 0), None)): l.sit_at(r.seat, -8, 'sit', f, e, head=hd, la=(24, 16), ra=ra, re=re, lk=78 + 8 * math.sin(f / 5), rk=78 - 8 * math.sin(f / 5))
    for q, k, n_ in (((2.1, -4.0, 1.0), 170, 'Fa'), ((1.9, -4.4, -3.6), 230, 'Fb'), ((1.8, -4.4, -8.6), 200, 'Fc')): o = W.face_light(q, k, name=n_); o.visible_glossy = False; o.parent = r.root
    for k, (x, y, z, r_) in enumerate(((-30, 46, -26, 9), (48, 78, -40, 15), (-70, 130, -40, 24), (-9, 30, -30, 4.5))): c = W.cloud((0, 0, 0), r_, 30 + k); [W.fkey(c, f, location=(x, y, Z + z + f * .10)) for f in (-2, F + 6)]; Q4.fcurve_linear(c)
    Q4.gull('Gu', F, lambda f: (4.6 - .16 * (f - 28), 7 + .05 * f, Z - 1.2 + .5 * math.sin(f / 7)), 1.2, 7)
    def path(f): t = W.sm(24, F + 6, f); return Vector((1.7 - .5 * t, -8.6 + .7 * t, cz(f) + .5)), Vector((.12, 0, cz(f) - 2.35)), 27
cam = T.camera(*path(1)[:2], path(1)[2])
for f in range(1 if part == 'A' else 26, (F if part == 'B' else 30) + 3, 2): l_, t_, le = path(f); T.cam_key(cam, f, l_, t_, lens=le)
W.finish(); print(f'build {time.time() - _t:.0f} s'); A.render_block(s, mode, KEYF, __file__)
