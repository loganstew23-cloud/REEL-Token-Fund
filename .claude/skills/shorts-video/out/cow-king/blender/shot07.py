"""SHOT 07 (F46): Problem@3 is,@8 no@16 plane@19 can@22 land@25 until@28 everybody@33 moos.@39
EPIC WIDE. High over the bay: the colossal king on his meadow holds one hoof across like a landing strip; coloured planes with red lamps circle him in a tilted ring, my white plane passes near the lens and joins them. One orange plane comes in: nose up, shiver, moo rings@39, its lamp goes GREEN, it lands on the hoof.
usage: /opt/bpy/bin/python shot07.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q3 as Z
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
F = 46; KEYF = dict(a=8, b=30, c=44); H = 200.0; S = H / 10
def path(f):
    """Slow orbit to the right round the king with a gentle push-in towards the hoof."""
    t = W.sm(-8, F + 5, f); az = math.radians(-24 + 28 * t); R = 232 - 62 * t; c = Vector((0, -30, 0))
    return c + Vector((math.sin(az) * R, -math.cos(az) * R, 84 + 4 * t)), Vector((4 + 2 * t, -30, 92 - 1 * t)), 22 + 1.5 * t
HOOF = Vector((-.25, -3.35, 3.10)) * S                                          # hoof tip: the landing strip lies across, screen left
COLS = [None, ('#ff9a1f', '#ffffff', '#e8264a'), ('#3f7fe8', '#ffffff', '#ffd23a'), ('#ff5fa2', '#ffffff', '#6a3fd0'), ('#8a5af0', '#ffd23a', '#ffffff'), ('#ffd22e', '#e8264a', '#2a62d8'), ('#19b8b4', '#ffffff', '#ff5a5a'), ('#ff5148', '#ffffff', '#ffd23a')]
def ring(a, r=1.0):
    """Tilted ring round the king: low in front (under his chin line), high behind his crown."""
    return Vector((math.sin(a) * 112 * r, -math.cos(a) * 100 * r - 6, 122 - math.cos(a) * 46 * r))
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
    s = W.setup('air', spp, pct); T.anim_setup(F); W.sea(F, -420, False)
    k = W.cow(H, (0, 0, 0)); mk = W.meadow((0, 12, 4), 124, 1, n=13)
    Z.hamlet(mk, [(-14, -60, 12, 'h'), (3, -66, -8, 'h'), (21, -60, -25, 'h'), (-30, -64, 30, 'h'), (-22, -56, 0, 'p'), (12, -58, 0, 'p'), (-5, -70, 0, 'b'), (30, -68, 0, 'p'), (-38, -70, 0, 'p'), (13, -72, 0, 'b')])
    for i, (x, y, z, r) in enumerate(((-250, 330, 40, 62), (270, 420, 120, 78), (-420, 700, 190, 100), (430, 260, -70, 70), (120, 800, 260, 90), (-190, 120, -120, 58), (210, 60, -150, 60), (-620, 1100, 60, 130), (640, 1200, 200, 140))): W.meadow((x, y, z), r, i)
    # ---- the king: one hoof is the landing strip; slow head, he follows the plane with his eyes
    for f, dz in ((-2, 0), (24, 0), (43, 0), (44.5, -3.2), (F + 4, -1.6)): k.arm(f, 'L', HOOF + Vector((0, 0, dz)), side=1.5)
    Z.glints(k); k.live(F, blinks=(22,)); k.lids(38, .72); k.lids(42, .84)
    for f, n, t, ti in ((-2, 6, 14, 0), (12, 6, 10, 2), (30, 12, -8, 3), (40, 15, -10, 3), (43, 18, -6, 5), (F + 4, 19, -5, 6)): k.head_to(f, n, t, ti)
    for f, x, z in ((-2, .5, -.2), (12, .4, -.2), (17, -.7, -.3), (34, -.6, -.5), (42, -.1, -.85), (F + 4, 0, -.9)): k.look(f, x, z)
    # ---- planes
    P = Z.fleet(COLS, 1.45, 2.4); w0 = math.radians(1.55)
    for i, p in enumerate(P[2:]):
        a0 = math.radians((25, 70, 112, 155, 198, 257)[i]); Z.path_fly(p, lambda f, a0=a0, r=(1, 1, 1, 1, 1, .7)[i]: ring(a0 + w0 * f, r) + Vector((0, 0, 2.5 * math.sin(f * .16 + a0 * 3))), -1, F + 4, lambda f: -16, 2)
    # mine: close past the lens, then away into the ring
    Q = [Vector(v) for v in ((-150, -236, 62), (-66, -186, 66), (4, -138, 84), (43, -82, 106), (74, -20, 124))]
    def spl(pts, u):
        u = max(0, min(len(pts) - 1.001, u)); i = int(u); t = u - i; g = lambda j: pts[max(0, min(len(pts) - 1, j))]; a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); return .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
    Z.path_fly(P[0], lambda f: spl(Q, .62 + f / 19), -1, F + 4, lambda f: -12, 1)
    # ---- the lander: glides in from the left, moos, turns green, touches down on the hoof
    L = P[1]; import bpy; s.frame_set(43); bpy.context.view_layer.update(); el = k.el['L'].matrix_world; tip, wr = el @ Vector((0, 0, -1.45)), el @ Vector((0, 0, -.55)); ax = (wr - tip).normalized(); up = Vector((0, 0, 1)); print('strip', tip, wr)
    gear = 3.1 * 1.45; top = .455 * S; end = tip.lerp(wr, .42) + up * (top + gear); touch = end - ax * 15
    way = [end - ax * 190 + Vector((0, -34, 26)), end - ax * 120 + Vector((0, -20, 15)), end - ax * 62 + Vector((0, -6, 8)), touch + up * .3]
    def lp(f):
        if f <= 43: return spl(way, 3 * (max(0, f + 1) / 44) ** .95 if f > -1 else 0)
        return touch.lerp(end, 1 - (1 - min(1, (f - 43) / 5)) ** 2)
    for i in range(-2, 2 * (F + 4) + 1):
        f = i / 2; q = lp(f); d = (lp(f + .5) - lp(f - .5)) if 0 < f < 42 else ax * 1.0; d = d.normalized(); no = W.sm(36.5, 39, f) * (1 - W.sm(40.5, 42.5, f)); d = (d + up * (.34 * no)).normalized(); sh = no * 2.2 * math.sin(f * 3.6)
        dip = -3.2 * W.sm(43, 44.5, f) + 1.6 * W.sm(44.5, F + 4, f); Z.fly(L, f, q + up * (dip + .9 * no), d, -10 * (1 - W.sm(8, 30, f)) + sh)
    W.lamp(L, 1, 0); W.lamp(L, 38.4, 0); W.lamp(L, 39.2, 1); W.lamp(L, F + 4, 1)
    hg = Z.glow('GlowG', '#2cff62', 7.0, L.light); hg.scale = (.001,) * 3
    for f, v in ((1, .001), (38.4, .001), (39.6, .45), (41, .22), (43, .26), (F + 4, .22)): W.fkey(hg, f, scale=(v / 1.0,) * 3)
    gl = W.light('GreenL', (0, 0, 0), 1, '#3dff6a', 1.5); gl.parent = L.root; gl.location = (0, -1, 6.5)
    for f, v in ((1, 0), (38.4, 0), (39.4, 5000), (F + 4, 3500)): gl.data.energy = v * T.gain(); gl.data.keyframe_insert('energy', frame=f)
    Z.moo_rings(L.root, (0, -13.5, .3), 38.4, 3, .9, go=9.0, r1=6.5, life=3.6)
    cam = T.camera(*path(1)[:2], 22)
    for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
    W.finish(); A.render_block(s, mode, KEYF, __file__)
