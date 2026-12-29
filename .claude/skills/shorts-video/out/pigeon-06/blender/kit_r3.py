"""kit of shots 14-19: hero with a free arm-wing, loose crumbs, spotlight, tray, tiny cuffs, drops"""
from world import *
import claybody
def key(t, *ks):
    """ks = (time, value), eased between; value = number or tuple"""
    if t <= ks[0][0]: return ks[0][1]
    for (a, u), (b, v) in zip(ks, ks[1:]):
        if t < b: k = ease((t - a) / (b - a)); return u + (v - u) * k if np.isscalar(u) else tuple(np.array(u, float) * (1 - k) + np.array(v, float) * k)
    return ks[-1][1]
def mix3(a, b, u): return tuple(float(p + (q - p) * u) for p, q in zip(a, b))
def bump(t, t0, up=.07, down=.25): return ease((t - t0) / up) * (1 - ease((t - t0 - up) / down))
def look(x, y, yaw, tx, ty, lim=78):
    """head yaw that makes a person at (x, y, yaw) face (tx, ty)"""
    a = (math.degrees(math.atan2(ty - y, tx - x)) - yaw + 180) % 360 - 180; return max(-lim, min(lim, a))
def local(p, x, y, z, yaw, k=.01):
    """world point (m) -> model point (cm) of a figure put at (x, y, z, yaw)"""
    return tuple(ap(np.linalg.inv(Tr(x, y, z) @ Rz(yaw) @ Sc(k)), p))
def world_(p, x, y, z, yaw, k=.01): return tuple(ap(Tr(x, y, z) @ Rz(yaw) @ Sc(k), p))
def wing(F, B, q, tip, pole=None, back=(-1, 0, -.1)):
    """one wing used as an arm: tip in body units (chest ahead +x, q = side)"""
    d, d2 = '#5d6884', '#454e68'; r0 = A3((9, 14 * q, 8)); r1, r2 = ik(r0, A3(tip), 30, 36, pole or (-.2, q, -.2)); F.tube([r0, r1, r2], (6.5, 5.5, 3), d, 8, .8, B, seed=4); back = unit(A3(back))
    for j in range(11):
        u = j / 10; b_ = r0 + (r1 - r0) * min(1, u * 2) if u < .5 else r1 + (r2 - r1) * (u * 2 - 1); an = math.radians(178 - 66 * u ** 1.6) if u < .97 else math.radians(100); l = 21 + 4 * u; out = unit(r2 - r1 if u > .5 else r1 - r0); e = b_ + l * (back * abs(math.cos(an)) + out * abs(math.sin(an)))
        F.tube([b_, (b_ + e) / 2 + [0, 0, .8], e], (4.4, 5.2, 2.2), (d2, d, mix(d, '#ffffff', .15))[j % 3], 7, .34, B, seed=j, side=np.cross(out, back))
def hero_arm(F, s, arms, back=(-1, 0, -.1), pole=None, **k):
    """hero, but wing i is an arm to arms[i] (tip in body units) or folded when None. Same outputs as pigeon()"""
    n0 = len(F.P) + (10 if k.get('legs', True) else 0) + 7; o = hero(F, s, **k)
    for i in (1, 0):
        if arms[i] is not None: del F.P[n0 + 4 * i:n0 + 4 * i + 4]
    for i, q in enumerate((1, -1)):
        if arms[i] is not None: wing(F, o['body'], q, arms[i], pole, back)
    return o
def fly(F, t, p, n=10, seed=1, v=60, up=90, r=(.7, 1.5), floor=None, col=('#e8b25a', '#d99a4a', '#f3d08a'), g=490, d=(0, 0)):
    """loose crumbs thrown from p (cm) at t = 0, fall with gravity; rest on z = floor when given. d = drift (x, y) cm/s"""
    if t <= 0: return
    q = np.random.RandomState(seed)
    for i in range(n):
        a = q.uniform(0, 6.283); w = v * q.uniform(.25, 1); vz = up * q.uniform(.4, 1.1); rr = q.uniform(*r, 3); f0 = A3(p) + q.uniform(-2, 2, 3); T = t
        if floor is not None: T = min(t, (vz + math.sqrt(vz * vz + 2 * g * max(0, f0[2] - floor))) / g)
        c = f0 + [(math.cos(a) * w + d[0]) * T, (math.sin(a) * w + d[1]) * T, vz * T - g / 2 * T * T]
        if c[2] > -90: F.blob(c, tuple(rr), col[i % 3], 1, .15, seed=i)
def crust(F, M, k=1.0):
    """end piece of a loaf, bitten side pale"""
    M = M @ Sc(k); F.tube([(-7, 0, 0), (-2, 0, .6), (4, 0, .6)], (3.0, 4.6, 4.7), '#d99a4a', 9, .9, M, seed=2); F.blob((5.6, 0, .6), (1.6, 3.9, 4.1), '#fbe9bd', 2, .10, M, seed=3); [F.tube([(x, -3, 4.3), (x + 2, 3, 4.3)], .8, '#f3d9a0', 5, M=M) for x in (-4, .4)]
def tray(F, M, w=62, d=40):
    """empty baker's tray, flat, origin in the middle of its floor; w along y"""
    bx(F, (0, 0, 0), (d, w, 1.4), '#aeb6c4', M, seed=1, mat='horn')
    for s in (1, -1): bx(F, (s * d / 2, 0, 2.4), (1.6, w, 5.6), '#c9d0dc', M, seed=2, mat='horn'); bx(F, (0, s * w / 2, 2.4), (d, 1.6, 5.6), '#c9d0dc', M, seed=3, mat='horn')
def cuffs(F, a, b, da, db):
    """tiny gold cuffs round two wrists a, b (axis da, db), three links and a silly pink bow"""
    for p, d in ((A3(a), unit(A3(da))), (A3(b), unit(A3(db)))): F.tube([p - d * 1.0, p + d * 1.0], 6.6, '#ffc52e', 14, lump=0, mat='horn')
    a, b = A3(a), A3(b); m = (a + b) / 2 + [2, 0, 5]; F.tube([a + [0, 0, 5], m, b + [0, 0, 5]], .8, '#ffc52e', 6, lump=.1, mat='horn')
    for s in (1, -1): F.blob(m + [1, 3.4 * s, 1.6], (1.8, 3.6, 2.6), '#ff4f9a', 2, .05, seed=3)
    F.blob(m + [2, 0, 1.4], (1.6, 1.5, 1.6), '#c2306f', 2, .02)
def bawl(F, HM, t, k=1.0, n=9, seed=0, v=1.0):
    """fat loose tears: roll over the cheeks, jump off sideways, all sizes"""
    for s in (1, -1):
        for i in range(n):
            R = lambda m: (math.sin(12.9 * i + 78.2 * m + 5 * s + seed) * 43758.5) % 1
            u = (t * (1.3 + .5 * R(1)) * v + R(2)) % 1; p = (9.0 + (1.4 + 3 * R(3)) * u, s * (3.2 + (1.2 + 4.2 * R(4)) * u), -1.2 + 1.8 * R(5) * u - (6 + 6 * R(6)) * u * u); r = k * (.55 + .75 * R(7)) * min(1, .4 + 3 * u); F.blob(ap(HM, p), (r, r, r * 1.35), ('#8fd4ff', '#b8e6ff')[i % 2], 1, .02, mat='wet')
def nohat(F, M): pass
def spot_setup(at=(0, 1.55, .76), top=(.0, 1.75, 3.7), r=.36):
    """props= of run(): a spotlight + a soft beam. Drive with spot(k)"""
    import bpy; from mathutils import Vector; ld = bpy.data.lights.new('spot', 'SPOT'); ld.spot_size = math.radians(17); ld.spot_blend = .25; ld.shadow_soft_size = .04; ld.color = (1, .93, .74); ld.energy = 0
    l = bpy.data.objects.new('spot', ld); bpy.context.scene.collection.objects.link(l); l.location = top; l.rotation_euler = (Vector(at) + Vector((0, 0, .2)) - Vector(top)).to_track_quat('-Z', 'Y').to_euler()
    n = 40; a, b = A3(top), A3(at); V = [tuple(a + [.05 * math.cos(i * 2 * math.pi / n), .05 * math.sin(i * 2 * math.pi / n), 0]) for i in range(n)] + [tuple(b + [r * math.cos(i * 2 * math.pi / n), r * math.sin(i * 2 * math.pi / n), 0]) for i in range(n)]
    me = bpy.data.meshes.new('beam'); me.from_pydata(V, [], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]); [setattr(p, 'use_smooth', True) for p in me.polygons]; o = bpy.data.objects.new('beam', me); bpy.context.scene.collection.objects.link(o); o.visible_shadow = False
    m = bpy.data.materials.new('beam'); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; N.remove(N['Principled BSDF']); tr = N.new('ShaderNodeBsdfTransparent'); e = N.new('ShaderNodeEmission'); e.name = 'E'; e.inputs[0].default_value = (1, .9, .62, 1); ad = N.new('ShaderNodeAddShader'); lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5
    s1 = N.new('ShaderNodeMath'); s1.operation = 'SUBTRACT'; s1.inputs[0].default_value = 1; K.new(lw.outputs['Facing'], s1.inputs[1]); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.name = 'S'; K.new(s1.outputs[0], mu.inputs[0]); mu.inputs[1].default_value = 0; K.new(mu.outputs[0], e.inputs[1])
    K.new(tr.outputs[0], ad.inputs[0]); K.new(e.outputs[0], ad.inputs[1]); K.new(ad.outputs[0], N['Material Output'].inputs[0]); me.materials.append(m)
def spot(k, dim=.32, power=700, beam=.045, base=(1.0, 2.2, 2.1)):
    """k 0 = room as always .. 1 = room dark, light on him"""
    q = 1 - (1 - dim) * k; bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = base[0] * q; bpy.data.lights['sun'].energy = base[1] * q; bpy.data.lights['fill'].energy = base[2] * q
    bpy.data.lights['spot'].energy = power * k; bpy.data.materials['beam'].node_tree.nodes['S'].inputs[1].default_value = beam * k
def lawbook(F, M, k=1.0, col='#8c1f2c'):
    """thick law book lying flat, SHUT; origin = middle of the underside, z up, spine at -x. 34 x 27 x 11 cm (bigbook(op=0) shows its pages outside)"""
    M = M @ Sc(k)
    for z in (.7, 10.6): bx(F, (0, 0, z), (28, 35, 1.4), col, M, seed=1)
    bx(F, (-14, 0, 5.6), (2.0, 35, 11.4), mix(col, '#000000', .15), M, seed=2); bx(F, (.6, 0, 5.6), (25.5, 32.5, 8.6), '#f3e8cd', M, seed=3); [bx(F, (.7, 0, z), (25.9, 32.9, .22), '#cdbd97', M, seed=4) for z in (3, 4.6, 6.2, 7.8)]
    for x, y in ((12, 15.5), (12, -15.5), (-12, 15.5), (-12, -15.5)): bx(F, (x, y, 11.1), (5, 5, .9), GOLD, M, seed=5, mat='horn')
    ring(F, (0, 0, 11.4), 5.4, .7, GOLD, 'z', M)
