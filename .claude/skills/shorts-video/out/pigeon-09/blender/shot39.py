"""39: gave me one star (T0 57.42). Alone at the bare table he waves after her, looks at us; ONE fat gold star drops out of the air on 'star' (.68), bonks him on the head, hops once and stays there like a hat"""
from world import *; from kit_r5 import *
T0 = 57.4167; HP = (0, 1.92, TOP); HY = -84; HIT = .68; R = 14.5
def draw(t):
    m = talk(T0 + t)['open']; h = t - HIT; sq = math.exp(-9 * h) * math.cos(2 * math.pi * 4.2 * h) if h > 0 else 0; sq2 = .45 * math.exp(-11 * (h - .20)) * math.cos(2 * math.pi * 5 * (h - .20)) if h > .20 else 0; q = sq + sq2
    guests(t, ((-1.15, 4.7, 2), (1.35, 5.1, 3)), st=.5, hands=((22, 12, 78), (22, -12, 78)), open=0, smile=-.4, brow=.8, head=(26 + 2 * wave(t, .4), 2, 0))
    put('chair', lambda F: (setattr(F, 'M', Tr(0, 0, 24) @ Rx(-92)), rchair(F, k=1.0, high=104)), .62, 3.25, 0, -110)
    def tb(F):
        bare(F); glass(F, (-16, -33, 78), 1.05); F.tube([(16, 27, 79.7), (5, 35.5, 79.7)], 1.7, '#fbf3df', 8, seed=2); F.tube([(5, 35.5, 79.7), (3.9, 36.4, 79.9)], .25, INK, 5, lump=0); F.blob((3, 38, 78.1), (4.5, 3.6, .35), '#fbf3df', 2, .10, seed=4)
        for i, (x, y) in enumerate(((22, -30), (30, 16), (12, -39))): F.blob((x, y, 78.2), (1.5 + .3 * i, 1.9 - .3 * i, .45), '#a8dcf4', 2, .06, seed=i, mat='wet')      # her tears on the wood
    put('table', tb, HP[0], HP[1] + .10, 0, -90); put('plate', lambda F: (setattr(F, 'M', Rz(9 * math.exp(-5 * t) * math.sin(16 * t)) @ Rx(.8 * q)), salad(F, 25)), HP[0], HP[1] + .01, TOP)
    bye = 1 - ease((t - .26) / .14); hd = (44 * (1 - snap(t, .30)) - 7 * snap(t, .30) + 9 * snap(t, .98) - 0, 3 - 7 * m - 11 * snap(t, .45, .10) * (1 - ease((h + .01) / .05)) + 13 * q - 5 * snap(t, 1.04), 9 * snap(t, .45, .1) * (1 - ease((h + .01) / .05)) + 5 * snap(t, .98)); O = []
    def g(F):
        i0 = len(F.P); b = pigeon(F, .5, legs=False, z=-7 * max(0, q) - .5, pitch=-2 - 4 * m + 3 * q, puff=1.0 + .05 * m + .09 * max(0, q), head=hd, hx=(1.5 * m, -8 * q), gaze=(0, .9 * snap(t, .45, .08) * (1 - ease((h + .02) / .04)) + .9 * snap(t, 1.02)), lid=max(.36 - .24 * snap(t, .45, .08) + .16 * ease((h - .22) / .1), .97 * ease((h + .005) / .03) * (1 - ease((h - .15) / .10)), .95 * blink(t, .30)), open=m, tuft=.15 + .4 * (1 - snap(t, .60)), st=.04); O.append(b['head'])
        legs(F, .5, b['body'], ((-2, 7, 1), (5, -7, 1))); bowtie(F, b)
        if bye > .02: nowing(F, i0, 0); w = A3((9, 27, 36)) + A3((0, 7 * math.sin(2 * math.pi * 3.4 * t), 3 * math.cos(2 * math.pi * 3.4 * t))); rest = A3((-6, 14, 14)); arm(F, .5, b['body'], 0, w * bye + rest * (1 - bye), up=(-.25, .55, -.8), point=0)
    at = (HP[0], HP[1], TOP + .012); put('hero', g, *at, HY)
    HM = Tr(*at) @ Rz(HY) @ Sc(.01) @ O[0]; sit_ = 1.03 + .40 * R / 7.75                  # head units over the middle of the head
    if t > .30:
        if h < 0: z = 1.45 + .2 * 0; c = ap(HM, (-.10, 0, sit_)) + [0, 0, 4.9 * h * h + .9 * -h]; M = Tr(*c) @ Rz(HY + 12 * -h * 10) @ Rx(-140 * -h); 
        else:
            hop = max(0, .085 * (1 - ((h - .10) / .10) ** 2)) if h < .20 else 0; til = 13 * ease((h - .05) / .14) + (7 * math.exp(-7 * (h - .2)) * math.sin(26 * (h - .2)) if h > .2 else 0); top = HM.copy(); top[:3, :3] = HM[:3, :3] / np.linalg.norm(HM[:3, 0]); M = top @ Tr(-.008, 0, sit_ * .0775 + hop) @ Rx(til * .8) @ Ry(-5)
        put('star', lambda F: (setattr(F, 'M', Sc(100) @ M @ Sc(.01)), star9(F, None, R)), 0, 0)
        if h >= 0: sparks(h, ap(HM, (.2, 0, 1.25)), 13, 7, (0, -.35, .9), 1.25, .40, 1.2)
def lamp():
    ld = bpy.data.lights.new('lamp39', 'SPOT'); ld.energy = 38; ld.spot_size = math.radians(34); ld.spot_blend = .55; ld.shadow_soft_size = .08; ld.color = (1, .86, .62); o = bpy.data.objects.new('lamp39', ld); bpy.context.scene.collection.objects.link(o); o.location = (.35, 1.25, 3.0); from mathutils import Vector; o.rotation_euler = (Vector((0, 1.95, 1.0)) - o.location).to_track_quat('-Z', 'Y').to_euler()
def cam(t): k = ease(t / 1.25); aim((.05 - .03 * k, .34 + .06 * k, 1.30), (.0, 1.95, 1.125 + .012 * k), 80 + 5 * k, 1.56, 6)
if __name__ == '__main__': import world as W; W.run(39, draw, cam, props=lamp)
