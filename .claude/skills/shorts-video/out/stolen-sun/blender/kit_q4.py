"""Helpers of quarter 4 (shots 12-15) of 'Stolen Sun'.   import kit_q4 as Q
moon(loc, R, cam)  the full Moon that hangs where the Sun was (shot 15)
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Euler, noise
import world as W
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
rad = math.radians; M = B.mat

# ==================================================================================== MOON (shot 15)
def moon(loc, R, cam_loc, halo=3.4):
    """Cream full moon with soft real craters (vertex colours + relief), a cool halo turned to cam_loc. Same size and place as W.sun."""
    e = B.empty('TheMoon', loc); r = random.Random(12); cr = []
    f0 = (Vector(cam_loc) - Vector(loc)).normalized()
    for k in range(260):
        d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(); a = r.choice((.07, .09, .11, .15, .20, .27))
        if all(d.angle(q) > (a + b) * 1.12 for q, b in cr) and len(cr) < 46: cr.append((d, a))
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=6, radius=1.0); cl = bm.verts.layers.float_color.new('Col'); A_, B_, C_ = (Vector(B.lin(c)) for c in ('#fff4d2', '#dcc8a6', '#c0ab8c'))
    for v in bm.verts:
        d = v.co.normalized(); h = 0.0; sea = W.sm(.02, .30, noise.noise(d * 1.7 + Vector((3, 1, 7)))); col = A_.lerp(B_, .55 * sea)
        for q, a in cr:
            t = d.angle(q) / a
            if t < 1.25:
                h += (-.030 * (1 - t * t) if t < 1 else 0) * min(1, a / .15) +   .010 * math.exp(-((t - 1.0) / .13) ** 2); col = col.lerp(C_, .55 * W.sm(1.08, .45, t)); col = col.lerp(Vector((1, 1, .92)), .42 * math.exp(-((t - 1.04) / .13) ** 2))
        v.co = d * (1 + h); v[cl] = (*col, 1)
    g = W.mk('StarMoonBall'); at = g.N.new('ShaderNodeVertexColor'); at.layer_name = 'Col'; em = g.N.new('ShaderNodeEmission'); lw = g.N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .4
    n = g.xyz(g.g.outputs['Normal']); lit = g.rng(g.math('ADD', g.math('MULTIPLY', n['X'], -.45), g.math('MULTIPLY', n['Z'], .75)), -.9, .9, .74, 1.10)   # soft light from the upper left so the craters read
    c = g.mix(g.rng(lw.outputs['Facing'], .45, 1.0, 0, .55), at.outputs['Color'], '#9fb6ff'); g.L.new(c, em.inputs['Color']); g.L.new(g.math('MULTIPLY', lit, 1.0 * T.gain()), em.inputs['Strength']); g.L.new(em.outputs[0], g.N['Material Output'].inputs['Surface'])
    o = T.mesh_obj('MoonBall', bm, g.m, smooth=True); o.scale = (R,) * 3; o.parent = e; o.visible_shadow = False; o.rotation_euler = (0, 0, rad(20))
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=48, radius=1.0); h = T.mesh_obj('MoonHaloDisc', bm, W._halo_mat('StarMoonHalo', '#b4ccff', 1.0, 2.2)); h.scale = (R * halo,) * 3; h.parent = e; h.rotation_euler = f0.to_track_quat('Z', 'Y').to_euler(); h.location = -f0 * R * 1.7; T.camera_only(h); return e, o
