"""dave-xbox kit q4 (shots 10, 11): vein, steam puffs, Mom's curl, empty clock hook, dead fish, extra mouths, dough cat, bendy antennas."""
from world import *
import world as W

def tube(name, pts, rs, m, parent=None, seg=6):
    """Low-poly tube along points with a radius per point."""
    P = [V(p) for p in pts]; bm = bmesh.new(); loops = []; n = len(P); up = V((.13, .31, .94)).normalized()
    for i, p in enumerate(P):
        d = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); a = d.cross(up).normalized(); b = d.cross(a)
        loops.append([bm.verts.new(p + rs[i] * (a * math.cos(2 * math.pi * k / seg) + b * math.sin(2 * math.pi * k / seg))) for k in range(seg)])
    for A, B in zip(loops, loops[1:]):
        for k in range(seg): bm.faces.new([A[k], A[(k + 1) % seg], B[(k + 1) % seg], B[k]])
    bm.faces.new(loops[0]); bm.faces.new(loops[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return LP._obj(name, bm, m, parent)

def key(o, f, *paths):
    for p in paths or ('location', 'rotation_euler'): o.keyframe_insert(p, frame=f)

def mom_hair(): return mat('MomHair', '#8c3a22', LP.pix_noise('mh', 8, .72, 1), 7.0)

def curl(name, turns=5, r=.034, thick=.016, parent=None, taper=False):
    """Mom's curl: a coil along +Z, length 1 (scale z = the length)."""
    n = turns * 9; pts = [(r * math.cos(2 * math.pi * turns * i / n), r * math.sin(2 * math.pi * turns * i / n), i / n) for i in range(n + 1)]
    return tube(name, pts, [thick * (1 - .85 * (i / n) ** 2 if taper else 1) for i in range(n + 1)], mom_hair(), parent, 5)

def spring_to(o, a, b, f, roll=0.0):
    """Put a unit-length object (along +Z) from world point a to b and key it."""
    d = V(b) - V(a); q = d.to_track_quat('Z', 'Y').to_matrix() @ Matrix.Rotation(roll, 3, 'Z')
    o.location = a; o.rotation_euler = q.to_euler('XYZ', o.rotation_euler); o.scale = (1, 1, max(.02, d.length)); key(o, f, 'location', 'rotation_euler', 'scale')

def clock_patch():
    """Where the clock was: paler round patch and an empty bent hook."""
    cyl('ClkPatch', .235, .235, .012, (CLOCK.x, 1.945, CLOCK.z), mat('PatchM', '#8fc07c', LP.pix_noise('pt', 8, .9, 1), 4), 14, rot=(rad(90), 0, 0))
    cyl('ClkNail', .012, .012, .07, (CLOCK.x, 1.92, CLOCK.z + .1), mat('Brass', '#ffcf4a', rough=.3, metal=.4), 6, rot=(rad(75), 0, 0))

def dead_fish(fi):
    """Batteries out: jaw open, head and tail hang."""
    fi['jaw'].rotation_euler = (0, rad(-38), 0); fi['head'].rotation_euler = (0, rad(-16), rad(-10)); fi['tail'].rotation_euler = (0, rad(34), rad(8)); fi['root'].rotation_euler = (0, rad(7), 0)

class Steam:
    """Pool of steam puffs. emit(f, pos, vel, size, life) keys one puff: grows, drifts, rises, shrinks to nothing."""
    def __init__(self, faces=3):
        self.i = 0; self.faces = faces; self.m = mat('SteamM', '#f4f1ff', floor=.22, rough=1); self.k = mat('SteamK', '#5a2a3a'); self.rn = random.Random(4)
    def emit(self, f, pos, vel, size=.09, life=9, F=60):
        i = self.i; self.i += 1; e = empty(f'Puff{i}', pos); R = self.rn
        ball(f'PuffA{i}', 1, (0, 0, 0), self.m, e, ico=True); ball(f'PuffB{i}', .72, (.75, .1, .28), self.m, e, ico=True); ball(f'PuffC{i}', .62, (-.7, .05, .2), self.m, e, ico=True)
        if i % self.faces == 0:                                   # some puffs scream
            for s in (1, -1): ball(f'PuffE{i}{s}', .17, (.34 * s, -.86, .22), self.k, e, (1, .4, 1.4), 6, 4)
            ball(f'PuffM{i}', .26, (0, -.86, -.28), self.k, e, (1, .4, 1.3), 6, 4)
        e.scale = (0, 0, 0); key(e, 1, 'scale'); a = R.uniform(-.5, .5)
        for k in range(life + 1):
            u = k / life; g = max(.001, size * (min(1, .3 + 2.2 * u) if u < .55 else 1.0 * (1 - (u - .55) / .45) ** .7)); drag = (1 - math.exp(-3 * u)) / 3 * 3
            if f + k > F + 3: break
            e.location = V(pos) + V(vel) * drag + V((.02 * math.sin(k + i), 0, .30 * u * u)); e.rotation_euler = (0, a * u * 2, a * .4); e.scale = (g, g, g); key(e, f + k, 'location', 'rotation_euler', 'scale')
        e.scale = (0, 0, 0); key(e, min(f + life + 1, F + 4), 'scale'); e.scale = (.001,) * 3; key(e, f - 1, 'scale')

def vein(g, name, uv, r=.011):
    """Fat vein on the head surface through (u, v) points."""
    pts = [g.surf(u, v, .001)[0] for u, v in uv]; n = len(pts)
    return tube(name, pts, [r * (.45 if i in (0, n - 1) else 1) for i in range(n)], mat('VeinM', '#7a2550', floor=.12), g.head, 5)

def wide_grits(g):
    """Two bigger clenched mouths: 'gritA' (wide, crooked), 'gritB' (tall, lips pulled back)."""
    mv = g.mouth_v; S = g._strip; ink = mat('Ink', '#2a1210', floor=.05); tooth = mat('Tooth', '#f7f2df', floor=.3); gum = mat('Gum', '#a83246', floor=.12)
    for nm, w, h, sk in (('gritA', 34, 7.5, 3), ('gritB', 30, 12, -2)):
        up = lambda u: h * (1 - .30 * (u / w) ** 2) + sk * u / w; dn = lambda u: -h * (1 - .30 * (u / w) ** 2) + sk * u / w; mid = lambda u: sk * u / w
        N = 9; us = [-w + 2 * w * i / N for i in range(N + 1)]; L = []
        L.append(S('m' + nm, [(u * 1.07, mv + up(u) + 2) for u in us] + [(u * 1.07, mv + dn(u) - 2) for u in us[::-1]], ink))
        if nm == 'gritB': L.append(S('mg' + nm, [(u, mv + up(u) + .4) for u in us] + [(u, mv + dn(u) - .4) for u in us[::-1]], gum, .011))
        q = 1.0 if nm == 'gritA' else .74
        for i, (a, b) in enumerate(zip(us, us[1:])):
            a += .6; b -= .6
            for k, e in enumerate((up, dn)): L.append(S(f'm{nm}{i}{k}', [(a, mv + mid(a) + (.6 if k == 0 else -.6)), (b, mv + mid(b) + (.6 if k == 0 else -.6)), (b, mv + mid(b) + (e(b) - mid(b)) * q), (a, mv + mid(a) + (e(a) - mid(a)) * q)], tooth, .015))
        g.mouths[nm] = L

def flush(names, f, amt, rgb=(.62, .03, .02)):
    """Blend plain materials towards furious red: amt 0..1 keyed at f."""
    for nm in names:
        m = LP._M[('m', nm)]; p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        if 'q4b' not in m: m['q4b'] = list(p.inputs['Base Color'].default_value)[:3]
        c = (*[a + (b - a) * amt for a, b in zip(m['q4b'], rgb)], 1)
        for i in ('Base Color', 'Emission Color'): p.inputs[i].default_value = c; p.inputs[i].keyframe_insert('default_value', frame=f)

def glints(g, f, lim=-6):
    """Hide the eye glint while the upper lid covers it (it pokes through a shut lid). Call after the lids are set."""
    for s in 'LR':
        o = bpy.data.objects[f'{g.name}_gl{s}']; o.hide_render = math.degrees(g.lid['lu' + s].rotation_euler.x) > lim; o.keyframe_insert('hide_render', frame=f)

class DoughCat(Cat):
    """The cat with a body that melts: dough(air, spread, f) blends sitting -> parachute -> draped over the router (router top = root z)."""
    N = 28
    def __init__(self, name='Cat', s=1.05):
        super().__init__(name, s); bpy.data.objects.remove(bpy.data.objects[name + '_b']); self.s = s; N = self.N
        self.nk2 = loft(name + '_nk2', [(-.42, .135, .135), (-.27, .122, .122), (-.2, .094, .094), (-.12, .064, .064)], mat('CatFur', '#8b8fa3'), self.head, seg=8)
        prof = [(.34, .09, -.03), (.31, .115, -.025), (.28, .14, -.02), (.22, .18, 0), (.16, .212, .015), (.11, .226, .018), (.06, .233, .02), (.025, .222, .02), (0, .2, .02), (0, .10, .02)]; nr = len(prof)
        ang = [2 * math.pi * k / N for k in range(N)]; self.sit_v = [(r * math.cos(a), cy + r * .97 * math.sin(a), z) for z, r, cy in prof for a in ang]
        air = []; spr = []; hx, hy = .18 / s, .12 / s
        for i, (z, r, cy) in enumerate(prof):
            v = min(1, i / (nr - 2)); last = i == nr - 1
            for a in ang:
                c, q = math.cos(a), math.sin(a); lobe = 1 + .13 * math.sin(3 * a + .6) + .09 * math.sin(5 * a + 2)
                ra = (.09 + (.33 * lobe - .09) * v ** .8) if not last else .12; za = .34 - .24 * v ** 1.5 - .05 * v * math.sin(4 * a + 1) if not last else .16
                air.append((ra * c, ra * q * .85, za))
                B = min(hx / max(1e-4, abs(c)), hy / max(1e-4, abs(q))) + .012; rho = .09 + .42 * lobe * v
                if last: spr.append((.08 * c, .08 * q, .0)); continue
                if rho <= B: x, y, zz = rho * c, rho * q, .035 + .105 * (1 - (rho / max(B, .2)) ** 2)
                else:
                    e = rho - B; front = q < 0 and abs(B * c) < .145 / s
                    if front: e = min(e, .024 + .014 * abs(math.sin(math.pi * B * c * s / .05)))     # leave the lights visible under the hem
                    out = B + .028 * min(1, e / .03); fall = max(0, e - .012); zz = max(.028 - fall * 1.0, -.052 if not front else -1); rest = max(0, fall - .08); out += rest * .9
                    if q > .35: out = min(out, .30 / max(.35, abs(q)))                                    # wall side
                    x, y = out * c, out * q; lim = -.235                                                    # past the end of the stand it drips down
                    if x < lim: zz -= (lim - x) * 1.6 + .02; x = lim - .012
                    if not front and y < -.23: zz -= (-.23 - y) * 1.3 + .02; y = -.242
                spr.append((x, y, zz if v < 1 else zz - .008))
        faces = [(i * N + k, i * N + (k + 1) % N, (i + 1) * N + (k + 1) % N, (i + 1) * N + k) for i in range(nr - 1) for k in range(N)] + [tuple((nr - 1) * N + k for k in range(N))]
        self.d = poly(name + '_dough', self.sit_v, faces, mat('CatFur', '#8b8fa3'), self.body); self.d.shape_key_add(name='Basis')
        self.sk = {}
        for nm, pts in (('air', air), ('spread', spr), ('wob', [(x * (1 + .10 * math.sin(4 * ang[j % N])), y * (1 + .10 * math.sin(4 * ang[j % N])), z + .03 * (j // N) / nr * math.sin(3 * ang[j % N])) for j, (x, y, z) in enumerate(self.sit_v)])):
            k = self.d.shape_key_add(name=nm); self.sk[nm] = k; k.slider_min = -1; k.slider_max = 1.5
            for v, p in zip(k.data, pts): v.co = p
        self.paw = {sx: bpy.data.objects[f'{name}_paw{sx}'] for sx in (1, -1)}; self.bib = bpy.data.objects[name + '_bib']
    def dough(self, f, air=0.0, spread=0.0, wob=0.0, lift=0.0):
        a = air * (1 - spread); self.sk['air'].value = a; self.sk['spread'].value = spread; self.sk['wob'].value = wob
        for k in self.sk.values(): k.keyframe_insert('value', frame=f)
        w = (max(0, 1 - a - spread), a, spread); mix = lambda *p: tuple(sum(q[i] * u for q, u in zip(p, w)) for i in range(3))
        self.head.location = V(mix((0, -.05, .50), (0, -.05, .52), (0, -.04, .305))) + V((0, 0, lift)); self.head.keyframe_insert('location', frame=f)
        for sx, o in self.paw.items():
            o.location = mix((sx * .075, -.185, .035), (sx * .20, -.24, .07 + .02 * math.sin(f * .7 + sx)), (sx * .205, -.125, -.0)); o.rotation_euler = (0, 0, sx * .5 * (a + spread)); key(o, f)
        self.bib.location = mix((0, -.108, .17), (0, -.13, .215), (0, -.092, .108)); self.bib.scale = mix((1, 1, 1), (1.15, .9, .75), (1.0, .62, .36)); key(self.bib, f, 'location', 'scale')
        n2 = 1 - .5 * spread; self.nk2.scale = (n2, n2, 1 - .35 * spread); key(self.nk2, f, 'scale')
        self.tail[0].location.z = mix((0, 0, .06), (0, 0, .2), (0, 0, .07))[2]; self.tail[0].keyframe_insert('location', frame=f)

class Bendy:
    """Replaces the router's 4 stiff antennas by 5-joint ones; bend(f, u) folds them outwards."""
    def __init__(self, router):
        self.A = []; k = mat('RouterK', '#23242b')
        for i, (x, a) in enumerate(((-.16, -16), (-.06, -5), (.06, 5), (.16, 16))):
            bpy.data.objects[f'Router_a{i}'].hide_render = True; p = empty(f'Ant{i}', (x, .112, .05), router); js = [p]
            for j in range(5):
                box(f'AntM{i}{j}', (.024 - .001 * j, .016, .06), (0, 0, 0), k, p, origin=(0, 0, -1))
                if j < 4: p = empty(f'Ant{i}_{j}', (0, 0, .054), p); js.append(p)
            ball(f'AntT{i}', .017, (0, 0, .062), k, p, seg=6, ring=4); self.A.append((js, a))
    def bend(self, f, u, wob=0.0):
        for i, (js, a) in enumerate(self.A):
            s = -1 if a < 0 else 1; full = 34 if i in (0, 3) else 20
            for j, p in enumerate(js):
                p.rotation_euler = (rad(-6 if j == 0 else -2 * u), rad((a + s * full * u) if j == 0 else s * u * (12 if i in (0, 3) else 15) * (-2.2 if j > 2 else 1) + wob * math.sin(f * 1.9 + i + j)), 0); p.keyframe_insert('rotation_euler', frame=f)

def split_lights(green='#38ff7a'):
    """Own material per router light; light_col(i, f, red) keys it. Light 0 = the +X end (left in the picture)."""
    out = []
    for i in range(5):
        m = glow(f'RouterL{i}', green, 4.5); o = bpy.data.objects[f'Router_l{i}']; o.data.materials.clear(); o.data.materials.append(m); o.scale = (1.35, 1, 1.35); out.append(m)
    return out
def light_col(m, f, rgb, e):
    n = next(n for n in m.node_tree.nodes if n.type == 'EMISSION'); n.inputs['Color'].default_value = (*LP.lin(rgb), 1); n.inputs['Strength'].default_value = e
    for k in ('Color', 'Strength'): n.inputs[k].keyframe_insert('default_value', frame=f)
