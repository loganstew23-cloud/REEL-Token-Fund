# Bake orientation fixes / strip props from a GLB so it loads upright with no runtime hacks:
#   /opt/bpy/bin/python scripts/fixmodel.py -- in.glb out_raw.glb [--rotx 180] [--roty 0] [--rotz 0] [--drop materialPrefix ...] [--dropobj namePrefix ...]
#   then: /opt/bpy/bin/python scripts/blender_squeeze.py -- out_raw.glb assets/models/<name>.glb 1024 60000
# (squeezed GLBs are Draco-compressed: use the standalone bpy at /opt/bpy, the apt Blender cannot read Draco)
import bpy, sys, math
a = sys.argv[sys.argv.index('--') + 1:]; src, dst = a[0], a[1]
def opt(k, d=0.0): return float(a[a.index(k) + 1]) if k in a else d
def lst(k):
    if k not in a: return []
    i = a.index(k) + 1; out = []
    while i < len(a) and not a[i].startswith('--'): out.append(a[i]); i += 1
    return out
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
for o in list(bpy.data.objects):
    if o.type == 'MESH' and any(s.material and any(s.material.name.startswith(p) for p in lst('--drop')) for s in o.material_slots): bpy.data.objects.remove(o, do_unlink=True); continue
    if any(o.name.startswith(p) for p in lst('--dropobj')): bpy.data.objects.remove(o, do_unlink=True)
from mathutils import Euler
R = Euler((math.radians(opt('--rotx')), math.radians(opt('--roty')), math.radians(opt('--rotz'))), 'XYZ').to_matrix().to_4x4()
for r in [o for o in bpy.data.objects if o.parent is None]: r.matrix_world = R @ r.matrix_world
print('kept', [o.name for o in bpy.data.objects if o.type == 'MESH'])
bpy.ops.export_scene.gltf(filepath=dst, export_format='GLB', export_animations=True)
