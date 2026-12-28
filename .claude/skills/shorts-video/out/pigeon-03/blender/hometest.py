"""home photo at 4 yaws: hometest.py"""
import world as W; from world import *; import relief as Q
for y in (0, 90, 180, 270):
    s = Q.world('anniversary_lounge_8k', y, samples=6, pct=30, sun=(1.0, 50, -40)); put('p', lambda F: pigeon(F, .5), 0, 1.6, 0, -40); aim((0, -.4, 1.0), (0, 4, .8), 34); s.render.filepath = V + '/renders/tmp/home_%d.png' % y; bpy.ops.render.render(write_still=True)
