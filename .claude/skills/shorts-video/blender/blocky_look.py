"""Look 2 for blocky.py (2026-12-23): softer, more human faces, stitched outfits, real walk/run cycles, blinking + breathing.
blocky.py calls this by itself. Old look for an old video: B.LOOK = 1 right after `import blocky as B`, or env BLOCKY_LOOK=1.

FACE     white eye + coloured iris + pupil + glint, skin lids with a lash line, brows in the hair colour that are always there, nose, ears, lips, teeth, tongue.
         Same group names as before (c.faces[...]) plus eyes_happy, brow_neutral, brow_high, brow_smirk. c.gaze(f, x, z) moves the pupils (-1..1; +x = its own left).
OUTFITS  B.Blocky(..., outfit=) tee (default) | pocket | stripe | polo | shirt | jacket | hoodie | vest;  accent= second colour, eyes= iris colour.
         B.person(i) = a ready, varied townsperson.
MOTION   gait(): feet are planted by leg IK (no sliding); the stride follows the real speed. alive(): blinks, breathing, tiny head drift (added by B.finish()).
         c.act(f, 'point', ...) = pose with a small wind-up before f and a soft overshoot after it.
All sizes in U (= height / 5.15)."""
import bpy, bmesh, math, random, zlib
from mathutils import Vector, Matrix

rad, deg = math.radians, math.degrees
def seed_of(s): return zlib.crc32(s.encode())
def rgb(c): return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(c, str) else tuple(int(x * 255) for x in c[:3])
def mixc(a, b, t): return '#%02x%02x%02x' % tuple(max(0, min(255, round(p * (1 - t) + q * t))) for p, q in zip(rgb(a), rgb(b)))
def lum(c): r, g, b = rgb(c); return (.3 * r + .59 * g + .11 * b) / 255
def shade(c, k=.22): return mixc(c, '#000018', k) if lum(c) > .16 else mixc(c, '#ffffff', k * .7)

# ==================================================================================== MATERIALS
def cloth(B, name, c, U, rough=.86, fold=1.0):
    """Fabric: matt, soft folds + fine weave as bump. Cached under the same names the plain materials had."""
    if name in B._M: return B._M[name]
    m = B.mat(name, c, rough); N, L = m.node_tree.nodes, m.node_tree.links; p = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); prev = None
    for scale, dist, stretch in ((1.5 / U, .040 * U * fold, (1, 1, .55)), (26 / U, .0035 * U, (1, 1, 1))):
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; L.new(tc.outputs['Object'], mp.inputs['Vector'])
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 1.5; L.new(mp.outputs[0], n.inputs['Vector'])
        b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .55; b.inputs['Distance'].default_value = dist; L.new(n.outputs[0], b.inputs['Height'])
        if prev: L.new(prev.outputs[0], b.inputs['Normal'])
        prev = b
    L.new(prev.outputs[0], p.inputs['Normal']); return m

def hair_mat(B, c, U):
    """Hair: fine strands as bump."""
    name = f'hair{c}'
    if name in B._M: return B._M[name]
    m = B.mat(name, c, .55); N, L = m.node_tree.nodes, m.node_tree.links; tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, .12); L.new(tc.outputs['Object'], mp.inputs['Vector'])
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 11 / U; n.inputs['Detail'].default_value = 2; L.new(mp.outputs[0], n.inputs['Vector'])
    b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .7; b.inputs['Distance'].default_value = .03 * U; L.new(n.outputs[0], b.inputs['Height']); L.new(b.outputs[0], N['Principled BSDF'].inputs['Normal']); return m

# ==================================================================================== MESH HELPERS (many small parts in ONE mesh)
class Part:
    """Collects blocks, pads and cords into one mesh object with several materials."""
    def __init__(s, B, name, parent, U): s.B, s.name, s.parent, s.U, s.bm, s.mats = B, name, parent, U, bmesh.new(), []
    def mi(s, m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def _paint(s, faces, m):
        i = s.mi(m)
        for f in faces: f.material_index = i; f.smooth = True
    def block(s, size, loc, m, bevel=.04, rot=(0, 0, 0), seg=2):
        t = bmesh.new(); bmesh.ops.create_cube(t, size=1); bmesh.ops.scale(t, vec=Vector(size), verts=t.verts)
        bmesh.ops.bevel(t, geom=list(t.edges) + list(t.verts), offset=min(bevel, min(size) * .45), segments=seg, affect='EDGES', profile=.5); s._add(t, loc, rot, m)
    def ball(s, r, loc, m, seg=14):
        t = bmesh.new(); bmesh.ops.create_uvsphere(t, u_segments=seg, v_segments=max(6, seg * 2 // 3), radius=1); bmesh.ops.scale(t, vec=Vector(r if isinstance(r, tuple) else (r,) * 3), verts=t.verts); s._add(t, loc, (0, 0, 0), m)
    def ring(s, r1, r2, h, loc, m, seg=32):
        t = bmesh.new(); bmesh.ops.create_cone(t, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=h)
        bmesh.ops.bevel(t, geom=[e for e in t.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-6], offset=h * .3, segments=2, affect='EDGES', profile=.5); s._add(t, loc, (0, 0, 0), m)
    def _add(s, t, loc, rot, m):
        M = Matrix.Translation(Vector(loc)) @ Matrix.Rotation(rad(rot[2]), 4, 'Z') @ Matrix.Rotation(rad(rot[1]), 4, 'Y') @ Matrix.Rotation(rad(rot[0]), 4, 'X'); mp = {v: s.bm.verts.new(M @ v.co) for v in t.verts}
        s._paint([s.bm.faces.new([mp[v] for v in f.verts]) for f in t.faces], m); t.free()
    def cord(s, pts, r, m, flat=1.0, seg=8):
        """Round (or flat) string through points; r = number or function of 0..1."""
        rows = []; P = [Vector(p) for p in pts]; n = len(P); rf = r if callable(r) else (lambda t: r)
        for i, p in enumerate(P):
            d = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); out = Vector((p.x, p.y, 0)); out = (out - d * out.dot(d)).normalized() if out.length > 1e-6 else Vector((0, -1, 0)); up = d.cross(out); q = rf(i / (n - 1))
            rows.append([s.bm.verts.new(p + up * math.cos(k * math.tau / seg) * q + out * math.sin(k * math.tau / seg) * q * flat) for k in range(seg)])
        fs = [s.bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k])) for a, b in zip(rows, rows[1:]) for k in range(seg)] + [s.bm.faces.new(rows[0][::-1]), s.bm.faces.new(rows[-1])]; s._paint(fs, m)
    def pad(s, outline, m, y, rings=5):
        """Filled shape (points x, z round a middle) laid on the surface y(x, z)."""
        cx = sum(p[0] for p in outline) / len(outline); cz = sum(p[1] for p in outline) / len(outline); n = len(outline); mid = s.bm.verts.new((cx, y(cx, cz), cz)); prev = None; fs = []
        for k in range(1, rings + 1):
            t = math.sin(k / rings * math.pi / 2); row = [s.bm.verts.new((x, y(x, z), z)) for x, z in ((cx + (px - cx) * t, cz + (pz - cz) * t) for px, pz in outline)]
            for i in range(n):
                j = (i + 1) % n; fs.append(s.bm.faces.new((mid, row[i], row[j]) if prev is None else (prev[i], row[i], row[j], prev[j])))
            prev = row
        s._paint(fs, m)
    def done(s, scale=True):
        if not s.bm.verts: s.bm.free(); return None
        bmesh.ops.remove_doubles(s.bm, verts=s.bm.verts, dist=1e-6)
        if scale: bmesh.ops.scale(s.bm, vec=(s.U,) * 3, verts=s.bm.verts)
        me = bpy.data.meshes.new(s.name); s.bm.to_mesh(me); s.bm.free(); [me.materials.append(m) for m in s.mats]
        o = bpy.data.objects.new(s.name, me); s.B.T.link(o); o.parent = s.parent; return o

def oval(cx, cz, a, b, n=28): return [(cx + a * math.cos(k * math.tau / n), cz + b * math.sin(k * math.tau / n)) for k in range(n)]
def clip(pts, f, up):
    """Part of a closed shape over (up) or under the curve z = f(x); the cut follows the curve."""
    sg = 1 if up else -1; out = []; n = len(pts); d = [sg * (z - f(x)) for x, z in pts]; cuts = []
    for i in range(n):
        j = (i + 1) % n
        if d[i] >= 0: out.append(pts[i])
        if (d[i] >= 0) != (d[j] >= 0): t = d[i] / (d[i] - d[j]); p = tuple(a + (b - a) * t for a, b in zip(pts[i], pts[j])); out.append(p); cuts.append((len(out) - 1, d[i] >= 0, p))
    if len(cuts) != 2: return out
    i, a, b = next((i, p, cuts[1 - k][2]) for k, (i, leaving, p) in enumerate(cuts) if leaving); m = [(x, f(x)) for x in (a[0] + (b[0] - a[0]) * k / 10 for k in range(1, 10))]
    return out[:i + 1] + m + out[i + 1:]
def above(pts, f): return clip(pts, f, True)
def below(pts, f): return clip(pts, f, False)

# ==================================================================================== FACE
IRIS = dict(brown='#7a4522', dark='#4a2a18', blue='#3f8fd8', green='#4f9a52', hazel='#9a7a34', grey='#6f8fa8')
EZ, EX, MZ = .74, .27, .375            # eye height, eye distance from the middle, mouth height (neck space)

def face(c, B, skin, hair, eyes=None):
    U = c.U; n = c.name; R = .66; h = seed_of(n); dark = lum(skin) < .45; soft = 1.0 if c.long_lash else .62
    col = IRIS.get(eyes, eyes) if eyes else IRIS['dark' if dark else ('brown', 'blue', 'green', 'hazel', 'brown', 'grey')[h % 6]]
    F = lambda name, cc, r=.5, e=0.0: B.mat(name, cc, rough=r, haze=False, emit=e)
    W = F('FaceEyeWhite', '#fdfdfa', .25); I1 = F(f'FaceIris{col}', col, .2); I0 = F(f'FaceIrisRim{col}', mixc(col, '#0c0806', .62), .3); P = F('FacePupil', '#0d0a0a', .12); G = F('FaceGlint', '#ffffff', .2, .8)
    Sk = B.mat(f'skin{skin}', skin); Lid = F(f'FaceLid{skin}', mixc(skin, '#8a4030', .13), .55); Lash = F('FaceLash', '#2a1712', .6)
    hc = hair or '#4a3222'; Br = F(f'FaceBrow{hc}', mixc(hc, '#1a0d08', .42 if lum(hc) > .2 else .1), .8)
    Lip = F(f'FaceLip{skin}', mixc(skin, '#b0403c', .42), .45); Line = F(f'FaceLine{skin}', mixc(skin, '#45120f', .78), .5); In = F('MouthIn', '#4a1216', .6); Te = F('MouthTeeth', '#fffdf6', .3); To = F('MouthTongue', '#e0626a', .45)
    def surf(x, z):                                                      # the head's front, with its rounded chin and crown
        r = R; e = .26 - z if z < .26 else z - 1.02 if z > 1.02 else 0; r -= .22 - math.sqrt(max(.22 ** 2 - min(e, .2) ** 2, 0)); return -math.sqrt(max(r * r - x * x, 0.0))
    at = lambda l: (lambda x, z: surf(x, z) - l)
    c.faces = {}; c.irises = []
    def grp(key): g = B.empty(f'{n}.f_{key}', (0, 0, 0), c.head); B.FACE.add(g.name); c.faces[key] = g; return g
    def eye(g, a, b, dz=0.0, lid=None, low=None, ir=1.0):
        """Both eyes. lid = how far down the upper lid sits (1 = open to the rim, 0 = half shut), in half eye heights."""
        q = Part(B, f'{g.name}_e', g, U); p = Part(B, f'{g.name}.iris', g, U)
        for s in (1, -1):
            ex, ez = s * EX, EZ + dz; dome = lambda x, z, ex=ex, ez=ez: .05 * math.sqrt(max(0.0, 1 - ((x - ex) / a) ** 2 - ((z - ez) / b) ** 2)); yy = lambda l: (lambda x, z: surf(x, z) - dome(x, z) - l)
            q.pad(oval(ex, ez, a, b), W, yy(.006)); ix, iz = ex - s * .012, ez - .008
            p.pad(oval(ix, iz, .100 * ir, .122 * ir), I0, yy(.013), 4); p.pad(oval(ix, iz, .083 * ir, .104 * ir), I1, yy(.017), 4); p.pad(oval(ix, iz, .050 * ir, .066 * ir), P, yy(.021), 3); p.pad(oval(ix + .034, iz + .044, .024, .030, 14), G, yy(.026), 3); p.pad(oval(ix - .030, iz - .048, .011, .014, 10), G, yy(.026), 2)
            A_, B_ = a * 1.10, b * 1.10
            cut = lambda x, ex=ex, ez=ez, k=(1.0 if lid is None else lid): ez + b * k * (1 - .42 * min(1, abs((x - ex) / A_)) ** 2) - (0 if k > 0 else .0)
            if lid is not None: q.pad(above(oval(ex, ez, A_, B_, 36), cut), Lid, yy(.034))
            if low is not None: q.pad(below(oval(ex, ez, A_, B_, 36), lambda x, ex=ex, ez=ez: ez - b * low * (1 - .3 * min(1, abs((x - ex) / A_)) ** 2)), Lid, yy(.034))
            pts = []
            for k in range(13):
                x = ex + (k / 6 - 1) * A_ * .97; rim = ez + B_ * math.sqrt(max(0, 1 - ((x - ex) / A_) ** 2)); z = min(rim, cut(x)) if lid is not None else rim; pts.append((x, yy(.036)(x, z), z))
            q.cord(pts, lambda t, s=s: soft * (.010 + .014 * math.sin(math.pi * min(1, max(0, (t if s > 0 else 1 - t) * .8 + .16)))), Lash, .7)
        q.done(); c.irises.append(p.done())
    eye(grp('eyes'), .135, .165, lid=.70)
    eye(grp('eyes_wide'), .152, .196, .012, ir=.88)
    eye(grp('eyes_chill'), .135, .150, -.01, lid=.10, low=.80)
    for key, up in (('eyes_shut', -1), ('eyes_happy', 1)):
        g = grp(key); q = Part(B, f'{g.name}_e', g, U)
        for s in (1, -1):
            ex, ez = s * EX, EZ - (.035 if up < 0 else .045)
            if up < 0: q.pad(oval(ex, EZ, .146, .160), Lid, lambda x, z, ex=ex: surf(x, z) - .012 - .042 * math.sqrt(max(0, 1 - ((x - ex) / .146) ** 2 - ((z - EZ) / .160) ** 2)))
            pts = [(ex + t * .140, ez + up * .075 * (1 - t * t)) for t in [k / 6 - 1 for k in range(13)]]; q.cord([(x, surf(x, z) - (.052 * math.sqrt(max(0, 1 - ((x - ex) / .15) ** 2 - ((z - EZ) / .165) ** 2)) + .014 if up < 0 else .014), z) for x, z in pts], lambda t: (.4 + .6 * soft) * (.010 + .016 * math.sin(math.pi * t)), Lash, .8)
        q.done()
    # brows: (inner height, middle, outer) over the eye; one entry = both sides, two = (its left, its right)
    for key, v in dict(brow_neutral=((.215, .250, .205),), brow_high=((.275, .315, .260),), brow_angry=((.150, .235, .255),), brow_worried=((.300, .265, .185),), brow_smirk=((.275, .325, .270), (.185, .215, .200))).items():
        g = grp(key); q = Part(B, f'{g.name}.b', g, U)
        for s in (1, -1):
            i, m_, o = v[0] if s > 0 else v[-1]; pts = []
            for k in range(9): t = k / 8; x = s * (EX - .135 + t * .30); z = EZ + i * (1 - t) ** 2 + 2 * t * (1 - t) * (2 * m_ - (i + o) / 2) + o * t * t; pts.append((x, surf(x, z) - .014, z))
            q.cord(pts, lambda t: .036 * (1 - .62 * t ** 1.6), Br, .55)
        q.done()
    # mouths
    def line(key, pts, r=.026):
        g = grp(key); q = Part(B, f'{g.name}.m', g, U); q.cord([(x, surf(x, z) - .008, z) for x, z in pts], lambda t: r * (.45 + .55 * math.sin(math.pi * t) ** .6), Line, .7)
        mx, lz = pts[len(pts) // 2]; q.cord([(mx + u * .105, surf(mx + u * .105, lz - .062) - .002, lz - .062 + .012 * u * u) for u in (-1, -.5, 0, .5, 1)], lambda t: .003 + .019 * math.sin(math.pi * t), Lip, .55); q.done()
    arc = lambda w, d: [(u * w / 2, MZ + d * (u * u - .55)) for u in [k / 6 - 1 for k in range(13)]]
    line('smile', arc(.50, .125)); line('frown', arc(.36, -.085)); line('flat', arc(.32, .006)); line('smirk', [(-.17 + .37 * t, MZ - .035 + .015 * math.cos(t * 5) + .085 * t * t) for t in [k / 10 for k in range(11)]])
    def hole(key, pts, teeth, tongue):
        g = grp(key); q = Part(B, f'{g.name}.m', g, U); cz = sum(z for _, z in pts) / len(pts); q.pad([(x * 1.13, cz + (z - cz) * 1.13) for x, z in pts], Lip, at(.006)); q.pad(pts, In, at(.012)); q.pad(below(pts, tongue), To, at(.018)); q.pad(above(pts, teeth), Te, at(.022)); q.done()
    hole('open', oval(0, MZ - .045, .120, .125, 48), lambda x: MZ + .034, lambda x: MZ - .095 - 2.2 * x * x); hole('scream', oval(0, MZ - .060, .175, .175, 56), lambda x: MZ + .055, lambda x: MZ - .125 - 1.5 * x * x)
    D = [(.275 * math.cos(math.pi * k / 24), MZ + .060 - .215 * math.sin(math.pi * k / 24)) for k in range(25)][::-1] + [(.275 - .55 * k / 12, MZ + .060 - .025 * (1 - (k / 6 - 1) ** 2)) for k in range(1, 12)]
    hole('grin', D, lambda x: MZ - .030 + .5 * x * x, lambda x: MZ - .070 - 1.2 * x * x)
    if not B.NO_FACE:
        q = Part(B, f'{n}.nose', c.head, U); No = F(f'FaceNose{skin}', mixc(skin, '#c05038', .08), .55); q.ball((.074, .062, .046), (0, -R - .012, .572), No, 20); q.ball((.036, .040, .070), (0, -R - .002, .615), No, 16)
        if c.show_ears: [(q.ball((.060, .115, .150), (s * (R + .012), -.03, .66), Sk, 18), q.ball((.030, .066, .092), (s * (R + .058), -.045, .66), No, 14)) for s in (1, -1)]
        q.done()

def gaze(c, f, x=0.0, z=0.0):
    """Pupils to one side: x -1..1 (+ = its own left), z -1..1 (+ = up)."""
    for o in getattr(c, 'irises', []): o.location = (x * .034 * c.U, abs(x) * .006 * c.U, z * .026 * c.U); o.keyframe_insert('location', frame=f)
    return c

# ==================================================================================== OUTFITS
def outfit(c, B, kind, shirt, pants, skin, shoes, sleeves, belly, accent=None):
    U = c.U; n = c.name; bw = 2.0 + belly; bd = 1.0 + belly * .6; fy = -bd / 2; h = seed_of(n); bare = shirt == skin
    m = lambda k, col, r=.86: cloth(B, f'{n}_{k}', col, U, r) if r > .7 else B.mat(f'{n}_{k}', col, r)
    acc = accent or ('#ffffff' if lum(shirt) < .62 else shade(shirt, .45)); D = m('trimS', shade(shirt, .20)); A = m('trimA', acc); Wh = B.mat(f'{n}_button', '#fff8ea' if lum(shirt) < .75 else shade(shirt, .5), .35)
    if not bare:
        q = Part(B, f'{n}.trim', c.pelvis, U)
        if kind != 'shirt': q.block((bw + .032, bd + .032, .15), (0, 0, .085), D, .05)
        if kind in ('tee', 'pocket', 'stripe'): q.ring(.60, .565, .13, (0, 0, 2.03), D)
        if kind == 'pocket': q.block((.44, .05, .44), (.48, fy - .012, 1.32), D, .03); q.block((.46, .06, .08), (.48, fy - .016, 1.52), D, .02)
        if kind == 'stripe': [q.block((bw + .020, bd + .020, .17), (0, 0, z), A, .03) for z in (.52, .90, 1.28)]
        if kind in ('shirt', 'polo'):
            [q.block((.50, .20, .10), (s * .27, fy + .06, 1.99), D if kind == 'polo' else A if accent else D, .035, (24, s * -20, s * 8)) for s in (1, -1)]; q.ring(.62, .58, .17, (0, .03, 2.04), D)
            z0 = .22 if kind == 'shirt' else 1.30; q.block((.20, .05, 1.86 - z0), (0, fy - .010, (1.86 + z0) / 2), D, .02); [q.ball((.042, .022, .042), (0, fy - .042, z), Wh, 12) for z in ([.45, .85, 1.25, 1.62] if kind == 'shirt' else [1.45, 1.70])]
        if kind == 'shirt':
            Be = B.mat(f'{n}_belt', '#4a2f20' if lum(pants) > .12 else '#8a5a34', .5); q.block((bw + .034, bd + .034, .19), (0, 0, .10), Be, .04); q.block((.30, .06, .22), (0, fy - .040, .10), B.mat('FaceBuckle', '#d8b25a', .3, .8), .04); q.block((.42, .05, .42), (.50, fy - .012, 1.36), D, .03); q.block((.44, .06, .10), (.50, fy - .018, 1.54), D, .03)
        if kind == 'jacket':
            q.block((.46, .04, 1.80), (0, fy - .004, 1.06), A, .02); [q.block((.09, .07, 1.86), (s * .25, fy - .018, 1.03), D, .03) for s in (1, -1)]; [q.block((.34, .06, .74), (s * .43, fy - .022, 1.56), D, .03, (0, s * 14, 0)) for s in (1, -1)]
            q.ring(.70, .60, .22, (0, .06, 2.06), D); [q.block((.52, .06, .08), (s * .66, fy - .012, .62), D, .03, (0, s * -14, 0)) for s in (1, -1)]
        if kind == 'hoodie':
            q.block((1.22, .11, .56), (0, fy - .03, .46), D, .06); q.block((1.50, .46, .46), (0, bd / 2 + .10, 1.86), D, .18, seg=4); q.ring(.74, .62, .24, (0, .05, 2.02), D); [q.cord([(s * .20, fy - .03, 1.90), (s * .22, fy - .05, 1.62), (s * .23, fy - .04, 1.36)], .030, Wh) for s in (1, -1)]
        if kind == 'vest':
            V = m('vest', acc); [q.block((bw + .16, bd + .20, .50), (0, 0, .36 + .47 * k), V, .16, seg=4) for k in range(4)]; q.block((.08, .06, 1.80), (0, fy - .13, 1.08), D, .02); q.ring(.70, .62, .24, (0, 0, 2.06), V)
        q.done()
        for sd in 'LR':
            if sleeves in (None, skin): q = Part(B, f'{n}.cuffS{sd}', c.sh[sd], U); q.block((.995, .995, .13), (0, 0, -.715), D, .04)      # short sleeves
            else: q = Part(B, f'{n}.cuffL{sd}', c.el[sd], U); q.block((.955, .955, .15), (0, 0, -.600), D, .04)
            q.done()
            if kind == 'stripe': q = Part(B, f'{n}.band{sd}', c.sh[sd], U); q.block((.980, .980, .17), (0, 0, -.44), A, .03); q.done()
    for sd in 'LR':
        if pants != skin and pants != shoes: q = Part(B, f'{n}.hem{sd}', c.kn[sd], U); q.block((.985, .985, .13), (0, 0, -.675), m('trimP', shade(pants, .20)), .04); q.done()
        if shoes in (skin, pants): continue                                                                                                           # bare feet / sleepsuit
        light = lum(shoes) > .55; So = B.mat(f'{n}_sole', shade(shoes, .30) if light else '#f3ead8', .6); La = B.mat(f'{n}_lace', shade(shoes, .42) if light else '#fff6e4', .7)
        q = Part(B, f'{n}.sole{sd}', c.kn[sd], U); q.block((1.01, 1.145, .085), (0, -.06, -.956), So, .03); q.block((.80, .10, .15), (0, -.600, -.885), So, .045)
        [q.cord([(-.26, y, -.748), (0, y - .015, -.728), (.26, y, -.748)], .024, La) for y in (-.52, -.565)]; q.done()

HAIRS = ['#2b1a10', '#6b3b1d', '#e0b04a', '#1b1512', '#a8481f', '#8a6a44', '#3a2418', '#c9c4bc']
def person(B, i, name=None, h=None, **kw):
    """Ready townsperson number i: outfits, colours, hair and height all differ."""
    r = random.Random(i * 7919 + 13); kinds = ['pocket' if i % 2 else 'tee', 'jacket', 'stripe', 'hoodie', 'polo', 'shirt', 'vest']; kind = kinds[i % 7]
    cols = ['#e8505a', '#3f8fe8', '#ffb52e', '#2fb58a', '#8a5cf0', '#ff7ab0', '#f4efe2', '#2f4a7f', '#ff8a3d']; sh = cols[(i * 4 + i // 7) % 9]; ac = cols[(i * 4 + i // 7 + 2 + i % 3) % 9]
    d = dict(shirt=sh, sleeves=sh if kind in ('jacket', 'hoodie', 'shirt', 'vest') else None, accent=ac, outfit=kind, pants=['#33466f', '#6a4a34', '#3c3f48', '#7a8a55', '#4a5f9a', '#c8a878'][(i * 5 + i // 6) % 6], skin=['#f2c9a0', '#8d5a3a', '#f5d3b0', '#c98d5e', '#5f3a26'][(i * 3) % 5], shoes=['#ffffff', '#e8505a', '#3a2a24', '#ffd23f', '#3f6fd8'][(i * 2 + i // 5) % 5], hair=HAIRS[(i * 3 + i // 8) % 8], hair_style=['short', 'long', 'messy', 'bun', 'quiff'][(i * 2 + 1) % 5]); d.update(kw)
    return B.Blocky(name or f'person{i}', h or r.uniform(1.60, 1.88), **d)

# ==================================================================================== WALK / RUN
def _drop(s): return .50 * math.sin(s) if s > 0 else .62 * math.sin(-s)           # how far the tilted sole reaches down (heel / toe)
def _leg(x, H, lift=None):
    """2-bone leg: hip height H, foot x ahead (U), pinned at the heel or toe it rolls on. lift = clearance under the lowest edge, None = on the ground. Returns (hip forward, knee bend) in radians."""
    s = math.atan2(x, H); k = 0.0; phi = s; x0 = x
    for _ in range(14):
        z = _drop(s) + (lift or 0.0); x = x0 + (1 - math.cos(s)) * (-.50 if s > 0 else .62); D = min(math.hypot(x, H - z), 1.998); k = 2 * math.acos(D / 2); phi = math.atan2(x, H - z); s = .5 * s + .5 * (phi - k / 2)
    return phi + k / 2, k

def gait(c, f0, f1, a, b, kind='walk', period=12, rot_z=None, expr=None, arms=1.0, bob=1.0, over=None, step=.5):
    """Walk or run from a to b (feet on z of a/b) over f0..f1 (12 fps units). Feet stay planted: the stride is worked out from the real speed, and `period`
    is changed only when that speed can't be walked with it. over = pose overrides (dict or function of the frame)."""
    a, b = Vector(a), Vector(b); d = b - a; n = max(1e-6, f1 - f0); U = c.U * abs(c.root.scale.x); run = kind == 'run'
    if rot_z is None: rot_z = deg(math.atan2(d.x, -d.y)) if d.length > 1e-6 else 0.0
    fwd = Vector((math.sin(rad(rot_z)), -math.cos(rad(rot_z)), 0)); v = d.dot(fwd) / n / U; duty, Xm, lo, hi = (.36, .92, 5.0, 10) if run else (.60, .98, 7.0, 18); per = float(period)
    if abs(v) > 1e-4:
        X = abs(v) * per * duty / 2
        if X > Xm: per = max(lo, 2 * Xm / duty / abs(v))
        elif X < .42: per = max(per, min(hi, 2 * .42 / duty / abs(v)))
        X = min(abs(v) * per * duty / 2, Xm * 1.1)
    else: X = .70
    sg = -1 if v < -1e-4 else 1; amp = max(.35, min(1.0, X / .80)); mv = -2 * X / duty * (1 - duty); off = -.16 if run else 0.0
    Hc = min(1.95, math.sqrt(max(1.975 ** 2 - X * X, 1)) + _drop(math.asin(min(1, X / 2))) * .8); Hm = min(1.965, Hc + .11)
    last = getattr(c, '_gait', None); p0 = last[1] if last and abs(last[0] - f0) <= 1.01 else (seed_of(c.name) % 8) / 8
    def foot(ph):
        ph %= 1.0
        if ph < duty: return X * (1 - 2 * ph / duty) + off, None
        u = (ph - duty) / (1 - duty); u2, u3 = u * u, u ** 3; x = -X * (2 * u3 - 3 * u2 + 1) + mv * (u3 - 2 * u2 + u) + X * (3 * u2 - 2 * u3) + mv * (u3 - u2); return x + off, (.42 * math.sin(math.pi * u ** .85) if run else .13 * math.sin(math.pi * u ** .9)) * (.4 + .6 * amp)
    def extra(f):
        """The script's own pose at f. Its function is only asked for whole frames (old scripts use f as an index); half frames are blended."""
        if not callable(over): return dict(over or {})
        i = int(f + 1e-6); p = dict(over(i)); u = f - i
        if u < 1e-3 or i + 1 > f1: return p
        q = over(i + 1); mix = lambda x, y: tuple(mix(a, b) for a, b in zip(x, y)) if isinstance(x, (tuple, list)) else x + (y - x) * u
        return {k: mix(v, q[k]) if k in q else v for k, v in p.items()}
    C = lambda p, k=1: math.cos(math.tau * k * p); f = f0; ph = p0
    while f <= f1 + 1e-6:
        t = (f - f0) / n; ph = p0 + (f - f0) / per; tw = (8 if run else 5) * amp * C(ph - .03); lean = (11 if run else 2.5) * (.5 + .5 * amp) * sg; roll = (1.2 if run else 1.8) * amp * math.sin(math.tau * (ph - .05)); dx = -.045 * amp * math.sin(math.tau * (ph - .05)) * (0 if run else -1)
        ex = extra(f)
        if 'body' in ex: bd_ = tuple(ex['body']) + (0, 0, 0); lean, tw, roll = bd_[:3]
        H = 1.74 + .17 * bob * (1 - C(ph - duty / 2, 2)) / 2 if run else (Hc + Hm) / 2 + (Hm - Hc) / 2 * bob * C(ph - .33, 2); pose = {}
        for i, (key, kk) in enumerate((('ll', 'lk'), ('rl', 'rk'))):
            x, z = foot(ph + .5 * i); sx = 1 - 2 * i; x = x * sg + sx * .5 * math.sin(rad(tw)); hp, kn = _leg(x, H - sx * .5 * math.sin(rad(roll)), z); pose[key] = (deg(hp) + lean, sx * (roll - deg(dx / 2))); pose[kk] = deg(kn)
        for i, (key, ek) in enumerate((('la', 'le'), ('ra', 're'))):
            q = ph + .5 * (1 - i); sw = C(q - .035); lag = C(q - .11); pose[key] = ((50 if run else 27) * amp * arms * sw * (1 if sw < 0 else .85) + (6 if run else 2), 7 + 2 * amp * (1 - sw) / 2, 6 * amp * arms * max(0, sw)); pose[ek] = (82 + 16 * lag if run else 17 + 13 * amp * lag) if arms > .3 else 20
        pose.update(body=(lean, tw, roll), head=(-lean * .75 + 1.3 * amp * C(ph - .42, 2), -tw * .85, -roll * .7), lift=(H - 2) * c.U)
        pose.update(ex)
        c.root.location = a.lerp(b, t); c.root.rotation_euler = (0, 0, rad(rot_z)); c.pose(**pose); c.pelvis.location.x = dx * c.U; c.key(f)
        if expr and f == f0: c.face(f, expr)
        f += step
    c.pelvis.location.x = 0; c._gait = (f1, ph); return c

def act(c, f, pose='stand', expr=None, wind=.14, over=.07, lead=2.5, settle=3.0, **kw):
    """Hit a pose ON frame f, like a person: a small move the other way first, slightly too far at f, then settle. Place the character (root) before.
    Needs an earlier key: the wind-up starts from the pose the character has at f - lead."""
    sc = bpy.context.scene; J = [c.pelvis, c.neck] + [x[s] for x in (c.sh, c.el, c.hip, c.kn) for s in 'LR']; loc, rot = c.root.location.copy(), c.root.rotation_euler.copy()
    sc.frame_set(int(f - lead), subframe=(f - lead) % 1); A_ = [j.rotation_euler.copy() for j in J]; La = c.pelvis.location.copy()
    c.P(pose, **kw); B_ = [j.rotation_euler.copy() for j in J]; Lb = c.pelvis.location.copy()
    legs = {c.hip['L'], c.hip['R'], c.kn['L'], c.kn['R'], c.pelvis}
    for ff, k in ((f - lead, 0), (f - lead * .45, -wind), (f, 1 + over), (f + settle, 1)):
        for j, p, q in zip(J, A_, B_): kk = max(0, min(1, k)) if j in legs else k; j.rotation_euler = [x + (y - x) * kk for x, y in zip(p, q)]
        c.pelvis.location = La.lerp(Lb, max(0, min(1, k))); c.key(ff, root=False)
    c.root.location, c.root.rotation_euler = loc, rot
    if expr: c.face(f - lead * .3, expr)
    return c

# ==================================================================================== ALIVE (called by B.finish)
def shorts_fix(c):
    """Scripts turn trousers into shorts by painting the lower legs in skin colour: no trouser hem there."""
    for sd in 'LR':
        kids = c.kn[sd].children; leg = next((o for o in kids if '.lleg' in o.name), None)
        if leg and leg.data.materials and leg.data.materials[0] and leg.data.materials[0].name.startswith('skin'): [setattr(o, 'hide_render', True) for o in kids if '.hem' in o.name]

def alive(c, last):
    """Blinks between the keyed expressions, breathing and a tiny head drift. Skips what the script keys itself."""
    r = random.Random(seed_of(c.name)); U = c.U; EY = [k for k in c.faces if k.startswith('eyes')]; log = sorted(c._log)
    def lids(f, on):
        for k in EY: g = c.faces[k]; g.scale = (1,) * 3 if k == on else (.001,) * 3; g.keyframe_insert('scale', frame=f)
    if log:
        t = log[0][0] + r.uniform(6, 26)
        while t < last - 2:
            t = round(t * 2) / 2; cur = [e for f, e in log if f <= t]
            if cur and cur[-1] == 'eyes' and not any(t - 1.5 < f < t + 3 for f, _ in log):
                for df, k in ((0, 'eyes_chill'), (.5, 'eyes_shut'), (1.5, 'eyes_chill'), (2, 'eyes')): lids(t + df, k)
                t += r.uniform(22, 52)
            else: t += 2
    if not (c.neck.animation_data and c.neck.animation_data.action): return
    ph, sp = r.uniform(0, math.tau), math.tau / r.uniform(34, 42); base = {s: tuple(c.sh[s].location) for s in 'LR'}; f = 1
    own = any(fc.data_path == 'location' for s in 'LR' if c.sh[s].animation_data and c.sh[s].animation_data.action for fc in c.B._fcurves(c.sh[s].animation_data.action))
    while f <= last + 5:
        w = math.sin(ph + sp * f)
        if not own:
            for s in 'LR': c.sh[s].location = (base[s][0], base[s][1], base[s][2] + .018 * U * w); c.sh[s].keyframe_insert('location', frame=f)
        c.neck.delta_rotation_euler = (rad(.7 * w), rad(.6 * math.sin(ph * 2 + sp * .37 * f)), rad(1.1 * math.sin(ph * 3 + sp * .53 * f))); c.neck.keyframe_insert('delta_rotation_euler', frame=f); f += 5
