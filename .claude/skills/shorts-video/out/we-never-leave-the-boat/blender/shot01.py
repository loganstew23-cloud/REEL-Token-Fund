"""SHOT 01 (0.00-2.47 s): In this world, we never leave the boat.  usage: /opt/bpy/bin/python shot01.py -- a|b|c|anim|<frame> [pct] [spp]
Hook: the whole planet is ocean (no land anywhere, clouds drifting), the camera dives from space straight down towards one
tiny white wake line on the top of the world - the ship (revealed big in shot 02)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy, bmesh, random
from mathutils import Vector
import toolkit as T, blocky as B

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 30; KEYF = dict(a=1, b=15, c=FRAMES)

s = B.reset(spp=spp, pct=pct)
sun = B.sunny(elev=35, azim=-50, energy=3.4)
T.HAZE[:] = [B.lin('#cfe6f8'), 4000.0, 60000.0, 0.35]          # thin air: the planet stays crisp from orbit
T.anim_setup(FRAMES)
R = 6000.0; C = Vector((0, 0, -R))                                # planet: top of the sea at the origin (ship sits there)

# ---- space -> sky backdrop for camera rays (keyed: space at the start, blue sky by the end)
nt = bpy.context.scene.world.node_tree; N, L = nt.nodes, nt.links
mix_cam = [n for n in N if n.type == 'MIX_SHADER'][0]; sky_bg = mix_cam.inputs[2].links[0].from_node
space = N.new('ShaderNodeBackground'); stars = N.new('ShaderNodeTexVoronoi'); stars.inputs['Scale'].default_value = 400
tc = [n for n in N if n.type == 'TEX_COORD'][0]; L.new(tc.outputs['Generated'], stars.inputs['Vector'])
st = N.new('ShaderNodeMapRange'); st.inputs['From Min'].default_value = 0.035; st.inputs['From Max'].default_value = 0.0
L.new(stars.outputs['Distance'], st.inputs['Value'])
sc = N.new('ShaderNodeMix'); sc.data_type = 'RGBA'; L.new(st.outputs[0], sc.inputs['Factor'])
sc.inputs[6].default_value = (*B.lin('#050a1e'), 1); sc.inputs[7].default_value = (1, 1, 1, 1); L.new(sc.outputs[2], space.inputs['Color'])
space.inputs['Strength'].default_value = 1.4
blend = N.new('ShaderNodeMixShader'); L.new(space.outputs[0], blend.inputs[1]); L.new(sky_bg.outputs[0], blend.inputs[2])
L.new(blend.outputs[0], mix_cam.inputs[2])
fac = blend.inputs['Fac']
for f, v in ((1, 0.0), (17, 0.0), (26, 1.0)):
    fac.default_value = v; fac.keyframe_insert('default_value', frame=f)

# ---- the ocean planet (faceted, wake painted in by W.sea_mat), atmosphere rim, clouds
bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=6, radius=R)
planet = T.mesh_obj('Planet', bm, W.sea_mat()); planet.location = C
atm = T.sphere('Atmosphere', R * 1.035, C, None, seg=96, ring=48)
am = bpy.data.materials.new('Atmo'); am.use_nodes = True; an = am.node_tree; an.nodes.clear()
ao = an.nodes.new('ShaderNodeOutputMaterial'); lw = an.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.6
em = an.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*B.lin('#7fc4ff'), 1); em.inputs['Strength'].default_value = 1.6
tr = an.nodes.new('ShaderNodeBsdfTransparent'); mx = an.nodes.new('ShaderNodeMixShader')
pw = an.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; an.links.new(lw.outputs['Facing'], pw.inputs[0]); pw.inputs[1].default_value = 4.5
an.links.new(pw.outputs[0], mx.inputs['Fac']); an.links.new(tr.outputs[0], mx.inputs[1]); an.links.new(em.outputs[0], mx.inputs[2])
an.links.new(mx.outputs[0], ao.inputs['Surface']); atm.data.materials.append(am); atm.visible_shadow = False
for p in atm.data.polygons: p.use_smooth = True
rr = random.Random(9)
for i in range(110):                                              # cloud puffs all over the globe, none right on the ship
    th = rr.uniform(0, 2 * math.pi); ph = rr.uniform(0.16, 2.2)
    d = Vector((math.sin(ph) * math.cos(th), math.sin(ph) * math.sin(th), math.cos(ph)))
    cl = B.cloud(f'pcloud{i}', C + d * (R + rr.uniform(260, 420)), size=rr.uniform(180, 380), seed=i)
    cl.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    cl.keyframe_insert('location', frame=1); cl.location += Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), 0)) * 25; cl.keyframe_insert('location', frame=FRAMES)

# ---- the ship at the top of the world (tiny from up here), smoking stacks, wake in the sea material
H = W.ship_city(detail=0.6)
SC = 2.6; H['root'].scale = (SC,) * 3; H['stacks'] = [p * SC for p in H['stacks']]; W.sea_scale(SC); W.win_scale(SC)   # way bigger ship (user 2026-12-14)
for i, p in enumerate(H['stacks']): W.smoke(f'sm{i}', p, 1, FRAMES, n=5, seed=i, size=11, rise=40 * SC)
W.spin(H['wheels'], 1, FRAMES, 0.25)

# ---- camera: orbit-high dive straight down onto the ship (fast, eased, slight roll for energy)
cam = B.cam((0, -26000, 15000), (0, 0, -R), lens=35)
cam.data.clip_start = 5.0; cam.data.clip_end = 80000
T.cam_key(cam, 1, Vector((2000, -21000, 11000)), C, lens=44)
T.cam_key(cam, 10, Vector((1500, -13000, 9000)), C + Vector((0, 0, R * 0.35)), lens=35)
T.cam_key(cam, 20, Vector((600, -4200, 4200)), Vector((0, -300, 0)), lens=32)
T.cam_key(cam, FRAMES, Vector((250, -1500, 1250)), Vector((0, -60, 0)), lens=30)
B.finish()
for fc in B._fcurves(cam.animation_data.action):   # keep the dive accelerating (ease-in) and arriving fast
    for k in fc.keyframe_points: k.interpolation = 'BEZIER'
B.shake(cam, 18, FRAMES, amp=0.006, freq=5)

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
