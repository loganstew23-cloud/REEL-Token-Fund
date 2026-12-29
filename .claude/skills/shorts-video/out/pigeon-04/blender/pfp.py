"""Profile pictures of the hero: pfp.py -- still PCT SPP 1,2,..  (number = option). Square, transparent; background added later."""
from world import *
import numpy as np, bpy
HP = [0, 0, .5]
def shades(F, H):
    for s in (-1, 1): F.blob((1.04, 0, .30), (.10, .46, .36), '#0c0c12', 3, 0, H @ Rz(s * 50), mat='horn')
    F.tube([(.70, -.50, .46), (.98, 0, .52), (.70, .50, .46)], .06, '#0c0c12', 8, M=H)
    for s in (-1, 1): F.tube([(.36, s * 1.04, .40), (-.5, s * 1.0, .42)], .05, '#0c0c12', 8, M=H)
def crown(F, H):
    M = H @ Tr(-.10, 0, .80) @ Ry(-7); F.tube([(0, 0, 0), (0, 0, .30)], .60, '#ffc21f', 20, M=M, side=(1, 0, 0))
    for i in range(7):
        a = i * 2 * math.pi / 7; x, y = .60 * math.cos(a), .60 * math.sin(a)
        F.tube([(x, y, .22), (x * 1.08, y * 1.08, .62)], (.17, .03), '#ffc21f', 8, M=M); F.blob((x * 1.1, y * 1.1, .66), (.08,) * 3, '#ff3b5c', 2, 0, M); F.blob((x * 1.03, y * 1.03, .13), (.07,) * 3, '#35c8ff', 2, 0, M)
OPT = {1: dict(yaw=-62, head=(-14, 4, 6), lid=.42),
       2: dict(yaw=-70, head=(10, 2, -8), lid=.46, chain=True, hat='beanie'),
       3: dict(yaw=-60, head=(-10, -6, 0), lid=.40, hat='top'),
       4: dict(yaw=-66, head=(-8, -8, 5), lid=.1, chain=True, hat='shades'),
       5: dict(yaw=-60, head=(8, -7, -5), lid=.50, chain=True, hat='crown'),
       6: dict(yaw=-52, head=(-6, -4, 10), lid=0, open=1.0)}
def draw(t):
    o = dict(OPT[int(t)]); yaw = o.pop('yaw'); hat = o.pop('hat', 0)
    def f(F):
        r = hero(F, .5, **o); H = r['head']
        if hat == 'beanie': beanie(F, H @ Tr(.02, 0, -.02) @ Sc(.106))
        if hat == 'top': top_hat(F, H @ Tr(-.16, 0, .80) @ Ry(-7), .073)
        if hat == 'shades': shades(F, H)
        if hat == 'crown': crown(F, H)
        return r
    r = put('hero', f, 0, 0, 0, yaw); H = np.array(r['head']); p = H[:3, 3] * .01; a = math.radians(yaw); HP[:] = [p[0] * math.cos(a) - p[1] * math.sin(a), p[0] * math.sin(a) + p[1] * math.cos(a), p[2]]
    print('HEAD', HP, 'unit', np.linalg.norm(H[:3, 0]))
    for o_ in bpy.data.objects: o_.hide_render = o_.type == 'MESH' and not o_.name.startswith('hero')
    s = bpy.context.scene; s.render.film_transparent = True; s.render.resolution_x = s.render.resolution_y = 1024; s.render.image_settings.color_mode = 'RGBA'
def cam(t): aim((HP[0], HP[1] - 1.25, HP[2] + .02), (HP[0], HP[1], HP[2] - .02 + .03 * (int(t) in (2, 3, 5))), 108, 1.25, 16)
if __name__ == '__main__': import world as W; W.run(99, draw, cam)
