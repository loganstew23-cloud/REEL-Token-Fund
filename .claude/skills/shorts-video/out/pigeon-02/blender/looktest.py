"""look variants on shot 01: LOOK=meme|ps1|flat  looktest.py -- still 60 8 0.2"""
import os; import world as W; from world import *; import shot01 as A
L = os.environ['LOOK']; w0 = Q.world
def world(*a, **k):
    s = w0(*a, **k); s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'; s.view_settings.exposure = -.3
    N, K = s.world.node_tree.nodes, s.world.node_tree.links; bg = N['Background']
    if L == 'meme':                                                   # crunchy big pixels in the photo, clean cut-out people in front
        e = next(n for n in N if n.type == 'TEX_ENVIRONMENT'); e.interpolation = 'Closest'; f = e.inputs[0].links[0].from_socket; q = N.new('ShaderNodeVectorMath'); q.operation = 'SNAP'; q.inputs[1].default_value = (.022,) * 3; K.new(f, q.inputs[0]); K.new(q.outputs[0], e.inputs[0])
    if L == 'flat': K.remove(bg.inputs[0].links[0]); bg.inputs[0].default_value = (.62, .80, .74, 1); bg.inputs[1].default_value = 1
    if L == 'ps1': s.cycles.max_bounces = 1; s.render.filter_size = .01; s.cycles.pixel_filter_type = 'BOX'; s.cycles.use_denoising = True
    return s
Q.world = world
def flat():
    for m in bpy.data.materials:
        if not m.use_nodes or m.get('fl') or 'Principled BSDF' not in m.node_tree.nodes: continue
        m['fl'] = 1; p = m.node_tree.nodes['Principled BSDF']; b = p.inputs['Base Color']; K = m.node_tree.links
        if b.links: K.new(b.links[0].from_socket, p.inputs['Emission Color']); K.remove(b.links[0])
        else: p.inputs['Emission Color'].default_value = b.default_value
        b.default_value = (0, 0, 0, 1); p.inputs['Specular IOR Level'].default_value = 0; p.inputs['Metallic'].default_value = 0; p.inputs['Emission Strength'].default_value = 1; p.inputs['Alpha'].default_value = 1
        if m.name == 'ground': [K.remove(l) for l in list(p.inputs['Emission Color'].links)]; p.inputs['Emission Color'].default_value = (.50, .33, .20, 1); [K.remove(l) for l in list(p.inputs['Alpha'].links)]
def cam(t): A.cam(t); bpy.context.scene.camera.data.dof.use_dof = False; L == 'flat' and flat()
W.run({'meme': 84, 'ps1': 85, 'flat': 86}[L], A.draw, cam, props=shop)
