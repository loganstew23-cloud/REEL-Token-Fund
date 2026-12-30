"""41: He said, "Hell no." (T0 64.42) God's face fills the picture, shakes his head, his MOUTH says it, then a big warm grin; hero pops up in front, not sure he heard right"""
from kit_r6 import *
T0 = 64.42; GP = (.0, 2.35, 0); K = .0115
def draw(t):
    heaven(hole=(0, 320, 260)); sky(t); no = clamp((t - .44) / .10) * (1 - ease((t - .98) / .16)); say = .46 < t < 1.10; joy = ease((t - 1.00) / .16); m = talk(T0 + t)['open'] if say else 0; bow = ease(t / .4)
    def g(F):
        o = holiday(F, glasses_=0, st=.2, hip=(0, 0, 62.5 + .4 * wave(t, .6)), lean=5 + 6 * bow + 4 * joy, hands=((22, 40, 70), (22, -40, 70)), head=(-3 + 21 * no * math.sin(2 * math.pi * 2.3 * (t - .44)), 6 * (1 - no) - 4 * joy, 3 * wave(t, .5) + 6 * joy), open=max(m, .22 * joy), round=.75 * clamp(1 - abs(t - 1.00) / .10) * (m > .05), smile=.25 + .75 * joy + .2 * no, brow=.25 + .6 * no + .75 * joy, lid=.10 * (1 - no) + .10 * joy + .85 * blink(t, .24)); return o
    put('god', g, *GP, -90, k=K)
    # hero at the bottom, looks up at him from in front
    desk_(-.0, 2.02, h=87); j = snap(t, 1.02); put('hero', lambda F: hero8(F, .42, y=30 * t, pitch=6 - 10 * j, head=(152 - 14 * snap(t, .55) + 26 * snap(t, .78) - 168 * j, 0 - 16 * (1 - j), 9 * snap(t, .55) * (1 - j)), puff=.94 + .12 * j, hx=(0, 4 * j), lid=.36 - .26 * j, st=.05), .215, 1.84, .87, -84)
def cam(t): k = ease(t / 1.2); aim((.06 - .04 * k, .30 + .10 * k, 1.60), (.045 - .015 * k, 2.2, 1.53 + .015 * k), 88 + 6 * k, 1.75, 9)
if __name__ == '__main__': import world as W; W.run(41, draw, cam, fill=(1.9, -22, 10))
