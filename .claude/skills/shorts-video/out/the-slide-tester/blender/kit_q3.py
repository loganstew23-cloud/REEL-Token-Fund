"""Quarter-3 story kit (shots 09-12: the drop, the soul, the loop, the flip-flop, the launch).   import kit_q3 as K
- curve(keys): monotone cubic through (frame, value) keys -> f(frame) (speed profiles along the slide, no overshoot).
- ride_fn(c, f0, f1, sfun, lift): keys c's ROOT every frame lying feet-first on the big slide at arc length sfun(f)
  (same placement as W.ride, but euler-continuous across the whole loop and any speed profile). Pose the limbs yourself
  with c.pose(...); c.key(f, root=False). Returns {f: (feet_world, t, n)}.
- soul(): see-through glowing white copy of W.hero() (face kept, dark and soft). Ghost material alpha ~0.45.
- spray(name, track, f0, f1): water droplets kicked up/forward from the rider's feet (speed lines).
- puff(name, loc, f): little white cartoon pop (flip-flop coming off).
- throw(obj, f0, f1, p0, v0, spin): ballistic key of a loose prop (12 fps units, g = 9.8 m/s^2).
"""
import bpy, math, random, os, sys
from mathutils import Vector, Matrix, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import toolkit as T, blocky as B

rad = math.radians
M = B.mat

# ------------------------------------------------------------------------------------------ timing
def curve(keys):
    """Monotone cubic (Fritsch-Carlson) through [(f, v), ...]; returns v(f) (clamped outside)."""
    xs = [k[0] for k in keys]; ys = [k[1] for k in keys]; n = len(xs)
    d = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(n - 1)]
    m = [d[0]] + [0.0 if d[i - 1] * d[i] <= 0 else (d[i - 1] + d[i]) / 2 for i in range(1, n - 1)] + [d[-1]]
    for i in range(n - 1):
        if d[i] == 0: m[i] = m[i + 1] = 0.0; continue
        a, b = m[i] / d[i], m[i + 1] / d[i]; h = a * a + b * b
        if h > 9: t = 3 / math.sqrt(h); m[i] = t * a * d[i]; m[i + 1] = t * b * d[i]
    def f(x):
        if x <= xs[0]: return ys[0] + m[0] * (x - xs[0])
        if x >= xs[-1]: return ys[-1] + m[-1] * (x - xs[-1])
        i = max(j for j in range(n - 1) if xs[j] <= x); hh = xs[i + 1] - xs[i]; t = (x - xs[i]) / hh
        h00 = 2 * t ** 3 - 3 * t ** 2 + 1; h10 = t ** 3 - 2 * t ** 2 + t; h01 = -2 * t ** 3 + 3 * t ** 2; h11 = t ** 3 - t ** 2
        return h00 * ys[i] + h10 * hh * m[i] + h01 * ys[i + 1] + h11 * hh * m[i + 1]
    return f

# ------------------------------------------------------------------------------------------ riding
def place_on_slide(c, sx, prev=None, lift=0.0, slide='big'):
    """W.ride's placement at arc length sx (feet at sx). Returns (euler, feet point, t, n)."""
    S = W.SLIDES[slide]
    p, t, n = W.at_s(sx - 0.45 * c.h, slide)
    Z = -t; Y = -n; X = Y.cross(Z)
    R = Matrix((X, Y, Z)).transposed()
    e = R.to_euler('XYZ', prev) if prev is not None else R.to_euler('XYZ')
    floor = p - S['r'] * n
    c.root.location = floor + n * (0.72 * c.U + 0.03 + lift) + t * (0.45 * c.h)
    c.root.rotation_euler = e
    pf, tf, nf = W.at_s(sx, slide)
    return e, pf - S['r'] * nf + nf * 0.12, tf, nf

def ride_fn(c, f0, f1, sfun, lift=0.0, liftfun=None, slide='big', prev=None):
    out = {}
    for f in range(f0, f1 + 1):
        lf = liftfun(f) if liftfun else lift
        prev, feet, t, n = place_on_slide(c, sfun(f), prev, lf, slide)
        c.root.keyframe_insert('location', frame=f); c.root.keyframe_insert('rotation_euler', frame=f)
        out[f] = (feet, t, n)
    return out

CROSS = dict(la=(25, -35), ra=(25, -35), le=125, re=125, ll=(0, 4), rl=(0, 4), head=(20, 0, 0))

def rpose(c, f, base=CROSS, **over):
    d = dict(base); d.update(over); c.pose(**d); c.key(f, root=False)

# ------------------------------------------------------------------------------------------ the soul
def ghost_mat(name='SoulGhost', alpha=0.4, strength=0.9):
    if name in B._M: return B._M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); tr = N.new('ShaderNodeBsdfTransparent')
    em.inputs['Color'].default_value = (0.8, 0.93, 1.0, 1); em.inputs['Strength'].default_value = strength * T.gain()
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.45      # brighter, more solid rim (ghost edge)
    mr = N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 1 - alpha; mr.inputs['To Max'].default_value = 1 - min(0.9, alpha + 0.35)
    L.new(lw.outputs['Facing'], mr.inputs['Value'])
    mx = N.new('ShaderNodeMixShader'); L.new(mr.outputs[0], mx.inputs[0]); L.new(em.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs['Surface'])
    try: m.blend_method = 'BLEND'; m.shadow_method = 'NONE'
    except Exception: pass
    m.diffuse_color = (0.95, 0.98, 1.0, 0.45); B._M[name] = m; return m

def soul(name='soul'):
    """A see-through glowing white copy of the hero (same build), face kept as soft dark marks. No shadows."""
    c = W.hero(name)
    G = ghost_mat(); Gi = ghost_mat('SoulInk', alpha=0.8, strength=0.0)
    Gi.node_tree.nodes['Emission'].inputs['Color'].default_value = (0.05, 0.08, 0.15, 1)
    face = set()
    for k, g in c.faces.items():
        for o in g.children_recursive: face.add(o.name)
    for o in [c.root] + list(c.root.children_recursive):
        if o.type in ('MESH', 'CURVE'):
            mats = o.data.materials
            for i in range(len(mats)): mats[i] = Gi if o.name in face else G
            o.visible_shadow = False
            try: o.visible_diffuse = False; o.visible_glossy = False
            except Exception: pass
    return c

# ------------------------------------------------------------------------------------------ FX
def spray(name, track, f0, f1, per=3, seed=5, speed=1.0, life=4, size=0.07):
    """track = ride_fn output. Droplets leave the feet each frame: forward (slide tangent) + up (normal) + sideways, then fall."""
    r = random.Random(seed); Mw = M('SprayW', '#eefcff', rough=0.05, emit=0.35)
    k = 0
    for f in range(f0, f1 + 1):
        if f not in track: continue
        feet, t, n = track[f]; side = t.cross(n).normalized()
        for j in range(per):
            d = T.sphere(f'{name}_{k}', size * r.uniform(0.6, 1.3), feet, Mw, seg=8, ring=6); k += 1
            vr = (track[f + 1][0] - feet) * 12 if (f + 1) in track else (feet - track[f - 1][0]) * 12 if (f - 1) in track else t * 6
            v = vr + t * r.uniform(1.0, 3.0) * speed + n * r.uniform(1.2, 2.6) + side * r.uniform(-2.6, 2.6)
            for ff in range(f - 1, f + life + 1):
                tt = max(0, ff - f) / 12.0
                p = feet + t * 0.25 + v * tt + Vector((0, 0, -4.9 * tt * tt))
                d.location = p
                vis = f <= ff < f + life
                st = 1.0 + 1.6 * min(1.0, v.length / 4)
                d.scale = (1, 1, 1) if vis else (0.001,) * 3
                d.keyframe_insert('location', frame=max(1, ff)); d.keyframe_insert('scale', frame=max(1, ff))
            d.rotation_euler = v.to_track_quat('Z', 'Y').to_euler(); d.scale = (1, 1, 1)
            d.data.transform(Matrix.Diagonal((1, 1, 2.2, 1)))      # streak along the throw
    return k

def puff(name, loc, f, size=0.35, n=6, seed=3):
    """Cartoon 'pop': a few white balls burst out and shrink away over 4 frames."""
    r = random.Random(seed); Mw = M('PuffW', '#ffffff', rough=0.5, emit=0.6); loc = Vector(loc)
    for i in range(n):
        a = 2 * math.pi * i / n + r.uniform(-.3, .3); el = r.uniform(-0.6, 0.6)
        d = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)))
        o = T.sphere(f'{name}_{i}', size * r.uniform(0.7, 1.1), loc, Mw, seg=12, ring=8)
        for ff, dist, sc in ((f - 1, 0.0, 0.001), (f, 0.15, 0.7), (f + 2, 0.55, 1.0), (f + 4, 0.8, 0.001)):
            o.location = loc + d * dist * size * 3; o.scale = (sc,) * 3
            o.keyframe_insert('location', frame=max(1, ff)); o.keyframe_insert('scale', frame=max(1, ff))

def throw(obj, f0, f1, p0, v0, spin=(0, 0, 0), rot0=(0, 0, 0), g=9.8):
    """Ballistic flight keyed every frame: p0 at f0, velocity v0 (m/s), spin (deg per frame on each axis)."""
    p0 = Vector(p0); v0 = Vector(v0)
    for f in range(f0, f1 + 1):
        t = (f - f0) / 12.0
        obj.location = p0 + v0 * t + Vector((0, 0, -0.5 * g * t * t))
        obj.rotation_euler = Euler([rot0[i] + rad(spin[i] * (f - f0)) for i in range(3)])
        obj.keyframe_insert('location', frame=f); obj.keyframe_insert('rotation_euler', frame=f)

def linear(objs):
    """Make every key of objs LINEAR (per-frame physics keys; call after B.finish)."""
    for o in objs:
        for x in [o] + list(o.children_recursive):
            ad = x.animation_data
            if not ad or not ad.action: continue
            for fc in B._fcurves(ad.action):
                if fc.data_path == 'hide_render': continue
                for k in fc.keyframe_points: k.interpolation = 'LINEAR'
                fc.update()
