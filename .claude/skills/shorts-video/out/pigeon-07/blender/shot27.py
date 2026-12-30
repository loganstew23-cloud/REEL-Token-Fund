"""27: So the door opened, and in walked this dude in a little tie (T0 51.08, 3.25 s). Huge door creaks open (.70), light and a long bird shadow slide over the carpet, tired little feet, up to a tiny red tie (2.64). Never the face"""
from kit_r5 import *
T0 = 51.08; Y = 2.55
def way(t): return Y + 1.02 - 1.50 * ease((t - .95) / 1.75) * .5 - 1.50 * .5 * clamp((t - .95) / 1.45)      # Kevin's y
def cam(t):
    """door -> floor with the shadow -> feet -> tie. From the floor on, the top edge of the picture is nailed to a height on Kevin (zl), so his face can never slip in"""
    a = ease((t - .76) / .44); b = ease((t - 1.98) / .62); y = way(t); c = 1 - a; k = max(0, t - 2.5); lens = (44 + 3 * t) * c + 56 * a * (1 - b) + (142 + 3 * k) * a * b
    lo = A3((-.10 + .03 * t, -1.0 + .15 * t, .95)) * c + A3((-.06, .32, .74)) * a * (1 - b) + A3((-.12, .75, .15)) * a * b
    zl = .07 + .03 * ease((t - 1.2) / .6) + .232 * ease((t - 2.0) / .62); p = math.atan2(zl - lo[2], y - lo[1]) - math.atan(18 / lens * 16 / 9); w = lo + A3((-lo[0], (y - lo[1]), (y - lo[1]) * math.tan(p)))
    aim(tuple(lo), tuple(A3((0, Y, 1.0)) * c + w * a), lens, None)
def draw(t):
    a = 3 * max(0, wave(t, 5)) * (t < .30) + 74 * ease((t - .50) / .95) + 3 * math.exp(-3 * max(0, t - 1.45)) * math.sin(14 * max(0, t - 1.45)) * (t > 1.45)
    floor('#7a5aa6'); back('door', Y, a=a, col='#f1ece0', glow=0); put('hall', lambda F: bx(F, (0, 0, 150), (4, 600, 300), '#ffe2a8', mat='clay'), 0, Y + 3.4, 0, 90)
    if t < .80: return
    y = way(t); ph = (Y + 1.02 - y) / .115; f = []
    for i in (0, 1):
        u = (ph + .5 * i) % 1; f.append((13 - 46 * u if u < .5 else -10 + 46 * (u - .5), 8 * (1 - 2 * i), 9 * math.sin(2 * math.pi * (u - .5)) if u > .5 else 0))
    mv = 1 - ease((t - 2.45) / .3); br = wave(t, .5)
    def h(F): kev(F, .5, flip=.55 * math.exp(-4 * max(0, t - 2.62)) * abs(math.sin(9 * max(0, t - 2.62))), feet=f if mv > .02 else ((-2, 7, 0), (6, -7, 0)), roll=5 * mv * wave(ph, 1), pitch=5 - 3 * wave(ph, 2) * mv - br, puff=1.12 + .015 * br, head=(0, 10, 0), st=.07)
    put('kevin', h, .62 * (1 - ease((t - .85) / .5)), y, 0, -90, cast=KEVIN); bpy.data.objects['kevin'].visible_camera = t > 1.19      # first only his shadow slides in; when the feet show, the camera looks at the floor
def props():
    ld = bpy.data.lights.new('hall', 'SPOT'); ld.energy = 520; ld.spot_size = 1.3; ld.shadow_soft_size = .03; ld.color = (1, .80, .5); l = bpy.data.objects.new('hall', ld); bpy.context.scene.collection.objects.link(l); l.location = (.25, Y + 2.6, 1.05); l.rotation_euler = (math.radians(74), 0, math.radians(177))
if __name__ == '__main__': import world as W; W.run(27, draw, cam, props=props, fill=(.7, -32, 26), strength=.34)
