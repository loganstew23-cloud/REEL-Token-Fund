"""helpers of builder r1 (shots 02 to 08)"""
from world import *; import world as W, claybody
from mathutils import Matrix, Quaternion
from props8 import _on as props8_on
GLASS = 'r1_glass'
def view(w, loc, at, focus=None, f=9):
    """camera with a picture w metres wide at the point `at`"""
    d = math.dist(loc, at); aim(loc, at, 36 * d / w, focus or d, f)
def bounce(t, t0, amp, f=3.2, d=5): return amp * math.exp(-d * (t - t0)) * math.sin(2 * math.pi * f * (t - t0)) if t > t0 else 0      # rings out after t0
def mlerp(A, B, u):
    """rigid matrix between A and B"""
    a, b = Matrix(A.tolist()), Matrix(B.tolist()); m = a.to_quaternion().slerp(b.to_quaternion(), u).to_matrix().to_4x4(); m.translation = a.translation.lerp(b.translation, u); return np.array(m)
def key_(F, M, k=1.0, col=GOLD):
    """golden key, bow at the origin, 17 k long, blade along -z"""
    M = M @ Sc(k); F.tube([(0, 2.7 * math.cos(a), -2.7 + 2.7 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 13)], .75, col, 6, M=M, lump=0, mat='horn', ends=False); F.tube([(0, 0, -5.4), (0, 0, -17)], .85, col, 7, M=M, lump=0, mat='horn'); [bx(F, (0, 1.7, z), (1.0, 2.6, 1.3), col, M, mat='horn') for z in (-16, -13.6)]; F.blob((0, 0, -6), (1.3, 1.3, .8), col, 1, 0, M, mat='horn')
def feathers(F, t, t0, p, n=9, v=70, seed=1, col='#8f9bb8', k=1.0, g=120):
    """small feathers that burst out of p (cm) at t0 and sail down"""
    if t <= t0: return
    q = np.random.RandomState(seed); u = t - t0
    for i in range(n): d = A3((q.uniform(-1, 1), q.uniform(-1, .3), q.uniform(-.3, 1))); s_ = v * q.uniform(.4, 1.2) * (1 - math.exp(-3 * u)) / 3; w = q.uniform(4, 8); feather(F, A3(p) + d * s_ + [4 * math.sin(w * u + i), 0, -g * .12 * u * u - 6 * u], (360 * q.uniform() + 160 * u, 30 * math.sin(w * u), 50 * math.sin(w * u + 1)), k * q.uniform(.5, .9), mix(col, '#454e68', q.uniform(0, .6)))
hand1 = claybody.hand
def _hand2(F, w, R, col, s, grip=.4):
    """grip > 1 = fist with the first finger straight"""
    if grip <= 1: return hand1(F, w, R, col, s, grip)
    M = np.eye(4); M[:3, :3] = R; M[:3, 3] = w; F.blob((4.2, 0, 0), (5.4, 4.8, 2.7), col, 2, .05, M, seed=4)
    for i in range(4):
        y = (-3.3 + 2.2 * i) * -s; a = 0; p = A3((7.6, y, .2)); P = [p]
        for l in (3.8, 3.4, 2.8) if i == 0 else (3.4, 3.0, 2.4): a += math.radians(3 if i == 0 else 78); p = p + l * A3((math.cos(a), 0, -math.sin(a))); P.append(p)
        F.tube(P, (1.6, 1.55, 1.45, 1.2), col, 8, M=M, seed=i)
    F.tube([(2.0, 3.8 * s, -.4), (5.6, 4.4 * s, -3.4), (8.6, 1.2 * s, -5.0)], (1.8, 1.6, 1.3), col, 7, M=M, seed=9)
claybody.hand = _hand2
def gmoon(F, R, col='#f2ecd8', e=.2, turn=0):
    """moon that shines by itself, craters a little darker. e = how bright"""
    M = Rz(turn); c = np.array(L(col)); F.blob((0, 0, 0), (R, R, R), lambda n: c * e * (1 + .10 * noise(n * 3, 1, 3))[:, None], 5, .004, M, seed=3, mat='glow'); q = np.random.RandomState(4)
    for i, (la, lo, k) in enumerate(((35, 20, .15), (-10, -35, .19), (12, 42, .11), (-38, 12, .15), (50, -30, .10), (2, 3, .09), (-25, 55, .10), (20, -60, .13))):
        for j, (d, g) in enumerate(((1.0, 1.18), (.82, .62))): n = props8_on(la, lo); u = unit(np.cross((0, 0, 1), n)); m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = u, np.cross(n, u), n, n * R * (.985 + .004 * j); F.blob((0, 0, 0), (R * k * d, R * k * d, R * .035), tuple(c * e * g), 3, .02, M @ m, seed=i, mat='glow')
def glassmat():
    """cheap window glass: see-through, a little mirror"""
    m = bpy.data.materials.get(GLASS)
    if m: return m
    m = bpy.data.materials.new(GLASS); m.use_fake_user = True; m.use_nodes = True; N, L_ = m.node_tree.nodes, m.node_tree.links; N.remove(N['Principled BSDF']); t = N.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (.86, .95, .97, 1); g = N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .02; x = N.new('ShaderNodeMixShader'); x.inputs[0].default_value = .05; L_.new(t.outputs[0], x.inputs[1]); L_.new(g.outputs[0], x.inputs[2]); L_.new(x.outputs[0], N['Material Output'].inputs[0]); return m
def pane(x0, x1, y, z0, z1):
    me = bpy.data.meshes.new('pane'); me.from_pydata([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [], [(0, 1, 2, 3)]); me.materials.append(glassmat()); o = bpy.data.objects.new('pane', me); bpy.context.scene.collection.objects.link(o); o.visible_shadow = False
def smear(bars, y):
    """thin half see-through marks on a pane at depth y: (x cm, half width cm, top m, bottom m)"""
    m = bpy.data.materials.get('r1_smear')
    if not m: m = bpy.data.materials.new('r1_smear'); m.use_fake_user = True; m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (.95, .97, 1, 1); p.inputs['Alpha'].default_value = .45
    V, T_ = [], []
    for x, w, a, b in bars:
        if a - b > .02: n = len(V); x, w = x / 100, w / 100; V += [(x - w * .3, y, a), (x + w * .3, y, a), (x + w, y, b), (x - w, y, b)]; T_.append((n, n + 1, n + 2, n + 3))
    if V: me = bpy.data.meshes.new('smear'); me.from_pydata(V, [], T_); me.materials.append(m); o = bpy.data.objects.new('smear', me); bpy.context.scene.collection.objects.link(o); o.visible_shadow = False
