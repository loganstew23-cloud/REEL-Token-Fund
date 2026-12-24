"""13: That's how my mama used to feed me (1.1). Memory: warm and soft."""
from kit_q4 import *
X, Y, Z = .02, 1.75, 1.42
def draw(t):
    gutter(X, Y, Z, 1.0); nest(X + .10, Y - .01, Z + .05, .62, 0)
    p = .5 - .5 * math.cos(2 * math.pi * 3.0 * t); en = 1 - snap(t, 1.36); p *= en; got = {}
    bird(X - .20, Y - .06, Z + .015, s=.44, key='mama', cast=(1.22, .95, .82), rot=12 + 5 * p - 6 * (1 - en), head=44 + 13 * p - 26 * (1 - en), gaze=(.8, .8), lid=.2 + .25 * p, beak=.25 + .3 * p, tail=-4 + 7 * p, over=lambda F: got.update(m=F.head))
    q = got['m'] @ np.array([31.5, -48.5, 1.0]); tip = (X - .20 + q[0] * .0044, Z + .015 - q[1] * .0044)
    e = snap(t, 1.38, .1); tip = (tip[0] * (1 - e) + (X + .06) * e, tip[1] * (1 - e) + (Z + .20) * e); g = (t * 3 + .5) % 1
    chick(X + .11, Y - .035, Z + .045, .56, tip, 38 + 6 * p - 24 * e, gape=1 - .1 * p - .72 * e, lid=.32 + .68 * p * (1 - e) , flap=26 * math.sin(2 * math.pi * 6 * t) * en, gulp=g if t < 1.5 else 1, puff=1 + .04 * p, gaze=(.7 - .7 * e, -.6 + .6 * e)); nest(X + .10, Y - .10, Z + .05, .62, 1)
def props():
    s = bpy.context.scene; N, L = s.world.node_tree.nodes, s.world.node_tree.links; bg = N['Background']; o = bg.inputs[0].links[0].from_socket; m = N.new('ShaderNodeVectorMath'); m.operation = 'MULTIPLY'; m.inputs[1].default_value = (1.45, .95, .52)
    L.new(o, m.inputs[0]); L.new(m.outputs[0], bg.inputs[0]); bpy.data.lights['sun'].color = (1, .74, .42); bpy.data.lights['sun'].angle = .12
    for n, loc, e, c, z in (('rim', (.9, 3.0, 2.6), 24, (1, .72, .35), .7), ('fill', (.5, .2, 1.9), 6, (1, .85, .66), .9)):
        l = bpy.data.lights.new(n, 'AREA'); l.energy = e; l.color = c; l.size = z; b = bpy.data.objects.new(n, l); s.collection.objects.link(b); b.location = loc; b.rotation_euler = (Q.Vector((X, Y, Z + .15)) - Q.Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
def cam(t): aim((-.03 + .03 * t, .02 + .06 * t, 1.60), (X - .005, Y, Z + .095), 78, 1.68, 2.8)
if __name__ == '__main__': W.run(13, draw, cam, props=props, sun=(2.8, 30, -60), strength=1.15)
