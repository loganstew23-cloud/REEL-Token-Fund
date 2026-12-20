"""Story helpers for Sneeze Town shots 09-12 (build agent q3).   import kit_q3 as K
  sneeze(...)       planted sneeze (B.sneeze keys with c.at, so the 'ah' / 'achoo' body lean lifts or sinks the soles; this one
                    keys every pose with A.plant so the shoes stay on the ground).
  pollen_air(...)   drifting yellow pollen dots (linked copies of one mesh) in a box.
  veil(cam, ...)    light yellow camera veil (pollen tint) parented to the camera.
  sniff(...)        quick nose-up micro nods.
  flag_pivot(...)   re-hinge a BT.mailbox flag at its bottom so it can flip up.
  low_detail(c)     drop bevel modifiers on a far extra (render cost).
"""
import bpy, bmesh, math, random
from mathutils import Vector
import toolkit as T
import blocky as B
import blocky_act as A
import world as W

rad = math.radians


def sneeze(c, f, loc, rz, build=6, after='stand', expr_after='shock', puff_kw=None, seed=1, start=True, ah_extra=0.0,
           after_over=None, keep=None, **over):
    """Build-up 'ah' from f-build, 'achoo' snap at f (puff from the mouth), recover by f+5. Soles planted on loc z.
    keep = pose overrides on every key (e.g. an arm holding something); over = overrides on the 'achoo' key only."""
    kp = dict(keep or {})
    def P(ff, pose, expr, **o): A.plant(c, ff, loc, rz, pose, expr, **dict(kp, **o))
    if start: P(f - build, 'stand', 'flat')
    P(f - build * 0.55, 'ah', 'ah')
    P(f - 1, 'ah', None, head=(-34 - ah_extra, 0, 0), body=(-15 - ah_extra * 0.4, 0, 0))
    P(f, 'achoo', 'achoo', **over)
    P(f + 2, 'achoo', None, **dict(dict(head=(20, 0, 0), body=(14, 0, 0)), **{k: v for k, v in over.items() if k not in ('head', 'body')}))
    P(f + 5, after, expr_after, **(after_over or {}))
    o, d = B.mouth_world(c, f), B.facing(c, f)
    kw = dict(reach=1.4 * c.h / 1.8, size=0.11 * c.h / 1.8); kw.update(puff_kw or {})
    B.puff(f'{c.name}_puff{f}', o, d, f, seed=seed, **kw)
    return o, d


def pollen_air(name, centre, size, n=150, f0=1, f1=40, drift=(0.6, -0.4, 0.15), r=(0.006, 0.016), seed=3):
    """n pollen dots in a box (size = (sx, sy, sz)) around centre, drifting by drift metres/12 frames, slight wobble."""
    rr = random.Random(seed); Pm = W.pollen_mat()
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    me = bpy.data.meshes.new(name + '_m'); bm.to_mesh(me); bm.free(); me.materials.append(Pm)
    for p in me.polygons: p.use_smooth = True
    root = B.empty(name, (0, 0, 0)); out = []
    cx, cy, cz = centre; sx, sy, sz = size; span = (f1 - f0) / 12.0
    for k in range(n):
        o = bpy.data.objects.new(f'{name}_{k}', me); T.link(o); o.parent = root; o.visible_shadow = False
        s = rr.uniform(*r); o.scale = (s, s, s)
        p0 = Vector((cx + rr.uniform(-0.5, 0.5) * sx, cy + rr.uniform(-0.5, 0.5) * sy, cz + rr.uniform(-0.5, 0.5) * sz))
        v = Vector(drift) * rr.uniform(0.6, 1.4) + Vector((rr.uniform(-0.15, 0.15), rr.uniform(-0.15, 0.15), rr.uniform(-0.1, 0.1)))
        for f in (f0, (f0 + f1) / 2, f1):
            t = (f - f0) / 12.0; wob = Vector((0, 0, 0.04 * math.sin(t * 3 + k)))
            o.location = p0 + v * t + wob; o.keyframe_insert('location', frame=f)
        out.append(o)
    A.linear(out)
    return root


def veil(cam, strength=0.07, col='#ffd84a'):
    """A camera-parented plane 0.12 m in front of the lens: transparent with a faint yellow glow (pollen tint)."""
    m = bpy.data.materials.new('PollenVeil'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial'); tr = N.new('ShaderNodeBsdfTransparent'); em = N.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (*B.lin(col), 1); em.inputs['Strength'].default_value = 1.0 * T.gain()
    ad = N.new('ShaderNodeAddShader'); mx = N.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = strength
    L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], ad.inputs[0]); L.new(tr.outputs[0], ad.inputs[1])
    L.new(ad.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    o = T.box('pollen_veil', (2.0, 2.0, 0.001), (0, 0, 0), m); o.parent = cam; o.location = (0, 0, -0.12)
    o.rotation_euler = (0, 0, 0); o.visible_shadow = False
    try:
        o.visible_diffuse = False; o.visible_glossy = False; o.visible_transmission = False
    except Exception: pass
    return o


def sniff(c, f0, f1, loc, rz, pose='stand', step=2, up=-9, base=-2, ground=None, turn=0, **over):
    """Little nose-up sniffs (head nods up, chest rises) every `step` frames from f0 to f1."""
    k = 0; f = f0
    while f <= f1:
        a = up if k % 2 == 0 else base
        A.plant(c, f, loc, rz, pose, None, ground, head=(a, turn, 0), body=(-2 if k % 2 == 0 else 0, 0, 0), **over)
        k += 1; f += step


def flag_pivot(mb_root, name):
    """BT.mailbox flag ('<name>_f', a 0.22 m bar at local (0.18, 0.12, 1.3)) re-hinged at its bottom. Returns the pivot empty
    (rotate its Y: 0 = up, -90 deg = lying flat forward)."""
    fl = bpy.data.objects[name + '_f']
    piv = B.empty(name + '_fpiv', (0.18, 0.12, 1.19), mb_root)
    fl.parent = piv; fl.location = (0, 0, 0.11)
    return piv


def low_detail(c):
    """Far extras: no bevel modifiers (fewer polygons)."""
    for o in [c.root] + list(c.root.children_recursive):
        for m in list(getattr(o, 'modifiers', [])):
            if m.type == 'BEVEL': m.show_render = False; m.show_viewport = False


def fill(cam, energy=60, size=2.0, off=(0.6, 0.4, 0.3), color=(1.0, 0.95, 0.85)):
    """Soft fill light riding with the camera (faces under caps / dark skin stay readable on close-ups)."""
    ld = bpy.data.lights.new('cam_fill', 'AREA'); ld.energy = energy * T.gain(); ld.size = size; ld.color = color
    o = bpy.data.objects.new('cam_fill', ld); T.link(o); o.parent = cam; o.location = off
    try: o.visible_glossy = False
    except Exception: pass
    return o
