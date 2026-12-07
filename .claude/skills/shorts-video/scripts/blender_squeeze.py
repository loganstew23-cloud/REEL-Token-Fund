# Shrink a .glb for the toon pipeline: keep only base-colour textures (toon ignores normal/roughness/metal/AO),
# cap textures at max_px, decimate meshes to a triangle budget, Draco-compress geometry.
# blender -b -noaudio --python scripts/blender_squeeze.py -- <in.glb> <out.glb> [max_px=1024] [max_tris=60000] [jpeg_q=82]
import bpy, sys
a = sys.argv[sys.argv.index('--') + 1:]; src, dst = a[0], a[1]
mx = int(a[2]) if len(a) > 2 else 1024; budget = int(a[3]) if len(a) > 3 else 60000; q = int(a[4]) if len(a) > 4 else 82
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
for m in bpy.data.materials:  # unlink every texture except the one feeding Base Color
    if not m.use_nodes: continue
    nt = m.node_tree; keep = set()
    for n in nt.nodes:
        if n.type == 'BSDF_PRINCIPLED':
            for l in n.inputs['Base Color'].links: keep.add(l.from_node.name)
    for n in list(nt.nodes):
        if n.type == 'TEX_IMAGE' and n.name not in keep: nt.nodes.remove(n)
    for n in list(nt.nodes):
        if n.type == 'NORMAL_MAP': nt.nodes.remove(n)
for im in list(bpy.data.images):
    if im.users == 0: bpy.data.images.remove(im); continue
    w, h = im.size
    if max(w, h) > mx: s = mx / max(w, h); im.scale(max(1, int(w * s)), max(1, int(h * s)))
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in meshes)
if tris > budget:
    r = budget / tris
    for o in meshes:
        d = o.modifiers.new('dec', 'DECIMATE'); d.ratio = r; d.use_collapse_triangulate = True
bpy.ops.export_scene.gltf(filepath=dst, export_format='GLB', export_image_format='JPEG', export_jpeg_quality=q, export_apply=True,
    export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7, export_draco_position_quantization=14, export_draco_normal_quantization=10, export_draco_texcoord_quantization=12)
print('SQUEEZED', dst, tris, '->', min(tris, budget))
