"""Profile pictures of the hero: pfp.py -- still PCT SPP 1,2,..  (number = option). Square, transparent; background added later."""
from world import *
import numpy as np, bpy
HP = [0, 0, .5]
import claybody
from clay import ico, L
def toonhead(F, M, open=0, lid=.4, gaze=(0, 0), st=.055, tuft=0, cast=None):
    """cartoon head: smooth and round, big eyes in front, short fat beak"""
    B, G = '#5b7fd6', '#12b98a'; V, T_ = ico(4)
    F.blob((-.05, 0, .16), (1.10, 1.06, 1.02), B, 4, 0, M); F.blob((-.10, 0, -.95), (.86, .86, .95), G, 4, 0, M)
    e = np.array([.60, .47, .26]); R = .53
    for s in (1, -1):
        c = e * [1, s, 1]; F.eyeball(tuple(c), R, (1, -.10 * s + .25 * gaze[0], -.02 + .3 * gaze[1]), '#ff8a12', M, ir=.72, pr=.40, white='#ffffff')
        cut = .95 - 1.55 * lid; v = V * (R * 1.12); n = np.array([.30, -.22 * s, 1.0]); n /= np.linalg.norm(n); k = (V @ n)[T_].min(1) > cut
        if k.any(): F.add(v + c, T_[k], np.tile(L('#a9bdf2'), (len(v), 1)), 'skin', M)
    for s in (1, -1): F.blob((1.10, s * .17, -.10), (.24, .22, .17), '#ffffff', 3, 0, M)
    a = .75 * open; F.tube([(.85, 0, -.24), (1.30, 0, -.24), (1.66, 0, -.42), (1.74, 0, -.60)], (.34, .29, .16, .04), '#3d3a4e', 20, .9, M, lump=0)
    F.tube([(.80, 0, -.40), (1.22, 0, -.46 - .5 * a), (1.48, 0, -.56 - .95 * a)], (.27, .21, .05), '#56526b', 20, .7, M, lump=0)
    if open > .1: F.blob((1.02, 0, -.46 - .22 * a), (.36, .20, .10), '#ff6f8f', 3, 0, M @ Ry(8))
    for q, l in ((-.30, .50), (0, .66), (.28, .46)): F.tube([(-.1 + q * .4, q * .3, 1.08), (-.16 + q, q * .4, 1.14 + l * .6), (-.34 + q * 1.5, q * .5, 1.14 + l)], (.13, .11, .02), '#86a4ee', 10, M=M, lump=0)
claybody.pigeon_head = toonhead
def shades(F, H):
    for s in (-1, 1): F.blob((1.12, s * .50, .26), (.12, .50, .42), '#101018', 4, 0, H @ Tr(0, 0, 0), mat='horn')
    F.tube([(1.12, -.3, .42), (1.16, 0, .46), (1.12, .3, .42)], .07, '#101018', 10, M=H, lump=0)
    for s in (-1, 1): F.tube([(1.05, s * .92, .38), (.3, s * 1.14, .42), (-.3, s * 1.12, .44)], .06, '#101018', 10, M=H, lump=0)
def crown(F, H):
    M = H @ Tr(-.14, 0, 1.0) @ Ry(-7) @ Sc(1.15); F.tube([(0, 0, 0), (0, 0, .30)], .60, '#ffc21f', 20, M=M, side=(1, 0, 0))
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
        if hat == 'beanie': beanie(F, H @ Tr(.0, 0, .10) @ Sc(.112))
        if hat == 'top': top_hat(F, H @ Tr(-.16, 0, 1.0) @ Ry(-7), .080)
        if hat == 'shades': shades(F, H)
        if hat == 'crown': crown(F, H)
        return r
    r = put('hero', f, 0, 0, 0, yaw); H = np.array(r['head']); p = H[:3, 3] * .01; a = math.radians(yaw); HP[:] = [p[0] * math.cos(a) - p[1] * math.sin(a), p[0] * math.sin(a) + p[1] * math.cos(a), p[2]]
    print('HEAD', HP, 'unit', np.linalg.norm(H[:3, 0]))
    for o_ in bpy.data.objects: o_.hide_render = o_.type == 'MESH' and not o_.name.startswith('hero')
    s = bpy.context.scene; s.render.film_transparent = True; s.render.resolution_x = s.render.resolution_y = 1024; s.render.image_settings.color_mode = 'RGBA'
def cam(t): aim((HP[0], HP[1] - 1.25, HP[2] + .02), (HP[0], HP[1], HP[2] - .02 + .03 * (int(t) in (2, 3, 5))), 100, 1.25, 16)
if __name__ == '__main__': import world as W; W.run(99, draw, cam)
