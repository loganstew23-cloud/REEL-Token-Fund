"""Build agent q1 kit (shots 02-04): baked rounded boxes, kitchen set, lava front, stretchy ropes, clods.   import kit_q1 as Q"""
import os, math, random
import bpy, bmesh
from mathutils import Vector, Euler, noise
import world as W
T, B, BT, A, M, K = W.T, W.B, W.BT, W.A, W.M, W.K; rad = math.radians

def threads(s):
    s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('RTHREADS', '2'))

def rb(size, loc, m, bv=.03, rot=(0, 0, 0), seg=2):
    """Rounded box with the bevel baked in the mesh (survives W.join)."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts); bv = min(bv, min(size) * .45)
    if bv: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bv, segments=seg, profile=.5, affect='EDGES')
    o = T.mesh_obj('rb', bm, m); o.location = loc; o.rotation_euler = rot; return o

def ring(R, r, m, n=14, k=8):
    bm = bmesh.new(); g = [[bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b))) for b in [j * math.tau / k for j in range(k)]] for a in [i * math.tau / n for i in range(n)]]
    for i in range(n):
        for j in range(k): bm.faces.new((g[i][j], g[(i + 1) % n][j], g[(i + 1) % n][(j + 1) % k], g[i][(j + 1) % k]))
    return T.mesh_obj('ring', bm, m, smooth=True)

def lathe(prof, m, n=24):
    """Surface of revolution from [(r, z)...]."""
    bm = bmesh.new(); g = [[bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for a in [i * math.tau / n for i in range(n)]] for r, z in prof]
    for i in range(len(prof) - 1):
        for j in range(n): bm.faces.new((g[i][j], g[i][(j + 1) % n], g[i + 1][(j + 1) % n], g[i + 1][j]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0002); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return T.mesh_obj('lathe', bm, m, smooth=True)

def checker(name, a, b, s=.42, rough=.28):
    if name in B._M: return B._M[name]
    g = W.mk(name); c = g.N.new('ShaderNodeTexChecker'); c.inputs['Scale'].default_value = 1 / s; mp = g.N.new('ShaderNodeMapping'); mp.inputs['Location'].default_value = (.013, .017, .31); g.L.new(g.tc.outputs['Object'], mp.inputs[0]); g.L.new(mp.outputs[0], c.inputs['Vector'])
    c.inputs['Color1'].default_value = (*B.lin(a), 1); c.inputs['Color2'].default_value = (*B.lin(b), 1); g.L.new(c.outputs['Color'], g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = rough; return g.m

def stripes(name, a, b, w=.30, axis='X'):
    if name in B._M: return B._M[name]
    g = W.mk(name); x = g.xyz(g.tc.outputs['Object'])[axis]; f = g.math('FRACT', g.math('DIVIDE', x, w)); c = g.mix(g.math('GREATER_THAN', f, .5), a, b); g.L.new(c, g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .75; return g.m

def loop_mesh(c):
    k = f'P_loop{c}'
    if k not in W._P: W._P[k] = W.join([ring(.030, .013, M(f'Loop{c}', c, .5), 12, 6)], k)
    return W._P[k]

# ============================================================================================= KITCHEN (shot 02)
KO = Vector((0, 8.0, 8.2))          # window wall inner face y = 0 local, floor z = 0 local
def kitchen():
    """Our kitchen, upstairs at the back of the house, big window to +Y. Local frame: x -2.15..2.15, y -7..0, z 0..4.2. Returns (root, dict of moving parts)."""
    kt = B.empty('Kitchen', KO); P = {}; o = []; Wt = M('TrimW', '#fffdf6', .5); Ye, Te = M('CupY', '#ffc93c', .4), M('CupT', '#19b0a8', .4); Go = M('Gold2', '#ffd23f', .3); Wp = stripes('Wallp', '#ffd9a0', '#ffe8c2', .34); WpY = stripes('WallpY', '#ffd9a0', '#ffe8c2', .34, 'Y'); Ws = M('Wains', '#7fd0c4', .5)
    hw, H_ = 2.15, 4.2; wx, z0, z1 = 1.40, .98, 3.62
    for sz, lc, m in (((hw - wx, .22, H_), (-(hw + wx) / 2, .11, H_ / 2), Wp), ((hw - wx, .22, H_), ((hw + wx) / 2, .11, H_ / 2), Wp), ((2 * wx, .22, z0), (0, .11, z0 / 2), Ws), ((2 * wx, .22, H_ - z1), (0, .11, (H_ + z1) / 2), Wp), ((.2, 3.9, H_), (-hw - .1, -1.75, H_ / 2), WpY), ((.2, 3.9, H_), (hw + .1, -1.75, H_ / 2), WpY)): o.append(T.box('w', sz, lc, m))
    o.append(T.box('fl', (2 * hw, 7.4, .1), (0, -3.6, -.05), checker('KFloor', '#fff3de', '#2fa7a0')))
    o.append(T.box('cl', (2 * hw, 3.7, .1), (0, -1.75, H_ + .05), M('CeilC', '#fff1d6', .8)))
    for y in (-.75, -2.0, -3.25): o.append(rb((2 * hw, .20, .24), (0, y, H_ - .1), W.two('BeamW', '#c98a50', '#a3683a', 2.4, .7), .03))
    for x in (-1, 1): o += [rb((.06, 7.2, .16), (x * (hw - .03), -3.6, .08), Wt, .02)]
    # window: thick white frame, deep sill, two mullions, one transom
    for sz, lc in (((.14, .30, z1 - z0 + .2), (-wx, .05, (z0 + z1) / 2)), ((.14, .30, z1 - z0 + .2), (wx, .05, (z0 + z1) / 2)), ((2 * wx + .14, .30, .14), (0, .05, z1)), ((2 * wx + .5, .42, .09), (0, -.06, z0)), ((.07, .12, z1 - z0), (-.98, .10, (z0 + z1) / 2)), ((.07, .12, z1 - z0), (.98, .10, (z0 + z1) / 2)), ((2 * wx, .15, .066), (0, .10, 3.32))): o.append(rb(sz, lc, Wt, .025))
    # clock over the window: 12 ticks, no numbers
    for q in (T.cyl('ck', .235, .235, .07, (0, -.045, 3.91), M('ClkR', '#ff4f6d', .35), seg=32, rot=(rad(90), 0, 0)), T.cyl('ck2', .195, .195, .075, (0, -.05, 3.91), Wt, seg=32, rot=(rad(90), 0, 0))): o.append(q)
    for k in range(12): a = k * math.tau / 12; o.append(T.box('tk', (.012, .01, .035 if k % 3 else .055), (math.sin(a) * .16, -.09, 3.91 + math.cos(a) * .16), M('Ink2', '#2b2233', .5), rot=(0, a, 0)))
    for a, l, w_ in ((-128, .10, .022), (-60, .15, .015)): o.append(T.box('hd', (w_, .012, l), (math.sin(rad(a)) * l / 2, -.095, 3.91 + math.cos(rad(a)) * l / 2), M('Ink2', '#2b2233', .5), rot=(0, rad(a), 0)))
    # RIGHT: base cupboards + stove, wall cupboards, tiles
    o.append(rb((.66, 3.3, .86), (hw - .33, -1.72, .47), Te, .02)); o.append(rb((.74, 3.38, .07), (hw - .36, -1.72, .935), W.two('TopW', '#f0c48a', '#d99a5e', 3, .5), .02))
    for y in (-.42, -1.08, -2.68, -3.05): o += [rb((.03, .56 if y > -2 else .34, .56), (hw - .67, y, .38), M('CupT2', '#23c4ba', .4), .02), T.sphere('kb', .03, (hw - .70, y - .18 * (y > -2), .58), Go, seg=8, ring=6), rb((.03, .56 if y > -2 else .34, .15), (hw - .67, y, .78), M('CupT2', '#23c4ba', .4), .015)]
    o += [rb((.68, .74, .90), (hw - .33, -1.88, .47), M('StoveR', '#ff5a4e', .35), .03), rb((.03, .54, .34), (hw - .68, -1.88, .42), M('OvenG', '#3a2a40', .15), .02), rb((.05, .56, .035), (hw - .72, -1.88, .66), Go, .015)] + [T.sphere('nb', .032, (hw - .69, -1.88 + d, .78), Wt, seg=10, ring=6) for d in (-.24, -.08, .08, .24)] + [T.cyl('pl', .13, .13, .03, (hw - .36 + a, -1.88 + b, .985), M('OvenG', '#3a2a40', .15), seg=18) for a, b in ((-.15, -.18), (.15, -.18), (-.15, .18), (.15, .18))]
    o.append(T.box('tl', (.02, 3.3, .62), (hw - .01, -1.72, 1.28), checker('KTile', '#fffaf0', '#ffd98a', .155, .25)))
    for y in (-.62, -1.38, -2.9): o += [rb((.36, .70, .82), (hw - .18, y, 2.02), Ye, .025), rb((.03, .60, .72), (hw - .37, y, 2.02), M('CupY2', '#ffd966', .4), .02), T.sphere('kb', .03, (hw - .40, y - .22, 1.76), Go, seg=8, ring=6)]
    o += [rb((.46, .80, .16), (hw - .24, -2.12, 2.0), M('HoodW', '#fffdf6', .4), .03), rb((.26, .34, .9), (hw - .16, -2.12, 2.5), M('HoodW', '#fffdf6', .4), .03)]
    # kettle, jars, bread, fruit bowl on the counter
    ket = lathe([(0, 0), (.13, 0), (.15, .06), (.13, .15), (.06, .20), (0, .21)], M('Kettle', '#3f8fe8', .2)); ket.location = (hw - .50, -1.70, 1.0); o += [ket, T.sphere('kk', .025, (hw - .50, -1.70, 1.225), Go, seg=8, ring=6), T.tube('ks', [(hw - .60, -1.62, 1.07), (hw - .70, -1.54, 1.14), (hw - .72, -1.52, 1.19)], .022, M('Kettle', '#3f8fe8', .2)), T.tube('kh', [(hw - .50 + .10 * math.cos(a), -1.70 - .02, 1.17 + .13 * math.sin(a)) for a in [math.pi * j / 6 for j in range(7)]], .014, M('OvenG', '#3a2a40', .15))]
    for k, (y, c) in enumerate(((-2.62, '#ff8fc0'), (-2.84, '#7a5cf0'), (-3.04, '#ffb02e'))): o += [T.cyl('jr', .085, .085, .20 + .04 * k, (hw - .30, y, 1.07 + .02 * k), M(f'Jar{k}', c, .25), seg=16), T.cyl('jl', .09, .09, .035, (hw - .30, y, 1.19 + .04 * k), W.two('BeamW', '#c98a50', '#a3683a', 2.4, .7), seg=16)]
    fb = lathe([(0, .02), (.09, .0), (.17, .06), (.21, .13), (.195, .13), (.15, .07), (0, .045)], M('Bowl2', '#3f8fe8', .25)); fb.location = (hw - .42, -.92, .97); o.append(fb); r = random.Random(3)
    for k, (dx, dy, dz, c) in enumerate(((-.07, -.05, .10, '#ff4b3e'), (.07, -.04, .10, '#ff9a2a'), (0, .08, .10, '#7ccf4a'), (.0, .0, .19, '#ff4b3e'), (.09, .07, .12, '#ffb02e'))): o += [T.sphere('fr', .068, (hw - .42 + dx, -.92 + dy, .97 + dz), M(f'Fru{c}', c, .35), seg=14, ring=10)]
    o += [T.tube('bn', [(hw - .52, -1.02, 1.12), (hw - .48, -.92, 1.17), (hw - .42, -.82, 1.13)], .030, M('Banana', '#ffe04a', .5))]
    # LEFT: fridge with drawings, shelf with cups, broom
    Fr = M('FridgeC', '#ff7f6a', .25); o += [rb((.76, .86, 1.98), (-hw + .39, -.62, 1.02), Fr, .09, seg=4), rb((.05, .80, .52), (-hw + .78, -.62, 1.70), M('FridgeD', '#ff9482', .25), .04, seg=3), rb((.05, .80, 1.30), (-hw + .78, -.62, .74), M('FridgeD', '#ff9482', .25), .04, seg=3), rb((.05, .045, .26), (-hw + .83, -.94, 1.64), Wt, .02), rb((.05, .045, .40), (-hw + .83, -.94, 1.10), Wt, .02), rb((.70, .80, .08), (-hw + .39, -.62, .05), M('OvenG', '#3a2a40', .15), .02)]
    fx = -hw + .812
    def paper(y, z, sh, tl):
        R = (rad(tl), 0, 0); q = lambda dy, dz: (fx + .008, y + dy * math.cos(rad(tl)) - dz * math.sin(rad(tl)), z + dy * math.sin(rad(tl)) + dz * math.cos(rad(tl))); L = [T.box('pp', (.006, .24, .28), (fx, y, z), Wt, rot=R), T.sphere('mg', .02, (fx + .012, y, z + .125), M('Mag', '#ff3f5f', .3), seg=8, ring=6)]
        for dy, dz, s, c, shp in sh:
            if shp == 'o': L.append(T.cyl('d', s, s, .006, q(dy, dz), M(f'Cr{c}', c, .8), seg=14, rot=(rad(tl), rad(90), 0)))
            elif shp == 't':
                bm = bmesh.new(); bm.faces.new([bm.verts.new(Vector(q(dy + a, dz + b)) + Vector((.002, 0, 0))) for a, b in ((-s, 0), (s, 0), (0, s * 1.2))]); L.append(T.mesh_obj('d', bm, M(f'Cr{c}', c, .8)))
            else: L.append(T.box('d', (.006, s * 2, s * 1.5), q(dy, dz), M(f'Cr{c}', c, .8), rot=R))
        return L
    o += paper(-.52, 1.72, [(.05, .05, .035, '#ffb02e', 'o'), (-.03, -.10, .08, '#7a5cf0', 't')], 6) + paper(-.62, 1.12, [(.0, -.05, .045, '#3f8fe8', 'b'), (0, -.01, .06, '#ff4f6d', 't'), (.07, .07, .025, '#ffb02e', 'o')], -5) + paper(-.42, .80, [(-.05, .02, .03, '#ff8fc0', 'o'), (.04, .02, .03, '#5fcf62', 'o'), (0, -.07, .03, '#18b8b0', 'b')], 8)
    o += [rb((.26, 1.5, .05), (-hw + .13, -2.05, 1.86), W.two('BeamW', '#c98a50', '#a3683a', 2.4, .7), .015), rb((.26, 1.5, .05), (-hw + .13, -2.05, 2.42), W.two('BeamW', '#c98a50', '#a3683a', 2.4, .7), .015)]
    for k in range(5): c = W.PAL[(k * 2 + 1) % 9]; o += [T.cyl('cup', .055, .065, .13, (-hw + .15, -1.45 - .3 * k, 1.95), M(f'Cup{c}', c, .3), seg=14), T.cyl('plt', .11, .11, .02, (-hw + .06, -1.45 - .3 * k, 2.56), M(f'Cup{W.PAL[(k * 3 + 2) % 9]}', W.PAL[(k * 3 + 2) % 9], .3), seg=20, rot=(0, rad(80), 0))]
    o += [rb((.55, 1.2, .82), (-hw + .28, -2.6, .43), Ye, .02), rb((.60, 1.26, .06), (-hw + .30, -2.6, .87), W.two('TopW', '#f0c48a', '#d99a5e', 3, .5), .02)] + [rb((.03, .52, .62), (-hw + .565, y, .42), M('CupY2', '#ffd966', .4), .02) for y in (-2.3, -2.9)] + [T.sphere('kb', .03, (-hw + .59, y, .62), Go, seg=8, ring=6) for y in (-2.5, -2.7)]
    o += [T.cyl('rd', .15, .15, .10, (-hw + .3, -2.35, .96), M('RadioR', '#7a5cf0', .4), seg=4), rb((.20, .40, .26), (-hw + .3, -2.75, 1.03), M('RadioR', '#7a5cf0', .4), .04), T.cyl('rs', .08, .08, .02, (-hw + .41, -2.68, 1.03), M('OvenG', '#3a2a40', .15), seg=16, rot=(0, rad(90), 0)), T.cyl('rk', .03, .03, .03, (-hw + .41, -2.86, 1.06), Go, seg=12, rot=(0, rad(90), 0))]
    # rug under the table
    o += [T.cyl('rug', 1.35, 1.35, .02, (0, -2.95, .01), M('RugR', '#ff8a5c', .95), seg=48), T.cyl('rug2', 1.12, 1.12, .024, (0, -2.95, .012), M('RugY', '#ffd98a', .95), seg=48), T.cyl('rug3', .9, .9, .028, (0, -2.95, .014), M('RugP', '#ff8fb0', .95), seg=48)]
    W.put(W.join(o, 'KitchenM'), (0, 0, 0), parent=kt)
    # ---- moving parts
    P['pans'] = []
    for k, (y, R_, c) in enumerate(((-1.15, .15, '#d9864a'), (-1.75, .19, '#e0a050'), (-2.40, .16, '#d9864a'))):                 # copper pans on a rail over the counter
        e = B.empty(f'pan{k}', (1.28, y, 3.28), kt); q = [T.cyl('a', R_, R_ * .92, .08, (0, 0, -.62 - R_ * .3), M('Copper', '#e08a4e', .25, .5), seg=24, rot=(0, rad(90), 0)), T.cyl('b', R_ * .86, R_ * .86, .085, (-.004, 0, -.62 - R_ * .3), M('CopperD', '#a85a38', .4, .3), seg=24, rot=(0, rad(90), 0)), rb((.025, .045, .46), (0, 0, -.30), M('OvenG', '#3a2a40', .15), .01), ring(.03, .009, M('OvenG', '#3a2a40', .15), 10, 6)]; q[-1].rotation_euler = (rad(90), 0, 0); q[-1].location = (0, 0, -.05); W.put(W.join(q, f'PanM{k}'), (0, 0, 0), parent=e); P['pans'].append(e)
    T.cyl('rail', .018, .018, 2.1, (1.28, -1.8, 3.28), Go, seg=8, rot=(rad(90), 0, 0)).parent = kt; [setattr(T.cyl(f'rh{y}', .012, .012, .86, (1.28, y, 3.70), Go, seg=6), 'parent', kt) for y in (-.95, -2.65)]
    P['curt'] = []
    for s in (-1, 1):                                                                                             # curtains: pleated, tied
        bm = bmesh.new(); g = []; n = 26
        for i in range(15):
            t = i / 14; wd = .46 * (1 - .52 * math.sin(math.pi * min(1, t * 1.25)) ** 1.5 * (t < .8) - .25 * (t >= .8)); g.append([bm.verts.new((-s * (q_ / n) * wd, .045 * math.sin(q_ / n * math.tau * 4), -t * 2.35)) for q_ in range(n + 1)])
        for i in range(14): [bm.faces.new((g[i][j], g[i][j + 1], g[i + 1][j + 1], g[i + 1][j])) for j in range(n)]
        c = T.mesh_obj(f'curt{s}', bm, checker('Gingh', '#ff6b7d', '#fff0e2', .085, .9), smooth=True); c.parent = kt; c.location = (s * 1.52, -.16, 3.72); P['curt'].append(c)
    T.cyl('crod', .022, .022, 3.5, (0, -.16, 3.72), Go, seg=8, rot=(0, rad(90), 0)).parent = kt
    for x, k_ in ((-1.12, 0), (1.14, 1)):                                                                          # plants on the sill
        e = B.empty(f'plant{k_}', (x, -.13, z0 + .045), kt); T.cyl(f'pt{k_}', .075, .10, .15, (0, 0, .075), M('PotO', '#ff7f3f', .6), seg=16).parent = e; W.put(W.tree_leaf(), (0, 0, .13), parent=e, s=.8); [setattr(T.sphere(f'pf{k_}{j}', .035, (math.cos(j * 2.1) * .07, math.sin(j * 2.1) * .07, .27 + .03 * j), M(f'Flw{j}', ['#ff4f6d', '#ffe066', '#ff8fc0'][j], .7), seg=8, ring=6), 'parent', e) for j in range(3)]; P[f'plant{k_}'] = e
    # table: round, wood top, wheel legs ; chairs
    tb = B.empty('tbl', (0, -2.95, 0), kt); P['table'] = tb; q = [T.cyl('t', .66, .66, .06, (0, 0, .75), W.two('TopW', '#f0c48a', '#d99a5e', 3, .5), seg=40), T.cyl('t', .69, .69, .03, (0, 0, .735), M('CupT', '#19b0a8', .4), seg=40), T.cyl('l', .07, .05, .7, (0, 0, .36), Wt, seg=14), T.cyl('f', .34, .10, .10, (0, 0, .06), Wt, seg=24)] + [T.cyl('m', .20, .20, .008, (x, -.06, .785), M(f'Mat{x}', c, .8), seg=28) for x, c in ((-.40, '#ff8fc0'), (.40, '#8fdcf0'))]; W.put(W.join(q, 'TableM'), (0, 0, 0), parent=tb)
    def item(n, loc, objs): e = B.empty(n, loc, tb); W.put(W.join(objs, n + 'M'), (0, 0, 0), parent=e); P[n] = e; return e
    Mk = M('Milk', '#ffffff', .2)
    for n, x, c in (('bowlA', -.40, '#7a5cf0'), ('bowlB', .40, '#ff7f3f')): item(n, (x, -.06, .789), [lathe([(0, .012), (.06, .0), (.10, .035), (.135, .09), (.125, .09), (.09, .04), (0, .03)], M(f'Bwl{c}', c, .3)), T.cyl('m', .115, .115, .006, (0, 0, .072), Mk, seg=24)])
    Cr, Cy = M('Cer', '#ff3f5f', .5), M('CerY', '#ffe066', .5); q = [rb((.27, .11, .40), (0, 0, .20), Cr, .012), rb((.272, .112, .10), (0, 0, .06), M('CerB', '#3f8fe8', .5), .01)]
    rg = ring(.065, .026, Cy, 18, 8); rg.rotation_euler = (rad(90), 0, 0); rg.location = (0, -.062, .235); q.append(rg); q += [T.sphere('st', .018, (a, -.058, b), Mk, (1, .3, 1), seg=8, ring=6) for a, b in ((-.09, .34), (.09, .33), (-.095, .16), (.10, .19), (0, .355))]; item('box', (.04, .30, .78), q)
    item('milk', (-.20, .33, .78), [lathe([(0, 0), (.075, 0), (.08, .02), (.08, .17), (.05, .23), (.04, .29), (0, .29)], Mk), T.cyl('c', .046, .046, .035, (0, 0, .30), M('MilkC', '#3f8fe8', .3), seg=14), T.cyl('b', .0815, .0815, .06, (0, 0, .10), M('MilkC', '#3f8fe8', .3), seg=20)])
    item('juice', (.17, -.36, .78), [T.cyl('g', .042, .05, .14, (0, 0, .07), M('Juice', '#ffa21f', .15), seg=16)]); item('toast', (-.08, -.32, .78), [lathe([(0, .008), (.09, 0), (.14, .022), (.135, .028), (.08, .012), (0, .012)], Wt), rb((.15, .14, .035), (0, 0, .035), M('Toast', '#e0a050', .8), .012, (0, 0, .4)), rb((.05, .05, .025), (0, 0, .062), M('Butter', '#ffe98a', .4), .008)])
    P['loops'] = []; r = random.Random(5)
    for k in range(34):
        c = ['#ff4f6d', '#ffb02e', '#5fcf62', '#7a5cf0'][k % 4]
        if k < 24: bx = -.40 if k % 2 else .40; a, d = r.uniform(0, 6.28), .09 * math.sqrt(r.random()); p = (bx + math.cos(a) * d, -.06 + math.sin(a) * d, .869 + .008 * (k % 3))
        else: a, d = r.uniform(3.4, 6.0), r.uniform(.30, .56); p = (math.cos(a) * d, math.sin(a) * d, .797)
        P['loops'].append(W.put(loop_mesh(c), p, (r.uniform(-.3, .3), r.uniform(-.3, .3), 0), 1.0, tb, f'loop{k}'))
    for n, x, rz, c, sh in (('chairA', -.90, 60, '#ff8a3d', .40), ('chairB', .90, -60, '#7ccf4a', .56)):
        e = B.empty(n, (x, -3.02, 0), kt, (0, 0, rad(rz))); m = M(f'Chr{c}', c, .45); q = [rb((.46, .46, .06), (0, 0, sh - .03), m, .025), rb((.46, .06, .20), (0, .22, sh + .50), m, .03), rb((.46, .05, .10), (0, .22, sh + .24), m, .02)] + [T.cyl('l', .024, .028, sh, (a, b, sh / 2), Wt, seg=10) for a in (-.19, .19) for b in (-.19, .21)] + [T.cyl('u', .022, .022, .62, (a, .22, sh + .28), Wt, seg=10) for a in (-.19, .19)] + [rb((.40, .03, .03), (0, -.19, sh * .45), Wt, .01)]; W.put(W.join(q, n + 'M'), (0, 0, 0), parent=e); P[n] = e
    st = B.empty('stool', (.62, -.64, 0), kt); W.put(W.join([T.cyl('s', .235, .235, .05, (0, 0, .375), M('CupY', '#ffc93c', .4), seg=24)] + [T.cyl('l', .022, .026, .36, (math.cos(a) * .15, math.sin(a) * .15, .18), Wt, seg=8) for a in (.78, 2.36, 3.93, 5.5)], 'StoolM'), (0, 0, 0), parent=st)
    return kt, P

def clear_trees(x0, x1, y0, y1):
    """Take trees out of a view lane."""
    for o in [o for o in bpy.data.objects if o.data and o.name.startswith('P_tree') and x0 < o.location.x < x1 and y0 < o.location.y < y1]: bpy.data.objects.remove(o)

FAR = [(330, 1010, 235, 240, 0), (-300, 1080, 250, 255, 2), (560, 1350, 300, 320, 1), (-10, 1650, 300, 320, 0), (-560, 1750, 370, 380, 1), (520, 2000, 380, 390, 2), (170, 2500, 430, 420, 1), (-330, 2500, 450, 440, 2), (900, 2600, 500, 500, 0), (-1000, 2600, 520, 520, 0), (420, 3100, 540, 520, 2), (-110, 3500, 560, 560, 0), (-800, 3500, 640, 620, 1), (900, 3700, 680, 640, 1)]
def far_field(f0s, F):
    """Same 14 mountains as W.FIELD but pushed to the horizon, so a whole cone fits in the kitchen window."""
    out = {}
    for i, (x, y, h, R, lk) in enumerate(FAR):
        v = W.volcano(f'V{i}', (x, y, W.gz(x, y)), h, R, i, lk, ns=132 if i in (0, 1, 3) else 84, nr=44 if i in (0, 1, 3) else 30, ground=W.gz); W.erupt(v, f0s[i], F=F, n=30 if i in (0, 1, 3) else 18); out[i] = v
    return out

# ============================================================================================= LAVA STREET (shot 03) + LIFT-OFF (shot 04)
def calm_lava(name, scale, crust=.34, bright=1.0):
    """W.lava_mat without the big white-yellow lakes: smaller plates, deeper gold."""
    if name in B._M: return B._M[name]
    m = W.lava_mat(name, scale, crust, bright)
    for n in m.node_tree.nodes:
        if n.type == 'VALTORGB':
            for e, (p, c) in zip(n.color_ramp.elements, [(0.0, '#ffdf62'), (.05, '#ffb51c'), (.14, '#ff7410'), (.27, '#ea381b'), (.44, '#a41c34'), (.78, '#4a143e')]): e.position = p; e.color = (*B.lin(c), 1)
    return m

def lava_flood(F, xf, y=(-44, 6), L=230.0, top=1.25, scale=.46, name='Flood'):
    """A real moving lava front running toward +X. xf(f) = x of the front at frame f (linear). Lumpy glowing lip, dark crust plates ride on it. Returns the empty (keyed)."""
    m = calm_lava('LavaStreet', scale); v = (xf(F + 1) - xf(1)); W.flow(m, F, (v, 0)); root = B.empty(name); us = [0, .02, .10, .25, .5, .85, 1.3, 1.8, 2.5, 3.3, 4.2, 5.2, 6.4, 7.8, 9.4, 11.2, 13.2, 15.5, 18, 21, 24, 28, 33, 39, 46, 55, 66, 80, 98, 120, 145, 175, L]; ny = 150; vs = []
    e = lambda q: 2.6 * noise.noise(Vector((q / 6.5, 3.1, 0))) + 1.1 * noise.noise(Vector((q / 2.1, 7.7, 0))) + .35 * noise.noise(Vector((q / .8, 1.7, 0)))
    def z(u, q):
        t = min(1, u / 1.5); lump = .5 + .5 * noise.noise(Vector((u / 1.4, q / 1.3, 2.0))); far = W.sm(3, 14, u); return (top + .42 * (1 - far)) * math.sqrt(max(0, t * (2 - t))) + (.42 * lump - .16) * t * (1 - .55 * far) + .10 * noise.noise(Vector((u / 5.0, q / 4.0, 5.0))) * far
    for u in us:
        for j in range(ny + 1): q = y[0] + (y[1] - y[0]) * j / ny; vs.append((e(q) - u + (.35 * math.sin(min(1, u / .5) * math.pi) if u < .5 else 0), q, z(u, q) - .02))
    w = ny + 1; me = bpy.data.meshes.new(name); me.from_pydata(vs, [], [(i * w + j, (i + 1) * w + j, (i + 1) * w + j + 1, i * w + j + 1) for i in range(len(us) - 1) for j in range(ny)]); me.materials.append(m); me.shade_smooth(); o = bpy.data.objects.new(name + 'M', me); T.link(o); o.parent = root
    r = random.Random(8); cr = W.two('CrustP', '#5a2338', '#2f1428', 2.2, .9)
    for k in range(150):
        u = r.uniform(.5, 4) if k < 60 else 3 + 60 * r.random() ** 1.6; q = r.uniform(-24, 2); a = r.uniform(.22, .62) * (1 if k < 60 else 1.5); W.put(plate_mesh(k), (e(q) - u, q, z(u, q) - .02), (r.uniform(-.25, .25), r.uniform(-.25, .25), r.uniform(0, 6)), a, root, f'pl{k}')
    A.key_obj(root, 1, (xf(1), 0, 0)); A.key_obj(root, F + 1, (xf(F + 1), 0, 0)); A.linear([root]); root['z'] = top; H_ = dict(root=root, z=lambda f, x, y_: z(max(0, xf(f) + e(y_) - x), y_), front=lambda f, y_: xf(f) + e(y_)); return H_

def plate_mesh(k):
    key = f'P_plate{k % 5}'
    if key not in W._P:
        r = random.Random(k % 5); bm = bmesh.new(); n = 9; rr = [r.uniform(.7, 1.15) for _ in range(n)]; g = [[bm.verts.new((math.cos(a) * q * s, math.sin(a) * q * s * .8, z)) for a, q in zip([j * math.tau / n for j in range(n)], rr)] for s, z in ((.80, -.18), (1.0, .03), (.86, .15))]
        bm.faces.new(g[2]); bm.faces.new(g[0][::-1])
        for i in (0, 1): [bm.faces.new((g[i][j], g[i][(j + 1) % n], g[i + 1][(j + 1) % n], g[i + 1][j])) for j in range(n)]
        o = T.mesh_obj('p', bm, W.two('CrustP', '#5a2338', '#2f1428', 2.2, .9)); W._P[key] = W.join([o], key)
    return W._P[key]

def flame_mat():
    if 'FlameQ' in B._M: return B._M['FlameQ']
    g = W.mk('FlameQ'); z = g.xyz(g.tc.outputs['Generated'])['Z']; n = g.noise(g.tc.outputs['Object'], 3.0, 2); em = g.N.new('ShaderNodeEmission'); g.L.new(g.ramp(g.math('ADD', z, g.math('MULTIPLY', g.math('SUBTRACT', n, .5), .35)), [(.05, '#fff2a0'), (.30, '#ffc926'), (.55, '#ff8a16'), (.85, '#f0401c')]), em.inputs[0]); em.inputs[1].default_value = T.gain() * 1.25; g.L.new(em.outputs[0], g.N['Material Output'].inputs['Surface']); return g.m
def flame(loc, s, F, ph=0.0, parent=None, f0=None):
    """Three licking tongues, 1 m tall at s = 1. f0 = frame it catches fire."""
    if 'P_flame' not in W._P:
        o = [lathe([(0, 0), (.20, .03), (.27, .18), (.22, .42), (.12, .70), (.04, .92), (0, 1.0)], flame_mat(), 12)]
        for v in o[0].data.vertices: v.co.x += .10 * math.sin(v.co.z * 5); v.co.y += .06 * math.sin(v.co.z * 7 + 1)
        W._P['P_flame'] = W.join(o, 'P_flame')
    root = B.empty('flame', loc, parent)
    for k, (dx, dy, q) in enumerate(((0, 0, 1.0), (.22, .05, .62), (-.20, -.06, .72))):
        o = W.put(W._P['P_flame'], (dx * s, dy * s, 0), (0, 0, k * 2), .001, root)
        for f in range(1, F + 3, 2): g = 1 if f0 is None else max(.001, min(1, (f - f0) / 4)); A.key_obj(o, f, rot=(10 * math.sin(f * .9 + ph + k), 12 * math.sin(f * 1.1 + ph + k * 2), k * 115), scale=(s * q * g * (1 + .12 * math.sin(f * 1.7 + ph + k)), s * q * g, s * q * g * (1 + .28 * math.sin(f * 1.3 + ph * 2 + k * 1.7))))
    return root

def sparks(F, src, n=50, seed=2, up=(.10, .24), size=(.018, .05), drift=(.02, 0), life=(8, 16), f0=1):
    """Embers that jump out of the lava. src(f, r) -> start point. Loops through the shot."""
    r = random.Random(seed); GL = [B.glow(f'LvB{j}', c, s) for j, (c, s) in enumerate((('#fff0a0', 1.6), ('#ffc21f', 1.4), ('#ff7a12', 1.3), ('#ff3f1c', 1.2)))]
    if 'P_spk0' not in W._P:
        for j in range(4): W._P[f'P_spk{j}'] = W.join([T.sphere('s', 1, (0, 0, 0), GL[j], seg=8, ring=6)], f'P_spk{j}')
    for k in range(n):
        o = W.put(W._P[f'P_spk{k % 4}'], (0, 0, 0), (0, 0, 0), .001, None, f'spk{k}'); f = f0 + r.uniform(-12, 4); s = r.uniform(*size)
        while f < F + 2:
            li = r.uniform(*life); p = Vector(src(max(1, f), r)); vx, vy, vz = drift[0] + r.uniform(-.05, .05), drift[1] + r.uniform(-.05, .05), r.uniform(*up); A.key_obj(o, f - .05, p, scale=.001)
            for t in (0, .12, .3, .5, .7, .88, 1): u = t * li; A.key_obj(o, f + u, p + Vector((vx * u, vy * u, vz * u - .0075 * u * u)), scale=max(.001, s * (1 if .05 < t < .8 else .3 if t < 1 else .001)))
            f += li + r.uniform(.5, 5)

def gnome():
    """Garden gnome: red cone hat, white beard, blue coat. Origin at the feet, .62 m."""
    Sk = M('skin#f2c9a0', '#f2c9a0'); o = [lathe([(0, 0), (.15, 0), (.17, .10), (.13, .26), (.09, .30), (0, .30)], M('GnCoat', '#3f6fe8', .5)), T.sphere('h', .10, (0, 0, .36), Sk, seg=16, ring=10), lathe([(0, .40), (.125, .40), (.10, .47), (.04, .62), (0, .68)], M('GnHat', '#ff3f3f', .5)), T.sphere('b', .085, (0, -.055, .30), M('TrimW', '#fffdf6', .5), (1, .7, 1.35), seg=14, ring=10), T.sphere('n', .028, (0, -.105, .37), M('GnNose', '#ff9a8a', .5), seg=8, ring=6), T.cyl('bl', .165, .165, .035, (0, 0, .13), M('OvenG', '#3a2a40', .15), seg=20)] + [T.sphere('e', .014, (s * .04, -.09, .405), M('Ink2', '#2b2233', .5), seg=8, ring=6) for s in (-1, 1)] + [T.sphere('s', .06, (s * .07, -.05, .03), M('OvenG', '#3a2a40', .15), (1, 1.4, .7), seg=10, ring=6) for s in (-1, 1)] + [T.sphere('a', .05, (s * .15, -.02, .22), M('GnCoat', '#3f6fe8', .5), (.8, 1, 1.6), seg=10, ring=6) for s in (-1, 1)]; return W.join(o, 'GnomeM')

def bench():
    Wd = W.two('Deck2', '#d99a5e', '#b97a45', 1.6, .75); Ir = M('LampP2', '#33415e', .4); o = [rb((1.6, .12, .05), (0, y, .44), Wd, .012) for y in (-.18, -.03, .12)] + [rb((1.6, .05, .12), (0, .22, z), Wd, .012) for z in (.62, .80)]
    for x in (-.65, .65): o += [rb((.06, .42, .05), (x, -.02, .40), Ir, .01), rb((.06, .05, .42), (x, -.18, .21), Ir, .01), rb((.06, .05, .90), (x, .20, .45), Ir, .01)]
    return W.join(o, 'BenchM')

def ladder(L=4.4, w=.46):
    Wd = W.two('LadW', '#ffc93c', '#e8a52e', 2, .6); return W.join([rb((.06, .05, L), (s * w / 2, 0, L / 2), Wd, .012) for s in (-1, 1)] + [T.cyl('r', .022, .022, w, (0, 0, .25 + .32 * k), Wd, seg=8, rot=(0, rad(90), 0)) for k in range(int((L - .2) / .32))], 'LadderM')

def porch_z(y): return 3.60 + .1584 * (y + 1.5)          # top of my porch roof

class Rope:
    """Rope as a chain of round segments; pts(f, points) keys it through a smooth curve, so it can sag, follow hands and go tight."""
    def __init__(s, name, r=.055, n=9, parent=None, m=None):
        m = m or M('Rope', '#e8c890', .9); k = f'P_seg{r}{m.name}'
        if k not in W._P: W._P[k] = W.join([T.cyl('s', r, r, 1.0, (0, 0, 0), m, seg=8), T.sphere('b', r, (0, 0, .5), m, seg=8, ring=6)], k)
        s.n = n; s.o = [W.put(W._P[k], (0, 0, 0), parent=parent, name=f'{name}{j}') for j in range(n)]
    def pts(s, f, P, fix=None):
        P = [Vector(p) for p in P]; L = [0]
        for a, b in zip(P, P[1:]): L.append(L[-1] + (b - a).length)
        def at(d):
            for i in range(len(P) - 1):
                if d <= L[i + 1] or i == len(P) - 2: return P[i].lerp(P[i + 1], (d - L[i]) / max(1e-6, L[i + 1] - L[i]))
        q = [at(L[-1] * j / s.n) for j in range(s.n + 1)]; q = [fix(v) for v in q] if fix else q
        for j, o in enumerate(s.o):
            d = q[j + 1] - q[j]; o.location = (q[j] + q[j + 1]) / 2; u = d.normalized(); b = math.atan2(u.x, u.z); b += math.tau * round((o.rotation_euler.y - b) / math.tau); o.rotation_euler = (math.asin(max(-1, min(1, -u.y))), b, 0); o.scale = (1, 1, max(.001, d.length))
            for c in ('location', 'rotation_euler', 'scale'): o.keyframe_insert(c, frame=f)
def sag(a, b, s, n=8):
    a, b = Vector(a), Vector(b); return [a.lerp(b, k / n) - Vector((0, 0, s * 4 * (k / n) * (1 - k / n))) for k in range(n + 1)]

def fall(o, f0, p, v, F, spin=(20, 14, 0), size=1.0, floor=0.0, g=.034, step=1.5):
    """Throw o from p at f0 (world), gravity g, hidden before f0 and once it is under the floor."""
    p, v = Vector(p), Vector(v); A.key_obj(o, 1, p, (0, 0, 0), .001); A.key_obj(o, f0 - .3, p, (0, 0, 0), .001); t = 0
    while f0 + t < F + 3:
        q = p + v * t - Vector((0, 0, g * t * t)); A.key_obj(o, f0 + t, q, tuple(s * t for s in spin), size)
        if q.z < floor - .6: A.key_obj(o, f0 + t + .5, q, None, .001); break
        t += step

def lava_plane(F, z=.45, x=(-260, 260), y=(-60, 90), scale=.36, move=(3.0, -1.2)):
    m = calm_lava('LavaLake', scale, .34, 1.0); W.flow(m, F, move); xs = K._lines(x[0], x[1], -26, 30, 1.0, 1.14, 14); ys = K._lines(y[0], y[1], -22, 26, 1.0, 1.14, 14); w = len(xs)
    me = bpy.data.meshes.new('Lake'); me.from_pydata([(a, b, z + .16 * noise.noise(Vector((a / 2.6, b / 2.6, 1))) + .10 * noise.noise(Vector((a / 1.1, b / 1.1, 4)))) for b in ys for a in xs], [], [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(len(ys) - 1) for i in range(w - 1)]); me.materials.append(m); me.shade_smooth(); o = bpy.data.objects.new('Lake', me); T.link(o)
    r = random.Random(4)
    for k in range(90): W.put(plate_mesh(k), (r.uniform(-24, 28), r.uniform(-15, 26), z + .02), (r.uniform(-.1, .1), r.uniform(-.1, .1), r.uniform(0, 6)), r.uniform(.25, .8), None, f'lp{k}')
    return o

def islet(name, loc, w=4.0, d=3.0, seed=0, z=.55):
    """Small grass island left in the lava: turf top, charred dirt rim, tufts and flowers."""
    root = B.empty(name, (loc[0], loc[1], 0)); bm = bmesh.new(); n = 30; g = []; r = random.Random(seed)
    for s, zz in ((.0, .10), (.80, .08), (.95, 0), (1.05, -.16), (1.12, -.6)): g.append([bm.verts.new((math.cos(a) * w / 2 * s * (1 + .22 * noise.noise(Vector((math.cos(a) * 1.6 + seed * 3, math.sin(a) * 1.6, 0)))), math.sin(a) * d / 2 * s * (1 + .22 * noise.noise(Vector((math.cos(a) * 1.6 + seed * 3, math.sin(a) * 1.6, 0)))), z + zz)) for a in [j * math.tau / n for j in range(n)]])
    for i in range(4):
        for j in range(n): bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][(j + 1) % n], g[i][(j + 1) % n])).material_index = 0 if i < 2 else 1
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.001); o = T.mesh_obj(name + 'M', bm, W.two('TurfTop', '#5fb84c', '#93d455', .9, .9), smooth=True); o.data.materials.append(W.two('Char', '#7a4634', '#3a1c26', 1.4, .95)); o.parent = root
    W.tufts(int(14 * w * d), (-w * .36, w * .36), (-d * .34, d * .34), seed, z + .08, root, 0); return root
