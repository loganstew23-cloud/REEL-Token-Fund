"""SHOT 01 (0.00-4.14 s, F50): Every month since I turned sixteen, I've grown exactly five inches.
usage: /opt/bpy/bin/python shot01.py -- a|b|c|anim|<frame> [pct] [spp]
BEDROOM, warm morning. Close on the pencil height marks left of the door: the old marks bunched at 4'6"-5'0" (three stacked on 5'0").
From "sixteen" (f16) new marks pop in one by one (5'5", 5'10", 6'3" ...) faster and faster while the camera cranes UP along them,
past the door top, then pulls back and tilts up to the CEILING where they carry on; on "five" (f39) the last mark, 12'6", pops in
with a big overshoot (settles by "inches", f43). Balloons and gifts hidden (shot 05 only)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
import kit_q1 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 50; KEYF = dict(a=8, b=30, c=46)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.sky()
H = W.bedroom()
K.hide_party(); K.bedroom_hall(); K.morning_sun(energy=float(os.environ.get('SUN', 110))); K.mark_labels_right(scale=1.15)
K.pencil_on_string(W.H['marks_x'] - 0.47, W.H['marks_y'], 1.74)
# the world's window 'sunpatch' area light blew the height-mark wall out to white at this distance: dimmed for this shot
for ln, k in (('bedroom_light', float(os.environ.get('RL', 0.8))), ('br_sunpatch', float(os.environ.get('SP', 0.25)))):
    bpy.data.objects[ln].data.energy *= k
T.anim_setup(FRAMES)

MX, MY = W.H['marks_x'], W.H['marks_y']          # 0.35, 297.9
# marks (world.height_marks): index k -> inches; 0..5 = the old bunch (54, 57, 59, 60, 60, 60), 6.. = the growth months (65 .. 150)
marks = [54, 57, 59, 60, 60, 60, 65, 70, 75, 80, 85, 90, 95, 100, 105, 110, 115, 120, 125, 130, 135, 140, 145, 150]
def mz(n): return 1.75 + (n - 70) * 0.035
# pop times: first new mark on "sixteen", accelerating, the last (12'6") on "five"
POP = {6: 16, 7: 20, 8: 23.5, 9: 26, 10: 28, 11: 29.5, 12: 31, 13: 32.2, 14: 33.2, 15: 34.0, 16: 34.8, 17: 35.5, 18: 36.1,
       19: 36.7, 20: 37.2, 21: 37.7, 22: 38.2}
for k, f in POP.items():
    K.pop([bpy.data.objects[f'mark{k}']], f, axes='x', over=1.2, n=(1.5, 3))
    t = bpy.data.objects.get(f'markt{k}')
    if t: K.pop([t], f + 0.5, over=1.25, n=(1.5, 3))
# the last one: 12'6" on "five" -> settles on "inches"; a pencil-dark, slightly bigger stroke so it reads
last, lastt = bpy.data.objects['mark23'], bpy.data.objects['markt23']
last.scale = (1.3, 1.5, 1.5); lastt.scale = (1.7, 1.7, 1.7)
K.pop([last], 39, axes='x', over=1.15, n=(2, 4)); K.pop([lastt], 39.5, over=1.3, n=(2, 4))

# ---- camera: low + level on the old bunch, crane up along the new marks, past the door top, pull back + tilt up to the ceiling
cam = B.cam((0, 0, 0), (0, 0, -1), lens=30)
CX = MX - 0.12
T.cam_key(cam, 1,  Vector((CX + 0.34, MY + 1.30, 1.15)), Vector((CX, MY, 1.32)), lens=30, focus=1.25, fstop=4)
T.cam_key(cam, 14, Vector((CX + 0.24, MY + 1.32, 1.38)), Vector((CX, MY, 1.48)), lens=30, focus=1.3, fstop=4)
T.cam_key(cam, 22, Vector((CX + 0.12, MY + 1.40, 1.70)), Vector((CX, MY, 1.82)), lens=29, focus=1.4, fstop=4)
T.cam_key(cam, 29, Vector((CX + 0.02, MY + 1.60, 2.00)), Vector((CX, MY, 2.22)), lens=27, focus=1.6, fstop=4.5)
T.cam_key(cam, 35, Vector((CX + 0.00, MY + 2.35, 1.92)), Vector((CX - 0.02, MY + 0.55, 2.70)), lens=22, focus=2.2, fstop=5.6)
T.cam_key(cam, 40, Vector((CX - 0.02, MY + 3.05, 1.70)), Vector((CX - 0.04, MY + 1.00, 2.86)), lens=20, focus=2.6, fstop=6)
T.cam_key(cam, FRAMES, Vector((CX - 0.03, MY + 3.40, 1.55)), Vector((CX - 0.05, MY + 1.10, 2.92)), lens=19, focus=2.8, fstop=6)

B.finish()
K.lean_paths(s)
K.render_block(s, mode, KEYF, __file__)
