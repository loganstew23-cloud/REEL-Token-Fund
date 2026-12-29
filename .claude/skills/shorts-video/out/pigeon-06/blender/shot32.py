"""32: So guess who got the fucking hammer? (T0 61.58): the judge's place is empty; a tuft, two eyes, then the hero comes up like a lift in the far too big robe; on 'hammer' the hammer goes up and gold bursts out behind him"""
from kit_r6 import *; from mathutils import Vector
T0 = 61.58; HM_ = 1.62
def light():
    l = bpy.data.lights.new('gold', 'SPOT'); l.color = (1, .72, .25); l.spot_size = .9; l.spot_blend = .8; l.shadow_soft_size = .3; o = bpy.data.objects.new('gold', l); bpy.context.scene.collection.objects.link(o); o.location = (-1.1, 1.9, 3.4); o.rotation_euler = (Vector((0, BY + .4, 1.9)) - o.location).to_track_quat('-Z', 'Y').to_euler()
def draw(t):
    m = talk(T0 + t)['open']; court(witness=0, desk_=0); put('blk', lambda F: block(F, (0, 0, 0)), -.46, BY + .10, 1.58)
    up = .30 * ease((t - .08) / .16) + .70 * ease((t - .56) / .50); g = ease((t - HM_ + .08) / .13); bpy.data.lights['gold'].energy = 420 * g + 14 * g * math.sin(9 * t)
    q = 1 - ease((t - HM_ + .12) / .14) - .10 * math.sin(24 * (t - HM_)) * math.exp(-6 * max(0, t - HM_)) * (t > HM_)
    look = -34 * snap(t, .34) + 72 * snap(t, .54) - 38 * snap(t, .92)          # eyes over the edge: left, right, at us
    judgebird(t, BY + .53, s=.66, z=1.06 + .52 * up - .012 * abs(wave(t, 2.2)) * (.1 < t < 1.06), q=q * 1.0, wl=-52 + 12 * g, head=(look, 5 - 4 * m - 9 * g, 7 * snap(t, 1.0) - 7 * snap(t, HM_ - .06)), hx=(1.5 * g, 3 * g), pitch=-4 * g, lid=.36 + .16 * snap(t, 1.0) - .16 * snap(t, HM_ - .06) + .9 * blink(t, .54, .92, 1.95), open=m, st=.045)
    rays((0, BY + .56, 2.04), g * (1 + .10 * math.exp(-5 * max(0, t - HM_)) * math.sin(20 * (t - HM_))), t, 1.05, col='#cfa010')
def cam(t): k = t / 2.17; aim((.22 - .10 * k, .10 + .22 * k, 1.72), (-.05, 3.3, 1.87 + .03 * k), 96 + 6 * k, 3.1, 6)
if __name__ == '__main__': import world as W; W.run(32, draw, cam, props=light)
