"""48: She said, the fuck you do now? (T0 71.42). Home in the evening sun: Denise in her nest, bonnet on, phone clamped between ear and shoulder, one foot up, files a claw; her BEAK talks from .62 on; the file stops on 'fuck' (.82), after 'now' she rolls her eyes and files on"""
from kit_r6 import *
T0 = 71.4167; X, Y = 0, 2.28; S = .5
def cam(t): k = ease(t / 1.92); aim((.10 - .05 * k, 1.36 + .07 * k, 3.02 - .01 * k), (.022, Y, 2.862), 80 + 4 * k, .86, 9)
def evening():
    w = bpy.context.scene.world.node_tree; N, L = w.nodes, w.links; e = next(n for n in N if n.type == 'TEX_ENVIRONMENT'); b = N['Background']; mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1; L.new(e.outputs[0], mx.inputs['A']); mx.inputs['B'].default_value = (1.62, .80, .60, 1); L.new(mx.outputs['Result'], b.inputs[0]); bpy.data.lights['sun'].color = (1, .62, .34)
def draw(t):
    m = talk(T0 + t)['open'] if t > .58 else 0; home(nest=0); put('nest', lambda F: twignest(F), X, 2.30, HZ - .06, -90)
    stop = snap(t, .80, .08) * (1 - snap(t, 1.50, .10)); ph_ = 2 * math.pi * 3.4 * t; st = math.sin(ph_) * (1 - stop) * (1 - .0 * stop); jab = bump(t, .80, .06, .16) + .7 * bump(t, 1.14, .06, .14) + .9 * bump(t, 1.34, .06, .2)
    roll_ = ease((t - 1.42) / .42); rr = 2 * math.pi * (.75 * roll_); on = ease((t - 1.40) / .08) * (1 - ease((t - 1.86) / .1)); gz = (.9 * math.sin(rr) * on * 1.6, 2.1 * on * math.sin(math.pi * min(1, roll_ * 1.02)))
    talkk = snap(t, .56, .10) * (1 - .55 * snap(t, 1.60, .14)); FT = (26, 10, 35 + .5 * st)
    def g(F):
        hand = lambda o: dict(to=(40.5 - 3 * stop, 27 + 3.2 * st + 5 * stop + 3 * jab, 0 + 2.5 * stop + 5 * jab), dirn=(.35, -.85, .10), l=(32, 36), n=4, grip=.7, pole=(-.2, .9, -.6))
        o = bird(F, 'denise', s=S, arms=(hand, None), feet=(FT, (2, -8, 0)), z=0, pitch=-5 + 1.2 * jab, roll=2, head=(-3 - 13 * (1 - talkk) * 0 + 12 * (1 - talkk) - 5 * jab, 13 * (1 - talkk) - 2 + 5 * jab - 3 * m - 8 * on, 19 + 3 * wave(t, .7) - 3 * jab), hx=(-1 + 3 * jab, -5), open=m, lid=max(.24 + .16 * (1 - talkk) - .16 * bump(t, .80, .06, .3) - .22 * on, .95 * blink(t, .34)), gaze=(gz[0], gz[1] - .5 * (1 - talkk)), st=.042, puff=1.06 + .05 * jab, tail=5 + 8 * jab)
        fone(F, earM(o['head'], -1, tilt=20, d=1.33, x=.12, z=-.62), .9 / 7.75)
        Bm = o['body']; h = A3((44.5 - 3 * stop, 22 + 3.2 * st + 5 * stop + 3 * jab, 1 + 2.5 * stop + 5 * jab)); fm = Bm @ Tr(*h) @ Rz(188) @ Ry(-4); bx(F, (0, 0, 0), (2.6, 34, 1.0), '#ff4f9a', fm @ Tr(0, 6, 0), seed=3); bx(F, (0, 0, 0), (2.7, 22, 1.3), '#ffd9a8', fm @ Tr(0, 11.4, 0), seed=5)
        i0 = len(F.P); [F.tube([(-1.5, -7.5 + 5 * j, -4), (-3.0, -6.5 + 5 * j, 0), (-1.6, -5.5 + 5 * j, 2.6), (1.8, -5 + 5 * j, 2.4)], (2.0, 2.0, 1.7, .8), '#5d6884', 7, .7, fm, seed=j, lump=.05, side=(0, 1, 0)) for j in (0, 1)]; dye(F, i0, DENISE)      # two feathers close over the file
        u = (t * 3.4) % 1
        if stop < .5: [F.blob(ap(Sc(S), (FT[0] + 15 + 3 * math.sin(i * 5 + int(t * 3.4)), FT[1] - 2 + 2 * i - 4, FT[2] - 1 - 14 * ((u + i * .23) % 1) ** 2)), (.22, .2, .2), '#fff0d8', 1, .1, seed=i) for i in range(4)]
        for i, a in enumerate((-32, 0, 32)): d = A3((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)); F.tube([ap(Sc(S), A3(FT) + d * (12 if i != 1 else 14) + [0, 0, .6]), ap(Sc(S), A3(FT) + d * (15.5 if i != 1 else 17.5) + [0, 0, 1.0])], (.62, .34), '#ff3f8e', 7, lump=0, mat='horn')      # painted claws
        return o
    put('den', g, X, Y, HZ - .10, -88)
if __name__ == '__main__': W.run(48, draw, cam, place='cloud', sun=(3.0, 20, -52), strength=.95, expo=-.15, fill=(1.1, -30, 18), props=evening)
