"""Quarter-4 builders (shots 10-12): the payoff. Sun sprite, lens flares, the haze beam from the mirror, the golden patch
light on the square, the motor gear, LED blink, joke sunglasses, children, townspeople, dance / run / cheer poses,
camera rig with a moving target. Builds on lib.py (never edits it)."""
import bpy, bmesh, math, random
from mathutils import Vector
import lib as L

rad = math.radians
SUN_ELEV, SUN_AZIM = 34.0, 0.0
GOLD = (1.0, 0.6, 0.22)


def threads1(s):
    s.render.threads_mode = 'FIXED'; s.render.threads = 1


def world_base(sun_energy=5.0, village=True, town=True, forest=True, ledge=True):
    """The shared world exactly as shot01 builds it."""
    L.sky(elev=SUN_ELEV, azim=SUN_AZIM, strength=0.45)
    sunl = L.sun(elev=SUN_ELEV, azim=SUN_AZIM, energy=sun_energy, color=(1.0, 0.86, 0.68))
    ter = L.terrain(); L.peaks()
    if village: L.village(); face_square()
    if town: L.sunny_town()
    L.village_shadow(sunl)
    if ledge: L.ledge()
    if forest: L.forest(ter, keep_out=[(L.VILLAGE_C, 175), (L.TOWN_C, 120), (L.LEDGE, 26)])
    return sunl, ter


def sun_dir():
    """Unit vector from the scene towards the sun."""
    e, a = rad(SUN_ELEV), rad(SUN_AZIM)
    return Vector((math.sin(a) * math.cos(e) * -1 * 0, -math.cos(e), math.sin(e))).normalized()


def camera_only(o):
    for a in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_volume_scatter', 'visible_shadow'):
        setattr(o, a, False)
    return o


# ---------------------------------------------------------------- glow sprites
def flare_mat(name, rgb, strength=6.0, star=0.6, core_pow=3.0):
    """Radial soft glow with a 4-point star, on a 2x2 plane (object coords -1..1). Transparent elsewhere.
    Its 'Strength' input (node 'E') and 'Fac' multiplier (node 'AMT') can be keyframed."""
    m, nt = L._nt(name); nt.nodes.clear(); N, Ln = nt.nodes, nt.links
    out = N.new('ShaderNodeOutputMaterial'); tc = N.new('ShaderNodeTexCoord')
    sep = N.new('ShaderNodeSeparateXYZ'); Ln.new(tc.outputs['Object'], sep.inputs[0])
    ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; Ln.new(tc.outputs['Object'], ln.inputs[0])
    inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; Ln.new(ln.outputs['Value'], inv.inputs[1]); inv.use_clamp = True
    core = N.new('ShaderNodeMath'); core.operation = 'POWER'; Ln.new(inv.outputs[0], core.inputs[0]); core.inputs[1].default_value = core_pow
    # star: thin cross |x*y| small
    ax = N.new('ShaderNodeMath'); ax.operation = 'MULTIPLY'; Ln.new(sep.outputs['X'], ax.inputs[0]); Ln.new(sep.outputs['Y'], ax.inputs[1])
    ab = N.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; Ln.new(ax.outputs[0], ab.inputs[0])
    st = N.new('ShaderNodeMath'); st.operation = 'MULTIPLY_ADD'; Ln.new(ab.outputs[0], st.inputs[0]); st.inputs[1].default_value = -60.0; st.inputs[2].default_value = 1.0; st.use_clamp = True
    st2 = N.new('ShaderNodeMath'); st2.operation = 'MULTIPLY'; Ln.new(st.outputs[0], st2.inputs[0]); Ln.new(inv.outputs[0], st2.inputs[1])
    st3 = N.new('ShaderNodeMath'); st3.operation = 'MULTIPLY'; Ln.new(st2.outputs[0], st3.inputs[0]); st3.inputs[1].default_value = star
    add = N.new('ShaderNodeMath'); add.operation = 'ADD'; add.use_clamp = True; Ln.new(core.outputs[0], add.inputs[0]); Ln.new(st3.outputs[0], add.inputs[1])
    amt = N.new('ShaderNodeMath'); amt.name = 'AMT'; amt.operation = 'MULTIPLY'; amt.use_clamp = True; Ln.new(add.outputs[0], amt.inputs[0]); amt.inputs[1].default_value = 1.0
    e = N.new('ShaderNodeEmission'); e.name = 'E'; e.inputs['Color'].default_value = (*rgb, 1); e.inputs['Strength'].default_value = strength * L.gain()
    t = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    Ln.new(amt.outputs[0], mx.inputs['Fac']); Ln.new(t.outputs[0], mx.inputs[1]); Ln.new(e.outputs[0], mx.inputs[2]); Ln.new(mx.outputs[0], out.inputs['Surface'])
    return m


def flare(name, size, loc, rgb=(1.0, 0.92, 0.75), strength=6.0, star=0.6, cam=None, mat=None, core_pow=3.0):
    """Camera-facing glow sprite (plane of half-size `size`)."""
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1.0)
    o = L.mesh_obj(name, bm, mat or flare_mat(name + '_m', rgb, strength, star, core_pow)); o.location = loc; o.scale = (size,) * 3
    camera_only(o)
    if cam is not None:
        c = o.constraints.new('TRACK_TO'); c.target = cam; c.track_axis = 'TRACK_Z'; c.up_axis = 'UP_Y'
    return o


def sun_sprite(cam, dist=6000, radius=70, origin=None):
    """The visible sun disc + halo far along the sun direction (the sky's own disc is off). Camera-only."""
    o = Vector(origin or (L.LEDGE[0], L.LEDGE[1], L.ledge_z())) + sun_dir() * dist
    core = flare('SunCore', radius, o, (1.0, 0.95, 0.82), strength=40, star=0.0, cam=cam, core_pow=0.35)
    halo = flare('SunHalo', radius * 6, o + sun_dir() * 10, (1.0, 0.86, 0.6), strength=3.0, star=0.9, cam=cam, core_pow=4.0)
    return core, halo


# ---------------------------------------------------------------- the beam and the golden patch
def beam_mat(name='BeamHaze', rgb=GOLD, strength=1.6, alpha=0.4):
    """Soft shaft of light in winter haze for the beam ribbon (UV u across, v along): bell profile across, quick fade-in at
    the mirror, gentle fade-out at the ground, a little drifting haze noise. Node 'AMT' (multiply, input 1) keys it on/off."""
    m, nt = L._nt(name); nt.nodes.clear(); N, Ln = nt.nodes, nt.links
    out = N.new('ShaderNodeOutputMaterial')
    uv = N.new('ShaderNodeUVMap'); sep = N.new('ShaderNodeSeparateXYZ'); Ln.new(uv.outputs['UV'], sep.inputs[0])
    c = N.new('ShaderNodeMath'); c.operation = 'MULTIPLY_ADD'; Ln.new(sep.outputs['X'], c.inputs[0]); c.inputs[1].default_value = 2.0; c.inputs[2].default_value = -1.0
    ab = N.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; Ln.new(c.outputs[0], ab.inputs[0])
    inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; Ln.new(ab.outputs[0], inv.inputs[1]); inv.use_clamp = True
    prof = N.new('ShaderNodeMath'); prof.operation = 'POWER'; Ln.new(inv.outputs[0], prof.inputs[0]); prof.inputs[1].default_value = 1.25
    a1 = N.new('ShaderNodeMapRange'); Ln.new(sep.outputs['Y'], a1.inputs['Value']); a1.inputs['From Min'].default_value = 0.0; a1.inputs['From Max'].default_value = 0.04
    a2 = N.new('ShaderNodeMapRange'); Ln.new(sep.outputs['Y'], a2.inputs['Value']); a2.inputs['From Min'].default_value = 1.0; a2.inputs['From Max'].default_value = 0.8
    ln = N.new('ShaderNodeMath'); ln.operation = 'MULTIPLY'; Ln.new(a1.outputs['Result'], ln.inputs[0]); Ln.new(a2.outputs['Result'], ln.inputs[1])
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.03; nz.inputs['Detail'].default_value = 2.0
    Ln.new(tc.outputs['Object'], nz.inputs['Vector'])
    nmr = N.new('ShaderNodeMapRange'); Ln.new(nz.outputs['Fac'], nmr.inputs['Value']); nmr.inputs['To Min'].default_value = 0.7; nmr.inputs['To Max'].default_value = 1.2
    f1 = N.new('ShaderNodeMath'); f1.operation = 'MULTIPLY'; Ln.new(prof.outputs[0], f1.inputs[0]); Ln.new(ln.outputs[0], f1.inputs[1])
    f2 = N.new('ShaderNodeMath'); f2.operation = 'MULTIPLY'; Ln.new(f1.outputs[0], f2.inputs[0]); Ln.new(nmr.outputs['Result'], f2.inputs[1])
    f3 = N.new('ShaderNodeMath'); f3.operation = 'MULTIPLY'; Ln.new(f2.outputs[0], f3.inputs[0]); f3.inputs[1].default_value = alpha
    amt = N.new('ShaderNodeMath'); amt.name = 'AMT'; amt.operation = 'MULTIPLY'; amt.use_clamp = True; Ln.new(f3.outputs[0], amt.inputs[0]); amt.inputs[1].default_value = 1.0
    e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*rgb, 1); e.inputs['Strength'].default_value = strength * L.gain()
    t = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    Ln.new(amt.outputs[0], mx.inputs['Fac']); Ln.new(t.outputs[0], mx.inputs[1]); Ln.new(e.outputs[0], mx.inputs[2]); Ln.new(mx.outputs[0], out.inputs['Surface'])
    return m


def beam(start, end, w0=(4.0, 2.4), r1=24.0, name='Beam', mat=None, rows=24, cam=None):
    """The shaft of light from the mirror face to the ground patch: a soft ribbon along the beam axis that always turns its face
    to the camera (Locked Track on the axis), so it shows the cone's true width with a soft profile from any off-axis view.
    Origin at `start`, local +Z towards `end`: scale Z 0..1 grows it down the valley."""
    start, end = Vector(start), Vector(end); v = end - start
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap'); grid = []
    for j in range(rows + 1):
        s_ = j / rows; w = w0[0] + (r1 - w0[0]) * s_
        grid.append([bm.verts.new((-w, 0, s_ * v.length)), bm.verts.new((w, 0, s_ * v.length))])
    for j in range(rows):
        f = bm.faces.new((grid[j][0], grid[j][1], grid[j + 1][1], grid[j + 1][0]))
        for lp, uvv in zip(f.loops, [(0, j / rows), (1, j / rows), (1, (j + 1) / rows), (0, (j + 1) / rows)]): lp[uvl].uv = uvv
    o = L.mesh_obj(name, bm, mat or beam_mat()); o.location = start
    o.rotation_euler = v.normalized().to_track_quat('Z', 'Y').to_euler()
    camera_only(o)
    if cam is not None: face_cam(o, cam)
    return o


def face_cam(o, cam):
    c = o.constraints.new('LOCKED_TRACK'); c.target = cam; c.track_axis = 'TRACK_NEGATIVE_Y'; c.lock_axis = 'LOCK_Z'
    return c


def patch_light(target=None, elev=62.0, towards=None, dist=95.0, radius=27.0, irr=5.2, rgb=GOLD, blend=0.45):
    """The golden patch of reflected sun on the square: a soft spot from the mirror's side, placed below the shadow plane.
    irr = target irradiance (W/m^2, the sun lamp is 5)."""
    tgt = Vector(target or (L.VILLAGE_C[0], L.VILLAGE_C[1], L.height(*L.VILLAGE_C)))
    mir = Vector(towards or (L.LEDGE[0], L.MIRROR_Y, L.ledge_z()))
    h = Vector((mir.x - tgt.x, mir.y - tgt.y, 0)).normalized()
    d = (h * math.cos(rad(elev)) + Vector((0, 0, math.sin(rad(elev))))).normalized()
    li = bpy.data.lights.new('Patch', 'SPOT'); li.energy = irr * 4 * math.pi * dist * dist; li.color = rgb
    li.spot_size = 2 * math.atan(radius * math.sin(rad(elev)) / dist) + 0.0; li.spot_blend = blend; li.shadow_soft_size = 1.5
    o = bpy.data.objects.new('Patch', li); L.link(o); o.location = tgt + d * dist; L.aim(o, tgt)
    return o


def gold_film(radius=(25.0, 28.0), centre=None, albedo=(1.0, 0.66, 0.26), fac=0.72, name='GoldFilm'):
    """A soft golden film on the square under the patch: filters the cold sky light out of the lit cobbles so the patch reads
    gold, not pale pink-white. Elliptic soft disc 2 cm above the cobbles; no shadows. Node 'AMT' keys it with the light."""
    c = Vector(centre or (L.VILLAGE_C[0], L.VILLAGE_C[1], 0)); c.z = L.height(*L.VILLAGE_C) + 0.05 + 0.2 + 0.02
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=64, radius=1.0)
    o = L.mesh_obj(name, bm); o.location = c; o.scale = (radius[0], radius[1], 1)
    m, nt = L._nt(name + '_m'); nt.nodes.clear(); N, Ln = nt.nodes, nt.links
    out = N.new('ShaderNodeOutputMaterial'); tc = N.new('ShaderNodeTexCoord')
    ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; Ln.new(tc.outputs['Object'], ln.inputs[0])
    mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; Ln.new(ln.outputs['Value'], mr.inputs['Value'])
    mr.inputs['From Min'].default_value = 1.0; mr.inputs['From Max'].default_value = 0.55
    f = N.new('ShaderNodeMath'); f.operation = 'MULTIPLY'; Ln.new(mr.outputs['Result'], f.inputs[0]); f.inputs[1].default_value = fac
    amt = N.new('ShaderNodeMath'); amt.name = 'AMT'; amt.operation = 'MULTIPLY'; amt.use_clamp = True; Ln.new(f.outputs[0], amt.inputs[0]); amt.inputs[1].default_value = 1.0
    d = N.new('ShaderNodeBsdfDiffuse'); d.inputs['Color'].default_value = (*albedo, 1)
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    Ln.new(amt.outputs[0], mx.inputs['Fac']); Ln.new(tr.outputs[0], mx.inputs[1]); Ln.new(d.outputs[0], mx.inputs[2]); Ln.new(mx.outputs[0], out.inputs['Surface'])
    o.data.materials.append(m); o.visible_shadow = False
    return o


# ---------------------------------------------------------------- mirror machinery
def motor_gear(mroot):
    """A toothed gear on the motor's outer face (spins about the axle axis = root local X)."""
    m = L.pbr('gear_steel', rgb=(0.62, 0.64, 0.68), rough=0.35, metal=1.0)
    g = L.cyl('motor_gear', 0.3, 0.3, 0.08, (0, 0, 0), m, seg=24, rot=(0, rad(90), 0))
    holder = bpy.data.objects.new('gear_holder', None); L.link(holder); holder.parent = mroot
    holder.location = (2.29, 0.25, L.PIVOT_H)
    g.parent = holder; g.location = (0, 0, 0)
    for k in range(12):
        a = k / 12 * math.tau
        t = L.box(f'gear_tooth{k}', (0.08, 0.09, 0.09), (0, math.cos(a) * 0.33, math.sin(a) * 0.33), m); t.parent = holder
        t.rotation_euler = (a, 0, 0)
    sp = L.cyl('gear_spoke', 0.05, 0.05, 0.62, (0.045, 0, 0), L.pbr('gear_dark', rgb=(0.15, 0.15, 0.17), rough=0.5), seg=8, rot=(rad(90), 0, 0))
    sp.parent = holder
    return holder


def led_keys(frames, period=6, on=10.0, off=0.6):
    """Blink the control box LED (green) every `period` frames."""
    m = bpy.data.materials.get('led_green')
    if not m: return
    e = m.node_tree.nodes['Emission'].inputs['Strength']
    for f in range(1, frames + 1, period // 2):
        e.default_value = (on if (f // (period // 2)) % 2 == 0 else off) * L.gain()
        e.keyframe_insert('default_value', frame=f)
    constant(m.node_tree)


def constant(idb):
    ad = getattr(idb, 'animation_data', None)
    if not ad or not ad.action: return
    for fc in fcurves(ad.action):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'


def fcurves(action):
    out = []
    for layer in getattr(action, 'layers', []):
        for st in layer.strips:
            for cb in getattr(st, 'channelbags', []): out += list(cb.fcurves)
    return out or list(getattr(action, 'fcurves', []))


# ---------------------------------------------------------------- joke sunglasses
def sunglasses(name='shades', s=1.0):
    """Joke party sunglasses: oversized star-shaped black lenses in a chunky gold frame. Built round an empty at the bridge,
    lenses in the XZ plane facing -Y (on a Toon of height 1.95; scale s for other heads)."""
    root = bpy.data.objects.new(name, None); L.link(root)
    frame = L.toon('shades_frame', (1.0, 0.78, 0.12)); lens = L.pbr('shades_lens', rgb=(0.02, 0.02, 0.03), rough=0.05, metal=0.3)
    for sx in (1, -1):
        for part, rr, mat, dy in (('f', 0.105, frame, 0.0), ('l', 0.082, lens, -0.012)):
            bm = bmesh.new(); vs = []
            for k in range(10):
                a = k / 10 * math.tau + math.pi / 2; r = rr if k % 2 == 0 else rr * 0.55
                vs.append(bm.verts.new((math.cos(a) * r, 0, math.sin(a) * r)))
            c = bm.verts.new((0, 0, 0))
            for k in range(10): bm.faces.new((c, vs[k], vs[(k + 1) % 10]))
            bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.02 if part == 'f' else 0.012)
            o = L.mesh_obj(f'{name}_{part}{sx}', bm, mat); o.parent = root; o.location = (sx * 0.12 * s, dy, 0); o.scale = (s, s, s)
            if part == 'f': L.outline(o, 0.008 * s)
    L.tube(name + '_bridge', [(0.05 * s, -0.005, 0.02 * s), (0, -0.012, 0.035 * s), (-0.05 * s, -0.005, 0.02 * s)], 0.011 * s, frame, root)
    for sx in (1, -1):
        L.tube(f'{name}_temple{sx}', [(sx * 0.21 * s, 0.01, 0.02 * s), (sx * 0.37 * s, 0.18 * s, 0.02 * s), (sx * 0.405 * s, 0.37 * s, 0.0)], 0.009 * s, frame, root)
    return root


def glasses_on_face(t):
    """Bridge location (root space) for glasses worn over a Toon's eyes."""
    p = t.surf(0, 0.12, 0.0); return Vector((0, p.y - 0.03 * t.h / 1.95, p.z))


def glasses_on_head(t):
    """Pushed up onto the head, exactly where kit_q3.shades_on(..., 'head') puts them in shot 9 (use rotation HEAD_ROT)."""
    hat = '_hat' in ''.join(c.name for c in t.root.children_recursive)
    top = t.head_z + t.r * (1.02 if hat else 0.96)
    return Vector((0, -t.r * 0.42, top - t.r * 0.06))
HEAD_ROT = (rad(-38), 0, 0)


# ---------------------------------------------------------------- extra people
BRIGHT = [(0.15, 0.55, 0.85), (0.9, 0.3, 0.45), (0.35, 0.75, 0.35), (0.95, 0.75, 0.15), (0.55, 0.35, 0.8)]


def townsperson(i):
    """The same townspeople as shots 2-9 (kit_q2.townsperson)."""
    import kit_q2
    return kit_q2.townsperson(i)


def child(i):
    rnd = random.Random(i * 13 + 2)
    looks = [dict(hat=(0.85, 0.25, 0.2)), dict(scarf=(0.2, 0.5, 0.8)), dict(hat=(0.3, 0.6, 0.3)), dict(scarf=(0.85, 0.7, 0.2))]
    return L.Toon(f'child{i}', h=rnd.uniform(1.0, 1.15), body=L.VILLAGER_COATS[(i + 1) % len(L.VILLAGER_COATS)], **looks[i % len(looks)])


# ---------------------------------------------------------------- pose helpers (root space, front = -Y)
def _sh(t, sx):
    return Vector((sx * t.tw * 0.48, 0, t.torso_top - 0.035 * t.h))


def _hp(t, sx):
    return Vector((sx * t.tw * 0.2, 0, t.hip_z + 0.03))


def arm_up(t, sx, lift=1.0, fwd=0.0, out=1.0):
    """Arm raised: lift 0 = hanging, 1 = straight up and out (cheer)."""
    h = t.h; sh = _sh(t, sx)
    hang_e = sh + Vector((sx * 0.07 * h, 0, -0.14 * h)); hang_h = sh + Vector((sx * 0.1 * h, -0.02, -0.29 * h))
    up_e = sh + Vector((sx * 0.15 * h * out, -0.02 - fwd * 0.08 * h, 0.12 * h)); up_h = sh + Vector((sx * 0.2 * h * out, -0.04 - fwd * 0.16 * h, 0.31 * h))
    return (hang_e.lerp(up_e, lift), hang_h.lerp(up_h, lift))


def leg(t, sx, knee_up=0.0, fwd=0.0, foot_z=None):
    """knee_up 0 = standing, 1 = knee high (dance / run). fwd moves the foot forward (-Y) or back (+Y) in metres."""
    h = t.h; hp = _hp(t, sx)
    k = hp + Vector((sx * 0.012 * h, -0.16 * h * knee_up + fwd * 0.5, -t.hip_z / 2 + 0.12 * h * knee_up))
    f = Vector((hp.x + sx * 0.03 * h, fwd, 0.012 * h + 0.16 * h * knee_up))
    if foot_z is not None: f.z = foot_z
    return (k, f)


def pose_true(t, armL=None, armR=None, legL=None, legR=None):
    """Toon.pose with REAL elbows/knees: lib limbs are 3-point NURBS (a quadratic curve) that only bends towards the middle
    point, so a raised arm can sink into the head. Convert each joint E to the control point 2E - (P0 + P2)/2 so the limb
    passes exactly through it."""
    def conv(j, p0):
        if j is None: return None
        e, end = Vector(j[0]), Vector(j[1]); return (2 * e - 0.5 * (p0 + end), end)
    t.pose(armL=conv(armL, _sh(t, 1)), armR=conv(armR, _sh(t, -1)), legL=conv(legL, _hp(t, 1)), legR=conv(legR, _hp(t, -1)))
    return t


def stand(t):
    t.pose(); return t


def dance_keys(t, f0, f1, base, rot=0.0, step=3, phase=0, style=0, hop=0.06):
    """Happy dance: alternate knees, arms pumping up, little hops and a side sway. Keys every `step` frames."""
    k = phase
    for f in range(f0, f1 + 1, step):
        a = 1 if k % 2 == 0 else -1
        up = 0.08 if True else 0
        t.root.location = Vector(base) + Vector((0, 0, hop if k % 2 == 0 else 0.0))
        t.root.rotation_euler = (0, a * rad(6), rot + a * rad(10))
        if style == 0:   # both arms up, alternating
            pose_true(t, armL=arm_up(t, 1, 1.0 if a > 0 else 0.7), armR=arm_up(t, -1, 0.7 if a > 0 else 1.0),
                   legL=leg(t, 1, 0.75 if a > 0 else 0.0), legR=leg(t, -1, 0.0 if a > 0 else 0.75))
        elif style == 1:  # arm waving over head
            pose_true(t, armL=arm_up(t, 1, 1.0, out=0.4 if a > 0 else 1.3), armR=arm_up(t, -1, 0.35),
                   legL=leg(t, 1, 0.5 if a > 0 else 0.0), legR=leg(t, -1, 0.0 if a > 0 else 0.5))
        else:             # face up to the light, arms wide open
            pose_true(t, armL=arm_up(t, 1, 0.75, out=1.4), armR=arm_up(t, -1, 0.75, out=1.4),
                   legL=leg(t, 1, 0.3 if a > 0 else 0.0), legR=leg(t, -1, 0.0 if a > 0 else 0.3))
        t.key(f); k += 1
    return t


def run_keys(t, f0, f1, path, step=2, phase=0, closed=False):
    """Run along a path of ground points (x, y, z): legs and arms swing, body leans into the run and faces travel direction."""
    n = (f1 - f0) // step + 1; pts = [Vector(p) for p in path]
    if closed: pts = pts + [pts[0]]
    seglen = [(pts[i + 1] - pts[i]).length for i in range(len(pts) - 1)]; tot = sum(seglen)
    for j in range(n):
        f = f0 + j * step; u = (j / max(1, n - 1)) * tot; i = 0
        while i < len(seglen) - 1 and u > seglen[i]: u -= seglen[i]; i += 1
        a, b = pts[i], pts[i + 1]; p = a.lerp(b, min(1, u / max(1e-6, seglen[i])))
        d = (b - a).normalized(); rz = math.atan2(d.x, -d.y)
        s = 1 if (j + phase) % 2 == 0 else -1
        t.root.location = p + Vector((0, 0, 0.04 if s > 0 else 0.0)); t.root.rotation_euler = (rad(8), 0, rz)
        h = t.h
        pose_true(t, armL=(_sh(t, 1) + Vector((0.06 * h, 0.08 * h * s, -0.12 * h)), _sh(t, 1) + Vector((0.08 * h, -0.1 * h * s, -0.2 * h))),
               armR=(_sh(t, -1) + Vector((-0.06 * h, -0.08 * h * s, -0.12 * h)), _sh(t, -1) + Vector((-0.08 * h, 0.1 * h * s, -0.2 * h))),
               legL=leg(t, 1, 0.8 if s > 0 else 0.0, fwd=-0.12 * h if s > 0 else 0.1 * h),
               legR=leg(t, -1, 0.0 if s > 0 else 0.8, fwd=0.1 * h if s > 0 else -0.12 * h))
        t.key(f)
    return t


# ---------------------------------------------------------------- camera rig
def cam_rig(loc, look, lens=30, fstop=4.0, focus=None):
    """Camera with a Track-To target empty (animate both for smooth drone moves) and an autofocus empty."""
    cam = L.camera(loc, look, lens=lens, focus=1.0, fstop=fstop)
    tgt = bpy.data.objects.new('CamTarget', None); L.link(tgt); tgt.location = look
    c = cam.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    fo = bpy.data.objects.new('CamFocus', None); L.link(fo); fo.location = focus if focus is not None else look
    cam.data.dof.focus_object = fo
    return cam, tgt, fo


def cam_key(cam, tgt, f, loc, look, lens=None, fo=None, focus=None):
    cam.location = loc; cam.keyframe_insert('location', frame=f)
    tgt.location = look; tgt.keyframe_insert('location', frame=f)
    if lens is not None: cam.data.lens = lens; cam.data.keyframe_insert('lens', frame=f)
    if fo is not None and focus is not None: fo.location = focus; fo.keyframe_insert('location', frame=f)


def key_node(mat, node, inp, value, f):
    s = mat.node_tree.nodes[node].inputs[inp]; s.default_value = value; s.keyframe_insert('default_value', frame=f)


def smooth_all():
    """Bezier/auto easing on every action, including material and camera-data actions (lib.smooth_keys covers objects)."""
    L.smooth_keys()


def frame_for(mode, frames, b=None):
    return {'a': 1, 'b': b or (frames + 1) // 2, 'c': frames}[mode]


# ---------------------------------------------------------------- the square cast (same places in shots 11 and 12)
SQ = Vector((L.VILLAGE_C[0], L.VILLAGE_C[1], 0))
def sq_z(x=None, y=None):
    """Top of the cobbled square (lib.village: a 0.4 m slab centred 0.05 above the ground at the centre)."""
    return L.height(*L.VILLAGE_C) + 0.05 + 0.2

def at(dx, dy):
    return Vector((SQ.x + dx, SQ.y + dy, sq_z()))

# shot 9 (kit_q3) leaves the rival and his 5 townspeople in a line NE of the fountain, facing the mountain: keep them there
RIVAL_AT = (7.41, 12.01)                                        # where shot 9 left him; he turns SE (towards the light / camera)
RIVAL_ROT = rad(55)
VIEW_F, VIEW_R = Vector((-0.819, 0.574, 0)), Vector((0.574, 0.819, 0))   # shot-12 camera: looking NW (forward), screen right
MAYOR_AT, MAYOR_ROT = (6.72, 11.03), rad(47)                    # the mayor has walked over to stand at his right
TOWNS_AT = [(5.11, 15.7), (4.29, 17.14), (13.5, 9.9), (15.5, 9.2), (17.55, 8.5)]   # first two stepped behind him (in the shot-12 view)
KIDS_C = (1.15, 17.01)                                          # the children run round this dancer
DANCERS_AT = [KIDS_C, (3.27, 13.08), (-7.5, 13.5), (-0.04, 13.57), (0.94, 20.21), (-2.22, 15.7), (-2.13, 19.31), (-5.54, 16.19),
              (-4.02, 21.85), (-6.84, 19.55), (12.4, 19.0), (15.0, 15.6)]           # in the shot-12 view, all inside the square
def kid_path(i):
    """Children run round the fountain inside the bright patch."""
    r = 1.6 + i * 0.4; a0 = -1.2 + i * 2.1
    return [at(KIDS_C[0] + math.cos(a0 + k * 0.34) * r, KIDS_C[1] + math.sin(a0 + k * 0.34) * r) for k in range(12)]

def square_cast(n_dancers=12, n_kids=3, n_towns=5):
    cast = dict(rival=L.rival(), mayor=L.mayor(), dancers=[L.villager(i) for i in range(n_dancers)],
                kids=[child(i) for i in range(n_kids)], towns=[townsperson(i) for i in range(n_towns)])
    cast['rival'].place(at(*RIVAL_AT), RIVAL_ROT); cast['mayor'].place(at(*MAYOR_AT), MAYOR_ROT)
    for i, (t, p) in enumerate(zip(cast['dancers'], DANCERS_AT)): t.place(at(*p), rad(40 + (i * 37) % 70 - 35))   # roughly towards the light / camera
    for k, (t, p) in enumerate(zip(cast['towns'], TOWNS_AT)): t.place(at(*p), rad((-1) ** (k + 1) * 6))
    cast['town_shades'] = []
    for k, t in enumerate(cast['towns'] + [cast['rival']]):   # shot 9 continuity: joke shades pushed up on their heads
        g = sunglasses(f'{t.name}_shades', s=t.h / 1.95); g.parent = t.root; g.location = glasses_on_head(t); g.rotation_euler = HEAD_ROT
        cast['town_shades'].append(g)
    cast['rival_shades'] = cast['town_shades'].pop()
    return cast

def arms_folded(t):
    h = t.h; sh = {sx: _sh(t, sx) for sx in (1, -1)}
    return dict(armL=(sh[1] + Vector((0.07 * h, -0.12 * h, -0.13 * h)), Vector((-t.tw * 0.22, -t.td * 0.72, t.torso_top - 0.15 * h))),
                armR=(sh[-1] + Vector((-0.07 * h, -0.12 * h, -0.13 * h)), Vector((t.tw * 0.22, -t.td * 0.76, t.torso_top - 0.12 * h))))

def shade_eyes(t, sx=-1):
    """One forearm flat over the brows like a visor (real joints: use with pose_true)."""
    h = t.h; sh = _sh(t, sx)
    return (Vector((sx * (t.r + 0.17 * h), -0.16 * h, t.head_z + 0.08 * h)), Vector((sx * 0.01 * h, -t.r * 1.22, t.head_z + t.r * 0.55)))


def face_square():
    """Same fix as kit_q3.face_square (lib.village turns house fronts away from the square): turn each house by pi in place."""
    n = 0
    for o in bpy.data.objects:
        if o.type == 'EMPTY' and o.parent is None and o.name.startswith('house') and o.name[5:].isdigit():
            o.rotation_euler.z += math.pi; n += 1
    return n
