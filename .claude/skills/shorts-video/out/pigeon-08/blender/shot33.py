"""33: Gary gets real quiet (T0 50.5). Close: phone at his ear, looks down, takes his hat off on 'quiet' (.80); one small grey-blue pigeon feather sinks out of the sky and lands on his hair"""
from kit_r5 import *
T0 = 50.5; HIP = (0, 0, 62.6)
HY = (25, 26, 75)                                       # his left hand at the end, in front of the chest
def feather_(F, H, u, t):
    """u 0..1 = sinks from above onto his hair, rocks like a leaf"""
    r = (1 - u) ** .7; p = A3(ap(H, (3.6, -.6, 13.4))) + A3((3 * r, 17 * r * math.sin(5.2 * u + .6), 46 * (1 - u))); pfeather(F, Tr(*p) @ Rz(70 + 50 * r * math.sin(5.2 * u + 1.6)) @ Ry(8 - 26 * r * math.cos(5.2 * u)) @ Rx(-38 - 40 * r), 1.05)
def draw(t):
    down = ease(t / .7); a = ease((t - .74) / .24); off = ease((t - .92) / .36); br = wave(t, .45)
    head = (-9 + 3 * down, 7 + 11 * down, 5 + 2 * down); lean = 3 + 2 * down
    H, T1 = headM(HIP, lean, 0, head); brim = A3(ap(H, (3.5, 12.0, 8.4))); 
    out_ = brim + (A3((9, 58, 132)) - brim) * a; q = out_ + (A3(HY) - out_) * off + [9 * math.sin(math.pi * off), 10 * math.sin(math.pi * off), 0]; rest = A3((12, 33, 70)); hold = rest + (q - rest) * ease((t + .1) / .62)      # brim -> out to the side -> in front of the chest
    pl = unit((1 - off) * A3((-.25, -1, .1)) + off * A3((-.9, -.35, .1)))
    def g(F):
        gary(F, t, HIP, lean, 0, head, hat='on' if t < .76 else None, lh=tuple(hold), lpalm=tuple(pl), lgrip=.5, lid=.30 + .16 * down + .5 * blink(t, .55), gaze=(0, -.8 * down), smile=-.55, brow=.85, st=.2, elbow=((-.2, 1, -.8), (.1, -.9, -.9)))
        if t >= .76:                                                       # the hat rides in his hand: brim point stays in the fingers
            R = Rz(20 * off) @ Ry(8 + 50 * off) @ Rx(-62 * a * (1 - off) + 10 * off + 45 * math.sin(math.pi * off)); R[:3, 3] = 0; A = R @ Sc(1.95); m = Tr(*(hold - ap(A, (3.5, 12.0, 8.4)))) @ A; fedora(F, m)
    put('gary', g, 0, 2.2, 0, -84)
    put('feather', lambda F: feather_(F, H, ease((t - .62) / .66), t), 0, 2.2, 0, -84)
def cam(t): k = t / 1.42; aim((-.18 + .05 * k, .72 + .05 * k, 1.36), (.045, 2.2, 1.335), 66, 1.34, 4)
if __name__ == '__main__': import world as W; W.run(33, draw, cam, place='street')
