"""Quarter-3 props + helpers (shots 11-14, the night the furnace dies).   import kit_q3 as K
- hold(obj, c, side, grip, rot): put a prop in a Blocky's hand (parented to the elbow empty, at the fist).
- flashlight(c, side): torch in the fist + a spot light shining out of it (beam follows the forearm).
- BoilerLights(H): every light/glow of W.boiler_room as one dial: key(f, k) with k=1 roaring .. 0 dead (dim blue, readable).
- hollow_chute(H): replaces the solid chute box by a hollow duct with a real hatch opening, so a camera / Louis fit inside.
- wake_fade(f0, f1), ocean_slow(...), smoke_stop(...), ease_spin(...): the ship losing way (shot 12).
"""
import bpy, bmesh, math, random, os, sys
from mathutils import Vector, Euler, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import toolkit as T, blocky as B

rad = math.radians
M = B.mat

# ------------------------------------------------------------------------------------------ props in hands
def hold(obj, c, side='R', grip=(0, 0, 0), rot=(0, 0, 0)):
    """Parent obj to c's forearm so its origin sits in the fist (+grip, in forearm space: -Z = towards the fingers)."""
    obj.parent = c.el[side]; obj.matrix_parent_inverse = Matrix.Identity(4)
    obj.location = Vector((0, 0, -0.86 * c.U)) + Vector(grip); obj.rotation_euler = Euler(rot)
    return obj

def held_shovel(c, name, side='R', along=0.95, tilt=(-35, 0, 0)):
    """A W.shovel gripped `along` metres up its handle from the blade; handle tilted from the forearm (degrees)."""
    sh = W.shovel(name)
    e = Euler([rad(a) for a in tilt]); d = e.to_matrix() @ Vector((0, 0, 1))       # handle direction in forearm space
    hold(sh, c, side, grip=tuple(-d * along), rot=e)
    return sh

def flashlight(c, side='L', energy=60.0, spot_deg=34, name='Torch'):
    """Torch: body along the forearm out of the fist, lens glow + spot light shining forward (forearm -Z)."""
    root = B.empty(name, (0, 0, 0)); hold(root, c, side, grip=(0, 0, 0))
    U = c.U
    T.cyl(name + '_body', 0.07, 0.07, 0.32, (0, 0, -0.06), M('TorchBody', '#2a2d33', rough=0.4, metal=0.6), seg=12).parent = root
    T.cyl(name + '_head', 0.1, 0.075, 0.12, (0, 0, -0.26), M('TorchHead', '#c9ccd2', rough=0.3, metal=0.8), seg=14).parent = root
    lens = T.cyl(name + '_lens', 0.085, 0.085, 0.02, (0, 0, -0.325), B.glow('TorchLens', '#fff3c8', 25.0), seg=14); lens.parent = root
    sl = bpy.data.lights.new(name + '_spot', 'SPOT'); sl.energy = energy; sl.spot_size = rad(spot_deg); sl.spot_blend = 0.35
    sl.color = (1.0, 0.95, 0.8); sl.shadow_soft_size = 0.05
    so = bpy.data.objects.new(name + '_spot', sl); T.link(so); so.parent = root; so.location = (0, 0, -0.36)   # spot shines along local -Z
    return dict(root=root, spot=so, lens=lens)

# ------------------------------------------------------------------------------------------ boiler-room light dial
class BoilerLights:
    """All the room's lights on one dial: key(f, k) — k 1 = roaring fire (W.boiler_room(lit=True) values), 0 = furnace dead:
    dim cool-blue room (bulbs low, blue moon fill) that stays readable."""
    def __init__(self, H, cool=True):
        self.H = H; s = bpy.context.scene
        self.fire = H['fire'].data; self.flames = H['flames']
        self.mfire = B._M.get('Fire'); self.mhot = B._M.get('FireHot')
        self.bulbs = [bpy.data.objects[f'BulbL{i}'].data for i in range(3)]
        self.bulbglow = B._M.get('BulbGlow')
        self.fill = bpy.data.objects['BoilerFill'].data
        self.bg = s.world.node_tree.nodes['Background']
        self.base_fz = [fl.scale.z for fl in self.flames]
        # cool moonlight fill (night through vents), comes up as the fire dies
        ml = bpy.data.lights.new('MoonFill', 'AREA'); ml.size = 10; ml.color = (0.45, 0.58, 1.0); ml.energy = 0
        mo = bpy.data.objects.new('MoonFill', ml); T.link(mo); mo.location = (-4, -7.5, 7.8); T.aim(mo, Vector((0, 2, 0.8)))
        self.moon = ml

    @staticmethod
    def _k(sock_owner, path, v, f):
        setattr(sock_owner, path, v); sock_owner.keyframe_insert(path, frame=f)

    def key(self, f, k, flame=None, bulbs=None):
        """k: fire level 0..1 (flame: flame height multiplier, default k; bulbs: bulb level, default 0.2+0.8k)."""
        flame = k if flame is None else flame; bl = (0.18 + 0.82 * k) if bulbs is None else bulbs
        self._k(self.fire, 'energy', 2600 * k, f)
        for m, s in ((self.mfire, 9.0), (self.mhot, 12.0)):
            if m is None: continue
            e = m.node_tree.nodes['Emission'].inputs['Strength']; e.default_value = max(0.0, s * T.gain() * (0.03 + 0.97 * k) if k > 0.001 else 0.02 * T.gain())
            e.keyframe_insert('default_value', frame=f)
        for fl, z0 in zip(self.flames, self.base_fz):
            sc = max(0.001, flame); fl.scale = (max(0.001, 0.4 + 0.6 * sc) if flame > 0.001 else 0.001, max(0.001, 0.4 + 0.6 * sc) if flame > 0.001 else 0.001, z0 * sc)
            fl.keyframe_insert('scale', frame=f)
        for b in self.bulbs: self._k(b, 'energy', 320 * bl, f)
        if self.bulbglow:
            e = self.bulbglow.node_tree.nodes['Emission'].inputs['Strength']; e.default_value = 6.0 * T.gain() * max(0.12, bl); e.keyframe_insert('default_value', frame=f)
        self._k(self.fill, 'energy', 450 + 1750 * k, f)
        col = Vector((1.0, 0.72, 0.48)).lerp(Vector((0.55, 0.62, 0.95)), 1 - k); self.fill.color = col; self.fill.keyframe_insert('color', frame=f)
        self._k(self.moon, 'energy', 420 * (1 - k), f)
        c = Vector(B.lin('#3a2316')).lerp(Vector(B.lin('#141c33')), 1 - k)
        self.bg.inputs[0].default_value = (*c, 1); self.bg.inputs[0].keyframe_insert('default_value', frame=f)
        self.bg.inputs[1].default_value = 0.6 - 0.25 * (1 - k); self.bg.inputs[1].keyframe_insert('default_value', frame=f)

# ------------------------------------------------------------------------------------------ hollow chute
def hollow_chute(H, wall=0.08):
    """The W.boiler_room chute is a solid box. Hide it (and the painted hatch hole) and build a hollow steel duct on the same
    axis with a real square opening behind the hatch. Returns a frame helper: P(t, x=0, z=0) = world point at fraction t
    along the axis (0 = top A at the ceiling, 1 = bottom at the furnace) offset across (x) and up from the axis (z, duct space)."""
    A, Bc = H['chute_axis']; ax = Bc - A; Lc = ax.length; ang = math.atan2(ax.z, ax.y)
    for n in ['ChuteSlope', 'HatchHole'] + [f'ChuteBand{k}' for k in range(1, 6)]:    # bands are solid blocks: they'd wall off the inside
        o = bpy.data.objects.get(n)
        if o: o.hide_render = True; o.hide_viewport = True
    duct = B.empty('Duct', (A + Bc) / 2, H['chute'], (ang, 0, 0))
    Mo = M('ChuteSteel', '#59514a', rough=0.5, metal=0.5); Mi = M('DuctInside', '#4a3f38', rough=0.65, metal=0.35)
    hw = 0.95; ht = 0.74 * Lc - Lc / 2; hs = 0.65                                   # hatch: local y centre, half size
    def wb(nm, size, loc, m=Mi):
        T.box(nm, size, loc, m).parent = duct
    wb('DuctFloor', (2 * hw, Lc, wall), (0, 0, -hw + wall / 2))
    wb('DuctRoof', (2 * hw, Lc, wall), (0, 0, hw - wall / 2))
    wb('DuctRight', (wall, Lc, 2 * hw), (hw - wall / 2, 0, 0))
    # left (-X, room side) wall with the hatch hole: 4 pieces around the opening
    y0, y1 = -Lc / 2, Lc / 2
    wb('DuctL_a', (wall, (ht - hs) - y0, 2 * hw), (-hw + wall / 2, (y0 + ht - hs) / 2, 0))
    wb('DuctL_b', (wall, y1 - (ht + hs), 2 * hw), (-hw + wall / 2, (ht + hs + y1) / 2, 0))
    wb('DuctL_c', (wall, 2 * hs, hw - hs), (-hw + wall / 2, ht, (hs + hw) / 2))
    wb('DuctL_d', (wall, 2 * hs, hw - hs), (-hw + wall / 2, ht, -(hs + hw) / 2))
    for k in range(1, 6):          # the outer riveted bands again, as hollow rings (4 strips each)
        y = -Lc / 2 + k * Lc / 6
        if abs(y - ht) < hs + 0.15: continue
        for nm, size, loc in (('t', (2 * hw + 0.1, 0.18, 0.05), (0, y, hw + 0.025)), ('b', (2 * hw + 0.1, 0.18, 0.05), (0, y, -hw - 0.025)),
                              ('l', (0.05, 0.18, 2 * hw + 0.1), (-hw - 0.025, y, 0)), ('r', (0.05, 0.18, 2 * hw + 0.1), (hw + 0.025, y, 0))):
            wb(f'DuctBand{k}{nm}', size, loc, M('Rivet', '#4a2a1f'))
    # end cap at the top (coal comes from above, it is blocked further up)
    wb('DuctCap', (2 * hw, wall, 2 * hw), (0, -Lc / 2 + wall / 2, 0), Mo)
    # inner rivet ribs every ~1.4 m (give the crawl a sense of speed / depth)
    n = int(Lc / 1.4)
    for k in range(1, n):
        y = -Lc / 2 + k * Lc / n
        if abs(y - ht) < hs + 0.1: continue
        wb(f'DuctRibF{k}', (2 * hw - 0.1, 0.1, 0.06), (0, y, -hw + wall + 0.03), M('Rivet', '#4a2a1f'))
        wb(f'DuctRibR{k}', (0.06, 0.1, 2 * hw - 0.1), (hw - wall - 0.03, y, 0), M('Rivet', '#4a2a1f'))
        wb(f'DuctRibT{k}', (2 * hw - 0.1, 0.1, 0.06), (0, y, hw - wall - 0.03), M('Rivet', '#4a2a1f'))
    # coal grit on the floor
    r = random.Random(3)
    for i in range(26):
        y = r.uniform(-Lc / 2 + 0.3, Lc / 2 - 0.3); x = r.uniform(-0.75, 0.75)
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r.uniform(0.06, 0.13))
        o = T.mesh_obj(f'DuctCoal{i}', bm, M('CoalLump', '#1c1b1d', rough=0.85)); o.parent = duct
        o.location = (x, y, -hw + wall + 0.05); o.rotation_euler = (r.random() * 3, r.random() * 3, r.random() * 3)
    bpy.context.view_layer.update()
    mw = duct.matrix_world.copy()
    def P(t, x=0.0, z=0.0):
        return mw @ Vector((x, -Lc / 2 + t * Lc, z))
    return dict(duct=duct, P=P, ang=ang, L=Lc, hw=hw, floor=-hw + wall, hatch_t=0.74)

# ------------------------------------------------------------------------------------------ the ship losing way (shot 12)
def wake_fade(f_on, f_off, k_on=1.15, k_off=0.0):
    """Key the painted wake of W.sea_mat away (its 'shape x 1.15' node)."""
    m = B._M.get('Sea')
    if not m: return None
    for n in m.node_tree.nodes:
        if n.type == 'MATH' and n.operation == 'MULTIPLY' and abs(n.inputs[1].default_value - 1.15) < 1e-6:
            s = n.inputs[1]; s.default_value = k_on; s.keyframe_insert('default_value', frame=f_on)
            s.default_value = k_off; s.keyframe_insert('default_value', frame=f_off); return n
    return None

def ocean_slow(oc, f0, f_stop, f1, v0=1.2, v1=0.08, step=2):
    """Water flow (m per frame towards -Y) easing from v0 down to v1 by f_stop (the ship loses way), dense keys."""
    y = oc.location.y; f = f0; pos = y
    while f <= f1:
        oc.location.y = pos; oc.keyframe_insert('location', index=1, frame=f)
        t = min(1.0, (f - f0) / max(1, f_stop - f0)); v = v0 + (v1 - v0) * (1 - (1 - t) ** 2)
        pos -= v * step; f += step

def ease_spin(objs, f0, f_stop, f1, w0=0.02, step=2, axis=0):
    """Paddle wheels: w0 turns/frame at f0, easing to a dead stop at f_stop (tiny settle back after)."""
    for o in objs:
        a = 0.0; f = f0
        while f <= f1:
            o.rotation_euler[axis] = a; o.keyframe_insert('rotation_euler', index=axis, frame=f)
            t = min(1.0, (f - f0) / max(1, f_stop - f0)); w = w0 * (1 - t) ** 1.6
            a += w * 2 * math.pi * step; f += step

def smoke_stop(name, base, f0, f_cut, f1, n=6, rise=46.0, size=7.0, rgb='#8d93a3', seed=1):
    """Smoke column that is cut off at f_cut: the last puffs lift off the stack, drift and thin out to nothing."""
    r = random.Random(seed); Ms = M(f'Smoke{rgb}', rgb, rough=1.0, haze=True); out = []
    for i in range(n):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        o = T.mesh_obj(f'{name}_{i}', bm, Ms); o.visible_shadow = False
        t0 = i / n; jx = r.uniform(-2, 2)
        for f, dt, shrink in ((f0, 0.0, 1.0), (f_cut, 0.22, 0.9), (f1, 0.42, 0.0)):
            t = t0 + dt
            o.location = (base[0] + jx, base[1] - 1.4 * t * rise, base[2] + t * rise)
            s = size * (0.5 + 1.6 * t) * max(0.001, shrink if f == f1 else shrink * (1 - 0.3 * t)); o.scale = (s, s, s * 0.8)
            o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
        out.append(o)
    return out

def grip(sh, c, f, tilt=(-30, 0, 0), along=0.95):
    """Key how a held_shovel sits in the fist at frame f (re-angle per pose: tilt in forearm space, degrees)."""
    e = Euler([rad(a) for a in tilt]); d = e.to_matrix() @ Vector((0, 0, 1))
    sh.location = Vector((0, 0, -0.86 * c.U)) - d * along; sh.rotation_euler = e
    sh.keyframe_insert('location', frame=f); sh.keyframe_insert('rotation_euler', frame=f)

def open_wheel_housings(side=1, r=24.5, n=9):
    """W.ship_city's paddle-wheel housings are solid discs that hide the paddles. For close shots of a wheel: hide the
    housings on one side and put an open arched fender (red rim, white cover) over each wheel so the paddles show turning."""
    Mw = M('HullWhite', '#f1efe8', rough=0.5); Mr = M('HullRed', '#b83a33', rough=0.5)
    for j, y in enumerate((-95, -25)):
        o = bpy.data.objects.get(f'wheelbox{side}_{j}')
        if o: o.hide_render = True; o.hide_viewport = True
        for i in range(n):
            a = math.radians(12 + i * (156 / (n - 1))); seglen = 2 * r * math.sin(math.radians(156 / (n - 1)) / 2) + 0.6
            c = Vector((side * 63, y + math.cos(a) * r, 14 + math.sin(a) * r))
            T.box(f'Fender{side}_{j}_{i}', (7.6, seglen, 1.0), c, Mw, rot=(a - math.pi / 2, 0, 0))
            T.box(f'FenderRim{side}_{j}_{i}', (0.6, seglen, 2.4), c + Vector((side * 3.9, 0, 0)) - Vector((0, math.cos(a), math.sin(a))) * 0.7, Mr, rot=(a - math.pi / 2, 0, 0))
        e = bpy.data.objects.get(f'wheel{side}_{j}')
        if e:     # white spokes on the outer face of the red wheel disc, so the turning (and stopping) reads
            for k in range(4):
                sp = T.box(f'Spoke{side}_{j}_{k}', (0.5, 1.8, 40), (side * 2.6, 0, 0), Mw, rot=(k * math.pi / 4, 0, 0)); sp.parent = e
        T.cyl(f'Hub{side}_{j}', 3.2, 3.2, 8.4, (side * 63, y, 14), M('DarkSteel', '#3a3d44', rough=0.5, metal=0.3), seg=12, rot=(0, math.radians(90), 0))

def beam_cone(torch, length=3.2, radius=0.75, strength=0.35, name='TorchBeam'):
    """Fake visible light beam (additive, camera-only, fades along its length) out of a flashlight() torch."""
    m = bpy.data.materials.new(name + 'M'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial'); tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ')
    L.new(tc.outputs['Generated'], sep.inputs[0])
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; L.new(sep.outputs['Z'], mul.inputs[0]); L.new(lw.outputs['Facing'], mul.inputs[1])
    inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; L.new(lw.outputs['Facing'], inv.inputs[1])
    mul2 = N.new('ShaderNodeMath'); mul2.operation = 'MULTIPLY'; L.new(sep.outputs['Z'], mul2.inputs[0]); L.new(inv.outputs[0], mul2.inputs[1])
    e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (1.0, 0.93, 0.75, 1)
    st = N.new('ShaderNodeMath'); st.operation = 'MULTIPLY'; L.new(mul2.outputs[0], st.inputs[0]); st.inputs[1].default_value = strength * T.gain()
    L.new(st.outputs[0], e.inputs['Strength'])
    tr = N.new('ShaderNodeBsdfTransparent'); add = N.new('ShaderNodeAddShader')
    L.new(tr.outputs[0], add.inputs[0]); L.new(e.outputs[0], add.inputs[1]); L.new(add.outputs[0], out.inputs['Surface'])
    # cone: narrow end at the lens (Generated Z = 1 there -> brightest), wide end far away (Z = 0 -> faded)
    o = T.cyl(name, radius, 0.08, length, (0, 0, -0.36 - length / 2), m, seg=20)
    o.parent = torch['root']; T.camera_only(o); o.visible_shadow = False
    for p in o.data.polygons: p.use_smooth = True
    return o
