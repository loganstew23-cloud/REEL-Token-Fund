# Blender headless: gltf/fbx/obj -> single .glb (JPEG textures) + a preview PNG.
# blender -b -noaudio --python scripts/blender_glb.py -- <in.gltf> <out.glb> <thumb.png>
import bpy, sys, math, mathutils
src, dst, thumb = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
ext = src.lower().rsplit('.', 1)[-1]
if ext in ('gltf', 'glb'): bpy.ops.import_scene.gltf(filepath=src)
elif ext == 'fbx': bpy.ops.import_scene.fbx(filepath=src)
else: bpy.ops.wm.obj_import(filepath=src)
bpy.ops.export_scene.gltf(filepath=dst, export_format='GLB', export_image_format='JPEG')
objs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
pts = [o.matrix_world @ mathutils.Vector(c) for o in objs for c in o.bound_box]
lo = mathutils.Vector([min(p[i] for p in pts) for i in range(3)]); hi = mathutils.Vector([max(p[i] for p in pts) for i in range(3)])
c = (lo + hi) / 2; r = (hi - lo).length / 2
sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'TEXTURE'; sc.display.shading.show_shadows = True; sc.render.resolution_x = sc.render.resolution_y = 360
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.82, 0.9, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.2
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(45), 0, math.radians(40))); bpy.context.object.data.energy = 3
d = mathutils.Vector((1.0, -1.4, 0.8)).normalized() * r * 2.6
bpy.ops.object.camera_add(location=c + d); cam = bpy.context.object; sc.camera = cam
cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.clip_end = r * 20
sc.render.filepath = thumb; bpy.ops.render.render(write_still=True)
print('DONE', dst, round(r * 2, 2))
