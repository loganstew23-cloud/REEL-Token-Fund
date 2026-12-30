"""28: It was Kevin. (T0 54.33, 1.25 s). Tiny Kevin in the giant door, crash zoom on 'Kevin' (.51): bags under the eyes, gold chain, tiny tie, mug. Then one slow, dead tired blink"""
from kit_r5 import *
T0 = 54.33; Y = 2.55; KY = 2.02
def cam(t):
    z = ease((t - .36) / .20); o = .10 * math.exp(-9 * max(0, t - .56)) * math.sin(26 * max(0, t - .56)); k = max(0, t - .5)
    lo = A3((-.10, -.95, .50)) * (1 - z) + A3((-.10 + .04 * k, .90 + .05 * k, .40)) * z; at = A3((0, KY, .66)) * (1 - z) + A3((-.008, KY - .05, .362)) * z; aim(tuple(lo), tuple(at), 40 * (1 - z) + (126 + 6 * k) * z * (1 + o), .93 if z > .9 else None, 14)
def draw(t):
    floor(CARPET); back('door', Y, a=74, col='#f1ece0', glow=0); put('hall', lambda F: bx(F, (0, 0, 150), (4, 600, 300), '#ffe2a8'), 0, Y + 3.4, 0, 90); br = wave(t, .7); sg = ease((t - .62) / .30)
    def h(F):
        o = kev(F, .5, face=1, st=.045, puff=1.12 + .02 * br, pitch=2 + 1.5 * sg, roll=1.5 * wave(t, .8), lid=.52 + .10 * sg + .55 * max(0, 1 - abs(t - .92) / .13), gaze=(0, .1), head=(8 - 5 * snap(t, .30), 6 - 5 * snap(t, .30) + 5 * sg, -5 * snap(t, .30) - 3 * sg), hx=(0, -1.5 * sg))
        p = A3((39, -17, 1 + .8 * br)); kmug(F, o, p - [0, 0, 5], -14, 0, .82); arm(F, o, -1, p + [-3.5, -7, 0], grip=.7, dirn=(.75, .45, 0), n=4)
    put('kevin', h, 0, KY, 0, -90, cast=KEVIN)
def props():
    ld = bpy.data.lights.new('hall', 'SPOT'); ld.energy = 520; ld.spot_size = 1.3; ld.shadow_soft_size = .03; ld.color = (1, .80, .5); l = bpy.data.objects.new('hall', ld); bpy.context.scene.collection.objects.link(l); l.location = (.25, Y + 2.6, 1.05); l.rotation_euler = (math.radians(74), 0, math.radians(177))
if __name__ == '__main__': import world as W; W.run(28, draw, cam, props=props, fill=(2.0, -32, 20), strength=.55)
